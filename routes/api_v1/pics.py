"""Phone-sized question pictures (see utils.phone_pics). Public like the
original files under /static/uploads, and cached by phones for a week."""
from flask import abort, current_app, send_file

from routes.api_v1 import api_v1_bp


@api_v1_bp.route('/pic/<path:rel>')
def phone_pic(rel):
    from utils.phone_pics import phone_copy
    try:
        got = phone_copy(current_app, rel)
    except Exception:
        current_app.logger.exception('phone picture failed: %s', rel)
        got = None
    if not got:
        abort(404)
    path, mimetype = got
    resp = send_file(path, mimetype=mimetype, max_age=7 * 86400, conditional=True)
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    return resp
