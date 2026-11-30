"""A small TeX-style maths typesetter for reportlab.

The CBT editor stores formulas as LaTeX between ``\\( … \\)`` (MathJax renders
them on screen). Printed papers can't run MathJax, so this module lays the same
LaTeX out as boxes and draws them straight onto a reportlab canvas: real
stacked fractions, radicals with an overbar, raised/lowered scripts, growing
brackets, matrices, accents, arrows with labels, Greek and operator symbols —
the subset the editor's symbol palettes produce, and anything close to it.

Every box has a width ``w``, a height above the baseline ``h`` and a depth
below it ``d`` (points) and a ``draw(c, x, y)`` that paints it with its
baseline at ``y``.  Unknown commands degrade to their name in roman type, so a
paper always prints.

Also exports :class:`Fonts` (the serif family + a wide-coverage fallback for
glyphs the text face lacks) used by :mod:`utils.cbt_paper` for running text.
"""
from __future__ import annotations

import os

# --------------------------------------------------------------------------- #
# Fonts
# --------------------------------------------------------------------------- #
_FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
_FACES = {
    'R': 'LiberationSerif-Regular.ttf', 'I': 'LiberationSerif-Italic.ttf',
    'B': 'LiberationSerif-Bold.ttf', 'BI': 'LiberationSerif-BoldItalic.ttf',
    'X': 'DejaVuSerif.ttf', 'S': 'DejaVuSans.ttf',
}


# Glyphs the serif face maps but draws badly (empty or off-size): use DejaVu.
_PREFER_X = set('∘∗⋆∓∝∑∏∫∮∬∭⋃⋂⟨⟩')


class Fonts:
    """Registered font names + per-character fallback (a glyph missing from
    the serif face — ⇌, ℏ, ∠ … — is drawn from DejaVu instead)."""
    ready = False
    name = {}
    cmap = {}

    @classmethod
    def setup(cls):
        if cls.ready:
            return
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        base = {'R': 'Times-Roman', 'I': 'Times-Italic', 'B': 'Times-Bold', 'BI': 'Times-BoldItalic',
                'X': 'Times-Roman', 'S': 'Helvetica'}
        for k, fn in _FACES.items():
            reg = 'TX-' + k
            try:
                f = TTFont(reg, os.path.join(_FONT_DIR, fn))
                pdfmetrics.registerFont(f)
                cls.name[k] = reg
                cls.cmap[k] = set(f.face.charToGlyph.keys())
            except Exception:
                cls.name[k] = base[k]
                cls.cmap[k] = None            # standard font: assume Latin-1 only
        cls.ready = True

    @classmethod
    def has(cls, style, ch):
        m = cls.cmap.get(style)
        return ord(ch) < 256 if m is None else ord(ch) in m

    @classmethod
    def runs(cls, text, style):
        """Split ``text`` into ``(font_name, chunk)`` runs, swapping to the
        fallback face for characters the chosen face can't draw."""
        cls.setup()
        out, cur, buf = [], None, []
        for ch in text:
            st = 'X' if (ch in _PREFER_X and cls.has('X', ch)) else style if cls.has(style, ch) else ('X' if cls.has('X', ch) else ('S' if cls.has('S', ch) else style))
            if st != cur and buf:
                out.append((cls.name[cur], ''.join(buf)))
                buf = []
            cur = st
            buf.append(ch)
        if buf:
            out.append((cls.name[cur], ''.join(buf)))
        return out

    @classmethod
    def width(cls, text, style, size):
        from reportlab.pdfbase.pdfmetrics import stringWidth
        return sum(stringWidth(t, f, size) for f, t in cls.runs(text, style))

    @classmethod
    def draw(cls, c, x, y, text, style, size):
        from reportlab.pdfbase.pdfmetrics import stringWidth
        for f, t in cls.runs(text, style):
            c.setFont(f, size)
            c.drawString(x, y, t)
            x += stringWidth(t, f, size)
        return x


