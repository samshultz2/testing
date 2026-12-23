"""Public "Get the app" page and the Android app download (APK).

Students always download from the school's own site (/app/edusyncra.apk):

1. A copy in static/downloads/ (put there by hand or by a build) is served as is.
2. Otherwise the APK named by MOBILE_APP_APK_URL (MOBILE_STAFF_APP_APK_URL for
   the staff app) is fetched once by the server, kept in APP_DOWNLOADS_DIR
   (outside git) and served from there. The address names the version, so a new
   APK is fetched once when the setting changes. Opening the Get-the-app page
   starts the fetch in the background, so the first student doesn't wait.
3. Only if that fetch fails is the student sent to the address itself.

A Google Play link shows once MOBILE_APP_PLAY_URL is configured.
"""
import hashlib
import os
import threading
import zlib
from urllib.parse import quote

from flask import Blueprint, abort, current_app, redirect, render_template, request, send_file, session, url_for

mobile_app_bp = Blueprint('mobile_app', __name__)

APK_NAME = 'edusyncra.apk'
STAFF_APK_NAME = 'edusyncra-staff.apk'      # the staff and admin app (mobile-staff/)
# Smaller builds next to the full one (which installs on every phone):
# arm64 for modern 64-bit phones, armv7 for older and low-cost 32-bit phones.
VARIANTS = ('arm64', 'armv7')


def _variant_name(name, variant):
    return name if not variant else name[:-4] + '-' + variant + '.apk'


def _apk_path(name=APK_NAME):
    return os.path.join(current_app.root_path, 'static', 'downloads', name)


def _hosted(staff=False, variant=''):
    """(url, size in MB) of the APK hosted elsewhere, or ('', 0). A smaller
    build sits next to the full one with -arm64 / -armv7 before ".apk", and is
    only offered when listed in MOBILE_(STAFF_)APP_APK_VARIANTS."""
    cfg = current_app.config
    pre = 'MOBILE_STAFF_APP_APK_' if staff else 'MOBILE_APP_APK_'
    url = (cfg.get(pre + 'URL') or '').strip()
    if not url.startswith('https://') or not url.endswith('.apk'):
        return '', 0
    sizes = {}
    for part in str(cfg.get(pre + 'MB') or '').split(','):
        k, _, v = part.strip().rpartition(':')
        try:
            sizes[k] = round(float(v), 1)
        except ValueError:
            pass
    if variant:
        listed = [x.strip() for x in str(cfg.get(pre + 'VARIANTS') or '').split(',')]
        if variant not in listed:
            return '', 0
        url = url[:-4] + '-' + variant + '.apk'
    return url, sizes.get(variant, 0)


MAX_APK = 200 * 1048576
_fetching = {}                 # url -> Event set when its fetch ends
_fetch_lock = threading.Lock()


def _kept_path(url):
    """Where the server keeps its copy of the APK at ``url``."""
    d = current_app.config.get('APP_DOWNLOADS_DIR') or os.path.join(current_app.root_path, 'uploads', 'app_downloads')
    return os.path.join(d, hashlib.sha256(url.encode()).hexdigest()[:20] + '.apk')


def _download(url, dest):
    """Fetch the APK into ``dest`` (written to a temporary name, then moved into
    place, so a half-finished copy is never served). True when it is there."""
    import requests
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = '%s.%d.%d.part' % (dest, os.getpid(), threading.get_ident())
    try:
        with requests.get(url, stream=True, timeout=(10, 120)) as r:
            if r.status_code != 200:
                return False
            want = int(r.headers.get('Content-Length') or 0)
            n = 0
            with open(tmp, 'wb') as f:
                for chunk in r.iter_content(1 << 20):
                    n += len(chunk)
                    if n > MAX_APK:
                        return False
                    f.write(chunk)
        # A connection that drops part-way can end without an error: never keep
        # a cut-off copy, or every phone is refused with "package appears to be invalid".
        if want and n != want:
            current_app.logger.warning('App download from %s stopped at %d of %d bytes', url, n, want)
            return False
        if not _whole_apk(tmp):
            return False
        os.replace(tmp, dest)
        return True
    except Exception:
        current_app.logger.warning('Could not fetch the app download from %s', url, exc_info=True)
        return False
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def _whole_apk(path):
    """True when ``path`` is a complete zip (an APK): it starts as one and its
    closing directory is there, which a cut-off file lacks."""
    import zipfile
    try:
        with open(path, 'rb') as f:
            if f.read(4) != b'PK\x03\x04':
                return False
        return zipfile.is_zipfile(path)
    except OSError:
        return False


