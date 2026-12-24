"""Staff alerts: notifications that help teachers and admins through the day.

Run from the every-minute jobs worker (``run_staff_alerts``). Each alert goes
through ``utils.notify.notify`` so it lands in the bell, the website push and
the staff app, honouring each person's push topics. Every send is recorded
once (an AnalyticsCache row per key, shared by every worker), so nothing
repeats. Admins turn each kind on or off, and set the times, on Settings →
Staff alerts. Notifications carry only a site path, never tokens, and only
the names a teacher would see on their own class pages.

Kinds:
  lesson      a class you teach starts in N minutes (default 5)
  free        your form class has a free period now (no lesson, or its teacher is on leave)
  birthday    birthdays today: students to their form teacher; staff to colleagues
  absence     students in your form class who missed 3+ days this week
  drop        students whose term average fell sharply from last term
  study_stop  students who were studying for JAMB and stopped for a week
  deadline    scores due soon, with how many you have entered
  exams       CBT tests on the day (starting, students not started, ended) and Mock JAMB days
  study_work  how your study work is going (finished, low scores)
  waiting     chats unread for more than a day
  approvals   leave requests and purchase orders waiting to be approved (admins)
  weekly      Monday summary of last week for admins
"""
from datetime import date, datetime, timedelta

KINDS = [
    ('lesson', 'Class starting soon', 'A teacher hears a few minutes before each lesson they teach.'),
    ('free', 'Free period in my form class', 'The form teacher hears when their class has no lesson, or its teacher is on leave.'),
    ('birthday', 'Birthdays', "Students' birthdays to their form teacher; staff birthdays to everyone."),
    ('absence', 'Students missing days', 'Form teachers hear about students who missed 3 or more days this week (2 pm).'),
    ('drop', 'Scores dropped sharply', "Form teachers hear on Mondays when a student's term average fell 10+ points from last term."),
    ('study_stop', 'Stopped studying for JAMB', 'Form teachers hear on Mondays about students who stopped studying for a week.'),
    ('deadline', 'Score deadline', 'Subject teachers hear 3 days, 1 day and on the day scores are due, with how many they have entered.'),
    ('exams', 'CBT and Mock JAMB on the day', 'Starting in 30 minutes, students not started yet, and how many submitted.'),
    ('study_work', 'Study work progress', 'The teacher who set study work hears at 4 pm how many finished, and low scores.'),
    ('waiting', 'Messages waiting', 'Staff hear each morning about chats unread for more than a day.'),
    ('approvals', 'Approvals waiting', 'Admins hear each morning about leave and purchase orders waiting for approval.'),
    ('weekly', 'Weekly summary', 'Admins get last week in one notification every Monday morning.'),
]
KIND_KEYS = [k for k, _l, _a in KINDS]
TIMES = {'birthday': '07:00', 'absence': '14:00', 'drop': '07:30', 'study_stop': '07:30', 'deadline': '08:00',
         'study_work': '16:00', 'waiting': '09:00', 'approvals': '08:30', 'weekly': '07:00'}
WEEKLY = {'drop', 'study_stop', 'weekly'}          # Mondays only
SCHOOL_DAYS_ONLY = {'lesson', 'free', 'absence', 'deadline', 'approvals', 'waiting'}
SET_DEADLINE, SET_LESSON_MINS = 'score_deadline', 'staff_lesson_mins'
QUIET_ON, QUIET_FROM, QUIET_TO = 'staff_quiet_on', 'staff_quiet_from', 'staff_quiet_to'


# ---- settings ------------------------------------------------------------------
def _get(key, default):
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(key, default)
    except Exception:
        return default
    return default if v in (None, '') else str(v)


def is_on(kind):
    return _get('staff_alert_' + kind, '1').strip().lower() not in ('0', 'false', 'off', 'no')


def at(kind):
    return _get('staff_alert_%s_at' % kind, TIMES.get(kind, '08:00')).strip()[:5]


def lesson_minutes():
    try:
        return max(1, min(30, int(_get(SET_LESSON_MINS, '5'))))
    except ValueError:
        return 5


def score_deadline():
    try:
        return date.fromisoformat(_get(SET_DEADLINE, '').strip()[:10])
    except ValueError:
        return None


def quiet():
    """(on, from 'HH:MM', to 'HH:MM') for staff quiet hours."""
    on = _get(QUIET_ON, '1').strip().lower() not in ('0', 'false', 'off', 'no')
    return on, _get(QUIET_FROM, '21:00')[:5], _get(QUIET_TO, '06:00')[:5]


def in_quiet_hours(now=None):
    from models import local_now
    on, a, b = quiet()
    if not on:
        return False
    hm = (now or local_now()).strftime('%H:%M')
    return (a <= hm or hm < b) if a > b else (a <= hm < b)


