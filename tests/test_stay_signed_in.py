"""Staying signed in: the app has no idle limit for students (it ends on
sign-out, a password change, leaving or staff "sign out of every device");
the website keeps a student signed in for a year only when they tick
"Keep me signed in on this device"."""
from datetime import timedelta

from models import db, Student, ApiToken, CBTLoginEvent, local_now
from tests.test_api_v1_auth import _h
from tests.test_student_activity import kid  # noqa: F401  (fixture)
from utils import student_remember as rem


def _login(app, code, pw, remember):
    web = app.test_client()
    with web.session_transaction() as sess:
        sess['_csrf_token'] = 'tok'
    data = {'student_id': code, 'password': pw, '_csrf_token': 'tok'}
    if remember:
        data['remember'] = '1'
    r = web.post('/exam/login', data=data)
    return web, r


def _fresh_browser(app, web):
    """The same browser after it was closed: cookies kept, session gone."""
    with web.session_transaction() as sess:
        sess.clear()
    return web


def test_app_stays_signed_in_after_a_year_unused(app, client, kid):
    _c, _sid, stid = kid
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('pw-123456'); db.session.commit()
        code = st.student_id
    tok = client.post('/api/v1/auth/login', json={'student_id': code, 'password': 'pw-123456'}).get_json()['token']
    with app.app_context():
        t = ApiToken.query.filter_by(student_id=stid, kind='student').one()
        t.last_used_at = local_now() - timedelta(days=400); db.session.commit()
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 200            # still signed in
    with app.app_context():                                                        # a password change ends it
        st = db.session.get(Student, stid)
        st.set_portal_password('another-pw-9'); db.session.commit()
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 401
    with app.app_context():
        ApiToken.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_website_keep_me_signed_in(app, kid):
    _c, _sid, stid = kid
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('pw-abcdef'); db.session.commit()
        code = st.student_id
    try:
        # not ticked: no long-lived cookie, a closed browser means signing in again
        web, r = _login(app, code, 'pw-abcdef', remember=False)
        assert rem.COOKIE not in ' '.join(r.headers.getlist('Set-Cookie'))
        _fresh_browser(app, web)
        assert '/exam/login' in web.get('/exam/home').headers.get('Location', '/exam/login')
        # ticked: back in after the browser was closed, months later
        web, r = _login(app, code, 'pw-abcdef', remember=True)
        assert rem.COOKIE in ' '.join(r.headers.getlist('Set-Cookie'))
        with app.app_context():
            t = ApiToken.query.filter_by(student_id=stid, kind='web').one()
            assert t.token_hash and t.device.startswith('Website')
            t.last_used_at = local_now() - timedelta(days=200); db.session.commit()
        _fresh_browser(app, web)
        page = web.get('/exam/mock-jamb/study')
        assert page.status_code == 200
        with web.session_transaction() as sess:
            assert sess.get('cbt_student_id') == stid
        with app.app_context():
            assert CBTLoginEvent.query.filter_by(student_id=stid, event='auto_login').count() == 1
        # the web key is no app token
        with app.app_context():
            assert ApiToken.query.filter_by(student_id=stid, kind='web').one().revoked_at is None
        raw = [c for c in web.cookie_jar if c.name == rem.COOKIE][0].value if hasattr(web, 'cookie_jar') else None
        if raw:
            assert app.test_client().get('/api/v1/me', headers=_h(raw)).status_code == 401
        # signing out ends it on this browser
        web.get('/exam/logout')
        _fresh_browser(app, web)
        assert '/exam/login' in web.get('/exam/home').headers.get('Location', '/exam/login')
        with app.app_context():
            assert ApiToken.query.filter_by(student_id=stid, kind='web').one().revoked_at is not None
    finally:
        with app.app_context():
            ApiToken.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_staff_sign_out_of_every_device(app, client, kid, auth_client):
    _c, _sid, stid = kid
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('pw-zzzzzz'); db.session.commit()
        code = st.student_id
    try:
        tok = client.post('/api/v1/auth/login', json={'student_id': code, 'password': 'pw-zzzzzz'}).get_json()['token']
        web, _r = _login(app, code, 'pw-zzzzzz', remember=True)
        d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
        assert 'Signed in now' in d and 'Sign out of every device' in d and 'Kept signed in on the website' in d
        with auth_client.session_transaction() as sess:
            csrf = sess.get('_csrf_token')
        r = auth_client.post('/cbt/activity/%d/sign-out' % stid, data={'_csrf_token': csrf})
        assert r.status_code in (302, 303)
        assert client.get('/api/v1/me', headers=_h(tok)).status_code == 401
        _fresh_browser(app, web)
        assert '/exam/login' in web.get('/exam/home').headers.get('Location', '/exam/login')
        assert 'Signed out of every device by staff' in auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
    finally:
        with app.app_context():
            ApiToken.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_staff_app_gets_the_tracking_without_secrets(app, client):
    """The staff app's Student activity screens get performance, time, busy
    hours, devices and sign-ins (no keys or password marks) and can sign a
    student out of every device."""
    from tests.test_api_v1_staff import school as _school_fixture, _sign_in, _h as _sh  # noqa: F401
    import inspect
    gen = inspect.unwrap(_school_fixture)(app)
    sc = next(gen)
    try:
        stid = sc['kid']
        with app.app_context():
            st = db.session.get(Student, stid)
            st.set_portal_password('pw-qqqqqq'); db.session.commit()
            code = st.student_id
        stok = client.post('/api/v1/auth/login', json={'student_id': code, 'password': 'pw-qqqqqq'}).get_json()['token']
        tok = _sign_in(client, 'sapp_admin')
        d = client.get('/api/v1/staff/site/cbt/activity/%d' % stid, headers=_sh(tok)).get_json()
        for k in ('perf', 'spent', 'hours', 'devices', 'failed', 'sessions', 'can_sign_out'):
            assert k in d, k
        assert d['can_sign_out'] is True and len(d['sessions']) == 1
        assert set(d['sessions'][0]) == {'kind', 'device', 'created_at', 'last_used_at'}
        raw = client.get('/api/v1/staff/site/cbt/activity/%d' % stid, headers=_sh(tok)).get_data(as_text=True)
        assert 'pw_mark' not in raw and 'token_hash' not in raw and stok not in raw
        lst = client.get('/api/v1/staff/site/cbt/activity?show=progress', headers=_sh(tok)).get_json()
        assert 'insights' in lst and 'stats' in lst and 'alerts' in lst['stats']
        r = client.post('/api/v1/staff/site/cbt/activity/%d/sign-out' % stid, headers=_sh(tok), data={})
        assert r.status_code < 400, r.get_data(as_text=True)[:300]
        assert client.get('/api/v1/me', headers=_h(stok)).status_code == 401
    finally:
        with app.app_context():
            ApiToken.query.filter_by(student_id=sc['kid']).delete(); db.session.commit()
        next(gen, None)