# --------------------------------------------------------------------------- #
# Symbols
# --------------------------------------------------------------------------- #
GREEK = {
    'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ϵ', 'varepsilon': 'ε',
    'zeta': 'ζ', 'eta': 'η', 'theta': 'θ', 'vartheta': 'ϑ', 'iota': 'ι', 'kappa': 'κ',
    'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π', 'varpi': 'ϖ', 'rho': 'ρ',
    'varrho': 'ϱ', 'sigma': 'σ', 'varsigma': 'ς', 'tau': 'τ', 'upsilon': 'υ', 'phi': 'ϕ',
    'varphi': 'φ', 'chi': 'χ', 'psi': 'ψ', 'omega': 'ω',
    'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Xi': 'Ξ', 'Pi': 'Π',
    'Sigma': 'Σ', 'Upsilon': 'Υ', 'Phi': 'Φ', 'Psi': 'Ψ', 'Omega': 'Ω',
}
# class: ord / bin / rel / op / open / close / punct
SYMBOLS = {
    'times': ('×', 'bin'), 'div': ('÷', 'bin'), 'pm': ('±', 'bin'), 'mp': ('∓', 'bin'),
    'cdot': ('·', 'bin'), 'ast': ('∗', 'bin'), 'star': ('⋆', 'bin'), 'circ': ('∘', 'bin'),
    'bullet': ('•', 'bin'), 'cup': ('∪', 'bin'), 'cap': ('∩', 'bin'), 'oplus': ('⊕', 'bin'),
    'ominus': ('⊖', 'bin'), 'otimes': ('⊗', 'bin'), 'setminus': ('∖', 'bin'), 'wedge': ('∧', 'bin'),
    'vee': ('∨', 'bin'), 'land': ('∧', 'bin'), 'lor': ('∨', 'bin'),
    'le': ('≤', 'rel'), 'leq': ('≤', 'rel'), 'ge': ('≥', 'rel'), 'geq': ('≥', 'rel'),
    'leqslant': ('≤', 'rel'), 'geqslant': ('≥', 'rel'),
    'ne': ('≠', 'rel'), 'neq': ('≠', 'rel'), 'approx': ('≈', 'rel'), 'equiv': ('≡', 'rel'),
    'sim': ('∼', 'rel'), 'simeq': ('≃', 'rel'), 'cong': ('≅', 'rel'), 'propto': ('∝', 'rel'),
    'll': ('≪', 'rel'), 'gg': ('≫', 'rel'), 'in': ('∈', 'rel'), 'notin': ('∉', 'rel'),
    'ni': ('∋', 'rel'), 'subset': ('⊂', 'rel'), 'supset': ('⊃', 'rel'), 'subseteq': ('⊆', 'rel'),
    'supseteq': ('⊇', 'rel'), 'perp': ('⊥', 'rel'), 'parallel': ('∥', 'rel'), 'mid': ('∣', 'rel'),
    'to': ('→', 'rel'), 'rightarrow': ('→', 'rel'), 'leftarrow': ('←', 'rel'), 'gets': ('←', 'rel'),
    'Rightarrow': ('⇒', 'rel'), 'Leftarrow': ('⇐', 'rel'), 'leftrightarrow': ('↔', 'rel'),
    'Leftrightarrow': ('⇔', 'rel'), 'iff': ('⟺', 'rel'), 'implies': ('⟹', 'rel'),
    'longrightarrow': ('⟶', 'rel'), 'longleftarrow': ('⟵', 'rel'), 'mapsto': ('↦', 'rel'),
    'rightleftharpoons': ('⇌', 'rel'), 'leftrightharpoons': ('⇋', 'rel'),
    'rightleftarrows': ('⇄', 'rel'), 'uparrow': ('↑', 'ord'), 'downarrow': ('↓', 'ord'),
    'nearrow': ('↗', 'rel'), 'searrow': ('↘', 'rel'),
    'infty': ('∞', 'ord'), 'partial': ('∂', 'ord'), 'nabla': ('∇', 'ord'), 'hbar': ('ℏ', 'ord'),
    'ell': ('ℓ', 'ord'), 'angle': ('∠', 'ord'), 'measuredangle': ('∡', 'ord'), 'triangle': ('△', 'ord'),
    'square': ('□', 'ord'), 'degree': ('°', 'ord'), 'prime': ('′', 'ord'), 'forall': ('∀', 'ord'),
    'exists': ('∃', 'ord'), 'emptyset': ('∅', 'ord'), 'varnothing': ('∅', 'ord'), 'neg': ('¬', 'ord'),
    'therefore': ('∴', 'rel'), 'because': ('∵', 'rel'), 'ldots': ('…', 'ord'), 'cdots': ('⋯', 'ord'),
    'dots': ('…', 'ord'), 'vdots': ('⋮', 'ord'), 'ddots': ('⋱', 'ord'), 'aleph': ('ℵ', 'ord'),
    'Re': ('ℜ', 'ord'), 'Im': ('ℑ', 'ord'), 'surd': ('√', 'ord'), 'top': ('⊤', 'ord'),
    'bot': ('⊥', 'ord'), 'checkmark': ('✓', 'ord'), 'S': ('§', 'ord'), 'dag': ('†', 'ord'),
    'sum': ('∑', 'op'), 'prod': ('∏', 'op'), 'coprod': ('∐', 'op'), 'int': ('∫', 'op'),
    'iint': ('∬', 'op'), 'iiint': ('∭', 'op'), 'oint': ('∮', 'op'), 'bigcup': ('⋃', 'op'),
    'bigcap': ('⋂', 'op'),
    'lbrace': ('{', 'open'), 'rbrace': ('}', 'close'), 'langle': ('⟨', 'open'), 'rangle': ('⟩', 'close'),
    'lfloor': ('⌊', 'open'), 'rfloor': ('⌋', 'close'), 'lceil': ('⌈', 'open'), 'rceil': ('⌉', 'close'),
    'vert': ('|', 'ord'), 'Vert': ('‖', 'ord'), 'lvert': ('|', 'open'), 'rvert': ('|', 'close'),
    'backslash': ('\\', 'ord'), '%': ('%', 'ord'), '$': ('$', 'ord'), '&': ('&', 'ord'),
    '#': ('#', 'ord'), '_': ('_', 'ord'), '{': ('{', 'open'), '}': ('}', 'close'), '|': ('‖', 'ord'),
}
FUNCS = {'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'cosec', 'arcsin', 'arccos', 'arctan', 'sinh',
         'cosh', 'tanh', 'log', 'ln', 'lg', 'exp', 'lim', 'max', 'min', 'sup', 'inf', 'det', 'arg',
         'deg', 'dim', 'gcd', 'hom', 'ker', 'Pr', 'mod', 'limsup', 'liminf'}
SPACES = {',': 3 / 18, ':': 4 / 18, '>': 4 / 18, ';': 5 / 18, '!': -3 / 18, ' ': 1 / 3,
          'quad': 1.0, 'qquad': 2.0, 'enspace': .5, 'thinspace': 3 / 18}
BLACKBOARD = {'R': 'ℝ', 'N': 'ℕ', 'Z': 'ℤ', 'Q': 'ℚ', 'C': 'ℂ', 'P': 'ℙ'}
CHAR_CLASS = {'+': 'bin', '-': 'bin', '*': 'bin', '/': 'ord', '=': 'rel', '<': 'rel', '>': 'rel',
              ':': 'rel', '(': 'open', '[': 'open', ')': 'close', ']': 'close', ',': 'punct',
              ';': 'punct', '!': 'close', '?': 'close', '|': 'ord', '.': 'ord', "'": 'ord'}
CHAR_MAP = {'-': '−', '*': '∗', "'": '′'}
UNI_CLASS = {'×': 'bin', '÷': 'bin', '±': 'bin', '·': 'bin', '−': 'bin', '≤': 'rel', '≥': 'rel',
             '≠': 'rel', '≈': 'rel', '→': 'rel', '⇌': 'rel', '←': 'rel', '≡': 'rel', '∝': 'rel'}

# TeX inter-atom spacing (in mu/18 of an em) for text-style maths.
_SPACE = {('ord', 'bin'): 4, ('bin', 'ord'): 4, ('bin', 'open'): 4, ('close', 'bin'): 4,
          ('bin', 'op'): 4, ('op', 'bin'): 4,
          ('ord', 'rel'): 5, ('rel', 'ord'): 5, ('rel', 'open'): 5, ('close', 'rel'): 5,
          ('rel', 'op'): 5, ('op', 'rel'): 5, ('op', 'ord'): 3, ('ord', 'op'): 3,
          ('punct', 'ord'): 3, ('punct', 'open'): 3, ('punct', 'rel'): 3, ('punct', 'op'): 3,
          ('close', 'op'): 3, ('op', 'op'): 3, ('punct', 'punct'): 3}