def settings_view():
    on, qa, qb = quiet()
    d = score_deadline()
    return {'kinds': [{'id': k, 'label': l, 'about': a, 'on': is_on(k), 'at': at(k) if k in TIMES else None}
                      for k, l, a in KINDS],
            'lesson_minutes': lesson_minutes(), 'score_deadline': d.isoformat() if d else '',
            'quiet_on': on, 'quiet_from': qa, 'quiet_to': qb}


def save_settings(form):
    """Save from a form (website or staff app). Times must be HH:MM."""
    import re
    from models import SchoolSettings
    hm = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')
    for k in KIND_KEYS:
        SchoolSettings.set('staff_alert_' + k, '1' if form.get('on_' + k) in ('on', '1', 'true', True) else '0', 'string')
        t = (form.get('at_' + k) or '').strip()
        if k in TIMES and hm.match(t):
            SchoolSettings.set('staff_alert_%s_at' % k, t, 'string')
    try:
        SchoolSettings.set(SET_LESSON_MINS, str(max(1, min(30, int(form.get('lesson_minutes') or 5)))), 'string')
    except ValueError:
        pass
    d = (form.get('score_deadline') or '').strip()[:10]
    try:
        SchoolSettings.set(SET_DEADLINE, date.fromisoformat(d).isoformat() if d else '', 'string')
    except ValueError:
        pass
    SchoolSettings.set(QUIET_ON, '1' if form.get('quiet_on') in ('on', '1', 'true', True) else '0', 'string')
    for key, name in ((QUIET_FROM, 'quiet_from'), (QUIET_TO, 'quiet_to')):
        t = (form.get(name) or '').strip()
        if hm.match(t):
            SchoolSettings.set(key, t, 'string')


# ---- once-only marks -----------------------------------------------------------------
def _once(key, days=10):
    """True the first time ``key`` is seen (by any worker); False after."""
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    ck = 'staffalert-' + key
    try:
        if AnalyticsCache.query.filter_by(cache_key=ck).first() is not None:
            return False
        db.session.add(AnalyticsCache(cache_key=ck, cache_value='1', expires_at=local_now() + timedelta(days=days)))
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False


def _send(uids, title, body, url, category):
    from utils.notify import notify
    n = 0
    for uid in sorted(set(u for u in uids if u)):
        if notify(title, body, url, user_id=uid, category=category) is not None:
            n += 1
    return n


def _names(items, cap=6):
    items = list(items)
    s = ', '.join(items[:cap])
    return s + (' and %d more' % (len(items) - cap) if len(items) > cap else '')


# ---- who is who ----------------------------------------------------------------------
_IDX = {'at': None, 'map': {}}


def name_index(now=None):
    """{normalized timetable name: {user ids}}, rebuilt every 10 minutes."""
    from models import User, local_now
    from utils.teacher_identity import timetable_name_keys
    now = now or local_now()
    if _IDX['at'] and now - _IDX['at'] < timedelta(minutes=10) and _IDX['map']:
        return _IDX['map']
    idx = {}
    for u in User.query.filter(User.is_active.is_(True)).all():
        try:
            for k in timetable_name_keys(u):
                idx.setdefault(k, set()).add(u.id)
        except Exception:
            continue
    _IDX.update(at=now, map=idx)
    return idx


def users_named(name, idx=None):
    from utils.name_match import normalize_person_name
    if not name:
        return set()
    return set((idx if idx is not None else name_index()).get(normalize_person_name(name), set()))


def form_classes(term):
    """{class arm assignment id: (assignment, [form-teacher user ids])}."""
    from models import ClassArmAssignment, Teacher, TeacherClassAssignment, db
    caas = {a.id: a for a in ClassArmAssignment.query.filter_by(term_id=term.id).all()}
    out = {}
    if not caas:
        return out
    for tca, uid in (db.session.query(TeacherClassAssignment, Teacher.user_id)
                     .join(Teacher, Teacher.id == TeacherClassAssignment.teacher_id)
                     .filter(TeacherClassAssignment.class_arm_assignment_id.in_(list(caas)),
                             TeacherClassAssignment.is_active.isnot(False),
                             TeacherClassAssignment.is_form_teacher.is_(True)).all()):
        a = caas.get(tca.class_arm_assignment_id)
        if a is not None:
            out.setdefault(a.id, (a, []))[1].append(uid)
    return out


def class_students(caa_ids):
    """{assignment id: [Student]} for active enrolments."""
    from models import Student, StudentEnrollment, db
    out = {}
    if not caa_ids:
        return out
    for en, st in (db.session.query(StudentEnrollment, Student)
                   .join(Student, Student.id == StudentEnrollment.student_id)
                   .filter(StudentEnrollment.class_arm_assignment_id.in_(list(caa_ids)),
                           StudentEnrollment.is_active.is_(True), Student.is_active.is_(True)).all()):
        out.setdefault(en.class_arm_assignment_id, []).append(st)
    return out


