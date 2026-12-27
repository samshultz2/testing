"""Rendering helpers for Mock JAMB question text scraped from myschool.

Two audiences:

* ``question_html`` — for the browser. It HTML-escapes the text (so it is safe to
  mark ``|safe``), turns the ``[table: a | b ; c | d]`` marker the scraper emits
  into a real ``<table>``, and leaves ``\\( … \\)`` LaTeX untouched so MathJax
  typesets it client-side.
* ``latex_to_text`` — for contexts that can't run MathJax (reportlab PDFs, CSV
  exports, plain-text). Best-effort conversion of common LaTeX to readable
  Unicode (``3x^2`` → ``3x²``, ``\\frac{a}{b}`` → ``(a)/(b)``, ``\\sqrt{x}`` → ``√(x)``).
"""
from __future__ import annotations

import re

from markupsafe import Markup, escape

# ---- [table: …] marker -> <table> ----------------------------------------
_BROKEN_MARK = re.compile(r"\[(/?)([bu])\)")
_TABLE_RE = re.compile(r"\[table:\s*((?:\[/?[bu]\]|[^\]])*)\]\n?", re.S)   # bold/underline marks may sit inside cells; a table is a block, its line break goes with it


def _render_table(body):
    rows = [r.strip() for r in body.split(";") if r.strip()]
    if not rows:
        return ""
    # Wrap in a scroll container so a wide table scrolls on its own on small
    # screens instead of stretching the page (see .mjq-tablewrap styling).
    out = ['<div class="mjq-tablewrap"><table class="mjq-table">']
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.split("|")]
        tag = "th" if i == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{escape(c)}</{tag}>" for c in cells) + "</tr>")
    out.append("</table></div>")
    return "".join(out)


_LISTS = re.compile(r"\[(ul|ol)(-plain)?\](.*?)\[/\1\]\n?", re.S)
_LIST_STYLE = 'margin:.35rem 0 .35rem 1.3rem;padding:0;line-height:1.55'


_BANK_MARK = re.compile(r"(\[/?(?:b|u|i|br|\*|(?:ul|ol)(?:-plain)?)\]|\[img:[^\]]*\])")
_PICTURE = re.compile(r"\[img:\s*[^\]\s]+\s*\]")


# A part label: "(a)" at the start of a line or after [br], or bold "[b](a)[/b]".
_PART = re.compile(r"(?:^|\n|\[br\]|\[b\])[ \t]*\(([a-h])\)", re.I)
_TAIL = re.compile(r"\[b\](?:How to score full marks|Common mistakes to avoid|Examiner's tip)|\(Model answer written by AI")


def part_spans(text):
    """[(label, start, end)] for each part (a), (b) … of a theory answer: from
    its label to the next part (or the closing sections)."""
    marks = [(m.group(1).lower(), m.start()) for m in _PART.finditer(text or '')]
    out = []
    for k, (lab, st) in enumerate(marks):
        end = marks[k + 1][1] if k + 1 < len(marks) else len(text)
        t = _TAIL.search(text, st + 1, end)
        out.append((lab, st, t.start() if t else end))
    return out


def put_in_part(text, label, piece):
    """``piece`` (e.g. "[img: …]") at the end of part ``label``; at the end of
    the text when there is no such part."""
    text = text or ''
    sep = '[br]' if ('[br]' in text and '\n' not in text) else '\n'
    for lab, st, end in part_spans(text):
        if lab == (label or '').lower():
            before = text[:end]
            trail = len(before) - len(before.rstrip())
            before, rest = before.rstrip(), text[end - trail:] if trail else text[end:]
            while before.endswith('[br]'):
                before = before[:-4]
            joint = '' if before.endswith(('[/ul]', '[/ol]')) else sep
            after = rest if (not rest or rest.startswith(('[br]', '\n'))) else sep + rest.lstrip()
            return before + joint + piece + after
    if not text:
        return piece
    return text + ('' if text.endswith(('[/ul]', '[/ol]', '\n')) else sep) + piece


def keep_pictures(old, new):
    """``new`` with the pictures ([img: …]) of ``old`` that it lacks, each put
    back in the same part ((a), (b) …) it was in, else at the end, so an AI
    rewrite never drops or misplaces a diagram a teacher put in."""
    new = new or ''
    old = old or ''
    spans = part_spans(old)
    for m in _PICTURE.finditer(old):
        p = m.group(0)
        if p in new:
            continue
        lab = None                        # the last part that starts before the picture
        for l, st, end in spans:
            if st <= m.start():
                lab = l
        if lab and any(l == lab for l, _s, _e in part_spans(new)):
            new = put_in_part(new, lab, p)
        else:
            new = new + ('' if new.endswith(('[/ul]', '[/ol]')) or not new else '[br]') + p
    return new


