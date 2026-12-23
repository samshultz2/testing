"""Treat LaTeX typed without delimiters as maths.

MathJax (on screen), the visual editor and the printed paper only read maths
between ``\\( … \\)`` / ``\\[ … \\]`` / ``$ … $``. Teachers often type or import
``\\frac{3}{4}`` or ``x^2 + \\sqrt{5}`` bare, which then shows as code. This
finds those bare runs and wraps them in ``\\( … \\)``, leaving text that is
already delimited (and ordinary words) alone.

    >>> wrap_bare(r"Simplify \\frac{3}{4} + \\frac{2}{3}.")
    'Simplify \\\\(\\\\frac{3}{4} + \\\\frac{2}{3}\\\\).'
"""
from __future__ import annotations

import re

from utils.texbox import GREEK, SYMBOLS, FUNCS

_DELIM = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|(?<![\\$])\$[^$\n]+?\$", re.S)
STRUCT = {
    'frac', 'dfrac', 'tfrac', 'cfrac', 'sqrt', 'left', 'right', 'begin', 'end', 'text', 'mathrm',
    'mathbf', 'mathbb', 'operatorname', 'vec', 'bar', 'hat', 'overline', 'underline', 'dot', 'ddot',
    'tilde', 'overrightarrow', 'xrightarrow', 'binom', 'dbinom', 'overset', 'underset', 'displaystyle',
    'big', 'Big', 'bigg', 'Bigg', 'quad', 'qquad', 'ce', 'pmatrix', 'boxed', 'degree', 'cdot',
}
COMMANDS = STRUCT | set(GREEK) | {k for k in SYMBOLS if k.isalpha()} | FUNCS
_CMD = re.compile(r"\\([A-Za-z]+)")
_OP = set('+-=<>*/^_|×÷±≤≥≠≈→')
_GLUE = set('0123456789.^_+-=*/()[]<>|!,\'×÷±≤≥≠≈→')


def has_bare(text):
    """True when ``text`` has a known LaTeX command outside any delimiters."""
    if not text or '\\' not in text:
        return False
    for i, part in enumerate(_DELIM.split(str(text))):
        for m in _CMD.finditer(part):
            if m.group(1) in COMMANDS:
                return True
    return False


def _group_end(s, i):
    """Index just past the balanced {…} or […] starting at ``s[i]``."""
    open_ch = s[i]
    close_ch = '}' if open_ch == '{' else ']'
    depth = 0
    j = i
    while j < len(s):
        ch = s[j]
        if ch == '\\':
            j += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return len(s)


_OP_CMDS = {k for k, (_c, cls) in SYMBOLS.items() if cls in ('bin', 'rel') and k.isalpha()} | {'cdot'}


def _ends_with_op(s, j):
    """True when the maths before ``j`` ends in an operator (``+``, ``\\times`` …)."""
    if j and s[j - 1] in _OP:
        return True
    m = re.search(r'\\([A-Za-z]+)$', s[:j])
    return bool(m and m.group(1) in _OP_CMDS)


def _token_end(s, i):
    """End of one maths token at ``s[i]`` (command + its groups, a group,
    or a glue character), or ``i`` when ``s[i]`` isn't maths."""
    ch = s[i]
    if ch == '\\':
        m = _CMD.match(s, i)
        if m and m.group(1) == 'begin':
            g = _group_end(s, m.end()) if m.end() < len(s) and s[m.end()] == '{' else m.end()
            env = s[m.end() + 1:g - 1]
            close = s.find('\\end{' + env + '}', g)
            return close + len('\\end{' + env + '}') if close >= 0 else len(s)
        if m:
            j = m.end()
            # arguments: [opt] and {…} groups, then scripts
            while j < len(s) and s[j] in '{[':
                if s[j] == '[' and m.group(1) not in ('sqrt',):
                    break
                j = _group_end(s, j)
            return j
        if i + 1 < len(s) and s[i + 1] in ',;:! {}|%$':
            return i + 2
        return i
    if ch == '{':
        return _group_end(s, i)
    if ch in _GLUE:
        return i + 1
    if ch.isalpha() and ch.isascii():
        return i + 1
    return i