# --------------------------------------------------------------------------- #
# Boxes
# --------------------------------------------------------------------------- #
class Box:
    w = h = d = 0.0
    cls = 'ord'

    def draw(self, c, x, y):
        pass


class Glyph(Box):
    """A run of characters in one style at one size."""

    def __init__(self, text, size, style='R', cls='ord'):
        self.text, self.size, self.style, self.cls = text, size, style, cls
        self.w = Fonts.width(text, style, size)
        low = set('gjpqyβγζημξρφχψϕς,;()[]{}|/∫∑∏‖⌊⌋⌈⌉')
        tall = any(ch.isupper() or ch.isdigit() or ch in 'bdfhiklt()[]{}|/∂∫∑∏√δθλβζξ‖' for ch in text)
        self.h = size * (.70 if tall else .48)
        if text in ('−', '+', '=', '×', '÷', '±', '·', '≈', '∼', '→', '←', '⇌', '≡'):
            self.h = size * .55
        self.d = size * (.22 if any(ch in low for ch in text) else 0.0)
        if any(ch in '∫∑∏' for ch in text):
            self.h, self.d = size * .78, size * .25

    def draw(self, c, x, y):
        c.setFillColorRGB(*_INK)
        Fonts.draw(c, x, y, self.text, self.style, self.size)


class Kern(Box):
    def __init__(self, w):
        self.w = w


class HList(Box):
    """Boxes side by side on one baseline."""

    def __init__(self, items):
        self.items = [b for b in items if b is not None]
        self.w = sum(b.w for b in self.items)
        self.h = max([b.h for b in self.items] or [0])
        self.d = max([b.d for b in self.items] or [0])
        self.cls = self.items[0].cls if len(self.items) == 1 else 'ord'

    def draw(self, c, x, y):
        for b in self.items:
            b.draw(c, x, y)
            x += b.w


class Shift(Box):
    """A box raised (dy>0) or lowered (dy<0) from the baseline."""

    def __init__(self, box, dy):
        self.box, self.dy = box, dy
        self.w = box.w
        self.h = max(0.0, box.h + dy)
        self.d = max(0.0, box.d - dy)

    def draw(self, c, x, y):
        self.box.draw(c, x, y + self.dy)


class Rule(Box):
    def __init__(self, w, t, dy):
        self.w, self.t, self.dy = w, t, dy
        self.h, self.d = dy + t / 2, 0

    def draw(self, c, x, y):
        c.setStrokeColorRGB(*_INK)
        c.setLineWidth(self.t)
        c.line(x, y + self.dy, x + self.w, y + self.dy)


_INK = (0.06, 0.07, 0.10)


def axis(size):
    return size * .25


class Frac(Box):
    def __init__(self, num, den, size, bar=True, pad=None):
        self.num, self.den, self.size, self.bar = num, den, size, bar
        self.pad = size * .12 if pad is None else pad
        self.t = max(.45, size * .045)
        gap = size * (.16 if bar else .25)
        self.w = max(num.w, den.w) + 2 * self.pad
        a = axis(size)
        self.nshift = a + self.t / 2 + gap + num.d
        self.dshift = a - self.t / 2 - gap - den.h
        self.h = self.nshift + num.h
        self.d = max(0.0, -(self.dshift - den.d))

    def draw(self, c, x, y):
        self.num.draw(c, x + (self.w - self.num.w) / 2, y + self.nshift)
        self.den.draw(c, x + (self.w - self.den.w) / 2, y + self.dshift)
        if self.bar:
            c.setStrokeColorRGB(*_INK)
            c.setLineWidth(self.t)
            c.line(x + self.pad * .4, y + axis(self.size), x + self.w - self.pad * .4, y + axis(self.size))


class Sqrt(Box):
    def __init__(self, body, size, index=None):
        self.body, self.size, self.index = body, size, index
        self.t = max(.5, size * .05)
        self.gap = size * .14
        self.sign_w = size * .62
        self.iw = 0.0
        if index is not None:
            self.iw = max(0.0, index.w - self.sign_w * .45)
        self.w = self.iw + self.sign_w + body.w + size * .08
        self.h = max(body.h, size * .62) + self.gap + self.t
        self.d = max(body.d, size * .12) + size * .04
        if index is not None:
            self.h = max(self.h, self.h * .55 + index.h + index.d)

    def draw(self, c, x, y):
        s = self.size
        top = y + max(self.body.h, s * .62) + self.gap
        bot = y - max(self.body.d, s * .12)
        x0 = x + self.iw
        c.setStrokeColorRGB(*_INK)
        c.setLineJoin(1)
        p = c.beginPath()
        p.moveTo(x0 + s * .02, y + (top - y) * .32)
        p.lineTo(x0 + s * .14, y + (top - y) * .40)
        p.lineTo(x0 + s * .30, bot)
        p.lineTo(x0 + self.sign_w - s * .06, top)
        p.lineTo(x + self.w, top)
        c.setLineWidth(self.t)
        c.drawPath(p, stroke=1, fill=0)
        # thicker down-stroke, like a typeset radical
        c.setLineWidth(self.t * 1.9)
        c.line(x0 + s * .14, y + (top - y) * .40, x0 + s * .30, bot)
        self.body.draw(c, x0 + self.sign_w, y)
        if self.index is not None:
            self.index.draw(c, x, y + (top - y) * .5 + self.index.d)


