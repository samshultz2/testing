"""Word of the day: one word a day from the school's own Use of English
synonym / antonym past questions, the same word for every student on a day.

No AI: the word comes from the question (the underlined / bold / italic word,
or a quoted one, or a bare headword), its meaning from the correct option, the
example from the question's own sentence. The student then answers the real
question (plus a few more like it).
"""
from __future__ import annotations

import html as _html
import random
import re
from datetime import date


def _today():
    from utils import timeutil
    return timeutil.today()

SECTIONS = ('synonyms', 'antonyms')

_TAGGED = re.compile(r'<(u|b|strong|i|em)\b[^>]*>(.*?)</\1>', re.I | re.S)
_QUOTED = re.compile(r"""(?:word|words|expression|phrase)\s*[‘'"“]([^’'"”]{2,40})[’'"”]""", re.I)
_TO_WORD = re.compile(r"(?:in meaning to|opposite of|synonym of|antonym of)\s+(?:the\s+word\s+)?([A-Za-z][A-Za-z\-]{1,30})\s*[.?]?\s*$", re.I)
_DIRECTIVE = re.compile(
    r"(nearest|closest|similar|opposite|contrary)\s+in\s+meaning|most nearly (?:opposite|the same)|"
    r"\bsynonym|\bantonym|choose the (?:option|word|expression)|underlined|in italics|in bold", re.I)
_OPPOSITE = re.compile(r"opposite|contrary|antonym", re.I)
_SAME = re.compile(r"nearest|closest|similar|same|synonym", re.I)
_TAG = re.compile(r'<[^>]+>')


def _plain(text):
    return re.sub(r'\s+', ' ', _html.unescape(_TAG.sub(' ', text or ''))).strip()


def _word_of(q):
    """(word, sentence or '') for a question, or None."""
    text = q.question_text or ''
    word = None
    for _tag, inner in _TAGGED.findall(text):
        w = _plain(inner).strip(' .,;:!?"\'')
        if w and len(w.split()) <= 3 and len(w) <= 40:
            word = w
            break
    if word is None:
        m = _QUOTED.search(_plain(text)) or _TO_WORD.search(_plain(text))
        if m:
            word = m.group(1).strip()
    plain = _plain(text)
    if word is None and plain and len(plain.split()) <= 3 and not _DIRECTIVE.search(plain):
        word = plain.strip(' .,;:!?')
    if not word or not re.search(r'[A-Za-z]', word):
        return None
    # the example sentence: what is left once the instruction is taken out
    parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', plain) if p.strip()]
    rest = [p for p in parts if not _DIRECTIVE.search(p)]
    sentence = ' '.join(rest)
    if word.lower() not in sentence.lower() or len(sentence.split()) < 4:
        sentence = ''
    return word, sentence


def _kind(q):
    t = _plain(q.question_text)
    if _OPPOSITE.search(t):
        return 'antonym'
    if _SAME.search(t):
        return 'synonym'
    return {'antonyms': 'antonym', 'synonyms': 'synonym'}.get(q.section)


def _answer(q):
    key = (q.correct_option or '').strip().upper()[:1]
    val = getattr(q, 'option_' + key.lower(), None) if key in 'ABCDE' and key else None
    val = _plain(val)
    return val if val and len(val.split()) <= 6 else None


def _candidates(subject_id):
    from models import MockJAMBQuestion as Q
    from utils import study
    ids = [i for (i,) in study.usable(subject_id).filter(Q.section.in_(SECTIONS))
           .with_entities(Q.id).order_by(Q.id).all()]
    random.Random(subject_id * 7919).shuffle(ids)      # a fixed order: every word once before any comes back
    return ids


def build(q, day=None):
    w = _word_of(q)
    kind = _kind(q)
    ans = _answer(q)
    if not w or not kind or not ans or ans.lower() == w[0].lower():
        return None
    word, sentence = w
    return {'date': (day or _today()).isoformat(), 'word': word, 'kind': kind, 'answer': ans,
            'link': 'means about the same as' if kind == 'synonym' else 'is the opposite of',
            'sentence': sentence, 'explanation': _plain(q.explanation)[:400] if q.explanation else '',
            'question_id': q.id, 'subject_id': q.subject_id}


def today(day=None):
    """Today's word as a dict, or None when the bank has no usable synonym /
    antonym questions."""
    from models import db, MockJAMBQuestion as Q
    from utils import study
    eng = study.english_subject()
    if eng is None:
        return None
    ids = _candidates(eng.id)
    if not ids:
        return None
    day = day or _today()
    start = day.toordinal() % len(ids)
    for k in range(min(len(ids), 25)):          # skip questions the word can't be read from
        q = db.session.get(Q, ids[(start + k) % len(ids)])
        out = build(q, day) if q is not None else None
        if out:
            return out
    return None


def more_like(student, q, n=4):
    """The word's own question first, then a few more of the same kind."""
    from models import MockJAMBQuestion as Q
    from utils import study
    others = [x for x in study.usable(q.subject_id).filter(Q.section == q.section, Q.id != q.id).all()]
    random.Random(q.id).shuffle(others)
    return [q] + others[:n]