def _back(s, i, last, name):
    """Start of the maths that ends in the command at ``i``: glue directly
    before it ("2\\frac", "x^\\circ"), and across spaces when an operator sits
    between ("2x^2 + \\sqrt{5}", "2 \\times 3") — never into ordinary words."""
    start = i
    while True:
        while start > last:
            c = s[start - 1]
            opens_ours = c == '(' and s[start:i].count(')') > s[start:i].count('(')
            if (c in _GLUE and c not in '(,') or opens_ours:
                start -= 1
            elif c.isascii() and c.isalpha() and not (start - 2 >= last and s[start - 2].isalpha()):
                start -= 1                          # one glued letter ("2x"), never a word
            else:
                break
        t = start
        while t > last and s[t - 1] == ' ':
            t -= 1
        if t == start or t == last:
            return start
        before, head = s[t - 1], s[start]
        if before in _OP or head in _OP or (start == i and name in _OP_CMDS and (before.isdigit() or before in ')}')):
            start = t
            continue
        return start


def _wrap_chunk(s):
    out, i, n = [], 0, len(s)
    last = 0
    while i < n:
        m = _CMD.match(s, i) if s[i] == '\\' else None
        if not (m and m.group(1) in COMMANDS):
            i += 1
            continue
        start = _back(s, i, last, _CMD.match(s, i).group(1))
        j = i
        while j < n:
            k = _token_end(s, j)
            if k > j:
                # a run of 2+ letters after a space is a word, not maths
                j = k
                continue
            if s[j] == ' ':
                # carry on across spaces only into more maths: an operator or a command
                t = j
                while t < n and s[t] == ' ':
                    t += 1
                if t < n and (s[t] == '\\' and _CMD.match(s, t) and _CMD.match(s, t).group(1) in COMMANDS):
                    j = t
                    continue
                if t < n and s[t] in _OP:
                    j = t
                    continue
                # an integral / sum body: "\int_0^1 x^2 dx"
                if t + 1 < n and s[t].isalnum() and s[t + 1] in '^_' and re.search(r'\\(int|sum|prod|lim)[^ ]*$', s[:j]):
                    j = t
                    continue
                if _ends_with_op(s, j) and t < n and (s[t].isalnum() or s[t] in '\\({'):
                    j = t
                    continue
            break
        end = j
        # words glued after the maths ("\frac{1}{2}x" is fine; "\pi is" stops at the space)
        while end > i and s[end - 1] in '.,;:' and (end == n or s[end:end + 1] in (' ', '\n', '')):
            end -= 1
        while end > i and s[end - 1] == ' ':
            end -= 1
        while end > start and s[end - 1] in ')]' and \
                s[start:end].count(s[end - 1]) > s[start:end].count('(' if s[end - 1] == ')' else '['):
            end -= 1                                   # "(\frac{1}{2})": the bracket is the text's
        out.append(s[last:start])
        out.append('\\(' + s[start:end] + '\\)')
        last = i = end
    out.append(s[last:])
    return ''.join(out)


