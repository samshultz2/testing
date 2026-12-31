"""Let long formulas break onto the next line in a way that makes sense.

The maths drawer (MathJax 3) never breaks a formula, so on a phone a long one
such as \\( n(A \\cup B \\cup C) = n(A) + n(B) + n(C) - \\dots \\) runs off the page.
``breakable(html)`` cuts a long formula into pieces at its top-level operators
(after =, +, −, ∪, ∩, ×, commas ...), never inside a fraction, a power, a
bracket or \\text{...}, and puts a line-break chance between the pieces. The
browser then breaks only where the line is full, and the operator stays at the
end of the line, as in a textbook. The pieces sit in one
``<span class="mx-g" data-tex="...">`` holding the whole formula, so tapping or
highlighting any piece still picks the whole formula ("Explain this").

Long runs of text with no spaces (formulas typed in plain text, such as
n(A∪B)=n(A)+n(B)−n(A∩B)) get the same break chances after their operators.
Short formulas, display arrays and anything this cannot read safely are left
exactly as they were.
"""
from __future__ import annotations

import re

MIN_LEN = 8             # formulas shorter than this (in symbols) are never cut
PIECE_MAX = 22          # a piece still longer than this may also break inside brackets
TEXT_RUN = 16           # a run of text this long without a space gets break chances

_TOKEN = re.compile(r'\\[A-Za-z]+\*?|\\.|&#?\w+;|\s+|.', re.S)
_RELS = {'=', '&lt;', '&gt;', '<', '>', '\\le', '\\leq', '\\ge', '\\geq', '\\ne', '\\neq', '\\approx',
         '\\equiv', '\\Rightarrow', '\\Leftarrow', '\\Leftrightarrow', '\\rightarrow', '\\to', '\\implies',
         '\\iff', '\\propto', '\\cong', '\\sim', '\\simeq', '\\therefore', '\\because', '\\leqslant', '\\geqslant',
         '\\longrightarrow', '\\rightleftharpoons', '\\leftrightarrow', '\\Longrightarrow', '\\longleftarrow'}
_BINS = {'+', '-', '\\cup', '\\cap', '\\times', '\\div', '\\pm', '\\mp', '\\cdot', '\\setminus', '\\oplus'}
_OPEN, _CLOSE = set('{([') | {'\\langle'}, set('})]') | {'\\rangle'}   # \\{ \\} (set braces) are just symbols
_MATH = re.compile(r'(\\\(.*?\\\)|\\\[.*?\\\])', re.S)
_TAG = re.compile(r'(<[^>]*>)')


def _tokens(tex):
    return _TOKEN.findall(tex)


def _size(toks):
    """Roughly how many symbols the formula shows."""
    return sum(1 for t in toks if not t.isspace() and t not in ('{', '}', '^', '_')
               and t not in ('\\left', '\\right', '\\frac', '\\dfrac', '\\tfrac', '\\text', '\\mathrm', '\\,', '\\;', '\\!', '\\quad'))


def _cut(toks, brackets=True, bins=True):
    """Cut tokens at top-level operators: relations (=, ⇒ ...) and commas, and
    with ``bins`` also +, −, ×, ∪ ... With ``brackets`` False, ( ) and [ ]
    don't count as nesting (for a piece that is still too long)."""
    out, cur, depth, env, prev = [], [], 0, 0, None
    opens = _OPEN if brackets else {'{', '\\langle'}
    closes = _CLOSE if brackets else {'}', '\\rangle'}
    i = 0
    while i < len(toks):
        t = toks[i]
        cur.append(t)
        if t == '\\begin':
            env += 1
        elif t == '\\end':
            env -= 1
        elif t in ('\\left', '\\right'):                     # \left( ... \right): its delimiter goes with it
            depth += 1 if t == '\\left' else -1
            if i + 1 < len(toks):
                i += 1
                cur.append(toks[i])
            prev = t
            i += 1
            continue
        elif t in opens:
            depth += 1
        elif t in closes:
            depth -= 1
        elif depth == 0 and env == 0 and (t in _RELS or t == ',' or (
                bins and t in _BINS and prev is not None and prev not in _RELS and prev not in _BINS
                and prev not in _OPEN and prev not in (',', '^', '_'))):
            nxt = next((x for x in toks[i + 1:] if not x.isspace()), None)
            if t == ',' and (prev or '').isdigit() and i + 1 < len(toks) and toks[i + 1].isdigit():
                nxt = None                                   # 1,000: not a list
            if nxt is not None and nxt not in _RELS and nxt not in _CLOSE and nxt not in ('^', '_'):
                out.append(''.join(cur))
                cur = []
        if depth < 0 or env < 0:                              # unbalanced: leave the formula alone
            return None
        if not t.isspace():
            prev = t
        i += 1
    if depth != 0 or env != 0:
        return None
    if cur:
        out.append(''.join(cur))
    return [p for p in out if p.strip()]


