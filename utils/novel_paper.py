"""Printable question paper on a JAMB novel (all its questions, or one
chapter's), with the answer key on the last page.

Every download is a fresh paper: the questions come in a new random order
and each question's options are shuffled and lettered A, B, C, D again, so
two downloads make two different versions of the same test. The answer key
at the back matches that copy's own lettering.

Drawn by :mod:`utils.cbt_paper` (its "paper with the key at the end" layout),
so it looks like the school's CBT question papers.
"""
import html
import random
import re

WHICH = ('both', 'jamb', 'school')

_TAGS = [
    (re.compile(r'<\s*(b|strong)\b[^>]*>', re.I), '[b]'), (re.compile(r'<\s*/\s*(b|strong)\s*>', re.I), '[/b]'),
    (re.compile(r'<\s*u\b[^>]*>', re.I), '[u]'), (re.compile(r'<\s*/\s*u\s*>', re.I), '[/u]'),
    (re.compile(r'<\s*br\s*/?\s*>', re.I), '\n'),
    (re.compile(r'<\s*/\s*(p|div|li|h[1-6])\s*>', re.I), '\n'),
    (re.compile(r'<\s*li\b[^>]*>', re.I), '• '),
]
_ANY_TAG = re.compile(r'<[^>]+>')


def plain(text):
    """Question text as the paper renderer takes it: HTML from the bank (bold,
    underline, paragraphs, line breaks) turned into its [b]/[u] marks and
    lines; any other tag dropped."""
    s = str(text or '')
    if '<' in s:
        for rx, rep in _TAGS:
            s = rx.sub(rep, s)
        s = _ANY_TAG.sub('', s)
    s = html.unescape(s).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+\n', '\n', s)
    return re.sub(r'\n{3,}', '\n\n', s).strip()


def questions(subject_id, title, chapter=None, which='both'):
    """The novel's multiple-choice bank questions (one chapter's when
    ``chapter`` is given). ``which``: both | jamb (real JAMB only) | school
    (the school's practice questions only)."""
    from models import MockJAMBQuestion as Q
    from utils.myschool import same_novel
    from utils.novels import chapter_of, PRACTICE
    if not subject_id or not title:
        return []
    rows = Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None), Q.section == 'novel',
                          Q.needs_image.isnot(True),
                          (Q.question_type.is_(None)) | (Q.question_type != 'theory'))
    from utils.study import not_reported
    held = not_reported(Q)
    if held is not None:
        rows = rows.filter(held)
    rows = rows.order_by(Q.id).all()
    out = []
    for q in rows:
        if not same_novel(title, q.topic or ''):
            continue
        if chapter is not None and chapter_of(q.subtopic) != chapter:
            continue
        practice = (q.source or '') == PRACTICE
        if (which == 'jamb' and practice) or (which == 'school' and not practice):
            continue
        if not q.correct_option or sum(1 for _L, t in q.options if t) < 2:
            continue                                  # nothing to mark it against
        out.append(q)
    return out


def shuffled(qs, rng=None):
    """Paper items in a new random order, each with its options shuffled and
    lettered A, B, C... again; ``answer`` is the right option's new letter."""
    rng = rng or random.Random()
    order = list(qs)
    rng.shuffle(order)
    items = []
    for q in order:
        opts = [(L.upper(), t) for L, t in q.options if t]
        right = (q.correct_option or '').upper()
        rng.shuffle(opts)
        letters = 'ABCDEFGH'
        new = [(letters[n], plain(t)) for n, (_L, t) in enumerate(opts)]
        answer = next((letters[n] for n, (L, _t) in enumerate(opts) if L == right), '')
        text = plain(q.question_text)
        p = getattr(q, 'passage', None)
        if p is not None and (p.body or '').strip():
            text = '[b]%s[/b]\n%s\n\n%s' % (plain(p.title or 'Read this:'), plain(p.body), text)
        items.append({'id': q.id, 'text': text, 'image': q.image_url or None, 'options': new,
                      'answer': answer, 'marks': 1.0})
    return items


def spec(title, items, chapter=None, school=None, branding=None, root=None, size='m', cols='1'):
    """The cbt_paper spec for a novel paper with the key on the last page."""
    from utils import cbt_paper
    short = (title or '').split(' — ')[0].strip() or 'Novel'
    author = (title or '').split(' — ')[1].strip() if ' — ' in (title or '') else ''
    return {
        'version': 'key_end',
        'cols': 2 if str(cols) == '2' else 1,
        'size': size if size in cbt_paper.PT_SIZES else 'm',
        'name_box': True,
        'show_instructions': True,
        'title': '%s — %s' % (short, ('Chapter %d' % chapter) if chapter else 'Questions'),
        'subject': 'Use of English · Novel' + (' (%s)' % author if author else ''),
        'klass': '',
        'duration': 0,
        'date': '',
        'total': 0,
        'instructions': ('Answer ALL the questions. Each question has options lettered A to D; choose the '
                         'one correct answer. The answers are on the last page.'),
        'uniform_marks': None,
        'questions': items,
        'school': school or {},
        'primary': (branding or {}).get('primary_color') or '#0d6a4e',
        'root': root,
    }
