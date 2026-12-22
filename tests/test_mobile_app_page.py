"""The public "Get the app" page and the Android download."""
import os

from tests.test_study_more import four  # noqa: F401  (fixture)


def test_get_app_page_without_apk(app, client, monkeypatch):
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/edusyncra.apk')
    r = client.get('/app')
    assert r.status_code == 200 and b'being prepared' in r.data
    assert client.get('/app/edusyncra.apk').status_code == 404


def test_get_app_page_with_apk(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    apk = tmp_path / 'edusyncra.apk'
    apk.write_bytes(b'PK\x03\x04' + b'0' * 2048)
    monkeypatch.setattr(m, '_apk_path', lambda name=None: str(apk))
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
    monkeypatch.setattr(m, '_apk_path', lambda name=None: str(apk))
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
    monkeypatch.setattr(m, '_apk_path', lambda name=None: str(apk))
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
    assert 'href="edusyncra://' not in client.get('/app').get_data(as_text=True)    # desktop: no button


def test_portal_home_links_to_app(four):
    c, _sids, _stid = four
    r = c.get('/exam/')
    assert r.status_code == 200 and b'Get the EduSyncra app' in r.data and b'href="/app"' in r.data


def test_open_link_carries_signed_in_student_id_only(app, four, monkeypatch, tmp_path):
    import routes.mobile_app as m
    from models import db, Student
    c, _sids, stid = four
    apk = tmp_path / 'edusyncra.apk'
    apk.write_bytes(b'PK\x03\x04' + b'1' * 1024)
    monkeypatch.setattr(m, '_apk_path', lambda name=None: str(apk))
    with app.app_context():
        code = db.session.get(Student, stid).student_id
    android = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) Chrome/120 Mobile'}
    page = c.get('/app', headers=android).get_data(as_text=True)
    assert 'edusyncra://school?u=http%3A%2F%2Flocalhost&amp;id=' + code in page
    assert 'Student ID filled in' in page
    assert 'pass' not in page.split('edusyncra://')[1].split('"')[0]          # never a password or token
    anon = app.test_client().get('/app', headers=android).get_data(as_text=True)
    assert 'edusyncra://school?u=http%3A%2F%2Flocalhost"' in anon            # no ID when not signed in
    assert m.open_link('') == ''


