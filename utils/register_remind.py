"""Register reminders.

  * Each form teacher whose class has no register for today by the set time
    (default 10:00) gets one reminder, in the bell and on their phone.
  * At midday (default 12:00) admins get one list of the classes still not taken.

Runs from the every-minute scheduler; fires once per school day each (a marker
in SchoolSettings, shared by every worker). Off on weekends, holidays and out of
term. Turn off with the ``register_remind_on`` setting ('0'). Notifications
carry only a site path (never tokens or personal data beyond class names).
"""
from datetime import date

SET_ON, SET_AT, SET_ADMIN_AT = 'register_remind_on', 'register_remind_at', 'register_admin_at'
MARK_T, MARK_A = 'last_register_remind_date', 'last_register_admin_date'


def settings():
    from models import SchoolSettings
    on = str(SchoolSettings.get(SET_ON, '1') or '1').strip().lower() not in ('0', 'false', 'off', 'no')
    at = (SchoolSettings.get(SET_AT, '10:00') or '10:00').strip()[:5]
    admin_at = (SchoolSettings.get(SET_ADMIN_AT, '12:00') or '12:00').strip()[:5]
    return on, at, admin_at


def untaken_classes(day):
    """[(assignment, [form-teacher user ids])] for active-term classes with
    students and no register on ``day``."""
    from models import (Attendance, ClassArmAssignment, StudentEnrollment, Teacher,
                        TeacherClassAssignment, db)
    from utils.helpers import get_active_term
    term = get_active_term()
    if not term:
        return []
    caas = ClassArmAssignment.query.filter_by(term_id=term.id).all()
    if not caas:
        return []
    ids = [a.id for a in caas]
    with_students = {r[0] for r in db.session.query(StudentEnrollment.class_arm_assignment_id)
                     .filter(StudentEnrollment.class_arm_assignment_id.in_(ids),
                             StudentEnrollment.is_active == True).distinct().all()}  # noqa: E712
    taken = {r[0] for r in db.session.query(StudentEnrollment.class_arm_assignment_id)
             .join(Attendance, Attendance.enrollment_id == StudentEnrollment.id)
             .filter(StudentEnrollment.class_arm_assignment_id.in_(ids), Attendance.date == day).distinct().all()}
    teachers = {}
    for tca, uid in (db.session.query(TeacherClassAssignment, Teacher.user_id)
                     .join(Teacher, Teacher.id == TeacherClassAssignment.teacher_id)
                     .filter(TeacherClassAssignment.class_arm_assignment_id.in_(ids),
                             TeacherClassAssignment.is_active == True,          # noqa: E712
                             TeacherClassAssignment.is_form_teacher == True).all()):  # noqa: E712
        teachers.setdefault(tca.class_arm_assignment_id, []).append(uid)
    return [(a, teachers.get(a.id, [])) for a in sorted(caas, key=lambda x: x.display_name or '')
            if a.id in with_students and a.id not in taken]


def run_register_reminders(app=None, now=None):
    """Send what is due now. Returns {'teachers': n, 'admins': bool}."""
    from models import SchoolSettings, local_now
    from routes.api_v1.staff_offline_clock import school_day_reason
    from utils.notify import notify
    now = now or local_now()
    today, hhmm = now.date(), now.strftime('%H:%M')
    out = {'teachers': 0, 'admins': False}
    on, at, admin_at = settings()
    if not on or school_day_reason(today) is not None:
        return out
    iso = today.isoformat()
    due_t = hhmm >= at and SchoolSettings.get(MARK_T) != iso
    due_a = hhmm >= admin_at and SchoolSettings.get(MARK_A) != iso
    if not (due_t or due_a):
        return out
    missing = untaken_classes(today)
    if due_t:
        SchoolSettings.set(MARK_T, iso, 'string', 'Last date form teachers were reminded about registers')
        for a, uids in missing:
            for uid in set(uids):
                if notify("Today's register isn't taken yet",
                          f'{a.display_name}: please take the register.',
                          f'/attendance/mark?assignment_id={a.id}', user_id=uid, category='attendance'):
                    out['teachers'] += 1
    if due_a:
        SchoolSettings.set(MARK_A, iso, 'string', 'Last date admins got the classes-not-taken list')
        if missing:
            names = [a.display_name for a, _ in missing]
            body = ', '.join(names[:12]) + (f' and {len(names) - 12} more' if len(names) > 12 else '')
            n = len(names)
            notify(f"{n} {'class has' if n == 1 else 'classes have'} no register today", body,
                   '/attendance/daily', role='admin', category='attendance')
            out['admins'] = True
    return out
