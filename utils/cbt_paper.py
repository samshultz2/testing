"""Printable A4 question paper for a CBT exam (PDF, and PNG pages of it).

Questions and options are typeset the way they look on screen: running text in
a serif face and every ``\\( … \\)`` / ``$ … $`` formula laid out by
:mod:`utils.texbox` (stacked fractions, radicals, scripts, matrices …), so a
maths or science paper prints like a typeset exam rather than raw LaTeX.

Versions (``opts['version']``):

* ``paper``    — for candidates: questions and options only.
* ``marked``   — teacher's copy: the correct option of each question circled.
* ``key_end``  — the candidates' paper followed by an answer-key page.
* ``key``      — the answer key alone.

Other options: ``cols`` (1 or 2 columns), ``size`` ('s' | 'm' | 'l'),
``name_box`` (candidate name / class / number lines) and ``instructions``.
"""
from __future__ import annotations

import io
import os
import re

from utils.texbox import Fonts, typeset, Box
from utils.latex_wrap import normalize as _normalize, lists_text


def wrap_bare(text):
    """Question text ready for the paper: LaTeX made displayable, lists as lines."""
    return lists_text(_normalize(text))

PT_SIZES = {'s': 10.0, 'm': 11.0, 'l': 12.5}
VERSIONS = ('paper', 'marked', 'key_end', 'key')
KEY_COLS = 10         # answer-key column pairs across the page (25 questions each)
INK = (0.06, 0.07, 0.10)
MUTED = (0.38, 0.42, 0.48)
RULE = (0.80, 0.83, 0.87)

# --------------------------------------------------------------------------- #
# Text → inline items
# --------------------------------------------------------------------------- #
_MATH = re.compile(r"\\\((.+?)\\\)|\\\[(.+?)\\\]|\$\$(.+?)\$\$|(?<![\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)", re.S)
_TABLE = re.compile(r"\[table:\s*((?:\[/?[bu]\]|[^\]])*)\]\n?", re.S)
_IMG = re.compile(r"\[img:\s*([^\]\s]+)\s*\]\n?")
_MARK = re.compile(r"\[(/?)([bu])\]")
_SCRIPT = re.compile(r"(?<=[A-Za-z0-9\)\]])([_^])(?:\(([^()\s]{1,12})\)|([A-Za-z0-9]{1,2})(?![A-Za-z0-9_]))")
_MATHLIVE = [(r'\exponentialE', 'e'), (r'\imaginaryI', 'i'), (r'\imaginaryJ', 'j'),
             (r'\differentialD', r'\mathrm{d}'), (r'\capitalDifferentialD', r'\mathrm{D}')]


def _clean_tex(s):
    for a, b in _MATHLIVE:
        s = s.replace(a, b)
    return re.sub(r'\\placeholder(\[[^\]]*\])?\{[^{}]*\}', '', s)


class Inline:
    """One inline piece: a word, a space, a maths box or a line break."""
    __slots__ = ('kind', 'text', 'style', 'u', 'box', 'w', 'h', 'd', 'size')

    def __init__(self, kind, size, text='', style='R', u=False, box=None):
        self.kind, self.size, self.text, self.style, self.u, self.box = kind, size, text, style, u, box
        if kind == 'word':
            self.w = Fonts.width(text, style, size)
            self.h, self.d = size * .72, size * .24
        elif kind == 'space':
            self.w = Fonts.width(' ', 'R', size)
            self.h = self.d = 0
        elif kind in ('box', 'display'):
            self.w, self.h, self.d = box.w, box.h, box.d
        else:
            self.w = self.h = self.d = 0

    def draw(self, c, x, y):
        if self.kind == 'word':
            c.setFillColorRGB(*INK)
            Fonts.draw(c, x, y, self.text, self.style, self.size)
            if self.u:
                c.setStrokeColorRGB(*INK)
                c.setLineWidth(max(.5, self.size * .055))
                c.line(x, y - self.size * .13, x + self.w, y - self.size * .13)
        elif self.kind in ('box', 'display'):
            self.box.draw(c, x, y)


def _script_box(text, kind, size):
    """``I_o`` style scripts in plain text, as a raised/lowered small run."""
    from utils.texbox import Glyph, Shift
    g = Glyph(text, size * .72, 'R')
    return Shift(g, size * .36 if kind == '^' else -size * .16)


