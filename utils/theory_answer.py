"""AI model answers for theory (written-paper) questions in the Mock JAMB bank.

Theory questions (WAEC / NECO written papers) have no options; students see
the question, write or think through their answer, then compare it with the
model answer and mark themselves. Until now the model answer existed only
when a teacher typed it or an import brought one. This writes the missing
ones, in a fixed layout:

    (a) [2 marks]  • point           one block per part, with its marks and a
                   • point           creditable point per mark (WAEC marking);
                   Key words: ...    the terms a marker looks for
    (b)  Formula / Given / Solution  a calculation part shows its working
    How to score full marks: • ...   what each mark is given for
    Common mistakes to avoid: • ...  what loses marks (Chief Examiners' reports)
    Examiner's tip: ...              (optional)

Which questions: bank theory questions with no model answer, no open report,
not on a set novel (the AI hasn't read it). A teacher's or an imported answer
is replaced only when you choose "Replace all"; "Also redo the AI's" redoes
the AI's own as well. When the AI can't answer
reliably (a figure it can't see, a text it wasn't given) nothing is written
and the question is remembered.

Runs in the background (jobs worker), each question straight to Claude, a few
at a time, a chunk per job so Stop is honoured. Only question content is sent:
no student or staff data.
"""
from __future__ import annotations

import json
import logging
import re

MAX_QUESTIONS = 3000
CHUNK = 20
_WORKERS = 5
_ACTIVE = ('queued', 'writing')
FOLLOW_MAX = 200
NOTE = '(Model answer written by AI. If anything looks wrong, tell your teacher.)'   # no longer added; old answers may still end with it (hidden on display)


# ---- which questions ------------------------------------------------------------
def _ukey(subject_id):
    return f'mock_theory_answer_unreached_{int(subject_id)}'


def unreached_ids(subject_id):
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(_ukey(subject_id))
    except Exception:
        return set()
    return {int(i) for i in (v or []) if str(i).isdigit()}


def _remember_unreached(subject_id, add=(), drop=()):
    from models import SchoolSettings
    have = (unreached_ids(subject_id) | {int(i) for i in add}) - {int(i) for i in drop}
    SchoolSettings.set(_ukey(subject_id), sorted(have), 'json',
                       'Theory questions the AI could not answer reliably')


MODES = ('missing', 'ai', 'all')
MODE_LABEL = {'missing': 'only those without a model answer',
              'ai': "those without one, and the AI's own again",
              'all': "all of them, including teachers' and imported answers"}


def _mode(mode=None, redo=False):
    return mode if mode in MODES else ('ai' if redo else 'missing')


def eligible_query(subject_id, mode=None, redo=False):
    """Bank theory questions of the subject that would be sent. ``mode``:
    'missing' (no model answer yet; ones the AI couldn't answer are skipped),
    'ai' (also the AI's own answers, and the skipped ones), 'all' (every one,
    a teacher's or an imported answer too)."""
    from models import db, MockJAMBQuestion as Q, QuestionReport
    mode = _mode(mode, redo)
    open_reported = db.session.query(QuestionReport.question_id).filter(QuestionReport.status == 'open')
    q = Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None), Q.question_type == 'theory',
                       (Q.section.is_(None)) | (Q.section != 'novel'), ~Q.id.in_(open_reported))
    if mode == 'all':
        return q
    empty = (Q.answer_text.is_(None)) | (db.func.trim(Q.answer_text) == '')
    if mode == 'ai':
        return q.filter(empty | (Q.answer_source == 'ai'))
    q = q.filter(empty)
    skip = unreached_ids(subject_id)
    if skip:
        q = q.filter(~Q.id.in_(list(skip)))
    return q


def counts(subject_id):
    """How many each choice would send."""
    return {m: eligible_query(subject_id, m).count() for m in MODES}


def eligible_ids(subject_id, mode=None, only=None, redo=False):
    from models import MockJAMBQuestion as Q
    q = eligible_query(subject_id, _mode(mode, redo))
    if only:
        q = q.filter(Q.id.in_(list(only)))
    return [i for (i,) in q.with_entities(Q.id).order_by(Q.id).limit(MAX_QUESTIONS).all()]


