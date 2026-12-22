"""Offline attendance for the staff app.

The phone keeps the registers of the classes it marks (rosters and every
mark of the term) and works on them with no connection for up to 30 days.
Edits wait on the phone and are sent here together; where the same student's
day was changed by someone else too, the most recent edit wins and the
person whose edit was replaced is told.

Times: the phone sends its own clock with each sync (``sent_at``, ms since
1970) and each edit's time on that clock. The server works out the gap
between the two clocks and compares edits on the school's clock, so a phone
whose clock is wrong doesn't win (or lose) by mistake.
"""
import calendar
from datetime import datetime, timedelta

from flask import g, jsonify, request

from routes.api_v1 import api_error, api_v1_bp, body
from routes.api_v1.staff import allowed, staff_required

MAX_CHANGES = 5000


def _ms(dt):
    """A naive school-clock datetime as ms (the same scale both ways)."""
    return calendar.timegm(dt.timetuple()) * 1000 + dt.microsecond // 1000 if dt else 0


def _from_ms(ms):
    return datetime(1970, 1, 1) + timedelta(milliseconds=int(ms))


def _now():
    from utils import timeutil
    return timeutil.now()


def _markable(term):
    """The classes of ``term`` this person may take the register for."""
    from models import ClassArmAssignment
    from utils.access_control import can_access_class, can_mark_attendance, filter_classes_for_user
    if not can_mark_attendance():
        return []
    rows = filter_classes_for_user(ClassArmAssignment.query.filter_by(term_id=term.id).all(), form_only=True)
    return [a for a in rows if can_mark_attendance(a.id) and can_access_class(a.id)]


def own_profile():
    """The signed-in person's teacher record, admins who also teach included."""
    from utils.access_control import get_current_user
    u = get_current_user()
    try:
        return getattr(u, 'teacher_profile', None) if u else None
    except Exception:
        return None


def _term(term_id=None):
    from models import db, Term
    from utils.helpers import get_active_term
    return (db.session.get(Term, term_id) if term_id else None) or get_active_term()


def _roster(caa_id):
    from models import Student, StudentEnrollment
    from utils.calculations import on_register, roster_order
    from sqlalchemy.orm import contains_eager
    return (StudentEnrollment.query.filter_by(class_arm_assignment_id=caa_id, is_active=True)
            .join(Student).filter(on_register())
            .options(contains_eager(StudentEnrollment.student))
            .order_by(*roster_order()).all())


@api_v1_bp.route('/staff/offline/attendance')
@staff_required
def staff_offline_attendance_meta():
    """What the phone needs to run the register offline: the term's weeks and
    holidays, the classes it may mark, and the warning threshold."""
    if not allowed('attendance.api_mark', True):
        return api_error("You can't take registers.", 403, 'forbidden')
    from models import Holiday, Week
    from utils.attendance_analytics import CRITICAL_PCT, _class_names
    from utils.attendance_profile import warning_threshold
    term = _term(request.args.get('term_id', type=int))
    if term is None:
        return jsonify(term=None, classes=[], server_time=_ms(_now()))
    classes = _markable(term)
    names = _class_names(classes)
    prof = own_profile()
    mine = prof.form_class_ids if prof is not None else set()
    weeks = Week.query.filter_by(term_id=term.id).order_by(Week.week_number).all()
    return jsonify(
        term={'id': term.id, 'name': term.full_name},
        weeks=[{'id': w.id, 'number': w.week_number, 'start': w.start_date.isoformat(),
                'end': w.end_date.isoformat()} for w in weeks],
        holidays=[{'date': h.date.isoformat(), 'reason': h.reason or '', 'type': h.holiday_type or ''}
                  for h in Holiday.query.filter_by(term_id=term.id).all()],
        # ``mine``: the person is form teacher of it, so the phone always keeps it offline
        classes=sorted(({'id': a.id, 'name': names[a.id], 'mine': a.id in mine} for a in classes),
                       key=lambda c: c['name']),
        threshold=warning_threshold(), critical=CRITICAL_PCT,
        today=_now().date().isoformat(), server_time=_ms(_now()),
    )


