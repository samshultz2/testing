"""'Keep me signed in on this device' for the student portal website.

Ticked at sign-in, the browser gets a long-lived cookie holding a random
sign-in key (only its hash is stored, as an ApiToken of kind 'web'). When
the student comes back with no session, the key signs them in again. It
stops working when:
  * the student signs out on that browser;
  * their portal password changes;
  * they leave the school or are deactivated;
  * staff press "Sign out of every device";
  * it goes unused for KEEP_DAYS (each visit renews it)."""
from __future__ import annotations

import secrets
from datetime import timedelta

COOKIE = 'edu_srem'
PREFIX = 'esw_'
KEEP_DAYS = 365
_RENEW_EVERY = timedelta(days=1)


def issue(resp, student):
    """Remember this browser for the student (sets the cookie)."""
    from flask import request
    from models import db, ApiToken
    from routes.api_v1 import hash_token, pw_mark
    from utils.useragent import parse_user_agent
    raw = PREFIX + secrets.token_urlsafe(32)
    info = parse_user_agent(request.headers.get('User-Agent') or '')
    label = ' · '.join(x for x in (info.get('model') or info.get('device_type'), info.get('browser')) if x)
    db.session.add(ApiToken(kind='web', student_id=student.id, token_hash=hash_token(raw), pw_mark=pw_mark(student),
                            device=('Website · ' + (label or 'browser'))[:120], platform='web'))
    db.session.commit()
    _set(resp, raw)
    return resp


def _set(resp, raw):
    from flask import request
    resp.set_cookie(COOKIE, raw, max_age=KEEP_DAYS * 86400, httponly=True, samesite='Lax', secure=request.is_secure)


def _lookup(raw):
    from models import ApiToken
    from routes.api_v1 import hash_token, pw_mark
    from utils import timeutil
    if not raw or not raw.startswith(PREFIX) or len(raw) > 200:
        return None
    from utils.test_student import everywhere
    tok = everywhere(ApiToken.query.filter_by(token_hash=hash_token(raw), kind='web')).first()
    if tok is None or tok.revoked_at is not None:
        return None
    if tok.last_used_at and timeutil.now() - tok.last_used_at > timedelta(days=KEEP_DAYS):
        return None
    st = tok.student
    if st is None or not st.is_active or tok.pw_mark != pw_mark(st):
        return None
    return tok


def restore():
    """Before a portal request: no session but a valid cookie -> signed in again."""
    from flask import request, session, g
    from models import db
    from utils import timeutil
    if session.get('cbt_student_id'):
        return
    raw = request.cookies.get(COOKIE)
    if not raw:
        return
    try:
        tok = _lookup(raw)
        if tok is None:
            g._drop_remember = True
            return
        session.clear()
        session['cbt_student_id'] = tok.student_id
        from utils.csrf import rotate_csrf_token
        rotate_csrf_token()
        now = timeutil.now()
        if not tok.last_used_at or now - tok.last_used_at > _RENEW_EVERY:
            tok.last_used_at = now
            g._renew_remember = raw                 # push the cookie's expiry out again
        db.session.commit()
        try:
            from routes.cbt import _record_login_event
            _record_login_event(tok.student, event='auto_login')
        except Exception:
            db.session.rollback()
    except Exception:
        db.session.rollback()


def after(resp):
    """Renew or remove the cookie as restore() decided."""
    from flask import g
    raw = getattr(g, '_renew_remember', None)
    if raw:
        _set(resp, raw)
    elif getattr(g, '_drop_remember', False):
        resp.delete_cookie(COOKIE)
    return resp


def forget(resp):
    """Signing out on this browser: the key stops working and the cookie goes."""
    from flask import request
    from models import db
    from utils import timeutil
    raw = request.cookies.get(COOKIE)
    if raw:
        try:
            tok = _lookup(raw)
            if tok is not None:
                tok.revoked_at = timeutil.now()
                db.session.commit()
        except Exception:
            db.session.rollback()
    resp.delete_cookie(COOKIE)
    return resp


def sign_out_everywhere(student_id):
    """Staff: end every app sign-in and every kept website sign-in for a
    student (a lost phone). Returns how many were ended."""
    from models import db, ApiToken
    from utils import timeutil
    from utils.test_student import everywhere
    n = everywhere(ApiToken.query.filter(ApiToken.student_id == student_id, ApiToken.kind.in_(('student', 'web')),
                                         ApiToken.revoked_at.is_(None))).update(
        {ApiToken.revoked_at: timeutil.now(), ApiToken.push_token: None}, synchronize_session=False)
    db.session.commit()
    return n


def signed_in(student_id):
    """Live app and website sign-ins for the student page."""
    from models import ApiToken
    from utils.test_student import everywhere
    return (everywhere(ApiToken.query.filter(ApiToken.student_id == student_id,
                                             ApiToken.kind.in_(('student', 'web')),
                                             ApiToken.revoked_at.is_(None)))
            .order_by(ApiToken.last_used_at.desc()).all())