def pieces(tex):
    """The formula cut at its top-level operators: [piece, ...] (one piece when
    it should not be cut)."""
    if '\\over' in tex.replace('\\overline', '').replace('\\overrightarrow', '').replace('\\overleftarrow', ''):
        return [tex]
    m = re.match(r'^\s*\\(mathrm|text|textrm)\{(.*)\}\s*$', tex, re.S)    # a chemical equation in \mathrm{...}
    if m and '}' not in m.group(2).replace('{', '').replace('}', '', m.group(2).count('{')):
        inner = pieces(m.group(2))
        return ['\\%s{%s}' % (m.group(1), p.strip()) for p in inner] if len(inner) > 1 else [tex]
    toks = _tokens(tex)
    if _size(toks) < MIN_LEN:
        return [tex]
    # best breaks first: at = ⇒ and commas; a piece still too long also at + − × ∪ ...;
    # then, if still too long, inside brackets too
    out = [tex]
    for brackets, bins in ((True, False), (True, True), (False, True)):
        nxt = []
        for p in out:
            pt = _tokens(p)
            sub = _cut(pt, brackets, bins) if (_size(pt) > PIECE_MAX or (not bins and len(out) == 1)) else None
            nxt.extend(sub if sub and len(sub) > 1 else [p])
        out = nxt
    final = out
    return final if len(final) > 1 else [tex]


def _wrap_math(m):
    s = m.group(0)
    display = s.startswith('\\[')
    tex = s[2:-2]
    parts = pieces(tex)
    if len(parts) == 1:
        return s
    style = '\\displaystyle ' if display else ''
    # an operator at the end of a piece keeps its spacing with an empty group after it
    body = '<wbr>'.join('\\(%s%s%s\\)' % (style, p.strip(), ' {}' if k < len(parts) - 1 else '')
                        for k, p in enumerate(parts))
    data = tex.strip().replace('"', '&quot;')
    return '<span class="mx-g%s" data-tex="%s"%s>%s</span>' % (
        ' mx-d' if display else '', data, ' data-display="1"' if display else '', body)


_RUN = re.compile(r'[^\s<>]{%d,}' % TEXT_RUN)
_BREAK_AFTER = re.compile(r'(?<=[=+−÷×,;→⇒])(?=[^\s])')


def _text_runs(text):
    def fix(m):
        run = m.group(0)
        if '&' in run or run.startswith(('http', 'www.')):
            return run
        return _BREAK_AFTER.sub('<wbr>', run)
    return _RUN.sub(fix, text)


def breakable(html):
    """``html`` with long formulas and long space-less runs able to break nicely."""
    if not html:
        return html
    s = str(html)
    if '\\(' not in s and '\\[' not in s and not _RUN.search(s):
        return html
    out = []
    in_tag_attr = False
    for part in _TAG.split(s):
        if not part:
            continue
        if part.startswith('<'):
            low = part.lower()
            if low.startswith(('<style', '<script')):
                in_tag_attr = True
            elif low.startswith(('</style', '</script')):
                in_tag_attr = False
            out.append(part)
            continue
        if in_tag_attr:
            out.append(part)
            continue
        bits = _MATH.split(part)
        out.append(''.join(_wrap_math(re.match(r'.*', b, re.S)) if k % 2 else _text_runs(b)
                           for k, b in enumerate(bits)))
    res = ''.join(out)
    try:
        from markupsafe import Markup
        return Markup(res) if hasattr(html, '__html__') else res
    except Exception:
        return res


CSS = ('.mx-g{white-space:normal}.mx-d{display:block;text-align:center;margin:.6em 0}'
       'mjx-container[display="true"]{max-width:100%;overflow-x:auto;overflow-y:hidden}')
