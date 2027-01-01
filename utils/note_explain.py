"""'Explain this': a student highlights a line or paragraph of a topic's notes
and the AI explains it in detail, the way an expert in that subject would.

- Only text that is really in the topic's notes (or its Shortcuts) is
  explained, so this can't be used as a general chatbot.
- Each explanation is kept (NoteExplanation): the same line asked again, by
  anyone, is shown at once and costs nothing.
- The AI gets the subject, the topic, the highlighted text and the paragraph
  around it. Nothing about the student goes to it.
"""
import hashlib
import re

MIN_CHARS = 3
MAX_CHARS = 1200
MAX_CONTEXT = 1500

_WORD = re.compile(r"[a-z0-9]+")
_TAG = re.compile(r"<[^>]+>")
_MD = re.compile(r"[*_#`>\[\]|]")


def _words(text):
    return _WORD.findall(str(text or '').lower())


def _norm(text):
    return ' '.join(str(text or '').split())


def note_words(subject, topic):
    """Every word in the topic's published notes and Shortcuts."""
    from utils import topic_notes as tn
    from utils import ready_notes as rn
    note = tn.note_for(subject.id, topic, published_only=True)
    raw = (note.body if note else '') + '\n' + (rn.shortcuts_for(subject, topic) or '')
    return set(_words(_MD.sub(' ', _TAG.sub(' ', raw))))


def from_notes(text, words):
    """True when the highlighted text comes from the notes. Maths that MathJax
    has drawn copies out oddly, so most words (not all) must be there."""
    got = [w for w in _words(text) if len(w) > 1]
    if not got:                              # a formula of single letters, e.g. \\( v = u + at \\) -> v, u
        got = _words(text)
    if not got:
        return False
    found = sum(1 for w in got if w in words)
    if len(got) <= 3:
        return found == len(got)
    return found >= 0.7 * len(got)


def key_for(subject_id, topic, text):
    return hashlib.sha1(('v4|%s|%s|%s' % (subject_id, _norm(topic).lower(), _norm(text).lower())).encode('utf-8')).hexdigest()


_PROMPT = """You are an experienced {subject} professional and teacher. A student preparing for JAMB, WAEC and NECO is reading the school's notes on "{topic}" and highlighted this part because they want it explained in detail:

<highlighted>
{text}
</highlighted>

The paragraph it comes from:
<paragraph>
{context}
</paragraph>

Explain what the highlighted part means, accurately and in depth, the way an expert in {subject} would, but in simple words a secondary school student understands. Use these short sections, each starting with a line "## " and its title:
## What it means
## Why it is so
## Example
## In the exam
## Easy way to remember
(In the exam: how JAMB/WAEC ask about it and the usual trap. Leave out a section only if it truly doesn't apply, except Easy way to remember, which is always given.)

Easy way to remember:
- If the highlighted part has a list (stages, properties, causes, names, steps), give a mnemonic: a short, memorable sentence or word whose first letters are the items, in the same order as the notes. Then show each letter with its item on its own bullet, e.g. "- **M** – Movement". Every item must appear and the letters must match exactly; never leave out, add or reorder items to make a mnemonic fit.
- For a single fact, rule, formula or definition, give a short catchy phrase, rhyme, comparison or picture to imagine that holds the key words or numbers, and say in one line how it links to the fact.
- Use everyday words a Nigerian secondary school student knows. Make it vivid or funny, but never wrong or rude.

Rules:
- Correct facts only. If the highlighted text is wrong or out of date, say so politely and give the correct fact.
- Explain only the highlighted part (use the paragraph for context). Don't add unrelated topics.
- Plain text with "## " headings, "- " bullet points and **bold**. No tables, no HTML.
- Maths and formulae in LaTeX inside \\( \\) or \\[ \\] only. Never use the dollar sign. Money in naira: N or ₦.
- British English. About 250 to 450 words. Start straight with the first heading: no greeting, no restating the question."""


_FORMULA = re.compile(r"\\[(\[]|=|[a-zA-Z]\s*[\^/]\s*\w|\bformula\b")


def has_formula(text):
    """The highlighted part has a formula, equation or calculation in it."""
    return bool(_FORMULA.search(str(text or '')))


