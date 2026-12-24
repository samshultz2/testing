"""Publish an over-the-air app update from an `expo export` folder.

    python scripts/publish_app_update.py <export dir> [student|staff]

Run by mobile/scripts/publish-update.sh. Copies the Android bundle and assets
into app_updates/<app>/<runtime>/<update id>/, writes .../current.json
(served by routes/app_updates.py) and removes older updates for that runtime.
Publishing the same code twice gives the same update id (phones skip it).
"""
import base64
import datetime
import hashlib
import json
import mimetypes
import os
import shutil
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {'.hbc': 'application/javascript', '.js': 'application/javascript', '.ttf': 'font/ttf',
         '.otf': 'font/otf', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
         '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.json': 'application/json'}


def _hashes(path):
    data = open(path, 'rb').read()
    return (base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('='),
            hashlib.md5(data).hexdigest())


def main(src, app='student'):
    if app not in ('student', 'staff'):
        sys.exit('app must be student or staff')
    meta_raw = open(os.path.join(src, 'metadata.json'), 'rb').read()
    meta = json.loads(meta_raw)['fileMetadata']['android']
    cfg = json.load(open(os.path.join(src, 'expoconfig.json')))
    runtime = cfg.get('runtimeVersion')
    if not isinstance(runtime, str) or not runtime:
        sys.exit('runtimeVersion in mobile/app.json must be a plain string')
    # the app's settings count too (e.g. the push project id), not only the code
    cfg_raw = json.dumps(cfg, sort_keys=True).encode()
    uid = str(uuid.UUID(hashlib.sha256(meta_raw + runtime.encode() + cfg_raw).hexdigest()[:32]))

    rt_dir = os.path.join(ROOT, 'app_updates', app, runtime)
    current = os.path.join(rt_dir, 'current.json')
    try:
        if json.load(open(current))['id'] == uid:
            print('No change since the last update (%s); nothing published.' % uid)
            return
    except (OSError, ValueError, KeyError):
        pass

    out = os.path.join(rt_dir, uid)
    shutil.rmtree(out, ignore_errors=True)

    def add(rel, ext=None):
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(src, rel), dst)
        h, key = _hashes(dst)
        e = ext if ext is not None else os.path.splitext(rel)[1].lstrip('.')
        ctype = TYPES.get('.' + e.lower()) or mimetypes.guess_type('x.' + e)[0] or 'application/octet-stream'
        return {'path': rel, 'hash': h, 'key': key, 'contentType': ctype, 'fileExtension': '.' + e}

    launch = add(meta['bundle'])
    launch['contentType'] = 'application/javascript'
    assets = [add(a['path'], a['ext']) for a in meta.get('assets', [])]
    rec = {'id': uid, 'runtimeVersion': runtime,
           'createdAt': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
           'appVersion': cfg.get('version'), 'launchAsset': launch, 'assets': assets,
           'extra': {'expoClient': cfg}}
    tmp = current + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1)
    os.replace(tmp, current)
    for name in os.listdir(rt_dir):           # older updates for this runtime
        p = os.path.join(rt_dir, name)
        if name != uid and os.path.isdir(p):
            shutil.rmtree(p)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print('Published ' + app + ' app update %s for runtime %s (%d files, %.1f MB).'
          % (uid, runtime, 1 + len(assets), size / 1048576))


if __name__ == '__main__':
    main(sys.argv[1], *(sys.argv[2:3]))
