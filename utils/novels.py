"""The JAMB novel library: a novel's PDF copy, chapters students read online,
the school's own practice questions on it, and which questions students get
on it.

* Practice questions are ordinary bank questions (``MockJAMBQuestion``,
  stand-alone, ``section='novel'``, ``topic`` = "Title — Author") marked
  ``source='practice'``. Every other novel question counts as a real JAMB
  past question.
* ``JambNovel.question_source`` decides, per novel, what students get in the
  study area and in Mock JAMB papers: ``both`` (default), ``jamb`` (only real
  past questions) or ``school`` (only the school's practice questions).
* The PDF lives in the school's private uploads folder (never under
  ``static``): only signed-in students can download it.
"""
from __future__ import annotations

import csv
import html
import io
import os
import re
import uuid

PRACTICE = 'practice'
SOURCES = (
    ('both', 'Both', 'Real JAMB past questions and your practice questions'),
    ('jamb', 'Real JAMB only', 'Only past questions JAMB actually set on this novel'),
    ('school', 'Practice only', 'Only the practice questions your school uploaded'),
)
SOURCE_KEYS = tuple(k for k, _l, _d in SOURCES)
_SUBDIR = 'novels'
MAX_CHAPTER_CHARS = 200_000


# ---------------------------------------------------------------------------
# rows and settings
# ---------------------------------------------------------------------------

def key_for(title):
    from utils.myschool import novel_key
    return (novel_key(title) or '')[:120]


def get(title, create=False):
    """The library row for a novel (any spelling of its title), or None."""
    from models import db, JambNovel
    k = key_for(title)
    if not k:
        return None
    row = JambNovel.query.filter_by(key=k).first()
    if row is None and create:
        row = JambNovel(key=k, title=(title or '').strip()[:150], question_source='both')
        db.session.add(row)
        db.session.flush()
    return row


def _modes():
    """{novel key: question_source} for novels not set to 'both' (cached per request)."""
    try:
        from flask import g, has_app_context
        cached = getattr(g, '_novel_modes', None) if has_app_context() else None
    except Exception:
        cached = None
    if cached is not None:
        return cached
    from models import db, JambNovel
    try:
        out = {k: m for k, m in db.session.query(JambNovel.key, JambNovel.question_source).all()
               if m in ('jamb', 'school')}
    except Exception:
        db.session.rollback()
        out = {}
    try:
        from flask import g, has_app_context
        if has_app_context():
            g._novel_modes = out
    except Exception:
        pass
    return out


def forget_cache():
    try:
        from flask import g
        g.pop('_novel_modes', None)
    except Exception:
        pass


def mode_for(title):
    """'both' / 'jamb' / 'school' for a novel title or question tag."""
    from utils.myschool import same_novel
    modes = _modes()
    if not modes or not (title or '').strip():
        return 'both'
    k = key_for(title)
    if k in modes:
        return modes[k]
    for key, m in modes.items():
        if same_novel(key, title):
            return m
    return 'both'


# ---------------------------------------------------------------------------
# only the current novel: questions on JAMB's older texts stay out
# ---------------------------------------------------------------------------

UNKNOWN_BOOK = '?'


def _catalogued(topic, title=None):
    """The topic names a recommended text (built-in, the school's own, or the
    novel now being studied)."""
    from utils.myschool import novel_catalogue, same_novel
    t = (topic or '').strip()
    if not t:
        return False
    if title and same_novel(title, t):
        return True
    return any(same_novel(c['value'], t) for c in novel_catalogue())


def book_of(q, title=None):
    """The recommended text an English question is on: its tag, else (Novel
    section) the text JAMB set for its exam year, else UNKNOWN_BOOK; for a
    question filed elsewhere, a novel named in its tag or wording. None when
    it is not a novel question."""
    from utils import myschool as ms
    topic = (getattr(q, 'topic', None) or '').strip()
    if (getattr(q, 'section', None) or '') == 'novel':
        if _catalogued(topic, title):
            return topic
        return ms.novel_for_year(getattr(q, 'exam_year', None)) or UNKNOWN_BOOK
    if topic and not ms.is_generic_novel_tag(topic) and _catalogued(topic, title):
        return topic
    text = getattr(q, 'question_text', None) or ''
    from utils.novel_repair import _clearly_other, _title_in_text
    if text and not _clearly_other(text):
        # the book named, else one whose characters it names ("What did Mr Bepo…")
        return _title_in_text(text) or ms.book_from_characters(text)
    return None