def _sname(st):
    return ('%s %s' % (st.first_name or '', st.surname or '')).strip()


def _admin_ids():
    from models import User
    return [u.id for u in User.query.filter(User.role.in_(['admin', 'super_admin']), User.is_active.is_(True)).all()]


def _hm(t):
    return t.strftime('%H:%M') if t else ''


# ---- 1. lesson soon, 2. free period ---------------------------------------------------
def run_lessons(now, term):
    from models import ClassArmAssignment, ClassTimetable, TimetableSlot
    sent = {'lesson': 0, 'free': 0}
    slots = [s for s in TimetableSlot.query.filter_by(is_active=True).all() if not s.is_break and s.start_time]
    if not slots:
        return sent
    today = now.date()
    nowdt = now.replace(second=0, microsecond=0)
    mins = lesson_minutes()
    soon, starting = [], []
    for s in slots:
        start = datetime.combine(today, s.start_time)
        ahead = (start - nowdt).total_seconds() / 60
        if 0 < ahead <= mins:
            soon.append((s, int(round(ahead))))
        if 0 <= -ahead < 3:
            starting.append(s)
    if not soon and not starting:
        return sent
    entries = (ClassTimetable.query.join(ClassArmAssignment, ClassTimetable.class_arm_assignment_id == ClassArmAssignment.id)
               .filter(ClassArmAssignment.term_id == term.id, ClassTimetable.is_active.isnot(False),
                       ClassTimetable.day_of_week == today.weekday()).all())
    idx = name_index(now)
    if is_on('lesson'):
        for s, ahead in soon:
            for e in entries:
                if e.slot_id != s.id or not e.subject_id or not e.teacher_name:
                    continue
                uids = users_named(e.teacher_name, idx)
                if not uids or not _once('lesson-%d-%s' % (e.id, today)):
                    continue
                klass = e.class_arm_assignment.display_name if e.class_arm_assignment else 'your class'
                subj = e.subject.name if e.subject else 'Lesson'
                body = '%s · %s–%s%s' % (s.name or 'Period %s' % s.slot_number, _hm(s.start_time), _hm(s.end_time),
                                         (' · ' + e.room) if e.room else '')
                sent['lesson'] += _send(uids, '%s with %s in %d minute%s' % (subj, klass, ahead, '' if ahead == 1 else 's'),
                                        body, '/timetable/mine', 'lesson')
    if is_on('free') and starting:
        on_leave = staff_on_leave(today)
        fcs = form_classes(term)
        by_class = {}
        for e in entries:
            by_class.setdefault(e.class_arm_assignment_id, []).append(e)
        for s in starting:
            for caa_id, (a, uids) in fcs.items():
                todays = by_class.get(caa_id) or []
                if not todays or not uids:          # no timetable for this class today
                    continue
                e = next((x for x in todays if x.slot_id == s.id and x.subject_id), None)
                why = None
                if e is None:
                    why = 'No lesson is on the timetable.'
                elif e.teacher_name and _norm(e.teacher_name) in on_leave:
                    why = '%s (%s) is on leave today.' % (e.teacher_name, e.subject.name if e.subject else 'the teacher')
                if why and _once('free-%d-%d-%s' % (caa_id, s.id, today)):
                    sent['free'] += _send(uids, '%s has a free period now' % a.display_name,
                                          '%s · %s–%s. %s' % (s.name or 'Period %s' % s.slot_number, _hm(s.start_time),
                                                              _hm(s.end_time), why),
                                          '/timetable/?assignment_id=%d' % caa_id, 'lesson')
    return sent


def _norm(name):
    from utils.name_match import normalize_person_name
    return normalize_person_name(name or '')


def staff_on_leave(day):
    """Normalized names of staff on approved leave on ``day``."""
    from models import db
    from models.models_hr import LeaveRecord, StaffMember
    out = set()
    try:
        for sm in (db.session.query(StaffMember).join(LeaveRecord, LeaveRecord.staff_id == StaffMember.id)
                   .filter(LeaveRecord.status == 'Approved', LeaveRecord.start_date <= day,
                           LeaveRecord.end_date >= day).all()):
            for n in ('%s %s' % (sm.first_name, sm.surname), '%s %s' % (sm.surname, sm.first_name)):
                out.add(_norm(n))
    except Exception:
        db.session.rollback()
    return out


# ---- 3. birthdays -------------------------------------------------------------------
def _born_today(dob, today):
    if not dob:
        return False
    if (dob.month, dob.day) == (today.month, today.day):
        return True
    # 29 February birthdays are kept on 28 February in other years
    leap = today.year % 4 == 0 and (today.year % 100 != 0 or today.year % 400 == 0)
    return (dob.month, dob.day) == (2, 29) and not leap and (today.month, today.day) == (2, 28)


