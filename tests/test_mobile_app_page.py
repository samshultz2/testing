"""The public "Get the app" page and the Android download."""
import os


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
