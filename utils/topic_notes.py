"""Topic notes for students: a short lesson per subject topic, written from
that topic's past questions and their answer keys.

Two layers:
* "Past questions" — free and always available: the topic's past questions
  with the right answer (and any explanation), straight from the bank.
* "Lesson" — written once by Claude from those questions (what they test, a
  few worked examples, the common traps), saved as a draft; a teacher reads,
  edits and publishes it. Students only ever see published lessons.

Novel questions are never sent to the AI (it hasn't read the set text).
"""
import re

from markupsafe import Markup, escape
from sqlalchemy import func

MAX_QUESTIONS = 60          # past questions sent to the AI for one topic
FACTS_LIMIT = 80            # past questions shown on the student page
NOTE_JOB = 'topic_notes'


# ---- topics and their questions --------------------------------------------
def topic_counts(subject_id):
    """[(topic, questions)] for a subject's objective bank questions, by the
    labels students see (coded syllabus names where there are codes)."""
    from models import MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    from utils.study import usable
    maps, coded = label_maps({subject_id})
    counts = {}
    base = usable(subject_id).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'),
                                     (Q.section.is_(None)) | (Q.section != 'novel'))
    for code, topic, sub, n in (base.with_entities(Q.syllabus_item_code, Q.topic, Q.subtopic, func.count(Q.id))
                                .group_by(Q.syllabus_item_code, Q.topic, Q.subtopic).all()):
        t, _s = label(subject_id, code, topic, sub, maps, coded)
        if t and t != NOT_CODED:
            counts[t] = counts.get(t, 0) + n
    return sorted(counts.items(), key=lambda kv: kv[0].lower())


def topic_questions(subject_id, topic, limit=None):
    """The topic's objective past questions (newest papers first), no novel."""
    from models import MockJAMBQuestion as Q
    from routes.mock_jamb import _bank_query_filter
    from utils.study import usable
    from utils import english_notes
    own = english_notes.questions_query(subject_id, topic, usable(subject_id).filter(
        (Q.question_type.is_(None)) | (Q.question_type != 'theory')))
    base = own if own is not None else _bank_query_filter(subject_id, topic=topic, qtype='objective')(usable(subject_id))
    base = base.filter((Q.section.is_(None)) | (Q.section != 'novel'))
    rows = base.order_by(Q.exam_year.desc(), Q.id.desc())
    return rows.limit(limit).all() if limit else rows.all()


def facts(subject_id, topic, limit=FACTS_LIMIT):
    """Past questions with their right answers, for the student page (repeats
    of the same question shown once)."""
    from utils.mathtext import question_html
    out, seen = [], set()
    for q in topic_questions(subject_id, topic):
        key = re.sub(r'\W+', '', (q.question_text or '').lower())[:160]
        if key in seen:
            continue
        seen.add(key)
        right = dict(q.options).get((q.correct_option or '').upper())
        if not right:
            continue
        out.append({'id': q.id, 'html': str(question_html(q.question_text)),
                    'answer': str(question_html(right)), 'letter': (q.correct_option or '').upper(),
                    'why': str(question_html(q.explanation)) if q.explanation else '',
                    'image': q.image_url or '', 'year': q.exam_year or '', 'body': q.exam_body or ''})
        if len(out) >= limit:
            break
    return out


# ---- notes ------------------------------------------------------------------
def note_for(subject_id, topic, published_only=False):
    from models import TopicNote
    from utils import english_notes
    english_notes.ensure(subject_id)
    q = TopicNote.query.filter_by(subject_id=subject_id, topic=topic)
    if published_only:
        q = q.filter_by(status='published')
    return q.first()


def notes_by_topic(subject_id):
    from models import TopicNote
    from utils import english_notes
    english_notes.ensure(subject_id)
    return {n.topic: n for n in TopicNote.query.filter_by(subject_id=subject_id).all()}


def is_outdated(note, count):
    """Many questions added since the note was written."""
    if not note or not note.body:
        return False
    base = note.question_count or 0
    return count - base >= max(10, round(base * 0.25))