def _words(text, size, style, u, out):
    """Split plain text into word / space / break items (keeps scripts)."""
    lines = text.split('\n')
    for li, line in enumerate(lines):
        if li:
            out.append(Inline('br', size))
        parts = re.split(r'( +)', line)
        for p in parts:
            if not p:
                continue
            if p.startswith(' '):
                out.append(Inline('space', size))
                continue
            pos = 0
            for m in _SCRIPT.finditer(p):
                if m.start() > pos:
                    out.append(Inline('word', size, p[pos:m.start()], style, u))
                body = m.group(2) or m.group(3)
                out.append(Inline('box', size, box=_script_box(body, m.group(1), size)))
                pos = m.end()
            if pos < len(p):
                out.append(Inline('word', size, p[pos:], style, u))


def _styled(text, size, base, out):
    """Plain text with [b]…[/b] / [u]…[/u] marks → items."""
    bold = under = False
    pos = 0
    for m in _MARK.finditer(text):
        if m.start() > pos:
            st = ('B' if bold else 'R') if base == 'R' else base
            _words(text[pos:m.start()], size, st, under, out)
        on = m.group(1) != '/'
        if m.group(2) == 'b':
            bold = on
        else:
            under = on
        pos = m.end()
    if pos < len(text):
        st = ('B' if bold else 'R') if base == 'R' else base
        _words(text[pos:], size, st, under, out)


def rich(text, size, max_w, style='R'):
    """Text → list of blocks: ``('p', [Inline…])``, ``('table', rows)`` or
    ``('img', src)``. Display maths becomes an Inline of kind 'display'."""
    s = re.sub(r"\[(/?)([bu])\)", r"[\1\2]", str(text or '')).replace('\r\n', '\n').replace('\r', '\n')
    blocks, cur = [], []

    def flush():
        nonlocal cur
        while cur and cur[-1].kind in ('space', 'br'):
            cur.pop()
        if cur:
            blocks.append(('p', cur))
        cur = []

    if '\\begin{' in s:
        # LaTeX tables (\begin{tabular} …) as the [table: …] rows below
        from utils.latex_wrap import split_tabular
        from utils.mathtext import tabular_parse, tabular_cell_text
        parts = split_tabular(s)
        if len(parts) > 1:
            s = ''
            for i, part in enumerate(parts):
                t = tabular_parse(part) if i % 2 else None
                if t is None:
                    s += part
                    continue
                rows = []
                for row in t['rows']:
                    cells = []
                    for c, span, _ in row:      # a spanning cell, then blanks under the columns it covers
                        cells += [tabular_cell_text(c).replace('|', '/').replace(';', ',')] + [''] * (span - 1)
                    rows.append(cells)
                s += '\n[table: %s]\n' % ' ; '.join(' | '.join(r) for r in rows)
    pos = 0
    tokens = []
    for m in re.finditer(r"%s|%s" % (_TABLE.pattern, _IMG.pattern), s, re.S):
        tokens.append((m.start(), m.end(), m))
    chunks = []
    for a, b, m in tokens:
        chunks.append(('t', s[pos:a]))
        if m.group(0).startswith('[table'):
            chunks.append(('table', m.group(1)))
        else:
            chunks.append(('img', m.group(2)))
        pos = b
    chunks.append(('t', s[pos:]))
    for kind, val in chunks:
        if kind == 'table':
            flush()
            rows = [[c.strip() for c in r.split('|')] for r in val.split(';') if r.strip()]
            if rows:
                blocks.append(('table', rows))
            continue
        if kind == 'img':
            flush()
            blocks.append(('img', val))
            continue
        p = 0
        for m in _MATH.finditer(val):
            if m.start() > p:
                _styled(val[p:m.start()], size, style, cur)
            tex = m.group(1) or m.group(2) or m.group(3) or m.group(4) or ''
            display = bool(m.group(2) or m.group(3))
            box = typeset(_clean_tex(tex), size, display=display, max_w=max_w)
            cur.append(Inline('display' if display else 'box', size, box=box))
            p = m.end()
        if p < len(val):
            _styled(val[p:], size, style, cur)
    flush()
    return blocks


# --------------------------------------------------------------------------- #
# Layout of inline items into lines
# --------------------------------------------------------------------------- #
def lines_of(items, width, size):
    """Greedy line breaking at spaces / breaks; display maths on its own line."""
    lines, cur, w = [], [], 0.0
    pending_space = None

    def push():
        nonlocal cur, w
        lines.append(cur)
        cur, w = [], 0.0

    for it in items:
        if it.kind == 'br':
            push()
            pending_space = None
            continue
        if it.kind == 'display':
            if cur:
                push()
            lines.append([it])
            pending_space = None
            continue
        if it.kind == 'space':
            if cur:
                pending_space = it
            continue
        extra = pending_space.w if pending_space else 0
        if cur and w + extra + it.w > width:
            push()
            extra = 0
        elif pending_space:
            cur.append(pending_space)
            w += pending_space.w
        pending_space = None
        cur.append(it)
        w += it.w
    if cur:
        push()
    return lines