def fits_novel(q, title):
    """May this question be served while ``title`` is the set novel? Every
    non-novel question may; a novel question only when it is on ``title`` (and
    the novel's question setting allows it). No title known: no filtering."""
    if not (title or '').strip():
        return True
    book = book_of(q, title)
    if book is None:
        return True
    from utils.myschool import same_novel
    return book != UNKNOWN_BOOK and same_novel(title, book) and allowed(q, title)


def other_novel_ids(subject_id, title):
    """Ids of a subject's questions on any novel but ``title`` (see fits_novel)
    — the Novel section, plus questions filed elsewhere whose tag or wording
    names a recommended text. Cached for the request."""
    if not subject_id or not (title or '').strip():
        return set()
    try:
        from flask import g, has_app_context
        cache = g.setdefault('_other_novel_ids', {}) if has_app_context() else {}
    except Exception:
        cache = {}
    key = (subject_id, title)
    if key in cache:
        return cache[key]
    import json
    from utils import bank_cache
    from utils.myschool import custom_novels
    fp = (bank_cache.subject_fingerprint(subject_id), json.dumps(sorted(_modes().items())),
          json.dumps(custom_novels(), sort_keys=True, default=str))
    out = bank_cache.get('other_novel_ids', key, fp, lambda: frozenset(_other_novel_ids(subject_id, title)))
    cache[key] = out
    return out


def _other_novel_ids(subject_id, title):
    from sqlalchemy import or_
    from models import MockJAMBQuestion as Q
    from utils.myschool import novel_catalogue
    words = set()
    for c in novel_catalogue():
        t = (c.get('title') or '').strip()
        t = t[4:] if t.lower().startswith('the ') else t
        if len(t) >= 6:
            words.add(t)
    t = title.split(' — ')[0].strip()
    t = t[4:] if t.lower().startswith('the ') else t
    if len(t) >= 6:
        words.add(t)
    from models import db
    topics = [tp for (tp,) in db.session.query(Q.topic).filter(
        Q.subject_id == subject_id, Q.topic.isnot(None), Q.topic != '').distinct().all()]
    named = [tp for tp in topics if _catalogued(tp, title)]
    conds = [Q.section == 'novel']
    if named:
        conds.append(Q.topic.in_(named))
    from utils.myschool import NOVEL_CHARACTERS, custom_novels
    for ns in list(NOVEL_CHARACTERS.values()) + [
            {'strong': [n.strip() for n in (r.get('characters') or '').split(',') if len(n.strip()) >= 3], 'weak': []}
            for r in custom_novels()]:
        words.update(ns.get('strong') or [])
        words.update(ns.get('weak') or [])
    conds += [Q.question_text.ilike('%' + w.replace('%', '').replace('_', ' ') + '%') for w in words]
    out = set()
    for row in (Q.query.filter(Q.subject_id == subject_id, or_(*conds))
                .with_entities(Q.id, Q.section, Q.topic, Q.exam_year, Q.question_text, Q.source).all()):
        if not fits_novel(row, title):
            out.add(row.id)
    return out


_CH_TAG = re.compile(r'^\s*(?:chapter|chap\.?|ch\.?)\s*(\d{1,3})\s*$', re.I)


def chapter_of(subtopic):
    """The chapter number a question is tagged with ("Chapter 3"), or None."""
    m = _CH_TAG.match(subtopic or '')
    return int(m.group(1)) if m else None


def chapter_tag(n):
    return ('Chapter %d' % n) if n else None


def is_practice(q):
    return (getattr(q, 'source', None) or '') == PRACTICE


def allowed(q, title=None):
    """May students get this question (study + Mock JAMB) under its novel's
    setting? Non-novel questions always may."""
    if (getattr(q, 'section', None) or '') != 'novel':
        return True
    m = mode_for(title or getattr(q, 'topic', None) or '')
    if m == 'jamb':
        return not is_practice(q)
    if m == 'school':
        return is_practice(q)
    return True