# ---- a small, safe Markdown renderer ---------------------------------------
# A note may hold a second part after this line on its own: "Easy ways to
# remember" (memory tricks). Pages with tabs show it as its own tab; anywhere
# else it follows the notes under its own heading. TRICKS_HTML marks the join
# in rendered HTML so the app can split it too.
TRICKS = '=== Easy ways to remember ==='
TRICKS_HTML = '<!--tn-tricks-->'
TRICKS_TITLE = 'Easy ways to remember'
_STEP_LINE = re.compile(r"^=+[ \t]*step[ \t]*:[ \t]*(.+?)[ \t]*=+$", re.I)
_TRICKS_LINE = re.compile(r"^[ \t]*=+[ \t]*easy ways to remember[ \t]*=+[ \t]*$", re.I | re.M)


def split(body):
    """(notes, memory tricks) of a note body; tricks '' when there are none."""
    parts = _TRICKS_LINE.split(str(body or ''), maxsplit=1)
    return parts[0].strip(), (parts[1].strip() if len(parts) > 1 else '')


def render_parts(body):
    """(notes HTML, tricks HTML) for pages that show them as tabs."""
    a, b = split(body)
    return _render(a), _render(b)
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITAL = re.compile(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])")


def _inline(text):
    t = str(escape(text))
    t = _BOLD.sub(r"<b>\1</b>", t)
    return _ITAL.sub(r"<i>\1</i>", t)


def render(body):
    """Notes Markdown → HTML: ## / ### headings, - and 1. lists, **bold**,
    *italic*, paragraphs. Everything is escaped first; \\( maths \\) is left for
    MathJax. Memory tricks (after the TRICKS line) follow under their own
    heading, after TRICKS_HTML."""
    a, b = split(body)
    if not b:
        return _render(a)
    return Markup('%s\n%s\n<h3 class="tn-tricks-h">🧠 %s</h3>\n%s' % (_render(a), TRICKS_HTML, TRICKS_TITLE, _render(b)))


def _render(body):
    if not body:
        return Markup('')
    out, para, lst = [], [], None

    def flush_para():
        if para:
            out.append('<p>%s</p>' % ' '.join(_inline(x) for x in para))
            para.clear()

    def close_list():
        nonlocal lst
        if lst:
            out.append('</%s>' % lst)
            lst = None

    step = 0
    for raw in str(body).replace('\r', '').split('\n'):
        line = raw.rstrip()
        s = line.strip()
        if not s:
            flush_para(); close_list()
            continue
        st = _STEP_LINE.match(s)
        if st:                                   # "=== Step: … ===" (Learn in steps) → a small divider
            flush_para(); close_list()
            step += 1
            out.append('<div class="tn-step-h" style="margin:1.4rem 0 .5rem;padding:.35rem .7rem;border-radius:999px;'
                       'background:#ede9fe;color:#5b21b6;font-weight:800;font-size:.82rem;display:inline-block">'
                       'Step %d · %s</div>' % (step, _inline(st.group(1))))
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            flush_para(); close_list()
            level = 3 if len(m.group(1)) <= 2 else 4
            out.append('<h%d>%s</h%d>' % (level, _inline(m.group(2)), level))
            continue
        m = re.match(r"^[-*•]\s+(.*)$", s)
        n = re.match(r"^\d+[.)]\s+(.*)$", s)
        if m or n:
            flush_para()
            kind = 'ul' if m else 'ol'
            if lst != kind:
                close_list()
                out.append('<%s>' % kind)
                lst = kind
            out.append('<li>%s</li>' % _inline((m or n).group(1)))
            continue
        close_list()
        para.append(s)
    flush_para(); close_list()
    return Markup('\n'.join(out))


# ---- writing notes with Claude ---------------------------------------------
def ai_ready():
    from utils.study_work import _ai_cfg
    cfg = _ai_cfg()
    return bool(cfg['installed'] and cfg['has_key'])


