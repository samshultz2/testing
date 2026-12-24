"""Study with a friend.

A student asks a classmate (same class, any arm, this term) to be a study
friend; once they say yes, each sees the other's streak, how many questions
they've done this week, whether they've studied today and their weekly goal —
never scores, answers or weak topics. Up to MAX_FRIENDS each. Either can end
it. Names show as first name and initial.
"""
from datetime import datetime, timedelta

MAX_FRIENDS = 5


class BuddyError(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


def enabled():
    from utils import study_challenge as sc
    return sc.enabled()


def ensure_table():
    from models import db, StudyBuddy
    try:
        StudyBuddy.__table__.create(bind=db.engine, checkfirst=True)
    except Exception:
        db.session.rollback()


def _rows(student):
    from models import StudyBuddy as B
    return B.query.filter((B.from_id == student.id) | (B.to_id == student.id)).all()


def _other(row, student):
    return row.to_id if row.from_id == student.id else row.from_id


def ask(student, friend_id):
    from models import db, StudyBuddy as B
    if not enabled():
        raise BuddyError('Your school has turned this off.', 'off')
    mates = {s.id for s in _classmates(student)}
    if friend_id not in mates:
        raise BuddyError('You can only ask a classmate.', 'bad')
    rows = _rows(student)
    for r in rows:
        if _other(r, student) == friend_id:
            if r.status == 'pending' and r.to_id == student.id:      # they asked first: that's a yes
                return accept(student, r.id)
            raise BuddyError('You have already asked them.' if r.status == 'pending' else 'You are already study friends.', 'exists')
    if sum(1 for r in rows if r.status == 'accepted' or r.from_id == student.id) >= MAX_FRIENDS:
        raise BuddyError('You can have up to %d study friends.' % MAX_FRIENDS, 'too_many')
    row = B(from_id=student.id, to_id=friend_id, status='pending')
    db.session.add(row)
    db.session.commit()
    return row


def accept(student, rid):
    from models import db, StudyBuddy as B
    row = db.session.get(B, rid)
    if row is None or row.to_id != student.id or row.status != 'pending':
        raise BuddyError('That request is gone.', 'none')
    if sum(1 for r in _rows(student) if r.status == 'accepted') >= MAX_FRIENDS:
        raise BuddyError('You can have up to %d study friends.' % MAX_FRIENDS, 'too_many')
    row.status = 'accepted'
    from utils import timeutil
    row.accepted_at = timeutil.now()
    db.session.commit()
    return row


def remove(student, rid):
    """Decline, take back a request, or stop being study friends."""
    from models import db, StudyBuddy as B
    row = db.session.get(B, rid)
    if row is None or student.id not in (row.from_id, row.to_id):
        raise BuddyError('That is gone already.', 'none')
    db.session.delete(row)
    db.session.commit()


def _classmates(student):
    from utils import study_challenge as sc
    return sc.classmates(student)


def _card(friend):
    """What a study friend may see about someone: effort, not results."""
    from models import db, local_now, StudyAnswer
    from utils import study, study_challenge as sc
    from utils import study_coach as coach
    ov = study.overview(friend)
    now = local_now()
    monday = datetime.combine((now - timedelta(days=now.weekday())).date(), datetime.min.time())
    today = datetime.combine(now.date(), datetime.min.time())
    week = (db.session.query(db.func.count(StudyAnswer.id))
            .filter(StudyAnswer.student_id == friend.id, StudyAnswer.created_at >= monday).scalar() or 0)
    studied_today = db.session.query(StudyAnswer.id).filter(
        StudyAnswer.student_id == friend.id, StudyAnswer.created_at >= today).first() is not None
    try:
        g = coach.week_goal(friend)
    except Exception:
        db.session.rollback()
        g = None
    return {'name': sc.short_name(friend), 'streak': ov['streak'], 'week': week, 'today': studied_today,
            'goal': ({'pct': g['pct'], 'met': g['met'], 'subject': g['subject']} if g else None)}


def view(student):
    from models import db, Student
    from utils import study_challenge as sc
    rows = _rows(student)
    friends, incoming, outgoing = [], [], []
    for r in sorted(rows, key=lambda r: r.id):
        other = db.session.get(Student, _other(r, student))
        if other is None:
            continue
        if r.status == 'accepted':
            friends.append(dict(_card(other), id=r.id))
        elif r.to_id == student.id:
            incoming.append({'id': r.id, 'name': sc.short_name(other)})
        else:
            outgoing.append({'id': r.id, 'name': sc.short_name(other)})
    me = _card(student)
    friends.sort(key=lambda f: (-f['week'], f['name']))
    taken = {_other(r, student) for r in rows}
    can_ask = len([r for r in rows if r.status == 'accepted' or r.from_id == student.id]) < MAX_FRIENDS
    mates = [{'id': s.id, 'name': sc.short_name(s)} for s in _classmates(student) if s.id not in taken] if can_ask else []
    return {'me': me, 'friends': friends, 'incoming': incoming, 'outgoing': outgoing,
            'classmates': mates, 'max': MAX_FRIENDS}


def waiting(student):
    from models import StudyBuddy as B
    try:
        return B.query.filter_by(to_id=student.id, status='pending').count()
    except Exception:
        from models import db
        db.session.rollback()
        return 0
