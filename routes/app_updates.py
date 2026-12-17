"""Over-the-air updates for the mobile app (the Expo Updates protocol, v1).

The installed app asks GET /app-updates/manifest on every launch, sending its
runtime version (``Expo-Runtime-Version``) and the update it is running
(``Expo-Current-Update-Id``). When a newer update exists for that runtime the
reply is a multipart manifest naming the JavaScript bundle and assets, which
the app downloads in the background and runs from its next launch. Otherwise
the reply is 204 (nothing new).

Updates are published by ``mobile/scripts/publish-update.sh`` (``mobile-staff/…`` for
the staff app, which asks with ?app=staff) into ``app_updates/<app>/<runtime>/`` (committed with the code, so a normal deploy puts
them live). A change to the app's native side (new permission, new Expo SDK)
needs a new APK and a new runtime version; phones on the old runtime simply
see no updates and are told to install the new APK.

No school is involved: every school's app uses the platform address, and the
same files serve all of them.
"""
import json
import os
import re
import uuid

from flask import Blueprint, Response, abort, current_app, request, send_from_directory

app_updates_bp = Blueprint('app_updates', __name__)

_SAFE = re.compile(r'^[A-Za-z0-9._-]{1,64}$')


APPS = ('student', 'staff')


def updates_root():
    return os.path.join(current_app.root_path, 'app_updates')


def _app():
    """Which app is asking: ?app=staff, else the student app."""
    a = (request.args.get('app') or 'student').lower()
    return a if a in APPS else None


def current_update(app, runtime, platform='android'):
    """The published update record for this app and runtime, or None."""
    if app not in APPS or not runtime or not _SAFE.match(runtime) or platform != 'android':
        return None
    path = os.path.join(updates_root(), app, runtime, 'current.json')
    try:
        with open(path, encoding='utf-8') as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    try:
        uuid.UUID(str(rec.get('id')))
    except ValueError:
        return None
    if rec.get('runtimeVersion') != runtime or not rec.get('launchAsset'):
        return None
    return rec


def _asset_url(app, runtime, uid, path):
    base = request.host_url.rstrip('/')
    if request.headers.get('X-Forwarded-Proto') == 'https' or request.is_secure:
        base = 'https://' + base.split('://', 1)[-1]
    return '%s/app-updates/assets/%s/%s/%s/%s' % (base, app, runtime, uid, path)


def _manifest(app, rec):
    rt, uid = rec['runtimeVersion'], rec['id']

    def one(a, launch=False):
        out = {'hash': a['hash'], 'key': a['key'], 'contentType': a['contentType'],
               'url': _asset_url(app, rt, uid, a['path'])}
        if not launch:
            out['fileExtension'] = a['fileExtension']
        return out

    return {
        'id': uid,
        'createdAt': rec['createdAt'],
        'runtimeVersion': rt,
        'launchAsset': one(rec['launchAsset'], launch=True),
        'assets': [one(a) for a in rec.get('assets') or []],
        'metadata': {},
        'extra': rec.get('extra') or {},
    }


def _headers(resp):
    resp.headers['expo-protocol-version'] = '1'
    resp.headers['expo-sfv-version'] = '0'
    resp.headers['Cache-Control'] = 'private, max-age=0'
    return resp


@app_updates_bp.route('/app-updates/manifest')
def manifest():
    platform = (request.headers.get('expo-platform') or request.args.get('platform') or '').lower()
    runtime = request.headers.get('expo-runtime-version') or request.args.get('runtime-version') or ''
    if platform not in ('android', 'ios'):
        return _headers(Response('Unsupported platform', status=400, mimetype='text/plain'))
    app = _app()
    rec = current_update(app, runtime, platform) if app else None
    current = (request.headers.get('expo-current-update-id') or '').lower()
    if rec is None or current == rec['id'].lower():
        return _headers(Response(status=204))        # nothing new for this phone
    body = json.dumps(_manifest(app, rec), separators=(',', ':'))
    ext = json.dumps({'assetRequestHeaders': {}})
    boundary = 'edusyncra-' + uuid.uuid4().hex
    parts = []
    for name, data in (('manifest', body), ('extensions', ext)):
        parts.append('--%s\r\nContent-Type: application/json; charset=utf-8\r\n'
                     'Content-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (boundary, name, data))
    payload = ''.join(parts) + '--%s--\r\n' % boundary
    resp = Response(payload.encode('utf-8'), mimetype='multipart/mixed')
    resp.headers['Content-Type'] = 'multipart/mixed; boundary=%s' % boundary
    return _headers(resp)


@app_updates_bp.route('/app-updates/assets/<app>/<runtime>/<uid>/<path:path>')
def asset(app, runtime, uid, path):
    if app not in APPS or not _SAFE.match(runtime) or not _SAFE.match(uid):
        abort(404)
    rec = current_update(app, runtime)
    # Serve only files the current update lists (never anything else on disk).
    known = {}
    if rec is not None and rec['id'] == uid:
        for a in [rec['launchAsset']] + list(rec.get('assets') or []):
            known[a['path']] = a['contentType']
    if path not in known:
        abort(404)
    resp = send_from_directory(os.path.join(updates_root(), app, runtime, uid), path,
                               mimetype=known[path], max_age=31536000)
    resp.headers['Cache-Control'] = 'public, max-age=31536000, immutable'
    return resp
