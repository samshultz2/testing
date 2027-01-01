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
    from utils.mathtext import question_html as _qh
    from utils.math_wrap import breakable

    def question_html(v):                        # long formulas break nicely on a phone
        return breakable(str(_qh(v)))
    out, seen = [], set()
    for q in topic_questions(subject_id, topic):
        key = re.sub(r'\W+', '', (q.question_text or '').lower())[:160]
        if key in seen:
            continue
        seen.add(key)
        right = dict(q.options).get((q.correct_option or '').upper())
        if not right:
            continue
        opts = [(L, v) for L, v in q.options if v]
        opts_html = ''.join('<div class="pq-opt"><b>%s.</b> %s</div>' % (L, question_html(v)) for L, v in opts)
        out.append({'id': q.id, 'html': str(question_html(q.question_text)) + (
                        '<div class="pq-opts" style="margin:6px 0 2px">%s</div>' % opts_html if opts_html else ''),
                    'options': [{'letter': L, 'html': str(question_html(v))} for L, v in opts],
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


# ``X_L``, ``I_rms``, ``C_(b)``: a subscript Unicode has no letter for, shown as
# <sub>; \( maths \) is left alone for MathJax.
_NSUB = re.compile(r"(?<![A-Za-z])([A-Za-z][0-9₀-₉ₐ-ₜ]?)_(?:\(([^()\s]{1,10})\)|([a-z0-9]{1,5}|[A-Z]{1,2})(?![A-Za-z0-9(]))")
_MATHS = re.compile(r"(\\\(.*?\\\)|\\\[.*?\\\])", re.S)


def _subs(t):
    if '_' not in t:
        return t
    parts = _MATHS.split(t)
    return ''.join(p if i % 2 else _NSUB.sub(lambda m: '%s<sub>%s</sub>' % (m.group(1), m.group(2) or m.group(3)), p)
                   for i, p in enumerate(parts))


def _inline(text):
    t = _subs(str(escape(text)))
    t = _BOLD.sub(r"<b>\1</b>", t)
    t = t.replace('[u]', '<u>').replace('[/u]', '</u>')
    return _ITAL.sub(r"<i>\1</i>", t)


def render_checked(body, subject_id, topic, qs=None):
    """``render`` with a quick check (real past questions) after each lesson
    section; the memory tricks are left as they are."""
    a, b = split(body)
    lesson = _checked(_render(a), subject_id, topic, qs)
    if not b:
        return Markup(lesson)
    return Markup('%s\n%s\n<h3 class="tn-tricks-h">🧠 %s</h3>\n%s' % (lesson, TRICKS_HTML, TRICKS_TITLE, _render(b)))


def render_parts_checked(body, subject_id, topic, qs=None):
    """``render_parts`` with the quick checks in the lesson part."""
    a, b = split(body)
    return Markup(_checked(_render(a), subject_id, topic, qs)), _render(b)


def _checked(html, subject_id, topic, qs=None):
    """Lesson HTML with 'asked N times' tags on its most-tested lines, then a
    quick check after each section (both from the topic's past questions)."""
    from utils import asked_tags, quick_check
    if qs is None:
        try:
            qs = topic_questions(subject_id, topic, limit=400)
        except Exception:
            qs = []
    return quick_check.add(asked_tags.add(html, qs), subject_id, topic, qs)


def render(body):
    """Notes Markdown → HTML: ## / ### headings, - and 1. lists, **bold**,
    *italic*, paragraphs. Everything is escaped first; \\( maths \\) is left for
    MathJax. Memory tricks (after the TRICKS line) follow under their own
    heading, after TRICKS_HTML."""
    a, b = split(body)
    if not b:
        return _render(a)
    return Markup('%s\n%s\n<h3 class="tn-tricks-h">🧠 %s</h3>\n%s' % (_render(a), TRICKS_HTML, TRICKS_TITLE, _render(b)))


# Look of rendered notes. Colours are see-through tints over whatever is
# behind them, so the same rules read well on the light website, the app's
# light page and its dark page.
NOTES_CSS = (
    '<style>'
    '.tn-doc{line-height:1.65}'
    '.tn-doc h3{margin:1.7rem 0 .55rem;padding-left:.6rem;border-left:4px solid #6366f1;font-size:1.08em;line-height:1.35}'
    '.tn-doc h4{margin:1.25rem 0 .45rem;font-size:1em}'
    '.tn-doc p{margin:.55rem 0 .75rem}'
    '.tn-doc ul,.tn-doc ol{margin:.4rem 0 .9rem;padding-left:1.25rem}'
    '.tn-doc li{margin:.15rem 0 .7rem;padding-left:.15rem}'
    '.tn-doc li li{margin-bottom:.4rem}'
    '.tn-doc li::marker{color:#6366f1}'
    '.tn-ex{display:block;margin:.5rem 0 .2rem;padding:.55rem .75rem;border-radius:10px;'
    'background:rgba(249,115,22,.09);border-left:3px solid #f97316;font-size:.95em}'
    '.tn-ex-t{display:inline-block;margin-right:.35rem;padding:0 .45rem;border-radius:999px;'
    'background:rgba(249,115,22,.18);color:#ea580c;font-size:.72em;font-weight:800;letter-spacing:.04em;'
    'text-transform:uppercase;vertical-align:.12em}'
    '.tn-ex-t.pq{background:rgba(16,185,129,.18);color:#059669}'
    '.tn-ex-t.sc{background:rgba(234,88,12,.16);color:#c2410c}.tn-ex-t.wh{background:rgba(99,102,241,.14);color:#4338ca}'
    '.tn-ex.wh{background:rgba(99,102,241,.07)!important;border-left-color:#6366f1!important}'
    '.tn-mem{display:block;margin:-.2rem 0 .8rem;padding:.5rem .75rem;border-radius:10px;'
    'background:rgba(168,85,247,.10);border-left:3px solid #a855f7;font-weight:600}'
    '.tn-doc li.tn-memli{list-style:none;margin-left:-1.25rem;padding:.5rem .75rem;border-radius:10px;'
    'background:rgba(168,85,247,.09)}'
    '.tn-doc li.tn-warn{list-style:none;margin-left:-1.25rem;padding:.55rem .75rem;border-radius:10px;'
    'background:rgba(245,158,11,.12);border-left:3px solid #f59e0b}'
    '.tn-lbl{margin:1rem 0 .35rem;font-weight:800;font-size:.9em;letter-spacing:.03em;color:#6366f1}'
    '.tn-ln{display:block;margin-top:.3rem;padding-left:.9rem}'
    # long formulas break at their operators (utils.math_wrap); wide display maths scrolls in its own box
    '.mx-g{white-space:normal}.mx-d{display:block;text-align:center;margin:.6em 0}'
    'mjx-container[display="true"]{max-width:100%;overflow-x:auto;overflow-y:hidden}'
    '.tn-doc{overflow-wrap:break-word}'
    # tables on a phone: each row a card, each cell with its column name
    '@media (max-width:600px){.tn-stack table,.tn-stack tbody,.tn-stack tr,.tn-stack td{display:block;width:auto!important}'
    '.tn-stack tr.tn-th{display:none}.tn-stack tr{margin:0 0 .6rem;border:1px solid rgba(148,163,184,.45);border-radius:10px;overflow:hidden}'
    '.tn-stack td{border:0!important;border-top:1px solid rgba(148,163,184,.25)!important;padding:.4rem .65rem!important}'
    '.tn-stack td:first-child{border-top:0!important;font-weight:700;background:rgba(99,102,241,.10)}'
    '.tn-stack td[data-label]::before{content:attr(data-label) ": ";font-weight:700;color:#6366f1}}'
    '.tn-doc li.tn-exli{list-style:none;margin-left:-1.25rem;padding:.55rem .75rem;border-radius:10px;'
    'background:rgba(249,115,22,.09);border-left:3px solid #f97316}'
    '</style>')

_EX_SPLIT = re.compile(r"\s*⚡\s*")
_KIND = re.compile(r"^(shortcut|quick route|where|trick)\s*:\s*", re.I)
_PQ = re.compile(r"^\(?((?:JAMB|UTME|WAEC|NECO|SSCE|GCE|PUTME|Post-UTME)[^):]{0,24})\)?\s*[:·-]\s*", re.I)


_UNITS = {"kg", "cm", "mm", "km", "ms", "kw", "kwh", "mol", "dm", "hz", "kj", "mg", "ml", "min"}
_CALC = re.compile(r"^\*\*(solution|working|steps?|method|answer)\b", re.I)


def _math_steps(m):
    """\\( a = b = c \\Rightarrow d \\) → ['\\( a = b \\)', '\\( = c \\)', '\\( \\Rightarrow d \\)']"""
    inner = m[2:-2]
    cuts, depth, eq, i = [], 0, False, 0
    while i < len(inner):
        c = inner[i]
        if c in '{([':
            depth += 1
        elif c in '})]':
            depth -= 1
        elif depth == 0:
            if inner.startswith('\\Rightarrow', i) or inner.startswith('\\implies', i):
                cuts.append((i, i)); eq = False
                i += 8
                continue
            if c == ';':
                cuts.append((i, i + 1)); eq = False
            elif c == ',':
                eq = False
            elif c == '=' and inner[i - 1:i] not in ('<', '>', '!', '\\'):
                if eq:
                    cuts.append((i, i))
                eq = True
        i += 1
    if not cuts:
        return [m]
    out, last = [], 0
    for a, b in cuts:
        out.append(inner[last:a]); last = b
    out.append(inner[last:])
    return ['\\(%s\\)' % x.strip() for x in out if x.strip()]


def _steps(text):
    """One line of working → its steps, each to go on its own line. It breaks
    at → ⇒ and ; and before each further = of a chain, never inside **bold**
    or a bracket, and splits \\( maths \\) the same way."""
    lines, cur = [], ''
    eq = False
    for k, seg in enumerate(_MATHS.split(text)):
        if k % 2:
            parts = _math_steps(seg) if seg.startswith('\\(') else [seg]
            for j, x in enumerate(parts):
                if j:
                    lines.append(cur); cur = ''
                cur += x
            eq = eq or '=' in parts[-1]
            continue
        i, depth = 0, 0
        while i < len(seg):
            bold_open = (cur.count('**') % 2) == 1
            c = seg[i]
            if c in '([':
                depth += 1
            elif c in ')]':
                depth = max(0, depth - 1)
            if not bold_open and depth == 0:
                if c in '→⇒' and cur.strip():
                    lines.append(cur); cur = c; eq = False; i += 1; continue
                if c == ';' and seg[i + 1:i + 2] == ' ':
                    lines.append(cur); cur = ''; eq = False; i += 2; continue
                if c == ',':
                    eq = False
                if not seg[i - 1:i].isalpha() and re.match(r"[a-z]{2}", seg[i:i + 2]):
                    w = re.match(r"[A-Za-z]+", seg[i:]).group(0)
                    if w.islower() and w not in _UNITS:
                        eq = False                   # "P = 27 at Q = 36": a word ends the chain
                if c in '=≈' and seg[i - 1:i] == ' ' and seg[i + 1:i + 2] == ' ':
                    if eq and cur.strip():
                        lines.append(cur.rstrip()); cur = c; i += 1; continue
                    eq = True
            cur += c
            i += 1
    lines.append(cur)
    return [x.strip() for x in lines if x.strip()]


def _lines(text):
    parts = _steps(text)
    return _inline(parts[0]) + ''.join('<span class="tn-ln">%s</span>' % _inline(x) for x in parts[1:])


def _item(text, calc=False):
    """A list item: its point, then each ⚡ example on its own tinted card. An
    example that starts with "JAMB 2015:" (any exam and year) is a real past
    question and says so. In working (an example, or a "Solution:" line) each
    step goes on its own line."""
    parts = _EX_SPLIT.split(text)
    head, exs = parts[0].strip(), [x.strip() for x in parts[1:] if x.strip()]
    calc = calc or bool(_CALC.match(head))
    show = _lines if calc else _inline
    m = _PQ.match(head)
    out = ('<span class="tn-ex-t pq">%s</span>' % escape(m.group(1).strip()) + show(head[m.end():])) if m \
        else show(head) if head else ''
    for x in exs:
        m = _PQ.match(x)
        k = _KIND.match(x)
        if m:
            tag = '<span class="tn-ex-t pq">%s</span>' % escape(m.group(1).strip())
            x = x[m.end():]
        elif k:                             # formula sheets: "⚡ Shortcut: ..." / "⚡ Where: ..."
            word = k.group(1).lower()
            kind = 'wh' if word == 'where' else 'sc'
            out += '<span class="tn-ex %s"><span class="tn-ex-t %s">%s</span>%s</span>' % (
                kind, kind, escape(k.group(1).capitalize()), _inline(x[k.end():]))   # one sentence, not steps
            continue
        else:
            tag = '<span class="tn-ex-t">Example</span>'
        out += '<span class="tn-ex">%s%s</span>' % (tag, _lines(x))
    return out


def _render(body):
    if not body:
        return Markup('')
    out, para = [], []
    stack = []                                   # open lists: [(kind, indent)]

    def flush_para():
        if para:
            out.append('<p>%s</p>' % ' '.join(_inline(x) for x in para))
            para.clear()

    def close_list(to=0):
        while len(stack) > to:
            out.append('</li></%s>' % stack.pop()[0])

    table = []

    def flush_table():
        # "| a | b |" lines; a "|---|---|" line marks the row above as the header
        if not table:
            return
        rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in table]
        head = None
        if len(rows) > 1 and all(re.match(r'^:?-{2,}:?$', c) for c in rows[1] if c):
            head, rows = rows[0], rows[2:]
        cell = 'border:1px solid #cbd5e1;padding:.4rem .55rem;vertical-align:top;text-align:left'
        # with a header row, a phone shows each row as a small card ("Header: value")
        h = ['<div class="tn-table%s" style="overflow-x:auto;margin:.6rem 0"><table style="border-collapse:collapse;'
             'width:100%%;font-size:.9em">' % (' tn-stack' if head and len(head) > 1 else '')]
        if head:
            h.append('<tr class="tn-th">%s</tr>' % ''.join('<th style="%s;background:#eef2ff;color:#1e1b4b">%s</th>' % (cell, _inline(c)) for c in head))
        lab = [re.sub(r'<[^>]+>', '', str(_inline(c))).replace('"', '&quot;') for c in head] if head else []
        for r in rows:
            h.append('<tr>%s</tr>' % ''.join('<td style="%s"%s>%s</td>' % (
                cell, ' data-label="%s"' % lab[k] if k < len(lab) and lab[k] else '', _inline(c)) for k, c in enumerate(r)))
        h.append('</table></div>')
        out.append(''.join(h))
        table.clear()

    step = 0
    examples = False                             # under a "Worked examples" label: each bullet is an example card
    for raw in str(body).replace('\r', '').replace('\t', '    ').split('\n'):
        line = raw.rstrip()
        s = line.strip()
        if s.startswith('|') and s.endswith('|') and len(s) > 2:
            flush_para(); close_list()
            table.append(s)
            continue
        flush_table()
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
        if m and len(m.group(1)) == 1:          # "# Part" of a topic made of several parts
            flush_para(); close_list()
            out.append('<h2 class="tn-part" style="margin:1.8rem 0 .6rem;padding:.55rem .8rem;border-radius:12px;'
                       'background:linear-gradient(135deg,#4f46e5,#7c3aed);color:#fff;font-size:1.05rem;'
                       'font-weight:800;line-height:1.3">%s</h2>' % _inline(m.group(2)))
            continue
        if m:
            flush_para(); close_list()
            examples = False
            level = 3 if len(m.group(1)) <= 2 else 4
            title, _, hook = m.group(2).partition('🧠')   # "Title 🧠 hook": the hook goes under the heading
            out.append('<h%d>%s</h%d>' % (level, _inline(title.strip()), level))
            if hook.strip():
                out.append('<div class="tn-mem">🧠 %s</div>' % _inline(hook.strip().strip('"“”')))
            continue
        m = re.match(r"^[-*•]\s+(.*)$", s)
        n = re.match(r"^\d+[.)]\s+(.*)$", s)
        if m or n:
            flush_para()
            text = (m or n).group(1)
            if re.match(r"^\*\*[^*]{1,60}:\*\*$|^\*\*[^*]{1,60}\*\*:$", text.strip()):
                # a bullet that is only a label ("**Worked examples:**") heads the bullets under it
                close_list()
                label = text.strip().replace('**', '').rstrip(':')
                examples = 'example' in label.lower()
                out.append('<div class="tn-lbl">%s</div>' % _inline(label))
                continue
            indent = len(line) - len(line.lstrip(' '))
            kind = 'ul' if m else 'ol'
            while stack and indent < stack[-1][1]:
                out.append('</li></%s>' % stack.pop()[0])
            if stack and indent > stack[-1][1]:
                out.append('<%s>' % kind)            # a list inside the item above
                stack.append((kind, indent))
            elif stack and stack[-1][0] == kind:
                out.append('</li>')
            else:
                if stack:
                    out.append('</li></%s>' % stack.pop()[0])
                out.append('<%s>' % kind)
                stack.append((kind, indent))
            low = text.lstrip()
            cls = ' class="tn-exli"' if examples and not stack[:-1] and '⚡' not in low else \
                ' class="tn-memli"' if low.startswith('🧠') else \
                ' class="tn-warn"' if re.match(r"^\*\*(watch out|careful|common mistake|trap)", low, re.I) else ''
            out.append('<li%s>%s' % (cls, _item(text, calc='tn-exli' in cls)))
            continue
        close_list()
        para.append(s)
    flush_table(); flush_para(); close_list()
    from utils.math_wrap import breakable
    return Markup('%s<div class="tn-doc">%s</div>' % (NOTES_CSS, breakable('\n'.join(out))))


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


FULL = 'ai-full'            # source of notes written by the full writer below
FULL_QUESTIONS = 80         # past questions sent for one topic's full notes
FULL_TOKENS = 16000         # room for the notes (thinking models get extra on top)


def syllabus_for(subject_name, topic):
    """(section, item) of the JAMB syllabus entry this topic matches, or (None, None)."""
    from utils.syllabus_data import FULL_SYLLABUS
    from utils.jamb_blueprint import norm_subject
    secs = FULL_SYLLABUS.get(norm_subject(subject_name or ''), [])
    t = (topic or '').strip().lower()
    best = (None, None)
    for sec, items in secs:
        for it in items:
            il = it.lower()
            if il == t:
                return sec, it
            if t and (t in il or il.split(':')[0].strip() == t or sec.lower() == t) and best == (None, None):
                best = (sec, it)
    return best


def _full_prompt(subject_name, topic, qs):
    from utils.mathtext import strip_underline
    sec, item = syllabus_for(subject_name, topic)
    lines = []
    for k, q in enumerate(qs, 1):
        opts = ' | '.join('%s. %s' % (L, strip_underline(v)) for L, v in q.options if v)
        key = (q.correct_option or '').upper()
        item_q = 'Q%d (%s %s): %s\n   Options: %s\n   Answer: %s. %s' % (
            k, q.exam_body or 'JAMB', q.exam_year or '', strip_underline(q.question_text or '')[:600],
            opts[:500], key, strip_underline(dict(q.options).get(key, '') or ''))
        if q.explanation:
            item_q += '\n   Why: ' + strip_underline(q.explanation)[:400]
        lines.append(item_q)
    where = ('It is in the JAMB syllabus section "%s", item: "%s".' % (sec, item)) if sec else ''
    return (
        "You are writing the complete revision notes for one topic for Nigerian secondary-school students "
        "preparing for JAMB (UTME), WAEC and NECO %(subject)s. The topic is \"%(topic)s\". %(where)s\n\n"
        "Goal: a student who reads ONLY these notes can answer any exam question on this topic. So cover the "
        "whole topic as the syllabus and standard Nigerian SS1-SS3 textbooks teach it, not only what the past "
        "questions below ask; and make sure every idea, fact, rule, formula, definition, unit, name, date or "
        "process those questions test is clearly taught.\n\n"
        "Rules:\n"
        "- Key points and important details: definitions, rules, formulas (with what each letter means and "
        "its unit), laws, stages of processes, classifications, examples, exceptions, differences between "
        "things students mix up. Short paragraphs and bullet points.\n"
        "- Only standard textbook knowledge. Do not invent figures, dates, names or examples.\n"
        "- If a marked answer below looks wrong to you, don't teach it and don't use that question.\n"
        "- Plain English for 16-year-olds. Maths, formulas and chemical equations in \\( ... \\) LaTeX. "
        "No tables; describe diagrams in words.\n"
        "- Worked examples must be real questions from the list below, with their exam and year, e.g. "
        "\"(JAMB 2019)\". Restate the question and options briefly, solve it step by step, end with the answer.\n\n"
        "Use exactly this Markdown layout:\n\n"
        "## <first part of the topic>\n<key points, as bullets and short paragraphs; ### sub-headings as needed>\n"
        "## <next part> ... (as many ## parts as the topic needs, in teaching order)\n"
        "## Worked examples\n1. <4-8 of the real questions below, solved step by step>\n"
        "## Common traps\n- <5-10 mistakes students make and the wrong options that catch them>\n"
        "## Quick revision\n- <10-20 one-line facts to memorise>\n\n"
        "=== Easy ways to remember ===\n"
        "## In one minute\n- <the whole topic in 4-6 very plain bullets>\n"
        "=== Step: <short name of step 1> ===\n"
        "## <step heading> 🧠 \"<a catchy memory trick>\"\n<the same ideas again in very simple words, "
        "with a memory trick: a mnemonic, rhyme, picture or everyday Nigerian example>\n"
        "=== Step: <short name of step 2> ===\n... (3-6 steps that together cover the whole topic in "
        "teaching order, each small enough to learn in one sitting)\n"
        "## Quick summary\n- <6-10 lines>\n\n"
        "Write the full notes part (before \"=== Easy ways to remember ===\") in 1800-3500 words, and the easy part "
        "in 600-1500 words. Start your answer with the first ## heading, nothing before it.\n\n"
        "Past questions on this topic, each with its correct answer:\n%(qs)s" % {
            'subject': subject_name, 'topic': topic, 'where': where, 'qs': '\n'.join(lines)})


def _ask_long(client, model, max_tokens, prompt):
    """One long answer from Claude, streamed (a long reply can outlast a plain
    request). Effort ``medium`` on models that think: notes need some care."""
    from utils.ai_tag_params import tag_params
    mt, extra = tag_params(model, max_tokens)
    if extra.get('output_config'):
        extra = {**extra, 'output_config': {**extra['output_config'], 'effort': 'medium'}}
    kw = {'model': model, 'max_tokens': mt, 'messages': [{'role': 'user', 'content': prompt}]}
    if extra:
        kw['extra_body'] = extra
    stream = getattr(client.messages, 'stream', None)
    if callable(stream):
        with stream(**kw) as st:
            return st.get_final_message()
    return client.messages.create(**kw)


def full_ok(text):
    """The reply has both parts and at least two steps."""
    from utils import topic_steps as ts
    a, b = split(text)
    return bool(a.strip().startswith('## ') and b.strip() and len(ts.STEP_LINE.findall(text)) >= 2
                and '## Worked examples' in a)


def write_full_note(subject_id, topic, by=None, client=None, publish=False):
    """Full notes plus 'Easy ways to remember' in steps, like the English notes,
    from the syllabus and the topic's real past questions. Saved as a draft, or
    published when ``publish``. Returns the TopicNote (``error`` set on failure)."""
    from models import db, Subject, TopicNote
    from utils.study_work import _ai_cfg
    subject = db.session.get(Subject, subject_id)
    note = note_for(subject_id, topic)
    if note is None:
        note = TopicNote(subject_id=subject_id, topic=topic[:150], status='draft', source=FULL)
        db.session.add(note)
    qs = topic_questions(subject_id, topic, limit=FULL_QUESTIONS)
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
        resp = _ask_long(client, cfg['model'], FULL_TOKENS, _full_prompt(subject.name if subject else '', topic, qs))
        text = ''.join(getattr(b, 'text', '') for b in (resp.content or [])).strip()
        if getattr(resp, 'stop_reason', None) == 'max_tokens':
            raise ValueError('the notes came back cut off')
        if '## ' in text:
            text = text[text.index('## '):]
        if not full_ok(text):
            raise ValueError('the notes came back without both parts')
    except Exception as e:  # noqa: BLE001
        note.error = ("Couldn't write the notes: %s" % e)[:300]
        db.session.commit()
        return note
    note.body, note.source, note.error = text, FULL, None
    note.status = 'published' if publish else 'draft'
    note.question_count = count
    note.updated_by = by
    db.session.commit()
    return note


# Rough cost of one topic's full notes on each model, in US dollars: about 13k
# tokens in (the questions) and 9k out (notes and thinking) at list prices.
TOPIC_COST = {'claude-opus-5-5': 0.23, 'claude-sonnet-5-5': 0.12, 'claude-haiku-5-5': 0.01}


def all_plan():
    """What 'every subject' would write: {'draft': n, 'publish': n, 'cost_draft', 'cost_publish', 'model'}."""
    from utils import study
    from utils.study_work import _ai_cfg
    model = _ai_cfg()['model']
    each = TOPIC_COST.get(model, 0.23)
    d = p = 0
    for sub in study.subjects_for_staff():
        d += len(full_todo(sub.id, False))
        p += len(full_todo(sub.id, True))
    return {'draft': d, 'publish': p, 'model': model, 'each': each,
            'cost_draft': round(d * each, 2), 'cost_publish': round(p * each, 2)}


def full_todo(subject_id, publish=False):
    """Topics the full writer should do for a subject: no notes yet, or short AI
    notes. Notes a teacher wrote or edited, the ready-made English notes and
    full notes already written are left alone. Without ``publish``, published
    notes are left too (rewriting would hide them until checked)."""
    notes = notes_by_topic(subject_id)
    out = []
    for t, _n in topic_counts(subject_id):
        n = notes.get(t)
        if n is None or not (n.body or '').strip():
            out.append(t)
        elif n.source == 'ai' and (publish or n.status != 'published'):
            out.append(t)
    return out


def run_full_notes_job(job, subject_ids=None, publish=False, by=None):
    """Background job: full notes for every topic of every subject (or the ones
    listed), then match each topic's questions to its new steps."""
    from models import db
    from utils import study
    sids = list(subject_ids or [s.id for s in study.subjects_for_staff()])
    plan = [(sid, t) for sid in sids for t in full_todo(sid, publish)]
    job.total, job.progress = len(plan), 0
    db.session.commit()
    written = failed = 0
    for sid, t in plan:
        n = write_full_note(sid, t, by=by, publish=publish)
        if n.error:
            failed += 1
        else:
            written += 1
            try:
                from utils.topic_steps import ai_match
                ai_match(sid, t)                     # the steps' real questions
            except Exception:  # noqa: BLE001
                pass
        job.progress += 1
        job.message = '%d of %d topics · %d written%s' % (job.progress, job.total, written,
                                                          (' · %d failed' % failed) if failed else '')
        db.session.commit()
    return {'written': written, 'failed': failed}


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
        n = write_full_note(subject_id, t, by=by)
        written, failed = (written + 1, failed) if not n.error else (written, failed + 1)
        job.progress += 1
        job.message = '%d of %d topics · %d written%s' % (job.progress, job.total, written,
                                                          (' · %d failed' % failed) if failed else '')
        db.session.commit()
    return {'written': written, 'failed': failed}