def test_staff_app_page_and_download(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    staff = tmp_path / 'edusyncra-staff.apk'
    monkeypatch.setattr(m, '_apk_path', lambda name=m.APK_NAME: str(tmp_path / name))
    r = client.get('/app/staff')
    assert r.status_code == 200 and b'being prepared' in r.data
    assert client.get('/app/edusyncra-staff.apk').status_code == 404
    staff.write_bytes(b'PK\x03\x04' + b'2' * 1024)
    monkeypatch.setitem(app.config, 'MOBILE_STAFF_APP_LATEST', '1.0.3')
    page = client.get('/app/staff').get_data(as_text=True)
    assert 'EduSyncra Staff' in page and '/app/edusyncra-staff.apk?v=' in page
    assert 'Google Play' not in page
    r = client.get('/app/edusyncra-staff.apk')
    assert r.status_code == 200 and 'EduSyncra-Staff-1.0.3.apk' in r.headers['Content-Disposition']
    assert client.get('/app/edusyncra.apk').status_code == 404          # the student app is separate


def _zip_bytes():
    """A small but complete zip file, standing in for an APK."""
    import io, zipfile
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('AndroidManifest.xml', 'x' * 4096)
    return b.getvalue()


def test_apk_fetched_once_and_served_from_the_school_site(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/x.apk')
    url = 'https://downloads.example.org/student/edusyncra-1.3.0.apk'
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', url)
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_MB', '41.5')
    monkeypatch.setitem(app.config, 'APP_DOWNLOADS_DIR', str(tmp_path / 'dl'))
    body = _zip_bytes()
    calls = []

    class Resp:
        status_code = 200
        headers = {}
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def iter_content(self, n): yield body

    import requests
    monkeypatch.setattr(requests, 'get', lambda u, **kw: calls.append(u) or Resp())
    page = client.get('/app').get_data(as_text=True)          # starts fetching in the background
    assert 'Download for Android' in page and '41.5' in page
    for _ in range(50):                                        # let the background fetch finish
        if (tmp_path / 'dl').exists() and any(p.suffix == '.apk' for p in (tmp_path / 'dl').iterdir()):
            break
        import time; time.sleep(0.05)
    r = client.get('/app/edusyncra.apk')
    assert r.status_code == 200 and r.data == body               # from the school's own site, no redirect
    assert 'EduSyncra-' in r.headers['Content-Disposition'] and r.mimetype == 'application/vnd.android.package-archive'
    client.get('/app/edusyncra.apk')
    assert calls == [url]                                        # fetched only once
    # a broken fetch (not an APK): the student is sent to the address instead
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', url.replace('1.3.0', '1.3.1'))
    body = b'<html>not found</html>'
    r = client.get('/app/edusyncra.apk')
    assert r.status_code == 302 and r.headers['Location'].endswith('edusyncra-1.3.1.apk')
    assert not [p for p in (tmp_path / 'dl').iterdir() if p.name.endswith('.part')]


def test_apk_hosted_outside_git(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/x.apk')
    monkeypatch.setattr(m, '_download', lambda url, dest: False)       # can't fetch: redirect
    monkeypatch.setitem(app.config, 'APP_DOWNLOADS_DIR', str(tmp_path))
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', 'https://downloads.example.org/edusyncra-1.3.0.apk')
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_MB', '41.5')
    page = client.get('/app').get_data(as_text=True)
    assert 'Download for Android' in page and '41.5' in page
    r = client.get('/app/edusyncra.apk')
    assert r.status_code == 302 and r.headers['Location'] == 'https://downloads.example.org/edusyncra-1.3.0.apk'
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', 'http://insecure.example/x.apk')    # https only
    assert client.get('/app/edusyncra.apk').status_code == 404
    assert client.get('/app/edusyncra-staff.apk').status_code == 404


def test_smaller_builds_for_newer_and_older_phones(app, client, monkeypatch, tmp_path):
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/' + (name or 'x.apk'))
    monkeypatch.setattr(m, '_download', lambda url, dest: False)
    monkeypatch.setitem(app.config, 'APP_DOWNLOADS_DIR', str(tmp_path))
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', 'https://downloads.example.org/student/edusyncra-1.4.0.apk')
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_MB', '41.5,arm64:25.2,armv7:23.4')
    assert 'Smaller downloads' not in client.get('/app').get_data(as_text=True)     # none published yet
    assert client.get('/app/edusyncra-arm64.apk').status_code == 404
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_VARIANTS', 'arm64,armv7')
    page = client.get('/app').get_data(as_text=True)
    assert 'Download for Android (41.5 MB)' in page and 'newer phones (25.2 MB)' in page
    assert 'older or low-cost phones (23.4 MB)' in page and 'getHighEntropyValues' in page
    r = client.get('/app/edusyncra-armv7.apk')
    assert r.status_code == 302 and r.headers['Location'].endswith('/edusyncra-1.4.0-armv7.apk')
    assert client.get('/app/edusyncra-x86.apk').status_code == 404
    assert client.get('/app/edusyncra-staff-arm64.apk').status_code == 404      # staff: not published


def test_download_waits_for_a_fetch_already_running(app, client, monkeypatch, tmp_path):
    """Opening the page starts the fetch in the background; a tap on Download
    meanwhile waits for it and gets the file, not a redirect."""
    import threading, time
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/' + (name or 'x.apk'))
    monkeypatch.setitem(app.config, 'APP_DOWNLOADS_DIR', str(tmp_path))
    monkeypatch.setitem(app.config, 'MOBILE_APP_APK_URL', 'https://downloads.example.org/student/edusyncra-9.9.9.apk')
    started = threading.Event()

    def slow(url, dest):
        started.set()
        time.sleep(0.6)
        with open(dest, 'wb') as f:
            f.write(b'PK\x03\x04' + b'x' * 100)
        return True
    monkeypatch.setattr(m, '_download', slow)
    client.get('/app')                                   # warm-up starts in the background
    assert started.wait(2)
    r = client.get('/app/edusyncra.apk')
    assert r.status_code == 200 and r.get_data().startswith(b'PK')


def test_cut_off_apk_is_never_kept_or_served(app, client, monkeypatch, tmp_path):
    """A fetch that stops part-way (the phone would say "package appears to be
    invalid") is thrown away, and a broken copy kept earlier is fetched again."""
    import routes.mobile_app as m
    monkeypatch.setattr(m, '_apk_path', lambda name=None: '/nonexistent/x.apk')
    url = 'https://downloads.example.org/staff/edusyncra-staff-1.7.0.apk'
    monkeypatch.setitem(app.config, 'MOBILE_STAFF_APP_APK_URL', url)
    monkeypatch.setitem(app.config, 'APP_DOWNLOADS_DIR', str(tmp_path / 'dl'))
    whole = _zip_bytes()
    state = {'body': whole[:len(whole) // 2], 'length': len(whole)}

    class Resp:
        status_code = 200
        def __init__(self): self.headers = {'Content-Length': str(state['length'])}
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def iter_content(self, n): yield state['body']

    import requests
    monkeypatch.setattr(requests, 'get', lambda u, **kw: Resp())
    with app.test_request_context('/'):
        dest = m._kept_path(url)
        assert m._download(url, dest) is False and not __import__('os').path.exists(dest)
        # cut off without a length from the server: the missing zip ending gives it away
        state['length'] = 0
        assert m._download(url, dest) is False
    # a broken copy already on the server is replaced by a whole one
    import os
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'wb') as f:
        f.write(whole[:len(whole) // 2])
    state.update(body=whole, length=len(whole))
    r = client.get('/app/edusyncra-staff.apk')
    assert r.status_code == 200 and r.data == whole