def wrap_bare_marked(text):
    """LaTeX typed (or written by the AI) without \\( \\) becomes maths,
    as in utils.latex_wrap.wrap_bare, but the bank's marks ([b], [br], [*] …)
    are never pulled into the maths."""
    from utils.latex_wrap import has_bare, wrap_bare
    s = str(text or '')
    if not has_bare(s):
        return s
    return ''.join(p if _BANK_MARK.fullmatch(p) else wrap_bare(p) for p in _BANK_MARK.split(s))


_ALIGN = {'l': 'left', 'c': 'center', 'r': 'right', 'p': 'left', 'm': 'left', 'b': 'left', 'X': 'left'}
_RULES = re.compile(r"\\(?:hline|toprule|midrule|bottomrule|cline\{[^{}]*\}|cmidrule(?:\([^)]*\))?\{[^{}]*\}|hhline\{[^{}]*\}|endhead|endfirsthead|endfoot|endlastfoot)")
_MULTI = re.compile(r"^\\multicolumn\{(\d+)\}\{([^{}]*)\}\{((?:[^{}]|\{[^{}]*\})*)\}$", re.S)
_MULTIROW = re.compile(r"^\\multirow\{\d+\}\{[^{}]*\}\{((?:[^{}]|\{[^{}]*\})*)\}$", re.S)
_TAB_TEXT = re.compile(r"\\(textbf|textit|emph|underline|textrm|text|textsf|texttt)\s*\{((?:[^{}]|\{[^{}]*\})*)\}")
_CELL_CSS = 'border:1px solid #94a3b8;padding:.3rem .65rem;vertical-align:middle;text-align:%s'


def _col_aligns(spec):
    spec = re.sub(r"[@!>]\{(?:[^{}]|\{[^{}]*\})*\}|<\{(?:[^{}]|\{[^{}]*\})*\}", '', spec or '')
    spec = re.sub(r"\*\{(\d+)\}\{([^{}]*)\}", lambda m: m.group(2) * min(int(m.group(1)), 30), spec)
    spec = re.sub(r"([pmb])\{[^{}]*\}", r"\1", spec)
    return [_ALIGN[c] for c in spec if c in _ALIGN]


def tabular_parse(src):
    """One LaTeX table (see utils.latex_wrap.TABULAR_RE) read into
    ``{'caption', 'head', 'rows': [[(cell, span, align), …], …]}``, or None.
    Rows split at \\\\, cells at &, alignment from the column spec, \\multicolumn
    spans; rules (\\hline …) are dropped (every cell gets a border). The first
    row is a heading when a rule is drawn under it. The editor saves each new
    line as [br], and a % is a per cent sign here, not a comment."""
    from utils.latex_wrap import TABULAR_RE
    m = TABULAR_RE.fullmatch(str(src or '').strip())
    if not m:
        return None
    aligns = _col_aligns(m.group('spec'))
    raw = re.split(r"\\\\(?:[ \t]*\[[^\]]*\])?", m.group('body').replace('[br]', '\n'))
    rows, ruled_after = [], []
    for r in raw:
        if rows and _RULES.match(r.strip()):
            ruled_after[-1] = True
        r = _RULES.sub('', r).strip()
        if not r:
            continue
        cells, col = [], 0
        for c in re.split(r"(?<!\\)&", r):
            c = c.strip()
            span, al = 1, (aligns[col] if col < len(aligns) else 'left')
            mm = _MULTI.match(c)
            if mm:
                span = max(1, min(int(mm.group(1)), 30))
                a = _col_aligns(mm.group(2))
                al = a[0] if a else al
                c = mm.group(3)
            mr = _MULTIROW.match(c)
            if mr:
                c = mr.group(1)
            cells.append((c, span, al))
            col += span
        rows.append(cells)
        ruled_after.append(False)
    if not rows:
        return None
    return {'caption': m.group('cap1') or m.group('cap2') or '', 'head': len(rows) > 1 and ruled_after[0], 'rows': rows}