def wrap_bare(text):
    """``text`` with every bare LaTeX run wrapped in ``\\( … \\)``."""
    if not text or not has_bare(text):
        return text
    s = str(text)
    out, pos = [], 0
    for m in _DELIM.finditer(s):
        out.append(_wrap_chunk(s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_wrap_chunk(s[pos:]))
    return ''.join(out)


# --------------------------------------------------------------------------- #
# Text-mode LaTeX (\textbf{…}, \emph{…}, \underline{…}) outside maths
# --------------------------------------------------------------------------- #
_TEXT_CMDS = {'textbf': ('[b]', '[/b]'), 'bf': ('[b]', '[/b]'), 'textit': ('', ''), 'emph': ('', ''),
              'textrm': ('', ''), 'text': ('', ''), 'textnormal': ('', ''), 'textsf': ('', ''),
              'texttt': ('', ''), 'mbox': ('', ''), 'underline': ('[u]', '[/u]'), 'uline': ('[u]', '[/u]')}
_TEXT_CMD = re.compile(r"\\(%s)\s*(?=\{)" % '|'.join(sorted(_TEXT_CMDS, key=len, reverse=True)))
_ESC = re.compile(r"\\([%&#_$])")


def _text_chunk(s):
    """``\\textbf{Express }`` → ``[b]Express [/b]`` etc. in a non-maths chunk."""
    if '\\' not in s:
        return s
    out, pos = [], 0
    for m in _TEXT_CMD.finditer(s):
        if m.start() < pos:
            continue
        end = _group_end(s, m.end())
        inner = _text_chunk(s[m.end() + 1:end - 1])
        a, b = _TEXT_CMDS[m.group(1)]
        # keep the spaces outside the marks so "[b]Express[/b] 0.0047" reads cleanly
        lead = inner[:len(inner) - len(inner.lstrip())]
        trail = inner[len(inner.rstrip()):]
        core = inner.strip()
        out.append(s[pos:m.start()])
        out.append(lead + (a + core + b if core else '') + trail)
        pos = end
    out.append(s[pos:])
    s = ''.join(out)
    s = _ESC.sub(r'\1', s)
    s = _BREAK.sub('[br]', s)          # \\ or \newline: a line break the teacher asked for
    return re.sub(r'(?<=\S) {2,}(?=\S)', ' ', s)


_BREAK = re.compile(r"[ \t]*(?:\\\\|\\newline\b|\\linebreak\b)[ \t]*\n?")


def line_breaks(text):
    """``\\\\`` / ``\\newline`` outside maths → ``[br]`` (inside maths ``\\\\`` is a row
    break and is left alone). For text shown without being saved through
    :func:`normalize` first (Mock JAMB pages)."""
    if not text or '\\' not in str(text):
        return text
    s = str(text)
    out, pos = [], 0
    for m in _DELIM.finditer(s):
        out.append(_BREAK.sub('[br]', s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_BREAK.sub('[br]', s[pos:]))
    return ''.join(out)


# ---------------------------------------------------------------------------
# LaTeX environments: maths blocks (align*, cases, matrices …) and lists
# (itemize / enumerate). Teachers paste these from Overleaf / ChatGPT.
# ---------------------------------------------------------------------------

_MATH_ENVS = ('align*', 'align', 'aligned', 'gather*', 'gather', 'gathered', 'equation*', 'equation',
              'eqnarray*', 'eqnarray', 'multline*', 'multline', 'split', 'cases', 'array', 'matrix',
              'pmatrix', 'bmatrix', 'Bmatrix', 'vmatrix', 'Vmatrix', 'smallmatrix')
_MATH_ENV_RE = re.compile(r"\\begin\{(%s)\}(.*?)\\end\{\1\}" % '|'.join(re.escape(e) for e in _MATH_ENVS), re.S)
HAS_ENV = re.compile(r"\\begin\{(?:%s|itemize|enumerate)\}" % '|'.join(re.escape(e) for e in _MATH_ENVS))
_LIST_RE = re.compile(r"\\begin\{(itemize|enumerate)\}((?:(?!\\begin\{(?:itemize|enumerate)\}).)*?)\\end\{\1\}\s*", re.S)
_NUMBERING = re.compile(r"\\(?:label\{[^{}]*\}|nonumber|notag)")
# what each top-level environment becomes inside \[ … \] (MathJax draws these anywhere)
_AS_DISPLAY = {'align': 'aligned', 'align*': 'aligned', 'gather': 'gathered', 'gather*': 'gathered',
               'multline': 'gathered', 'multline*': 'gathered', 'equation': None, 'equation*': None,
               'eqnarray': 'array}{rcl', 'eqnarray*': 'array}{rcl'}


def _math_env(m):
    env, body = m.group(1), _NUMBERING.sub('', m.group(2))
    if env in _AS_DISPLAY:
        inner = _AS_DISPLAY[env]
        if inner is None:
            return '\\[' + body.strip() + '\\]'
        name = inner.split('}', 1)[0]
        return '\\[\\begin{%s}%s\\end{%s}\\]' % (inner, body, name)
    return '\\[\\begin{%s}%s\\end{%s}\\]' % (env, body, env)


def _list_env(m):
    kind = 'ol' if m.group(1) == 'enumerate' else 'ul'
    items = []
    for raw in re.split(r"\\item\b", m.group(2))[1:]:
        # \item[(a)] — written straight after \item; never the app's [b] / [u] marks
        lab = re.match(r"\[(?!/?[bu]\])([^\]]*)\]\s*", raw)
        raw = raw.strip()
        if lab:                               # \item[(a)] …: keep the teacher's own label
            raw = lab.group(1) + ' ' + raw[lab.end():].strip()   # the label starts the item, so offsets match
            kind = kind.split('-')[0] + '-plain'
        items.append(raw.strip())
    if not items:
        return ''
    tag = kind.split('-')[0]
    plain = '-plain' if kind.endswith('plain') else ''
    return '[%s%s]%s[/%s]' % (tag, plain, ''.join('[*]' + it for it in items), tag)


def latex_blocks(text):
    """LaTeX environments made displayable: maths blocks (align*, cases,
    matrices …) outside \\( \\) / \\[ \\] become display maths MathJax always
    draws, and itemize / enumerate become the app's ``[ul]…[/ul]`` /
    ``[ol]…[/ol]`` list marks (items split by ``[*]``). Idempotent."""
    if not text or '\\begin' not in str(text):
        return text
    s = str(text)
    out, pos = [], 0
    for m in _DELIM.finditer(s):                       # leave delimited maths alone
        out.append(_MATH_ENV_RE.sub(_math_env, s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_MATH_ENV_RE.sub(_math_env, s[pos:]))
    s = ''.join(out)
    for _ in range(4):                                  # innermost lists first (nesting)
        s2 = _LIST_RE.sub(_list_env, s)
        if s2 == s:
            break
        s = s2
    return s


_LIST_MARK = re.compile(r"\n?\[(ul|ol)(-plain)?\](.*?)\[/\1\]\n?", re.S)


def lists_text(text):
    """``[ul]…[/ul]`` / ``[ol]…[/ol]`` list marks as plain lines ("• item",
    "1. item") — for the PDF / image paper and other plain-text output."""
    if text and '[br]' in str(text):
        text = str(text).replace('[br]', '\n')
    if not text or '[*]' not in str(text):
        return text

    def one(m):
        items = m.group(3).split('[*]')[1:]
        if m.group(2):                                  # the teacher's own labels
            lines = [it.strip() for it in items]
        elif m.group(1) == 'ol':
            lines = ['%d. %s' % (i, it.strip()) for i, it in enumerate(items, 1)]
        else:
            lines = ['• ' + it.strip() for it in items]
        return '\n' + '\n'.join(lines) + '\n'
    return _LIST_MARK.sub(one, str(text)).strip('\n')


_DOLLAR = re.compile(r"\$\$(.+?)\$\$|(?<![\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)", re.S)


def dollars(text):
    """``$…$`` → ``\\( … \\)`` and ``$$…$$`` → ``\\[ … \\]`` (same rules as the CBT
    pages: no space just inside, no digit right after the closing $, so "$5
    and $10" prices stay text)."""
    if not text or '$' not in str(text):
        return text
    return _DOLLAR.sub(lambda m: '\\[' + m.group(1) + '\\]' if m.group(1) is not None
                       else '\\(' + m.group(2) + '\\)', str(text))


def _text_cmds(s):
    """``\\textbf{Step 2 (\\(MB\\))}`` → ``[b]Step 2 (\\(MB\\))[/b]``: text commands
    outside maths, with the braces matched over the whole text (maths inside
    included). ``\\text{ cm}`` inside maths is MathJax's, so it is left alone."""
    if '\\' not in s:
        return s
    spans = [(m.start(), m.end()) for m in _DELIM.finditer(s)]
    out, pos = [], 0
    for m in _TEXT_CMD.finditer(s):
        if m.start() < pos or any(a <= m.start() < b for a, b in spans):
            continue
        end = _group_end(s, m.end())
        inner = _text_cmds(s[m.end() + 1:end - 1])
        a, b = _TEXT_CMDS[m.group(1)]
        lead = inner[:len(inner) - len(inner.lstrip())]
        trail = inner[len(inner.rstrip()):]
        core = inner.strip()
        out.append(s[pos:m.start()])
        out.append(lead + (a + core + b if core else '') + trail)
        pos = end
    if not out:
        return s
    out.append(s[pos:])
    # "\textbf{Express } 0.0047": the kept spaces must not double up
    return re.sub(r'(?<=\S) {2,}(?=\S)', ' ', ''.join(out))


# ---- LaTeX tables ------------------------------------------------------------
# \begin{tabular}{|c|c|} … \end{tabular} (also tabular*, tabularx, longtable,
# array outside maths), optionally inside \begin{table} … \end{table} with
# \centering and \caption{…}. Shown as a real table (utils.mathtext).
TABULAR_RE = re.compile(
    r"(?:\\begin\{table\*?\}(?:\[[^\]]*\])?\s*)?(?:\\centering\s*)?(?:\\caption\{(?P<cap1>[^{}]*)\}\s*)?"
    r"\\begin\{(?P<env>tabularx|tabular\*?|longtable|array)\}(?:\[[a-z]\])?(?:\{[^{}]*\})??"
    r"\{(?P<spec>(?:[^{}]|\{[^{}]*\})*)\}(?P<body>.*?)\\end\{(?P=env)\}"
    r"(?:\s*\\caption\{(?P<cap2>[^{}]*)\})?(?:\s*\\end\{table\*?\})?", re.S)


def split_tabular(text):
    """[text, table, text, table, …, text]: the LaTeX tables (odd places) and
    the text around them. Tables already inside \\( \\) / \\[ \\] are maths
    (MathJax draws an array there) and are left in the text."""
    s = str(text or '')
    out, pos = [], 0
    for m in TABULAR_RE.finditer(s):
        before = s[:m.start()]
        if m.group('env') == 'array' and (before.count('\\(') > before.count('\\)') or
                                          before.count('\\[') > before.count('\\]')):
            continue
        out.append(s[pos:m.start()])
        out.append(m.group(0))
        pos = m.end()
    out.append(s[pos:])
    return out


def normalize(text):
    """CBT question / option text made displayable everywhere: text-mode LaTeX
    commands become the app's ``[b]`` / ``[u]`` marks, then bare maths is
    wrapped in ``\\( … \\)``. Idempotent."""
    if not text or ('\\' not in str(text) and '$' not in str(text)):
        return text
    parts = split_tabular(str(text)) if '\\begin{' in str(text) and TABULAR_RE.search(str(text)) else [str(text)]
    if len(parts) > 1:
        # a LaTeX table is kept as typed: it is drawn as a table when shown.
        # (An array inside \( \) is maths: no split, handled below.)
        return ''.join(p if i % 2 else (normalize(p) if p.strip() else p)
                       for i, p in enumerate(parts))
    s = latex_blocks(str(text))           # \begin{align*} / itemize … first
    s = dollars(s)                         # $…$ / $$…$$ → \( … \) / \[ … \]
    s = _text_cmds(s)                      # \textbf{… $x$ …}: braces matched across the maths
    # list marks are hard boundaries: maths never runs from one item into the next
    return ''.join(part if _LIST_TOKEN.fullmatch(part) else _normalize_chunk(part)
                   for part in _LIST_TOKEN.split(s) if part)


_LIST_TOKEN = re.compile(r"(\[/?(?:ul|ol)(?:-plain)?\]|\[\*\])")


def _normalize_chunk(s):
    out, pos = [], 0
    for m in _DELIM.finditer(s):
        out.append(_text_chunk(s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_text_chunk(s[pos:]))
    return wrap_bare(''.join(out))


_DOLLAR = re.compile(r"\$\$(.+?)\$\$|(?<![\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)", re.S)


def cbt_html(text):
    """Safe HTML for showing a CBT question or option: bold / underline /
    tables / pictures as on the Mock JAMB pages, maths left for MathJax."""
    from utils.mathtext import question_html
    s = normalize(text) or ''
    # $…$ → \( … \) so the script/sub-superscript pass never touches maths
    s = _DOLLAR.sub(lambda m: '\\[' + m.group(1) + '\\]' if m.group(1) is not None else '\\(' + m.group(2) + '\\)', s)
    return question_html(s)
