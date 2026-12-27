"""Study reminders that know what each student needs.

Two parts:

* ``daily_plan`` – the next 7 days of the phone's own daily reminder. Days take
  turns: the Daily mix (questions), the notes on the student's weakest topic,
  and carrying on with Learn in steps where they stopped. The phone schedules
  these itself, so they still show with no data.
* ``nudge`` – at most ONE extra study nudge a day, sent by the school (push,
  with the app's own check as the fallback): a practice paper left running, a
  streak about to break, or a gentle "come back" after a few days away. Never
  between 21:00 and 07:00 school time, and never once the student has studied
  today (except the running paper).

Only the student's own study data is used, and a notification holds a title, a
short line and the app screen to open — nothing else.
"""
import json
from datetime import datetime, timedelta

QUIET_FROM, QUIET_TO = 21 * 60, 7 * 60          # minutes of the day: no nudges in between
STREAK_FROM, STREAK_TO = 19 * 60, 20 * 60 + 45   # streak saver window
BACK_FROM, BACK_TO = 16 * 60, 20 * 60 + 30       # "come back" window
BACK_DAYS = (3, 7, 14)                           # days away that get a "come back"
PAPER_AFTER_MIN = 30                             # a paper left this long gets a nudge
PATTERN = ('mix', 'notes', 'mix', 'steps', 'mix', 'notes2', 'mix')


# ---- the setting ------------------------------------------------------------------
def enabled(student):
    """Reminders are on unless the student turned them off."""
    from models import StudyPrefs
    try:
        p = StudyPrefs.query.filter_by(student_id=student.id).first()
    except Exception:
        return True
    return p is None or p.nudges is not False


def set_enabled(student, on):
    from models import db
    from utils.study_remind import prefs_for
    p = prefs_for(student, create=True)
    p.nudges = bool(on)
    db.session.commit()
    return p.nudges


# ---- what the student needs ---------------------------------------------------------
def _weak_note_topics(student, limit=2):
    """[(subject_id, subject name, topic)] weakest first, each with published notes."""
    from utils import study
    from utils import topic_notes as tn
    out = []
    try:
        subs = study.daily_subjects(student)
    except Exception:
        subs = []
    cands = []
    for s in subs:
        sid = getattr(s, 'id', None) or (s.get('id') if isinstance(s, dict) else None)
        name = getattr(s, 'name', None) or (s.get('name') if isinstance(s, dict) else '')
        if not sid:
            continue
        try:
            rows = study.topic_stats(student, sid)
        except Exception:
            continue
        for r in rows:
            if r.get('weak') and not r.get('uncoded'):
                cands.append((r['accuracy'] if r['accuracy'] is not None else 100, sid, name, r['topic']))
    cands.sort(key=lambda c: c[0])
    for _acc, sid, name, topic in cands:
        try:
            if tn.note_for(sid, topic, published_only=True) is None:
                continue
        except Exception:
            continue
        out.append((sid, name, topic))
        if len(out) >= limit:
            break
    return out


def _steps_in_progress(student, topics):
    """The first of these topics the student has started in Learn in steps but
    not finished: (subject_id, topic, step number, total, step title) or None."""
    from utils import topic_steps as ts
    for sid, _name, topic in topics:
        try:
            pr = ts.progress(student, sid, topic)
        except Exception:
            pr = None
        if not pr or pr.get('mastered') or not pr.get('done'):
            continue
        cur = next((s for s in pr['steps'] if s['key'] == pr.get('current')), None)
        if cur:
            return sid, topic, cur['num'], pr['total'], cur['title']
    return None


def _mix_line(student, day):
    from utils import study
    try:
        n = study.daily_per_subject(day) * len(study.daily_subjects(student))
    except Exception:
        n = 0
    return ('%d questions, about %d minutes.' % (n, max(1, round(n * 0.75)))) if n else 'A few questions picked for you.'


def _review_item(student, day):
    """Saturday and Sunday: the weekend review, unless done or empty."""
    try:
        from utils import study_review
        rv = study_review.reminder(student, day)
    except Exception:
        return None
    if not rv:
        return None
    return {'kind': 'review', 'title': rv[0], 'body': rv[1], 'screen': 'Practice',
            'params': {'source': '/study/review', 'doneUrl': '/study/review/done', 'title': 'Weekend review'}}