_SHORTCUT = """

The highlighted part has a formula or calculation in it, so add this section just before "## Easy way to remember":
## Shortcut formula and fastest way
- What each letter stands for: every symbol in the formula (and in the shortcut formula) on its own bullet with its meaning and SI unit, e.g. "- \\(P\\) – pressure, in pascals (Pa)". Give the value of any constant (e.g. \\(g\\) = 10 m/s² in JAMB). Never leave a letter unexplained.
- The shortest form of the formula to memorise, and the formula already rearranged for each quantity JAMB can ask you to find.
- The quickest route to the answer in a multiple-choice exam, as if in a competition: a shortcut formula that skips steps, ratios or proportion instead of full working, cancelling before multiplying, a units check that rules out options, sensible rounding then picking the nearest option, or trying the options backwards, whichever is truly fastest here.
- One JAMB-style multiple-choice example (four options, A to D) solved the fast way in two to four lines, with the answer.
- Only shortcuts that are always correct for this kind of question; say plainly when a shortcut does not apply.
For this answer you may use up to about 550 words."""


def ask(subject, topic, text, context):
    """The AI's explanation (notes Markdown), or None."""
    import anthropic
    from utils.ai_tag_params import create
    from utils.study_work import _ai_cfg
    cfg = _ai_cfg()
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=90, max_retries=1)
    prompt = _PROMPT.format(subject=subject, topic=topic, text=text, context=context or text)
    if has_formula(text):
        prompt += _SHORTCUT
    resp = create(client, cfg['model'], 3000, messages=[{'role': 'user', 'content': prompt}])
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return None
    out = ''.join(getattr(b, 'text', '') or '' for b in (resp.content or [])).strip()
    return tidy(out) or None


_DD = re.compile(r"\$\$(.+?)\$\$", re.S)
_D = re.compile(r"(?<![\\\w])\$(?!\s)([^$\n]{1,200}?)(?<!\s)\$(?!\w)")


def tidy(body):
    """Dollar-sign maths (if the AI slips) becomes \\( \\) / \\[ \\]."""
    body = _DD.sub(lambda m: '\\[' + m.group(1).strip() + '\\]', str(body or ''))
    body = _D.sub(lambda m: '\\(' + m.group(1) + '\\)', body)
    return body.replace('$', '').strip()


MESSAGES = {
    'off': 'Explanations are turned off by your school.',
    'short': 'Highlight a few more words first.',
    'long': 'That is too much at once. Highlight one paragraph or less.',
    'notfound': 'Highlight words from these notes to have them explained.',
    'failed': 'Could not get an explanation just now. Please try again.',
}


def explain(student, subject, topic, text, context='', ask_fn=None):
    """{'status': 'ok', 'html', 'body', 'cached'} or {'status': <reason>, 'message'}."""
    from models import db, NoteExplanation
    from utils.study_work import ai_on
    from utils import topic_notes as tn
    text = _norm(text)[:MAX_CHARS + 1]
    topic = _norm(topic)[:200]
    if len(text) < MIN_CHARS or not _words(text):
        return _msg('short')
    if len(text) > MAX_CHARS:
        return _msg('long')
    key = key_for(subject.id, topic, text)
    row = NoteExplanation.query.filter_by(key=key).first()
    if row is not None:
        row.uses = (row.uses or 0) + 1
        db.session.commit()
        return {'status': 'ok', 'html': str(tn.render(row.body)), 'body': row.body, 'cached': True, 'id': row.id}
    words = note_words(subject, topic)
    if not from_notes(text, words):
        return _msg('notfound')
    if not ai_on():
        return _msg('off')
    context = _norm(context)[:MAX_CONTEXT]
    if context and not from_notes(context, words):
        context = ''
    try:
        body = (ask_fn or ask)(subject.name, topic, text, context)
    except Exception:
        body = None
    if not body:
        return _msg('failed')
    body = tidy(body)
    row = NoteExplanation(subject_id=subject.id, topic=topic, key=key, text=text, body=body, student_id=student.id)
    db.session.add(row)
    try:
        db.session.commit()
        rid = row.id
    except Exception:                       # someone asked the same line at the same moment
        db.session.rollback()
        other = NoteExplanation.query.filter_by(key=key).first()
        rid = other.id if other is not None else None
    return {'status': 'ok', 'html': str(tn.render(body)), 'body': body, 'cached': False, 'id': rid}


def _msg(status):
    return {'status': status, 'message': MESSAGES[status]}
