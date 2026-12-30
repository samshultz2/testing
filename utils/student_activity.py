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
    names = {sid: n for sid, n in db.session.query(Subject.id, Subject.name).all()}
    ev.extend(_study_events(student, since, names))
    from utils import study_paper as _sp
    for p in StudyPaper.query.filter(StudyPaper.student_id == student.id, StudyPaper.started_at >= since).all():
        _m = _sp.short_minutes(p)
        _name = ('1-hour practice paper' if _m == 60 else '%d-minute practice paper' % _m) if _m else 'Practice paper'
        if p.submitted_at:
            n = len([x for x in (p.subject_ids or '').split(',') if x])
            ev.append({'at': p.submitted_at, 'kind': 'study', 'icon': 'fa-file-lines', 'title': _name + ' (self-study)',
                       'detail': 'Score %s / %d' % (p.total_score if p.total_score is not None else '—', 100 * n)
                       + ''.join(' · %s %s' % (x.get('name', ''), x.get('score', '')) for x in _sp.scores_of(p))})
        else:
            ev.append({'at': p.started_at, 'kind': 'study', 'icon': 'fa-file-lines', 'title': 'Started a ' + _name.lower().replace('practice paper', 'practice paper'),
                       'detail': 'Not finished'})
    for d in StudyDaily.query.filter(StudyDaily.student_id == student.id, StudyDaily.completed_at.isnot(None),
                                     StudyDaily.completed_at >= since).all():
        ev.append({'at': d.completed_at, 'kind': 'study', 'icon': 'fa-calendar-day', 'title': 'Finished the Daily mix',
                   'detail': _score(d.correct or 0, d.total or 0)})
    ev.extend(_card_events(student, since, names))
    ev.extend(_screen_events(student, since))
    ev = [e for e in ev if e['at']]
    ev.sort(key=lambda e: e['at'], reverse=True)
    return ev[:300]


# Screens a student reads or looks at without answering anything, from the
# activity log ("App: Reading notes: Physics · Motion" for 12 minutes). Answers,
# papers, the Daily mix and flashcards have entries of their own above.
_SCREENS = (
    ('Reading notes: ', 'Read notes: ', 'fa-book-open', 0),
    ('Learning in steps: ', 'Learnt in steps: ', 'fa-stairs', 0),
    ('Formula and fact sheet: ', 'Looked at the formula and fact sheet: ', 'fa-table-list', 0),
    ('Reading the novel', 'Read the novel', 'fa-book', 0),
    ('Novel characters', 'Looked at the novel characters', 'fa-users', 0),
    ('Novel word list', 'Looked at the novel word list', 'fa-spell-check', 0),
    ('Repeated questions: ', 'Looked at repeated questions: ', 'fa-repeat', 0),
    ('Studying: ', 'Looked through the topics: ', 'fa-list', 2),   # the subject page: only a real look (2+ min)
)


def _screen_events(student, since):
    """Reading and looking: one entry per stretch on a reading screen (stretches
    of the same screen a few minutes apart are joined), with how long it was."""
    out, cur = [], None
    for _sid, start, end, _area, act, src in _log_rows([student.id], since):
        text = (act or '')
        app = text.startswith('App: ')
        text = text[5:] if app else text
        hit = next((x for x in _SCREENS if text.startswith(x[0])), None)
        if hit is None:
            cur = None
            continue
        end = end or start
        if cur and cur['act'] == text and (start - cur['end']).total_seconds() <= 10 * 60:
            cur['end'] = max(cur['end'], end)
            continue
        cur = {'act': text, 'hit': hit, 'start': start, 'end': end, 'app': app}
        out.append(cur)
    ev = []
    for c in out:
        prefix, title, icon, least = c['hit']
        mins = (c['end'] - c['start']).total_seconds() / 60.0
        if mins < least:
            continue
        rest = c['act'][len(prefix):] if prefix.endswith(': ') else ''
        took = 'under a minute' if mins < 1 else '%d min' % round(mins)
        ev.append({'at': c['end'], 'kind': 'study', 'icon': icon, 'title': title + rest,
                   'detail': took + (' · on the app' if c['app'] else ' · on the website')})
    return ev


def _score(right, asked):
    """'20 of 40 right (50%)'."""
    if not asked:
        return 'no answers'
    return '%d of %d right (%d%%)' % (right, asked, round(100 * right / asked))


def _topic_lines(per, limit=6, subject=None):
    """['Motion: 8 of 10 (80%)', ...] weakest first, from {topic: [right, asked]}."""
    rows = sorted(per.items(), key=lambda kv: (kv[1][0] / kv[1][1] if kv[1][1] else 0, -kv[1][1], kv[0].lower()))
    out = ['%s%s: %s' % (t, (' (%s)' % subject) if subject else '', _score(r, n).replace(' right', ''))
           for t, (r, n) in rows[:limit]]
    if len(rows) > limit:
        out.append('and %d more topic%s' % (len(rows) - limit, '' if len(rows) - limit == 1 else 's'))
    return out


