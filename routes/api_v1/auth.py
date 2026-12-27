"""School lookup and student sign-in for the mobile app."""
from flask import current_app, g, jsonify, request

from routes.api_v1 import (api_v1_bp, api_error, body, issue_token, student_required)


def school_payload():
    from utils.school import school_profile
    from utils.tenant_runtime import current_tenant
    p = school_profile()
    t = current_tenant()
    logo = p.get('logo_url') or ''
    if logo and logo.startswith('/'):
        logo = request.host_url.rstrip('/') + logo
    cfg = current_app.config
    return {
        'name': p.get('name') or (t.name if t is not None else '') or 'School',
        'code': t.subdomain if t is not None else '',
        'motto': p.get('motto') or '',
        'address': p.get('address') or '',
        'phone': p.get('phone') or '',
        'email': p.get('email') or '',
        'logo_url': logo,
        'base_url': request.host_url.rstrip('/'),
        'api_version': 1,
        'app': {
            'latest': cfg.get('MOBILE_APP_LATEST', ''),
            'min_supported': cfg.get('MOBILE_APP_MIN', ''),
            'runtime': cfg.get('MOBILE_APP_RUNTIME', ''),
            'download_url': request.host_url.rstrip('/') + '/app',
        },
        'staff_app': {
            'latest': cfg.get('MOBILE_STAFF_APP_LATEST', ''),
            'runtime': cfg.get('MOBILE_STAFF_APP_RUNTIME', ''),
            'download_url': request.host_url.rstrip('/') + '/app/staff',
        },
    }


def _has_photo(st):
    from models import db, StudentPhoto
    try:
        return db.session.query(StudentPhoto.id).filter_by(student_id=st.id).first() is not None
    except Exception:
        return False


def student_payload(st):
    from utils.helpers import get_active_term
    from models import StudentEnrollment, ClassArmAssignment
    cls = ''
    try:
        term = get_active_term()
        if term:
            enr = (StudentEnrollment.query
                   .join(ClassArmAssignment,
                         StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                   .filter(StudentEnrollment.student_id == st.id,
                           StudentEnrollment.is_active.is_(True),
                           ClassArmAssignment.term_id == term.id).first())
            if enr:
                cls = enr.class_arm_assignment.display_name
    except Exception:
        cls = ''
    return {
        'id': st.id,
        'student_id': st.student_id,
        'first_name': st.first_name,
        'surname': st.surname,
        'name': st.full_name,
        'gender': st.gender,
        'class': cls,
        'stream': st.stream or '',
        'has_photo': _has_photo(st),
        'is_test': bool(st.is_test),      # the school's test student (the app shows a banner)
    }


@api_v1_bp.route('/ping')
def ping():
    return jsonify(ok=True, api_version=1)


@api_v1_bp.route('/school')
def school():
    """Who this address belongs to. The app calls this right after the user
    types a school code / web address, before showing the sign-in form."""
    from utils.tenant_runtime import current_tenant
    if current_app.config.get('MULTI_TENANT') and current_tenant() is None:
        return api_error('No school at this address.', 404, 'no_school')
    return jsonify(school=school_payload())


@api_v1_bp.route('/schools')
def find_schools():
    """Find a school by name or code (platform host). Only active schools; at
    most 8 matches and at least 3 characters, so it cannot list everyone."""
    q = (request.args.get('q') or '').strip().lower()
    if len(q) < 3:
        return jsonify(schools=[])
    cfg = current_app.config
    if not cfg.get('MULTI_TENANT'):
        return jsonify(schools=[])
    from utils import tenancy
    base = cfg.get('TENANT_BASE_DOMAIN', '')
    scheme = 'https' if cfg.get('PREFERRED_URL_SCHEME', 'https') == 'https' else 'http'
    out = []
    try:
        rows = tenancy.list_tenants()
    except Exception:
        rows = []
    for t in rows:
        if t.status != 'active' or not t.database_url:
            continue
        if q == t.subdomain or q in (t.name or '').lower() or t.subdomain.startswith(q):
            out.append({'name': t.name, 'code': t.subdomain,
                        'base_url': f'{scheme}://{t.subdomain}.{base}' if base else ''})
        if len(out) >= 8:
            break
    return jsonify(schools=out)


@api_v1_bp.route('/auth/login', methods=['POST'])
def login():
    from utils.security import login_limiter
    from models import Student
    data = body()
    student_id = str(data.get('student_id') or '').strip()
    password = str(data.get('password') or '')
    if not student_id or not password:
        return api_error('Enter your Student ID and password.', 400, 'missing')
    # Same counters as the website's student sign-in, so the app is no way
    # around its brute-force guard.
    rkey = f"cbt_login:{request.remote_addr or 'unknown'}"
    akey = f"cbt_login_acct:{student_id.lower()}"
    if (login_limiter.is_rate_limited(rkey, max_attempts=50, window_minutes=15)
            or login_limiter.is_rate_limited(akey, max_attempts=10, window_minutes=15)):
        wait = login_limiter.get_remaining_time(akey, 15) // 60 + 1
        return api_error(f'Too many attempts. Try again in about {wait} minute(s).', 429, 'locked')
    from utils.test_student import everywhere
    st = everywhere(Student.query.filter_by(student_id=student_id, is_active=True)).first()   # the test student can sign in
    if st is None or not st.check_portal_password(password):
        login_limiter.record_attempt(rkey)
        login_limiter.record_attempt(akey)
        if st is not None:                # a real account: staff can see wrong-password attempts
            try:
                from routes.cbt import _record_login_event
                _record_login_event(st, event='app_login_failed')
            except Exception:
                pass
        return api_error('Invalid Student ID or password.', 401, 'bad_login')
    login_limiter.clear_attempts(akey)
    if st.is_test:
        from utils.test_student import ensure_enrolled, allow
        allow(st.id)
        ensure_enrolled(st)               # its class, this term
    raw = issue_token(st, device=str(data.get('device') or ''),
                      platform=str(data.get('platform') or ''),
                      app_version=str(data.get('app_version') or ''))
    try:
        from routes.cbt import _record_login_event
        _record_login_event(st, event='app_login')
    except Exception:
        pass
    return jsonify(token=raw, student=student_payload(st), school=school_payload())


@api_v1_bp.route('/auth/logout', methods=['POST'])
@student_required
def logout():
    from models import db
    from utils import timeutil
    g.api_token.revoked_at = timeutil.now()
    g.api_token.push_token = None          # no more school news to this phone
    db.session.commit()
    from utils.student_presence import clear
    clear(g.api_student.id)
    return jsonify(ok=True)


@api_v1_bp.route('/me')
@student_required
def me():
    if g.api_student.is_test:
        from utils.test_student import ensure_enrolled
        ensure_enrolled(g.api_student)
    return jsonify(student=student_payload(g.api_student), school=school_payload())


@api_v1_bp.route('/me/photo')
@student_required
def my_photo():
    """The student's passport photo (shown on the app's home screen)."""
    from flask import Response
    from models import StudentPhoto
    ph = StudentPhoto.query.filter_by(student_id=g.api_student.id).first()
    if ph is None or not ph.data:
        return api_error('No photo.', 404, 'none')
    resp = Response(ph.data, mimetype=ph.mime or 'image/jpeg')
    return resp
