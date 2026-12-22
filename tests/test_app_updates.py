"""Over-the-air app updates (Expo Updates protocol v1)."""
import base64
import email
import hashlib
import json
import os

from tests.test_study_more import four  # noqa: F401  (fixture)

H = {'expo-platform': 'android', 'expo-runtime-version': '1', 'expo-protocol-version': '1'}


def _published(app):
    with open(os.path.join(app.root_path, 'app_updates', 'student', '1', 'current.json')) as f:
        return json.load(f)


def _parts(r):
    msg = email.message_from_bytes(b'Content-Type: ' + r.headers['Content-Type'].encode() + b'\r\n\r\n' + r.data)
    assert msg.is_multipart()
    return {p.get_param('name', header='content-disposition'): json.loads(p.get_payload(decode=True))
            for p in msg.get_payload()}


def test_phone_gets_the_published_update_and_its_files(app, client):
    rec = _published(app)
    r = client.get('/app-updates/manifest', headers=H)
    assert r.status_code == 200 and r.headers['expo-protocol-version'] == '1'
    assert r.headers['expo-sfv-version'] == '0' and 'max-age=0' in r.headers['Cache-Control']
    parts = _parts(r)
    m = parts['manifest']
    assert m['id'] == rec['id'] and m['runtimeVersion'] == '1' and m['createdAt']
    assert parts['extensions'] == {'assetRequestHeaders': {}}
    assert m['launchAsset']['contentType'] == 'application/javascript' and m['assets']
    for a in [m['launchAsset']] + m['assets']:
        if a is not m['launchAsset']:
            assert a['fileExtension'].startswith('.')
        path = a['url'].split('://', 1)[1].split('/', 1)[1]
        got = client.get('/' + path)
        assert got.status_code == 200 and got.mimetype == a['contentType']
        # the phone checks each file against the manifest hash (base64url SHA-256)
        assert base64.urlsafe_b64encode(hashlib.sha256(got.data).digest()).decode().rstrip('=') == a['hash']
        assert 'immutable' in got.headers['Cache-Control']


def test_nothing_new_is_a_204(app, client):
    rec = _published(app)
    r = client.get('/app-updates/manifest', headers=dict(H, **{'expo-current-update-id': rec['id'].upper()}))
    assert r.status_code == 204 and r.headers['expo-protocol-version'] == '1' and not r.data
    # an older app (another runtime) is never sent code it can't run
    r = client.get('/app-updates/manifest', headers=dict(H, **{'expo-runtime-version': '0'}))
    assert r.status_code == 204
    r = client.get('/app-updates/manifest', headers=dict(H, **{'expo-runtime-version': '../1'}))
    assert r.status_code == 204
    assert client.get('/app-updates/manifest', headers={'expo-runtime-version': '1'}).status_code == 400


def test_only_listed_files_are_served(app, client):
    rec = _published(app)
    base = '/app-updates/assets/student/1/%s/' % rec['id']
    assert client.get(base + 'current.json').status_code == 404
    assert client.get(base + '../current.json').status_code == 404
    assert client.get('/app-updates/assets/student/1/00000000-0000-0000-0000-000000000000/'
                      + rec['launchAsset']['path']).status_code == 404


def test_updates_answer_on_any_host_without_a_school(app, client, monkeypatch):
    monkeypatch.setitem(app.config, 'MULTI_TENANT', True)
    monkeypatch.setitem(app.config, 'TENANT_BASE_DOMAIN', 'edusyncra.site')
    r = client.get('/app-updates/manifest', headers=H, base_url='https://edusyncra.site')
    assert r.status_code == 200
    assert _parts(r)['manifest']['launchAsset']['url'].startswith('https://edusyncra.site/app-updates/assets/student/1/')
    r = client.get('/app-updates/manifest', headers=H, base_url='https://noschool.edusyncra.site')
    assert r.status_code == 200


def test_app_is_told_its_runtime_and_where_to_get_a_new_apk(app, client):
    old = app.config['MOBILE_APP_RUNTIME']
    app.config['MOBILE_APP_RUNTIME'] = '1'
    try:
        a = client.get('/api/v1/school').get_json()['school']['app']
        assert a['runtime'] == '1' and a['download_url'].endswith('/app')
    finally:
        app.config['MOBILE_APP_RUNTIME'] = old


def test_app_json_runtime_matches_the_server(app):
    cfg = json.load(open(os.path.join(app.root_path, 'mobile', 'app.json')))['expo']
    assert cfg['runtimeVersion'] == app.config['MOBILE_APP_RUNTIME'] == '3'
    assert cfg['updates']['url'] == 'https://edusyncra.site/app-updates/manifest'
    assert os.path.isfile(os.path.join(app.root_path, 'app_updates', 'student', cfg['runtimeVersion'], 'current.json'))


def test_staff_app_json_matches_the_server(app):
    cfg = json.load(open(os.path.join(app.root_path, 'mobile-staff', 'app.json')))['expo']
    assert cfg['runtimeVersion'] == app.config['MOBILE_STAFF_APP_RUNTIME']
    assert cfg['version'] == app.config['MOBILE_STAFF_APP_LATEST']
    assert cfg['updates']['url'] == 'https://edusyncra.site/app-updates/manifest?app=staff'
    assert cfg['android']['package'] == 'com.edusyncra.staff'      # installs beside the student app


def test_staff_app_asks_for_its_own_updates(app, client):
    r = client.get('/app-updates/manifest?app=staff', headers=H)
    staff = os.path.join(app.root_path, 'app_updates', 'staff', '1', 'current.json')
    if not os.path.isfile(staff):
        assert r.status_code == 204           # never handed the student app's code
    else:
        assert _parts(r)['manifest']['id'] == json.load(open(staff))['id']
    assert client.get('/app-updates/manifest?app=other', headers=H).status_code == 204
