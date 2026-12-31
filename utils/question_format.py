"""Students fix a question's formatting from the report dialog.

A student who sees broken maths or symbols taps "Fix the formatting". Claude is
sent the question and its options (no student data, no answer key) and asked to
change the formatting only: maths into \\( \\) or \\[ \\], nothing else. Before the
student even sees it, the server checks the new version itself (``safe``):

- every number is still there, the same number of times;
- the words are the same once the formatting is taken out;
- the same options, and the maths markers are balanced, with no ``$``.

Only a version that passes is shown, side by side with the old one. The
student's "Yes, that's right" saves it for everyone; "Still wrong" files a
normal report. Every saved fix keeps the old version (QuestionFormatFix), and
staff can undo it from Reported questions → Formatting fixed. The answer key,
pictures and explanations are never touched. Questions with a picture or a
table are not sent: they become a normal report.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter

LETTERS = 'ABCDE'

# Greek letters typed as characters: compared by name, so \theta matches θ
_GREEK = {'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta', 'ε': 'epsilon', 'θ': 'theta', 'λ': 'lambda',
          'μ': 'mu', 'π': 'pi', 'ρ': 'rho', 'σ': 'sigma', 'τ': 'tau', 'φ': 'phi', 'ω': 'omega', 'Ω': 'omega',
          'Δ': 'delta', 'Σ': 'sigma', 'Φ': 'phi'}
_CMD = re.compile(r'\\([A-Za-z]+)')
_WORD = re.compile(r'[A-Za-z]{3,}')
_NUM = re.compile(r'\d+')


def snapshot(q):
    opts = {}
    for L in LETTERS:
        v = getattr(q, 'option_' + L.lower(), None)
        if v not in (None, ''):
            opts[L] = v
    return {'text': q.question_text or '', 'options': opts}


def skip_reason(q):
    """Why a question can't be sent, or ''. A picture can't be checked from text,
    and tables are laid out by their own rules."""
    if q.question_type == 'theory':
        return 'theory'
    if q.image_url or (q.passage is not None and q.passage.image_url):
        return 'picture'
    texts = [q.question_text or ''] + list(snapshot(q)['options'].values())
    if any('\\begin{tabular' in t or '[table]' in t.lower() or '<table' in t.lower() or '[img' in t.lower() for t in texts):
        return 'table'
    from models import QuestionTemplate
    if QuestionTemplate.query.filter_by(question_id=q.id, status='ok').first() is not None:
        return 'variant'            # shown with new numbers from its template: a teacher edits both
    return ''


# ---- the safety check ---------------------------------------------------------
def _norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))           # ² -> 2, ½ -> 1⁄2, ﬁ -> fi
    return ''.join(' %s ' % _GREEK[c] if c in _GREEK else c for c in s)


def _numbers(s):
    return Counter(_NUM.findall(_norm(s)))


def _words(s, allowed_cmds=frozenset()):
    """Words of 3+ letters outside LaTeX commands. A command whose name is a word
    of the old text (\\theta for "theta") counts as that word."""
    s = _norm(s)
    out = Counter()
    for m in _CMD.finditer(s):
        name = m.group(1).lower()
        if name in allowed_cmds:
            out[name] += 1
    s = _CMD.sub(' ', s)
    s = re.sub(r'\[/?[a-z]+\]', ' ', s)                        # [b] [i] [br] marks
    for w in _WORD.findall(s):
        out[w.lower()] += 1
    return out


def _balanced(s):
    s = str(s or '')
    return (s.count('\\(') == s.count('\\)') and s.count('\\[') == s.count('\\]') and '$' not in s
            and s.count('{') == s.count('}'))


def safe(before, after):
    """'' when ``after`` changes only formatting, else why not."""
    if set(after.get('options') or {}) != set(before['options']):
        return 'options changed'
    pairs = [(before['text'], after.get('text') or '')] + [(before['options'][L], (after['options'] or {}).get(L) or '')
                                                          for L in before['options']]
    for old, new in pairs:
        if not new.strip():
            return 'something was left empty'
        if not _balanced(new):
            return 'maths markers do not match'
        if _numbers(old) != _numbers(new):
            return 'a number changed'
        old_w = _words(old)
        if _words(new, frozenset(old_w)) != old_w:
            return 'the wording changed'
        if len(new) > 3 * len(old) + 60:
            return 'much longer than before'
    return ''


# ---- asking Claude --------------------------------------------------------------
_PROMPT = """You tidy the formatting of one exam question so its maths and symbols display properly.

The question and its options are below as JSON. Some maths may be typed as plain text (x2 for x squared, 1/2, sqrt(3), H2SO4, 10^-3) or with broken markup.