def hidden_clause(Q):
    """A filter for a question query that drops novel questions a novel's
    setting hides, or None when every novel is set to 'both'."""
    modes = _modes()
    if not modes:
        return None
    from sqlalchemy import and_, func, not_
    from models import db
    topics = [t for (t,) in db.session.query(Q.topic).filter(
        Q.section == 'novel', Q.mock_exam_id.is_(None), Q.topic.isnot(None)).distinct().all()]
    jamb_only = [t for t in topics if mode_for(t) == 'jamb']
    school_only = [t for t in topics if mode_for(t) == 'school']
    sec = func.coalesce(Q.section, '') == 'novel'
    src = func.coalesce(Q.source, '') == PRACTICE
    top = func.coalesce(Q.topic, '')
    parts = []
    if jamb_only:
        parts.append(not_(and_(sec, top.in_(jamb_only), src)))
    if school_only:
        parts.append(not_(and_(sec, top.in_(school_only), not_(src))))
    if not parts:
        return None
    return and_(*parts) if len(parts) > 1 else parts[0]


def counts(subject_id, title):
    """{'jamb': n, 'practice': n} stand-alone bank questions on a novel."""
    from models import MockJAMBQuestion as Q
    from utils.myschool import same_novel
    out = {'jamb': 0, 'practice': 0}
    if not subject_id:
        return out
    for topic, source in (Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None),
                                         Q.section == 'novel')
                          .with_entities(Q.topic, Q.source).all()):
        if same_novel(title, topic or ''):
            out['practice' if (source or '') == PRACTICE else 'jamb'] += 1
    return out


# ---------------------------------------------------------------------------
# PDF copy
# ---------------------------------------------------------------------------

def _folder():
    from utils.tenant_runtime import tenant_upload_folder
    path = os.path.join(tenant_upload_folder(), _SUBDIR)
    os.makedirs(path, exist_ok=True)
    return path


def pdf_path(novel):
    if not novel or not novel.pdf_name:
        return None
    p = os.path.join(_folder(), os.path.basename(novel.pdf_name))
    return p if os.path.exists(p) else None


def save_pdf(novel, file_storage):
    """Store an uploaded PDF for ``novel`` (replacing any earlier one). Raises
    ValueError with a message for the user."""
    from werkzeug.utils import secure_filename
    if not file_storage or not file_storage.filename:
        raise ValueError('Choose the PDF file first.')
    head = file_storage.stream.read(5)
    file_storage.stream.seek(0)
    if head != b'%PDF-':
        raise ValueError('That file is not a PDF.')
    stored = 'novel_%s.pdf' % uuid.uuid4().hex
    path = os.path.join(_folder(), stored)
    file_storage.save(path)
    old = pdf_path(novel)
    novel.pdf_name = stored
    novel.pdf_original = (secure_filename(file_storage.filename) or 'novel.pdf')[:200]
    novel.pdf_size = os.path.getsize(path)
    if old and old != path:
        try:
            os.remove(old)
        except OSError:
            pass
    return path


def remove_pdf(novel):
    p = pdf_path(novel)
    if p:
        try:
            os.remove(p)
        except OSError:
            pass
    novel.pdf_name = novel.pdf_original = None
    novel.pdf_size = None


def nice_size(n):
    if not n:
        return ''
    if n >= 1024 * 1024:
        return '%.1f MB' % (n / 1024 / 1024)
    return '%d KB' % max(1, round(n / 1024))


# ---------------------------------------------------------------------------
# chapters
# ---------------------------------------------------------------------------

