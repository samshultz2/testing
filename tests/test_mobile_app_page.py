"""The public "Get the app" page and the Android download."""
import os

from tests.test_study_more import four  # noqa: F401  (fixture)


def test_get_app_page_without_apk(app, client, monkeypatch):
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda: '/nonexistent/edusyncra.apk')
    r = client.get('/app')
    assert r.status_code == 200 and b'being prepared' in r.data
    assert client.get('/app/edusyncra.apk').status_code == 404


def test_get_app_page_with_apk(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    apk = tmp_path / 'edusyncra.apk'
    apk.write_bytes(b'PK\x03\x04' + b'0' * 2048)
    monkeypatch.setattr(m, '_apk_path', lambda: str(apk))
    page = client.get('/app').get_data(as_text=True)
    assert 'Download for Android' in page and '/app/edusyncra.apk' in page
    r = client.get('/app/edusyncra.apk')
    assert r.status_code == 200 and r.mimetype == 'application/vnd.android.package-archive'
    assert r.data.startswith(b'PK')


def test_portal_login_links_to_app(client):
    assert b'/app"' in client.get('/exam/login').data


def test_download_is_named_by_version_and_never_stale(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    apk = tmp_path / 'edusyncra.apk'
    apk.write_bytes(b'PK\x03\x04' + b'1' * 1024)
    monkeypatch.setattr(m, '_apk_path', lambda: str(apk))
    monkeypatch.setitem(app.config, 'MOBILE_APP_LATEST', '1.1.0')
    page = client.get('/app').get_data(as_text=True)
    assert '/app/edusyncra.apk?v=%d' % int(os.path.getmtime(apk)) in page     # new APK → new link
    assert 'data:image/svg+xml;base64,' in page                               # QR for computers
    r = client.get('/app/edusyncra.apk')
    assert 'EduSyncra-1.1.0.apk' in r.headers['Content-Disposition']
    assert r.headers['Cache-Control'] == 'no-cache'


def test_school_code_and_open_link(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    apk = tmp_path / 'edusyncra.apk'
    apk.write_bytes(b'PK\x03\x04' + b'1' * 1024)
    monkeypatch.setattr(m, '_apk_path', lambda: str(apk))
    monkeypatch.setitem(app.config, 'TENANT_BASE_DOMAIN', 'edusyncra.site')
    with app.test_request_context('/app', base_url='https://pioneer.edusyncra.site'):
        assert m.school_address() == ('pioneer', 'https://pioneer.edusyncra.site')
    with app.test_request_context('/app', base_url='https://www.edusyncra.site'):
        assert m.school_address() == ('', '')
    with app.test_request_context('/app', base_url='https://portal.myschool.ng'):
        assert m.school_address() == ('', 'https://portal.myschool.ng')
    android = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13; SM-A145F) Chrome/120 Mobile'}
    page = client.get('/app', headers=android).get_data(as_text=True)
    assert 'edusyncra://school?u=http%3A%2F%2Flocalhost' in page and 'Open the app' in page
    assert 'Open the app' not in client.get('/app').get_data(as_text=True)    # desktop: no app to open


def test_portal_home_links_to_app(four):
    c, _sids, _stid = four
    r = c.get('/exam/')
    assert r.status_code == 200 and b'Get the EduSyncra app' in r.data and b'href="/app"' in r.data