def _ensure_kept(url, wait=True, wait_secs=150):
    """The local copy of ``url``, fetching it if needed ('' if not there).
    With wait=False the fetch runs in the background and '' comes back now.
    A download that arrives while a fetch is already running waits for it
    (up to ``wait_secs``) rather than being sent elsewhere."""
    dest = _kept_path(url)
    if os.path.isfile(dest):
        if _whole_apk(dest):
            return dest
        try:                             # a broken copy from before: fetch it again
            os.remove(dest)
        except OSError:
            pass
    with _fetch_lock:
        done = _fetching.get(url)
        busy = done is not None
        if not busy:
            done = _fetching[url] = threading.Event()
    if busy:
        if wait:
            done.wait(wait_secs)
            return dest if os.path.isfile(dest) else ''
        return ''
    app = current_app._get_current_object()

    def run():
        with app.app_context():
            try:
                _download(url, dest)
            finally:
                with _fetch_lock:
                    _fetching.pop(url, None)
                done.set()
    if not wait:
        threading.Thread(target=run, daemon=True).start()
        return ''
    run()
    return dest if os.path.isfile(dest) else ''


def app_info(staff=False, variant=''):
    path = _apk_path(_variant_name(STAFF_APK_NAME if staff else APK_NAME, variant))
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    version = current_app.config.get('MOBILE_STAFF_APP_LATEST' if staff else 'MOBILE_APP_LATEST', '') or '1.0.0'
    url, mb = ('', 0) if size else _hosted(staff, variant)
    if url and os.path.isfile(_kept_path(url)):
        mb = round(os.path.getsize(_kept_path(url)) / 1048576, 1)
    info = {'has_apk': bool(size or url), 'size_mb': round(size / 1048576, 1) if size else mb,
            'play_url': '' if staff else current_app.config.get('MOBILE_APP_PLAY_URL', ''),
            'version': version, 'hosted_url': url, 'variant': variant,
            # changes whenever a new APK is put in place, so no phone gets a stale copy
            'stamp': int(os.path.getmtime(path)) if size else (zlib.crc32(url.encode()) if url else 0)}
    if not variant:
        info['variants'] = {}
        for v in VARIANTS:
            vi = app_info(staff, v)
            if vi['has_apk']:
                ep = 'mobile_app.download_staff_variant' if staff else 'mobile_app.download_variant'
                info['variants'][v] = {'size_mb': vi['size_mb'], 'href': url_for(ep, variant=v, v=vi['stamp']),
                                       'hosted_url': vi['hosted_url']}
    return info


APP_NUDGE_RECENT_DAYS = 30     # a student who used the app this recently isn't nudged


def app_nudge():
    """{'href', 'size_mb'} when a signed-in student browsing the website on an
    Android phone should be invited to get the student app, else None: only
    when the school has the app, and not for students who used it lately.
    How often it shows is kept in the browser (templates/mobile_app/_nudge.html)."""
    from datetime import timedelta
    try:
        sid = session.get('cbt_student_id')
        ua = (request.headers.get('User-Agent') or '').lower()
        if not sid or 'android' not in ua:
            return None
        info = app_info()
        if not info['has_apk'] and not info.get('play_url'):
            return None
        from models import db, ApiToken, local_now
        recent = (db.session.query(ApiToken.id)
                  .filter(ApiToken.kind == 'student', ApiToken.student_id == int(sid),
                          ApiToken.revoked_at.is_(None),
                          ApiToken.last_used_at >= local_now() - timedelta(days=APP_NUDGE_RECENT_DAYS))
                  .first())
        if recent is not None:
            return None
        return {'href': url_for('mobile_app.get_app'), 'size_mb': info.get('size_mb') or 0}
    except Exception:
        return None


@mobile_app_bp.app_context_processor
def _nudge_ctx():
    return {'app_nudge': app_nudge}


def _warm(info):
    """Fetch the hosted APKs in the background so they are ready on the server."""
    for u in [info['hosted_url']] + [x['hosted_url'] for x in info.get('variants', {}).values()]:
        if u:
            _ensure_kept(u, wait=False)