def clean_body(text):
    t = (text or '').replace('\r\n', '\n').replace('\r', '\n').replace(' ', ' ')
    t = re.sub(r'[ \t]+\n', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()[:MAX_CHAPTER_CHARS]


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9’']+", text or ''))


def read_minutes(words, wpm=None):
    """Minutes to read ``words`` at the student's pace (utils.novel_reading.pace),
    else the usual student pace."""
    from utils.novel_reading import DEFAULT_WPM
    return max(1, -(-(words or 0) // (wpm or DEFAULT_WPM)))


_BREAK = re.compile(r'^\s*(?:\*\s*){3,}$|^\s*(?:-\s*){3,}$|^\s*#\s*$')


def paragraphs(text):
    """Paragraphs of a pasted chapter. With blank lines between paragraphs,
    lines inside one paragraph are joined (text copied from a PDF breaks every
    line); without any blank line, each line is its own paragraph. ``***``
    on its own line is a scene break (returned as None)."""
    t = clean_body(text)
    if not t:
        return []
    out = []
    if '\n\n' in t:
        for block in t.split('\n\n'):
            lines = [ln.strip() for ln in block.split('\n') if ln.strip()]
            if len(lines) == 1 and _BREAK.match(lines[0]):
                out.append(None)
                continue
            joined = ''
            for ln in lines:
                if joined.endswith('-') and not joined.endswith(' -') and ln[:1].islower():
                    joined = joined[:-1] + ln         # a word split over two lines
                else:
                    joined = (joined + ' ' + ln).strip()
            if joined:
                out.append(joined)
    else:
        for ln in t.split('\n'):
            ln = ln.strip()
            if ln:
                out.append(None if _BREAK.match(ln) else ln)
    return out


def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])_(.+?)_(?!\w)', r'<em>\1</em>', s)
    return s


def chapter_html(text):
    """Safe HTML for a chapter: paragraphs, scene breaks, **bold**, _italic_,
    '#' headings and lists (see ``summary_html``; in a chapter a heading needs
    '#' or a list right after it, and a line starting with a dash used for
    dialogue is not a list)."""
    return summary_html(text, chapter=True)


_BULLET = re.compile(r'^\s*(?:[*\-•–]|\d{1,2}[.)])\s+(.+)$')
_BULLET_CH = re.compile(r'^\s*(?:[*•]|\d{1,2}[.)])\s+(.+)$')      # in a chapter: no dashes (dialogue)
_HASH = re.compile(r'^\s*#{1,4}\s+(.+?)\s*#*\s*$')
_LABEL = re.compile(r'^((?:\*\*)?[^:.!?]{2,60}?(?:\*\*)?):\s+(.+)$')


def _heading_like(ln, nxt):
    """A short line with no closing punctuation, followed by a list or a new
    paragraph: a heading the writer typed without '#' (e.g. "Characters to
    Note")."""
    t = ln.strip().strip('*').strip()
    if not t or len(t) > 70 or len(t.split()) > 9 or _BULLET.match(ln) or _BREAK.match(ln):
        return False
    if t[-1] in '.,;!?"”’\')' or t[-1] == ':' and nxt is None:
        return False
    return nxt is None or bool(_BULLET.match(nxt))


def _li(t):
    """A list item, with a leading "Label:" in bold (e.g. "Ade's father: …")."""
    m = _LABEL.match(t)
    if m and '**' not in m.group(2)[:0] and len(m.group(1).split()) <= 7:
        label = m.group(1).strip('*').strip()
        return '<strong>%s:</strong> %s' % (_inline(label), _inline(m.group(2)))
    return _inline(t)


_PARA_END = '.!?"\u201d\u2019)\u2026:'


def reflow_long_blocks(t):
    """A chapter copied from a PDF often has a blank line only after its
    title, so the whole story would join into one wall of text. In a long
    block (12+ lines), a short line ending a sentence ends a paragraph (the
    last line of a paragraph in a PDF is shorter than the rest); when the
    lines are long (pasted from Word or a website), each line is a paragraph."""
    out = []
    for block in t.split('\n\n'):
        lines = [ln for ln in block.split('\n') if ln.strip()]
        if len(lines) < 12:
            out.append(block)
            continue
        lens = sorted(len(ln.strip()) for ln in lines)
        med = lens[len(lens) // 2]
        if med > 110:
            out.append('\n\n'.join(lines))
            continue
        paras, cur = [], []
        for i, ln in enumerate(lines):
            cur.append(ln)
            st = ln.strip()
            if i < len(lines) - 1 and len(st) < 0.8 * med and st[-1:] in _PARA_END:
                paras.append('\n'.join(cur))
                cur = []
        if cur:
            paras.append('\n'.join(cur))
        out.append('\n\n'.join(paras))
    return '\n\n'.join(out)


def summary_html(text, chapter=False):
    """Safe HTML for a summary or study notes: headings ('#' lines, or short
    lines standing alone or before a list), bullet and numbered lists (with
    lines that wrap joined into their item), paragraphs, **bold**, _italic_,
    and ``***`` breaks."""
    from markupsafe import Markup
    t = clean_body(text)
    if not t:
        return Markup('')
    if chapter and '\n\n' in t:
        t = reflow_long_blocks(t)
    each_line = '\n\n' not in t               # no blank lines at all: every line is its own paragraph
    blocks = [t] if each_line else t.split('\n\n')
    bullet = _BULLET_CH if chapter else _BULLET
    out = []
    for block in blocks:
        lines = [ln.rstrip() for ln in block.split('\n') if ln.strip()]
        para, items, kind = [], [], None

        def flush_para():
            if para:
                joined = ''
                for ln in para:
                    if joined.endswith('-') and not joined.endswith(' -') and ln[:1].islower():
                        joined = joined[:-1] + ln
                    else:
                        joined = (joined + ' ' + ln).strip()
                out.append('<p>%s</p>' % _inline(joined))
                para.clear()

        def flush_list():
            nonlocal kind
            if items:
                tag = 'ol' if kind == 'ol' else 'ul'
                out.append('<%s>\n%s\n</%s>' % (tag, '\n'.join('<li>%s</li>' % _li(x) for x in items), tag))
                items.clear()
            kind = None

        alone = len(lines) == 1
        for k, ln in enumerate(lines):
            nxt = lines[k + 1] if k + 1 < len(lines) else None
            if _BREAK.match(ln):
                flush_para(); flush_list(); out.append('<hr class="nr-break">')
                continue
            h = _HASH.match(ln)
            heading = False
            if not h and not para:
                if chapter:              # only before a list, never a lone short line of the story
                    heading = nxt is not None and bool(bullet.match(nxt)) and _heading_like(ln, nxt)
                else:
                    heading = _heading_like(ln, nxt if not alone else None)
            if h or heading:
                flush_para(); flush_list()
                out.append('<h3 class="nr-h">%s</h3>' % _inline((h.group(1) if h else ln.strip()).strip('*').strip()))
                continue
            b = bullet.match(ln)
            if b:
                flush_para()
                k2 = 'ol' if re.match(r'^\s*\d', ln) else 'ul'
                if kind and kind != k2:
                    flush_list()
                kind = k2
                items.append(b.group(1).strip())
                continue
            if items and not each_line:                # a wrapped line of the last item
                items[-1] = (items[-1] + ' ' + ln.strip()).strip()
                continue
            flush_list()
            para.append(ln.strip())
            if each_line:
                flush_para()
        flush_para(); flush_list()
    return Markup('\n'.join(out))


_CH_HEAD = re.compile(r'^\s*(?:chapter|chap\.?)\s+([0-9]+|[ivxlcdm]+|[a-z-]+)\b[\s.:\-–—]*(.*)$', re.I)
_WORDNUM = {w: i for i, w in enumerate(
    'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
    'seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four twenty-five '
    'twenty-six twenty-seven twenty-eight twenty-nine thirty'.split(), 1)}


def _roman(s):
    vals = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
    total, prev = 0, 0
    for ch in reversed(s.lower()):
        v = vals.get(ch, 0)
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total


def _chapter_no(tok):
    tok = tok.lower()
    if tok.isdigit():
        return int(tok)
    if tok in _WORDNUM:
        return _WORDNUM[tok]
    if re.fullmatch(r'[ivxlcdm]+', tok):
        return _roman(tok) or None
    return None


def split_chapters(text):
    """Split a whole book pasted at once on its "Chapter N" headings:
    [(number, title, body)]. Text before the first heading is dropped when it
    is short (a title page); [] when there are no headings."""
    t = clean_body(text)
    lines = t.split('\n')
    heads = []
    for i, ln in enumerate(lines):
        m = _CH_HEAD.match(ln)
        if m and len(ln) <= 120:
            n = _chapter_no(m.group(1))
            if n:
                heads.append((i, n, m.group(2).strip(' .:-–—')))
    if not heads:
        return []
    out = []
    for j, (i, n, title) in enumerate(heads):
        end = heads[j + 1][0] if j + 1 < len(heads) else len(lines)
        body = '\n'.join(lines[i + 1:end]).strip()
        if not title:                         # "CHAPTER ONE" then the title on the next line
            nxt = body.split('\n', 1)
            if nxt and nxt[0].strip() and len(nxt[0].strip()) <= 80 and len(nxt) > 1 and \
                    not nxt[0].strip().endswith(('.', '?', '!', '"', '”')):
                title, body = nxt[0].strip(), nxt[1].strip()
        out.append((n, title[:200], body))
    return out


# ---------------------------------------------------------------------------
# practice questions: parsing
# ---------------------------------------------------------------------------

_Q_START = re.compile(r'^\s*(?:Q(?:uestion)?\s*)?(\d{1,3})\s*[.)\]:-]\s*(.*)$', re.I)
_OPT = re.compile(r'^\s*\(?([A-Ea-e])\s*[.)\]:]\s*(.*)$')
_ANS = re.compile(r'^\s*(?:answer|ans|correct(?:\s+(?:answer|option))?|key)\s*[:.=\-]?\s*\(?([A-Ea-e])\)?\b(.*)$', re.I)
_WHY = re.compile(r'^\s*(?:explanation|why|reason|solution)\s*[:.\-]\s*(.*)$', re.I)
_CHAP = re.compile(r'^\s*(?:chapter|chap\.?|ch\.?)\s*[:.\-]?\s*([0-9]+|[ivxlcdm]+|[a-z-]+)\s*$', re.I)


def _blank():
    return {'question': [], 'options': {}, 'answer': '', 'explanation': [], 'chapter': None, '_last': 'q'}


def _finish(cur, out, errors, n):
    if cur is None:
        return
    text = ' '.join(x for x in cur['question'] if x).strip()
    opts = cur['options']
    if not text and not opts:
        return
    label = 'Question %s' % (n or len(out) + len(errors) + 1)
    if not text:
        errors.append('%s: no question text.' % label)
        return
    missing = [k for k in 'ABCD' if not opts.get(k)]
    if missing:
        errors.append('%s ("%s…"): option %s missing.' % (label, text[:40], '/'.join(missing)))
        return
    ans = cur['answer'].upper()
    if ans not in opts:
        errors.append('%s ("%s…"): no answer line (e.g. "Answer: B").' % (label, text[:40]))
        return
    out.append({'question_text': text, 'option_a': opts['A'], 'option_b': opts['B'],
                'option_c': opts['C'], 'option_d': opts['D'], 'option_e': opts.get('E') or None,
                'correct_option': ans, 'explanation': '\n'.join(cur['explanation']).strip() or None,
                'chapter': cur['chapter']})


def parse_text(raw):
    """Questions typed or pasted as blocks::

        1. Why did Mr Bepo leave the school?
        A. He retired   B. ...  (one option per line, or several on one line)
        C. ...
        D. ...
        Answer: B
        Explanation: ...      (optional, may run over several lines)
        Chapter: 3            (optional)

    or one per line, ``question | A | B | C | D | answer [| explanation]``.
    Returns (questions, errors)."""
    out, errors = [], []
    raw = (raw or '').replace('\r\n', '\n').replace('\r', '\n')
    lines = raw.split('\n')
    if any(ln.count('|') >= 5 or ln.count('\t') >= 5 for ln in lines):
        for i, ln in enumerate(lines, 1):
            if not ln.strip():
                continue
            parts = [c.strip() for c in (ln.split('\t') if ln.count('\t') >= 5 else ln.split('|'))]
            if len(parts) < 6:
                errors.append('Line %d: needs question | A | B | C | D | answer.' % i)
                continue
            ans = parts[5][:1].upper()
            if not parts[0] or ans not in 'ABCD' or not all(parts[1:5]):
                errors.append('Line %d ("%s…"): check the options and the answer letter.' % (i, parts[0][:40]))
                continue
            out.append({'question_text': parts[0], 'option_a': parts[1], 'option_b': parts[2],
                        'option_c': parts[3], 'option_d': parts[4], 'option_e': None,
                        'correct_option': ans, 'explanation': (parts[6] if len(parts) > 6 else '') or None,
                        'chapter': None})
        return out, errors

    cur, num = None, None
    for ln in lines:
        s = ln.strip()
        if not s:
            if cur is not None and cur['_last'] == 'why':
                cur['explanation'].append('')
            continue
        m = _Q_START.match(s)
        # a numbered line starts a new question once the current one has its
        # options (so "1." inside a question's text isn't mistaken for one)
        if m and (cur is None or cur['options'] or not cur['question']):
            _finish(cur, out, errors, num)
            cur, num = _blank(), m.group(1)
            cur['question'].append(m.group(2).strip())
            continue
        if cur is None:
            cur, num = _blank(), None
        a = _ANS.match(s)
        if a and cur['options']:
            cur['answer'] = a.group(1).upper()
            rest = a.group(2).strip(' .:-–—')
            w = _WHY.match(rest) if rest else None
            if w:
                cur['explanation'].append(w.group(1).strip()); cur['_last'] = 'why'
            else:
                cur['_last'] = 'ans'
            continue
        w = _WHY.match(s)
        if w and cur['options']:
            cur['explanation'].append(w.group(1).strip()); cur['_last'] = 'why'
            continue
        c = _CHAP.match(s)
        if c and cur['options']:
            cur['chapter'] = _chapter_no(c.group(1)); cur['_last'] = 'chap'
            continue
        o = _OPT.match(s)
        if o and cur['_last'] in ('q', 'opt') and (cur['question'] or cur['options']):
            # several options on one line: "A. x   B. y   C. z"
            pieces = re.split(r'\s{2,}(?=\(?[A-Ea-e]\s*[.)\]:]\s)|\s+(?=\(?[B-Eb-e][.)\]]\s)', s)
            for p in pieces:
                pm = _OPT.match(p)
                if pm:
                    cur['options'][pm.group(1).upper()] = pm.group(2).strip()
            cur['_last'] = 'opt'
            continue
        if cur['_last'] == 'why':
            cur['explanation'].append(s)
        elif cur['_last'] == 'opt' and cur['options']:
            k = sorted(cur['options'])[-1]
            cur['options'][k] = (cur['options'][k] + ' ' + s).strip()
        else:
            cur['question'].append(s)
    _finish(cur, out, errors, num)
    return out, errors


_SHEET_ALIASES = {
    'question': 'question', 'question text': 'question', 'q': 'question',
    'a': 'a', 'option a': 'a', 'b': 'b', 'option b': 'b', 'c': 'c', 'option c': 'c',
    'd': 'd', 'option d': 'd', 'e': 'e', 'option e': 'e',
    'answer': 'answer', 'correct': 'answer', 'correct option': 'answer', 'correct answer': 'answer', 'key': 'answer',
    'explanation': 'explanation', 'why': 'explanation', 'solution': 'explanation', 'reason': 'explanation',
    'chapter': 'chapter', 'chap': 'chapter',
}


def parse_sheet(data, filename):
    """Questions from an Excel / CSV sheet with columns Question, A, B, C, D,
    Answer, and optionally Explanation and Chapter. Returns (questions, errors)."""
    name = (filename or '').lower()
    rows = []
    if name.endswith('.csv'):
        rows = list(csv.reader(io.StringIO(data.decode('utf-8-sig', errors='ignore'))))
    else:
        try:
            from openpyxl import load_workbook
            ws = load_workbook(io.BytesIO(data), read_only=True, data_only=True).active
            rows = [[('' if c is None else str(c)) for c in r] for r in ws.iter_rows(values_only=True)]
        except Exception:
            return [], ['That file could not be read. Use an Excel (.xlsx) or CSV file.']
    if not rows:
        return [], ['The file is empty.']
    keys = [_SHEET_ALIASES.get((h or '').strip().lower(), '') for h in rows[0]]
    if 'question' not in keys or 'answer' not in keys:
        return [], ['The first row must name the columns: Question, A, B, C, D, Answer (Explanation and Chapter are optional).']
    out, errors = [], []
    for i, r in enumerate(rows[1:], 2):
        d = {k: (str(v).strip() if v is not None else '') for k, v in zip(keys, r) if k}
        if not d.get('question'):
            continue
        ans = d.get('answer', '')
        letter = ans[:1].upper() if len(ans) <= 2 else ''
        if not letter:
            for k in 'abcde':
                if d.get(k) and d[k].lower() == ans.lower():
                    letter = k.upper()
        if letter not in 'ABCDE' or not letter or not all(d.get(k) for k in 'abcd') or not d.get(letter.lower()):
            errors.append('Row %d ("%s…"): check the options and the answer.' % (i, d['question'][:40]))
            continue
        out.append({'question_text': d['question'], 'option_a': d['a'], 'option_b': d['b'],
                    'option_c': d['c'], 'option_d': d['d'], 'option_e': d.get('e') or None,
                    'correct_option': letter, 'explanation': d.get('explanation') or None,
                    'chapter': _chapter_no(d['chapter']) if d.get('chapter') else None})
    return out, errors


# ---------------------------------------------------------------------------
# practice questions: saving
# ---------------------------------------------------------------------------

def _norm(t):
    return re.sub(r'\s+', ' ', (t or '').lower()).strip()


def add_practice(subject, title, rows, chapter=None, user_id=None):
    """Add parsed practice questions on ``title`` to the bank. Questions whose
    text is already in the subject's bank are skipped. Returns (added, duplicates)."""
    from sqlalchemy import func
    from models import db, MockJAMBQuestion as Q
    from utils.latex_wrap import normalize
    seen = {_norm(t) for (t,) in db.session.query(Q.question_text).filter(
        Q.subject_id == subject.id, Q.mock_exam_id.is_(None), Q.section == 'novel').all()}
    order = (db.session.query(func.coalesce(func.max(Q.order), 0))
             .filter(Q.mock_exam_id.is_(None), Q.subject_id == subject.id).scalar()) or 0
    added = dupes = 0
    for r in rows:
        n = _norm(r['question_text'])
        if n in seen:
            dupes += 1
            continue
        seen.add(n)
        order += 1
        ch = r.get('chapter') or chapter
        q = Q(mock_exam_id=None, subject_id=subject.id, section='novel', exam_body='JAMB',
              source=PRACTICE, topic=title[:100], subtopic=('Chapter %d' % ch) if ch else None,
              question_text=normalize(r['question_text']),
              option_a=normalize(r['option_a'])[:400], option_b=normalize(r['option_b'])[:400],
              option_c=normalize(r['option_c'])[:400], option_d=normalize(r['option_d'])[:400],
              option_e=(normalize(r['option_e'])[:400] if r.get('option_e') else None),
              correct_option=r['correct_option'], explanation=(normalize(r['explanation'])
                                                               if r.get('explanation') else None),
              explanation_source=('staff' if r.get('explanation') else None),
              question_type='objective', marks=1, order=order)
        db.session.add(q)
        added += 1
    return added, dupes


def practice_questions(subject_id, title):
    from models import MockJAMBQuestion as Q
    from utils.myschool import same_novel
    if not subject_id:
        return []
    rows = (Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None), Q.section == 'novel',
                           Q.source == PRACTICE).order_by(Q.id.desc()).all())
    return [q for q in rows if same_novel(title, q.topic or '')]


