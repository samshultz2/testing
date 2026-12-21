"""Offline attendance for the staff app: the register pack, changes since a
time, and syncing edits made with no connection (most recent edit wins)."""
import calendar
from datetime import timedelta

from tests.test_api_v1_staff import _login, school  # noqa: F401  (fixture)


def _hdr(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}


def _ms(dt):
    return calendar.timegm(dt.timetuple()) * 1000


def test_offline_register_pack_sync_and_most_recent_edit_wins(client, school, app):
    from models import db, Attendance, StudentEnrollment, Notification, User
    from utils import timeutil
    now = timeutil.now()
    monday = now.date() - timedelta(days=now.date().weekday())
    with app.app_context():
        eid = StudentEnrollment.query.filter_by(student_id=school['kid']).first().id
        other_eid = StudentEnrollment.query.filter_by(student_id=school['other_kid']).first().id
        row = Attendance.query.filter_by(enrollment_id=eid, date=monday).first()
        kept_row = (row.morning_present, row.afternoon_present, row.marked_by, row.updated_at) if row else None
        if row:   # start from "present all day" whatever earlier tests left (restored below)
            row.morning_present = row.afternoon_present = True
            row.updated_at = row.marked_at = now - timedelta(days=2)
            db.session.commit()
        teacher_id = User.query.filter_by(username='sapp_teacher').first().id
        notes_before = Notification.query.filter_by(user_id=teacher_id).count()
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    try:
        # the pack: only the classes this person may mark
        meta = client.get('/api/v1/staff/offline/attendance', headers=t).get_json()
        assert [c['id'] for c in meta['classes']] == [school['mine']]
        assert meta['term']['id'] == school['term'] and meta['weeks'] and meta['threshold']
        assert client.get('/api/v1/staff/offline/attendance', headers=_hdr(client, 'sapp_clerk')).status_code == 403
        cls = client.get('/api/v1/staff/offline/attendance/class/%d' % school['mine'], headers=t).get_json()
        assert eid in [s['enrollment_id'] for s in cls['students']]
        assert client.get('/api/v1/staff/offline/attendance/class/%d' % school['other'], headers=t).status_code == 403
        since = cls['server_time']

        def sync(h, at, am, pm, sent_at=None, **extra):
            ch = {'assignment_id': school['mine'], 'enrollment_id': eid, 'date': monday.isoformat(),
                  'am': am, 'pm': pm, 'at': at}
            ch.update(extra)
            return client.post('/api/v1/staff/offline/attendance/sync', headers=h, json={
                'sent_at': sent_at or _ms(timeutil.now()), 'changes': [ch]}).get_json()

        # the teacher's offline edit is saved under their name
        r = sync(t, _ms(now) - 60_000, 0, 1)
        assert r['applied'] == 1 and not r['kept'] and not r['rejected']
        # it comes back in "changes since"
        d = client.get('/api/v1/staff/offline/attendance/class/%d?since=%d' % (school['mine'], since), headers=t).get_json()
        assert d['partial'] and d['marks'][str(eid)][monday.isoformat()][:2] == [0, 1]
        # an older edit from another phone doesn't replace it: the newer marks come back
        r = sync(a, _ms(now) - 3_600_000, 1, 1)
        assert r['applied'] == 0 and r['kept'][0]['am'] == 0 and r['kept'][0]['by'] == 'Sapp_Teacher'
        # a phone whose clock runs a day fast: its edit from "just now" is really older
        fast = _ms(timeutil.now()) + 86_400_000
        r = sync(a, fast - 120_000, 1, 1, sent_at=fast)
        assert r['kept'], r
        # a newer edit wins, and the teacher is told their marks were replaced
        r = sync(a, _ms(timeutil.now()), 1, 1)
        assert r['applied'] == 1 and not r['kept']
        with app.app_context():
            row = Attendance.query.filter_by(enrollment_id=eid, date=monday).first()
            assert (row.morning_present, row.afternoon_present, row.marked_by) == (True, True, 'Sapp_Admin')
            notes = Notification.query.filter_by(user_id=teacher_id).order_by(Notification.id.desc()).all()
            assert len(notes) == notes_before + 1 and 'replacing yours' in notes[0].body
            assert notes[0].url.startswith('/attendance/app?')
        # turned down: a student not in the class, a day that hasn't come, a class the teacher can't mark
        r = sync(t, _ms(now), 1, 1, enrollment_id=other_eid)
        assert r['rejected'][0]['reason'].startswith('The student')
        r = sync(t, _ms(now), 1, 1, date=(now.date() + timedelta(days=7)).isoformat())
        assert r['rejected'][0]['reason'].startswith("That day")
        r = sync(t, _ms(now), 1, 1, assignment_id=school['other'])
        assert r['rejected'][0]['reason'].startswith("You can't")
    finally:
        with app.app_context():
            row = Attendance.query.filter_by(enrollment_id=eid, date=monday).first()
            if kept_row and row:
                row.morning_present, row.afternoon_present, row.marked_by, row.updated_at = kept_row
            elif row:
                db.session.delete(row)
            Notification.query.filter(Notification.user_id == teacher_id,
                                      Notification.title == 'Register changed').delete()
            db.session.commit()