def _finished_sets(student, rows):
    """For each answer row (oldest first), the id of the finished set it was part
    of, or None. A finished set (StudyRound) keeps its questions and is saved when
    it ends; an answer belongs to the first set ending after it (within 3 hours)
    that lists its question. Sets are stamped on the school's clock and answers on
    the server's, so the gap between the two clocks is taken off first."""
    import json as _json
    from datetime import datetime as _dt
    from models import StudyRound
    from utils.timeutil import now as _school_now
    if not rows:
        return []
    skew = _school_now() - _dt.now()
    sets = []
    for r in (StudyRound.query.filter(StudyRound.student_id == student.id,
                                      StudyRound.created_at >= rows[0][0] + skew - timedelta(minutes=5))
              .order_by(StudyRound.created_at).all()):
        try:
            ids = {int(x) for x in _json.loads(r.question_ids or '[]')}
        except (ValueError, TypeError):
            ids = set()
        if ids:
            sets.append((r.created_at - skew, r.id, ids))
    out = []
    for row in rows:
        at, qid, rid = row[0], row[5], None
        if qid is not None:
            for end, set_id, ids in sets:
                if end >= at - timedelta(seconds=5) and qid in ids:
                    if end - at <= timedelta(hours=3):
                        rid = set_id
                    break
        out.append(rid)
    return out


def _study_events(student, since, names):
    """Study answers grouped into sessions (one subject and mode, answers no
    more than STUDY_GAP_MINUTES apart), each with its topics and score, plus
    one "revised topics that were due" entry for each day the student revised
    topics on or after their revision date. One query for the window's answers
    (topics labelled as the student sees them) and the study area's own
    revision walk (read once per request)."""
    from sqlalchemy import func
    from models import db, StudyAnswer, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, NOT_CODED
    from utils import english_revision as er
    rows = (db.session.query(StudyAnswer.created_at, StudyAnswer.subject_id, StudyAnswer.mode, StudyAnswer.is_correct,
                             StudyAnswer.seconds, StudyAnswer.question_id, Q.syllabus_item_code, Q.topic, Q.subtopic,
                             Q.section, func.substr(Q.question_text, 1, 400))
            .outerjoin(Q, Q.id == StudyAnswer.question_id)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= since)
            .order_by(StudyAnswer.created_at).limit(8000).all())
    maps, coded = label_maps({r[1] for r in rows if r[1]})
    set_of = _finished_sets(student, rows)
    labels, cur, sessions, last_at, by_set = {}, None, [], {}, {}
    for (at, sid, mode, ok, secs, qid, code, topic, sub, sec, text), rid in zip(rows, set_of):
        if qid not in labels:
            try:
                t = (er.label(sid, code, topic, sub, sec, text or '', maps, coded) or '').strip()
            except Exception:
                t = (topic or '').strip()
            labels[qid] = '' if t == NOT_CODED else t
        t = labels[qid] or 'Other questions'
        key = (sid, mode)
        if rid is not None:                    # part of a finished set: that set is its own entry
            cur = None
            ss = by_set.get(rid)
            if ss is None:
                ss = by_set[rid] = {'key': key, 'start': at, 'end': at, 'ok': 0, 'n': 0, 'secs': [], 'topics': {}}
                sessions.append(ss)
            ss['end'] = at
        elif cur and cur['key'] == key and (at - cur['end']).total_seconds() <= STUDY_GAP_MINUTES * 60:
            cur['end'] = at
            ss = cur
        else:
            ss = cur = {'key': key, 'start': at, 'end': at, 'ok': 0, 'n': 0, 'secs': [], 'topics': {}}
            sessions.append(cur)
        ss['n'] += 1
        ss['ok'] += 1 if ok else 0
        if secs:
            ss['secs'].append(secs)
        tp = ss['topics'].setdefault(t, [0, 0])
        tp[0] += 1 if ok else 0
        tp[1] += 1
        d = at.date()
        last_at[d] = max(last_at.get(d, at), at)
    ev = []
    for s in sessions:
        sid, mode = s['key']
        topics = [t for t, _ in sorted(s['topics'].items(), key=lambda kv: -kv[1][1])]
        shown = ', '.join(topics[:2]) + (' and %d more' % (len(topics) - 2) if len(topics) > 2 else '')
        bits = [_score(s['ok'], s['n'])]
        if s['secs']:
            bits.append('about %ds a question' % round(sum(s['secs']) / len(s['secs'])))
        bits.append('%d min' % max(1, round((s['end'] - s['start']).total_seconds() / 60)))
        ev.append({'at': s['end'], 'kind': 'study', 'icon': 'fa-book-open-reader',
                   'title': 'Practised %s: %s (%s)' % (names.get(sid, 'a subject'), shown,
                                                      _MODE_LABEL.get(mode or '', mode or 'practice')),
                   'detail': ' · '.join(bits),
                   'lines': _topic_lines(s['topics']) if len(s['topics']) > 1 else []})
    ev.extend(_revision_events(student, since, last_at))
    return ev


