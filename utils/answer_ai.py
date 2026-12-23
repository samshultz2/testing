"""AI answer check for the Mock JAMB question bank.

Claude works out each objective question on its own, without being shown the
answer key, and picks an option. Then:

- it agrees with the key: the question is marked as checked, and (if asked) its
  step-by-step solution goes in "Why the answer is correct" (``explanation``);
- it picks a different option, or can't decide: the question is worked out
  again on its own, more carefully (a second opinion). Only when both runs
  pick the same different option is a "The marked answer is wrong" report
  filed, the same as a student's, so a person decides (the key never
  changes). If the second run agrees with the key, the question counts as
  agreed;
- otherwise (the runs disagree, or it can't tell because the question needs
  a novel, a passage or a figure it was not given) the question is marked
  "unsure" and left alone. A later run tries unsure questions again.

Solutions never name an option letter: students see the options shuffled.

Solutions never replace one a member of staff wrote unless ``replace_staff``.
Only the question, its options, its passage and its figure are sent: no
student or staff data. Uses the Anthropic key from Settings → OCR (or
ANTHROPIC_API_KEY) and the model chosen for the study area's AI explanations.
"""
from __future__ import annotations

import json
import re
import time

BATCH_SOLVE = 3              # questions per call when writing solutions
BATCH_CHECK = 6              # questions per call for an answer-only check
_TAGS = re.compile(r'<[^>]+>')
CALC_MARK = '[b]Find:[/b]'      # utils.calc_explain.MARK
DONE_MARKS = (CALC_MARK, '[b]Key idea:[/b]', '[b]Rule:[/b]')   # utils.calc_explain.DONE: either layout


def config():
    """(ok, cfg_or_error_message)."""
    from utils.study_work import _ai_cfg
    cfg = _ai_cfg()
    if not cfg.get('installed'):
        return False, 'The AI package is not installed on the server (pip install anthropic).'
    if not cfg.get('has_key'):
        return False, 'No AI key is set up. Add an Anthropic API key in Settings → OCR.'
    return True, cfg


def batch_size(solutions):
    return BATCH_SOLVE if solutions else BATCH_CHECK


def _plain(html, cap):
    t = _TAGS.sub(' ', html or '')
    t = re.sub(r'[ \t]+', ' ', t).strip()
    return t[:cap]


def skip_reason(q):
    """Why a question isn't sent at all (None = send it)."""
    if (q.question_type or 'objective') != 'objective':
        return 'theory'
    if (q.section or '') == 'novel':
        return 'novel'
    letters = [L for L, v in q.options if (v or '').strip()]
    if len(letters) < 2:
        return 'no options'
    if q.needs_image and not q.image_url:
        return 'needs a picture'
    return None


def _item(q):
    from utils.mathtext import strip_underline
    it = {'id': q.id, 'question': _plain(q.question_text, 2500),
          'options': {L: _plain(v, 400) for L, v in q.options if (v or '').strip()}}
    if q.exam_year:
        it['year'] = q.exam_year
    if q.passage is not None and (q.passage.body or '').strip():
        it['passage'] = _plain(strip_underline(q.passage.body), 3000)
    return it


