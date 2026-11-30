"""Split a pasted "question + options" block into its parts.

Teachers paste whole questions from documents or AI tools, e.g.::

    \\textbf{Question:} \\\\
    Express $0.004726$ in standard form, correct to $2$ significant figures.

    \\textbf{Options:} \\\\
    A. $4.7 \\times 10^{-4}$ \\\\
    B. $4.7 \\times 10^{-3}$ \\\\
    C. $4.7 \\times 10^3$ \\\\
    D. $4.73 \\times 10^{-3}$

    Answer: B

:func:`split_pasted` returns ``{'question': …, 'options': {'A': …, …},
'answer': 'B' | ''}`` or ``None`` when the text has no A/B/… option list.
The same rules run in the browser (static/js/cbt-math-editor.js) so a paste
fills the boxes at once; this is the fallback when a whole block reaches the
server in the question field.
"""
from __future__ import annotations

import re

LETTERS = 'ABCD'
_PRE = r"(?:\\textbf\s*\{\s*|\*\*|\[b\])?"            # \textbf{ / ** / [b]
_POST = r"(?:\s*(?:\}|\*\*|\[/b\]))?"                   # }  / ** / [/b]
_LABEL = re.compile(r"^\s*" + _PRE + r"\s*(question|questions|options?|choices?|answer options)\s*(?:\d+)?\s*[:.]?"
                    + _POST + r"\s*[:.]?\s*", re.I)
_ANSWER = re.compile(r"^\s*" + _PRE + r"\s*(?:correct\s+)?(?:answer|ans|key|correct\s+option)\s*[:.\-]?" + _POST
                     + r"\s*[:.\-]?\s*\(?\s*([A-Da-d])\b", re.I)
_OPTION = re.compile(r"^\s*" + _PRE + r"\(?([A-Da-d])\s*[.):]" + _POST + r"(?:\s+|$)(.*)$")
_INLINE = re.compile(r"(?:^|\s)\(?([A-D])[.)]\s+")


def _lines(text):
    t = str(text or '').replace('\r\n', '\n').replace('\r', '\n')
    t = re.sub(r"\\\\(?=\s*(?:\n|$))", '\n', t)        # LaTeX "\\" line breaks
    t = re.sub(r"\\\\\s+", '\n', t)
    t = t.replace('\\newline', '\n').replace('\\par ', '\n')
    return [ln.rstrip() for ln in t.split('\n')]


def _clean(s):
    s = re.sub(r"\s*\\\\\s*$", '', s or '').strip()
    return re.sub(r"\n{3,}", '\n\n', s)


def split_pasted(text):
    if not text:
        return None
    lines = _lines(text)
    answer = ''
    q_lines, opts, order = [], {}, []
    started = False
    for ln in lines:
        am = _ANSWER.match(ln)
        if am:
            answer = am.group(1).upper()
            continue
        om = _OPTION.match(ln)
        if om:
            letter = om.group(1).upper()
            expect = LETTERS[len(order)] if len(order) < len(LETTERS) else None
            if letter == expect and (started or letter == 'A'):
                started = True
                order.append(letter)
                opts[letter] = om.group(2).strip()
                continue
        if started:
            # a continuation line of the last option (but never a new label)
            if ln.strip() and not _LABEL.match(ln) and order:
                opts[order[-1]] = (opts[order[-1]] + ' ' + ln.strip()).strip()
            continue
        stripped = _LABEL.sub('', ln, count=1) if _LABEL.match(ln) else ln
        q_lines.append(stripped)
    if len(order) < 2:
        return _inline(text, answer)
    question = _clean('\n'.join(q_lines))
    if not question:
        return None
    return {'question': question, 'options': {L: _clean(v) for L, v in opts.items()}, 'answer': answer}


def _inline(text, answer):
    """Options on one line: "… ? A. 12 B. 15 C. 18 D. 21"."""
    flat = ' '.join(l.strip() for l in _lines(text) if l.strip() and not _ANSWER.match(l))
    flat = _LABEL.sub('', flat, count=1)
    hits = [m for m in _INLINE.finditer(flat)]
    seq, want = [], 0
    for m in hits:
        if want < len(LETTERS) and m.group(1) == LETTERS[want]:
            seq.append(m)
            want += 1
    if len(seq) < 2:
        return None
    question = _clean(flat[:seq[0].start()])
    if not question:
        return None
    opts = {}
    for i, m in enumerate(seq):
        end = seq[i + 1].start() if i + 1 < len(seq) else len(flat)
        opts[m.group(1)] = _clean(flat[m.end():end])
    return {'question': question, 'options': opts, 'answer': answer}
