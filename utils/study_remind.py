"""Study reminders on the student's phone (Web Push).

A student turns reminders on from Study settings and picks a time; once a day
at that time (school time) they get "Your Daily mix is ready" unless they have
already studied today. They also get a note when a teacher sets them study
work. Sending needs the server's Web Push keys (see utils/webpush.py); without
them nothing is sent and the settings page says reminders aren't available.
"""
import json
import threading
from datetime import datetime


def available(app=None):
    from utils.webpush import is_configured
    try:
        import pywebpush  # noqa: F401
    except Exception:
        return False
    return is_configured(app)


def public_key(app=None):
    from utils.webpush import public_key as pk
    return pk(app)


def prefs_for(student, create=False):
    from models import db, StudyPrefs
    row = StudyPrefs.query.filter_by(student_id=student.id).first()
    if row is None and create:
        row = StudyPrefs(student_id=student.id, remind=False, remind_at='18:00')
        db.session.add(row)
        db.session.flush()
    return row


def save_subscription(student, sub):
    from models import db, StudentPushSubscription
    if not isinstance(sub, dict):
        return None
    endpoint = sub.get('endpoint')
    keys = sub.get('keys') or {}
    if not (endpoint and keys.get('p256dh') and keys.get('auth')):
        return None
    row = StudentPushSubscription.query.filter_by(endpoint=endpoint).first()
    if row is None:
        row = StudentPushSubscription(student_id=student.id, endpoint=endpoint[:500],
                                      p256dh=keys['p256dh'][:255], auth=keys['auth'][:255])
        db.session.add(row)
    row.student_id = student.id
    row.p256dh, row.auth = keys['p256dh'][:255], keys['auth'][:255]
    return row


def has_device(student):
    from models import StudentPushSubscription
    return StudentPushSubscription.query.filter_by(student_id=student.id).first() is not None


def _send(infos, payload, private, claims_sub):
    try:
        from pywebpush import webpush
    except Exception:
        return
    for info in infos:
        try:
            webpush(subscription_info=info, data=payload, vapid_private_key=private,
                    vapid_claims={'sub': claims_sub}, timeout=10)
        except Exception:
            pass


def push_students(student_ids, title, body='', url=None, app=None, wait=False):
    """Send a notification to every device of these students. Returns how many
    devices it went to. Never raises."""
    from utils.webpush import _cfg
    if not student_ids or not available(app):
        return 0
    from models import db, StudentPushSubscription
    try:
        rows = StudentPushSubscription.query.filter(
            StudentPushSubscription.student_id.in_(list(set(student_ids)))).all()
        infos = [r.as_subscription_info() for r in rows]
    except Exception:
        db.session.rollback()
        return 0
    if not infos:
        return 0
    payload = json.dumps({'title': title, 'body': body or '', 'url': url or '/exam/mock-jamb/study'})
    private = _cfg(app, 'WEBPUSH_VAPID_PRIVATE_KEY')
    claims = 'mailto:%s' % _cfg(app, 'WEBPUSH_VAPID_CLAIMS_EMAIL')
    if wait:
        _send(infos, payload, private, claims)
    else:
        threading.Thread(target=_send, args=(infos, payload, private, claims), daemon=True,
                         name='study-push').start()
    return len(infos)


def reminder_text(student, today):
    """(title, body[, url]) for today's reminder, or None if they've studied
    today. At the weekend it's the weekend review until that's done."""
    from datetime import datetime
    from models import StudyAnswer, StudyDaily
    from utils import study
    start = datetime.combine(today, datetime.min.time())
    if StudyAnswer.query.filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= start).first():
        return None
    try:                                 # Saturday and Sunday: the weekend review first
        from utils import study_review
        rv = study_review.reminder(student, today)
        if rv:
            return rv[0], rv[1], '/exam/mock-jamb/study/review'
    except Exception:
        pass
    row = StudyDaily.query.filter_by(student_id=student.id, day=today).first()
    if row is not None and row.completed_at:
        return None
    n = study.daily_per_subject(today) * len(study.daily_subjects(student))
    if not n:
        return None
    body = '%d questions, about %d minutes.' % (n, max(1, round(n * 0.75)))
    left = study.days_to_exam(today)
    if left is not None and 0 <= left <= 120:
        body += ' %d day%s to JAMB.' % (left, '' if left == 1 else 's')
    try:
        from utils.study_work import work_for
        due = [w for w in work_for(student, today) if not w['done'] and w['days_left'] is not None
               and 0 <= w['days_left'] <= 1]
        if due:
            body += ' Also due %s: %s.' % ('today' if due[0]['days_left'] == 0 else 'tomorrow', due[0]['a'].title)
    except Exception:
        pass
    # Mondays, as the week's plan starts: name the JAMB subject that needs the most work.
    if today.weekday() == 0:
        try:
            from utils.study_coach import focus_line, focus_subject
            f = focus_subject(student, today)
            if f:
                return 'This week: focus on %s' % f['name'], focus_line(f) + ' Your Daily mix is ready: ' + body
        except Exception:
            pass
    return 'Your Daily mix is ready', body