def run_birthdays(today, term):
    from models import User
    from models.models_hr import StaffMember
    n = 0
    if term:
        fcs = form_classes(term)
        studs = class_students(list(fcs))
        for caa_id, (a, uids) in fcs.items():
            kids = [s for s in studs.get(caa_id, []) if _born_today(s.date_of_birth, today)]
            if not kids or not uids or not _once('bday-class-%d-%s' % (caa_id, today)):
                continue
            title = ('🎂 %s has a birthday today' % _sname(kids[0])) if len(kids) == 1 else \
                    '🎂 %d birthdays in %s today' % (len(kids), a.display_name)
            n += _send(uids, title, '%s · %s' % (a.display_name, _names(_sname(k) for k in kids)),
                       '/students/%d' % kids[0].id if len(kids) == 1 else None, 'birthday')
    staff = [s for s in StaffMember.query.filter(StaffMember.status == 'Active').all() if _born_today(s.date_of_birth, today)]
    if staff and _once('bday-staff-%s' % today):
        from models import SchoolSettings
        school = (SchoolSettings.get('school_name', '') or 'school').strip()
        own = set()
        for s in staff:
            if s.user_id:
                own.add(s.user_id)
                n += _send([s.user_id], 'Happy birthday, %s! 🎉' % (s.first_name or ''),
                           'Everyone at %s wishes you a wonderful day.' % school, None, 'birthday')
        names = [('%s %s' % (s.first_name, s.surname)).strip() for s in staff]
        others = [u.id for u in User.query.filter(User.is_active.is_(True), User.role != 'student').all() if u.id not in own]
        title = ("🎂 It's %s's birthday today" % names[0]) if len(names) == 1 else '🎂 %d staff birthdays today' % len(names)
        n += _send(others, title, _names(names) + '. Send your good wishes!', None, 'birthday')
    return n


# ---- 4. absences, 5. score drops, 6. stopped studying -------------------------------------
def run_absences(today, term):
    from models import Attendance, StudentEnrollment, db
    monday = today - timedelta(days=today.weekday())
    fcs = form_classes(term)
    if not fcs:
        return 0
    rows = (db.session.query(StudentEnrollment.class_arm_assignment_id, StudentEnrollment.student_id, db.func.count(Attendance.id))
            .join(Attendance, Attendance.enrollment_id == StudentEnrollment.id)
            .filter(StudentEnrollment.class_arm_assignment_id.in_(list(fcs)), Attendance.date >= monday,
                    Attendance.date <= today, Attendance.morning_present.is_(False))
            .group_by(StudentEnrollment.class_arm_assignment_id, StudentEnrollment.student_id).all())
    from models import Student
    hits = {}
    for caa_id, sid, days in rows:
        if days >= 3 and _once('abs-%d-%s' % (sid, monday)):
            hits.setdefault(caa_id, []).append((sid, days))
    n = 0
    for caa_id, lst in hits.items():
        a, uids = fcs[caa_id]
        sts = {s.id: s for s in Student.query.filter(Student.id.in_([x[0] for x in lst])).all()}
        title = ('%s missed %d days this week' % (_sname(sts[lst[0][0]]), lst[0][1])) if len(lst) == 1 else \
                '%d students in %s missed 3+ days this week' % (len(lst), a.display_name)
        n += _send(uids, title, _names('%s (%d days)' % (_sname(sts[s]), d) for s, d in lst if s in sts),
                   '/students/%d' % lst[0][0] if len(lst) == 1 else '/attendance/mark?assignment_id=%d' % caa_id,
                   'pupil')
    return n


def _previous_term(term):
    from models import Term
    if not getattr(term, 'start_date', None):
        return None
    return Term.query.filter(Term.start_date < term.start_date).order_by(Term.start_date.desc()).first()


def run_score_drops(today, term, drop=10):
    from models import TermResult, db
    prev = _previous_term(term)
    if prev is None:
        return 0
    fcs = form_classes(term)
    studs = class_students(list(fcs))
    ids = [s.id for lst in studs.values() for s in lst]
    if not ids:
        return 0

    def avgs(t):
        out = {}
        for sid, avg, cnt in (db.session.query(TermResult.student_id, db.func.avg(TermResult.total_score), db.func.count(TermResult.id))
                              .filter(TermResult.term_id == t.id, TermResult.student_id.in_(ids),
                                      TermResult.total_score.isnot(None)).group_by(TermResult.student_id).all()):
            if cnt >= 3:
                out[sid] = float(avg)
        return out
    now_a, then_a = avgs(term), avgs(prev)
    n = 0
    for caa_id, lst in studs.items():
        a, uids = fcs[caa_id]
        fell = [(s, then_a[s.id], now_a[s.id]) for s in lst
                if s.id in now_a and s.id in then_a and then_a[s.id] - now_a[s.id] >= drop]
        fell = [x for x in fell if _once('drop-%d-%d' % (x[0].id, term.id), days=200)]
        if not fell or not uids:
            continue
        title = ("%s's average dropped sharply" % _sname(fell[0][0])) if len(fell) == 1 else \
                "%d students' averages dropped sharply in %s" % (len(fell), a.display_name)
        n += _send(uids, title, _names('%s: %.0f → %.0f' % (_sname(s), b, c) for s, b, c in fell),
                   '/students/%d' % fell[0][0].id if len(fell) == 1 else None, 'pupil')
    return n


