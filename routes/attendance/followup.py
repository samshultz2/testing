"""Attendance follow-up: students below the attendance line this term, with
whether (and when) their parents were called, and the log of calls to parents
(website and staff app). Teachers see their own classes; admins see all."""
import csv
import io
from datetime import datetime, timedelta

from models import local_now

from routes.attendance import *  # noqa: F401,F403


def _scope(term_id=None):
    term = (db.session.get(Term, term_id) if term_id else None) or get_active_term()
    if not term:
        return None, []
    caas = filter_classes_for_user(ClassArmAssignment.query.filter_by(term_id=term.id).all(), form_only=True)
    return term, caas


def _since(term):
    return datetime.combine(term.start_date, datetime.min.time()) if term.start_date else local_now() - timedelta(days=120)


def followup_data(term, caas, class_id=None, status=''):
    """Students below the line, each with their latest call this term."""
    from utils import attendance_analytics as AA
    from utils.branch_scope import is_central
    from utils import parent_calls as PC
    data = AA.build(term, caas, is_central=is_central())
    rows = data.get('below_list') or []
    if class_id:
        rows = [r for r in rows if r.get('caa_id') == class_id]
    last = PC.last_calls({r['id'] for r in rows}, since=_since(term))
    out = []
    for r in rows:
        c = last.get(r['id'])
        out.append({**r, 'critical': r['percentage'] < data['critical'], 'last_call': c, 'called': c is not None})
    called = sum(1 for r in out if r['called'])
    if status == 'not_called':
        out = [r for r in out if not r['called']]
    elif status == 'called':
        out = [r for r in out if r['called']]
    return {'term': {'id': term.id, 'name': term.name}, 'threshold': data['threshold'], 'critical': data['critical'],
            'total': len(rows), 'called': called, 'not_called': len(rows) - called,
            'critical_not_called': sum(1 for r in rows if r['percentage'] < data['critical'] and r['id'] not in last),
            'students': out,
            'classes': [{'id': c.id, 'name': c.display_name} for c in caas]}


def calls_data(term, caas, class_id=None, reason='', outcome='', days=None):
    """Calls to parents of students in these classes this term, newest first."""
    from models import ParentCallLog
    from utils import parent_calls as PC
    PC.ensure_table()
    ids = [c.id for c in caas if not class_id or c.id == class_id]
    enr = (StudentEnrollment.query.filter(StudentEnrollment.class_arm_assignment_id.in_(ids or [-1])).all())
    cls_of = {e.student_id: e.class_arm_assignment_id for e in enr}
    names = {c.id: c.display_name for c in caas}
    q = ParentCallLog.query.filter(ParentCallLog.student_id.in_(list(cls_of) or [-1]),
                                   ParentCallLog.called_at >= (local_now() - timedelta(days=days) if days else _since(term)))
    if reason in PC.REASONS:
        q = q.filter(ParentCallLog.reason == reason)
    if outcome in PC.OUTCOMES:
        q = q.filter(ParentCallLog.outcome == outcome)
    rows = q.order_by(ParentCallLog.called_at.desc(), ParentCallLog.id.desc()).limit(1000).all()
    studs = {s.id: s for s in Student.query.filter(Student.id.in_({c.student_id for c in rows} or {-1})).all()}
    out = []
    for c in rows:
        r = PC.row(c)
        st = studs.get(c.student_id)
        r.update(student=st.full_name if st else '', student_code=st.student_id if st else '',
                 **{'class': names.get(cls_of.get(c.student_id), '')})
        out.append(r)
    return out


@attendance_bp.route('/follow-up')
@login_required
def followup():
    from utils import parent_calls as PC
    if not can_access_module('attendance'):
        flash("You don't have access to attendance.", 'error')
        return redirect(url_for('main.dashboard'))
    term, caas = _scope(request.args.get('term_id', type=int))
    if not term:
        flash('Set up a term first.', 'info')
        return redirect(url_for('attendance.index'))
    tab = request.args.get('tab', 'students')
    cid = request.args.get('class_id', type=int)
    d = followup_data(term, caas, cid, request.args.get('status', ''))
    calls = calls_data(term, caas, cid, request.args.get('reason', ''), request.args.get('outcome', '')) if tab == 'calls' else []
    if request.args.get('format') == 'json' or request.headers.get('X-Requested-With') == 'fetch':
        return jsonify({**d, 'calls': calls})
    from utils.access_control import is_admin
    from utils.register_remind import settings as remind_settings
    return render_template('attendance/followup.html', d=d, calls=calls, tab=tab, class_id=cid,
                           remind=remind_settings() if is_admin() else None,
                           status=request.args.get('status', ''), reason=request.args.get('reason', ''),
                           outcome=request.args.get('outcome', ''), reasons=PC.REASONS, outcomes=PC.OUTCOMES)


@attendance_bp.route('/follow-up/calls.csv')
@login_required
def followup_calls_csv():
    if not can_access_module('attendance'):
        abort(403)
    term, caas = _scope(request.args.get('term_id', type=int))
    if not term:
        abort(404)
    rows = calls_data(term, caas, request.args.get('class_id', type=int), request.args.get('reason', ''),
                      request.args.get('outcome', ''))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['When', 'Student', 'Student ID', 'Class', 'Contact', 'Relationship', 'Phone', 'Outcome', 'About', 'Note', 'By'])
    for r in rows:
        w.writerow([r['when'], r['student'], r['student_code'], r['class'], r['contact_name'], r['relationship'],
                    r['contact_phone'], r['outcome_label'], r['reason_label'], r['note'], r['by']])
    return Response(buf.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename="parent-calls-%s.csv"' % term.name.replace(' ', '-')})


@attendance_bp.route('/follow-up/reminders', methods=['POST'])
@login_required
def followup_reminders():
    """Admins: register reminder times (form teachers, then the midday list)."""
    import re
    from models import SchoolSettings
    from utils.access_control import is_admin
    from utils.register_remind import SET_ADMIN_AT, SET_AT, SET_ON
    if not is_admin():
        flash('Only admins can change register reminders.', 'error')
        return redirect(url_for('attendance.followup'))
    hhmm = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')
    at, admin_at = (request.form.get('at') or '').strip(), (request.form.get('admin_at') or '').strip()
    if not (hhmm.match(at) and hhmm.match(admin_at)):
        flash('Enter the times as HH:MM, e.g. 10:00.', 'error')
        return redirect(url_for('attendance.followup'))
    SchoolSettings.set(SET_ON, '1' if request.form.get('on') else '0', 'string', 'Register reminders on')
    SchoolSettings.set(SET_AT, at, 'string', 'Time form teachers are reminded to take the register')
    SchoolSettings.set(SET_ADMIN_AT, admin_at, 'string', 'Time admins get the classes-not-taken list')
    flash('Register reminders saved.', 'success')
    return redirect(url_for('attendance.followup'))
