"""Students' highlights and notes on the JAMB novel (``NovelMark``): what to
remember for the exam. Private to the student; the same marks show on the
website and in the app."""
from __future__ import annotations

COLORS = {'key': 'Key point', 'quote': 'Quote to remember', 'char': 'Character', 'theme': 'Theme or lesson'}
MAX_QUOTE, MAX_NOTE, MAX_PER_NOVEL = 600, 1000, 3000


def as_dict(m):
    return {'id': m.id, 'chapter': m.chapter, 'view': m.view, 'quote': m.quote, 'prefix': m.prefix or '',
            'color': m.color, 'note': m.note or '',
            'at': m.updated_at.strftime('%Y-%m-%d') if m.updated_at else ''}


def marks_for(student_id, novel_id, chapter=None):
    from models import NovelMark as M
    q = M.query.filter_by(student_id=student_id, novel_id=novel_id)
    if chapter is not None:
        q = q.filter_by(chapter=chapter)
    return [as_dict(m) for m in q.order_by(M.chapter, M.id).all()]


def save(student_id, novel_id, d):
    """Add a mark, or change its colour / note (``id`` given). Returns
    (dict, error)."""
    from models import db, NovelMark as M
    color = d.get('color') if d.get('color') in COLORS else 'key'
    note = (str(d.get('note') or '')).strip()[:MAX_NOTE] or None
    mid = d.get('id')
    if mid not in (None, '') and str(mid).isdigit():
        m = M.query.filter_by(id=int(mid), student_id=student_id, novel_id=novel_id).first()
        if m is None:
            return None, 'not found'
        m.color, m.note = color, note
        db.session.commit()
        return as_dict(m), None
    quote = ' '.join(str(d.get('quote') or '').split())[:MAX_QUOTE]
    try:
        chapter = int(d.get('chapter'))
    except (TypeError, ValueError):
        return None, 'chapter'
    if len(quote) < 2:
        return None, 'Select some text first.'
    if M.query.filter_by(student_id=student_id, novel_id=novel_id).count() >= MAX_PER_NOVEL:
        return None, 'You have a lot of highlights already. Remove some first.'
    m = M(student_id=student_id, novel_id=novel_id, chapter=chapter,
          view='summary' if d.get('view') == 'summary' else 'full', quote=quote,
          prefix=' '.join(str(d.get('prefix') or '').split())[-60:], color=color, note=note)
    db.session.add(m)
    db.session.commit()
    return as_dict(m), None


def remove(student_id, novel_id, mid):
    from models import db, NovelMark as M
    n = M.query.filter_by(id=mid, student_id=student_id, novel_id=novel_id).delete()
    db.session.commit()
    return n
