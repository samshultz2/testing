"""Parent call log for the staff app.

  GET  /api/v1/staff/students/<id>/calls   the calls logged for a student
  POST /api/v1/staff/calls/sync            calls logged on the phone (also offline), sent in a batch

Anyone who may open the student's page may see and log their calls; a form
teacher only for their own students, and only within their branch. Each call
carries a key made on the phone, so sending the same batch twice saves it once.
"""
from datetime import datetime, timedelta

from flask import g, jsonify, request

from routes.api_v1 import api_error, api_v1_bp
from routes.api_v1.staff import gate, staff_required

OUTCOMES = ('spoke', 'no_answer', 'busy', 'wrong_number', 'message')
REASONS = ('absence', 'lateness', 'behaviour', 'academics', 'health', 'other')
MAX_BATCH = 100


from utils.parent_calls import ensure_table  # noqa: E402


def _student(sid):
    """The student when this user may open their page, else None."""
    from models import db, Student
    from utils.access_control import teacher_form_student_ids
    from utils.branch_scope import can_access_branch
    try:
        st = db.session.get(Student, int(sid))
    except (TypeError, ValueError):
        return None
    if st is None or getattr(st, 'deleted_at', None) is not None or not can_access_branch(st.branch_id):
        return None
    tids = teacher_form_student_ids()
    if tids is not None and st.id not in tids:
        return None
    return st


def _when(v):
    from models import local_now
    now = local_now()
    try:
        if isinstance(v, (int, float)):
            t = datetime.fromtimestamp(v / 1000.0)
        else:
            t = datetime.fromisoformat(str(v).replace('Z', '')[:19])
    except (TypeError, ValueError, OverflowError, OSError):
        return None
    if t > now + timedelta(hours=1) or t < now - timedelta(days=120):
        return None
    return t


def _row(c, me):
    from utils.parent_calls import row
    return row(c, me)


@api_v1_bp.route('/staff/students/<int:student_id>/calls')
@staff_required
def staff_student_calls(student_id):
    denied = gate('main.view_student', write=False)
    if denied is not None:
        return denied
    st = _student(student_id)
    if st is None:
        return api_error('You can only see calls for your own students.', 403, 'forbidden')
    ensure_table()
    from models import ParentCallLog
    rows = (ParentCallLog.query.filter_by(student_id=st.id)
            .order_by(ParentCallLog.called_at.desc(), ParentCallLog.id.desc()).limit(50).all())
    me = g.api_user.id
    return jsonify(calls=[_row(c, me) for c in rows])


@api_v1_bp.route('/staff/calls/sync', methods=['POST'])
@staff_required
def staff_calls_sync():
    denied = gate('main.view_student', write=False)
    if denied is not None:
        return denied
    data = request.get_json(silent=True) or {}
    items = data.get('calls')
    if not isinstance(items, list):
        return api_error('Send a list of calls.', 400, 'bad_request')
    ensure_table()
    from models import db, ParentCallLog
    me = g.api_user.id
    saved, rejected = [], []
    for c in items[:MAX_BATCH]:
        if not isinstance(c, dict):
            continue
        key = str(c.get('key') or '').strip()[:40]
        if len(key) < 8:
            rejected.append({'key': key, 'reason': 'This call has no key.'})
            continue
        if ParentCallLog.query.filter_by(key=key).first() is not None:
            saved.append(key)                      # sent before: already saved
            continue
        st = _student(c.get('student_id'))
        if st is None:
            rejected.append({'key': key, 'reason': 'You can only log calls for your own students.'})
            continue
        when = _when(c.get('called_at'))
        if when is None:
            rejected.append({'key': key, 'reason': 'The time of the call is not right.'})
            continue
        outcome = c.get('outcome') if c.get('outcome') in OUTCOMES else 'spoke'
        reason = c.get('reason') if c.get('reason') in REASONS else None
        db.session.add(ParentCallLog(
            key=key, student_id=st.id, user_id=me, called_at=when, outcome=outcome, reason=reason,
            contact_name=(str(c.get('contact_name') or '').strip()[:120] or None),
            contact_phone=(str(c.get('contact_phone') or '').strip()[:40] or None),
            relationship=(str(c.get('relationship') or '').strip()[:40] or None),
            note=(str(c.get('note') or '').strip()[:2000] or None)))
        try:
            db.session.commit()                    # one at a time: a clash rolls back only this call
            saved.append(key)
        except Exception:
            db.session.rollback()
            if ParentCallLog.query.filter_by(key=key).first() is not None:
                saved.append(key)
            else:
                rejected.append({'key': key, 'reason': 'Could not save this call.'})
    db.session.commit()
    return jsonify(saved=saved, rejected=rejected)


@api_v1_bp.route('/staff/calls/last')
@staff_required
def staff_calls_last():
    """When each of these students' parents was last called (for "suggested
    calls"): ?ids=1,2,3 (at most 200). Students this person can't open are
    left out."""
    denied = gate('main.view_student', write=False)
    if denied is not None:
        return denied
    from utils.parent_calls import last_calls
    ids = []
    for x in (request.args.get('ids') or '').split(',')[:200]:
        try:
            ids.append(int(x))
        except ValueError:
            pass
    ok = [st.id for st in (_student(i) for i in ids) if st is not None]
    rows = last_calls(ok)
    return jsonify(last={str(k): {'called_at': v['called_at'], 'outcome': v['outcome']} for k, v in rows.items()})