def has_theory(subject_id):
    from models import MockJAMBQuestion as Q
    return Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None),
                          Q.question_type == 'theory').first() is not None


# ---- the request ----------------------------------------------------------------
def instructions(subject, body):
    from utils.calc_explain import LATEX_RULE, STEP_RULES
    return '\n\n'.join([
        f"You are writing model answers for a {body} {subject} past-question bank used by Nigerian "
        "secondary-school students preparing for WAEC and NECO. You get ONE theory (written-paper) "
        "question. Students write their own answer, then compare it with yours and mark themselves, so "
        "your answer must be correct, complete enough to earn FULL marks under WAEC / NECO marking, and "
        "easy to compare against.",
        "Mark it the way WAEC examiners do (their marking schemes and Chief Examiners' reports): marks "
        "go to distinct, correct points in the expected terms; \"state\" earns a mark per point, "
        "\"explain\" or \"describe\" needs the point AND its explanation, \"differentiate\" needs both "
        "sides of each difference; in calculations marks go to the formula, the substitution, the "
        "working and the final answer WITH its unit; diagrams earn marks for a title, correct labels and "
        "neatness. You do not have the official marking scheme for this paper: write what such a "
        "scheme would reward, never claim it is the official one.",
        "Split the answer into the question's own PARTS ((a), (b), (c)(i) ... exactly as the question "
        "labels them; one part with label \"\" if it isn't split). For each part give:\n"
        "- \"label\": the part's label as written, e.g. \"(a)\", \"(b)(ii)\", or \"\".\n"
        "- \"marks\": the marks for this part as printed in the question; if none are printed, the usual "
        "WAEC allocation for such a part, or null if you can't tell.\n"
        "- \"points\": the answer as short points, ONE creditable point per mark (\"state four ...\" "
        "gives four points; \"explain\" gives the point and a sentence explaining it). Use the terms "
        "the examiner expects; definitions written in full. Where the question asks for N points, you "
        "may add ONE extra valid point at the end, starting with \"Also accepted:\".\n"
        "- \"keywords\": the 1-5 key words or phrases a marker looks for in this part (e.g. "
        "\"selectively permeable membrane\"), [] if none.\n"
        "- \"steps\" and \"answer\": ONLY for a part that is a calculation (see below); [] and \"\" "
        "otherwise. For a calculation part leave \"points\" empty (or one final statement).\n"
        "- \"diagram\": if the part asks for a drawing, one sentence on what the labelled diagram must "
        "show (you can't draw it), else \"\".",
        "A CALCULATION part puts its working in \"steps\", laid out exactly as below (each PART "
        "described here is one entry of \"steps\"), and its final result with the unit in \"answer\" "
        "(e.g. \"6 \\\\(\\\\Omega\\\\)\"):\n" + STEP_RULES + "\n" + LATEX_RULE,
        "\"full_marks\": 2 to 4 short lines on how the marks on THIS question are earned (what each mark "
        "is given for, how many points are needed, what wording is required), e.g. \"1 mark for each "
        "correct function, up to 2\", \"1 mark for the formula, 1 for substitution, 1 for the answer with "
        "its unit\".",
        "\"pitfalls\": 1 to 3 short lines on the common mistakes that lose marks on THIS question (the "
        "kind WAEC Chief Examiners report: giving one side of a difference, missing units, vague "
        "wording, listing when asked to explain, wrong spelling of key terms, unlabelled diagrams).",
        "\"tip\": optionally ONE short exam-technique sentence specific to this question, else \"\".",
        "In points and say lines, write maths inside \\\\( \\\\). Plain, simple sentences; no headings, no "
        "markdown, no option letters.",
        "If you cannot answer reliably (the question depends on a figure, table, passage or set text you "
        "were not given and can't recall with certainty, or it is too unclear to answer), set \"answerable\" "
        "to false and leave \"parts\" empty. Never guess.",
        'Reply with ONLY one JSON object: {"id": <id>, "answerable": true or false, "parts": [{"label": "", '
        '"marks": null, "points": [""], "keywords": [""], "steps": [{"name": "", "formula": "", "where": [], "given": [], "find": "", '
        '"working": [{"say": ""}, "<maths>"]}], "answer": "", "diagram": ""}], '
        '"full_marks": [""], "pitfalls": [""], "tip": ""}',
    ])


