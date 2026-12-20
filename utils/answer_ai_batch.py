"""The AI answer check in the background, through Anthropic's Message Batches
API (half the price of the live check, results usually within the hour).

Same rules as utils.answer_ai: the AI solves each question without the key;
a question it answers differently, or can't decide, gets a second, more
careful look (a second batch at a higher effort) and is only reported when
both looks pick the same other option. Solutions follow the same rules too.

Flow, driven by the jobs worker (never blocking a tick, nothing needs the
page open):
  submit (round 1) -> poll ... -> apply: settle the questions that agree,
  submit (round 2, only the ones that need a second look) -> poll ... -> apply.

The run's progress lives in a school setting per subject (``state``), which
the bank page and the app read. One run per subject at a time. Only question
content is sent: no student or staff data.
"""
from __future__ import annotations

import json

MAX_QUESTIONS = 5000            # per run (well under the API's 100k requests)
_ACTIVE = ('queued', 'checking', 'second', 'saving')
_MAX_POLLS = 2000


def _key(subject_id):
    return f'mock_ai_answers_run_{int(subject_id)}'


def state(subject_id):
    """The subject's latest run (or None), without the stored first replies."""
    from models import SchoolSettings
    try:
        st = SchoolSettings.get(_key(subject_id))
    except Exception:
        return None
    if not isinstance(st, dict):
        return None
    return {k: v for k, v in st.items() if k != 'first'}


def _raw(subject_id):
    from models import SchoolSettings
    st = SchoolSettings.get(_key(subject_id))
    return st if isinstance(st, dict) else {}


def _save(subject_id, st):
    from models import SchoolSettings, local_now
    st['updated_at'] = local_now().isoformat(timespec='seconds')
    SchoolSettings.set(_key(subject_id), st, 'json', 'AI answer check running in the background')


def running(subject_id):
    st = state(subject_id)
    return bool(st and st.get('stage') in _ACTIVE)


def start(subject, ids, solutions=False, replace_staff=False, created_by=None):
    """Queue a run for these question ids. Returns the new state."""
    from models import local_now
    from utils import jobs
    ids = list(ids)[:MAX_QUESTIONS]
    st = {'stage': 'queued', 'subject_id': subject.id, 'subject': subject.name, 'total': len(ids),
          'round': 1, 'done': 0, 'batch_total': 0, 'skipped': 0, 'agree': 0, 'differ': 0, 'unsure': 0,
          'solutions': 0, 'second_total': 0, 'with_solutions': bool(solutions), 'batch_id': None,
          'message': 'Waiting for the background worker…', 'started_at': local_now().isoformat(timespec='seconds'),
          'by': created_by or ''}
    _save(subject.id, st)
    jobs.enqueue('bank_ai_answers_batch', {'subject_id': subject.id, 'ids': ids, 'solutions': bool(solutions),
                                           'replace_staff': bool(replace_staff), 'phase': 'submit', 'round': 1})
    return state(subject.id)


def cancel(subject_id):
    """Stop a run: cancel the batch at Anthropic (what already came back stays)."""
    st = _raw(subject_id)
    if not st or st.get('stage') not in _ACTIVE:
        return state(subject_id)
    bid = st.get('batch_id')
    if bid:
        try:
            from utils.answer_ai import config
            ok, cfg = config()
            if ok:
                import anthropic
                anthropic.Anthropic(api_key=cfg['key']).messages.batches.cancel(bid)
        except Exception:
            pass
    st['stage'] = 'cancelled'
    st['message'] = 'Stopped. Questions already settled keep their results.'
    _save(subject_id, st)
    return state(subject_id)


def build_requests(questions, subject, body, solutions, model, effort):
    """One batch request per question; the instructions are a cached system block."""
    from utils.ai_tag_params import thinks
    from utils.answer_ai import _instructions, _item
    from utils.study_work import _image_block
    system = [{'type': 'text', 'text': _instructions(solutions, subject, body),
               'cache_control': {'type': 'ephemeral'}}]
    reqs = []
    for q in questions:
        content = []
        img = _image_block(q.image_url or (q.passage.image_url if q.passage is not None else None))
        if img:
            content.append({'type': 'text', 'text': f'Figure for question id {q.id}:'})
            content.append(img)
        content.append({'type': 'text', 'text': 'Questions:\n' + json.dumps([_item(q)], ensure_ascii=False)})
        params = {'model': model, 'max_tokens': (450 if solutions else 160) + 300, 'system': system,
                  'messages': [{'role': 'user', 'content': content}]}
        if thinks(model):
            params['max_tokens'] = min(20000, params['max_tokens'] + 9000)
            params['output_config'] = {'effort': effort}
        reqs.append({'custom_id': f'q{q.id}', 'params': params})
    return reqs


def read_results(client, batch_id):
    """{question id: reply} for the requests that succeeded."""
    from utils.answer_ai import _extract
    out = {}
    for entry in client.messages.batches.results(batch_id):
        cid = getattr(entry, 'custom_id', '') or ''
        result = getattr(entry, 'result', None)
        if not cid.startswith('q') or getattr(result, 'type', None) != 'succeeded':
            continue
        try:
            qid = int(cid[1:])
        except ValueError:
            continue
        msg = getattr(result, 'message', None)
        if getattr(msg, 'stop_reason', '') == 'refusal':
            continue
        text = ''.join(getattr(b, 'text', '') or '' for b in (getattr(msg, 'content', None) or []))
        for x in _extract(text):
            out[qid] = {'answer': str(x.get('answer') or '').strip().upper()[:1],
                        'confident': x.get('confident') is True,
                        'solution': str(x.get('solution') or '').strip()}
            break
    return out