def _instructions(solutions, subject, body):
    sol = ('"solution": "<step-by-step working, see below>"' if solutions
           else '"solution": "<one short sentence: the key fact, rule or calculation>"')
    parts = [
        f"You are checking a {body} {subject} past-question bank for Nigerian secondary-school students. "
        "For EACH question below, work it out yourself carefully and pick the correct option. You are "
        "not shown the answer key on purpose: solve it independently.",
        "Text marked [u]...[/u] is underlined and [b]...[/b] is bold in the original. A question's "
        "figure, when it has one, comes as an image just before the questions, labelled with its id.",
        "If the answer depends on something you were not given and cannot recall with certainty (a "
        "novel, play or poem, a passage, a figure you can't see, a table that is missing), do not "
        "guess: set \"answer\" to \"\" and \"confident\" to false. Set \"confident\" to true only when "
        "you are sure; questions with two defensible answers are not confident.",
    ]
    if solutions:
        parts.append(
            "Also write the solution a student would read under \"Why the answer is correct\": "
            "scientifically accurate, easy to understand, in short numbered steps, one step per "
            "line (\"Step 1: ...\"), with the formula or rule used and every calculation shown. "
            "Use \\( ... \\) LaTeX for maths and units. Students see the options in a shuffled "
            "order, so NEVER mention an option letter (no \"A\", \"option C\", \"(b)\") anywhere in "
            "the solution: refer to an answer by its value or wording. Where it helps, add one line "
            "on the common mistake behind the most tempting wrong answer, again by its value. End "
            "with \"So the answer is <the answer itself, e.g. 12 N or photosynthesis>.\" Keep it "
            "under 170 words. No headings, no markdown.")
    parts.append(
        "Reply with ONLY a JSON array, one object per question, in the same order: "
        '[{"id": <id>, "answer": "<letter or empty>", "confident": true or false, ' + sol + '}]')
    return '\n\n'.join(parts)


def _extract(text):
    m = re.search(r'\[.*\]', text or '', re.S)
    if not m:
        return []
    try:
        arr = json.loads(m.group(0))
    except ValueError:
        return []
    return [x for x in arr if isinstance(x, dict)]


def ask(questions, subject, body, solutions, cfg, effort='medium', timeout=80):
    """{id: {'answer','confident','solution'}} from one Claude call."""
    import anthropic
    from utils.ai_tag_params import thinks
    from utils.study_work import _image_block
    content = []
    for q in questions:
        img = _image_block(q.image_url or (q.passage.image_url if q.passage is not None else None))
        if img:
            content.append({'type': 'text', 'text': f'Figure for question id {q.id}:'})
            content.append(img)
    content.append({'type': 'text', 'text': _instructions(solutions, subject, body) + '\n\nQuestions:\n'
                    + json.dumps([_item(q) for q in questions], ensure_ascii=False)})
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=timeout, max_retries=0)
    max_tokens = (450 if solutions else 160) * len(questions) + 300
    kw = {}
    if thinks(cfg['model']):
        # solving takes thought, and the thinking shares max_tokens: too little
        # room cuts the reply off and every question in the batch comes back
        # "unsure". Capped so a plain (non-streamed) request is allowed.
        max_tokens = min(20000, max_tokens + 6000 + 3000 * len(questions))
        kw['extra_body'] = {'output_config': {'effort': effort}}
    resp = client.messages.create(model=cfg['model'], max_tokens=max_tokens,
                                  messages=[{'role': 'user', 'content': content}], **kw)
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return {}
    text = ''.join(getattr(b, 'text', '') or '' for b in (resp.content or []))
    out = {}
    for x in _extract(text):
        try:
            qid = int(x.get('id'))
        except (TypeError, ValueError):
            continue
        out[qid] = {'answer': str(x.get('answer') or '').strip().upper()[:1],
                    'confident': x.get('confident') is True,
                    'solution': str(x.get('solution') or '').strip()}
    return out


def _friendly(exc):
    name = type(exc).__name__
    if 'Authentication' in name or 'Permission' in name:
        return 'The AI key was refused. Check the Anthropic API key in Settings → OCR.'
    if 'RateLimit' in name:
        return 'The AI is busy (rate limit). Wait a minute and carry on.'
    if 'Timeout' in name or 'Connection' in name:
        return 'The AI took too long to answer. Try again.'
    if 'NotFound' in name:
        return 'The AI model chosen in the study settings is not available on this key.'
    return 'The AI check failed. Try again in a moment.'


def _report(q, note):
    """One open AI "wrong answer" report per question: a re-run updates it."""
    from models import QuestionReport
    from utils.study_work import report
    row = (QuestionReport.query.filter_by(question_id=q.id, student_id=None, reason='wrong_answer',
                                          status='open')
           .filter(QuestionReport.note.like('AI answer check:%')).first())
    if row is not None:
        row.note = note[:500]
        return row
    return report(None, q, 'wrong_answer', note)