def run_study_stopped(today, term):
    from models import StudyAnswer, db
    fcs = form_classes(term)
    studs = class_students(list(fcs))
    ids = [s.id for lst in studs.values() for s in lst]
    if not ids:
        return 0
    week = datetime.combine(today - timedelta(days=7), datetime.min.time())
    month = datetime.combine(today - timedelta(days=37), datetime.min.time())
    last = dict(db.session.query(StudyAnswer.student_id, db.func.max(StudyAnswer.created_at))
                .filter(StudyAnswer.student_id.in_(ids), StudyAnswer.created_at >= month)
                .group_by(StudyAnswer.student_id).all())
    n = 0
    monday = today - timedelta(days=today.weekday())
    for caa_id, lst in studs.items():
        a, uids = fcs[caa_id]
        gone = [(s, last[s.id]) for s in lst if last.get(s.id) and last[s.id] < week]
        gone = [x for x in gone if _once('stop-%d-%s' % (x[0].id, monday))]
        if not gone or not uids:
            continue
        title = ('%s has stopped studying for JAMB' % _sname(gone[0][0])) if len(gone) == 1 else \
                '%d students in %s stopped studying for JAMB' % (len(gone), a.display_name)
        n += _send(uids, title, _names('%s (last on %s)' % (_sname(s), d.strftime('%d %b')) for s, d in gone)
                   + '. A word from you can get them going again.', '/mock-jamb/study', 'pupil')
    return n


# ---- 7. score deadline --------------------------------------------------------------
def deadline_progress(term):
    """{user id: [(label, entered, of)]} for subjects not fully entered."""
    from models import ClassArmAssignment, ClassSubject, StudentEnrollment, StudentScore, db
    idx = name_index()
    caas = ClassArmAssignment.query.filter_by(term_id=term.id).all()
    enrolled = dict(db.session.query(StudentEnrollment.class_arm_assignment_id, db.func.count(StudentEnrollment.id))
                    .filter(StudentEnrollment.class_arm_assignment_id.in_([a.id for a in caas] or [0]),
                            StudentEnrollment.is_active.is_(True))
                    .group_by(StudentEnrollment.class_arm_assignment_id).all())
    out = {}
    for cs in ClassSubject.query.filter(ClassSubject.term_id == term.id, ClassSubject.is_active.isnot(False),
                                        ClassSubject.teacher_name.isnot(None)).all():
        uids = users_named(cs.teacher_name, idx)
        if not uids:
            continue
        arms = [a for a in caas if a.class_id == cs.class_id and (cs.arm_id is None or a.arm_id == cs.arm_id)]
        of = sum(enrolled.get(a.id, 0) for a in arms)
        if not of:
            continue
        got = (db.session.query(db.func.count(db.func.distinct(StudentScore.student_id)))
               .filter(StudentScore.class_subject_id == cs.id).scalar() or 0)
        if got < of:
            label = '%s %s' % (arms[0].display_name if len(arms) == 1 else (cs.school_class.name if getattr(cs, 'school_class', None) else ''),
                               cs.subject.name if cs.subject else '')
            for u in uids:
                out.setdefault(u, []).append((label.strip(), got, of))
    return out


def run_deadline(today, term):
    d = score_deadline()
    if d is None:
        return 0
    left = (d - today).days
    if left not in (3, 1, 0):
        return 0
    when = 'today' if left == 0 else 'tomorrow' if left == 1 else 'on ' + d.strftime('%A %d %b')
    n = 0
    for uid, rows in deadline_progress(term).items():
        if not _once('deadline-%s-%d-%d' % (d, left, uid)):
            continue
        rows.sort(key=lambda r: r[1] / r[2])
        n += _send([uid], 'Scores are due %s' % when,
                   _names(('%s: %d of %d entered' % r for r in rows), cap=5), '/subjects/scores', 'deadline')
    return n