Rules:
- Change FORMATTING ONLY. Keep every word, every number and the meaning exactly as they are. Do not correct, reword, translate, add or remove anything.
- Write maths, units with powers, chemical formulas and symbols in LaTeX inside \\( ... \\) (inline) or \\[ ... \\] (display). Never use $.
- Keep plain words outside the LaTeX. Keep [b] [i] [br] marks as they are.
- Chemistry and physics symbols: element letters upright with \\text{ }. An atomic number goes at the bottom left and a mass number at the top left, written after an empty {} so they sit against the symbol: \\( {}_{20}\\text{Q} \\), \\( {}^{23}_{11}\\text{Na} \\), \\( {}^{4}_{2}\\text{He} \\). Charges at the top right: \\( \\text{Fe}^{3+} \\). Work out from the question, the options and the background whether a number by a symbol is an atomic number (bottom left), a mass number (top left), a count in a formula (bottom right, H₂O) or a power (top right); a question about reactivity, electron arrangement, groups or periods with one number per element usually gives atomic numbers.
- Never guess. If you can't tell what a number or symbol means, leave that question unchanged and reply with "changed": false.
- The background below (subject, topic, correct answer, explanation) is only to help you understand what each symbol and number means, e.g. whether 20 is an atomic number, a mass number, a subscript in a formula or a power. Never change the question or options to match it, never add the answer, and never copy anything from it.
- If it already displays properly, return it unchanged with "changed": false.

Reply with JSON only, no other text:
{"changed": true|false, "text": "<question>", "options": {"A": "...", "B": "..."}}

"""


def _parse(text):
    text = (text or '').strip()
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except ValueError:
        return None
    if not isinstance(obj, dict) or not isinstance(obj.get('options'), dict):
        return None
    return {'changed': obj.get('changed') is not False, 'text': str(obj.get('text') or ''),
            'options': {str(k).strip().upper()[:1]: str(v) for k, v in obj['options'].items()}}


def context_of(q):
    """Background for the AI (question content only): what the symbols are about."""
    from utils.mathtext import plain_preview
    subj = getattr(q, 'subject', None)
    return {'subject': getattr(subj, 'name', '') or '', 'topic': q.topic or '',
            'correct_answer': (q.correct_option or '').upper(),
            'explanation': plain_preview(q.explanation or '', limit=1500)}


def ask(before, context=None):
    """Claude's formatted version, or None."""
    import anthropic
    from utils.ai_tag_params import create
    from utils.study_work import _ai_cfg
    cfg = _ai_cfg()
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=60, max_retries=0)
    resp = create(client, cfg['model'], 1500, messages=[{'role': 'user', 'content': _PROMPT
               + ('\nBackground (for understanding only):\n' + json.dumps(context, ensure_ascii=False) + '\n' if context else '')
               + '\nQuestion:\n' + json.dumps(before, ensure_ascii=False)}])
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return None
    return _parse(''.join(getattr(b, 'text', '') or '' for b in (resp.content or [])))


# ---- the flow --------------------------------------------------------------------
def html_of(snap):
    from utils.mathtext import question_html
    return {'text': str(question_html(snap['text'])),
            'options': [{'letter': L, 'html': str(question_html(v))} for L, v in snap['options'].items()]}


def _call(fn, before, context):
    import inspect
    try:
        two = len(inspect.signature(fn).parameters) >= 2
    except (TypeError, ValueError):
        two = False
    return fn(before, context) if two else fn(before)


def tried_before(question_id):
    """The question's last fixer run, or None. Each question goes to the AI once
    only, whoever asks; after that it can only be reported. A run where the AI
    gave no answer at all (it couldn't be reached) doesn't count."""
    from models import QuestionFormatFix
    return (QuestionFormatFix.query.filter(QuestionFormatFix.question_id == question_id,
                                           db_or_none(QuestionFormatFix.note))
            .order_by(QuestionFormatFix.id.desc()).first())


def db_or_none(col):
    from sqlalchemy import or_
    return or_(col.is_(None), col != NO_ANSWER)


NO_ANSWER = 'no answer'


