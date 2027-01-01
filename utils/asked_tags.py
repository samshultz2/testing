"""'JAMB asked this 5 times' on the note lines past papers test most.

Each of the topic's past questions is matched to the one lesson line (a list
item or paragraph) it shares the most distinctive words with; a line that two
or more past questions point at gets a small tag at its start, with the years
when it's tapped. Repeated questions count each time they were set.
"""
import math
import re
from collections import Counter

from markupsafe import escape

from utils.quick_check import _words, _NEEDS

MIN_TIMES = 2
MIN_SCORE = 3.0
_ITEM = re.compile(r'<(li|p)(\s[^>]*)?>')
_STOP_AT = re.compile(r'<(?:li|p|ul|ol|/li|/p|h[1-4]|div class="tn-qc")[\s>]')


def _items(html):
    """[(start of the tag, end of the tag, the item's own text)]."""
    out = []
    for m in _ITEM.finditer(html):
        rest = html[m.end():]
        stop = _STOP_AT.search(rest)
        out.append((m.start(), m.end(), rest[:stop.start()] if stop else rest))
    return out


def counts(html, qs):
    """{tag end position: (times, [years], all JAMB?)} for lines asked 2+ times."""
    items = _items(str(html))
    bags = [Counter(_words(t)) for _, _, t in items]
    keep = [i for i, b in enumerate(bags) if sum(b.values()) >= 3]
    if not keep or not qs:
        return {}
    df = Counter(w for i in keep for w in bags[i])
    n = len(keep)
    idf = {w: math.log((n + 1) / d) + 0.2 for w, d in df.items()}
    hits = {}
    for q in qs:
        right = dict(q.options).get((q.correct_option or '').upper())
        if not right or getattr(q, 'passage_id', None) or _NEEDS.search(q.question_text or ''):
            continue
        qw = set(_words(q.question_text)) | set(_words(right))
        best, best_i, shared = 0.0, None, 0
        for i in keep:
            common = [w for w in qw if w in bags[i]]
            s = sum(idf[w] for w in common)
            if s > best:
                best, best_i, shared = s, i, len(common)
        if best_i is not None and best >= MIN_SCORE and shared >= 2:
            hits.setdefault(best_i, []).append(q)
    out = {}
    for i, group in hits.items():
        times = sum(max(1, int(getattr(q, 'repeat_count', 0) or 0)) for q in group)
        if times >= MIN_TIMES:
            years = sorted({int(q.exam_year) for q in group if str(q.exam_year or '').isdigit()})
            jamb = all(re.search(r'jamb|utme', (q.exam_body or ''), re.I) for q in group)
            out[items[i][1]] = (times, years, jamb)
    return out


CSS = ('<style>.tn-asked{display:inline-block;margin:0 .35rem .15rem 0;padding:.05rem .5rem;border-radius:999px;'
       'background:rgba(239,68,68,.12);color:#dc2626;font-size:.72em;font-weight:800;letter-spacing:.02em;'
       'vertical-align:.1em;cursor:default;-webkit-user-select:none;user-select:none}'
       '.tn-asked.hot{background:#dc2626;color:#fff}</style>')


def add(html, qs):
    """The lesson HTML with 'asked N times' tags on its most-tested lines."""
    if not html or not qs:
        return html
    try:
        s = str(html)
        found = counts(s, qs)
        if not found:
            return html
        out, last = [], 0
        for pos in sorted(found):
            times, years, jamb = found[pos]
            label = ('JAMB asked this %d times' if jamb else 'Asked %d times in past papers') % times
            tip = ('Years: ' + ', '.join(map(str, years))) if years else ''
            out.append(s[last:pos])
            out.append('<span class="tn-asked%s" title="%s">🔥 %s</span>' % (
                ' hot' if times >= 5 else '', escape(tip), escape(label)))
            last = pos
        out.append(s[last:])
        return CSS + ''.join(out)
    except Exception:
        return html