def _prompt(subject_name, topic, qs):
    from utils.mathtext import strip_underline
    lines = []
    for k, q in enumerate(qs, 1):
        opts = ' | '.join('%s. %s' % (L, strip_underline(v)) for L, v in q.options if v)
        key = (q.correct_option or '').upper()
        right = dict(q.options).get(key, '')
        item = 'Q%d (%s %s): %s\n   Options: %s\n   Answer: %s. %s' % (
            k, q.exam_body or 'JAMB', q.exam_year or '', strip_underline(q.question_text or '')[:600],
            opts[:500], key, strip_underline(right or ''))
        if q.explanation:
            item += '\n   Why: ' + strip_underline(q.explanation)[:400]
        lines.append(item)
    return (
        "You are writing revision notes for Nigerian secondary-school students preparing for JAMB (UTME) "
        "%(subject)s. The topic is \"%(topic)s\". Below are %(n)d past exam questions on this topic, each with "
        "its correct answer.\n\n"
        "Write notes that teach exactly what these questions test. Rules:\n"
        "- Base every point on what the questions test. You may state the standard textbook fact, rule, "
        "definition or formula needed to answer them, but stay within the JAMB syllabus.\n"
        "- Do not invent figures, dates, names or examples that are not standard textbook knowledge.\n"
        "- If a marked answer looks wrong to you, leave that point out rather than teach it.\n"
        "- Plain English for 16-year-olds. Maths and formulas in \\( ... \\) LaTeX.\n\n"
        "Use exactly this Markdown layout (no tables, no other sections):\n"
        "## Key ideas\n"
        "### <a sub-topic>\n- <one clear fact, rule or definition per bullet>\n"
        "(as many sub-topics as the questions cover)\n"
        "## Worked examples\n"
        "1. <2–3 of the questions above, briefly restated, solved step by step, ending with the answer>\n"
        "## Common traps\n- <3–6 tempting wrong answers from the questions and why they are wrong>\n"
        "## Quick revision\n- <5–10 one-line facts to memorise>\n\n"
        "Keep it under 900 words.\n\nQuestions:\n%(qs)s" % {
            'subject': subject_name, 'topic': topic, 'n': len(qs), 'qs': '\n'.join(lines)})


def write_note(subject_id, topic, by=None, client=None):
    """Ask Claude for this topic's notes and save them as a draft (a published
    note goes back to draft so a teacher checks the new version). Returns the
    TopicNote (with ``error`` set when it couldn't be written)."""
    from models import db, Subject, TopicNote
    from utils.study_work import _ai_cfg
    subject = db.session.get(Subject, subject_id)
    note = note_for(subject_id, topic)
    if note is None:
        note = TopicNote(subject_id=subject_id, topic=topic[:150], status='draft', source='ai')
        db.session.add(note)
    qs = topic_questions(subject_id, topic, limit=MAX_QUESTIONS)
    count = len(topic_questions(subject_id, topic))
    if not qs:
        note.error = 'No past questions on this topic.'
        db.session.commit()
        return note
    cfg = _ai_cfg()
    if not (cfg['installed'] and cfg['has_key']):
        note.error = 'No Anthropic API key — add it in Settings first.'
        db.session.commit()
        return note
    try:
        if client is None:
            import anthropic
            client = anthropic.Anthropic(api_key=cfg['key'])
        from utils.ai_tag_params import create
        resp = create(client, cfg['model'], 4000, messages=[{
            'role': 'user', 'content': _prompt(subject.name if subject else '', topic, qs)}])
        text = ''.join(getattr(b, 'text', '') for b in (resp.content or [])).strip()
        if getattr(resp, 'stop_reason', None) == 'max_tokens' or '## Key ideas' not in text:
            raise ValueError('the notes came back incomplete')
    except Exception as e:  # noqa: BLE001
        note.error = ("Couldn't write the notes: %s" % e)[:300]
        db.session.commit()
        return note
    note.body = text[text.index('## Key ideas'):]
    note.status, note.source, note.error = 'draft', 'ai', None
    note.question_count = count
    note.updated_by = by
    db.session.commit()
    return note


def run_notes_job(job, subject_id=None, topics=None, only_missing=True, by=None):
    """Background job: write notes for a subject's topics (those without notes,
    or the ones listed), committing progress as it goes."""
    from models import db
    pending = list(topics or [t for t, _n in topic_counts(subject_id)])
    if only_missing and not topics:
        have = {t for t, n in notes_by_topic(subject_id).items() if n.body}
        pending = [t for t in pending if t not in have]
    job.total, job.progress = len(pending), 0
    db.session.commit()
    written = failed = 0
    for t in pending:
        n = write_note(subject_id, t, by=by)
        written, failed = (written + 1, failed) if not n.error else (written, failed + 1)
        job.progress += 1
        job.message = '%d of %d topics · %d written%s' % (job.progress, job.total, written,
                                                          (' · %d failed' % failed) if failed else '')
        db.session.commit()
    return {'written': written, 'failed': failed}
