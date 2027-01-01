"""'Explain this' answers kept in a student's notes.

Every explanation a student asks for is kept for them (only them) and shown
under the line they highlighted the next time they open that topic's notes,
on the website or in the app (and offline in the app's saved copy). A line the
note no longer has shows in "Your explanations" at the end of the lesson.
They can remove any of them.
"""
import re

from markupsafe import Markup, escape

MAX_PER_TOPIC = 40
_TAGS = re.compile(r"<[^>]+>")


def save(student, explanation_id, subject_id, topic):
    """Keep this explanation in the student's notes (once); the saved row's id or None."""
    from models import db, SavedNoteExplanation
    if not (student and explanation_id and subject_id and topic):
        return None
    row = SavedNoteExplanation.query.filter_by(student_id=student.id, explanation_id=explanation_id).first()
    if row is None:
        row = SavedNoteExplanation(student_id=student.id, subject_id=subject_id, topic=str(topic)[:200],
                                   explanation_id=explanation_id)
        db.session.add(row)
    else:
        row.subject_id, row.topic = subject_id, str(topic)[:200]
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return None
    return row.id


def remove(student, saved_id):
    from models import db, SavedNoteExplanation
    try:
        n = SavedNoteExplanation.query.filter_by(student_id=student.id, id=int(saved_id or 0)).delete()
        db.session.commit()
        return bool(n)
    except Exception:
        db.session.rollback()
        return False


def for_topic(student, subject_id, topic):
    """[(saved id, highlighted text, explanation body)] oldest first."""
    from models import SavedNoteExplanation as S, NoteExplanation as E
    try:
        rows = (S.query.join(E, E.id == S.explanation_id)
                .with_entities(S.id, E.text, E.body)
                .filter(S.student_id == student.id, S.subject_id == subject_id, S.topic == str(topic or '')[:200])
                .order_by(S.id).limit(MAX_PER_TOPIC).all())
        return [(i, t, b) for i, t, b in rows]
    except Exception:
        return []


def _norm(t):
    t = _TAGS.sub(' ', str(t or ''))
    t = re.sub(r"\\[\(\)\[\]]", ' ', t)
    return re.sub(r"[^a-z0-9]+", ' ', t.lower()).strip()


def _box(sid, text, body):
    from utils import topic_notes as tn
    return ('<div class="tn-saved" data-saved="%d"><div class="tn-saved-h">💡 Your explanation'
            '<button type="button" class="tn-saved-x" data-unsave="%d" aria-label="Remove this explanation">✕</button></div>'
            '<div class="tn-saved-q">“%s”</div>%s</div>') % (sid, sid, escape(text[:300]), tn._render(body))


CSS = ('<style>.tn-saved{margin:.5rem 0 .7rem;padding:.55rem .75rem;border-radius:12px;border:1.5px dashed rgba(99,102,241,.55);'
       'background:rgba(99,102,241,.06);font-size:.95em}.tn-saved-h{display:flex;align-items:center;font-weight:800;color:#4f46e5}'
       '.tn-saved-x{margin-left:auto;border:0;background:transparent;color:#64748b;font-size:1rem;cursor:pointer;padding:.1rem .35rem}'
       '.tn-saved-q{font-style:italic;color:#64748b;margin:.15rem 0 .25rem}.tn-saved .tn-doc{line-height:1.55}'
       '.tn-saved .tn-doc h3{font-size:1em;margin:.6rem 0 .3rem}</style>')


def add(html, saved):
    """The lesson HTML with each saved explanation under its line."""
    if not html or not saved:
        return html
    try:
        from utils.asked_tags import _items
        s = str(html)
        items = _items(s)
        normed = [(_norm(t), start, end) for start, end, t in items]
        inserts, rest = {}, []
        for sid, text, body in saved:
            key = _norm(text)
            at = None
            if len(key) >= 6:
                for n, start, end in normed:
                    if key in n or (len(n) >= 12 and n in key):
                        # after the line's own text (before a list inside it, or its end)
                        stop = re.compile(r'<(?:ul|ol|/li|/p)[\s>]').search(s, end)
                        at = stop.start() if stop else end
                        break
            if at is None:
                rest.append((sid, text, body))
            else:
                inserts.setdefault(at, []).append(_box(sid, text, body))
        out, last = [], 0
        for pos in sorted(inserts):
            out.append(s[last:pos])
            out.append(''.join(inserts[pos]))
            last = pos
        out.append(s[last:])
        s = ''.join(out)
        if rest:
            tail = ('<h3>💡 Your explanations</h3>' + ''.join(_box(i, t, b) for i, t, b in rest))
            end = s.rfind('</div>')
            s = s[:end] + tail + s[end:] if end >= 0 else s + tail
        return Markup(CSS + s)
    except Exception:
        return html
