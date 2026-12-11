"""Public "Get the app" page and the Android app download (APK).

The APK is built by mobile/scripts/build-android.sh into static/downloads/.
A Google Play link shows once MOBILE_APP_PLAY_URL is configured.
"""
import os
from urllib.parse import quote

from flask import Blueprint, abort, current_app, render_template, request, send_file, session, url_for

mobile_app_bp = Blueprint('mobile_app', __name__)

APK_NAME = 'edusyncra.apk'


def _apk_path():
    return os.path.join(current_app.root_path, 'static', 'downloads', APK_NAME)


def app_info():
    path = _apk_path()
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    return {'has_apk': bool(size), 'size_mb': round(size / 1048576, 1) if size else 0,
            'play_url': current_app.config.get('MOBILE_APP_PLAY_URL', ''),
            'version': current_app.config.get('MOBILE_APP_LATEST', '') or '1.0.0',
            # changes whenever a new APK is put in place, so no phone gets a stale copy
            'stamp': int(os.path.getmtime(path)) if size else 0}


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


@mobile_app_bp.route('/app/edusyncra.apk')
def download_apk():
    path = _apk_path()
    if not os.path.isfile(path):
        abort(404)
    info = app_info()
    resp = send_file(path, mimetype='application/vnd.android.package-archive', as_attachment=True,
                     download_name='EduSyncra-%s.apk' % info['version'], max_age=0, conditional=True)
    resp.headers['Cache-Control'] = 'no-cache'          # always check for a newer app
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    return resp
