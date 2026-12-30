"""Who is on the student portal right now, and what they are doing.

A light ``before_request`` hook on the student portal blueprints (CBT tests,
Mock JAMB, study area) stamps the student's ``last_seen`` and a plain-English
``activity`` ("Taking CBT: SS2 Maths test", "Studying: Physics practice") on a
single ``student_presence`` row per student. Writes are throttled — at most one
every ``WRITE_EVERY`` seconds unless the activity changes — and background
calls (saving an answer, pings) only refresh the time, so the label stays on
the page the student is actually looking at.

The staff "Student activity" page (routes/cbt.py) reads it together with the
login log (CBTLoginEvent) and the students' work to build "online now", "last
login" and a per-student timeline.
"""
from __future__ import annotations

from datetime import timedelta

ONLINE_MINUTES = 5
WRITE_EVERY = 45            # seconds

# endpoint → (area, label). {exam} / {subject} / {paper} are filled in.
_LABELS = {
    'cbt_portal.home': ('cbt', 'On the tests page'),
    'cbt_portal.start': ('cbt', 'Starting CBT: {exam}'),
    'cbt_portal.take': ('cbt', 'Taking CBT: {exam}'),
    'cbt_portal.result': ('cbt', 'Viewing CBT result: {exam}'),
    'mock_jamb_portal.portal_list': ('mock', 'On the Mock JAMB page'),
    'mock_jamb_portal.portal_sit': ('mock', 'Mock JAMB: {mock}'),
    'mock_jamb_portal.portal_done': ('mock', 'Finished Mock JAMB: {mock}'),
    'mock_jamb_portal.study_home': ('study', 'Study home'),
    'mock_jamb_portal.study_subject': ('study', 'Studying: {subject}'),
    'mock_jamb_portal.study_session': ('study', '{subject} {mode}'),
    'mock_jamb_portal.study_daily': ('study', 'Daily mix'),
    'mock_jamb_portal.study_review': ('study', 'Weekend review'),
    'mock_jamb_portal.study_revise': ('study', 'Due for revision'),
    'mock_jamb_portal.study_work_session': ('study', 'Study work from a teacher'),
    'mock_jamb_portal.study_paper_home': ('study', 'Practice papers'),
    'mock_jamb_portal.study_paper_sit': ('study', 'Sitting a practice paper'),
    'mock_jamb_portal.study_paper_mistakes': ('study', 'Reviewing a practice paper'),
    'mock_jamb_portal.study_fix_mock': ('study', 'Fixing mock mistakes'),
    'mock_jamb_portal.study_sprint': ('study', 'English sprint'),
    'mock_jamb_portal.study_sure_wrong': ('study', 'Fixing "sure but wrong"'),
    'mock_jamb_portal.study_cards': ('study', 'Flashcards'),
    'mock_jamb_portal.study_plan': ('study', 'Looking at the week plan'),
    'mock_jamb_portal.study_progress': ('study', 'Looking at progress'),
    'mock_jamb_portal.study_novel': ('study', 'Novel practice'),
    'mock_jamb_portal.study_topic_notes': ('study', 'Reading notes: {subject}'),
    'mock_jamb_portal.study_repeats': ('study', 'Repeated questions: {subject}'),
    'mock_jamb_portal.study_leaderboard': ('study', 'Leaderboard'),
    'mock_jamb_portal.study_offline': ('study', 'Offline sets'),
    'mock_jamb_portal.study_settings_page': ('study', 'Study settings'),
    'mock_jamb_portal.portal_review': ('mock', 'Reviewing Mock JAMB: {mock}'),
    'mock_jamb_portal.study_steps': ('study', 'Learning in steps: {subject}'),
    'mock_jamb_portal.study_sheet': ('study', 'Formula and fact sheet: {subject}'),
    'mock_jamb_portal.study_round_review': ('study', 'Reviewing a recent score'),
    'mock_jamb_portal.study_my_reports': ('study', 'My reported questions'),
    'mock_jamb_portal.study_badges': ('study', 'Badges'),
    'mock_jamb_portal.study_friends': ('study', 'Study friends'),
    'mock_jamb_portal.study_admission': ('study', 'Admission aggregate'),
    'mock_jamb_portal.study_novel_read': ('study', 'Reading the novel'),
    'mock_jamb_portal.study_novel_people': ('study', 'Novel characters'),
    'mock_jamb_portal.study_novel_words': ('study', 'Novel word list'),
}
_MODES = {'quiz': 'timed quiz', 'drill': 'speed drill'}

