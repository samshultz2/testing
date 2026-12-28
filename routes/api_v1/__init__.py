"""JSON API for the EduSyncra mobile app — ``/api/v1``.

Rules every endpoint here follows:

* Authenticated ONLY by ``Authorization: Bearer <token>`` (see
  ``models.models_api.ApiToken``). The website session cookie is never read,
  which is why the whole prefix is exempt from the site's CSRF check.
* The same school rules as the website: results stay scratch-card gated, only
  published terms are shown, inactive students cannot sign in.
* Errors are JSON: ``{"error": "...", "code": "..."}``.
"""
import hashlib
import secrets
from datetime import timedelta
from functools import wraps

from flask import Blueprint, g, jsonify, request

api_v1_bp = Blueprint('api_v1', __name__, url_prefix='/api/v1')

API_VERSION = 1
IDLE_DAYS = None            # no limit: a phone stays signed in until signed out, the password changes,
                            # the student leaves, or staff sign it out (None = never idle out)
_TOUCH_EVERY = timedelta(minutes=5)
TOKEN_PREFIX = 'esa_'


def api_error(message, status=400, code=None):
    resp = jsonify(error=message, code=code or str(status))
    resp.status_code = status
    return resp


def hash_token(raw):
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def pw_mark(student):
    h = getattr(student, 'portal_password_hash', None) or ''
    return hashlib.sha256(('pw|' + h).encode('utf-8')).hexdigest()[:16]


def issue_token(student, device='', platform='', app_version=''):
    """Create a token for ``student``; returns the raw token (shown once)."""
    from models import db, ApiToken
    raw = TOKEN_PREFIX + secrets.token_urlsafe(32)
    db.session.add(ApiToken(kind='student', student_id=student.id, token_hash=hash_token(raw),
                            pw_mark=pw_mark(student), device=(device or '')[:120],
                            platform=(platform or '')[:20], app_version=(app_version or '')[:20]))
    db.session.commit()
    return raw


def _bearer():
    h = request.headers.get('Authorization') or ''
    if h[:7].lower() == 'bearer ':
        return h[7:].strip()
    return ''


def resolve_token(raw):
    """The live ApiToken for ``raw`` or None (revoked, idle, password changed,
    student gone/inactive)."""
    from models import db, ApiToken
    from utils import timeutil
    if not raw or not raw.startswith(TOKEN_PREFIX) or len(raw) > 200:
        return None
    from utils.test_student import everywhere, allow
    tok = everywhere(ApiToken.query.filter_by(token_hash=hash_token(raw))).first()
    if tok is None or tok.revoked_at is not None or (tok.kind or 'student') != 'student':
        return None
    allow(tok.student_id)                 # the test student's own requests see it
    now = timeutil.now()
    if IDLE_DAYS and tok.last_used_at and now - tok.last_used_at > timedelta(days=IDLE_DAYS):
        return None
    st = tok.student
    if st is None or not st.is_active or tok.pw_mark != pw_mark(st):
        return None
    if not tok.last_used_at or now - tok.last_used_at > _TOUCH_EVERY:
        tok.last_used_at = now
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
    return tok


def student_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        tok = resolve_token(_bearer())
        if tok is None:
            return api_error('Please sign in again.', 401, 'auth')
        g.api_token = tok
        g.api_student = tok.student
        from utils.student_presence import touch_app
        touch_app(tok.student_id, tok)
        return f(*args, **kwargs)
    return wrapper


def body():
    """The JSON body as a dict (never None)."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _not_changed(resp):
    """"Nothing changed" replies. A data read answered in full carries a
    fingerprint of what it sent (ETag). When the app asks again quoting the
    fingerprint of the copy it already has, and the page it would get is the
    same, it gets a short 304 with no body and keeps its copy. The page is
    built afresh every time, so the copy the app keeps is never out of date;
    only the download is saved. The phone still stores nothing by itself
    (no-store): the apps keep their copies in their own encrypted store."""
    if request.method != 'GET' or resp.status_code != 200 or resp.direct_passthrough \
            or resp.mimetype != 'application/json':
        return
    try:
        resp.add_etag()
        resp.make_conditional(request)
    except Exception:
        pass


@api_v1_bp.after_request
def _api_headers(resp):
    # Personal data: never cache on a shared device or proxy (phone-sized
    # question pictures are public files and may be cached).
    if request.endpoint != 'api_v1.phone_pic':
        resp.headers['Cache-Control'] = 'no-store'
    resp.headers['X-API-Version'] = str(API_VERSION)
    _not_changed(resp)
    # Any origin may call: the API takes no cookies (Bearer token only), so a
    # page can only act for a student whose token it already holds.
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Headers'] = 'Authorization, Content-Type, X-App-Version, X-Requested-With, X-View-Branch, X-Study-Variants, If-None-Match'
    resp.headers['Access-Control-Expose-Headers'] = 'ETag'
    resp.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    resp.headers['Access-Control-Max-Age'] = '600'
    return resp


from routes.api_v1 import auth, student, exams, study, study_more, staff, staff_offline, staff_offline_scores, staff_offline_clock, staff_offline_library, staff_offline_students, staff_offline_results, staff_calls, study_offline, updates, pics, app_errors, challenges  # noqa: E402,F401  (registers routes)
