"""Which phones and browsers each student signs in from, for staff.

A browser gets a random id in a long-lived cookie when a student signs in
on the website; a phone with the app is known by a hash of its notification
id. Neither is a password or sign-in token. Used to show:
  * a student's devices, and "signed in on a new device";
  * devices several students sign in from (a shared phone, or someone
    signing in for a friend)."""
from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta

COOKIE = 'edu_sdev'
SHARED_DAYS = 30
_ready = False


def ensure_table():
    global _ready
    if _ready:
        return
    from models import db, StudentDevice
    StudentDevice.__table__.create(db.engine, checkfirst=True)
    _ready = True


def web_key(cookie_value):
    v = (cookie_value or '').strip()
    return v if 16 <= len(v) <= 64 and v.isalnum() else secrets.token_hex(16)


def app_key(push_token):
    return 'app' + hashlib.sha256((push_token or '').encode()).hexdigest()[:40] if push_token else None


def record(student_id, key, source, label, login=True):
    """Remember the device; True if it is new for this student and they
    signed in from another device before. Commits."""
    from models import db, StudentDevice as D, local_now
    if not student_id or not key:
        return False
    try:
        ensure_table()
        now = local_now()
        row = D.query.filter_by(student_id=student_id, device_key=key).first()
        new = row is None
        if new:
            had = D.query.filter_by(student_id=student_id).count() > 0
            row = D(student_id=student_id, device_key=key, source=source, first_seen=now, logins=0)
            db.session.add(row)
        row.last_seen = now
        row.label = (label or row.label or '')[:100]
        if login:
            row.logins = (row.logins or 0) + 1
        db.session.commit()
        return new and had
    except Exception:
        db.session.rollback()
        return False


def for_student(student_id):
    from models import StudentDevice as D
    try:
        ensure_table()
        rows = D.query.filter_by(student_id=student_id).order_by(D.last_seen.desc()).all()
    except Exception:
        return []
    shared = shared_with(student_id)
    return [{'label': r.label or ('Phone app' if r.source == 'app' else 'Browser'), 'source': r.source,
             'first': r.first_seen, 'last': r.last_seen, 'logins': r.logins or 0,
             'others': shared.get(r.device_key, [])} for r in rows]


def shared_with(student_id):
    """{device key: [other students' names]} for this student's devices that
    other students also signed in from in the last SHARED_DAYS days."""
    from models import db, StudentDevice as D, local_now
    since = local_now() - timedelta(days=SHARED_DAYS)
    keys = [k for (k,) in db.session.query(D.device_key).filter(D.student_id == student_id).all()]
    if not keys:
        return {}
    out = {}
    rows = (db.session.query(D.device_key, D.student_id)
            .filter(D.device_key.in_(keys), D.student_id != student_id, D.last_seen >= since).all())
    names = _names({sid for _k, sid in rows})
    for k, sid in rows:
        out.setdefault(k, []).append(names.get(sid, 'another student'))
    return out


def _names(ids):
    from models import Student
    return {s.id: s.full_name for s in Student.query.filter(Student.id.in_(list(ids) or [-1])).all()}


def shared_devices(student_ids=None):
    """Devices more than one student signed in from lately, most students first:
    [{label, source, last, students: [(id, name)]}]."""
    from models import db, StudentDevice as D, local_now
    try:
        ensure_table()
    except Exception:
        return []
    since = local_now() - timedelta(days=SHARED_DAYS)
    q = (db.session.query(D.device_key).filter(D.last_seen >= since).group_by(D.device_key)
         .having(db.func.count(db.func.distinct(D.student_id)) > 1))
    keys = [k for (k,) in q.all()]
    if not keys:
        return []
    groups = {}
    rows = (db.session.query(D.device_key, D.student_id, D.label, D.source, D.last_seen)
            .filter(D.device_key.in_(keys), D.last_seen >= since).all())
    names = _names({r[1] for r in rows})
    for k, sid, label, source, last in rows:
        g = groups.setdefault(k, {'label': label, 'source': source, 'last': last, 'students': []})
        g['students'].append((sid, names.get(sid, 'Student')))
        if last and (g['last'] is None or last > g['last']):
            g['last'] = last
    out = list(groups.values())
    if student_ids is not None:
        ids = set(student_ids)
        out = [g for g in out if any(s for s, _n in g['students'] if s in ids)]
    out.sort(key=lambda g: (-len(g['students']), g['label'] or ''))
    return out


def new_device_ids(days=7):
    """Students who signed in on a new device (not their first) in the last days."""
    from models import db, StudentDevice as D, local_now
    try:
        ensure_table()
    except Exception:
        return set()
    since = local_now() - timedelta(days=days)
    q = (db.session.query(D.student_id).group_by(D.student_id)
         .having(db.func.count(D.id) > 1).having(db.func.max(D.first_seen) >= since))
    return {sid for (sid,) in q.all()}