def build_request(q, subject, body, model):
    from utils.ai_tag_params import thinks
    from utils.answer_ai import _plain
    from utils.mathtext import strip_underline
    from utils.study_work import _image_block
    content = []
    img = _image_block(q.image_url or (q.passage.image_url if q.passage is not None else None))
    if img:
        content.append({'type': 'text', 'text': f'Figure for question id {q.id}:'})
        content.append(img)
    item = {'id': q.id, 'question': _plain(q.question_text, 4000)}
    if q.exam_year:
        item['year'] = q.exam_year
    if q.marks and float(q.marks) > 1:
        item['marks'] = float(q.marks)
    if q.passage is not None and (q.passage.body or '').strip():
        item['passage'] = _plain(strip_underline(q.passage.body), 3000)
    content.append({'type': 'text', 'text': 'Question:\n' + json.dumps(item, ensure_ascii=False)})
    params = {'model': model, 'max_tokens': 4000,
              'system': [{'type': 'text', 'text': instructions(subject, body), 'cache_control': {'type': 'ephemeral'}}],
              'messages': [{'role': 'user', 'content': content}]}
    if thinks(model):
        # no key to lean on: it has to work the answer out, so high effort, and
        # room for the thinking and the reply together (billed only as used)
        params['max_tokens'] = 24000
        params['output_config'] = {'effort': 'high'}
    return params


# ---- the layout -----------------------------------------------------------------
def _marks(v):
    """'2 marks' / '1 mark' from the reply's marks, or ''."""
    try:
        m = float(v)
    except (TypeError, ValueError):
        return ''
    if m <= 0 or m > 100:
        return ''
    m = int(m) if m == int(m) else m
    return f"{m} mark{'' if m == 1 else 's'}"


def render(r):
    """The model answer in the bank's marks, or '' when the reply can't fill it:
    each part with its marks, the creditable points (or the working), the key
    words a marker looks for; then how to score full marks, the mistakes that
    lose marks, a tip, and the AI note."""
    from utils.calc_explain import _MARKS, _line, _tex, render as calc_render
    def keep(t):
        return _MARKS.sub('', str(t or '')).replace('\n', ' ').strip()
    def items(v, n):
        return [keep(x) for x in (v or []) if isinstance(x, str) and keep(x)][:n]
    parts = [p for p in (r.get('parts') or []) if isinstance(p, dict)]
    out = []
    for p in parts[:12]:
        label = keep(p.get('label'))[:20]
        marks = _marks(p.get('marks'))
        points = items(p.get('points'), 12)
        steps = [x for x in (p.get('steps') or []) if isinstance(x, dict)]
        work = []
        if steps:                          # the calculation layout (utils.calc_explain)
            calc = calc_render({'parts': steps[:4], 'answer_text': p.get('answer') or '', 'mistake': ''})
            work = [calc] if calc else []
        if not work:                       # older replies: plain working lines
            work = [x for x in (_line(w) for w in (p.get('working') or [])
                                if isinstance(w, dict) or _tex(w)) if x][:40]
        diagram = keep(p.get('diagram'))
        keys = items(p.get('keywords'), 5)
        if not points and not work and not diagram:
            continue
        head = ' '.join(x for x in (f'[b]{label}[/b]' if label else '', f'[{marks}]' if marks else '') if x)
        block = head + '[br]' if head else ''
        if work:
            block += '[br]'.join(work)
        if points:
            block += '[ul]' + ''.join(f'[*]{x}' for x in points) + '[/ul]'
        if diagram:
            block += ('' if block.endswith('[/ul]') or not block else '[br]') + f'[b]Diagram:[/b] {diagram}'
        if keys:
            block += ('' if block.endswith('[/ul]') or not block else '[br]') + '[b]Key words:[/b] ' + '; '.join(keys)
        out.append(block)
    if not out:
        return ''
    full = items(r.get('full_marks'), 4)
    if full:
        out.append('[b]How to score full marks:[/b][ul]' + ''.join(f'[*]{x}' for x in full) + '[/ul]')
    pit = items(r.get('pitfalls'), 3)
    if pit:
        out.append('[b]Common mistakes to avoid:[/b][ul]' + ''.join(f'[*]{x}' for x in pit) + '[/ul]')
    tip = keep(r.get('tip'))
    if tip:
        out.append(f"[b]Examiner's tip:[/b] {tip}")
    text = ''
    for piece in out:
        if text and not text.endswith('[/ul]'):
            text += '[br]'
        text += piece
    from utils.mathtext import wrap_bare_marked
    return wrap_bare_marked(text)[:9000]


