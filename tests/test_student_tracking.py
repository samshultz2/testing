"""Advanced student tracking: activity history with time spent, busy hours,
students active each day, wrong passwords, new and shared devices, students
in a test now, and per-subject performance (growth or decline, what needs work)."""
from datetime import timedelta

from models import (db, Student, StudyAnswer, StudentActivityLog, StudentDevice, CBTLoginEvent,
                    MockJAMBQuestion, local_now)
from tests.test_student_activity import kid  # noqa: F401  (fixture)


def _cleanup(app, stid):
    with app.app_context():
        StudentActivityLog.query.filter_by(student_id=stid).delete()
        StudentDevice.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_activity_history_records_stretches_and_time(app, kid):
    from utils import student_activity as sa
    c, sid, stid = kid
    try:
        c.get('/exam/mock-jamb/study/%d' % sid)
        c.get('/exam/mock-jamb/study/%d/go?mode=drill&topic=Gases' % sid)
        with app.app_context():
            rows = StudentActivityLog.query.filter_by(student_id=stid).order_by(StudentActivityLog.id).all()
            assert len(rows) == 2 and rows[0].activity.startswith('Studying: Chemistry')
            assert 'speed drill' in rows[1].activity and rows[0].source == 'web'
            # an earlier 25-minute stretch and a gap: time spent and busy hours
            now = local_now()
            db.session.add(StudentActivityLog(student_id=stid, started_at=now - timedelta(days=1, minutes=25),
                                              ended_at=now - timedelta(days=1), area='study', activity='Studying: X',
                                              source='app'))
            db.session.commit()
            t = sa.time_spent(stid, 7)
            assert t['total'] >= 26 and t['app'] >= 25 and t['today'] >= 1 and t['areas'][0][0] == 'Studying'
            h = sa.busy_hours([stid], 7)
            assert h['any'] and h['busiest']
            d = sa.daily_active([stid], 7)
            assert d['days'][-1]['n'] == 1 and d['days'][-2]['n'] == 1
        c.get('/exam/logout')
        with app.app_context():
            last = StudentActivityLog.query.filter_by(student_id=stid).order_by(StudentActivityLog.id.desc()).first()
            assert last.ended_at is not None
    finally:
        _cleanup(app, stid)


def test_wrong_password_new_and_shared_devices(app, kid, auth_client):
    from utils import student_devices as sdev
    c, sid, stid = kid
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('right-pass-1')
        db.session.commit()
        code = st.student_id
        other = Student(student_id='OT' + code[2:], first_name='Bayo', surname='Adeyemi', gender='Male')
        db.session.add(other); db.session.commit()
        oid = other.id
    try:
        web = app.test_client()
        with web.session_transaction() as sess:
            sess['_csrf_token'] = 'tok'
        web.post('/exam/login', data={'student_id': code, 'password': 'wrong', '_csrf_token': 'tok'})
        with web.session_transaction() as sess:
            sess['_csrf_token'] = 'tok'
        r = web.post('/exam/login', data={'student_id': code, 'password': 'right-pass-1', '_csrf_token': 'tok'})
        assert r.status_code in (302, 303) and '/exam/login' not in r.headers['Location'], r.headers['Location']
        assert sdev.COOKIE in r.headers.get('Set-Cookie', '')
        with app.app_context():
            assert CBTLoginEvent.query.filter_by(student_id=stid, event='login_failed').count() == 1
            dev = StudentDevice.query.filter_by(student_id=stid).one()
            assert dev.source == 'web' and dev.logins == 1
            key = dev.device_key
            # a second browser later: "new device"; the first browser also used by Bayo: shared
            assert sdev.record(stid, 'b' * 32, 'web', 'Firefox on Windows') is True
            sdev.record(oid, key, 'web', 'Chrome on Android')
            shared = sdev.shared_devices()
            assert any({stid, oid} <= {s for s, _n in g['students']} for g in shared)
            assert stid in sdev.new_device_ids(7)
        page = auth_client.get('/cbt/activity?show=alerts').get_data(as_text=True)
        assert 'wrong password' in page and 'shared device' in page and 'Devices used by more than one student' in page
        d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
        assert 'Wrong password on the website' in d and 'Also used by Adeyemi Bayo' in d
    finally:
        _cleanup(app, stid)
        with app.app_context():
            StudentDevice.query.filter_by(student_id=oid).delete()
            db.session.delete(db.session.get(Student, oid)); db.session.commit()


def test_app_wrong_password_is_recorded(app, kid):
    c, sid, stid = kid
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('right-pass-2'); db.session.commit()
        code = st.student_id
    r = app.test_client().post('/api/v1/auth/login', json={'student_id': code, 'password': 'nope'})
    assert r.status_code == 401
    with app.app_context():
        assert CBTLoginEvent.query.filter_by(student_id=stid, event='app_login_failed').count() == 1


def test_performance_growth_decline_and_what_needs_work(app, kid, auth_client):
    from utils.student_performance import performance
    c, sid, stid = kid
    now = local_now()
    with app.app_context():
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid).all()]
        # 6-7 weeks ago: mostly right; this week and last: mostly wrong (new questions each time)
        n = 0
        for weeks_ago, right in ((6, 9), (5, 9), (1, 3), (0, 2)):
            for i in range(10):
                n += 1
                db.session.add(StudyAnswer(student_id=stid, subject_id=sid, question_id=qids[n % len(qids)],
                                           selected='A', is_correct=i < right, seconds=30, mode='practice',
                                           created_at=now - timedelta(weeks=weeks_ago, hours=i)))
        db.session.commit()
        p = performance(db.session.get(Student, stid), now=now)
        s = p['subjects'][0]
        assert s['direction'] == 'declining' and s['change'] < -20 and s['level'] < 50
        assert p['overall']['declining'] == 1
        kinds = [k for k, _t in p['needs_work']]
        assert kinds[0] == 'down' and 'is going down' in p['needs_work'][0][1]
    d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
    assert 'Performance by subject' in d and 'Going down' in d and 'What needs work' in d
    pr = auth_client.get('/cbt/activity?show=progress&q=okafor').get_data(as_text=True)
    assert 'Okafor Ngozi' in pr and 'down' in pr


def test_in_a_test_now_and_idle(app, kid, auth_client):
    from models import StudentPresence
    c, sid, stid = kid
    with app.app_context():
        now = local_now()
        db.session.add(StudentPresence(student_id=stid, last_seen=now - timedelta(minutes=4), since=now,
                                       area='cbt', activity='CBT test: Chemistry'))
        db.session.commit()
    page = auth_client.get('/cbt/activity?show=tests').get_data(as_text=True)
    assert 'Okafor Ngozi' in page and 'CBT test: Chemistry' in page and 'idle' in page
