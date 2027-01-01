"""Quick check after each section of a topic's notes.

Under each main heading of a lesson, two or three real past questions that
test what that section teaches, marked on the spot (static/js/quick_check.js).
A question is matched to the section whose distinctive words it shares most
(words rare across the lesson count more), and used under one section only.
Questions that need a passage or a missing picture are left out.
"""
import math
import random
import re
from collections import Counter

from markupsafe import Markup, escape

PER_SECTION = 3
MIN_SCORE = 2.2            # how much a question must share with a section to be used
_WORD = re.compile(r"[a-z][a-z0-9]{2,}")
_STOP = set('''the and for are was were with that this from which what when where who whom why how into onto than then
them they their there these those have has had not but can could would should will shall may might must its it's also
only such each some most more many much very used use uses using one two three four five six ten first second same other
between about above below under over after before during while because since upon your you our out off all any both
either neither none nor per via let given find value values shown show shows true false correct incorrect following
statement statements options option answer answers question questions best likely unlike except called known means
make makes made take takes does did done get gets give gives gave way ways part parts type types form forms term terms
example examples rule rules note notes step steps jamb waec neco utme year years asked'''.split())
_NEEDS = re.compile(r"\b(passage|extract|poem|stanza|lines? \d|the (?:diagram|figure|graph|table|map|picture) (?:above|below|shown))\b", re.I)
_TAGS = re.compile(r"<[^>]+>")
_SPLIT = re.compile(r'(?=<h3>|<h3 |<h2 class="tn-part")')


def _words(text):
    t = _TAGS.sub(' ', str(text or '')).lower()
    t = re.sub(r"\\[a-z]+", ' ', t)
    return [w for w in _WORD.findall(t) if w not in _STOP]


def _sections(html):
    """The lesson HTML cut before each main heading: [chunk, ...]."""
    return [c for c in _SPLIT.split(str(html)) if c]


def _pick(chunks, qs):
    """{chunk index: [question, ...]} — best-matching questions per section."""
    heads = [i for i, c in enumerate(chunks) if c.startswith('<h3')]
    if not heads or not qs:
        return {}
    bags = {i: Counter(_words(chunks[i])) for i in heads}
    df = Counter(w for b in bags.values() for w in b)
    n = len(bags)
    idf = {w: math.log((n + 1) / d) + 0.3 for w, d in df.items()}
    title = {i: set(_words(re.match(r"<h3[^>]*>(.*?)</h3>", chunks[i], re.S).group(1))) if '</h3>' in chunks[i] else set()
             for i in heads}
    scored = []
    for q in qs:
        right = dict(q.options).get((q.correct_option or '').upper())
        if not right or getattr(q, 'passage_id', None) or (_NEEDS.search(q.question_text or '') and not q.image_url):
            continue
        qw = set(_words(q.question_text)) | set(_words(right))
        for i in heads:
            s = sum(idf[w] * (1 + 0.3 * min(bags[i][w], 4)) for w in qw if w in bags[i]) + 1.5 * len(qw & title[i])
            if s >= MIN_SCORE:
                scored.append((s, i, q))
    scored.sort(key=lambda x: (-x[0], x[2].id))
    used, out = set(), {}
    for s, i, q in scored:
        if q.id in used or len(out.get(i, [])) >= PER_SECTION:
            continue
        used.add(q.id)
        out.setdefault(i, []).append(q)
    return out


def _card(qs):
    from utils.mathtext import question_html
    from utils.math_wrap import breakable

    def h(v):
        return breakable(str(question_html(v)))
    parts = ['<div class="tn-qc"><div class="tn-qc-h">✅ Quick check <span>· real past questions</span></div>']
    for k, q in enumerate(qs, 1):
        # options shuffled and lettered afresh each time (no learning the letter)
        key = (q.correct_option or '').upper()
        opts = [(L, v) for L, v in q.options if v]
        random.shuffle(opts)
        right = next(('ABCDE'[n] for n, (L, v) in enumerate(opts) if L == key), key)
        opts = [('ABCDE'[n], v) for n, (L, v) in enumerate(opts)]
        when = ' '.join(x for x in ((q.exam_body or '').upper(), str(q.exam_year or '')) if x.strip())
        parts.append('<div class="tn-qq" data-right="%s"><div class="tn-qq-q"><b>%d.</b> %s%s</div>' % (
            escape(right), k, h(q.question_text), (' <span class="tn-qq-y">%s</span>' % escape(when)) if when else ''))
        if q.image_url:
            parts.append('<img class="tn-qq-img" src="%s" alt="">' % escape(q.image_url))
        for L, v in opts:
            parts.append('<button type="button" class="tn-qo" data-l="%s"><b>%s.</b> %s</button>' % (escape(L), escape(L), h(v)))
        why = h(q.explanation) if q.explanation else ''
        parts.append('<div class="tn-qw" hidden><b>Answer: %s.</b> %s%s</div></div>' % (
            escape(right), h(dict(q.options).get(key, '')), ('<div class="tn-qw-why">%s</div>' % why) if why else ''))
    parts.append('<div class="tn-qc-score" hidden></div></div>')
    return ''.join(parts)


CSS = ('<style>'
       '.tn-qc{margin:1rem 0 1.6rem;padding:.75rem .8rem;border-radius:14px;border:1.5px solid rgba(16,185,129,.45);'
       'background:rgba(16,185,129,.06)}'
       '.tn-qc-h{font-weight:800;color:#059669;margin-bottom:.4rem}.tn-qc-h span{font-weight:600;font-size:.8em;opacity:.8}'
       '.tn-qq{margin:.6rem 0 .9rem}.tn-qq-q{margin-bottom:.35rem}.tn-qq-y{font-size:.75em;color:#64748b;white-space:nowrap}'
       '.tn-qq-img{max-width:100%;height:auto;border-radius:8px;margin:.2rem 0 .4rem}'
       '.tn-qo{display:block;width:100%;text-align:left;margin:.3rem 0;padding:.5rem .65rem;border-radius:10px;'
       'border:1.5px solid rgba(148,163,184,.6);background:transparent;color:inherit;font:inherit;cursor:pointer}'
       '.tn-qo.ok{border-color:#10b981;background:rgba(16,185,129,.15)}.tn-qo.bad{border-color:#ef4444;background:rgba(239,68,68,.12)}'
       '.tn-qq.done .tn-qo{cursor:default}'
       '.tn-qw{margin-top:.35rem;padding:.45rem .6rem;border-radius:10px;background:rgba(99,102,241,.08);font-size:.95em}'
       '.tn-qw-why{margin-top:.3rem}.tn-qc-score{font-weight:800;color:#059669}'
       '</style>')


def add(html, subject_id, topic, qs=None):
    """The lesson HTML with a quick check after each section that has matching
    past questions. ``qs``: the topic's questions when already loaded."""
    if not html:
        return html
    try:
        if qs is None:
            from utils import topic_notes as tn
            qs = tn.topic_questions(subject_id, topic, limit=300)
        chunks = _sections(html)
        picks = _pick(chunks, qs)
        if not picks:
            return html
        out = []
        for i, c in enumerate(chunks):
            if i in picks:
                # the card goes at the end of the section (inside the notes' closing tags when it is the last one)
                end = c.rfind('</div>') if i == len(chunks) - 1 and c.rstrip().endswith('</div>') else len(c)
                c = c[:end] + _card(picks[i]) + c[end:]
            out.append(c)
        return Markup(CSS + ''.join(out))
    except Exception:
        return html
