"""From a question a student got wrong to the exact place in the notes.

``topic_of(q)`` is the topic the student sees the question under (coded
syllabus names where there are codes); ``mark(html, q)`` finds the lesson line
that question tests (the same word matching as the 'asked N times' tags) and
marks it, so the notes page can scroll straight to it and light it up.
"""
import math
import re
from collections import Counter

from utils.asked_tags import _items
from utils.quick_check import _words

MIN_SCORE = 2.5

CSS = ('<style>.tn-here{background:rgba(250,204,21,.28)!important;border-radius:10px;box-shadow:0 0 0 3px rgba(250,204,21,.45);'
       'scroll-margin-top:90px}.tn-here-tag{display:block;margin:0 0 .25rem;font-size:.75em;font-weight:800;color:#a16207;'
       'letter-spacing:.02em;-webkit-user-select:none;user-select:none}</style>')


def topic_of(q):
    """The topic label a question is shown under, or '' when it has none."""
    try:
        from utils.coded_topics import label_maps, label, NOT_CODED
        maps, coded = label_maps({q.subject_id})
        t, _s = label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
        return '' if (not t or t == NOT_CODED) else t
    except Exception:
        return q.topic or ''


def best_line(html, q):
    """Position of the opening tag of the lesson line ``q`` tests best, or None."""
    items = _items(str(html))
    bags = [Counter(_words(t)) for _, _, t in items]
    keep = [i for i, b in enumerate(bags) if sum(b.values()) >= 2]
    if not keep:
        return None
    df = Counter(w for i in keep for w in bags[i])
    idf = {w: math.log((len(keep) + 1) / d) + 0.2 for w, d in df.items()}
    right = dict(q.options).get((q.correct_option or '').upper()) or ''
    qw = set(_words(q.question_text)) | set(_words(right)) | set(_words(q.explanation or ''))
    # the right answer's words count double: the line that says the answer wins
    rw = set(_words(right))
    best, at = 0.0, None
    for i in keep:
        s = sum(idf[w] * (2 if w in rw else 1) for w in qw if w in bags[i])
        if s > best:
            best, at = s, i
    return items[at][0] if at is not None and best >= MIN_SCORE else None


def mark(html, q):
    """(html with the line marked, True) — or (html, False) when no line fits."""
    if not html or q is None:
        return html, False
    s = str(html)
    pos = best_line(s, q)
    if pos is None:
        return html, False
    m = re.match(r'<(li|p)(\s[^>]*)?>', s[pos:])
    tag, attrs = m.group(1), m.group(2) or ''
    if 'class="' in attrs:
        attrs = attrs.replace('class="', 'class="tn-here ', 1)
    else:
        attrs += ' class="tn-here"'
    new = '<%s id="tn-here"%s><span class="tn-here-tag">👉 This is what the question tested</span>' % (tag, attrs)
    from markupsafe import Markup
    return Markup(CSS + s[:pos] + new + s[pos + m.end():]), True


def notes_topics(qs):
    """{question id: topic} for questions whose topic has published notes (the
    "Read this in the notes" link under a wrong answer)."""
    qs = [q for q in qs if q is not None]
    if not qs:
        return {}
    try:
        from models import TopicNote
        from utils.coded_topics import label_maps, label, NOT_CODED
        sids = {q.subject_id for q in qs}
        noted = set(TopicNote.query.with_entities(TopicNote.subject_id, TopicNote.topic).filter(
            TopicNote.subject_id.in_(sids), TopicNote.status == 'published').all())
        maps, coded = label_maps(sids)
        out = {}
        for q in qs:
            if (q.section or '') == 'novel' or q.question_type == 'theory':
                continue
            t, _s = label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
            if t and t != NOT_CODED and (q.subject_id, t) in noted:
                out[q.id] = t
        return out
    except Exception:
        return {}
