"""Store problems the apps report (see models.models_app_errors)."""
import hashlib
import re
import threading
import time

_EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
_TOKEN = re.compile(r'(?i)(bearer\s+|token[=:]\s*|authorization[=:]\s*)[\w.\-~+/=]{8,}')
_LONGHEX = re.compile(r'\b[0-9a-f]{24,}\b', re.I)
_DIGITS = re.compile(r'(?<![\w.])\+?\d[\d\s-]{6,}\d(?![\w.])')
_QUERY = re.compile(r'(https?://[^\s?#"\']+)\?[^\s"\']*')
_STAMP = re.compile(r'\b\d+(?:\.\d+)?\b')

_hits = {}
_hits_lock = threading.Lock()
PER_HOUR = 60                       # reports a phone (IP) may send in an hour


def scrub(text, limit):
    """Text with emails, phone-like numbers, tokens and link query strings removed."""
    t = str(text or '')[:limit * 2]
    t = _TOKEN.sub(r'\1[hidden]', t)
    t = _EMAIL.sub('[email]', t)
    t = _QUERY.sub(r'\1?[…]', t)
    t = _LONGHEX.sub('[id]', t)
    t = _DIGITS.sub('[number]', t)
    return t[:limit]


def allowed(ip):
    now = time.time()
    with _hits_lock:
        if len(_hits) > 5000:
            _hits.clear()
        h = [x for x in _hits.get(ip, []) if now - x < 3600]
        if len(h) >= PER_HOUR:
            _hits[ip] = h
            return False
        h.append(now)
        _hits[ip] = h
        return True


def ensure_table():
    from models import db, AppErrorReport
    try:
        AppErrorReport.__table__.create(bind=db.engine, checkfirst=True)
    except Exception:
        db.session.rollback()


def _clip(v, n):
    return str(v or '').strip()[:n] or None


def record(data):
    """Save one report (a dict from the app). Returns the row, or None."""
    from models import db, local_now, AppErrorReport
    if not isinstance(data, dict) or not str(data.get('message') or '').strip():
        return None
    app = 'staff' if data.get('app') == 'staff' else 'student'
    message = scrub(data.get('message'), 500)
    stack = scrub(data.get('stack') or '', 4000)
    screen = _clip(re.sub(r'[^\w .-]', '', str(data.get('screen') or '')), 60)
    version = _clip(data.get('app_version'), 20)
    top = next((ln.strip() for ln in stack.splitlines() if ln.strip() and not ln.strip().startswith('Error')), '')
    fp = hashlib.sha1('|'.join([app, version or '', _STAMP.sub('#', message), _STAMP.sub('#', top)[:200]])
                      .encode()).hexdigest()
    ensure_table()
    now = local_now()
    try:
        row = AppErrorReport.query.filter_by(fingerprint=fp).first()
        device = _clip(scrub(data.get('device'), 80), 80)
        if row is None:
            row = AppErrorReport(fingerprint=fp, app=app, message=message, stack=stack or None, screen=screen,
                                 kind='crash' if data.get('fatal') else 'error', app_version=version,
                                 update_id=_clip(data.get('update_id'), 12), platform=_clip(data.get('platform'), 20),
                                 os_version=_clip(data.get('os_version'), 20), device=device, count=1,
                                 phones=device or '', first_at=now, last_at=now)
            db.session.add(row)
        else:
            row.count = (row.count or 0) + 1
            row.last_at = now
            row.resolved_at = None                       # it came back
            if data.get('fatal'):
                row.kind = 'crash'
            seen = [p for p in (row.phones or '').split(', ') if p]
            if device and device not in seen and len(seen) < 20:
                row.phones = ', '.join(seen + [device])
        db.session.commit()
        return row
    except Exception:
        db.session.rollback()
        return None


def recent(show='open', app=None, limit=200):
    from models import AppErrorReport
    ensure_table()
    q = AppErrorReport.query
    if show == 'open':
        q = q.filter(AppErrorReport.resolved_at.is_(None))
    elif show == 'fixed':
        q = q.filter(AppErrorReport.resolved_at.isnot(None))
    if app in ('student', 'staff'):
        q = q.filter(AppErrorReport.app == app)
    return q.order_by(AppErrorReport.last_at.desc()).limit(limit).all()