def apply(q, reply, res, mode='missing'):
    """Save one question's answer from its reply. Returns True when settled
    (written or found unanswerable), False when worth another try."""
    if not reply:
        return False
    if reply.get('answerable') is False:
        _remember_unreached(q.subject_id, add=[q.id])
        res['unreached'] += 1
        return True
    text = render(reply)
    if not text:
        return False
    if mode != 'all' and (q.answer_text or '').strip() and q.answer_source != 'ai':
        res['kept'] += 1                       # a teacher typed one meanwhile: theirs stays
        return True
    from utils.mathtext import keep_pictures
    q.answer_text, q.answer_source = keep_pictures(q.answer_text, text), 'ai'
    if q.id in unreached_ids(q.subject_id):
        _remember_unreached(q.subject_id, drop=[q.id])
    res['written'] += 1
    return True


# ---- the background run -----------------------------------------------------------
def _key(subject_id):
    return f'mock_theory_answer_run_{int(subject_id)}'


def state(subject_id):
    from models import SchoolSettings
    try:
        st = SchoolSettings.get(_key(subject_id))
    except Exception:
        return None
    return st if isinstance(st, dict) else None


def _save(subject_id, st):
    from models import SchoolSettings, local_now
    st['updated_at'] = local_now().isoformat(timespec='seconds')
    SchoolSettings.set(_key(subject_id), st, 'json', 'Theory model answers being written in the background')


def running(subject_id):
    st = state(subject_id)
    return bool(st and st.get('stage') in _ACTIVE)


def start(subject, ids, created_by=None, redo=False, mode=None):
    from models import local_now
    from utils import jobs
    ids = list(ids)[:MAX_QUESTIONS]
    mode = _mode(mode, redo)
    st = {'stage': 'queued', 'subject_id': subject.id, 'subject': subject.name, 'total': len(ids), 'done': 0,
          'written': 0, 'unreached': 0, 'kept': 0, 'failed': 0, 'mode': mode, 'redo': mode != 'missing',
          'message': 'Waiting for the background worker…',
          'started_at': local_now().isoformat(timespec='seconds'), 'by': created_by or ''}
    _save(subject.id, st)
    jobs.enqueue('bank_theory_answers', {'subject_id': subject.id, 'ids': ids, 'mode': mode})
    return state(subject.id)


def cancel(subject_id):
    st = state(subject_id)
    if st and st.get('stage') in _ACTIVE:
        st.update(stage='cancelled', message='Stopped. Model answers already written stay.')
        _save(subject_id, st)
    return state(subject_id)


def _ask(cfg, params):
    from utils.calc_explain import _ask_one
    try:
        return _ask_one(cfg, params)
    except Exception as exc:
        logging.getLogger(__name__).warning('theory answer request failed: %s', type(exc).__name__)
        return None