def _revision_events(student, since, last_at):
    """Days the student answered questions on topics that were due for
    revision (the study area's own rule: on or after the topic's date)."""
    from datetime import datetime, time
    from utils import study_review as sr, study
    try:
        subs = {r['id']: r['name'] for r in sr._subject_rows(student)}
        tries = sr._tries(student, subs.keys())
        done = sr._studied(tries)
        exam = study.exam_date()
    except Exception:
        from models import db
        db.session.rollback()
        return []
    per = {}
    for sid, t, _qid, ok, d, _mode in tries:
        if (sid, t) in done:
            a = per.setdefault((sid, t), {}).setdefault(d, [0, 0])
            a[0] += 1 if ok else 0
            a[1] += 1
    first = since.date()
    by_day = {}
    for (sid, t), days in per.items():
        level, last = 0, None              # the same walk as study_review._level_walk, one pass
        for d, (r, n) in sorted(days.items()):
            if last is not None:
                if d >= sr._due_date(level, last, exam if exam and exam >= d else None) and d >= first:
                    by_day.setdefault(d, {})['%s (%s)' % (t, subs[sid])] = [r, n]
                pct = round(100 * r / n) if n else 0
                if pct < sr.BAD:
                    level = 0
                elif pct < sr.GOOD:
                    level = max(0, level - 1)
                elif d >= last + timedelta(days=sr.GAPS[level]):
                    level = min(level + 1, len(sr.GAPS) - 1)
            last = d
    ev = []
    for d, topics in by_day.items():
        right = sum(r for r, _n in topics.values())
        asked = sum(n for _r, n in topics.values())
        ev.append({'at': last_at.get(d) or datetime.combine(d, time(12, 0)), 'kind': 'study', 'icon': 'fa-rotate',
                   'title': 'Due for revision: revised %d topic%s' % (len(topics), '' if len(topics) == 1 else 's'),
                   'detail': _score(right, asked), 'lines': _topic_lines(topics, limit=8)})
    return ev


def _card_events(student, since, names):
    """Flashcard sessions with how many cards the student knew (from the
    review log), by topic; days before the log existed show cards reviewed."""
    from models import db, StudyCard, StudyCardReview
    try:
        rows = (db.session.query(StudyCardReview.created_at, StudyCardReview.knew, StudyCardReview.topic,
                                 StudyCardReview.subject_id)
                .filter(StudyCardReview.student_id == student.id, StudyCardReview.created_at >= since)
                .order_by(StudyCardReview.created_at).all())
    except Exception:
        db.session.rollback()
        rows = []
    ev, cur, logged = [], None, set()
    for at, knew, topic, sid in rows:
        if not at:
            continue
        logged.add(at.date())
        if not (cur and (at - cur['end']).total_seconds() <= STUDY_GAP_MINUTES * 60):
            cur = {'start': at, 'end': at, 'ok': 0, 'n': 0, 'topics': {}, 'subs': set()}
            ev.append(cur)
        cur['end'] = at
        cur['n'] += 1
        cur['ok'] += 1 if knew else 0
        cur['subs'].add(names.get(sid, ''))
        tp = cur['topics'].setdefault(topic or 'Other cards', [0, 0])
        tp[0] += 1 if knew else 0
        tp[1] += 1
    out = [{'at': c['end'], 'kind': 'study', 'icon': 'fa-layer-group',
            'title': 'Flashcards%s' % ((': ' + ', '.join(sorted(x for x in c['subs'] if x))) if any(c['subs']) else ''),
            'detail': 'knew %d of %d (%d%%) · %d min' % (c['ok'], c['n'], round(100 * c['ok'] / c['n']),
                                                        max(1, round((c['end'] - c['start']).total_seconds() / 60))),
            'lines': _topic_lines(c['topics']) if len(c['topics']) > 1 else []} for c in ev]
    cards = {}
    for (at,) in (db.session.query(StudyCard.last_at).filter(StudyCard.student_id == student.id,
                                                              StudyCard.last_at >= since).all()):
        if at.date() in logged:
            continue
        c = cards.setdefault(at.date(), [0, at])
        c[0] += 1
        c[1] = max(c[1], at)
    for day, (n, last) in cards.items():
        out.append({'at': last, 'kind': 'study', 'icon': 'fa-layer-group', 'title': 'Flashcards',
                    'detail': '%d card%s reviewed' % (n, '' if n == 1 else 's')})
    return out


def struggling(student, limit=15):
    """Topics the student has studied on purpose but still gets wrong: overall
    accuracy below the study area's "remembered" mark (60%), weakest first.
    {subject, topic, accuracy, tried, last_pct, last, status}."""
    from utils import study_review as sr
    try:
        rows = sr.schedule(student)
    except Exception:
        from models import db
        db.session.rollback()
        return [], 0
    weak = [r for r in rows if r['accuracy'] is not None and r['accuracy'] < sr.GOOD]
    weak.sort(key=lambda r: (r['accuracy'], -r['tried'], r['subject'].lower(), r['topic'].lower()))
    return weak[:limit], len(rows)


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
