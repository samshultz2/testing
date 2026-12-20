"""AI answer check for the Mock JAMB question bank.

Claude works out each objective question on its own, without being shown the
answer key, and picks an option. Then:

- it agrees with the key: the question is marked as checked, and (if asked) its
  step-by-step solution goes in "Why the answer is correct" (``explanation``);
- it picks a different option: nothing on the question changes. A "The marked
  answer is wrong" report is filed, the same as a student's, so a person
  decides. The AI's working goes in the report note;
- it can't tell (the question needs a novel, a passage or a figure it was not
  given): the question is marked "unsure" and left alone.

Solutions never replace one a member of staff wrote unless ``replace_staff``.
Only the question, its options, its passage and its figure are sent: no
student or staff data. Uses the Anthropic key from Settings → OCR (or
ANTHROPIC_API_KEY) and the model chosen for the study area's AI explanations.
"""
from __future__ import annotations

import json
import re

BATCH_SOLVE = 3              # questions per call when writing solutions
BATCH_CHECK = 6              # questions per call for an answer-only check
_TAGS = re.compile(r'<[^>]+>')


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
            "Use \\( ... \\) LaTeX for maths and units. Where it helps, add one line on the "
            "common mistake behind the most tempting wrong option. End with \"So the answer is "
            "<letter>.\" Keep it under 170 words. No headings, no markdown.")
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


def ask(questions, subject, body, solutions, cfg):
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
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=110, max_retries=1)
    max_tokens = (450 if solutions else 160) * len(questions) + 300
    kw = {}
    if thinks(cfg['model']):
        # solving takes some thought: more room, and a medium effort
        max_tokens += 8000
        kw['extra_body'] = {'output_config': {'effort': 'medium'}}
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
    try:
        got = ask(send, subject, body, solutions, cfg)
    except Exception as exc:          # network / API errors: tell the person, change nothing
        res['error'] = _friendly(exc)
        return res
    now = local_now()
    for q in send:
        r = got.get(q.id)
        key = (q.correct_option or '').strip().upper()[:1]
        valid = {L for L, v in q.options if (v or '').strip()}
        if not r or not r['answer'] or r['answer'] not in valid:
            q.ai_answer_check, q.ai_answer, q.ai_checked_at = 'unsure', None, now
            res['unsure'].append({'id': q.id})
            continue
        q.ai_answer, q.ai_checked_at = r['answer'], now
        if r['answer'] == key:
            q.ai_answer_check = 'agree'
            wrote = False
            sol = r['solution'][:3000]
            if solutions and sol and (not (q.explanation or '').strip()
                                      or q.explanation_source == 'ai' or replace_staff):
                q.explanation, q.explanation_source = sol, 'ai'
                wrote = True
                res['solutions'] += 1
            res['agree'].append({'id': q.id, 'solution': wrote})
        elif not r['confident']:
            # a different answer it isn't sure of: worth a look, flagged as unsure
            q.ai_answer_check = 'differ'
            _report(q, f"AI answer check: it thinks {r['answer']}, not {key or '?'}, but isn't sure. "
                    + r['solution'][:380])
            res['differ'].append({'id': q.id, 'ai': r['answer'], 'key': key, 'sure': False})
        else:
            q.ai_answer_check = 'differ'
            _report(q, f"AI answer check: the answer looks like {r['answer']}, not {key or '?'}. "
                    + r['solution'][:400])
            res['differ'].append({'id': q.id, 'ai': r['answer'], 'key': key, 'sure': True})
    db.session.flush()
    return res