# ---------------------------------------------------------------------------
# the library page
# ---------------------------------------------------------------------------

def library(subject_id=None):
    """Every novel in the catalogue (plus any with a library row), newest set
    text first: [{value, title, author, years, row, chapters, has_pdf, jamb, practice, mode}]."""
    from models import JambNovel, JambNovelChapter, db
    from sqlalchemy import func
    from utils.myschool import novel_catalogue, same_novel
    rows = {r.key: r for r in JambNovel.query.all()}
    ch = dict(db.session.query(JambNovelChapter.novel_id, func.count(JambNovelChapter.id))
              .group_by(JambNovelChapter.novel_id).all())
    cat = list(novel_catalogue())
    keys = {key_for(c['value']) for c in cat}
    for r in rows.values():
        if r.key not in keys:
            t, _, a = r.title.partition(' — ')
            cat.append({'value': r.title, 'title': t, 'author': a, 'years': ''})
    out = []
    for c in cat:
        r = rows.get(key_for(c['value']))
        n = counts(subject_id, c['value']) if subject_id else {'jamb': 0, 'practice': 0}
        out.append(dict(c, key=key_for(c['value']), row=r, chapters=(ch.get(r.id, 0) if r else 0),
                        has_pdf=bool(r and r.pdf_name), jamb=n['jamb'], practice=n['practice'],
                        mode=(r.question_source if r and r.question_source in SOURCE_KEYS else 'both')))
    return out


def english_subject():
    """The school's Use of English subject (even with no questions yet), or None."""
    from models import Subject
    from utils.jamb_blueprint import norm_subject
    for s in Subject.query.filter(Subject.name.ilike('%english%')).order_by(Subject.id).all():
        if norm_subject(s.name) == 'english language':
            return s
    return None


def entry(key):
    """The library entry (see ``library``) for a novel key, with its question
    counts, or None."""
    for e in library():
        if e['key'] == key:
            eng = english_subject()
            if eng is not None:
                n = counts(eng.id, e['value'])
                e.update(jamb=n['jamb'], practice=n['practice'])
            return e
    return None
