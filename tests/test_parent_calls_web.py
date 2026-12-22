"""Parent calls on the website: the student page shows them and takes new
ones; Attendance → Follow-up lists students below the line with their last
call, and the calls log exports to CSV. Teachers see only their own class."""
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)
from tests.test_api_v1_staff_offline import _hdr


def test_follow_up_and_calls_log_are_scoped(client, school):
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    from models import local_now
    now = local_now().isoformat(timespec='minutes')
    for key, sid in (('w-call-0001', school['kid']), ('w-call-0002', school['other_kid'])):
        r = client.post('/api/v1/staff/calls/sync', headers=a, json={'calls': [
            {'key': key, 'student_id': sid, 'called_at': now, 'outcome': 'no_answer', 'reason': 'absence', 'note': 'n'}]})
        assert r.get_json()['saved'] == [key]
    mine = client.get('/api/v1/staff/site/attendance/follow-up?format=json&tab=calls', headers=t)
    assert mine.status_code == 200, mine.get_data(as_text=True)[:300]
    d = mine.get_json()
    assert {c['student_id'] for c in d['calls']} == {school['kid']}            # only the teacher's class
    assert {'total', 'called', 'not_called', 'students', 'threshold'} <= set(d)
    allc = client.get('/api/v1/staff/site/attendance/follow-up?format=json&tab=calls', headers=a).get_json()
    assert {school['kid'], school['other_kid']} <= {c['student_id'] for c in allc['calls']}
    csv = client.get('/api/v1/staff/site/attendance/follow-up/calls.csv', headers=t)
    assert csv.status_code == 200 and b'No answer' in csv.data and b'Absence' in csv.data


def test_student_page_shows_and_logs_calls(auth_client, school):
    from tests.conftest import auth_csrf
    r = auth_client.post('/students/%d/calls' % school['kid'], data={
        '_csrf_token': auth_csrf(auth_client), 'outcome': 'spoke', 'reason': 'health', 'note': 'Fever, back Monday'})
    assert r.status_code == 302 and r.headers['Location'].endswith('#calls')
    html = auth_client.get('/students/%d' % school['kid']).get_data(as_text=True)
    assert 'Calls to parents' in html and 'Fever, back Monday' in html and 'Spoke to them' in html
    page = auth_client.get('/attendance/follow-up?tab=calls').get_data(as_text=True)
    assert 'Attendance follow-up' in page and 'Fever, back Monday' in page


def test_admin_sets_register_reminder_times(app, auth_client, school):
    from tests.conftest import auth_csrf
    from models import SchoolSettings
    ctx = app.app_context(); ctx.push()
    r = auth_client.post('/attendance/follow-up/reminders', data={
        '_csrf_token': auth_csrf(auth_client), 'on': '1', 'at': '09:45', 'admin_at': '12:30'})
    assert r.status_code == 302
    assert SchoolSettings.get('register_remind_at') == '09:45' and SchoolSettings.get('register_admin_at') == '12:30'
    bad = auth_client.post('/attendance/follow-up/reminders', data={
        '_csrf_token': auth_csrf(auth_client), 'at': '25:00', 'admin_at': '12:30'})
    assert bad.status_code == 302 and SchoolSettings.get('register_remind_at') == '09:45'
    assert 'Register reminders' in auth_client.get('/attendance/follow-up').get_data(as_text=True)
    SchoolSettings.set('register_remind_at', '10:00', 'string', 't'); SchoolSettings.set('register_admin_at', '12:00', 'string', 't')
    ctx.pop()
