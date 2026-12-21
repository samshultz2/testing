"""Offline clock-in and clock-out for the staff app.

A staff member who taps "Clock in" with no connection gets the tap saved on
the phone, with the phone's time. The taps are sent here when the phone is
back online, and recorded on the school's clock (the gap between the phone's
clock and the school's is worked out at sync, as for offline registers).

The website's rules still apply: only your own record, only on a school day,
one clock-in a day, and a clock-out only after a clock-in. Lateness is worked
out from the time of the tap, not the time it reached the server. Records
made this way say "offline clock-in" so HR can tell them apart.
"""
from datetime import timedelta

from flask import g, jsonify, request

from routes.api_v1 import api_error, api_v1_bp, body
from routes.api_v1.staff import staff_required
from routes.api_v1.staff_offline import _from_ms, _ms, _now

MAX_EVENTS = 200
MAX_AGE_DAYS = 31


def school_day_reason(day):
    """None when ``day`` is a school day, else why it isn't (Weekend, a
    holiday's name, or no term in session)."""
    from models import Holiday, Term
    from utils.helpers import get_active_term
    term = (Term.query.filter(Term.start_date <= day, Term.end_date >= day).first()
            or get_active_term())
    if day.weekday() >= 5:
        return 'Weekend'
    hol = Holiday.query.filter_by(term_id=term.id, date=day).first() if term else None
    if hol:
        return hol.reason or hol.holiday_type or 'Holiday'
    if term and ((term.start_date and day < term.start_date) or (term.end_date and day > term.end_date)):
        return 'Holidays (no term in session)'
    return None


@api_v1_bp.route('/staff/offline/clock/sync', methods=['POST'])
@staff_required
def staff_offline_clock_sync():
    """Body: ``{sent_at, events: [{kind: 'in'|'out', at}]}`` (times in ms on
    the phone's clock). Returns ``applied`` / ``kept`` / ``rejected`` lists,
    each item carrying the event's ``at`` back so the phone can match them."""
    from models import db, StaffAttendance, StaffMember
    from utils import hr
    from utils.access_control import self_scope_level
    from utils.audit import log_action
    from utils.hr_schema import ensure_hr_schema
    ensure_hr_schema()
    staff = StaffMember.query.filter_by(user_id=g.api_user.id, is_active=True).first()
    if not staff:
        return api_error('Your login is not linked to a staff record.', 403, 'forbidden')
    if self_scope_level('hr.self_attendance') != 'edit':
        return api_error("You can't clock in from the app.", 403, 'forbidden')
    from utils.branch_scope import can_access_branch
    if staff.branch_id and not can_access_branch(staff.branch_id):
        return api_error("You can't clock in for this branch.", 403, 'forbidden')

    data = body()
    events = data.get('events') or []
    if not isinstance(events, list) or len(events) > MAX_EVENTS:
        return api_error('Too many clock taps in one sync.', 400, 'bad_request')
    now = _now()
    try:
        skew = _ms(now) - int(data.get('sent_at') or _ms(now))
    except (TypeError, ValueError):
        skew = 0
    applied, kept, rejected = [], [], []

    def _when(e):
        try:
            at = _from_ms(int(e.get('at')) + skew)
        except (TypeError, ValueError):
            return None
        return min(at, now)

    # Oldest first, so a clock-in is recorded before the clock-out that follows it.
    for e in sorted((e for e in events if isinstance(e, dict)), key=lambda e: e.get('at') if isinstance(e.get('at'), (int, float)) else 0):
        kind, raw = e.get('kind'), e.get('at')
        at = _when(e)
        if kind not in ('in', 'out') or at is None:
            rejected.append({'at': raw, 'kind': kind, 'reason': 'Not a clock tap.'})
            continue
        if at < now - timedelta(days=MAX_AGE_DAYS):
            rejected.append({'at': raw, 'kind': kind, 'reason': 'Older than 30 days.'})
            continue
        day = at.date()
        why = school_day_reason(day)
        if why:
            rejected.append({'at': raw, 'kind': kind, 'reason': f'Not a school day ({why}).'})
            continue
        rec = StaffAttendance.query.filter_by(staff_id=staff.id, date=day).first()
        hhmm = at.strftime('%H:%M')
        if kind == 'in':
            if rec and rec.clock_in:
                kept.append({'at': raw, 'kind': kind, 'date': day.isoformat(),
                             'reason': f'Already clocked in at {rec.clock_in}.'})
                continue
            rec, status = hr.mark_attendance_now(staff.id, method='offline', when=at,
                                                 note='offline clock-in (phone)')
            db.session.flush()
            applied.append({'at': raw, 'kind': kind, 'date': day.isoformat(), 'time': rec.clock_in,
                            'status': status, 'minutes_late': rec.minutes_late or 0})
            log_action('hr.clock', detail=f'self · offline · {status} {hhmm} {day.isoformat()}', target=staff)
        else:
            if not rec or not rec.clock_in:
                rejected.append({'at': raw, 'kind': kind, 'reason': 'No clock-in that day.'})
                continue
            if rec.clock_out:
                kept.append({'at': raw, 'kind': kind, 'date': day.isoformat(),
                             'reason': f'Already clocked out at {rec.clock_out}.'})
                continue
            if hhmm < rec.clock_in:
                rejected.append({'at': raw, 'kind': kind, 'reason': f'Before the clock-in at {rec.clock_in}.'})
                continue
            rec.clock_out = hhmm
            db.session.flush()
            applied.append({'at': raw, 'kind': kind, 'date': day.isoformat(), 'time': hhmm})
            log_action('hr.clock', detail=f'self · offline · out {hhmm} {day.isoformat()}', target=staff)
    db.session.commit()
    return jsonify(applied=applied, kept=kept, rejected=rejected, server_time=_ms(now))