def line_metrics(line, size):
    asc = max([size * .74] + [i.h for i in line])
    desc = max([size * .26] + [i.d for i in line])
    return asc, desc


class Para:
    """Inline items wrapped to a width; ``height`` after ``wrap``."""

    def __init__(self, items, size, lead=1.3):
        self.items, self.size, self.lead = items, size, lead
        self.lines, self.height, self.width = [], 0.0, 0.0

    def natural_width(self):
        w, best = 0.0, 0.0
        for it in self.items:
            if it.kind == 'br':
                best, w = max(best, w), 0.0
            else:
                w += it.w
        return max(best, w)

    def wrap(self, width):
        self.width = width
        self.lines = lines_of(self.items, width, self.size)
        gap = self.size * (self.lead - 1.0)
        self.metrics = [line_metrics(l, self.size) for l in self.lines]
        self.height = sum(a + d for a, d in self.metrics) + gap * max(0, len(self.lines) - 1)
        return self.height

    def draw(self, c, x, top):
        gap = self.size * (self.lead - 1.0)
        y = top
        for line, (a, d) in zip(self.lines, self.metrics):
            y -= a
            if len(line) == 1 and line[0].kind == 'display':
                line[0].draw(c, x + (self.width - line[0].w) / 2, y)
            else:
                xx = x
                for it in line:
                    it.draw(c, xx, y)
                    xx += it.w
            y -= d + gap


# --------------------------------------------------------------------------- #
# Blocks: paragraph, table, image
# --------------------------------------------------------------------------- #
class TableBlock:
    def __init__(self, rows, size):
        self.rows, self.size = rows, size

    def wrap(self, width):
        s = self.size * .92
        n = max(len(r) for r in self.rows)
        self.n = n
        self.cells = []
        for i, r in enumerate(self.rows):
            row = []
            for j in range(n):
                txt = r[j] if j < len(r) else ''
                items = []
                _styled(txt, s, 'B' if i == 0 else 'R', items)
                row.append(Para(items, s, 1.15))
            self.cells.append(row)
        pad = s * .45
        nat = [max(self.cells[i][j].natural_width() for i in range(len(self.cells))) + 2 * pad for j in range(n)]
        total = sum(nat)
        if total > width:
            nat = [w * width / total for w in nat]
        self.colw = nat
        self.rowh = []
        for row in self.cells:
            self.rowh.append(max(p.wrap(self.colw[j] - 2 * pad) for j, p in enumerate(row)) + 2 * pad * .8)
        self.pad = pad
        self.w = sum(self.colw)
        self.height = sum(self.rowh)
        return self.height

    def draw(self, c, x, top):
        c.setStrokeColorRGB(*MUTED)
        c.setLineWidth(.6)
        y = top
        for i, row in enumerate(self.cells):
            h = self.rowh[i]
            if i == 0:
                c.setFillColorRGB(.94, .95, .97)
                c.rect(x, y - h, self.w, h, stroke=0, fill=1)
            xx = x
            for j, p in enumerate(row):
                p.draw(c, xx + self.pad, y - self.pad * .8)
                xx += self.colw[j]
            y -= h
        # grid
        c.setStrokeColorRGB(*MUTED)
        c.rect(x, top - self.height, self.w, self.height, stroke=1, fill=0)
        yy = top
        for h in self.rowh[:-1]:
            yy -= h
            c.line(x, yy, x + self.w, yy)
        xx = x
        for w in self.colw[:-1]:
            xx += w
            c.line(xx, top, xx, top - self.height)


class ImageBlock:
    def __init__(self, reader, max_h):
        self.reader, self.max_h = reader, max_h

    def wrap(self, width):
        iw, ih = self.reader.getSize()
        k = min(width * .72 / iw, self.max_h / ih, 1.6)
        self.w, self.h = iw * k, ih * k
        self.height = self.h
        return self.h

    def draw(self, c, x, top):
        c.drawImage(self.reader, x, top - self.h, self.w, self.h, mask='auto')


def load_image(src, root=None):
    """ImageReader for a /static/ path or an https URL (≤4 MB), else None."""
    from reportlab.lib.utils import ImageReader
    if not src:
        return None
    try:
        if src.startswith('/static/'):
            base = root
            if base is None:
                from flask import current_app
                base = current_app.root_path
            p = os.path.realpath(os.path.join(base, src.split('?')[0].lstrip('/')))
            if not p.startswith(os.path.realpath(os.path.join(base, 'static')) + os.sep) or not os.path.exists(p):
                return None
            return _reader_from_bytes(open(p, 'rb').read())
        if src.startswith('https://'):
            import requests
            r = requests.get(src, timeout=8, stream=True, headers={'User-Agent': 'Mozilla/5.0'})
            if r.status_code != 200:
                return None
            buf = io.BytesIO()
            for chunk in r.iter_content(65536):
                buf.write(chunk)
                if buf.tell() > 4 * 1024 * 1024:
                    return None
            return _reader_from_bytes(buf.getvalue())
    except Exception:
        return None
    return None