# The phone app (/api/v1). Only screens a student opens are listed; saving an
# answer or syncing only refreshes "last seen" so the label stays on the screen.
_APP = 'api_v1.'
_APP_LABELS = {_APP + k: v for k, v in {
    'home': ('app', 'App: Home'),
    'notices': ('app', 'App: Notices'),
    'timetable': ('app', 'App: Timetable'),
    'result_terms': ('app', 'App: Results'),
    'result_view': ('app', 'App: Viewing a result'),
    'cbt_exams': ('cbt', 'App: On the tests page'),
    'cbt_start': ('cbt', 'App: Starting CBT: {exam}'),
    'cbt_paper': ('cbt', 'App: Taking CBT: {exam}'),
    'cbt_result': ('cbt', 'App: Viewing CBT result: {exam}'),
    'mock_exams': ('mock', 'App: On the Mock JAMB page'),
    'mock_start': ('mock', 'App: Mock JAMB: {mock}'),
    'mock_result': ('mock', 'App: Finished Mock JAMB: {mock}'),
    'mock_review': ('mock', 'App: Reviewing Mock JAMB: {mock}'),
    'study_home': ('study', 'App: Study home'),
    'study_daily': ('study', 'App: Daily mix'),
    'study_review': ('study', 'App: Weekend review'),
    'study_revise': ('study', 'App: Due for revision'),
    'study_subject': ('study', 'App: Studying: {subject}'),
    'study_questions': ('study', 'App: {subject} {mode}'),
    'study_cards': ('study', 'App: Flashcards'),
    'study_progress': ('study', 'App: Looking at progress'),
    'study_leaderboard': ('study', 'App: Leaderboard'),
    'study_work_list': ('study', 'App: Study work'),
    'study_work_questions': ('study', 'App: Study work from a teacher'),
    'study_fix': ('study', 'App: Fixing mock mistakes'),
    'study_surewrong': ('study', 'App: Fixing "sure but wrong"'),
    'study_sprint': ('study', 'App: English sprint'),
    'study_novel': ('study', 'App: Novel practice'),
    'study_novel_chapter': ('study', 'App: Reading the novel'),
    'study_topic_notes': ('study', 'App: Reading notes: {subject}'),
    'study_repeats': ('study', 'App: Repeated questions: {subject}'),
    'study_plan': ('study', 'App: Looking at the week plan'),
    'study_papers': ('study', 'App: Practice papers'),
    'study_paper': ('study', 'App: Sitting a practice paper'),
    'study_paper_mistakes': ('study', 'App: Reviewing a practice paper'),
    'study_offline_pack': ('study', 'App: Saving {subject} for offline'),
    'study_topic_steps': ('study', 'App: Learning in steps: {subject}'),
    'study_sheet': ('study', 'App: Formula and fact sheet: {subject}'),
    'study_round_review': ('study', 'App: Reviewing a recent score'),
    'study_my_reports': ('study', 'App: My reported questions'),
    'study_badges': ('study', 'App: Badges'),
    'challenges_list': ('study', 'App: Challenges'),
    'challenges_one': ('study', 'App: A challenge from a friend'),
    'friends_list': ('study', 'App: Study friends'),
    'study_novel_questions': ('study', 'App: Answering novel questions'),
    'study_reports_practice': ('study', 'App: Answering fixed reported questions'),
}.items()}
# POSTs that are worth a label of their own.
_APP_POSTS = {
    _APP + 'study_offline_sync': ('study', 'App: Practising'),
    _APP + 'study_paper_start': ('study', 'App: Sitting a practice paper'),
}