class Scripts(Box):
    def __init__(self, base, sup, sub, size, limits=False):
        self.base, self.sup, self.sub, self.limits = base, sup, sub, limits
        if limits:
            gap = size * .12
            self.w = max(base.w, sup.w if sup else 0, sub.w if sub else 0)
            self.h = base.h + ((gap + sup.h + sup.d) if sup else 0)
            self.d = base.d + ((gap + sub.h + sub.d) if sub else 0)
            self.gap = gap
            self.cls = 'op'
            return
        glyph_like = isinstance(base, Glyph)
        up = max(size * .40, (base.h - size * .30) if not glyph_like else size * .40)
        down = max(size * .16, (base.d + size * .10) if not glyph_like else size * .16)
        if sup and sub:
            down = max(down, size * .26)
            clash = (up - sup.d) - (sub.h - down)
            if clash < size * .12:
                up += (size * .12 - clash) / 2
                down += (size * .12 - clash) / 2
        self.up, self.down = up, down
        sw = max(sup.w if sup else 0, sub.w if sub else 0)
        self.w = base.w + sw + size * .04
        self.h = max(base.h, (up + sup.h) if sup else 0)
        self.d = max(base.d, (down + sub.d) if sub else 0)
        self.cls = base.cls if base.cls in ('op',) else 'ord'

    def draw(self, c, x, y):
        if self.limits:
            self.base.draw(c, x + (self.w - self.base.w) / 2, y)
            if self.sup:
                self.sup.draw(c, x + (self.w - self.sup.w) / 2, y + self.base.h + self.gap + self.sup.d)
            if self.sub:
                self.sub.draw(c, x + (self.w - self.sub.w) / 2, y - self.base.d - self.gap - self.sub.h)
            return
        self.base.draw(c, x, y)
        xs = x + self.base.w + self.base.w * 0 + 0.6
        if self.sup:
            self.sup.draw(c, xs, y + self.up)
        if self.sub:
            self.sub.draw(c, xs, y - self.down)


class Delim(Box):
    """A bracket that grows to ``h``/``d``. Small sizes use the font glyph;
    tall ones are drawn as strokes so they span the whole contents."""

    def __init__(self, ch, h, d, size):
        self.ch, self.size = ch, size
        self.cls = 'open' if ch in '([{⟨⌊⌈' else 'close'
        need = h + d
        self.small = need <= size * 1.15 or ch not in '()[]{}|‖⟨⟩'
        if not ch or ch == '.':
            self.w, self.h, self.d = size * .08, h, d
            self.ch = ''
            return
        if self.small:
            self.g = Glyph(ch, size, 'R', self.cls)
            self.w, self.h, self.d = self.g.w, max(self.g.h, size * .72), max(self.g.d, size * .22)
        else:
            a = axis(size)
            half = max(h - a, d + a) + size * .06
            self.h, self.d = a + half, half - a
            self.w = size * (.42 if ch in '()' else .36 if ch in '[]|‖' else .44 if ch in '{}' else .4)

    def draw(self, c, x, y):
        if not self.ch:
            return
        if self.small:
            self.g.draw(c, x, y)
            return
        s = self.size
        t = max(.55, s * .055)
        top, bot = y + self.h, y - self.d
        mid = (top + bot) / 2
        c.setStrokeColorRGB(*_INK)
        c.setLineWidth(t)
        c.setLineCap(0)
        L, R = x + s * .08, x + self.w - s * .08
        ch = self.ch
        if ch == '(':
            p = c.beginPath(); p.moveTo(R, top); p.curveTo(L - s * .06, top - (top - bot) * .2, L - s * .06, bot + (top - bot) * .2, R, bot)
            c.setLineWidth(t * 1.25); c.drawPath(p)
        elif ch == ')':
            p = c.beginPath(); p.moveTo(L, top); p.curveTo(R + s * .06, top - (top - bot) * .2, R + s * .06, bot + (top - bot) * .2, L, bot)
            c.setLineWidth(t * 1.25); c.drawPath(p)
        elif ch == '[':
            p = c.beginPath(); p.moveTo(R, top); p.lineTo(L, top); p.lineTo(L, bot); p.lineTo(R, bot); c.drawPath(p)
        elif ch == ']':
            p = c.beginPath(); p.moveTo(L, top); p.lineTo(R, top); p.lineTo(R, bot); p.lineTo(L, bot); c.drawPath(p)
        elif ch in '|‖':
            cx = (L + R) / 2
            if ch == '|':
                c.line(cx, top, cx, bot)
            else:
                c.line(cx - s * .06, top, cx - s * .06, bot); c.line(cx + s * .06, top, cx + s * .06, bot)
        elif ch in '{}':
            k = 1 if ch == '{' else -1
            a, b = (R, L) if ch == '{' else (L, R)
            m = (L + R) / 2
            p = c.beginPath()
            p.moveTo(a, top)
            p.curveTo(m, top, m, top, m, top - s * .2)
            p.lineTo(m, mid + s * .2)
            p.curveTo(m, mid, m, mid, b, mid)
            p.curveTo(m, mid, m, mid, m, mid - s * .2)
            p.lineTo(m, bot + s * .2)
            p.curveTo(m, bot, m, bot, a, bot)
            c.drawPath(p)
        elif ch in '⟨⟩':
            p = c.beginPath()
            if ch == '⟨':
                p.moveTo(R, top); p.lineTo(L, mid); p.lineTo(R, bot)
            else:
                p.moveTo(L, top); p.lineTo(R, mid); p.lineTo(L, bot)
            c.drawPath(p)


