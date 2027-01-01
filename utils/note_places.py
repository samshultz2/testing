"""Where a student stopped reading a topic's notes, so the note opens there
again on the website, in the app or on another phone.

The page reports, every few seconds while the student reads and when they
leave: the tab (lesson | tricks | fast | past), the number of the paragraph,
list item or heading at the top of the screen, how far into it (0-1), how far
through the tab (%), and the heading above it. Numbers only: no note text is
stored except that short heading."""
from datetime import datetime

TABS = ('lesson', 'tricks', 'fast', 'past')


def _clean(d):
    tab = d.get('tab') if d.get('tab') in TABS else 'lesson'
    try:
        block = max(0, min(int(d.get('block') or 0), 100000))
        frac = max(0.0, min(float(d.get('frac') or 0), 1.0))
        pct = max(0, min(int(round(float(d.get('pct') or 0))), 100))
    except (TypeError, ValueError):
        return None
    label = ' '.join(str(d.get('label') or '').split())[:150] or None
    return dict(tab=tab, block=block, frac=round(frac, 3), pct=pct, label=label)


def save(student, subject_id, topic, data):
    """Keep this student's place in the note; True when saved."""
    from models import db, StudyNotePlace
    topic = (topic or '').strip()[:150]
    v = _clean(data or {})
    if not topic or v is None or not subject_id:
        return False
    row = StudyNotePlace.query.filter_by(student_id=student.id, subject_id=subject_id, topic=topic).first()
    if row is None:
        row = StudyNotePlace(student_id=student.id, subject_id=subject_id, topic=topic)
        db.session.add(row)
    for k, x in v.items():
        setattr(row, k, x)
    row.updated_at = datetime.now()
    try:
        db.session.commit()
    except Exception:                 # opened twice at once, or the table isn't there yet
        db.session.rollback()
        return False
    return True


def get(student, subject_id, topic):
    """{tab, block, frac, pct, label, at} or None (never read, or read from the top)."""
    from models import db, StudyNotePlace
    try:
        row = StudyNotePlace.query.filter_by(student_id=student.id, subject_id=subject_id,
                                             topic=(topic or '').strip()[:150]).first()
    except Exception:
        db.session.rollback()
        return None
    if row is None or (not row.block and not row.frac and (row.tab or 'lesson') == 'lesson'):
        return None
    return dict(tab=row.tab or 'lesson', block=row.block or 0, frac=row.frac or 0, pct=row.pct or 0,
                label=row.label, at=row.updated_at.isoformat(timespec='minutes') if row.updated_at else None)


def last(student, subject_id):
    """The note this student read most recently in a subject and wasn't at the
    end of: {topic, pct, label} or None (for "Continue reading" on the subject page)."""
    from models import db, StudyNotePlace
    try:
        row = (StudyNotePlace.query.filter(StudyNotePlace.student_id == student.id,
                                           StudyNotePlace.subject_id == subject_id)
               .order_by(StudyNotePlace.updated_at.desc()).first())
    except Exception:
        db.session.rollback()
        return None
    if row is None or (row.pct or 0) >= 98 or (not row.block and not row.frac):
        return None
    return dict(topic=row.topic, pct=row.pct or 0, label=row.label, tab=row.tab or 'lesson')


# ---- notes text size (one setting per student, every topic and device) ------
SIZES = (85, 100, 115, 130, 150)


def size_of(student):
    """The student's notes text size in % (100 when never set)."""
    from models import StudyPrefs
    try:
        row = StudyPrefs.query.filter_by(student_id=student.id).first()
        v = row.note_size if row is not None else None
    except Exception:
        return 100
    return v if v in SIZES else 100


def set_size(student, value):
    """Keep the student's notes text size; the size kept (nearest allowed), or None."""
    from models import db, StudyPrefs
    try:
        v = min(SIZES, key=lambda s: abs(s - int(value)))
    except (TypeError, ValueError):
        return None
    row = StudyPrefs.query.filter_by(student_id=student.id).first()
    if row is None:
        row = StudyPrefs(student_id=student.id, remind=False, remind_at='18:00')
        db.session.add(row)
    row.note_size = v
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return None
    return v
