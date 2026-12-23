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


def question_html(text):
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
            items = ''.join('<li>%s</li>' % question_html(it.strip()) for it in m.group(3).split('[*]')[1:])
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
_SCRIPT_BRACKET = re.compile(r"(?<=[A-Za-z0-9\)\]])([_^])\(([^()\s]{1,12})\)")
_SCRIPT_BARE = re.compile(r"(?<=[A-Za-z0-9\)])([_^])([A-Za-z0-9]{1,2})(?![A-Za-z0-9_])")


def _scripts(html):
    if "_" not in html and "^" not in html:
        return html
    tag = {"_": "sub", "^": "sup"}

    def conv(piece):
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
    for d in ("\\(", "\\)", "\\[", "\\]", "\\left", "\\right", "\\,", "\\!", "\\;"):
        t = t.replace(d, "")
    t = re.sub(r"\\d?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", t)
    t = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"√(\1)", t).replace("\\sqrt", "√")
    for tex, sym in _SYMBOLS:
        t = t.replace(tex, sym)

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
