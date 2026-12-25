"""Build one topic's note from several part notes.

A part note is the usual body (full notes, the TRICKS line, then "## In one
minute", steps and "## Quick summary"). The topic note gets:
- full notes: each part under a "# Part title" heading;
- easy part: one "## In one minute" (every part's points), every part's steps in
  order, then one "## Quick summary".
"""
import re

_SEC = re.compile(r"(?m)^## (In one minute|Quick summary)[ \t]*$")
_STEP = re.compile(r"(?m)^=== Step:")


def _pieces(easy):
    """(one-minute md, steps md, summary md) of a part's easy section."""
    first = _STEP.search(easy)
    head, rest = (easy[:first.start()], easy[first.start():]) if first else ('', easy)
    minute = re.sub(r"(?m)^## In one minute[ \t]*\n", '', head).strip()
    m = re.search(r"(?m)^## Quick summary[ \t]*$", rest)
    steps, summary = (rest[:m.start()], rest[m.end():]) if m else (rest, '')
    return minute, steps.strip(), summary.strip()


def compose(parts, tricks_line):
    """parts: [(title, body)]. One part: its body unchanged."""
    if len(parts) == 1:
        return parts[0][1].strip()
    full, minute, steps, summary = [], [], [], []
    for title, body in parts:
        a, _sep, b = body.strip().partition(tricks_line)
        full.append('# %s\n%s' % (title, a.strip()))
        mi, st, su = _pieces(b.strip())
        if mi:
            minute.append(mi)
        if st:
            steps.append(st)
        if su:
            summary.append(su)
    out = '\n\n'.join(full) + '\n\n' + tricks_line + '\n'
    if minute:
        out += '## In one minute\n' + '\n'.join(minute) + '\n'
    out += '\n'.join(steps) + '\n'
    if summary:
        out += '## Quick summary\n' + '\n'.join(summary) + '\n'
    return out