def _reader_from_bytes(raw):
    """Decode through Pillow (rejects non-images, flattens transparency)."""
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    im = Image.open(io.BytesIO(raw))
    im.load()
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, 'white')
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != 'RGB':
        im = im.convert('RGB')
    if max(im.size) > 1800:
        im.thumbnail((1800, 1800))
    return ImageReader(im)


def blocks_to_parts(blocks, size, images, max_img_h):
    parts = []
    for kind, val in blocks:
        if kind == 'p':
            parts.append(Para(val, size))
        elif kind == 'table':
            parts.append(TableBlock(val, size))
        elif kind == 'img':
            rd = images(val)
            if rd is not None:
                parts.append(ImageBlock(rd, max_img_h))
    return parts


# --------------------------------------------------------------------------- #
# Flowables
# --------------------------------------------------------------------------- #
def _flowable_base():
    from reportlab.platypus import Flowable
    return Flowable


class QuestionFlowable:
    """Built lazily on a reportlab Flowable subclass (see :func:`_mk_question`)."""


def _mk_question_cls():
    Flowable = _flowable_base()

    class Question(Flowable):
        def __init__(self, num, q, size, mark, images, marks_label=None, primary=(0.05, .42, .31)):
            super().__init__()
            self.num, self.q, self.size, self.mark = num, q, size, mark
            self.images, self.marks_label, self.primary = images, marks_label, primary

        def wrap(self, aw, ah):
            s = self.size
            self.aw = aw
            self.indent = s * (2.0 if self.num < 100 else 2.5)
            body_w = aw - self.indent
            self.body_w = body_w
            label_w = Fonts.width(self.marks_label, 'I', s * .82) + s if self.marks_label else 0
            q = self.q
            qblocks = rich(q['text'], s, body_w)
            self.qparts = blocks_to_parts(qblocks, s, self.images, s * 15)
            if self.qparts and isinstance(self.qparts[0], Para):
                first = self.qparts[0]
                first.wrap(body_w - label_w)          # keep clear of the "[2 marks]" label
            for p in self.qparts:
                if not (p is (self.qparts[0] if self.qparts else None) and isinstance(p, Para)):
                    p.wrap(body_w)
            self.fig = None
            if q.get('image'):
                rd = self.images(q['image'])
                if rd is not None:
                    self.fig = ImageBlock(rd, s * 16)
                    self.fig.wrap(body_w)
            # options
            opts = [(L, t) for L, t in q['options'] if (t or '').strip()]
            self.opts = []
            lw = Fonts.width('D.', 'B', s) + s * .55
            for L, t in opts:
                bl = rich(t, s, body_w - lw)
                items = []
                for kind, val in bl:
                    if kind == 'p':
                        if items:
                            items.append(Inline('br', s))
                        items.extend(val)
                para = Para(items, s, 1.22)
                self.opts.append((L, para, [b for b in blocks_to_parts([b for b in bl if b[0] != 'p'], s, self.images, s * 9)]))
            gap = s * 1.2
            nat = max([lw + p.natural_width() for _, p, extra in self.opts] or [0])
            has_extra = any(extra for _, _, extra in self.opts)
            if not has_extra and self.opts and nat * 4 + gap * 3 <= body_w and len(self.opts) == 4:
                self.ocols = 4
            elif not has_extra and self.opts and nat * 2 + gap <= body_w:
                self.ocols = 2
            else:
                self.ocols = 1
            self.lw = lw
            colw = (body_w - gap * (self.ocols - 1)) / self.ocols
            self.colw, self.gap = colw, gap
            rows = [self.opts[i:i + self.ocols] for i in range(0, len(self.opts), self.ocols)]
            self.orows = []
            for row in rows:
                hs = []
                for L, para, extra in row:
                    h = para.wrap(colw - lw)
                    for e in extra:
                        h += s * .3 + e.wrap(colw - lw)
                    hs.append(max(h, s))
                self.orows.append((row, max(hs)))
            # height
            h = 0.0
            for p in self.qparts:
                h += p.height + s * .35
            if self.fig:
                h += self.fig.height + s * .45
            if self.orows:
                h += s * .15
                h += sum(rh for _, rh in self.orows) + s * .42 * (len(self.orows) - 1)
            self.height = h + s * .2
            self.width = aw
            return aw, self.height

        def draw(self):
            c, s = self.canv, self.size
            top = self.height
            x0 = self.indent
            # number
            c.setFillColorRGB(*INK)
            first_asc = s * .74
            if self.qparts and isinstance(self.qparts[0], Para) and self.qparts[0].metrics:
                first_asc = self.qparts[0].metrics[0][0]
            Fonts.draw(c, 0, top - first_asc, '%d.' % self.num, 'B', s)
            if self.marks_label:
                c.setFillColorRGB(*MUTED)
                lw = Fonts.width(self.marks_label, 'I', s * .82)
                Fonts.draw(c, self.aw - lw, top - first_asc, self.marks_label, 'I', s * .82)
            y = top
            for p in self.qparts:
                xx = x0
                if isinstance(p, (TableBlock, ImageBlock)):
                    xx = x0 + max(0, (self.body_w - getattr(p, 'w', 0)) / 2) if isinstance(p, ImageBlock) else x0
                p.draw(c, xx, y)
                y -= p.height + s * .35
            if self.fig:
                self.fig.draw(c, x0 + (self.body_w - self.fig.w) / 2, y)
                y -= self.fig.height + s * .45
            if self.orows:
                y -= s * .15
            for row, rh in self.orows:
                xx = x0
                for L, para, extra in row:
                    a = para.metrics[0][0] if para.metrics else s * .74
                    correct = self.mark and L == self.mark
                    if correct:
                        r = s * .62
                        cx, cy = xx + Fonts.width(L, 'B', s) / 2, y - a + s * .3
                        c.setFillColorRGB(*self.primary)
                        c.circle(cx, cy, r, stroke=0, fill=1)
                        c.setFillColorRGB(1, 1, 1)
                        Fonts.draw(c, xx, y - a, L, 'B', s)
                        c.setFillColorRGB(*INK)
                    else:
                        c.setFillColorRGB(*INK)
                        Fonts.draw(c, xx, y - a, L + '.', 'B', s)
                    para.draw(c, xx + self.lw, y)
                    yy = y - para.height
                    for e in extra:
                        yy -= s * .3
                        e.draw(c, xx + self.lw, yy)
                        yy -= e.height
                    if correct:
                        endx = xx + self.lw + min(para.natural_width(), self.colw - self.lw)
                        c.setFillColorRGB(*self.primary)
                        Fonts.draw(c, endx + s * .35, y - a, '✓', 'S', s)
                    xx += self.colw + self.gap
                y -= rh + s * .42

    return Question