def key_of(q):
    return (q.correct_option or '').strip().upper()[:1]


def answer_of(q, r):
    """The AI's option for ``q`` from a reply, or '' when it gave none (or one
    the question doesn't have)."""
    valid = {L for L, v in q.options if (v or '').strip()}
    return r['answer'] if r and r.get('answer') in valid else ''


def needs_second(q, r):
    """A different answer, or none: worth a second, more careful look."""
    return answer_of(q, r) != key_of(q)


def settle(questions, got, again, second, second_ran, solutions, replace_staff, res,
           missing_why='no time left for a second look'):
    """Record the verdicts. ``got`` holds each question's first reply; for the
    ids in ``again`` (those that got a second look) ``second`` holds the
    careful reply and ``second_ran`` the ids it ran for. Fills ``res``."""
    from models import db, local_now
    now = local_now()
    agreed = []
    for q in questions:
        key = key_of(q)
        r = got.get(q.id)
        a1 = answer_of(q, r)
        if q.id in again:
            r2 = second.get(q.id)
            a2 = answer_of(q, r2)
            if q.id in second_ran and a2 and a2 == key:
                r, a1 = r2, a2                          # the careful run agrees with the key
            elif q.id in second_ran and a1 and a1 == a2:
                r = {'answer': a1, 'confident': r['confident'] and r2['confident'],
                     'solution': r2['solution'] or r['solution']}
            else:
                q.ai_answer_check, q.ai_answer, q.ai_checked_at = 'unsure', None, now
                why = ('the two runs gave different answers' if q.id in second_ran and a1 and a2
                       else "it couldn't work it out" if q.id in second_ran or not a1
                       else missing_why)
                res['unsure'].append({'id': q.id, 'why': why})
                continue
        if not a1:
            q.ai_answer_check, q.ai_answer, q.ai_checked_at = 'unsure', None, now
            res['unsure'].append({'id': q.id, 'why': "it couldn't work it out"})
            continue
        q.ai_answer, q.ai_checked_at = r['answer'], now
        if r['answer'] == key:
            q.ai_answer_check = 'agree'
            wrote = False
            sol = (r.get('solution') or '')[:3000]
            # a calculation explanation (utils.calc_explain) is kept: the answer
            # check's numbered steps never overwrite it, even with replace_staff
            calc = any(m in (q.explanation or '') for m in DONE_MARKS)
            if solutions and sol and not calc and (not (q.explanation or '').strip()
                                                   or q.explanation_source == 'ai' or replace_staff):
                q.explanation, q.explanation_source = sol, 'ai'
                wrote = True
                res['solutions'] += 1
            res['agree'].append({'id': q.id, 'solution': wrote})
            if solutions:
                agreed.append(q)
        elif not r['confident']:
            # a different answer it isn't sure of: worth a look, flagged as unsure
            q.ai_answer_check = 'differ'
            _report(q, f"AI answer check: worked out twice, it thinks {r['answer']}, not {key or '?'}, but isn't sure. "
                    + (r.get('solution') or '')[:380])
            res['differ'].append({'id': q.id, 'ai': r['answer'], 'key': key, 'sure': False})
        else:
            q.ai_answer_check = 'differ'
            _report(q, f"AI answer check: worked out twice, the answer looks like {r['answer']}, not {key or '?'}. "
                    + (r.get('solution') or '')[:400])
            res['differ'].append({'id': q.id, 'ai': r['answer'], 'key': key, 'sure': True})
    db.session.flush()
    _calc_follow(agreed)
    return res


def _calc_follow(questions):
    """Calculation questions get their explanation in the calculation layout
    (utils.calc_explain), written in the background after this."""
    if not questions:
        return
    try:
        from utils import calc_explain
        calc_explain.follow_up(questions)
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning('calc follow-up not queued: %s', type(exc).__name__)


