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


def _apk_path(name=APK_NAME):
    return os.path.join(current_app.root_path, 'static', 'downloads', name)


def _hosted(staff=False):
    """(url, size in MB) of the APK hosted elsewhere, or ('', 0)."""
    cfg = current_app.config
    url = (cfg.get('MOBILE_STAFF_APP_APK_URL' if staff else 'MOBILE_APP_APK_URL') or '').strip()
    if not url.startswith('https://'):
        return '', 0
    try:
        mb = round(float(cfg.get('MOBILE_STAFF_APP_APK_MB' if staff else 'MOBILE_APP_APK_MB') or 0), 1)
    except (TypeError, ValueError):
        mb = 0
    return url, mb


MAX_APK = 200 * 1048576
_fetching = set()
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
            n = 0
            with open(tmp, 'wb') as f:
                for chunk in r.iter_content(1 << 20):
                    n += len(chunk)
                    if n > MAX_APK:
                        return False
                    f.write(chunk)
        with open(tmp, 'rb') as f:
            if f.read(4) != b'PK\x03\x04':          # an APK is a zip file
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


def _ensure_kept(url, wait=True):
    """The local copy of ``url``, fetching it if needed ('' if not there).
    With wait=False the fetch runs in the background and '' comes back now."""
    dest = _kept_path(url)
    if os.path.isfile(dest):
        return dest
    with _fetch_lock:
        busy = url in _fetching
        if not busy:
            _fetching.add(url)
    if busy:
        return ''
    app = current_app._get_current_object()

    def run():
        with app.app_context():
            try:
                _download(url, dest)
            finally:
                with _fetch_lock:
                    _fetching.discard(url)
    if not wait:
        threading.Thread(target=run, daemon=True).start()
        return ''
    run()
    return dest if os.path.isfile(dest) else ''


def app_info(staff=False):
    path = _apk_path(STAFF_APK_NAME if staff else APK_NAME)
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    version = current_app.config.get('MOBILE_STAFF_APP_LATEST' if staff else 'MOBILE_APP_LATEST', '') or '1.0.0'
    url, mb = ('', 0) if size else _hosted(staff)
    if url and os.path.isfile(_kept_path(url)):
        mb = round(os.path.getsize(_kept_path(url)) / 1048576, 1)
    return {'has_apk': bool(size or url), 'size_mb': round(size / 1048576, 1) if size else mb,
            'play_url': '' if staff else current_app.config.get('MOBILE_APP_PLAY_URL', ''),
            'version': version, 'hosted_url': url,
            # changes whenever a new APK is put in place, so no phone gets a stale copy
            'stamp': int(os.path.getmtime(path)) if size else (zlib.crc32(url.encode()) if url else 0)}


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
    if info['hosted_url']:
        _ensure_kept(info['hosted_url'], wait=False)       # ready before anyone taps Download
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
    if info['hosted_url']:
        _ensure_kept(info['hosted_url'], wait=False)
    return render_template('mobile_app/get_staff_app.html', info=info, school=school,
                           code=code, address=address, page_url=page_url, qr=qr)


@mobile_app_bp.route('/app/edusyncra.apk')
def download_apk():
    return _send_apk(APK_NAME, 'EduSyncra-%s.apk', app_info())


@mobile_app_bp.route('/app/edusyncra-staff.apk')
def download_staff_apk():
    return _send_apk(STAFF_APK_NAME, 'EduSyncra-Staff-%s.apk', app_info(staff=True))


def _send_apk(name, download_name, info):
    path = _apk_path(name)
    if not os.path.isfile(path):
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