# ---- 8. CBT and Mock JAMB on the day --------------------------------------------------------
def _exam_people(ex, term, idx):
    from models import ClassSubject, User
    uids = set()
    if ex.created_by:
        u = User.query.filter((User.username == ex.created_by) | (User.full_name == ex.created_by)).first()
        if u:
            uids.add(u.id)
    if term and ex.subject_id and ex.class_id:
        for cs in ClassSubject.query.filter_by(term_id=term.id, subject_id=ex.subject_id, class_id=ex.class_id).all():
            if ex.arm_id is None or cs.arm_id in (None, ex.arm_id):
                uids |= users_named(cs.teacher_name, idx)
    if term:
        for a, fts in form_classes(term).values():
            if a.class_id == ex.class_id and (ex.arm_id is None or a.arm_id == ex.arm_id):
                uids |= set(fts)
    return uids


def _exam_students(ex, term):
    from models import ClassArmAssignment
    if not term or not ex.class_id:
        return []
    ids = [a.id for a in ClassArmAssignment.query.filter_by(term_id=term.id, class_id=ex.class_id).all()
           if ex.arm_id is None or a.arm_id == ex.arm_id]
    return [s for lst in class_students(ids).values() for s in lst]


def run_exams(now, term):
    from models import db
    from models.models_cbt import CBTAttempt, CBTExam
    n = 0
    today = now.date()
    idx = None
    for ex in CBTExam.query.filter(CBTExam.is_published.is_(True), CBTExam.exam_date == today).all():
        try:
            opens, closes = ex.opens_at, ex.closes_at
        except Exception:
            continue
        if not ex.start_time:
            continue
        mins_to = (opens - now).total_seconds() / 60
        since = (now - opens).total_seconds() / 60
        after_close = (now - closes).total_seconds() / 60 if ex.end_time else None
        want = None
        if 0 < mins_to <= 30:
            want = 'soon'
        elif 10 <= since < 20:
            want = 'late'
        elif after_close is not None and 0 <= after_close < 30:
            want = 'end'
        if not want or not _once('cbt-%s-%d' % (want, ex.id)):
            continue
        idx = idx or name_index(now)
        people = _exam_people(ex, term, idx)
        if not people:
            continue
        sts = _exam_students(ex, term)
        rows = CBTAttempt.query.filter_by(exam_id=ex.id).all()
        if want == 'soon':
            n += _send(people, '%s starts at %s' % (ex.title, opens.strftime('%H:%M')),
                       'In %d minutes · %d students' % (round(mins_to), len(sts)), '/cbt/exams/%d/monitor' % ex.id, 'exam')
        elif want == 'late':
            started = {r.student_id for r in rows}
            missing = [s for s in sts if s.id not in started]
            if missing:
                n += _send(people, "%d student%s haven't started %s" % (len(missing), '' if len(missing) == 1 else 's', ex.title),
                           _names(_sname(s) for s in missing), '/cbt/exams/%d/monitor' % ex.id, 'exam')
        else:
            done = sum(1 for r in rows if r.submitted_at)
            n += _send(people, '%s has ended' % ex.title, '%d of %d submitted' % (done, len(sts) or len(rows)),
                       '/cbt/exams/%d/results' % ex.id, 'exam')
    # Mock JAMB days: a morning heads-up and an evening count, to admins.
    try:
        from models.mock_jamb import MockJAMBAttempt, MockJAMBExam
        hm = now.strftime('%H:%M')
        for mx in MockJAMBExam.query.filter(MockJAMBExam.is_published.is_(True), MockJAMBExam.exam_date == today).all():
            if hm >= '07:30' and _once('mock-am-%d' % mx.id):
                n += _send(_admin_ids(), 'Mock JAMB today: %s' % mx.name, 'Students can sit it online today.',
                           '/mock-jamb/exam/%d' % mx.id, 'exam')
            if hm >= '17:00' and _once('mock-pm-%d' % mx.id):
                sat = (db.session.query(db.func.count(db.func.distinct(MockJAMBAttempt.student_id)))
                       .filter(MockJAMBAttempt.mock_exam_id == mx.id).scalar() or 0)
                n += _send(_admin_ids(), '%s: %d student%s sat it today' % (mx.name, sat, '' if sat == 1 else 's'), '',
                           '/mock-jamb/exam/%d' % mx.id, 'exam')
    except Exception:
        db.session.rollback()
    return n