_QCLS = None


def Question(*a, **k):
    global _QCLS
    if _QCLS is None:
        _QCLS = _mk_question_cls()
    return _QCLS(*a, **k)


# --------------------------------------------------------------------------- #
# Spec + rendering
# --------------------------------------------------------------------------- #
def build_spec(exam, questions, opts=None, school=None, branding=None):
    """Plain dict the renderers use (no DB access while drawing)."""
    o = dict(opts or {})
    version = o.get('version') if o.get('version') in VERSIONS else 'paper'
    qs = []
    for q in questions:
        qs.append({'text': wrap_bare(q.question_text or ''), 'image': q.image_url or None,
                   'options': [(L, wrap_bare(t)) for L, t in q.options], 'answer': (q.correct_option or '').upper(),
                   'marks': float(q.marks or 0)})
    marks = {round(q['marks'], 2) for q in qs}
    return {
        'version': version,
        'cols': 2 if str(o.get('cols')) == '2' else 1,
        'size': o.get('size') if o.get('size') in PT_SIZES else 'm',
        'name_box': o.get('name_box', True),
        'show_instructions': o.get('instructions', True),
        'title': exam.title or 'Examination',
        'subject': exam.subject.name if getattr(exam, 'subject', None) else '',
        'klass': (exam.school_class.name if getattr(exam, 'school_class', None) else '')
                 + ((' ' + exam.arm.name) if getattr(exam, 'arm', None) and not exam.arm.is_default else ''),
        'duration': exam.duration_minutes or 0,
        'date': exam.exam_date.strftime('%d %B %Y') if getattr(exam, 'exam_date', None) else '',
        'total': exam.total_marks if qs else 0,
        'instructions': (exam.instructions or '').strip(),
        'uniform_marks': next(iter(marks)) if len(marks) == 1 else None,
        'questions': qs,
        'school': school or {},
        'primary': (branding or {}).get('primary_color') or '#0d6a4e',
        'root': o.get('root'),
    }


def _rgb(h):
    h = (h or '#0d6a4e').lstrip('#')
    try:
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except Exception:
        return (0.05, .42, .31)


def _fmt_marks(m):
    return ('%g' % m)