def _write(questions, subject_name, cfg, res, stop=lambda: False, mode='missing'):
    """Ask for each question (a few at a time, one more try for the lost ones)
    and save as they come back."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from models import db
    from utils.answer_ai_batch import _body
    body = _body(questions)
    todo = list(questions)
    for rnd in (0, 1):
        again = []
        with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
            futs = {pool.submit(_ask, cfg, build_request(q, subject_name, body, cfg['model'])): q for q in todo}
            for fut in as_completed(futs):
                q = futs[fut]
                if not apply(q, fut.result(), res, mode):
                    if rnd == 0:
                        again.append(q)
                    else:
                        res['failed'] += 1
                db.session.commit()
                if stop():
                    for f in futs:
                        f.cancel()
                    return False
        if not again:
            break
        todo = again
    return True


def run_job(job=None, subject_id=None, ids=(), redo=False, mode=None, **_):
    """One chunk of a run; re-enqueues itself for the rest."""
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import answer_ai, jobs
    st = state(subject_id)
    if not st or st.get('stage') == 'cancelled':
        return {'phase': 'cancelled'}
    subject = db.session.get(Subject, subject_id)
    ok, cfg = answer_ai.config()
    if not ok or subject is None:
        st.update(stage='failed', message=cfg if not ok else 'Subject not found.')
        _save(subject_id, st)
        return {'error': st['message']}
    mode = _mode(mode, redo)
    ids = list(ids)
    now, rest = ids[:CHUNK], ids[CHUNK:]
    allowed = set(eligible_ids(subject_id, mode, only=now)) if now else set()
    qs = Q.query.filter(Q.id.in_(list(allowed) or [-1])).order_by(Q.id).all()
    qs = [q for q in qs if not (q.needs_image and not q.image_url)]
    st.update(stage='writing', message=f'Claude is writing model answers… ({st.get("done", 0)} of {st.get("total", 0)} done)')
    _save(subject_id, st)
    res = {'written': 0, 'unreached': 0, 'kept': 0, 'failed': 0}
    finished = _write(qs, subject.name, cfg, res,
                      stop=lambda: (state(subject_id) or {}).get('stage') == 'cancelled', mode=mode) if qs else True
    st = state(subject_id) or st
    for k, v in res.items():
        st[k] = st.get(k, 0) + v
    st['done'] = min(st.get('total', 0), st.get('done', 0) + len(now))
    if not finished or st.get('stage') == 'cancelled':
        st.update(stage='cancelled', message='Stopped. ' + summary(st))
        _save(subject_id, st)
        return {'phase': 'cancelled', **res}
    if rest:
        st.update(message=f'Claude is writing model answers… ({st["done"]} of {st["total"]} done)')
        _save(subject_id, st)
        jobs.enqueue('bank_theory_answers', {'subject_id': subject_id, 'ids': rest, 'mode': mode},
                     branch_id=getattr(job, 'branch_id', None))
        return {'phase': 'next', **res}
    st.update(stage='done', message=summary(st))
    _save(subject_id, st)
    return {'phase': 'done', **res}


def summary(st):
    bits = [f"{st.get('written', 0)} model answer(s) written"]
    if st.get('unreached'):
        bits.append(f"{st['unreached']} the AI couldn't answer reliably (a missing figure or text; left as they "
                    "were, not sent again unless you choose \"Also redo the AI's\" or \"Replace all\")")
    if st.get('kept'):
        bits.append(f"{st['kept']} kept because a teacher added an answer meanwhile")
    if st.get('failed'):
        bits.append(f"{st['failed']} didn't come back even after a second try")
    return 'Done: ' + ', '.join(bits) + '.'


# ---- follow-up: a theory question saved without an answer -------------------------
def follow_up(questions):
    """Queue model answers for theory questions just added or saved without
    one. Quietly does nothing without AI or the background worker."""
    from utils import answer_ai, jobs
    if not jobs.async_enabled() or not answer_ai.config()[0]:
        return 0
    ids = [q.id for q in questions if q is not None and q.question_type == 'theory'
           and q.mock_exam_id is None and (q.section or '') != 'novel' and not (q.answer_text or '').strip()]
    for i in range(0, len(ids), FOLLOW_MAX):
        jobs.enqueue('theory_answers_follow', {'ids': ids[i:i + FOLLOW_MAX]})
    return len(ids)


def run_follow(job=None, ids=(), **_):
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import answer_ai
    ok, cfg = answer_ai.config()
    if not ok:
        return {'error': cfg}
    res = {'written': 0, 'unreached': 0, 'kept': 0, 'failed': 0}
    qs = Q.query.filter(Q.id.in_(list(ids) or [-1])).all()
    by_sub = {}
    for q in qs:
        by_sub.setdefault(q.subject_id, []).append(q)
    for sid, group in by_sub.items():
        allowed = set(eligible_ids(sid, only=[q.id for q in group]))
        send = [q for q in group if q.id in allowed and not (q.needs_image and not q.image_url)]
        subject = db.session.get(Subject, sid)
        if send and subject is not None:
            _write(send, subject.name, cfg, res)
    db.session.commit()
    return res
