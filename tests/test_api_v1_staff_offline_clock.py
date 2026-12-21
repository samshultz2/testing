"""Offline clock-in for the staff app: taps saved on a phone with no
connection are recorded at the time of the tap (on the school's clock), with
the website's rules (school days only, one clock-in a day, clock-out after
clock-in)."""
import calendar
from datetime import datetime, timedelta

from tests.test_api_v1_staff import _login, school  # noqa: F401  (fixture)


def _hdr(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}


def _ms(dt):
    return calendar.timegm(dt.timetuple()) * 1000


def test_offline_clock_sync(client, school, app):
    from models import db, StaffAttendance, StaffMember, User
    from routes.api_v1.staff_offline_clock import school_day_reason
    from utils import timeutil
    with app.app_context():
        u = User.query.filter_by(username='sapp_admin').first()
        sm = StaffMember.query.filter_by(user_id=u.id).first()
        made = sm is None
        if made:
            sm = StaffMember(first_name='Ada', surname='Offclock', status='Active', user_id=u.id)
            db.session.add(sm); db.session.commit()
        sid = sm.id
        now = timeutil.now()
        day = next(now.date() - timedelta(days=n) for n in range(1, 15)
                   if school_day_reason(now.date() - timedelta(days=n)) is None)
        weekend = next(now.date() - timedelta(days=n) for n in range(1, 8)
                       if (now.date() - timedelta(days=n)).weekday() == 6)
        StaffAttendance.query.filter_by(staff_id=sid, date=day).delete()
        db.session.commit()
    h = _hdr(client, 'sapp_admin')
    # The phone's clock runs 10 minutes fast: its 07:40 is the school's 07:30.
    phone_now = now + timedelta(minutes=10)
    t_in = datetime.combine(day, datetime.min.time()) + timedelta(hours=7, minutes=40)
    t_out = datetime.combine(day, datetime.min.time()) + timedelta(hours=15, minutes=10)
    t_sun = datetime.combine(weekend, datetime.min.time()) + timedelta(hours=8)
    try:
        r = client.post('/api/v1/staff/offline/clock/sync', headers=h, json={
            'sent_at': _ms(phone_now),
            'events': [{'kind': 'out', 'at': _ms(t_out)}, {'kind': 'in', 'at': _ms(t_in)},
                       {'kind': 'in', 'at': _ms(t_sun)}, {'kind': 'nap', 'at': _ms(t_in)}]})
        d = r.get_json()
        assert r.status_code == 200, d
        kinds = {(a['kind'], a['time']) for a in d['applied']}
        assert kinds == {('in', '07:30'), ('out', '15:00')}, d
        assert {x['reason'][:16] for x in d['rejected']} == {'Not a school day', 'Not a clock tap.'}
        with app.app_context():
            rec = StaffAttendance.query.filter_by(staff_id=sid, date=day).first()
            assert rec.clock_in == '07:30' and rec.clock_out == '15:00' and 'offline' in rec.note
        # The same taps again (a retry) change nothing and come back as kept.
        r = client.post('/api/v1/staff/offline/clock/sync', headers=h, json={
            'sent_at': _ms(phone_now), 'events': [{'kind': 'in', 'at': _ms(t_in)}, {'kind': 'out', 'at': _ms(t_out)}]})
        d = r.get_json()
        assert not d['applied'] and len(d['kept']) == 2 and 'Already clocked in at 07:30' in d['kept'][0]['reason']
        # No clock-out without a clock-in; nothing older than 30 days.
        other = day - timedelta(days=7)
        with app.app_context():
            StaffAttendance.query.filter_by(staff_id=sid, date=other).delete(); db.session.commit()
        old = now - timedelta(days=40)
        d = client.post('/api/v1/staff/offline/clock/sync', headers=h, json={
            'sent_at': _ms(now), 'events': [
                {'kind': 'out', 'at': _ms(datetime.combine(other, datetime.min.time()) + timedelta(hours=15))},
                {'kind': 'in', 'at': _ms(old)}]}).get_json()
        reasons = {x['reason'] for x in d['rejected']}
        assert 'Older than 30 days.' in reasons
        assert 'No clock-in that day.' in reasons or any(x['reason'].startswith('Not a school day') for x in d['rejected'])
        # Signed out, and people without the self clock-in right, are refused.
        assert client.post('/api/v1/staff/offline/clock/sync', json={'events': []}).status_code == 401
        assert client.post('/api/v1/staff/offline/clock/sync', headers=_hdr(client, 'sapp_clerk'),
                           json={'events': []}).status_code == 403
    finally:
        with app.app_context():
            StaffAttendance.query.filter_by(staff_id=sid).filter(
                StaffAttendance.note.like('offline%')).delete(synchronize_session=False)
            if made:
                StaffMember.query.filter_by(id=sid).delete()
            db.session.commit()