@api_v1_bp.route('/staff/offline/attendance/class/<int:caa_id>')
@staff_required
def staff_offline_attendance_class(caa_id):
    """A class's roster and its marks for the term. With ``since`` (the
    server_time of the last download) only marks changed after it."""
    from models import db, Attendance, ClassArmAssignment, Week
    from utils.access_control import can_access_class, can_mark_attendance
    caa = db.session.get(ClassArmAssignment, caa_id)
    if caa is None:
        return api_error('Class not found.', 404, 'none')
    if not (can_mark_attendance(caa.id) and can_access_class(caa.id)) or not _branch_ok(caa):
        return api_error("You can't take this class's register.", 403, 'forbidden')
    now = _now()
    roster = _roster(caa.id)
    eids = [e.id for e in roster]
    week_ids = db.select(Week.id).where(Week.term_id == caa.term_id)
    q = Attendance.query.filter(Attendance.enrollment_id.in_(eids or [-1]), Attendance.week_id.in_(week_ids))
    since = request.args.get('since', type=int)
    if since:
        # updated_at is when a mark was made (a phone's edit time for synced
        # ones); marked_at is when the server last received it from a phone
        cut = _from_ms(since - 2000)
        q = q.filter((Attendance.updated_at >= cut) | (Attendance.marked_at >= cut))
    marks = {}
    for a in q.all():
        marks.setdefault(str(a.enrollment_id), {})[a.date.isoformat()] = [
            int(bool(a.morning_present)), int(bool(a.afternoon_present)), _ms(a.updated_at or a.marked_at)]
    return jsonify(
        id=caa.id, name=caa.display_name, term_id=caa.term_id, partial=bool(since),
        students=[{'enrollment_id': e.id, 'student_id': e.student.student_id, 'name': e.student.full_name,
                   'gender': e.student.gender or ''} for e in roster],
        marks=marks, server_time=_ms(now),
    )


def _branch_ok(caa):
    from werkzeug.exceptions import HTTPException
    from utils.branch_scope import require_branch_access
    try:
        require_branch_access(caa.branch_id)
        return True
    except HTTPException:
        return False


def _who(marked_by):
    """The staff account behind a register row's ``marked_by``, if it names
    exactly one person."""
    from models import User
    if not marked_by:
        return None
    rows = User.query.filter((User.username == marked_by) | (User.full_name == marked_by)).limit(2).all()
    return rows[0] if len(rows) == 1 else None