def _sync_label(d):
    """Answers marked on the phone reach the server a moment later, even when
    the student is online. Answers made in the last few minutes mean the
    student is practising now ('App: Practising Chemistry'). Older ones were
    made with no data earlier and say nothing about what they are doing now,
    so they leave the label alone (None)."""
    from models import db, Subject, MockJAMBQuestion as Q
    d = d if isinstance(d, dict) else {}
    rows = [r for r in (d.get('answers') or []) if isinstance(r, dict)] if isinstance(d.get('answers'), list) else []
    try:
        sent = int(d.get('sent_at'))
        recent = [r for r in rows if 0 <= sent - int(r.get('at')) <= 5 * 60 * 1000]
    except (TypeError, ValueError):
        recent = []
    if not recent:
        return None
    name = ''
    try:
        q = db.session.get(Q, int(recent[-1].get('qid')))
        s = db.session.get(Subject, q.subject_id) if q is not None else None
        name = s.name if s else ''
    except Exception:
        db.session.rollback()
    return 'study', ('App: Practising ' + name) if name else 'App: Practising'


def _label(endpoint, args, view_args, labels=None):
    from models import db, Subject, CBTExam, MockJAMBExam
    area, tpl = (labels or _LABELS)[endpoint]
    va = view_args or {}
    vals = {'exam': '', 'mock': '', 'subject': '', 'mode': 'practice'}
    try:
        if '{exam}' in tpl and va.get('exam_id'):
            e = db.session.get(CBTExam, va['exam_id'])
            vals['exam'] = (e.title if e else '') or 'a test'
        if '{mock}' in tpl and va.get('exam_id'):
            e = db.session.get(MockJAMBExam, va['exam_id'])
            vals['mock'] = (e.display_name if e else '') or 'a mock'
        if '{subject}' in tpl and va.get('subject_id'):
            s = db.session.get(Subject, va['subject_id'])
            vals['subject'] = s.name if s else 'a subject'
            topic = (args.get('topic') or '').strip()
            if topic and endpoint.endswith(('study_session', 'study_questions', 'study_steps', 'study_topic_steps', 'study_topic_notes')):
                vals['subject'] += ' · ' + topic
        vals['mode'] = _MODES.get(args.get('mode') or '', 'practice')
    except Exception:
        db.session.rollback()
    text = tpl.format(**vals).strip()
    return area, text[:160]


GAP_MINUTES = 10          # no request for this long: the next one starts a new stretch
KEEP_DAYS = 120           # activity history kept this long
_log_ready = False


def _ensure_log():
    global _log_ready
    if _log_ready:
        return
    from models import db, StudentActivityLog
    StudentActivityLog.__table__.create(db.engine, checkfirst=True)
    _log_ready = True


def log(student_id, area, activity, now, source, changed):
    """Activity history: extend the student's current stretch, or start a new
    one when the activity changed or they were away GAP_MINUTES. Caller commits."""
    from models import db, StudentActivityLog as L
    try:
        _ensure_log()
        last = L.query.filter_by(student_id=student_id).order_by(L.id.desc()).first()
        away = last is None or last.ended_at is None or (now - last.ended_at).total_seconds() > GAP_MINUTES * 60
        if last is not None and not away and not changed:
            last.ended_at = now
            return last
        if last is not None and not away:
            last.ended_at = now                      # the old stretch ran until now
        if last is None or last.id % 50 == 0:       # now and then: drop old history
            L.query.filter(L.student_id == student_id,
                           L.started_at < now - timedelta(days=KEEP_DAYS)).delete(synchronize_session=False)
        row = L(student_id=student_id, started_at=now, ended_at=now, area=(area or '')[:10],
                activity=(activity or 'On the portal')[:160], source=source)
        db.session.add(row)
        return row
    except Exception:
        return None