# ---- 9. study work ------------------------------------------------------------------
def run_study_work(today, term):
    from models import db
    from models.mock_jamb import StudyAssignment, StudyAssignmentResult
    start = datetime.combine(today, datetime.min.time())
    rows = (db.session.query(StudyAssignment).join(StudyAssignmentResult, StudyAssignmentResult.assignment_id == StudyAssignment.id)
            .filter(StudyAssignmentResult.completed_at >= start, StudyAssignment.created_by.isnot(None)).distinct().all())
    per = {}
    for w in rows:
        if not _once('work-%d-%s' % (w.id, today)):
            continue
        res = StudyAssignmentResult.query.filter(StudyAssignmentResult.assignment_id == w.id,
                                                 StudyAssignmentResult.completed_at.isnot(None)).all()
        of = 0
        if term:
            from models import ClassArmAssignment
            ids = [a.id for a in ClassArmAssignment.query.filter_by(term_id=term.id, class_id=w.class_id).all()
                   if w.arm_id is None or a.arm_id == w.arm_id]
            of = sum(len(v) for v in class_students(ids).values())
        low = sum(1 for r in res if r.total and r.correct / r.total < 0.4)
        line = '%s: %d%s finished%s' % (w.title, len(res), (' of %d' % of) if of else '',
                                        (', %d under 40%%' % low) if low else '')
        per.setdefault(w.created_by, []).append((w, line))
    n = 0
    for uid, items in per.items():
        title = ('Study work: ' + items[0][1]) if len(items) == 1 else '%d of your study works had answers today' % len(items)
        n += _send([uid], title, '' if len(items) == 1 else _names((x[1] for x in items), cap=4),
                   '/mock-jamb/study/work/%d' % items[0][0].id if len(items) == 1 else '/mock-jamb/study', 'pupil')
    return n


# ---- 10. messages waiting -------------------------------------------------------------
def run_waiting(now):
    from models import db
    from models.models_chat import ChatMessage, ConversationMember
    day_ago, week_ago = now - timedelta(days=1), now - timedelta(days=7)
    per = {}
    try:
        for m, msg in (db.session.query(ConversationMember, ChatMessage)
                       .join(ChatMessage, ChatMessage.conversation_id == ConversationMember.conversation_id)
                       .filter(ChatMessage.sender_id != ConversationMember.user_id,
                               ChatMessage.created_at <= day_ago, ChatMessage.created_at >= week_ago,
                               db.or_(ConversationMember.last_read_at.is_(None),
                                      ChatMessage.created_at > ConversationMember.last_read_at)).all()):
            per.setdefault(m.user_id, set()).add(m.conversation_id)
    except Exception:
        db.session.rollback()
        return 0
    n = 0
    for uid, convs in per.items():
        if _once('wait-%d-%s' % (uid, now.date())):
            k = len(convs)
            n += _send([uid], '%d chat%s waiting for your reply' % (k, '' if k == 1 else 's'),
                       'Unread for more than a day.', '/communication/inbox', 'deadline')
    return n


# ---- 11. approvals waiting ------------------------------------------------------------
def run_approvals(now):
    from models import db
    from models.models_hr import LeaveRecord
    from models.models_sales import PurchaseOrder
    cut = now - timedelta(days=1)
    try:
        leave = LeaveRecord.query.filter(LeaveRecord.status == 'Pending', LeaveRecord.created_at <= cut).count()
        pos = PurchaseOrder.query.filter(PurchaseOrder.status == 'Pending Approval', PurchaseOrder.created_at <= cut).count() \
            if hasattr(PurchaseOrder, 'created_at') else \
            PurchaseOrder.query.filter(PurchaseOrder.status == 'Pending Approval').count()
    except Exception:
        db.session.rollback()
        return 0
    if not (leave or pos) or not _once('approvals-%s' % now.date()):
        return 0
    parts = []
    if leave:
        parts.append('%d leave request%s' % (leave, '' if leave == 1 else 's'))
    if pos:
        parts.append('%d purchase order%s' % (pos, '' if pos == 1 else 's'))
    k = leave + pos
    return _send(_admin_ids(), '%d thing%s waiting for approval' % (k, '' if k == 1 else 's'),
                 ' · '.join(parts) + ', waiting more than a day.', '/hr/leave' if leave else '/sales/purchases', 'deadline')


# ---- 12. weekly summary -----------------------------------------------------------------
def weekly_summary(today):
    from models import Attendance, QuestionReport, StudyAnswer, db
    from models.models_finance import FeePayment
    mon = today - timedelta(days=today.weekday() + 7)
    sun = mon + timedelta(days=6)
    parts = []
    try:
        tot, present = (db.session.query(db.func.count(Attendance.id),
                                         db.func.sum(db.case((Attendance.morning_present.is_(True), 1), else_=0)))
                        .filter(Attendance.date >= mon, Attendance.date <= sun).first())
        if tot:
            parts.append('Attendance %d%%' % round(100 * (present or 0) / tot))
        fees = (db.session.query(db.func.sum(FeePayment.amount))
                .filter(FeePayment.payment_date >= mon, FeePayment.payment_date <= sun).scalar() or 0)
        parts.append('Fees ₦{:,.0f}'.format(fees))
        a = datetime.combine(mon, datetime.min.time())
        b = datetime.combine(sun + timedelta(days=1), datetime.min.time())
        studied = (db.session.query(db.func.count(db.func.distinct(StudyAnswer.student_id)))
                   .filter(StudyAnswer.created_at >= a, StudyAnswer.created_at < b).scalar() or 0)
        parts.append('%d student%s studied' % (studied, '' if studied == 1 else 's'))
        reports = (QuestionReport.query.with_entities(db.func.count(db.func.distinct(QuestionReport.question_id)))
                   .filter(QuestionReport.status == 'open').scalar() or 0)
        if reports:
            parts.append('%d question report%s open' % (reports, '' if reports == 1 else 's'))
    except Exception:
        db.session.rollback()
    return mon, sun, parts


