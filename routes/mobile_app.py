"""Public "Get the app" page and the Android app download (APK).

The APK is built by mobile/scripts/build-android.sh into static/downloads/.
A Google Play link shows once MOBILE_APP_PLAY_URL is configured.
"""
import os

from flask import Blueprint, abort, current_app, render_template, send_file

mobile_app_bp = Blueprint('mobile_app', __name__)

APK_NAME = 'edusyncra.apk'


def _apk_path():
    return os.path.join(current_app.root_path, 'static', 'downloads', APK_NAME)


def app_info():
    path = _apk_path()
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    return {'has_apk': bool(size), 'size_mb': round(size / 1048576, 1) if size else 0,
            'play_url': current_app.config.get('MOBILE_APP_PLAY_URL', ''),
            'version': current_app.config.get('MOBILE_APP_LATEST', '') or '1.0.0'}


@mobile_app_bp.route('/app')
def get_app():
    from utils.school import school_profile
    try:
        school = school_profile()
    except Exception:
        school = {}
    return render_template('mobile_app/get_app.html', info=app_info(), school=school)


@mobile_app_bp.route('/app/edusyncra.apk')
def download_apk():
    path = _apk_path()
    if not os.path.isfile(path):
        abort(404)
    return send_file(path, mimetype='application/vnd.android.package-archive',
                     as_attachment=True, download_name=APK_NAME, max_age=3600)
