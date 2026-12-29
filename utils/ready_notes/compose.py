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


def add_facts(body, adds, tricks_line):
    """Put extra full-notes facts into a part's body: {heading: markdown}. Under
    an existing "## heading" they go at the end of that section; otherwise they
    become a new "## heading" section before "## Common traps"."""
    if not adds:
        return body
    full, sep, easy = body.partition(tricks_line)
    for head, md in adds.items():
        md = md.strip('\n')
        m = re.search(r"(?m)^## %s[ \t]*$" % re.escape(head), full)
        if m:
            nxt = re.search(r"(?m)^#{1,2} ", full[m.end():])
            at = m.end() + nxt.start() if nxt else len(full)
            full = full[:at].rstrip('\n') + '\n' + md + '\n\n' + full[at:].lstrip('\n')
        else:
            t = re.search(r"(?m)^## Common traps[ \t]*$", full)
            at = t.start() if t else len(full)
            full = full[:at].rstrip('\n') + '\n\n## %s\n%s\n\n' % (head, md) + full[at:]
    return full.rstrip('\n') + '\n\n' + sep + easy if sep else full


def add_step(body, title, md, tricks_line):
    """Put one more "=== Step: title ===" block at the end of a part's steps,
    before its "## Quick summary" (or at the end of the easy section)."""
    full, sep, easy = body.partition(tricks_line)
    if not sep or not md.strip():
        return body
    block = '=== Step: %s ===\n%s\n' % (title, md.strip('\n'))
    m = re.search(r"(?m)^## Quick summary[ \t]*$", easy)
    easy = (easy[:m.start()].rstrip('\n') + '\n\n' + block + '\n' + easy[m.start():]) if m \
        else easy.rstrip('\n') + '\n\n' + block
    return full + sep + easy


def add_shortcuts(body, md, tricks_line):
    """Exam shortcuts in both places a student looks: an "## Exam shortcuts"
    section in the full notes (before Common traps) and the last step of
    Easy ways to remember."""
    lines = md.strip('\n').split('\n')
    head = re.match(r'## [^🧠]*🧠\s*(.*)$', lines[0]) if lines else None
    section = ('🧠 **%s**\n' % head.group(1).strip() if head and head.group(1).strip() else '') + \
        '\n'.join(lines[1:] if lines and lines[0].startswith('## ') else lines)
    body = add_facts(body, {'Exam shortcuts': section}, tricks_line)
    return add_step(body, 'Exam shortcuts', md, tricks_line)


PQ_HEAD = 'Past questions, step by step'
FAST_HEAD = '## ⚡ Real past questions in seconds'


def add_past_questions(parts, pq, tricks_line):
    """Put each part's worked past questions ({part: markdown}) into its notes,
    as a "## Past questions, step by step" section before "## Common traps"."""
    for part, md in pq.items():
        if part in parts:
            parts[part] = add_facts(parts[part], {PQ_HEAD: md}, tricks_line)
    return parts


def shortcuts_with(table, fast, new=None):
    """A Shortcuts table with "Real past questions in seconds" added to each
    part ({part: markdown}), and whole entries for parts that had none."""
    out = dict(table)
    for part, md in (new or {}).items():
        out.setdefault(part, md.strip('\n') + '\n')
    for part, md in fast.items():
        if part in out:
            out[part] = out[part].rstrip('\n') + '\n\n' + FAST_HEAD + '\n' + md.strip('\n') + '\n'
    return out