@api_v1_bp.route('/staff/offline/attendance/sync', methods=['POST'])
@staff_required
def staff_offline_attendance_sync():
    """Apply register edits made on the phone. Body: {sent_at, changes:[
    {assignment_id, enrollment_id, date, am, pm, at}]}. The most recent edit
    of a student's day wins; older ones come back in ``kept`` with the marks
    that stayed."""
    if not allowed('attendance.api_mark', True):
        return api_error("You can't take registers.", 403, 'forbidden')
    from models import db, Attendance, ClassArmAssignment, Holiday, User
    from routes.attendance import _week_for_date
    from utils.access_control import can_access_class, can_mark_attendance
    from utils.helpers import is_school_day
    d = body()
    changes = d.get('changes') or []
    if not isinstance(changes, list) or len(changes) > MAX_CHANGES:
        return api_error('Too many changes at once.', 400, 'bad')
    now = _now()
    try:
        skew = _ms(now) - int(d.get('sent_at') or 0) if d.get('sent_at') else 0
    except (TypeError, ValueError):
        skew = 0
    me = g.api_user
    my_name = me.full_name or me.username
    applied, kept, rejected = 0, [], []
    told = {}                          # user_id -> {(class, date)}
    weeks_touched = set()
    caa_cache, roster_cache, hol_cache = {}, {}, {}

    def reject(c, why):
        rejected.append({'assignment_id': c.get('assignment_id'), 'enrollment_id': c.get('enrollment_id'),
                         'date': c.get('date'), 'reason': why})

    for c in changes:
        try:
            cid, eid = int(c.get('assignment_id')), int(c.get('enrollment_id'))
            day = datetime.strptime(str(c.get('date')), '%Y-%m-%d').date()
            at = min(_from_ms(int(c.get('at') or 0) + skew), now)
        except (TypeError, ValueError):
            reject(c, 'Not readable.')
            continue
        if cid not in caa_cache:
            caa = db.session.get(ClassArmAssignment, cid)
            ok = caa is not None and can_mark_attendance(cid) and can_access_class(cid) and _branch_ok(caa)
            caa_cache[cid] = caa if ok else None
            if ok:
                roster_cache[cid] = {e.id for e in _roster(cid)}
                if caa.term_id not in hol_cache:
                    hol_cache[caa.term_id] = Holiday.query.filter_by(term_id=caa.term_id).all()
        caa = caa_cache[cid]
        if caa is None:
            reject(c, "You can't take this class's register.")
            continue
        if eid not in roster_cache[cid]:
            reject(c, 'The student is no longer in this class.')
            continue
        if day > now.date():
            reject(c, "That day hasn't come yet.")
            continue
        week = _week_for_date(caa.term_id, day)
        if week is None or not is_school_day(day, hol_cache[caa.term_id]):
            reject(c, 'Not a school day.')
            continue
        am, pm = bool(c.get('am')), bool(c.get('pm'))
        row = Attendance.query.filter_by(enrollment_id=eid, date=day).first()
        if row is not None:
            same = bool(row.morning_present) == am and bool(row.afternoon_present) == pm
            newer = (row.updated_at or row.marked_at or datetime.min) > at
            if newer and not same:
                kept.append({'assignment_id': cid, 'enrollment_id': eid, 'date': day.isoformat(),
                             'am': int(bool(row.morning_present)), 'pm': int(bool(row.afternoon_present)),
                             'at': _ms(row.updated_at), 'by': row.marked_by or ''})
                continue
            if same:
                applied += 1
                continue
            other = _who(row.marked_by)
            if other is not None and other.id != me.id:
                told.setdefault(other.id, set()).add((caa.display_name, day, cid))
        else:
            row = Attendance(enrollment_id=eid, date=day, week_id=week.id)
            db.session.add(row)
        row.week_id = week.id
        row.morning_present, row.afternoon_present = am, pm
        row.marked_by = my_name
        row.updated_at = at          # when it was marked, on the school's clock
        row.marked_at = now          # when it reached the server (for "changes since")
        weeks_touched.add(week.id)
        applied += 1
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return api_error('Could not save the registers. Try again.', 500, 'error')
    if weeks_touched:
        try:
            from utils.calculations import _invalidate_analytics_for_week
            for w in weeks_touched:
                _invalidate_analytics_for_week(w)
        except Exception:
            db.session.rollback()
    if told:
        _tell_replaced(told, my_name)
    return jsonify(ok=True, applied=applied, kept=kept, rejected=rejected, server_time=_ms(_now()))


def _tell_replaced(told, by):
    """A bell (and phone) notice for each person whose register edit was
    replaced by a newer one from a phone that was offline."""
    from utils.notify import notify
    for uid, items in told.items():
        items = sorted(items, key=lambda x: (x[1], x[0]))
        cls, day, cid = items[0]
        more = len(items) - 1
        what = f'{cls} on {day.strftime("%a %d %b")}' + (f' and {more} more' if more else '')
        try:
            notify('Register changed', f'{by} saved newer marks for {what}, replacing yours.',
                   f'/attendance/app?tab=mark&assignment_id={cid}&date={day.isoformat()}', user_id=uid,
                   category='info')
        except Exception:
            pass