def touch(student_id):
    """Stamp presence for the current request (called from before_request)."""
    from flask import request
    from models import db, StudentPresence, local_now
    if not student_id:
        return
    # A page fetched early because the student touched a link (speculation
    # rules) isn't a visit yet; the real navigation that follows stamps it.
    if (request.headers.get('Sec-Purpose') or request.headers.get('Purpose') or '').startswith('prefetch'):
        return
    try:
        now = local_now()
        row = StudentPresence.query.filter_by(student_id=student_id).first()
        page = request.method == 'GET' and request.endpoint in _LABELS
        label = _label(request.endpoint, request.args, request.view_args) if page else None
        if row is not None and not page and row.last_seen and (now - row.last_seen).total_seconds() < WRITE_EVERY:
            return
        if row is not None and page and label == (row.area, row.activity) and row.last_seen \
                and (now - row.last_seen).total_seconds() < WRITE_EVERY:
            return
        if row is None:
            row = StudentPresence(student_id=student_id)
            db.session.add(row)
        row.last_seen = now
        if page:
            row.area, row.activity = label
            row.since = now
            row.path = (request.full_path or '')[:250].rstrip('?')
        log(student_id, row.area, row.activity, now, 'web', page)
        if not row.device or page:
            from utils.useragent import parse_user_agent
            info = parse_user_agent(request.headers.get('User-Agent') or '')
            row.device = ' · '.join(x for x in (info.get('model') or info.get('device_type'), info.get('browser')) if x)[:80]
            row.ip = (request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:60]
        db.session.commit()
    except Exception:
        db.session.rollback()


def touch_app(student_id, token=None):
    """Stamp presence for a phone-app (/api/v1) request."""
    from flask import request
    from models import db, StudentPresence, local_now
    if not student_id:
        return
    try:
        now = local_now()
        ep = request.endpoint or ''
        labels = _APP_POSTS if request.method == 'POST' else _APP_LABELS
        page = ep in labels
        label = _label(ep, request.args, request.view_args, labels) if page else None
        if page and ep.endswith('study_offline_sync'):
            # The app checks in every few minutes even with nothing to send: only
            # answers made with no data count as an activity of their own.
            label = _sync_label(request.get_json(silent=True))
            page = label is not None
        row = StudentPresence.query.filter_by(student_id=student_id).first()
        fresh = row is not None and row.last_seen and (now - row.last_seen).total_seconds() < WRITE_EVERY
        if fresh and (not page or label == (row.area, row.activity)):
            return
        if row is None:
            row = StudentPresence(student_id=student_id)
            db.session.add(row)
        row.last_seen = now
        if page:
            row.area, row.activity = label
            row.since = now
            row.path = (request.full_path or '')[:250].rstrip('?')
        elif row.area == 'out' or not (row.activity or '').startswith('App'):
            # Was on the website (or signed out) and now uses the app.
            row.area, row.activity, row.since = 'app', 'App: open', now
        log(student_id, row.area, row.activity, now, 'app', bool(page) or row.since == now)
        dev = (getattr(token, 'device', '') or '').strip()
        row.device = ('EduSyncra app' + (' · ' + dev if dev else ''))[:80]
        row.ip = (request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:60]
        db.session.commit()
    except Exception:
        db.session.rollback()


def clear(student_id):
    """Logged out: no longer online."""
    from models import db, StudentPresence
    try:
        row = StudentPresence.query.filter_by(student_id=student_id).first()
        if row is not None:
            row.activity = 'Logged out'
            row.area = 'out'
            try:
                _ensure_log()
                from models import StudentActivityLog as L, local_now
                last = L.query.filter_by(student_id=student_id).order_by(L.id.desc()).first()
                if last is not None:
                    last.ended_at = local_now()
            except Exception:
                pass
            row.last_seen = row.last_seen and row.last_seen - timedelta(minutes=ONLINE_MINUTES + 1)
            db.session.commit()
    except Exception:
        db.session.rollback()


def install(*blueprints):
    """Hook presence tracking onto the student portal blueprints."""
    from flask import session

    from utils import student_remember

    def _hook():
        student_remember.restore()           # "keep me signed in" on this browser
        sid = session.get('cbt_student_id')
        if sid:
            touch(sid)

    for bp in blueprints:
        bp.before_request(_hook)
        bp.after_request(student_remember.after)


def online_cut():
    from models import local_now
    return local_now() - timedelta(minutes=ONLINE_MINUTES)