def propose(student, q, ask_fn=None):
    """{'status': ...}. 'preview' carries the fix id and both versions (as HTML);
    'already' when an earlier fix is the question as it is now; 'same' when it
    already looks right; 'unsafe' when the AI's version changed more than the
    formatting; 'tried' when the question went to the AI before (it can then
    only be reported); 'picture'/'table'/'theory', 'off', 'failed'."""
    from models import db, QuestionFormatFix
    from utils.study_work import ai_on
    why = skip_reason(q)
    if why:
        return {'status': why}
    now = snapshot(q)
    prev = tried_before(q.id)
    if prev is not None:
        if prev.status == 'applied' and json.loads(prev.after or 'null') == now:
            return {'status': 'already', 'now': html_of(now)}
        if prev.status == 'proposed' and prev.student_id == student.id and json.loads(prev.before) == now:
            # the same student closed the box before answering: show it again (no new AI call)
            return {'status': 'preview', 'fix_id': prev.id, 'before': html_of(now), 'after': html_of(json.loads(prev.after))}
        return {'status': 'tried'}
    if not ai_on():
        return {'status': 'off'}
    row = QuestionFormatFix(question_id=q.id, student_id=student.id, before=json.dumps(now, ensure_ascii=False))
    try:
        got = _call(ask_fn or ask, now, context_of(q))
    except Exception:
        got, row.note = None, NO_ANSWER          # the AI couldn't be reached: it may be tried again
    db.session.add(row)
    if got is None:
        row.status = 'failed'
        db.session.commit()
        return {'status': 'failed'}
    after = {'text': got['text'], 'options': got['options']}
    if not got['changed'] or after == now:
        row.status = 'same'
        db.session.commit()
        return {'status': 'same'}
    why = safe(now, after)
    row.after = json.dumps(after, ensure_ascii=False)
    if why:
        row.status, row.note = 'unsafe', why
        db.session.commit()
        return {'status': 'unsafe'}
    row.status = 'proposed'
    db.session.commit()
    return {'status': 'preview', 'fix_id': row.id, 'before': html_of(now), 'after': html_of(after)}


def _apply(q, snap):
    q.question_text = snap['text']
    for L, v in snap['options'].items():
        setattr(q, 'option_' + L.lower(), v)      # saved copies clear themselves (bank_cache)


def accept(student, fix_id):
    """Save a previewed fix. False when it isn't this student's, or the question
    changed since (a teacher edited it): then nothing is saved."""
    from models import db, QuestionFormatFix, MockJAMBQuestion, local_now
    row = db.session.get(QuestionFormatFix, fix_id)
    if row is None or row.student_id != student.id or row.status != 'proposed':
        return False
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if q is None or snapshot(q) != json.loads(row.before):
        row.status = 'stale'
        db.session.commit()
        return False
    _apply(q, json.loads(row.after))
    row.status, row.applied_at = 'applied', local_now()
    db.session.commit()
    return True


def reject(student, fix_id, note='', reason='broken_text'):
    """"Still wrong": nothing changes; a normal report goes to the teachers."""
    from models import db, QuestionFormatFix, MockJAMBQuestion
    from utils.study_work import report
    row = db.session.get(QuestionFormatFix, fix_id)
    if row is None or row.student_id != student.id or row.status != 'proposed':
        return False
    row.status = 'rejected'
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if q is not None:
        report(student, q, reason if reason in ('broken_text', 'broken_options') else 'broken_text', ('Tried "Fix the formatting"; still wrong. ' + (note or '')).strip()[:500])
    db.session.commit()
    return True


def undo(fix_id, user_id=None):
    """Staff: put the question back as it was before this fix (only while it is
    still the question's current version)."""
    from models import db, QuestionFormatFix, MockJAMBQuestion, local_now
    row = db.session.get(QuestionFormatFix, fix_id)
    if row is None or row.status != 'applied':
        return False
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if q is None or snapshot(q) != json.loads(row.after):
        return False
    _apply(q, json.loads(row.before))
    row.status, row.undone_at, row.undone_by = 'undone', local_now(), user_id
    db.session.commit()
    return True


MESSAGES = {
    'picture': 'This question has a picture, so it can\'t be fixed here. Send a report and your teachers will fix it.',
    'table': 'This question has a table, so it can\'t be fixed here. Send a report and your teachers will fix it.',
    'variant': 'This question comes with changing numbers, so it can\'t be fixed here. Send a report instead.',
    'theory': 'Theory questions can\'t be fixed here. Send a report instead.',
    'off': 'Your school has not turned on AI help. Send a report instead.',
    'tried': 'This question has been through the fixer already. Send a report and your teachers will fix it.',
    'failed': 'Could not fix it right now. Send a report instead.',
    'unsafe': 'The fix changed more than the formatting, so it was not used. Send a report and your teachers will check it.',
    'same': 'This question already looks right to the checker. If it still looks wrong to you, send a report.',
    'already': 'This question was fixed already. Here is how it looks now.',
}


def respond(student, q, action, fix_id=None, note='', ask_fn=None, reason='broken_text'):
    """The JSON reply shared by the app and the website."""
    if action == 'propose':
        r = propose(student, q, ask_fn=ask_fn)
        r['message'] = MESSAGES.get(r['status'], '')
        return r
    try:
        fix_id = int(fix_id)
    except (TypeError, ValueError):
        return {'status': 'none', 'message': 'Fix not found.'}
    if action == 'accept':
        if accept(student, fix_id):
            return {'status': 'applied', 'message': 'Thanks, it is fixed for everyone.'}
        return {'status': 'stale', 'message': 'The question changed while you were looking. Open it again.'}
    if reject(student, fix_id, note, reason):
        return {'status': 'reported', 'message': 'Thanks, your teachers will check this question.'}
    return {'status': 'none', 'message': 'Fix not found.'}
