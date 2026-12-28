"""Build each studying student's Daily mix overnight, so the first open of
the day doesn't wait for it to be chosen (the slowest study call).

The mix is chosen exactly as on first open (``study.daily``) — only earlier,
between 1 and 6 am school time. Only students who studied in the last two
weeks; a small batch per minute so the jobs worker stays free for reminders.
A row that is built but never opened changes nothing: every other check
looks at ``completed_at``.
"""
import time
from datetime import timedelta

HOURS = range(1, 6)          # 01:00–05:59 school time
BATCH = 25                   # students per tick (each ~0.1–0.8 s)
BUDGET_S = 20                # and never longer than this per tick
ACTIVE_DAYS = 14

_tried = {}                  # (school, day) -> student ids already tried


def run(app, now=None, only=None):
    """Build a batch; returns how many mixes were made (``only``: these student ids)."""
    if app.config.get('TESTING') and not app.config.get('STUDY_PREBUILD'):
        return 0
    from models import db, Student, StudyAnswer, StudyDaily, local_now
    from utils import study
    from utils.timeutil import server_now
    now = now or local_now()
    if now.hour not in HOURS:
        return 0
    today = now.date()
    school = str(db.session.get_bind().url)
    for k in [k for k in _tried if k[1] != today]:
        _tried.pop(k, None)
    tried = _tried.setdefault((school, today), set())
    have = db.session.query(StudyDaily.student_id).filter(StudyDaily.day == today)
    q = (db.session.query(StudyAnswer.student_id)
         .filter(StudyAnswer.created_at >= server_now() - timedelta(days=ACTIVE_DAYS),
                 ~StudyAnswer.student_id.in_(have)))
    if tried:
        q = q.filter(~StudyAnswer.student_id.in_(list(tried)))
    if only is not None:
        q = q.filter(StudyAnswer.student_id.in_(list(only) or [-1]))
    ids = [i for (i,) in q.distinct().limit(BATCH).all()]
    made, t0 = 0, time.monotonic()
    for sid in ids:
        if time.monotonic() - t0 > BUDGET_S:
            break
        tried.add(sid)
        st = db.session.get(Student, sid)
        if st is None or st.is_active is False:
            continue
        try:
            if _build(app, st, today) is not None:
                made += 1
        except Exception:
            db.session.rollback()
            app.logger.exception('daily mix prebuild failed')
    return made


def _build(app, st, today):
    """One student's mix, in a request scope of its own: the study code then
    remembers what it looked up for this student only (without it the same
    lookups repeat thousands of times), and it is all dropped afterwards."""
    from flask import g
    from utils import study
    before = set(g.__dict__)
    try:
        with app.test_request_context('/'):
            return study.daily(st, today=today, create=True)
    finally:
        for k in set(g.__dict__) - before:
            g.pop(k, None)