class Accent(Box):
    """Something drawn over (or under) a body: bar, vector arrow, hat, dots."""

    def __init__(self, body, kind, size):
        self.body, self.kind, self.size = body, kind, size
        self.t = max(.45, size * .045)
        self.w = body.w
        extra = {'bar': .16, 'overline': .16, 'vec': .30, 'overrightarrow': .30, 'overleftarrow': .30,
                 'hat': .28, 'widehat': .30, 'dot': .20, 'ddot': .20, 'tilde': .26, 'underline': 0}.get(kind, .2)
        self.h = body.h + size * extra
        self.d = body.d + (size * .16 if kind == 'underline' else 0)
        self.cls = body.cls

    def draw(self, c, x, y):
        b, s, k = self.body, self.size, self.kind
        b.draw(c, x, y)
        c.setStrokeColorRGB(*_INK)
        c.setFillColorRGB(*_INK)
        c.setLineWidth(self.t)
        top = y + b.h + s * .08
        x0, x1 = x + s * .04, x + b.w - s * .02
        if k in ('bar', 'overline'):
            c.line(x0, top, x1, top)
        elif k == 'underline':
            c.line(x0, y - b.d - s * .1, x1, y - b.d - s * .1)
        elif k in ('vec', 'overrightarrow', 'overleftarrow'):
            yy = top + s * .08
            if k == 'vec' and b.w < s * .8:
                x0, x1 = x + b.w * .15, x + b.w * .85 + s * .08
            c.line(x0, yy, x1, yy)
            hx = x1 if k != 'overleftarrow' else x0
            dx = -s * .14 if k != 'overleftarrow' else s * .14
            p = c.beginPath(); p.moveTo(hx + dx, yy + s * .08); p.lineTo(hx, yy); p.lineTo(hx + dx, yy - s * .08)
            c.drawPath(p)
        elif k in ('hat', 'widehat'):
            cx = x + b.w / 2
            half = max(s * .16, b.w * .4) if k == 'widehat' else s * .16
            p = c.beginPath(); p.moveTo(cx - half, top); p.lineTo(cx, top + s * .14); p.lineTo(cx + half, top)
            c.drawPath(p)
        elif k == 'tilde':
            cx = x + b.w / 2
            p = c.beginPath(); p.moveTo(cx - s * .18, top + s * .02)
            p.curveTo(cx - s * .08, top + s * .16, cx + s * .02, top - s * .04, cx + s * .18, top + s * .12)
            c.drawPath(p)
        elif k in ('dot', 'ddot'):
            cx = x + b.w / 2 + s * .03
            r = s * .045
            pts = [cx] if k == 'dot' else [cx - s * .1, cx + s * .1]
            for px in pts:
                c.circle(px, top + s * .06, r, stroke=0, fill=1)


class Arrow(Box):
    """``\\xrightarrow[below]{above}`` — an arrow that stretches under/over its labels."""

    def __init__(self, above, below, size, kind='right'):
        self.above, self.below, self.size, self.kind = above, below, size, kind
        lw = max(above.w if above else 0, below.w if below else 0)
        self.w = max(size * 1.4, lw + size * .7)
        a = axis(size)
        self.h = max(size * .45, a + size * .12 + ((above.h + above.d) if above else 0))
        self.d = max(0.0, ((below.h + below.d) - a + size * .12) if below else 0)
        self.cls = 'rel'

    def draw(self, c, x, y):
        s, a = self.size, axis(self.size)
        yy = y + a
        x0, x1 = x + s * .08, x + self.w - s * .08
        c.setStrokeColorRGB(*_INK)
        c.setLineWidth(max(.45, s * .045))
        if self.kind == 'eq':                        # ⇌ (equilibrium) — two half-headed arrows
            c.line(x0, yy + s * .07, x1, yy + s * .07)
            c.line(x1, yy + s * .07, x1 - s * .16, yy + s * .19)
            c.line(x0, yy - s * .07, x1, yy - s * .07)
            c.line(x0, yy - s * .07, x0 + s * .16, yy - s * .19)
        else:
            c.line(x0, yy, x1, yy)
            hx, dx = (x1, -s * .16) if self.kind == 'right' else (x0, s * .16)
            p = c.beginPath(); p.moveTo(hx + dx, yy + s * .1); p.lineTo(hx, yy); p.lineTo(hx + dx, yy - s * .1)
            c.drawPath(p)
        if self.above:
            self.above.draw(c, x + (self.w - self.above.w) / 2, yy + s * .14 + self.above.d)
        if self.below:
            self.below.draw(c, x + (self.w - self.below.w) / 2, yy - s * .14 - self.below.h)


class Grid(Box):
    """Matrix / cases / aligned rows, centred on the maths axis."""

    def __init__(self, rows, size, align=None, colsep=None):
        self.rows, self.size = rows, size
        n = max((len(r) for r in rows), default=0)
        self.n = n
        self.colw = [max((r[j].w for r in rows if j < len(r)), default=0) for j in range(n)]
        self.align = align or ['c'] * n
        self.sep = size * (.8 if colsep is None else colsep)
        rowgap = size * .32
        self.rh = [max((b.h for b in r), default=size * .7) for r in rows]
        self.rd = [max((b.d for b in r), default=size * .2) for r in rows]
        total = sum(self.rh) + sum(self.rd) + rowgap * max(0, len(rows) - 1)
        self.rowgap = rowgap
        self.w = sum(self.colw) + self.sep * max(0, n - 1)
        a = axis(size)
        self.h = total / 2 + a
        self.d = total / 2 - a

    def draw(self, c, x, y):
        top = y + self.h
        for i, r in enumerate(self.rows):
            top -= self.rh[i]
            base = top
            cx = x
            for j in range(self.n):
                cw = self.colw[j]
                if j < len(r):
                    b = r[j]
                    al = self.align[j] if j < len(self.align) else 'c'
                    off = 0 if al == 'l' else (cw - b.w) if al == 'r' else (cw - b.w) / 2
                    b.draw(c, cx + off, base)
                cx += cw + self.sep
            top -= self.rd[i] + self.rowgap


class Scaled(Box):
    """A box drawn smaller so it fits a line (very long formulas)."""

    def __init__(self, box, k):
        self.box, self.k = box, k
        self.w, self.h, self.d, self.cls = box.w * k, box.h * k, box.d * k, box.cls

    def draw(self, c, x, y):
        c.saveState()
        c.translate(x, y)
        c.scale(self.k, self.k)
        self.box.draw(c, 0, 0)
        c.restoreState()