def tabular_cell_text(cell):
    """A table cell's LaTeX as bank text: \\textbf → [b], $…$ → \\( … \\), \\& → &."""
    from utils.latex_wrap import dollars
    t = cell.strip()
    for _ in range(3):
        t = _TAB_TEXT.sub(lambda m: ('[b]%s[/b]' if m.group(1) == 'textbf' else
                                     '[u]%s[/u]' if m.group(1) == 'underline' else '%s') % m.group(2), t)
    t = t.replace('\\&', '&').replace('\\%', '%').replace('\\#', '#').replace('\\_', '_')
    t = re.sub(r"\\(?:centering|raggedright|raggedleft|small|footnotesize|large|Large|bfseries)\b\s*", '', t)
    return dollars(t)


def tabular_html(src):
    """One LaTeX table as an HTML table (see tabular_parse)."""
    t = tabular_parse(src)
    if t is None:
        return str(escape(src))
    out = ['<div class="mjq-tablewrap" style="overflow-x:auto;max-width:100%;margin:.5rem 0">'
           '<table class="mjq-table" style="border-collapse:collapse;font-size:.95em">']
    if t['caption']:
        out.append('<caption style="caption-side:top;font-weight:600;padding:.2rem 0;text-align:left">%s</caption>'
                   % _qhtml(tabular_cell_text(t['caption'])))
    for i, row in enumerate(t['rows']):
        tag = 'th' if t['head'] and i == 0 else 'td'
        css_extra = ';background:rgba(127,127,127,.12);font-weight:700' if tag == 'th' else ''
        out.append('<tr>' + ''.join('<%s%s style="%s">%s</%s>' % (
            tag, ' colspan="%d"' % span if span > 1 else '', _CELL_CSS % al + css_extra,
            _qhtml(tabular_cell_text(c)), tag) for c, span, al in row) + '</tr>')
    out.append('</table></div>')
    return ''.join(out)


# Older AI model answers end with this line. It is no longer shown anywhere
# (the stored texts keep it, so the fixes list still recognises them).
_AI_NOTE = re.compile(r'(?:\[br\]|\s)*\(Model answer written by AI\. If anything looks wrong, tell your teacher\.\)')


def drop_ai_note(text):
    """``text`` without the old "(Model answer written by AI …)" line."""
    if not text or 'written by AI' not in str(text):
        return text
    return _AI_NOTE.sub('', str(text))