def school_address():
    """(code, web address) students type into the app: the short code on the
    platform's own domain, else the school's full web address."""
    host = (request.host or '').split(':')[0].lower()
    base = (current_app.config.get('TENANT_BASE_DOMAIN') or '').lower().strip('.')
    if base and host.endswith('.' + base):
        sub = host[: -len(base) - 1]
        if sub and '.' not in sub and sub not in ('www', 'app'):
            return sub, request.host_url.rstrip('/')
    if base and host in (base, 'www.' + base):
        return '', ''                         # the platform's own site: no school here
    return '', request.host_url.rstrip('/')


def _portal_student_id():
    """The Student ID of a student signed in to the school's portal in this
    browser (so the app can fill it in), else ''."""
    sid = session.get('cbt_student_id')
    if not sid:
        return ''
    try:
        from models import db, Student
        st = db.session.get(Student, int(sid))
        return (st.student_id or '') if st is not None and st.is_active is not False else ''
    except Exception:
        return ''


def open_link(address, student_id=''):
    """edusyncra://school?u=<address>[&id=<Student ID>] — opens the installed
    app on this school's sign-in page. Never carries a password or token."""
    if not address:
        return ''
    link = 'edusyncra://school?u=' + quote(address, safe='')
    return link + ('&id=' + quote(student_id, safe='') if student_id else '')


@mobile_app_bp.route('/app')
def get_app():
    from utils.school import school_profile
    try:
        school = school_profile()
    except Exception:
        school = {}
    code, address = school_address()
    page_url = url_for('mobile_app.get_app', _external=True)
    try:
        from utils.hr import qr_svg_data_uri
        qr = qr_svg_data_uri(page_url)
    except Exception:
        qr = ''
    info = app_info()
    _warm(info)                                         # ready before anyone taps Download
    return render_template('mobile_app/get_app.html', info=info, school=school, code=code,
                           address=address, page_url=page_url, qr=qr,
                           open_link=open_link(address, _portal_student_id()),
                           android=('android' in (request.headers.get('User-Agent') or '').lower()))


@mobile_app_bp.route('/app/staff')
def get_staff_app():
    from utils.school import school_profile
    try:
        school = school_profile()
    except Exception:
        school = {}
    code, address = school_address()
    page_url = url_for('mobile_app.get_staff_app', _external=True)
    try:
        from utils.hr import qr_svg_data_uri
        qr = qr_svg_data_uri(page_url)
    except Exception:
        qr = ''
    info = app_info(staff=True)
    _warm(info)
    return render_template('mobile_app/get_staff_app.html', info=info, school=school,
                           code=code, address=address, page_url=page_url, qr=qr)


@mobile_app_bp.route('/app/edusyncra.apk')
def download_apk():
    return _send_apk(APK_NAME, 'EduSyncra-%s.apk', app_info())


@mobile_app_bp.route('/app/edusyncra-staff.apk')
def download_staff_apk():
    return _send_apk(STAFF_APK_NAME, 'EduSyncra-Staff-%s.apk', app_info(staff=True))


@mobile_app_bp.route('/app/edusyncra-<any(arm64, armv7):variant>.apk')
def download_variant(variant):
    return _send_apk(_variant_name(APK_NAME, variant), 'EduSyncra-%s-' + variant + '.apk', app_info(variant=variant))


@mobile_app_bp.route('/app/edusyncra-staff-<any(arm64, armv7):variant>.apk')
def download_staff_variant(variant):
    return _send_apk(_variant_name(STAFF_APK_NAME, variant), 'EduSyncra-Staff-%s-' + variant + '.apk',
                     app_info(staff=True, variant=variant))


def _send_apk(name, download_name, info):
    path = _apk_path(name)
    if not os.path.isfile(path) or not info['has_apk']:
        if not info.get('hosted_url'):
            abort(404)
        path = _ensure_kept(info['hosted_url'])
        if not path:                     # couldn't fetch it just now: send them to the address
            resp = redirect(info['hosted_url'], 302)
            resp.headers['Cache-Control'] = 'no-cache'
            return resp
    resp = send_file(path, mimetype='application/vnd.android.package-archive', as_attachment=True,
                     download_name=download_name % info['version'], max_age=0, conditional=True)
    resp.headers['Cache-Control'] = 'no-cache'          # always check for a newer app
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    return resp