# --------------------------------------------------------------------------- #
# Parser
# --------------------------------------------------------------------------- #
class _Tokens:
    def __init__(self, s):
        self.s, self.i = s, 0

    def peek(self):
        self.skip_ws()
        return self.s[self.i] if self.i < len(self.s) else None

    def skip_ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\n\r':
            self.i += 1

    def next(self):
        """One token: ('cmd', name) | ('char', c) | ('{',) | ('}',) | ('^',) | ('_',) | ('&',) | ('\\\\',)"""
        self.skip_ws()
        if self.i >= len(self.s):
            return None
        ch = self.s[self.i]
        if ch == '\\':
            j = self.i + 1
            if j < len(self.s) and self.s[j].isalpha():
                k = j
                while k < len(self.s) and self.s[k].isalpha():
                    k += 1
                self.i = k
                return ('cmd', self.s[j:k])
            self.i = j + 1
            sym = self.s[j] if j < len(self.s) else ''
            if sym == '\\':
                return ('\\\\',)
            return ('cmd', sym)
        self.i += 1
        if ch in '{}^_&':
            return (ch,)
        return ('char', ch)

    def raw_group(self):
        """The text of the next {…} group verbatim (for \\text, \\begin names)."""
        self.skip_ws()
        if self.i < len(self.s) and self.s[self.i] == '{':
            depth, j = 0, self.i
            while j < len(self.s):
                if self.s[j] == '\\':
                    j += 2
                    continue
                if self.s[j] == '{':
                    depth += 1
                elif self.s[j] == '}':
                    depth -= 1
                    if depth == 0:
                        out = self.s[self.i + 1:j]
                        self.i = j + 1
                        return out
                j += 1
            out = self.s[self.i + 1:]
            self.i = len(self.s)
            return out
        if self.i < len(self.s):
            self.i += 1
            return self.s[self.i - 1]
        return ''

    def optional(self):
        self.skip_ws()
        if self.i < len(self.s) and self.s[self.i] == '[':
            depth, j = 0, self.i
            while j < len(self.s):
                if self.s[j] == '[':
                    depth += 1
                elif self.s[j] == ']':
                    depth -= 1
                    if depth == 0:
                        out = self.s[self.i + 1:j]
                        self.i = j + 1
                        return out
                j += 1
        return None


ENVS = {'matrix': ('', ''), 'pmatrix': ('(', ')'), 'bmatrix': ('[', ']'), 'Bmatrix': ('{', '}'),
        'vmatrix': ('|', '|'), 'Vmatrix': ('‖', '‖'), 'smallmatrix': ('', ''), 'cases': ('{', ''),
        'array': ('', ''), 'aligned': ('', ''), 'align': ('', ''), 'align*': ('', ''),
        'gathered': ('', ''), 'split': ('', ''), 'eqnarray': ('', ''), 'eqnarray*': ('', '')}