def daily_plan(student, today=None, days=7):
    """[{day, kind, title, body, screen, params}] for the phone's daily reminder.
    Worked out once a day per student (kept in AnalyticsCache)."""
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    today = today or local_now().date()
    key = 'nudgeplan-%d-%s' % (student.id, today.isoformat())
    try:
        row = AnalyticsCache.query.filter_by(cache_key=key).first()
        if row is not None:
            return json.loads(row.cache_value)
    except Exception:
        db.session.rollback()
    weak = _weak_note_topics(student)
    steps = _steps_in_progress(student, weak)
    out = []
    for k in range(days):
        day = today + timedelta(days=k)
        kind = PATTERN[(day.toordinal()) % len(PATTERN)]
        item = None
        if kind == 'steps' and steps:
            sid, topic, num, total, title = steps
            item = {'kind': 'steps', 'title': 'Carry on: %s' % topic,
                    'body': 'Step %d of %d: %s. A few questions and you move on.' % (num, total, title),
                    'screen': 'TopicSteps', 'params': {'subjectId': sid, 'topic': topic}}
        elif kind in ('notes', 'notes2', 'steps') and weak:
            sid, name, topic = weak[1] if kind == 'notes2' and len(weak) > 1 else weak[0]
            item = {'kind': 'notes', 'title': 'Read up on %s' % topic,
                    'body': 'Your weakest topic in %s right now. The notes take about 5 minutes.' % name,
                    'screen': 'TopicNotes', 'params': {'subjectId': sid, 'topic': topic}}
        if item is None and day.weekday() >= 5:
            item = _review_item(student, day)
        if item is None:
            item = {'kind': 'mix', 'title': 'Your Daily mix is ready', 'body': _mix_line(student, day),
                    'screen': 'Study', 'params': {}}
        item['day'] = day.isoformat()
        out.append(item)
    try:
        AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('nudgeplan-%d-%%' % student.id)).delete(
            synchronize_session=False)
        db.session.add(AnalyticsCache(cache_key=key, cache_value=json.dumps(out)))
        db.session.commit()
    except Exception:
        db.session.rollback()
    return out


# ---- the one extra nudge a day ----------------------------------------------------------
def _fmt_left(sec):
    h, m = sec // 3600, (sec % 3600) // 60
    return ('%dh %dm' % (h, m)) if h else ('%d min' % m)


def _last_study_day(student):
    from models import StudyAnswer
    row = (StudyAnswer.query.with_entities(StudyAnswer.created_at)
           .filter(StudyAnswer.student_id == student.id).order_by(StudyAnswer.created_at.desc()).first())
    return row[0].date() if row and row[0] else None


def nudge(student, now=None):
    """The study nudge due right now, or None:
    {'key', 'kind', 'title', 'body', 'screen'}. The key is the same all day,
    so a student gets at most one nudge a day whichever kind it was."""
    from models import local_now
    from utils import study, study_paper
    from utils.study_remind import studied_today
    now = now or local_now()
    mins = now.hour * 60 + now.minute
    if mins >= QUIET_FROM or mins < QUIET_TO or not enabled(student):
        return None
    today = now.date()
    key = 'nudge-' + today.isoformat()
    # 1. a practice paper left running
    try:
        p = study_paper.in_progress(student)
    except Exception:
        p = None
    if p is not None and p.started_at:
        left = study_paper.seconds_left(p, now)
        away = (now - p.started_at).total_seconds() / 60
        if left >= 15 * 60 and away >= PAPER_AFTER_MIN:
            return {'key': key, 'kind': 'paper', 'title': 'Your practice paper is still running ⏱️',
                    'body': '%s left on the clock. Pick up where you stopped.' % _fmt_left(left), 'screen': 'PaperHome'}
        if left == 0 and p.started_at.date() >= today - timedelta(days=1):
            return {'key': key, 'kind': 'paper', 'title': "Time's up on your practice paper",
                    'body': 'Open it to hand it in and see your score.', 'screen': 'PaperHome'}
    try:
        if studied_today(student, today):
            return None
    except Exception:
        return None
    # 2. streak saver
    if STREAK_FROM <= mins <= STREAK_TO:
        try:
            run = study.daily_streak(student, today)
        except Exception:
            run = 0
        if run >= 2:
            return {'key': key, 'kind': 'streak', 'title': 'Keep your %d-day streak 🔥' % run,
                    'body': "You haven't done today's Daily mix yet. %s" % _mix_line(student, today), 'screen': 'Study'}
    # 3. come back after a few days away
    if BACK_FROM <= mins <= BACK_TO:
        try:
            last = _last_study_day(student)
        except Exception:
            last = None
        if last is not None and (today - last).days in BACK_DAYS:
            return {'key': key, 'kind': 'back', 'title': 'Ready for a quick one? 👋',
                    'body': "It's been %d days. A short Daily mix gets you back on track." % (today - last).days,
                    'screen': 'Study'}
    return None