def render_pdf(spec):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Spacer, Flowable,
                                    PageBreak, KeepTogether)
    from reportlab.platypus.flowables import BalancedColumns
    from reportlab.pdfgen import canvas as rl_canvas
    Fonts.setup()
    size = PT_SIZES[spec['size']]
    primary = _rgb(spec['primary'])
    PW, PH = A4
    margin = 16 * mm
    version = spec['version']
    cache = {}

    def images(src):
        if src not in cache:
            cache[src] = load_image(src, spec.get('root'))
        return cache[src]

    teacher = version in ('marked', 'key')
    footer_note = "TEACHER'S COPY — contains the answers" if version == 'marked' else (
        'ANSWER KEY' if version == 'key' else '')

    class Numbered(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._pages = []

        def showPage(self):
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            n = len(self._pages)
            for st in self._pages:
                self.__dict__.update(st)
                self._footer(n)
                super().showPage()
            super().save()

        def _footer(self, n):
            self.saveState()
            self.setStrokeColorRGB(*RULE)
            self.setLineWidth(.6)
            self.line(margin, 12 * mm, PW - margin, 12 * mm)
            self.setFillColorRGB(*MUTED)
            Fonts.draw(self, margin, 8 * mm, (spec['title'] + (' · ' + spec['subject'] if spec['subject'] else ''))[:90], 'R', 8)
            label = 'Page %d of %d' % (self._pageNumber, n)
            Fonts.draw(self, PW - margin - Fonts.width(label, 'R', 8), 8 * mm, label, 'R', 8)
            if footer_note:
                self.setFillColorRGB(.72, .1, .1)
                w = Fonts.width(footer_note, 'B', 8)
                Fonts.draw(self, (PW - w) / 2, 8 * mm, footer_note, 'B', 8)
            self.restoreState()

    class Header(Flowable):
        def wrap(self, aw, ah):
            self.aw = aw
            school = spec['school']
            self.logo = None
            if school.get('logo_path') and os.path.exists(school['logo_path']):
                try:
                    from reportlab.lib.utils import ImageReader
                    self.logo = ImageReader(school['logo_path'])
                except Exception:
                    self.logo = None
            self.lines = []
            name = (school.get('name') or '').upper()
            self.h = 0
            if name:
                self.h += 20
            sub = ' · '.join(x for x in (school.get('address'), school.get('phone'), school.get('email')) if x)
            self.sub = sub
            if school.get('motto'):
                self.h += 11
            if sub:
                self.h += 11
            self.h = max(self.h, 44 if self.logo else self.h)
            self.h += 10
            return aw, self.h

        def draw(self):
            c = self.canv
            school = spec['school']
            top = self.h
            if self.logo:
                iw, ih = self.logo.getSize()
                k = min(40 / ih, 60 / iw)
                c.drawImage(self.logo, 0, top - 40 - 2, iw * k, ih * k, mask='auto')
            cx = self.aw / 2
            y = top - 16
            name = (school.get('name') or '').upper()
            if name:
                fs = 16
                while Fonts.width(name, 'B', fs) > self.aw - 140 and fs > 10:
                    fs -= .5
                c.setFillColorRGB(*primary)
                w = Fonts.width(name, 'B', fs)
                Fonts.draw(c, cx - w / 2, y, name, 'B', fs)
                y -= 13
            c.setFillColorRGB(*MUTED)
            if school.get('motto'):
                m = '“%s”' % school['motto']
                w = Fonts.width(m, 'I', 9)
                Fonts.draw(c, cx - w / 2, y, m, 'I', 9)
                y -= 11
            if self.sub:
                w = Fonts.width(self.sub[:140], 'R', 8.5)
                Fonts.draw(c, cx - w / 2, y, self.sub[:140], 'R', 8.5)
            c.setStrokeColorRGB(*primary)
            c.setLineWidth(1.6)
            c.line(0, 3, self.aw, 3)
            c.setLineWidth(.5)
            c.line(0, 0.5, self.aw, 0.5)

    class ExamInfo(Flowable):
        """Title, subject/class/time facts, candidate lines, instructions."""

        def wrap(self, aw, ah):
            self.aw = aw
            self.title = spec['title'] + ('  —  ANSWER KEY' if version == 'key' else '')
            facts = []
            if spec['subject']:
                facts.append(('Subject', spec['subject']))
            if spec['klass']:
                facts.append(('Class', spec['klass']))
            if spec['duration'] and version != 'key':
                facts.append(('Time allowed', '%d minutes' % spec['duration']))
            facts.append(('Questions', str(len(spec['questions']))))
            if spec['total']:
                facts.append(('Total marks', _fmt_marks(spec['total'])))
            if spec['date']:
                facts.append(('Date', spec['date']))
            self.facts = facts
            self.name_box = spec['name_box'] and version in ('paper', 'key_end')
            ins = []
            if spec['show_instructions'] and version != 'key':
                text = spec['instructions'] or (
                    'Answer ALL the questions. Each question is followed by options lettered A to D; '
                    'choose the one correct answer.')
                if spec['uniform_marks'] and not spec['instructions']:
                    m = spec['uniform_marks']
                    text += ' Each question carries %s mark%s.' % (_fmt_marks(m), '' if m == 1 else 's')
                items = []
                _styled(text, 10, 'R', items)
                self.ins = Para(items, 10, 1.25)
                self.ins.wrap(aw - 24)
            else:
                self.ins = None
            h = 26                                     # title
            h += 22                                    # facts row
            if self.name_box:
                h += 30
            if self.ins:
                h += self.ins.height + 22
            self.h = h + 6
            return aw, self.h

        def draw(self):
            c = self.canv
            y = self.h - 18
            fs = 14.5
            while Fonts.width(self.title, 'B', fs) > self.aw and fs > 10:
                fs -= .5
            w = Fonts.width(self.title, 'B', fs)
            c.setFillColorRGB(*INK)
            Fonts.draw(c, (self.aw - w) / 2, y, self.title, 'B', fs)
            y -= 12
            # facts as a strip of small label/value pairs
            n = len(self.facts)
            cw = self.aw / max(1, n)
            c.setFillColorRGB(.965, .97, .98)
            c.setStrokeColorRGB(*RULE)
            c.setLineWidth(.6)
            c.roundRect(0, y - 22, self.aw, 22, 4, stroke=1, fill=1)
            for i, (k, v) in enumerate(self.facts):
                x = i * cw
                if i:
                    c.line(x, y - 19, x, y - 3)
                c.setFillColorRGB(*MUTED)
                Fonts.draw(c, x + 6, y - 9, k.upper(), 'R', 6.2)
                c.setFillColorRGB(*INK)
                vv = v
                while Fonts.width(vv, 'B', 8.6) > cw - 10 and len(vv) > 3:
                    vv = vv[:-2] + '…'
                Fonts.draw(c, x + 6, y - 18.5, vv, 'B', 8.6)
            y -= 22
            if self.name_box:
                y -= 22
                c.setFillColorRGB(*INK)
                c.setStrokeColorRGB(*INK)
                c.setLineWidth(.6)
                fields = [('Name', .52), ('Class', .2), ('No.', .28)]
                x = 0
                for label, frac in fields:
                    wfield = self.aw * frac
                    Fonts.draw(c, x, y, label + ':', 'B', 9.5)
                    lx = x + Fonts.width(label + ':', 'B', 9.5) + 4
                    c.setDash(1, 2)
                    c.line(lx, y - 1.5, x + wfield - 10, y - 1.5)
                    c.setDash()
                    x += wfield
                y -= 8
            if self.ins:
                y -= 10
                bh = self.ins.height + 12
                c.setFillColorRGB(*[min(1, v * .1 + .9) for v in primary])
                c.setStrokeColorRGB(*primary)
                c.setLineWidth(.6)
                c.roundRect(0, y - bh, self.aw, bh, 4, stroke=0, fill=1)
                c.setFillColorRGB(*primary)
                c.rect(0, y - bh, 2.4, bh, stroke=0, fill=1)
                c.setFillColorRGB(*INK)
                self.ins.draw(c, 12, y - 6)

    class Divider(Flowable):
        def __init__(self, label):
            super().__init__()
            self.label = label

        def wrap(self, aw, ah):
            self.aw = aw
            return aw, 20

        def draw(self):
            c = self.canv
            c.setFillColorRGB(*primary)
            Fonts.draw(c, 0, 6, self.label, 'B', 9.5)
            w = Fonts.width(self.label, 'B', 9.5)
            c.setStrokeColorRGB(*RULE)
            c.setLineWidth(.6)
            c.line(w + 8, 9, self.aw, 9)

    def key_table():
        """The answer key: columns of 25 (No. | Ans) side by side, at most
        KEY_COLS pairs across the page so a long paper's key stays readable;
        more questions continue in further blocks underneath (and onto the
        next page)."""
        from reportlab.platypus import Table, TableStyle
        qs = spec['questions']
        per_col = 25 if len(qs) > 50 else max(10, -(-len(qs) // 4))
        per_block = per_col * KEY_COLS
        avail = PW - 2 * margin
        out = []
        for b0 in range(0, max(1, len(qs)), per_block):
            block = qs[b0:b0 + per_block]
            ncols = max(1, -(-len(block) // per_col))
            rows_here = min(per_col, len(block))
            data = []
            for r in range(rows_here):
                row = []
                for cidx in range(ncols):
                    i = cidx * per_col + r
                    if i < len(block):
                        row += [str(b0 + i + 1), block[i]['answer'] or '—']
                    else:
                        row += ['', '']
                data.append(row)
            header = []
            for _ in range(ncols):
                header += ['No.', 'Ans']
            data.insert(0, header)
            unit = min(avail / (KEY_COLS if len(qs) > per_block else ncols), 120)   # blocks line up
            widths = []
            for _ in range(ncols):
                widths += [unit * .48, unit * .42]
            t = Table(data, colWidths=widths, hAlign='CENTER', repeatRows=1)
            st = [('FONT', (0, 0), (-1, -1), Fonts.name['R'], 10.5),
                  ('FONT', (0, 0), (-1, 0), Fonts.name['B'], 9),
                  ('TEXTCOLOR', (0, 0), (-1, 0), MUTED),
                  ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                  ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                  ('LINEBELOW', (0, 0), (-1, 0), .8, primary),
                  ('ROWBACKGROUNDS', (0, 1), (-1, -1), [None, (0.97, 0.975, 0.985)]),
                  ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                  ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4)]
            for cidx in range(ncols):
                st.append(('FONT', (cidx * 2 + 1, 1), (cidx * 2 + 1, -1), Fonts.name['B'], 10.5))
                st.append(('TEXTCOLOR', (cidx * 2 + 1, 1), (cidx * 2 + 1, -1), primary))
                if cidx:
                    st.append(('LINEBEFORE', (cidx * 2, 0), (cidx * 2, -1), .6, RULE))
            t.setStyle(TableStyle(st))
            out.append(t)
            out.append(Spacer(1, 14))
        return out[:-1] if out else out

    buf = io.BytesIO()
    doc = BaseDocTemplate(buf, pagesize=A4, leftMargin=margin, rightMargin=margin,
                          topMargin=13 * mm, bottomMargin=17 * mm,
                          title=spec['title'], author=(spec['school'].get('name') or ''),
                          subject=spec['subject'])
    frame = Frame(margin, 17 * mm, PW - 2 * margin, PH - 30 * mm, id='f', leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate('p', [frame])])
    story = [Header(), Spacer(1, 8), ExamInfo(), Spacer(1, 10)]
    qs = spec['questions']
    uniform = spec['uniform_marks']
    if version == 'key':
        story.extend(key_table())
    else:
        items = []
        mark = version == 'marked'
        for i, q in enumerate(qs, 1):
            label = None
            if not uniform and q['marks']:
                label = '[%s mark%s]' % (_fmt_marks(q['marks']), '' if q['marks'] == 1 else 's')
            items.append(Question(i, q, size, q['answer'] if mark else None, images, label, primary))
            items.append(Spacer(1, size * .95))
        if not items:
            items.append(Spacer(1, 1))
        if spec['cols'] == 2 and len(qs) > 1:
            from reportlab.lib.colors import Color
            story.append(BalancedColumns(items, nCols=2, needed=size * 6, spaceBefore=0, spaceAfter=0,
                                         innerPadding=16, leftPadding=0, rightPadding=0,
                                         topPadding=0, bottomPadding=0, endSlack=0.1,
                                         vLinesStrokeColor=Color(*RULE), vLinesStrokeWidth=.6))
        else:
            story.extend(items)
        if version == 'key_end' and qs:
            story += [PageBreak(), Divider('ANSWER KEY'), Spacer(1, 6)] + key_table()
    story.append(_end_mark(Flowable, version))
    doc.build(story, canvasmaker=Numbered)
    return buf.getvalue()


def _end_mark(Flowable, version):
    class End(Flowable):
        def wrap(self, aw, ah):
            self.aw = aw
            return aw, 24

        def draw(self):
            if version == 'key':
                return
            c = self.canv
            t = '— END OF PAPER —'
            c.setFillColorRGB(*MUTED)
            Fonts.draw(c, (self.aw - Fonts.width(t, 'B', 9)) / 2, 6, t, 'B', 9)
    return End()


def render_images(spec, zoom=2.0, only_page=None):
    """PNG bytes per A4 page (same drawing as the PDF). With ``only_page``
    returns ``([that page], total)``."""
    import fitz
    pdf = render_pdf(spec)
    doc = fitz.open(stream=pdf, filetype='pdf')
    total = doc.page_count
    pages = [doc[min(only_page, total) - 1]] if only_page else list(doc)
    out = []
    for page in pages:
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        out.append(pix.tobytes('png'))
    return (out, total) if only_page else out