class Builder:
    """LaTeX → boxes at a given size (text style)."""

    def __init__(self, size, display=False):
        self.size, self.display = size, display

    # -- entry ------------------------------------------------------------
    def build(self, latex):
        Fonts.setup()
        t = _Tokens(latex or '')
        return self._list(t, self.size, stop=None)

    # -- lists --------------------------------------------------------------
    def _list(self, t, size, stop=None, style=None):
        atoms = []
        while True:
            pk = t.peek()
            if pk is None:
                break
            save = t.i
            tok = t.next()
            if stop and tok and tok[0] == 'cmd' and tok[1] in stop:
                t.i = save
                break
            if tok[0] == '}':
                if stop and '}' in stop:
                    t.i = save
                    break
                continue
            if tok[0] in ('&', '\\\\'):
                if stop and tok[0] in stop:
                    t.i = save
                    break
                continue
            if tok[0] in ('^', '_'):
                base = atoms.pop() if atoms else Kern(0)
                atoms.append(self._scripts(t, base, tok[0], size, style))
                continue
            atom = self._atom(tok, t, size, style)
            if atom is None:
                continue
            if isinstance(atom, list):
                atoms.extend(atom)
            else:
                atoms.append(atom)
        return self._space(atoms, size)

    def _space(self, atoms, size):
        out, prev = [], None
        for a in atoms:
            cls = a.cls
            if cls == 'bin' and (prev in (None, 'bin', 'rel', 'open', 'punct', 'op')):
                cls = 'ord'                                   # unary minus / plus
                a.cls = 'ord'
            if prev == 'bin' and cls in ('rel', 'close', 'punct'):
                pass
            if prev is not None and not isinstance(a, Kern):
                sp = _SPACE.get((prev, cls), 0)
                if sp and size >= self.size * .78:          # no extra spacing in scripts
                    out.append(Kern(size * sp / 18))
            out.append(a)
            if not isinstance(a, Kern):
                prev = cls
        if out and out[-1].cls == 'bin' and len(out) > 1:
            pass
        return HList(out)

    def _arg(self, t, size, style=None):
        """One argument: a {group} or a single token."""
        pk = t.peek()
        if pk == '{':
            t.next()
            box = self._list(t, size, stop={'}'}, style=style)
            nx = t.next()                                    # the closing brace
            return box
        tok = t.next()
        if tok is None:
            return HList([])
        if tok[0] == 'char' and tok[1].isdigit():
            # a bare argument is ONE character: \frac34 is 3 over 4, x^23 is x² then 3
            return Glyph(tok[1], size, 'B' if style == 'B' else 'R')
        a = self._atom(tok, t, size, style)
        if isinstance(a, list):
            return HList(a)
        return a if a is not None else HList([])

    def _scripts(self, t, base, first, size, style):
        sub = sup = None
        ss = max(size * .7, self.size * .5)
        kind = first
        while True:
            arg = self._arg(t, ss, style)
            if kind == '^':
                sup = arg
            else:
                sub = arg
            save = t.i
            nx = t.next()
            if nx and nx[0] in ('^', '_') and ((nx[0] == '^' and sup is None) or (nx[0] == '_' and sub is None)):
                kind = nx[0]
                continue
            t.i = save
            break
        if isinstance(base, Scripts) and not base.limits:      # x^2' etc. — stack on the outside
            pass
        limits = getattr(base, 'cls', '') == 'op' and getattr(base, '_limits', False) and self.display
        if getattr(base, '_limits_always', False):
            limits = self.display
        return Scripts(base, sup, sub, size, limits=limits)

    def _sym(self, ch, size, cls, style=None):
        st = style or 'R'
        return Glyph(ch, size, st, cls)

    def _atom(self, tok, t, size, style):
        kind = tok[0]
        if kind == '{':
            box = self._list(t, size, stop={'}'}, style=style)
            t.next()
            return box
        if kind == 'char':
            ch = tok[1]
            if style == 'text':
                return Glyph(ch, size, 'R')
            if ch.isalpha() and ch.isascii():
                return Glyph(ch, size, style or 'I')
            if ch.isdigit() or ch == '.':
                # gather a whole number so 3.14 keeps tight spacing
                buf = ch
                while t.i < len(t.s) and (t.s[t.i].isdigit() or (t.s[t.i] == '.' and t.i + 1 < len(t.s) and t.s[t.i + 1].isdigit())):
                    buf += t.s[t.i]
                    t.i += 1
                return Glyph(buf, size, 'B' if style == 'B' else 'R')
            if ch == "'":
                return Glyph('′', size, 'R')
            cls = CHAR_CLASS.get(ch) or UNI_CLASS.get(ch, 'ord')
            if ch in GREEK.values():
                return Glyph(ch, size, style or ('I' if ch.islower() else 'R'))
            if ch == '⇌':
                return Arrow(None, None, size, 'eq')
            return Glyph(CHAR_MAP.get(ch, ch), size, 'R', cls)
        if kind != 'cmd':
            return None
        name = tok[1]
        if name in SPACES:
            return Kern(size * SPACES[name])
        if name in GREEK:
            ch = GREEK[name]
            return Glyph(ch, size, style if style in ('B',) else ('I' if ch.islower() else 'R'))
        if name in ('frac', 'dfrac', 'tfrac', 'cfrac'):
            fs = size if (name == 'dfrac' or (self.display and name != 'tfrac')) else max(size * .82, self.size * .55)
            if name == 'tfrac':
                fs = max(size * .72, self.size * .5)
            num = self._arg(t, fs, style)
            den = self._arg(t, fs, style)
            return Frac(num, den, size)
        if name in ('binom', 'dbinom', 'tbinom'):
            fs = size if name == 'dbinom' else max(size * .82, self.size * .55)
            f = Frac(self._arg(t, fs, style), self._arg(t, fs, style), size, bar=False)
            return HList([Delim('(', f.h, f.d, size), f, Delim(')', f.h, f.d, size)])
        if name == 'sqrt':
            idx = t.optional()
            ib = Builder(self.size).build_at(idx, max(size * .55, 5)) if idx else None
            return Sqrt(self._arg(t, size, style), size, ib)
        if name in ('left', 'bigl', 'Bigl', 'biggl', 'Biggl'):
            open_ch = self._delim_char(t)
            body = self._list(t, size, stop={'right', 'bigr', 'Bigr', 'biggr', 'Biggr'}, style=style)
            close_ch = ''
            save = t.i
            nx = t.next()
            if nx and nx[0] == 'cmd' and nx[1] in ('right', 'bigr', 'Bigr', 'biggr', 'Biggr'):
                close_ch = self._delim_char(t)
            else:
                t.i = save
            h, d = max(body.h, size * .7), max(body.d, size * .2)
            if name != 'left':
                f = {'bigl': 1.2, 'Bigl': 1.6, 'biggl': 2.0, 'Biggl': 2.4}[name]
                h, d = max(h, size * .7 * f), max(d, size * .3 * f)
            lo = Delim(open_ch, h, d, size)
            lo.cls = 'open'
            rc = Delim(close_ch, h, d, size)
            rc.cls = 'close'
            out = HList([lo, body, rc])
            out.cls = 'ord'
            return out
        if name in ('right', 'middle'):
            self._delim_char(t)
            return None
        if name in ('big', 'Big', 'bigg', 'Bigg', 'bigr', 'Bigr', 'biggr', 'Biggr', 'bigm', 'Bigm'):
            ch = self._delim_char(t)
            f = {'big': 1.2, 'Big': 1.6, 'bigg': 2.0, 'Bigg': 2.4}.get(name.rstrip('lrm'), 1.2)
            dl = Delim(ch, size * .72 * f, size * .3 * f, size)
            dl.cls = 'close' if name.endswith('r') else 'ord'
            return dl
        if name in ('text', 'textrm', 'textnormal', 'mbox', 'hbox', 'textup', 'textsf', 'texttt'):
            raw = t.raw_group()
            return Glyph(_untex(raw), size, 'R')
        if name in ('textbf',):
            return Glyph(_untex(t.raw_group()), size, 'B')
        if name in ('textit', 'emph'):
            return Glyph(_untex(t.raw_group()), size, 'I')
        if name in ('mathrm', 'rm', 'operatorname', 'mathsf', 'mathtt', 'mathup', 'mathnormal'):
            if name == 'rm':
                return None
            box = self._arg(t, size, 'R' if name != 'mathnormal' else None)
            if name == 'operatorname':
                box.cls = 'op'
            return box
        if name in ('mathbf', 'bf', 'boldsymbol', 'bm'):
            if name == 'bf':
                return None
            return self._arg(t, size, 'B')
        if name in ('mathit', 'it'):
            if name == 'it':
                return None
            return self._arg(t, size, 'I')
        if name in ('mathbb', 'Bbb'):
            raw = t.raw_group().strip()
            return Glyph(''.join(BLACKBOARD.get(ch, ch) for ch in raw), size, 'R')
        if name in ('mathcal', 'mathscr', 'mathfrak'):
            return self._arg(t, size, 'I')
        if name in FUNCS:
            g = Glyph(name if name != 'cosec' else 'cosec', size, 'R', 'op')
            if name in ('lim', 'max', 'min', 'sup', 'inf', 'limsup', 'liminf', 'det', 'gcd'):
                g._limits_always = True
            return g
        if name in ('pmod', 'bmod'):
            if name == 'pmod':
                arg = self._arg(t, size, style)
                return HList([Kern(size * .5), Glyph('(mod', size, 'R'), Kern(size * .3), arg, Glyph(')', size, 'R')])
            return Glyph('mod', size, 'R', 'bin')
        if name in ('bar', 'overline', 'vec', 'hat', 'widehat', 'dot', 'ddot', 'tilde', 'widetilde',
                    'underline', 'overrightarrow', 'overleftarrow', 'vv'):
            body = self._arg(t, size, style)
            k = {'widetilde': 'tilde', 'vv': 'vec'}.get(name, name)
            return Accent(body, k, size)
        if name in ('xrightarrow', 'xleftarrow', 'xrightleftharpoons', 'xlongequal'):
            below = t.optional()
            ls = max(size * .7, self.size * .55)
            bb = self.build_at(below, ls) if below else None
            above = self._arg(t, ls, None)
            kind = 'right' if name == 'xrightarrow' else 'left' if name == 'xleftarrow' else 'eq'
            return Arrow(above if above.w else None, bb, size, kind)
        if name == 'rightleftharpoons':
            return Arrow(None, None, size, 'eq')
        if name in ('overset', 'stackrel', 'underset'):
            top = self._arg(t, max(size * .7, self.size * .55), style)
            base = self._arg(t, size, style)
            if name == 'underset':
                s = Scripts(base, None, top, size, limits=True)
            else:
                s = Scripts(base, top, None, size, limits=True)
            s.cls = base.cls if base.cls in ('rel', 'bin') else 'ord'
            return s
        if name == 'begin':
            env = t.raw_group().strip()
            return self._env(env, t, size, style)
        if name == 'end':
            t.raw_group()
            return None
        if name in ('displaystyle', 'textstyle', 'scriptstyle', 'limits', 'nolimits', 'nonumber',
                    'notag', 'label', 'tag', 'color', 'boxed', 'phantom', 'hphantom', 'vphantom',
                    'mathstrut', 'strut', 'allowbreak', 'left.', 'normalsize', 'small', 'large',
                    'Large', 'footnotesize'):
            if name in ('label', 'tag', 'color'):
                t.raw_group()
            if name in ('phantom', 'hphantom'):
                b = self._arg(t, size, style)
                return Kern(b.w)
            if name == 'vphantom':
                self._arg(t, size, style)
            if name == 'boxed':
                return self._arg(t, size, style)
            return None
        if name in ('ce', 'pu', 'unit', 'si', 'SI'):            # chemistry / units: print as upright text
            raw = t.raw_group()
            if name == 'SI':
                raw = raw + ' ' + t.raw_group()
            return self.build_at(_chem(raw), size, style='R') if name == 'ce' else Glyph(_untex(raw), size, 'R')
        if name in SYMBOLS:
            ch, cls = SYMBOLS[name]
            g = Glyph(ch, size if cls != 'op' or ch == '∫' else size * 1.25, 'R', cls)
            if cls == 'op' and ch != '∫' and ch not in '∬∭∮':
                g._limits = True
                g._limits_always = True
            return g
        if name == 'not':
            nx = self._arg(t, size, style)
            return HList([nx, Kern(-nx.w / 2 - size * .1), Glyph('/', size, 'R'), Kern(nx.w / 2 - size * .2)])
        if name == 'circ':
            return Glyph('∘', size, 'R', 'bin')
        if name == 'deg' or name == 'degree':
            return Glyph('°', size, 'R')
        if name in ('hline', 'hfill', 'cline', 'vline'):
            return None
        # unknown command: show its name upright rather than failing
        return Glyph(name, size, 'R')

    def build_at(self, latex, size, style=None):
        b = Builder(self.size, self.display)
        t = _Tokens(latex or '')
        return b._list(t, size, stop=None, style=style)

    def _delim_char(self, t):
        tok = t.next()
        if tok is None:
            return ''
        if tok[0] == 'char':
            return tok[1]
        if tok[0] == 'cmd':
            n = tok[1]
            return {'{': '{', '}': '}', 'lbrace': '{', 'rbrace': '}', 'langle': '⟨', 'rangle': '⟩',
                    'vert': '|', 'Vert': '‖', '|': '‖', 'lvert': '|', 'rvert': '|', 'lfloor': '⌊',
                    'rfloor': '⌋', 'lceil': '⌈', 'rceil': '⌉', '.': ''}.get(n, '')
        return ''

    def _env(self, env, t, size, style):
        align = None
        if env == 'array':
            spec = t.raw_group()
            align = [ch for ch in spec if ch in 'lcr']
        rows, row, cur_start = [], [], True
        cell_size = size if env != 'smallmatrix' else size * .75
        while True:
            cell = self._list(t, cell_size, stop={'&', '\\\\', 'end'}, style=style)
            row.append(cell)
            nx = t.next()
            if nx is None:
                rows.append(row)
                break
            if nx[0] == '&':
                continue
            if nx[0] == '\\\\':
                t.optional()
                rows.append(row)
                row = []
                continue
            if nx[0] == 'cmd' and nx[1] == 'end':
                t.raw_group()
                rows.append(row)
                break
        rows = [r for r in rows if any(b.w for b in r)] or rows
        if env in ('aligned', 'align', 'align*', 'split', 'eqnarray', 'eqnarray*'):
            n = max(len(r) for r in rows)
            align = ['r' if j % 2 == 0 else 'l' for j in range(n)]
            g = Grid(rows, size, align, colsep=0.15)
        elif env == 'cases':
            g = Grid(rows, size, ['l', 'l'], colsep=1.0)
        elif env == 'gathered':
            g = Grid(rows, size, ['c'], colsep=.8)
        else:
            g = Grid(rows, size, align, colsep=.8)
        lo, rc = ENVS.get(env, ('', ''))
        if not lo and not rc:
            return g
        parts = [Delim(lo, g.h, g.d, size) if lo else None, Kern(size * .08), g, Kern(size * .08),
                 Delim(rc, g.h, g.d, size) if rc else None]
        out = HList(parts)
        return out