def question_html(text):
    """See _qhtml; LaTeX tables (\\begin{tabular} …) are drawn as tables."""
    text = drop_ai_note(text)
    if text and '\\begin{' in str(text):
        from utils.latex_wrap import split_tabular
        parts = split_tabular(str(text))
        if len(parts) > 1:
            tables = parts[1::2]
            s = ''
            for i, p in enumerate(parts):
                if i % 2:
                    s += '\x00T%d\x00' % (i // 2)
                else:
                    if i:
                        p = re.sub(r'^[ \t]*(?:\n|\[br\])', '', p)   # a table is a block: its own line break goes with it
                    if i < len(parts) - 1:
                        p = re.sub(r'(?:\n|\[br\])[ \t]*$', '', p)
                    s += p
            html = str(_qhtml(s))
            html = re.sub('\x00T(\\d+)\x00', lambda m: tabular_html(tables[int(m.group(1))]), html)
            return Markup(html)
    return _qhtml(text)


def _qhtml(text):
    """Escape ``text`` for safe display, rendering any ``[table: …]`` marker as a
    real HTML table and leaving ``\\( … \\)`` maths for MathJax. LaTeX maths
    environments (align*, cases, matrices …) become display maths and
    itemize / enumerate become real lists. Returns Markup."""
    if not text:
        return Markup("")
    s = str(text)
    # display maths is its own block: a line break right next to \[ … \] would
    # add an empty line where line breaks are kept (white-space: pre-line)
    if '\\[' in s:
        s = re.sub(r'\n[ \t]*(\\\[)', r'\1', s)
        s = re.sub(r'(\\\])[ \t]*\n', r'\1', s)
    if '\\begin' in s:
        from utils.latex_wrap import latex_blocks
        s = latex_blocks(s)
    if '\\' in s:
        from utils.latex_wrap import line_breaks
        s = line_breaks(s)            # \\ / \newline outside maths: a line break
    if '\\' in s and '[table:' not in s:
        s = wrap_bare_marked(s)       # maths written without \( \) still draws
    if '[*]' in s and _LISTS.search(s):
        out, pos = [], 0
        for m in _LISTS.finditer(s):
            before = s[pos:m.start()]
            out.append(str(_inline_html(before[:-1] if before.endswith('\n') else before)))
            tag, plain = m.group(1), m.group(2)
            style = _LIST_STYLE + (';list-style:none;margin-left:.2rem' if plain
                                   else ';list-style:%s outside' % ('decimal' if tag == 'ol' else 'disc'))
            items = ''.join('<li>%s</li>' % _qhtml(it.strip()) for it in m.group(3).split('[*]')[1:])
            out.append('<%s class="q-list" style="%s">%s</%s>' % (tag, style, items, tag))
            pos = m.end()
        out.append(str(_inline_html(s[pos:])))
        return Markup(''.join(out))
    return _inline_html(s)


def _inline_html(text):
    if not text:
        return Markup("")
    # "[b)x[/b)": bold marks inside table cells that an earlier download saved
    # with their ']' turned into ')' — read them as the marks they are
    s = _BROKEN_MARK.sub(r"[\1\2]", str(text))
    out, pos = [], 0
    for m in _TABLE_RE.finditer(s):
        out.append(str(escape(s[pos:m.start()])))
        out.append(_render_table(m.group(1)))
        pos = m.end()
    out.append(str(escape(s[pos:])))
    html = _UNDERLINE.sub(r"<u>\1</u>", "".join(out))
    html = _scripts(html)
    html = _IMG.sub(_img_tag, html)
    html = html.replace('[br]', '<br>')
    return Markup(_BOLD.sub(r"<b>\1</b>", html))


# ``I_o`` / ``V_(max)`` / ``x^(n+1)``: a subscript or superscript the importer
# couldn't write in Unicode (there is no subscript "o"), outside any \( … \)
# maths (MathJax handles that) and picture links. Shown as real <sub>/<sup>.
_PROTECT = re.compile(r"(\\\(.*?\\\)|\\\[.*?\\\]|\[img:[^\]]*\])", re.S)
# One level of brackets inside is allowed (chemistry state symbols: ``NaOH _((aq))``,
# ``H₂SO _(4(aq))``), and one space before the mark is dropped.
_SCRIPT_BRACKET = re.compile(r"(?<=[A-Za-z0-9\)\]₀-₉]) ?([_^])\(((?:[^()\s]|\([^()\s]{1,6}\)){1,14})\)")
_SPACED_SUB = re.compile(r"(?<=[A-Za-z]) (?=[₀-₉])")       # "H ₂SO₄": a stray space before a subscript digit
_SCRIPT_BARE = re.compile(r"(?<=[A-Za-z0-9\)])([_^])([A-Za-z0-9]{1,2})(?![A-Za-z0-9_])")


def _scripts(html):
    if "_" not in html and "^" not in html:
        return _SPACED_SUB.sub('', html) if ' ' in html else html
    tag = {"_": "sub", "^": "sup"}

    def conv(piece):
        piece = _SPACED_SUB.sub('', piece)
        piece = _SCRIPT_BRACKET.sub(lambda m: "<%s>%s</%s>" % (tag[m.group(1)], m.group(2), tag[m.group(1)]), piece)
        return _SCRIPT_BARE.sub(lambda m: "<%s>%s</%s>" % (tag[m.group(1)], m.group(2), tag[m.group(1)]), piece)

    parts = _PROTECT.split(html)
    return "".join(p if i % 2 else conv(p) for i, p in enumerate(parts))


# ``[img: url]``: a picture in a theory model answer (myschool often shows the
# worked table or graph as an image). Only this server's /static/ files or https
# URLs; the URL was already HTML-escaped with the rest of the text.
_IMG = re.compile(r"\[img:\s*([^\]\s]+)\s*\]\n?")


def _img_tag(m):
    url = m.group(1)
    if not (url.startswith("/static/") or url.startswith("https://")):
        return ""
    return ('<img src="%s" alt="Figure" loading="lazy" decoding="async" referrerpolicy="no-referrer" '
            'class="qb-ans-img">' % url)


# ``[u]word[/u]``: an underlined word or letters (English vowel / consonant /
# meaning questions). Escaped text can't contain a real tag, so this is safe.
_UNDERLINE = re.compile(r"\[u\](.+?)\[/u\]", re.S)


# ``[b]words[/b]``: words the instruction puts in bold ("OPPOSITE in meaning").
_BOLD = re.compile(r"\[b\](.+?)\[/b\]", re.S)


def strip_underline(text):
    """Plain text without the ``[u]…[/u]`` / ``[b]…[/b]`` / ``[img: …]`` markers."""
    if not text or ("[u]" not in text and "[b]" not in text and "[img:" not in text):
        return text
    return _IMG.sub("", _BOLD.sub(r"\1", _UNDERLINE.sub(r"\1", text)))


# ---- LaTeX -> readable Unicode (no MathJax) -------------------------------
_SUP = {"0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶",
        "7": "⁷", "8": "⁸", "9": "⁹", "+": "⁺", "-": "⁻", "=": "⁼",
        "(": "⁽", ")": "⁾", "n": "ⁿ", "i": "ⁱ", "x": "ˣ", "a": "ᵃ", "b": "ᵇ"}
_SUB = {"0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅", "6": "₆",
        "7": "₇", "8": "₈", "9": "₉", "+": "₊", "-": "₋", "=": "₌",
        "(": "₍", ")": "₎", "a": "ₐ", "e": "ₑ", "x": "ₓ", "n": "ₙ"}
_SYMBOLS = [
    (r"\pi", "π"), (r"\theta", "θ"), (r"\alpha", "α"), (r"\beta", "β"),
    (r"\gamma", "γ"), (r"\Delta", "Δ"), (r"\Sigma", "Σ"), (r"\mu", "μ"),
    (r"\times", "×"), (r"\div", "÷"), (r"\pm", "±"), (r"\mp", "∓"),
    (r"\leq", "≤"), (r"\geq", "≥"), (r"\neq", "≠"), (r"\approx", "≈"),
    (r"\infty", "∞"), (r"\cdot", "·"), (r"\rightarrow", "→"), (r"\to", "→"),
    (r"\Rightarrow", "⇒"), (r"\circ", "°"), (r"\degree", "°"),
]


def _to_script(s, table):
    return "".join(table.get(ch, ch) for ch in s) if all(ch in table for ch in s) else None


def latex_to_text(text):
    """Best-effort LaTeX → readable Unicode for non-MathJax surfaces."""
    if not text:
        return text
    t = strip_underline(str(text))
    # \text{Na}, \mathrm{CO} … keep just the words
    t = re.sub(r"\\(?:text|mathrm|mathbf|mathit|textbf|textit|operatorname|ce)\s*\{([^{}]*)\}", r"\1", t)
    # symbols first, longest names first, so \rightarrow isn't eaten by \right
    for tex, sym in sorted(_SYMBOLS, key=lambda x: -len(x[0])):
        t = re.sub(re.escape(tex) + r"(?![a-zA-Z])", sym, t)
    for d in ("\\(", "\\)", "\\[", "\\]", "\\left", "\\right", "\\,", "\\!", "\\;", "\\ "):
        t = t.replace(d, " " if d in ("\\ ", "\\,", "\\;") else "")

    def _frac(m):
        a, b = m.group(1).strip(), m.group(2).strip()
        wrap = lambda x: x if re.fullmatch(r"[\w.^²³⁰¹⁴-⁹√]+", x) else "(" + x + ")"
        return wrap(a) + "/" + wrap(b)
    for _ in range(3):                                # nested fractions
        t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", _frac, t)
    t = re.sub(r"\\sqrt\s*\{([^{}]*)\}", lambda m: "√" + (m.group(1) if re.fullmatch(r"\w+", m.group(1)) else "(" + m.group(1) + ")"), t).replace("\\sqrt", "√")

    def _sup(m):
        body = m.group(1)
        return _to_script(body, _SUP) or ("^(" + body + ")")

    def _sub(m):
        body = m.group(1)
        return _to_script(body, _SUB) or ("_(" + body + ")")

    t = re.sub(r"\^\{([^{}]*)\}", _sup, t)
    t = re.sub(r"\^(\w)", lambda m: _to_script(m.group(1), _SUP) or ("^" + m.group(1)), t)
    t = re.sub(r"_\{([^{}]*)\}", _sub, t)
    t = re.sub(r"_(\w)", lambda m: _to_script(m.group(1), _SUB) or ("_" + m.group(1)), t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"\\([a-zA-Z]+)", r"\1", t)          # drop unknown \commands, keep the name
    return re.sub(r"[ \t]+", " ", t).strip()


def plain_preview(text, limit=90):
    """A question as one short line of readable text (no HTML, LaTeX shown as
    Unicode: Na₂CO₃ → …), for notifications, cards and lists that can't
    render maths. Converted before it's cut so a formula isn't split."""
    import html as _html
    if not text:
        return ''
    t = _html.unescape(re.sub(r'<[^>]+>', ' ', str(text)))
    t = ' '.join((latex_to_text(t) or '').split())
    return (t[:limit].rstrip() + '…') if len(t) > limit else t
