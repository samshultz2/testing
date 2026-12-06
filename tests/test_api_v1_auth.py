"""Mobile app API (/api/v1): student sign-in with Bearer tokens."""
import uuid

import pytest

from tests.conftest import enroll_sss3


@pytest.fixture
def student(app):
    from models import db, Student
    sid = 'APP' + uuid.uuid4().hex[:6].upper()
    with app.app_context():
        st = Student(student_id=sid, first_name='Ada', surname='Obi', gender='Female', is_active=True)
        st.set_portal_password('pw-1234')
        db.session.add(st)
        db.session.commit()
        dbid = st.id
    enroll_sss3(app, dbid)
    return {'sid': sid, 'id': dbid, 'pw': 'pw-1234'}


def _login(client, student, pw=None):
    return client.post('/api/v1/auth/login', json={'student_id': student['sid'],
                                                   'password': pw or student['pw'],
                                                   'device': 'Pixel 7', 'platform': 'android'})


def _h(tok):
    return {'Authorization': 'Bearer ' + tok}


def test_school_and_ping(client):
    assert client.get('/api/v1/ping').get_json()['ok'] is True
    r = client.get('/api/v1/school')
    assert r.status_code == 200 and 'name' in r.get_json()['school']
    assert r.headers['Cache-Control'] == 'no-store'


def test_login_me_logout(app, client, student):
    r = _login(client, student)
    assert r.status_code == 200, r.get_data(as_text=True)
    data = r.get_json()
    tok = data['token']
    assert tok.startswith('esa_') and data['student']['student_id'] == student['sid']
    assert data['student']['class']                     # enrolled in SSS3
    with app.app_context():
        from models import ApiToken
        row = ApiToken.query.filter_by(student_id=student['id']).one()
        assert row.token_hash != tok and len(row.token_hash) == 64 and row.device == 'Pixel 7'
    me = client.get('/api/v1/me', headers=_h(tok))
    assert me.status_code == 200 and me.get_json()['student']['first_name'] == 'Ada'
    assert client.post('/api/v1/auth/logout', headers=_h(tok)).status_code == 200
    r = client.get('/api/v1/me', headers=_h(tok))
    assert r.status_code == 401 and r.get_json()['code'] == 'auth'


def test_no_token_or_cookie_only_is_refused(client, student):
    assert client.get('/api/v1/me').status_code == 401
    assert client.get('/api/v1/me', headers=_h('esa_made-up')).status_code == 401
    # A website session does not authenticate the API.
    with client.session_transaction() as s:
        s['cbt_student_id'] = student['id']
    assert client.get('/api/v1/me').status_code == 401


def test_bad_password_generic_and_rate_limited(client, student):
    r = _login(client, student, pw='wrong')
    assert r.status_code == 401 and r.get_json()['error'] == 'Invalid Student ID or password.'
    r = client.post('/api/v1/auth/login', json={'student_id': 'NOPE999', 'password': 'x'})
    assert r.status_code == 401 and r.get_json()['error'] == 'Invalid Student ID or password.'
    for _ in range(10):
        _login(client, student, pw='wrong')
    r = _login(client, student)                    # right password, but locked
    assert r.status_code == 429 and r.get_json()['code'] == 'locked'


def test_password_change_or_deactivation_signs_out(app, client, student):
    from models import db, Student
    tok = _login(client, student).get_json()['token']
    with app.app_context():
        db.session.get(Student, student['id']).set_portal_password('new-pass-9')
        db.session.commit()
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 401
    student['pw'] = 'new-pass-9'
    tok = _login(client, student).get_json()['token']
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 200
    with app.app_context():
        db.session.get(Student, student['id']).is_active = False
        db.session.commit()
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 401


def test_post_needs_no_csrf_token(client, student):
    # JSON POST with no CSRF token works (Bearer-only API) …
    assert _login(client, student).status_code == 200
    # … while the site's own forms still demand one.
    r = client.post('/cbt/portal/login', data={'student_id': student['sid'], 'password': student['pw']})
    assert r.status_code in (302, 303, 400)


def test_find_schools_single_school_is_empty(client):
    assert client.get('/api/v1/schools?q=pio').get_json() == {'schools': []}