def _untex(s):
    """Plain text from a \\text{…} argument (unescape \\%, \\$, ~ …)."""
    import re
    s = s.replace('~', ' ').replace('\\,', ' ').replace('\\ ', ' ')
    s = re.sub(r'\\([%$&#_{}])', r'\1', s)
    s = re.sub(r'\\(textbf|textit|emph|mathrm|text)\{([^{}]*)\}', r'\2', s)
    return s


def _chem(raw):
    """``\\ce{H2SO4 -> 2H+ + SO4^2-}`` → maths LaTeX with subscript numbers."""
    import re
    s = raw.replace('<=>', r' \rightleftharpoons ').replace('->', r' \rightarrow ').replace('<-', r' \leftarrow ')
    s = re.sub(r'(?<=[A-Za-z)\]])(\d+)', r'_{\1}', s)
    s = re.sub(r'\^(\d*[+-])', r'^{\1}', s)
    s = re.sub(r'(?<=[A-Za-z)\]])(\d*[+-])(?=\s|$)', r'^{\1}', s)
    return r'\mathrm{' + s + '}'


def typeset(latex, size, display=False, max_w=None):
    """Box for ``latex`` at ``size`` pt; shrunk to ``max_w`` when wider."""
    try:
        box = Builder(size, display).build(latex)
    except Exception:
        Fonts.setup()
        box = Glyph(latex, size, 'R')
    if max_w and box.w > max_w > 0:
        box = Scaled(box, max_w / box.w)
    return box