def run_weekly(today):
    if not _once('weekly-%s' % today):
        return 0
    mon, sun, parts = weekly_summary(today)
    if not parts:
        return 0
    return _send(_admin_ids(), 'Last week at school (%s–%s)' % (mon.strftime('%d %b'), sun.strftime('%d %b')),
                 ' · '.join(parts), '/', 'digest')


# ---- the pass ---------------------------------------------------------------------
def run_staff_alerts(app=None, now=None):
    """Everything due now. Returns {kind: notifications sent}."""
    from models import db, local_now
    from routes.api_v1.staff_offline_clock import school_day_reason
    from utils.helpers import get_active_term
    now = now or local_now()
    today, hm = now.date(), now.strftime('%H:%M')
    out = {}
    try:
        term = get_active_term()
    except Exception:
        term = None
    school_day = school_day_reason(today) is None

    def due(kind):
        if not is_on(kind):
            return False
        if kind in SCHOOL_DAYS_ONLY and not school_day:
            return False
        if kind in WEEKLY and today.weekday() != 0:
            return False
        if kind in TIMES:
            return hm >= at(kind) and _once('due-%s-%s' % (kind, today))
        return True

    jobs = [
        ('lesson', lambda: run_lessons(now, term) if term else {}),
        ('exams', lambda: run_exams(now, term)),
        ('birthday', lambda: run_birthdays(today, term)),
        ('absence', lambda: run_absences(today, term) if term else 0),
        ('drop', lambda: run_score_drops(today, term) if term else 0),
        ('study_stop', lambda: run_study_stopped(today, term) if term else 0),
        ('deadline', lambda: run_deadline(today, term) if term else 0),
        ('study_work', lambda: run_study_work(today, term)),
        ('waiting', lambda: run_waiting(now)),
        ('approvals', lambda: run_approvals(now)),
        ('weekly', lambda: run_weekly(today)),
    ]
    for kind, fn in jobs:
        try:
            if kind == 'lesson':
                # lessons and free periods run every minute of a school day
                if school_day and (is_on('lesson') or is_on('free')):
                    out.update(fn() or {})
                continue
            if due(kind):
                out[kind] = fn()
        except Exception:
            db.session.rollback()
            if app is not None:
                app.logger.exception('staff alert %s failed', kind)
    try:
        out['held'] = flush_held(now)
    except Exception:
        db.session.rollback()
    return out


# ---- quiet hours: hold pushes overnight -------------------------------------------------
HELD_KEY = 'staffpush-held'
URGENT = {'warning', 'error'}       # sign-in and security alerts are never held


def hold(targets, title, body, url):
    """Keep a push for the morning (the bell entry is already saved)."""
    import json as _json
    from models import db, local_now
    from utils.app_push import _cache_rw
    try:
        row, rows = _cache_rw(HELD_KEY, [])
        rows = (rows or []) + [{'u': list(targets), 't': (title or '')[:150], 'b': (body or '')[:300], 'url': url}]
        row.cache_value = _json.dumps(rows[-3000:])
        row.expires_at = local_now() + timedelta(days=2)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False


def flush_held(now=None):
    """After quiet hours: one push per held notification, or a single summary
    when someone has more than two waiting. Returns pushes sent."""
    import json as _json
    from models import db, local_now
    from utils import app_push, webpush
    from utils.app_push import _cache_rw
    now = now or local_now()
    if in_quiet_hours(now):
        return 0
    from models.analytics_models import AnalyticsCache
    if AnalyticsCache.query.filter_by(cache_key=HELD_KEY).first() is None:
        return 0
    row, rows = _cache_rw(HELD_KEY, [])
    if not rows:
        return 0
    row.cache_value = '[]'
    db.session.commit()
    per = {}
    for r in rows:
        for u in r.get('u') or []:
            per.setdefault(u, []).append(r)
    web_on, app_on = webpush.is_configured(), app_push._enabled()
    sent = 0
    for uid, items in per.items():
        msgs = items if len(items) <= 2 else [{'t': '%d notifications came in overnight' % len(items),
                                               'b': _names((x['t'] for x in items), cap=3), 'url': '/?bell=1'}]
        for m in msgs:
            if web_on:
                webpush.push_to_users([uid], m['t'], m['b'], m.get('url'))
            if app_on:
                app_push.push_to_users([uid], m['t'], m['b'], m.get('url'))
            sent += 1
    return sent