def _progress(client, batch_id):
    b = client.messages.batches.retrieve(batch_id)
    rc = getattr(b, 'request_counts', None)
    n = {k: int(getattr(rc, k, 0) or 0) for k in ('processing', 'succeeded', 'errored', 'canceled', 'expired')}
    done = n['succeeded'] + n['errored'] + n['canceled'] + n['expired']
    return getattr(b, 'processing_status', None), done, done + n['processing']


def _body(questions):
    bodies = {q.exam_body for q in questions if q.exam_body}
    return bodies.pop() if len(bodies) == 1 else 'JAMB'


def run_job(job, subject_id=None, ids=(), solutions=False, replace_staff=False, phase='submit',
            round=1, batch_id=None, attempt=0, **_):
    """One step of a run (see the module docstring). Re-enqueues the next."""
    from models import db, Subject, MockJAMBQuestion
    from utils import jobs
    from utils import answer_ai
    st = _raw(subject_id)
    if not st or st.get('stage') == 'cancelled':
        return {'phase': 'cancelled'}
    subject = db.session.get(Subject, subject_id)
    ok, cfg = answer_ai.config()
    if not ok or subject is None:
        st.update(stage='failed', message=cfg if not ok else 'Subject not found.')
        _save(subject_id, st)
        return {'error': st['message']}
    import anthropic
    client = anthropic.Anthropic(api_key=cfg['key'], max_retries=2)
    params = {'subject_id': subject_id, 'ids': list(ids), 'solutions': solutions,
              'replace_staff': replace_staff, 'round': round}

    if phase == 'submit':
        rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).order_by(MockJAMBQuestion.id).all()
        send = [q for q in rows if not answer_ai.skip_reason(q)]
        if round == 1:
            st['skipped'] = len(rows) - len(send)
        if not send:
            st.update(stage='done', message='Nothing to check: every question was skipped (theory, novel, '
                                            'no options or waiting for a picture).' if round == 1 else st.get('message'))
            _save(subject_id, st)
            return {'phase': 'done'}
        try:
            reqs = build_requests(send, subject.name, _body(send), solutions, cfg['model'],
                                  'medium' if round == 1 else 'high')
            bid = client.messages.batches.create(requests=reqs).id
        except Exception as exc:
            st.update(stage='failed', message=answer_ai._friendly(exc))
            _save(subject_id, st)
            return {'error': st['message']}
        st.update(stage='checking' if round == 1 else 'second', batch_id=bid, done=0, batch_total=len(send),
                  round=round, message=(f'Sent {len(send)} question(s) to Claude. Results usually come back within the hour.'
                                        if round == 1 else f'Taking a second, careful look at {len(send)} question(s)…'))
        _save(subject_id, st)
        jobs.enqueue('bank_ai_answers_batch', {**params, 'ids': [q.id for q in send], 'phase': 'poll',
                                               'batch_id': bid, 'attempt': 0}, branch_id=job.branch_id)
        return {'phase': 'submitted', 'batch_id': bid, 'requests': len(send)}

    # poll
    try:
        status, done, total = _progress(client, batch_id)
    except Exception as exc:
        status, done, total = None, st.get('done', 0), st.get('batch_total', 0)
        if attempt >= _MAX_POLLS:
            st.update(stage='failed', message=answer_ai._friendly(exc))
            _save(subject_id, st)
            return {'error': st['message']}
    st.update(done=done, batch_total=total or st.get('batch_total', 0))
    if status != 'ended':
        if attempt >= _MAX_POLLS:
            st.update(stage='failed', message='Claude took too long. Start the check again; finished questions are kept.')
            _save(subject_id, st)
            return {'phase': 'timeout'}
        _save(subject_id, st)
        jobs.enqueue('bank_ai_answers_batch', {**params, 'phase': 'poll', 'batch_id': batch_id,
                                               'attempt': attempt + 1}, branch_id=job.branch_id)
        return {'phase': 'processing', 'done': done, 'total': total}

    st.update(stage='saving', message='Saving the results…')
    _save(subject_id, st)
    replies = read_results(client, batch_id)
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).all()
    res = {'agree': [], 'differ': [], 'unsure': [], 'skipped': [], 'solutions': 0, 'error': None}
    if round == 1:
        again = [q for q in rows if answer_ai.needs_second(q, replies.get(q.id))]
        again_ids = {q.id for q in again}
        answer_ai.settle([q for q in rows if q.id not in again_ids], replies, set(), {}, set(),
                         solutions, replace_staff, res)
        st['first'] = {str(q.id): replies.get(q.id) for q in again}
    else:
        first = {int(k): v for k, v in (st.get('first') or {}).items()}
        answer_ai.settle(rows, first, {q.id for q in rows}, replies, set(replies),
                         solutions, replace_staff, res, missing_why="the second look didn't come back")
        st.pop('first', None)
        again = []
    db.session.commit()
    for k in ('agree', 'differ', 'unsure'):
        st[k] = st.get(k, 0) + len(res[k])
    st['solutions'] = st.get('solutions', 0) + res['solutions']
    if again:
        st.update(second_total=len(again), stage='second', message=f'Taking a second, careful look at {len(again)} question(s)…')
        _save(subject_id, st)
        jobs.enqueue('bank_ai_answers_batch', {**params, 'ids': [q.id for q in again], 'phase': 'submit',
                                               'round': 2}, branch_id=job.branch_id)
        return {'phase': 'second', 'agree': len(res['agree'])}
    st.update(stage='done', message=(f"Done: {st['agree']} agree, {st['differ']} reported, {st['unsure']} unsure"
                                     + (f", {st['solutions']} solution(s) written" if st.get('with_solutions') else '')
                                     + (f", {st['skipped']} skipped" if st.get('skipped') else '') + '.'))
    _save(subject_id, st)
    return {'phase': 'done'}
