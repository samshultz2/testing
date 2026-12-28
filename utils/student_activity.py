"""Staff view of student portal activity: who's online now, last login,
recent work, and one student's timeline (logins, CBT tests, Mock JAMB
sittings, study sessions, practice papers, flashcards).

Reads only: the presence row (utils.student_presence), the login log
(CBTLoginEvent) and the students' own records."""
from __future__ import annotations

from datetime import timedelta

STUDY_GAP_MINUTES = 30          # answers further apart than this start a new study session
_MODE_LABEL = {'practice': 'practice', 'quiz': 'timed quiz', 'daily': 'Daily mix', 'work': 'study work',
               'offline': 'offline set', 'drill': 'speed drill', 'theory': 'theory',
               'review': 'weekend review'}


def ago(dt, now=None):
    """'just now' / '5 min ago' / '3 h ago' / 'yesterday' / '12 Nov'."""
    from models import local_now
    if not dt:
        return 'Never'
    now = now or local_now()
    s = (now - dt).total_seconds()
    if s < 60:
        return 'Just now'
    if s < 3600:
        return '%d min ago' % (s // 60)
    if s < 86400 and dt.date() == now.date():
        return '%d h ago' % (s // 3600)
    if (now.date() - dt.date()).days == 1:
        return 'Yesterday ' + dt.strftime('%H:%M')
    if (now.date() - dt.date()).days < 7:
        return dt.strftime('%a %H:%M')
    return dt.strftime('%d %b %Y') if dt.year != now.year else dt.strftime('%d %b')


def _last_logins(ids):
    """{student_id: (time, device)} of each student's latest portal login."""
    from models import db, CBTLoginEvent as E
    if not ids:
        return {}
    sub = (db.session.query(E.student_id, db.func.max(E.id).label('mid'))
           .filter(E.event == 'login', E.student_id.in_(ids)).group_by(E.student_id).subquery())
    rows = (db.session.query(E.student_id, E.created_at, E.device_model, E.device_type, E.browser)
            .join(sub, E.id == sub.c.mid).all())
    return {sid: (at, ' · '.join(x for x in (model or dtype, br) if x)) for sid, at, model, dtype, br in rows}


def roster(class_id=None, arm_id=None, q='', show='all'):
    """Students (with names and class) and their portal activity."""
    from models import db, StudentPresence, StudyAnswer, local_now
    from routes.cbt import _password_directory, _active_term
    from utils.student_presence import online_cut
    now = local_now()
    rows = _password_directory(_active_term())
    if class_id:
        rows = [r for r in rows if r['class_id'] == class_id]
    if arm_id:
        rows = [r for r in rows if r['arm_id'] == arm_id]
    if q:
        ql = q.lower().strip()
        rows = [r for r in rows if ql in r['name'].lower() or ql in (r['student_id'] or '').lower()]
    ids = [r['id'] for r in rows]
    pres = {p.student_id: p for p in StudentPresence.query.filter(StudentPresence.student_id.in_(ids or [-1])).all()}
    logins = _last_logins(ids)
    monday = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    week = dict(db.session.query(StudyAnswer.student_id, db.func.count(StudyAnswer.id))
                .filter(StudyAnswer.student_id.in_(ids or [-1]), StudyAnswer.created_at >= monday)
                .group_by(StudyAnswer.student_id).all())
    cut = online_cut()
    idle_cut = now - timedelta(minutes=IDLE_MINUTES)
    today_mins = minutes_by_student(ids, now.replace(hour=0, minute=0, second=0, microsecond=0))
    failed = failed_logins(ids, 7, now)
    from utils import student_devices as sdev
    newdev = sdev.new_device_ids(7)
    out = []
    for r in rows:
        p = pres.get(r['id'])
        online = bool(p and p.last_seen and p.last_seen >= cut and p.area != 'out')
        login_at, login_dev = logins.get(r['id'], (None, ''))
        seen = p.last_seen if p else None
        out.append(dict(r, online=online, activity=(p.activity if p else '') or '', area=(p.area if p else '') or '',
                        since=(p.since if p else None), last_seen=seen, last_seen_ago=ago(seen, now),
                        last_login=login_at, last_login_ago=ago(login_at, now), login_device=login_dev,
                        device=(p.device if p else '') or login_dev, ip=(p.ip if p else '') or '',
                        week=week.get(r['id'], 0), today_minutes=today_mins.get(r['id'], 0),
                        idle=bool(online and p.last_seen < idle_cut), failed=failed.get(r['id'], 0),
                        new_device=r['id'] in newdev,
                        idle_days=((now - (seen or login_at)).days if (seen or login_at) else None)))
    if show == 'online':
        out = [r for r in out if r['online']]
    elif show == 'inactive':
        out = [r for r in out if r['idle_days'] is None or r['idle_days'] >= 7]
    out.sort(key=lambda r: (not r['online'], -(r['last_seen'] or r['last_login'] or now.replace(year=1970)).timestamp()))
    counts = {'online': sum(1 for r in out if r['online'])} if show != 'online' else {'online': len(out)}
    return out, counts


def summary(ids_rows):
    from models import local_now
    now = local_now()
    today = sum(1 for r in ids_rows if r['last_seen'] and r['last_seen'].date() == now.date())
    never = sum(1 for r in ids_rows if not r['last_login'] and not r['last_seen'])
    idle = sum(1 for r in ids_rows if r['idle_days'] is not None and r['idle_days'] >= 7)
    return {'online': sum(1 for r in ids_rows if r['online']), 'today': today, 'never': never, 'idle': idle,
            'total': len(ids_rows)}


def week_usage(rows, now=None):
    """This week (since Monday) for the students in ``rows`` (from roster):
    how many used the app, the website, studied past questions, the study
    minutes, and the same per class. Reads the app sign-ins (last use of each
    app token), the website login log and the study answers."""
    from models import db, local_now, ApiToken, CBTLoginEvent as E, StudyAnswer as A
    now = now or local_now()
    monday = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    ids = [r['id'] for r in rows] or [-1]
    app_ids = {i for (i,) in db.session.query(ApiToken.student_id).filter(
        ApiToken.kind == 'student', ApiToken.student_id.in_(ids), ApiToken.last_used_at >= monday).distinct()}
    web_ids = {i for (i,) in db.session.query(E.student_id).filter(
        E.event == 'login', E.student_id.in_(ids), E.created_at >= monday).distinct()}
    for r in rows:                       # on the website now or earlier this week (not via the app)
        if r.get('last_seen') and r['last_seen'] >= monday and not (r.get('device') or '').startswith('EduSyncra app'):
            web_ids.add(r['id'])
    secs = dict(db.session.query(A.student_id, db.func.coalesce(db.func.sum(A.seconds), 0))
                .filter(A.student_id.in_(ids), A.created_at >= monday).group_by(A.student_id).all())
    studied = {r['id'] for r in rows if r.get('week')}
    classes = {}
    for r in rows:
        c = classes.setdefault(r.get('where') or 'Not in a class',
                               {'name': r.get('where') or 'Not in a class', 'total': 0, 'app': 0, 'web': 0,
                                'studied': 0, 'minutes': 0})
        c['total'] += 1
        c['app'] += r['id'] in app_ids
        c['web'] += r['id'] in web_ids
        c['studied'] += r['id'] in studied
        c['minutes'] += int(secs.get(r['id'], 0) or 0)
    for c in classes.values():
        c['minutes'] = round(c['minutes'] / 60)
        c['pct'] = round(100 * c['studied'] / c['total']) if c['total'] else 0
    return {'since': monday, 'app': len(app_ids), 'web': len(web_ids), 'studied': len(studied),
            'not_studied': len(rows) - len(studied), 'total': len(rows),
            'minutes': round(sum(int(v or 0) for v in secs.values()) / 60),
            'classes': sorted(classes.values(), key=lambda c: (c['pct'], c['name']))}


def timeline(student, days=30, now=None):
    """Newest-first events for one student over the last ``days`` days."""
    from models import (db, local_now, CBTLoginEvent, CBTAttempt, CBTExam, MockJAMBAttempt, MockJAMBExam,
                        StudyAnswer, StudyPaper, StudyDaily, StudyCard, Subject)
    now = now or local_now()
    since = now - timedelta(days=days)
    ev = []
    for e in (CBTLoginEvent.query.filter(CBTLoginEvent.student_id == student.id, CBTLoginEvent.created_at >= since,
                                         CBTLoginEvent.event.in_(tuple(_EVENT)))
              .order_by(CBTLoginEvent.id.desc()).limit(300).all()):
        icon, title, kind = _EVENT[e.event]
        dev = ' · '.join(x for x in (e.device_model or e.device_type, e.browser, e.os) if x)
        ev.append({'at': e.created_at, 'kind': kind, 'icon': icon, 'title': title,
                   'detail': dev, 'ip': e.ip_address or ''})
    for a, title in (db.session.query(CBTAttempt, CBTExam.title).join(CBTExam, CBTExam.id == CBTAttempt.exam_id)
                     .filter(CBTAttempt.student_id == student.id, CBTAttempt.started_at >= since).all()):
        ev.append({'at': a.started_at, 'kind': 'cbt', 'icon': 'fa-laptop-code', 'title': 'Started CBT: ' + (title or ''),
                   'detail': ''})
        if a.submitted_at:
            ev.append({'at': a.submitted_at, 'kind': 'cbt', 'icon': 'fa-circle-check',
                       'title': ('Submitted' if a.status == 'Submitted' else a.status or 'Submitted') + ' CBT: ' + (title or ''),
                       'detail': 'Score %s / %s' % (('%g' % a.score) if a.score is not None else '—',
                                                     ('%g' % a.total) if a.total else '—')})
    for a in (MockJAMBAttempt.query.filter(MockJAMBAttempt.student_id == student.id, MockJAMBAttempt.started_at >= since)
              .all()):
        exam = db.session.get(MockJAMBExam, a.mock_exam_id)
        name = exam.display_name if exam else 'Mock JAMB'
        ev.append({'at': a.started_at, 'kind': 'mock', 'icon': 'fa-file-pen', 'title': 'Started ' + name, 'detail': ''})
        if a.submitted_at:
            ev.append({'at': a.submitted_at, 'kind': 'mock', 'icon': 'fa-flag-checkered', 'title': 'Submitted ' + name,
                       'detail': 'Score %s / 400' % (a.total_score if a.total_score is not None else '—')})
    # study answers grouped into sessions
    names = {s.id: s.name for s in Subject.query.all()}
    rows = (db.session.query(StudyAnswer.created_at, StudyAnswer.subject_id, StudyAnswer.mode, StudyAnswer.is_correct,
                             StudyAnswer.seconds)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= since)
            .order_by(StudyAnswer.created_at).all())
    cur = None
    sessions = []
    for at, sid, mode, ok, secs in rows:
        key = (sid, mode)
        if cur and cur['key'] == key and (at - cur['end']).total_seconds() <= STUDY_GAP_MINUTES * 60:
            cur['n'] += 1
            cur['ok'] += 1 if ok else 0
            cur['end'] = at
            if secs:
                cur['secs'].append(secs)
        else:
            cur = {'key': key, 'start': at, 'end': at, 'n': 1, 'ok': 1 if ok else 0, 'secs': [secs] if secs else []}
            sessions.append(cur)
    for s in sessions:
        sid, mode = s['key']
        mins = max(1, round((s['end'] - s['start']).total_seconds() / 60))
        bits = ['%d question%s' % (s['n'], '' if s['n'] == 1 else 's'), '%d right' % s['ok']]
        if s['secs']:
            bits.append('about %ds each' % round(sum(s['secs']) / len(s['secs'])))
        bits.append('%d min' % mins)
        ev.append({'at': s['end'], 'kind': 'study', 'icon': 'fa-book-open-reader',
                   'title': 'Studied %s (%s)' % (names.get(sid, 'a subject'), _MODE_LABEL.get(mode or '', mode or 'practice')),
                   'detail': ' · '.join(bits)})
    for p in StudyPaper.query.filter(StudyPaper.student_id == student.id, StudyPaper.started_at >= since).all():
        if p.submitted_at:
            n = len([x for x in (p.subject_ids or '').split(',') if x])
            ev.append({'at': p.submitted_at, 'kind': 'study', 'icon': 'fa-file-lines', 'title': 'Practice paper (self-study)',
                       'detail': 'Score %s / %d' % (p.total_score if p.total_score is not None else '—', 100 * n)})
        else:
            ev.append({'at': p.started_at, 'kind': 'study', 'icon': 'fa-file-lines', 'title': 'Started a practice paper',
                       'detail': 'Not finished'})
    for d in StudyDaily.query.filter(StudyDaily.student_id == student.id, StudyDaily.completed_at.isnot(None),
                                     StudyDaily.completed_at >= since).all():
        ev.append({'at': d.completed_at, 'kind': 'study', 'icon': 'fa-calendar-day', 'title': 'Finished the Daily mix',
                   'detail': '%s of %s right' % (d.correct or 0, d.total or 0)})
    cards = {}
    for (at,) in (db.session.query(StudyCard.last_at).filter(StudyCard.student_id == student.id,
                                                              StudyCard.last_at >= since).all()):
        day = at.date()
        c = cards.setdefault(day, [0, at])
        c[0] += 1
        c[1] = max(c[1], at)
    for day, (n, last) in cards.items():
        ev.append({'at': last, 'kind': 'study', 'icon': 'fa-layer-group', 'title': 'Flashcards',
                   'detail': '%d card%s reviewed' % (n, '' if n == 1 else 's')})
    ev = [e for e in ev if e['at']]
    ev.sort(key=lambda e: e['at'], reverse=True)
    return ev[:300]


# --------------------------------------------------------------------------
# Activity history (utils.student_presence.log): time spent, busy hours,
# daily active students, sign-in problems.

IDLE_MINUTES = 3          # online but no taps or clicks for this long: "idle"
_EVENT = {'login': ('fa-right-to-bracket', 'Logged in on the website', 'login'),
          'app_login': ('fa-mobile-screen', 'Signed in on the app', 'login'),
          'login_failed': ('fa-triangle-exclamation', 'Wrong password on the website', 'warn'),
          'app_login_failed': ('fa-triangle-exclamation', 'Wrong password on the app', 'warn'),
          'new_device': ('fa-mobile-retro', 'Signed in on a new device', 'warn'),
          'auto_login': ('fa-right-to-bracket', 'Came back (kept signed in on the website)', 'login'),
          'signed_out_all': ('fa-power-off', 'Signed out of every device by staff', 'warn')}


def _log_rows(student_ids, since):
    from models import db, StudentActivityLog as L
    try:
        from utils.student_presence import _ensure_log
        _ensure_log()
        q = db.session.query(L.student_id, L.started_at, L.ended_at, L.area, L.activity, L.source).filter(
            L.started_at >= since)
        if student_ids is not None:
            q = q.filter(L.student_id.in_(list(student_ids) or [-1]))
        return q.order_by(L.started_at).all()
    except Exception:
        db.session.rollback()
        return []


def _mins(start, end):
    """A stretch's minutes: at least one (a single page view still counts)."""
    return max(1.0, ((end or start) - start).total_seconds() / 60.0)


def minutes_by_student(student_ids, since):
    out = {}
    for sid, start, end, *_x in _log_rows(student_ids, since):
        out[sid] = out.get(sid, 0) + _mins(start, end)
    return {k: round(v) for k, v in out.items()}


def time_spent(student_id, days=30, now=None):
    """One student: minutes per day (oldest first), per area, the top
    activities, and the totals for today and the period."""
    from models import local_now
    now = now or local_now()
    start_day = (now - timedelta(days=days - 1)).date()
    since = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
    per_day = {start_day + timedelta(days=i): 0.0 for i in range(days)}
    areas, acts, sources = {}, {}, {}
    for _sid, start, end, area, act, src in _log_rows([student_id], since):
        m = _mins(start, end)
        d = start.date()
        if d in per_day:
            per_day[d] += m
        a = {'study': 'Studying', 'cbt': 'CBT tests', 'mock': 'Mock JAMB', 'app': 'App'}.get(area or '', 'Other pages')
        areas[a] = areas.get(a, 0) + m
        k = (act or '').replace('App: ', '')
        acts[k] = acts.get(k, 0) + m
        sources[src or 'web'] = sources.get(src or 'web', 0) + m
    total = sum(per_day.values())
    top = sorted(acts.items(), key=lambda kv: -kv[1])[:8]
    peak = max(per_day.values()) if per_day else 0
    return {'days': [{'day': d, 'minutes': round(v), 'pct': round(100 * v / peak) if peak else 0}
                     for d, v in sorted(per_day.items())],
            'today': round(per_day.get(now.date(), 0)), 'total': round(total),
            'average': round(total / len([v for v in per_day.values() if v >= 1])) if any(v >= 1 for v in per_day.values()) else 0,   # per day they used it
            'areas': sorted(((k, round(v)) for k, v in areas.items()), key=lambda kv: -kv[1]),
            'top': [(k, round(v)) for k, v in top],
            'app': round(sources.get('app', 0)), 'web': round(sources.get('web', 0))}


def _sql_parts():
    """(weekday Monday=0, hour, minutes of a stretch, at least one) as SQL
    for this database, so the sums run there and not over every row here."""
    from models import db, StudentActivityLog as L
    end = db.func.coalesce(L.ended_at, L.started_at)
    if db.session.get_bind().dialect.name == 'postgresql':
        wd = db.cast(db.func.extract('isodow', L.started_at), db.Integer) - 1
        hr = db.cast(db.func.extract('hour', L.started_at), db.Integer)
        mins = db.func.extract('epoch', end - L.started_at) / 60.0
    else:
        wd = (db.cast(db.func.strftime('%w', L.started_at), db.Integer) + 6) % 7
        hr = db.cast(db.func.strftime('%H', L.started_at), db.Integer)
        mins = (db.func.julianday(end) - db.func.julianday(L.started_at)) * 1440.0
    return wd, hr, db.case((mins > 1, mins), else_=1.0)


def busy_hours(student_ids, days=30, now=None):
    """7 x 24 minutes on the portal (Monday first), for the busy-hours grid."""
    from models import db, local_now, StudentActivityLog as L
    now = now or local_now()
    grid = [[0.0] * 24 for _ in range(7)]
    try:
        from utils.student_presence import _ensure_log
        _ensure_log()
        wd, hr, mins = _sql_parts()
        q = db.session.query(wd, hr, db.func.sum(mins)).filter(L.started_at >= now - timedelta(days=days))
        if student_ids is not None:
            q = q.filter(L.student_id.in_(list(student_ids) or [-1]))
        for d, h, m in q.group_by(wd, hr).all():
            if d is not None and h is not None and 0 <= int(d) < 7 and 0 <= int(h) < 24:
                grid[int(d)][int(h)] += float(m or 0)
    except Exception:
        db.session.rollback()
    peak = max(max(r) for r in grid) or 1
    cells = [[{'m': round(v), 'lvl': (0 if v <= 0 else min(4, 1 + int(4 * v / peak - 1e-9)))} for v in r] for r in grid]
    best = max(((d, h) for d in range(7) for h in range(24)), key=lambda dh: grid[dh[0]][dh[1]])
    return {'cells': cells, 'any': any(v for r in grid for v in r),
            'busiest': ('%s %02d:00' % (('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')[best[0]], best[1]))
            if grid[best[0]][best[1]] else ''}


def daily_active(student_ids, days=30, now=None):
    """Students active each day (activity history, website logins, app use), oldest first."""
    from datetime import date as _date
    from models import db, local_now, CBTLoginEvent as E, StudentActivityLog as L
    now = now or local_now()
    since = (now - timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    ids = None if student_ids is None else (list(student_ids) or [-1])
    # one row per student per day (not one per stretch): the database does the grouping
    q1 = db.session.query(db.func.date(L.started_at).label('d'), L.student_id.label('s')).filter(L.started_at >= since)
    q2 = db.session.query(db.func.date(E.created_at).label('d'), E.student_id.label('s')).filter(
        E.created_at >= since, E.event.in_(('login', 'app_login')), E.student_id.isnot(None))
    if ids is not None:
        q1 = q1.filter(L.student_id.in_(ids))
        q2 = q2.filter(E.student_id.in_(ids))
    from datetime import datetime as _dt
    from utils.student_presence import _ensure_log
    _ensure_log()
    both = q1.union(q2).subquery()
    seen = {}
    for d, n in db.session.query(both.c.d, db.func.count(db.distinct(both.c.s))).group_by(both.c.d).all():
        if isinstance(d, str):                 # SQLite gives the day as text
            d = _date.fromisoformat(d[:10])
        elif isinstance(d, _dt):
            d = d.date()
        seen[d] = int(n or 0)
    out = []
    for i in range(days):
        d = since.date() + timedelta(days=i)
        out.append({'day': d, 'n': seen.get(d, 0)})
    peak = max((x['n'] for x in out), default=0) or 1
    for x in out:
        x['pct'] = round(100 * x['n'] / peak)
    half = days // 2
    a = sum(x['n'] for x in out[:half]) / max(1, half)
    b = sum(x['n'] for x in out[half:]) / max(1, days - half)
    return {'days': out, 'peak': peak, 'change': round(b - a, 1), 'avg': round(sum(x['n'] for x in out) / days, 1)}


def failed_logins(student_ids, days=7, now=None):
    """{student_id: wrong-password attempts in the last days}."""
    from models import db, local_now, CBTLoginEvent as E
    now = now or local_now()
    q = (db.session.query(E.student_id, db.func.count(E.id))
         .filter(E.created_at >= now - timedelta(days=days), E.event.in_(('login_failed', 'app_login_failed'))))
    if student_ids is not None:
        q = q.filter(E.student_id.in_(list(student_ids) or [-1]))
    return dict(q.group_by(E.student_id).all())


def in_tests_now(rows):
    """Students on a CBT test or a Mock JAMB right now (from roster rows)."""
    return [r for r in rows if r['online'] and r['area'] in ('cbt', 'mock')]