def studied_today(student, today=None):
    from datetime import datetime
    from models import StudyAnswer, local_now
    today = today or local_now().date()
    start = datetime.combine(today, datetime.min.time())
    return StudyAnswer.query.filter(StudyAnswer.student_id == student.id,
                                    StudyAnswer.created_at >= start).first() is not None


def usual_time(student, days=30, now=None):
    """The time of day this student usually starts studying ("HH:MM"), or None
    while there isn't enough to go on (answers on at least 3 different days).

    Each day counts once, at the time of its first answer; the reminder is set
    15 minutes before the most common of those start hours (the median start
    minute within that hour), so it comes just as they would sit down anyway."""
    from collections import Counter
    from datetime import timedelta
    from sqlalchemy import func
    from models import db, StudyAnswer, local_now
    now = now or local_now()
    rows = (db.session.query(func.min(StudyAnswer.created_at))
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= now - timedelta(days=days))
            .group_by(func.date(StudyAnswer.created_at)).all())
    starts = [t for (t,) in rows if t is not None]
    if len(starts) < 3:
        return None
    hours = Counter(t.hour for t in starts)
    best = max(hours.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    mins = sorted(t.hour * 60 + t.minute for t in starts if t.hour == best)
    m = max(0, mins[len(mins) // 2] - 15)
    return '%02d:%02d' % (m // 60, m % 60)


AUTO = 'auto'          # remind_at: "when I usually study"
DEFAULT_AT = '18:00'
_usual_cache = {}      # (student_id, date) -> "HH:MM" for 'auto' students, worked out once a day


def remind_time(student, prefs, today=None):
    """The time today's reminder goes: the chosen time, or for 'auto' the
    time this student usually studies (18:00 until that is known)."""
    at = (prefs.remind_at if prefs is not None else None) or DEFAULT_AT
    if at != AUTO:
        return at
    from models import local_now
    today = today or local_now().date()
    key = (student.id, today)
    if key not in _usual_cache:
        if len(_usual_cache) > 20000:
            _usual_cache.clear()
        _usual_cache[key] = usual_time(student) or DEFAULT_AT
    return _usual_cache[key]


def run_reminders(app, now=None):
    """Send today's reminders that are due (called every minute by the
    scheduler). Returns how many students were reminded. Students on 'auto'
    are reminded at the time they usually study."""
    from models import db, Student, StudyPrefs, StudentPushSubscription, local_now
    if not available(app):
        return 0
    now = now or local_now()
    today, hhmm = now.date(), now.strftime('%H:%M')
    try:
        rows = (StudyPrefs.query.join(StudentPushSubscription,
                                      StudentPushSubscription.student_id == StudyPrefs.student_id)
                .filter(StudyPrefs.remind.is_(True), (StudyPrefs.remind_at <= hhmm) | (StudyPrefs.remind_at == AUTO),
                        (StudyPrefs.last_reminded_on.is_(None)) | (StudyPrefs.last_reminded_on < today))
                .distinct().limit(500).all())
    except Exception:
        db.session.rollback()
        return 0
    sent = 0
    for p in rows:
        st = db.session.get(Student, p.student_id)
        if p.remind_at == AUTO and st is not None and remind_time(st, p, today) > hhmm:
            continue                        # not their usual time yet
        p.last_reminded_on = today
        if st is None or st.is_active is False:
            continue
        msg = reminder_text(st, today)
        if msg:
            url = msg[2] if len(msg) > 2 else '/exam/mock-jamb/study/daily'
            sent += 1 if push_students([st.id], msg[0], msg[1], url, app=app) else 0
    db.session.commit()
    return sent


def notify_new_work(assignment, app=None):
    """Tell the class about study work a teacher just set (students with
    reminders on a device)."""
    try:
        from utils.study_work import class_students
        ids = [s.id for s in class_students(assignment.class_id, assignment.arm_id)]
        due = (' Due %s.' % assignment.due_date.strftime('%a %d %b')) if assignment.due_date else ''
        return push_students(ids, 'New study work: %s' % assignment.title,
                             '%d questions from your teacher.%s' % (assignment.total, due),
                             '/exam/mock-jamb/study/work/%d' % assignment.id, app=app)
    except Exception:
        return 0


# ---- the daily to-dos, on the website too -------------------------------------------
# The same to-dos the student app shows (study_nudge.todos: weekend review 10:00,
# novel chapters 14:00, Daily mix 16:00, English sprint 17:30, due for revision
# 19:00), sent as browser notifications to students who turned website reminders
# on. Students whose phone app already gets pushes are left to the app, so nobody
# gets each one twice. Checked every 15 minutes; each to-do goes once a day.
TODO_EVERY_MIN = 15
TODO_URLS = {
    'Study': '/exam/mock-jamb/study', 'Sprint': '/exam/mock-jamb/study/sprint',
    'Revise': '/exam/mock-jamb/study/revise', 'Novel': '/exam/mock-jamb/study/novel',
    'Practice': '/exam/mock-jamb/study/review',
}


def todo_url(item):
    return TODO_URLS.get(item.get('screen'), '/exam/mock-jamb/study')


def _app_push_students(ids):
    """Of these students, the ones whose phone app is signed in with pushes on."""
    from models import db
    from models.models_api import ApiToken
    try:
        rows = (db.session.query(ApiToken.student_id)
                .filter(ApiToken.student_id.in_(list(ids)), ApiToken.push_token.isnot(None),
                        ApiToken.revoked_at.is_(None)).all())
        return {r[0] for r in rows}
    except Exception:
        db.session.rollback()
        return set()


def _sent(student_id, day):
    from models.analytics_models import AnalyticsCache
    row = AnalyticsCache.query.filter_by(cache_key='webtodo-%d-%s' % (student_id, day.isoformat())).first()
    try:
        return row, set(json.loads(row.cache_value)) if row else set()
    except Exception:
        return row, set()


def run_todo_pushes(app, now=None, force=False):
    """Send the website's due to-dos. Returns how many notifications went out."""
    from models import db, Student, StudyPrefs, StudentPushSubscription, SchoolSettings, local_now
    from models.analytics_models import AnalyticsCache
    from utils.study_nudge import todos
    if not available(app):
        return 0
    now = now or local_now()
    if not force:
        last = SchoolSettings.get('last_web_todo_run', '') or ''
        try:
            if last and (now - datetime.fromisoformat(last)).total_seconds() < TODO_EVERY_MIN * 60 - 30:
                return 0
        except ValueError:
            pass
        SchoolSettings.set('last_web_todo_run', now.isoformat(timespec='minutes'), 'string', 'Website study to-dos: last check')
        db.session.commit()
    try:
        ids = [r[0] for r in (db.session.query(StudyPrefs.student_id)
                              .join(StudentPushSubscription, StudentPushSubscription.student_id == StudyPrefs.student_id)
                              .filter(StudyPrefs.remind.is_(True), StudyPrefs.nudges.isnot(False)).distinct().all())]
    except Exception:
        db.session.rollback()
        return 0
    skip = _app_push_students(ids) if ids else set()
    sent, today = 0, now.date()
    for sid in ids:
        if sid in skip:
            continue
        st = db.session.get(Student, sid)
        if st is None or st.is_active is False:
            continue
        row, done = _sent(sid, today)
        new = [t for t in todos(st, now) if t['key'] not in done]
        if not new:
            continue
        for t in new:
            sent += 1 if push_students([sid], t['title'], t['body'], todo_url(t), app=app) else 0
            done.add(t['key'])
        if row is None:
            AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('webtodo-%d-%%' % sid)).delete(synchronize_session=False)
            db.session.add(AnalyticsCache(cache_key='webtodo-%d-%s' % (sid, today.isoformat()), cache_value=json.dumps(sorted(done))))
        else:
            row.cache_value = json.dumps(sorted(done))
        db.session.commit()
    return sent
