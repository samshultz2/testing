"""Public "Get the app" page and the Android app download (APK).

The APK is built by mobile/scripts/build-android.sh into static/downloads/.
A copy there is served directly; without one, the download goes to
MOBILE_APP_APK_URL (MOBILE_STAFF_APP_APK_URL for the staff app), so the APK can
be hosted outside git. A Google Play link shows once MOBILE_APP_PLAY_URL is
configured.
"""
import os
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


def app_info(staff=False):
    path = _apk_path(STAFF_APK_NAME if staff else APK_NAME)
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    version = current_app.config.get('MOBILE_STAFF_APP_LATEST' if staff else 'MOBILE_APP_LATEST', '') or '1.0.0'
    url, mb = ('', 0) if size else _hosted(staff)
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
    return render_template('mobile_app/get_app.html', info=app_info(), school=school, code=code,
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
    return render_template('mobile_app/get_staff_app.html', info=app_info(staff=True), school=school,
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
        if info.get('hosted_url'):
            resp = redirect(info['hosted_url'], 302)
            resp.headers['Cache-Control'] = 'no-cache'
            return resp
        abort(404)
    resp = send_file(path, mimetype='application/vnd.android.package-archive', as_attachment=True,
                     download_name=download_name % info['version'], max_age=0, conditional=True)
    resp.headers['Cache-Control'] = 'no-cache'          # always check for a newer app
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    return resp
