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
                        week=week.get(r['id'], 0),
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
                                         CBTLoginEvent.event == 'login')
              .order_by(CBTLoginEvent.id.desc()).limit(200).all()):
        dev = ' · '.join(x for x in (e.device_model or e.device_type, e.browser, e.os) if x)
        ev.append({'at': e.created_at, 'kind': 'login', 'icon': 'fa-right-to-bracket', 'title': 'Logged in',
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
