"""Remove a student's study / portal records when the student is permanently
deleted (Students → Trash → delete forever).

PostgreSQL enforces foreign keys, so without this a student who ever used
the study area, logged in to the portal or was seen online could not be
purged ("violates foreign key constraint …"). SQLite (tests) doesn't
enforce them, which is how this went unnoticed.

Only the student's own self-study and portal bookkeeping is removed. Exam
results, CBT and Mock JAMB attempts, fees and other school records are not
touched — if those exist, the database still refuses the purge, as before.
Question reports they sent are kept for teachers, without their name.
"""
from __future__ import annotations

from sqlalchemy import event


def _tables():
    from models import (QuestionVariantAnswer, StudyAnswer, StudyBookmark, StudyDaily, StudyWeekly, StudyNote, StudyPaper, StudyProgress, StudyPrefs,
                        StudentPushSubscription, StudyCard, StudyPlan, StudyAssignmentResult, StudentPresence, StudentActivityLog, StudentDevice,
                        CBTLoginEvent, CBTDeviceSession, StudyBadge)
    from models.models_api import ApiToken      # app sign-ins (the database cascades too)
    return [QuestionVariantAnswer, StudyAnswer, StudyBookmark, StudyDaily, StudyWeekly, StudyNote, StudyPaper, StudyProgress, StudyPrefs,
            StudentPushSubscription, StudyCard, StudyPlan, StudyAssignmentResult, StudentPresence, StudentActivityLog, StudentDevice,
            CBTLoginEvent, CBTDeviceSession, StudyBadge, ApiToken]


def _before_delete(mapper, connection, target):
    from models import QuestionReport
    sid = target.id
    for model in _tables():
        t = model.__table__
        try:
            with connection.begin_nested():     # savepoint: a failure here can't poison the purge
                connection.execute(t.delete().where(t.c.student_id == sid))
        except Exception:
            pass                                # e.g. a table an old tenant DB doesn't have
    from models import StudyBuddy
    t = StudyBuddy.__table__
    try:
        with connection.begin_nested():         # study friends: either side
            connection.execute(t.delete().where((t.c.from_id == sid) | (t.c.to_id == sid)))
    except Exception:
        pass
    t = QuestionReport.__table__
    try:
        with connection.begin_nested():
            connection.execute(t.update().where(t.c.student_id == sid).values(student_id=None))
    except Exception:
        pass


def install():
    from models import Student
    if not event.contains(Student, 'before_delete', _before_delete):
        event.listen(Student, 'before_delete', _before_delete)