def check(questions, subject, body='JAMB', solutions=False, replace_staff=False):
    """Check a batch. Returns {'agree': [...], 'differ': [...], 'unsure': [...],
    'skipped': [...], 'solutions': n, 'error': str|None}; each list holds
    {'id', ...}. The caller commits."""
    from models import db, local_now
    res = {'agree': [], 'differ': [], 'unsure': [], 'skipped': [], 'solutions': 0, 'error': None}
    send = []
    for q in questions:
        why = skip_reason(q)
        if why:
            res['skipped'].append({'id': q.id, 'why': why})
        else:
            send.append(q)
    if not send:
        return res
    ok, cfg = config()
    if not ok:
        res['error'] = cfg
        return res
    started = time.monotonic()
    try:
        got = ask(send, subject, body, solutions, cfg)
    except Exception as exc:          # network / API errors: tell the person, change nothing
        res['error'] = _friendly(exc)
        return res

    # Second opinion: a question it got "wrong" or couldn't decide is worked
    # out again on its own at a higher effort, so one off run never files a
    # report. Kept inside the request's time limit (the web server stops a
    # request after 120 s); without time or on an error they stay "unsure".
    again = [q for q in send if needs_second(q, got.get(q.id))]
    second, second_ran = {}, set()
    for q in again:
        left = 108 - (time.monotonic() - started)
        if left < 25:
            break
        try:
            second.update(ask([q], subject, body, solutions, cfg, effort='high', timeout=min(70, left - 5)))
            second_ran.add(q.id)
        except Exception:
            break
    settle(send, got, {q.id for q in again}, second, second_ran, solutions, replace_staff, res)
    db.session.flush()
    return res


# ---- accepting the AI's answer from the reported questions ----------------
_PICK = re.compile(r'(?:looks like|thinks)\s+([A-E])\b')


def suggested(q, reports=()):
    """The option the AI says is right for a reported question, or ''. From
    the answer check (``ai_answer``) or, failing that, an AI report's note
    ("the answer looks like C, not B")."""
    valid = {L for L, v in q.options if (v or '').strip()}
    key = key_of(q)
    pick = (q.ai_answer or '').strip().upper()[:1] if q.ai_answer_check == 'differ' else ''
    if not pick:
        for r in reports:
            if r.student_id is None and r.reason == 'wrong_answer' and r.note:
                m = _PICK.search(r.note)
                if m:
                    pick = m.group(1)
                    break
    return pick if pick in valid and pick != key else ''


def accept(q, letter, subject_name, body='JAMB'):
    """Make ``letter`` the key and have the AI write "Why the answer is
    correct" for it (see ``accept_many``). Returns (solution_written, note)."""
    return accept_many([(q, letter)], subject_name, body)[q.id]


def accept_many(pairs, subject_name, body='JAMB'):
    """Make each question's chosen letter its key and have the AI write "Why
    the answer is correct" in one call (worked out blind, as always: a
    solution is only kept when the AI lands on the same answer). The old
    explanation argued for the old key, so it goes either way.
    Returns {id: (solution_written, note)}. The caller commits and closes
    the reports."""
    from models import local_now
    now = local_now()
    for q, letter in pairs:
        q.correct_option = letter
        q.explanation, q.explanation_source = None, None
        q.ai_answer, q.ai_checked_at, q.ai_answer_check = letter, now, 'agree'
    out = {}
    ok, cfg = config()
    if not ok:
        return {q.id: (False, cfg) for q, _ in pairs}
    try:
        got = ask([q for q, _ in pairs], subject_name, body, True, cfg, effort='high', timeout=100)
    except Exception as exc:
        return {q.id: (False, _friendly(exc)) for q, _ in pairs}
    for q, letter in pairs:
        r = got.get(q.id)
        sol = (r or {}).get('solution', '')[:3000]
        if answer_of(q, r) == letter and sol:
            q.explanation, q.explanation_source = sol, 'ai'
            out[q.id] = (True, '')
        else:
            out[q.id] = (False, "the AI didn't land on the same answer this time, so no solution was written")
    return out     # the caller closes the reports, commits, then calls _calc_follow
