"""Study area, school side: study work teachers set for a class, question
reports from students, the weekly effort leaderboard, the parent summary and
the AI "why?" explainer. The student-facing study logic is in utils/study.py.
"""
import json
import random
import threading
from datetime import timedelta

from sqlalchemy import func


# ---- where a student sits ---------------------------------------------------
def placement(student):
    """(class_id, arm_id) for the active term, or (None, None)."""
    from routes.cbt import _student_placement
    from utils.helpers import get_active_term
    try:
        return _student_placement(student.id, get_active_term())
    except Exception:
        return None, None


def class_students(class_id, arm_id=None):
    """Active students enrolled in the class (one arm, or every arm) this term."""
    from models import Student, StudentEnrollment, ClassArmAssignment
    from utils.helpers import get_active_term
    term = get_active_term()
    if not term or not class_id:
        return []
    q = (Student.query.join(StudentEnrollment, StudentEnrollment.student_id == Student.id)
         .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
         .filter(ClassArmAssignment.term_id == term.id, ClassArmAssignment.class_id == class_id,
                 StudentEnrollment.is_active.is_(True), Student.is_active.isnot(False),
                 Student.deleted_at.is_(None)))
    if arm_id:
        q = q.filter(ClassArmAssignment.arm_id == arm_id)
    return q.order_by(Student.surname, Student.first_name).distinct().all()


# ---- study work set by a teacher -------------------------------------------
WORK_SIZES = (10, 20, 30, 40)


def pick_work_questions(subject_id, n=20, topic=None, year=None, body=None, rng=None):
    from models import MockJAMBQuestion as Q
    from routes.mock_jamb import _bank_query_filter
    from utils.study import usable
    rng = rng or random.Random()
    base = _bank_query_filter(subject_id, year=year, body=body, topic=topic, qtype='objective')(usable(subject_id))
    ids = sorted(i for (i,) in base.with_entities(Q.id).all())
    rng.shuffle(ids)
    return ids[:max(1, min(int(n or 20), 60))]


def create_work(title, subject_id, class_id, arm_id=None, topic=None, year=None, body=None, n=20,
                due=None, note=None, by=None):
    from models import db, StudyAssignment
    ids = pick_work_questions(subject_id, n, topic=topic, year=year, body=body)
    if not ids:
        return None
    a = StudyAssignment(title=(title or '').strip()[:120] or 'Study work', subject_id=subject_id,
                        class_id=class_id, arm_id=arm_id or None, topic=topic or None,
                        exam_year=year or None, exam_body=body or None, question_ids=json.dumps(ids),
                        total=len(ids), due_date=due, note=(note or '').strip()[:300] or None, created_by=by)
    db.session.add(a)
    db.session.commit()
    try:
        from utils.study_remind import notify_new_work
        notify_new_work(a)
    except Exception:
        pass
    return a


def work_question_ids(a):
    try:
        return [int(i) for i in json.loads(a.question_ids or '[]')]
    except (TypeError, ValueError):
        return []


def work_questions(a):
    from models import MockJAMBQuestion as Q
    ids = work_question_ids(a)
    got = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1]), Q.mock_exam_id.is_(None)).all()}
    return [got[i] for i in ids if i in got]


def work_for(student, today=None):
    """Study work for the student's class: still open, or finished in the last
    two weeks. Each with the student's own result."""
    from models import StudyAssignment, StudyAssignmentResult, local_now
    today = today or local_now().date()
    cid, aid = placement(student)
    if not cid:
        return []
    q = StudyAssignment.query.filter(StudyAssignment.class_id == cid)
    q = q.filter((StudyAssignment.arm_id.is_(None)) | (StudyAssignment.arm_id == aid))
    rows = q.order_by(StudyAssignment.due_date.is_(None), StudyAssignment.due_date, StudyAssignment.id.desc()).all()
    res = {r.assignment_id: r for r in StudyAssignmentResult.query.filter(
        StudyAssignmentResult.student_id == student.id,
        StudyAssignmentResult.assignment_id.in_([a.id for a in rows] or [-1])).all()}
    out = []
    for a in rows:
        r = res.get(a.id)
        done = bool(r and r.completed_at)
        if a.due_date and a.due_date < today - timedelta(days=14):
            continue
        out.append({'a': a, 'result': r, 'done': done,
                    'overdue': bool(a.due_date and a.due_date < today and not done),
                    'days_left': (a.due_date - today).days if a.due_date else None})
    out.sort(key=lambda w: (w['done'], w['a'].due_date or today + timedelta(days=999)))
    return out


def student_can_do(student, a):
    cid, aid = placement(student)
    return bool(cid) and a.class_id == cid and (a.arm_id is None or a.arm_id == aid)


def finish_work(student, a, correct):
    from models import db, StudyAssignmentResult, local_now
    r = StudyAssignmentResult.query.filter_by(assignment_id=a.id, student_id=student.id).first()
    correct = max(0, min(int(correct or 0), a.total or 0))
    if r is None:
        r = StudyAssignmentResult(assignment_id=a.id, student_id=student.id, correct=correct,
                                  total=a.total, attempts=0)
        db.session.add(r)
    r.attempts = (r.attempts or 0) + 1
    r.correct = max(r.correct or 0, correct)
    r.total = a.total
    if r.completed_at is None:
        r.completed_at = local_now()
    db.session.commit()
    return r


def work_progress(a):
    """Who finished, their scores, and the class's weakest topics on this set."""
    from models import db, StudyAnswer, StudyAssignmentResult, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps
    from utils.study import _topic_of
    students = class_students(a.class_id, a.arm_id)
    res = {r.student_id: r for r in StudyAssignmentResult.query.filter_by(assignment_id=a.id).all()}
    from routes.main import current_class_map
    cls = current_class_map([s.id for s in students])
    rows = []
    for s in students:
        r = res.get(s.id)
        rows.append({'student': s, 'class_name': cls.get(s.id, ''), 'result': r,
                     'pct': round(100 * r.correct / r.total) if (r and r.total and r.completed_at) else None})
    rows.sort(key=lambda x: (x['pct'] is None, -(x['pct'] or 0), x['student'].surname or ''))
    ids = work_question_ids(a)
    sids = [s.id for s in students]
    topics = {}
    if ids and sids:
        qs = {q.id: q for q in Q.query.filter(Q.id.in_(ids)).all()}
        maps, coded = label_maps({a.subject_id})
        for qid, ok in (db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct)
                        .filter(StudyAnswer.question_id.in_(ids), StudyAnswer.student_id.in_(sids),
                                StudyAnswer.created_at >= a.created_at).all()):
            q = qs.get(qid)
            t = (_topic_of(q, maps, coded) if q else None) or 'Other'
            x = topics.setdefault(t, [0, 0])
            x[0] += 1 if ok else 0
            x[1] += 1
    weak = sorted(({'topic': t, 'accuracy': round(100 * c / n), 'answers': n} for t, (c, n) in topics.items() if n),
                  key=lambda r: r['accuracy'])
    done = [x for x in rows if x['pct'] is not None]
    return {'rows': rows, 'done': len(done), 'total': len(rows),
            'average': round(sum(x['pct'] for x in done) / len(done)) if done else None,
            'topics': weak}


# ---- question reports -------------------------------------------------------
def report(student, question, reason, note='', variant=None):
    """Save (or update) a student's open report on a question. ``variant``:
    the seed of the new numbers it was shown with, when the page knows it."""
    from models import db, QuestionReport
    reasons = dict(QuestionReport.REASONS)
    if reason not in reasons:
        reason = 'other'
    row = None
    if student is not None:
        row = QuestionReport.query.filter_by(question_id=question.id, student_id=student.id, status='open').first()
    if row is None:
        row = QuestionReport(question_id=question.id, student_id=student.id if student else None, status='open')
        db.session.add(row)
    is_new = row.id is None
    row.reason = reason
    row.note = (note or '').strip()[:500] or None
    try:
        from utils import question_variants as qv
        db.session.flush()
        qv.note_report(student, question, row, reason, variant)
    except Exception:
        pass
    if student is not None and is_new:       # a new report: the staff hear about it
        try:
            db.session.flush()
            tell_staff_about_report(row)
        except Exception:
            pass
    return row


def staff_for_reports(subject_id):
    """User ids who should hear about a report on a question in this subject:
    admins, staff explicitly given the Mock JAMB question bank, and teachers
    who teach the subject. (By default every teacher may open the bank, so
    teachers are narrowed to their own subjects to keep the noise down.)"""
    from models import db, User
    from models.models.users import Teacher, TeacherSubjectAssignment
    from utils.access_control import subsection_for_endpoint
    mod, view_sub = subsection_for_endpoint('mock_jamb.bank_reports') or ('external_exams', 'mock_jamb_bank_view')
    _m, edit_sub = subsection_for_endpoint('mock_jamb.bank_report_resolve') or (mod, 'mock_jamb_bank_edit')
    out = set()
    try:
        teaches = {uid for (uid,) in db.session.query(Teacher.user_id)
                   .join(TeacherSubjectAssignment, TeacherSubjectAssignment.teacher_id == Teacher.id)
                   .filter(TeacherSubjectAssignment.subject_id == subject_id,
                           TeacherSubjectAssignment.is_active.isnot(False)).all()}
        for u in User.query.filter(User.is_active.is_(True)).all():
            role = (u.role or '').lower()
            if role in ('admin', 'super_admin'):
                out.add(u.id)
                continue
            pm = {}
            try:
                pm = u.permission_map or {}
            except Exception:
                pm = {}
            if pm:
                # granular staff: an explicit bank grant, or the whole module and they teach it
                if pm.get('%s.%s' % (mod, edit_sub)) or pm.get('%s.%s' % (mod, view_sub)):
                    out.add(u.id)
                elif pm.get(mod) and u.id in teaches:
                    out.add(u.id)
            elif u.id in teaches:
                out.add(u.id)
    except Exception:
        db.session.rollback()
    return sorted(out)


def tell_staff_about_report(row):
    """A student reported a question that had no open report yet: tell the
    staff who look after it (bell, website push and the staff app). One
    notification per question until it is closed, however many students
    report it after."""
    from models import db, QuestionReport, Subject
    import html as _html
    import re as _re
    if row is None or not row.student_id or row.question is None:
        return 0
    try:
        others = (QuestionReport.query.filter(QuestionReport.question_id == row.question_id,
                                              QuestionReport.status == 'open',
                                              QuestionReport.student_id.isnot(None),
                                              QuestionReport.id != row.id).count()) if row.id else \
                 (QuestionReport.query.filter(QuestionReport.question_id == row.question_id,
                                              QuestionReport.status == 'open',
                                              QuestionReport.student_id.isnot(None)).count())
    except Exception:
        return 0
    if others:
        return 0
    q = row.question
    subj = db.session.get(Subject, q.subject_id)
    from utils.mathtext import plain_preview
    text = plain_preview(q.question_text, 80)
    title = 'Question reported%s: %s' % (' (%s)' % subj.name if subj else '', row.reason_label)
    body = text + ((' — "%s"' % row.note[:120]) if row.note else '')
    from utils.notify import notify
    n = 0
    for uid in staff_for_reports(q.subject_id):
        if notify(title, body, '/mock-jamb/bank/reports', user_id=uid, category='question') is not None:
            n += 1
    return n


def open_report_count():
    from models import QuestionReport
    try:
        return (QuestionReport.query.with_entities(func.count(func.distinct(QuestionReport.question_id)))
                .filter(QuestionReport.status == 'open').scalar() or 0)
    except Exception:
        return 0


def grouped_reports(status='open', subject_id=None):
    """One entry per question: the question, its reports, reasons counted."""
    from sqlalchemy.orm import contains_eager
    from models import QuestionReport, MockJAMBQuestion as Q
    # the question comes in the same query (not one query per report)
    q = (QuestionReport.query.join(Q, Q.id == QuestionReport.question_id)
         .options(contains_eager(QuestionReport.question)).filter(QuestionReport.status == status))
    if subject_id:
        q = q.filter(Q.subject_id == subject_id)
    groups = {}
    done = status != 'open'
    order = (QuestionReport.resolved_at.desc(), QuestionReport.created_at.desc()) if done else (QuestionReport.created_at.desc(),)
    for r in q.order_by(*order).limit(2000).all():
        g = groups.setdefault(r.question_id, {'question': r.question, 'reports': [], 'reasons': {}, 'latest': r.created_at,
                                              'resolved': r.resolved_at})
        g['reports'].append(r)
        g['reasons'][r.reason_label] = g['reasons'].get(r.reason_label, 0) + 1
        if r.resolved_at and (g['resolved'] is None or r.resolved_at > g['resolved']):
            g['resolved'] = r.resolved_at
    ts = lambda t: t.timestamp() if t else 0
    if done:     # fixed / dismissed: the most recently closed first
        return sorted(groups.values(), key=lambda g: (-ts(g['resolved']), -ts(g['latest'])))
    return sorted(groups.values(), key=lambda g: (-len(g['reports']), -ts(g['latest'])))


def resolve_reports(question_id, status, by=None, tell=True, before=None):
    """Close a question's open reports (only those made up to ``before``, when
    given). When it was fixed, the students who reported it get a phone notice
    (a site path only) and a note on their study page."""
    from models import QuestionReport, local_now
    n, who = 0, set()
    rows = QuestionReport.query.filter_by(question_id=question_id, status='open')
    if before is not None:
        rows = rows.filter(QuestionReport.created_at <= before)
    for r in rows.all():
        r.status = status
        r.resolved_at = local_now()
        r.resolved_by = by
        if r.student_id:
            who.add(r.student_id)
        n += 1
    if status == 'fixed' and who and tell:
        try:
            from utils.study_remind import push_students
            push_students(sorted(who), 'A question you reported was fixed',
                          'Thanks for flagging it. It is back in your practice.', url='/exam/mock-jamb/study')
        except Exception:
            pass
        # The student app: once this is saved, run the app push straight away
        # (it would otherwise go with the next minute's pass).
        try:
            from flask import current_app
            from sqlalchemy import event
            from models import db
            from utils.app_push import student_push_now
            app = current_app._get_current_object()
            event.listen(db.session(), 'after_commit', lambda _s: student_push_now(app), once=True)
        except Exception:
            pass
    return n


def fixed_for(student, days=30, limit=5):
    """This student's reports fixed lately that they haven't been told about."""
    from models import QuestionReport, local_now
    import html as _html
    import re as _re
    try:
        rows = (QuestionReport.query.filter(QuestionReport.student_id == student.id, QuestionReport.status == 'fixed',
                                            QuestionReport.seen_at.is_(None),
                                            QuestionReport.resolved_at >= local_now() - timedelta(days=days))
                .order_by(QuestionReport.resolved_at.desc()).all())
    except Exception:
        from models import db
        db.session.rollback()
        return {'count': 0, 'items': []}
    items, seen = [], set()
    for r in rows:
        if r.question_id in seen:
            continue
        seen.add(r.question_id)
        from utils.mathtext import plain_preview
        text = plain_preview(r.question.question_text if r.question else '', 90)
        items.append({'id': r.id, 'question_id': r.question_id, 'question': text,
                      'reason': r.reason_label, 'when': r.resolved_at.strftime('%d %b') if r.resolved_at else ''})
    try:            # any reports lately: the list stays reachable after the note is read
        anyr = QuestionReport.query.filter(QuestionReport.student_id == student.id,
                                           QuestionReport.created_at >= local_now() - timedelta(days=180)).count()
    except Exception:
        anyr = 0
    return {'count': len(items), 'items': items[:limit], 'any': anyr}


def my_reports(student, days=180, limit=60):
    """The questions this student reported lately, newest first, one entry per
    question: fixed and checked ones in full (the corrected question, options,
    the right answer, the explanation), open ones as "being checked"."""
    from models import QuestionReport, local_now
    from utils.study import serialize
    try:
        rows = (QuestionReport.query.filter(QuestionReport.student_id == student.id,
                                            QuestionReport.created_at >= local_now() - timedelta(days=days))
                .order_by(QuestionReport.created_at.desc()).limit(500).all())
    except Exception:
        from models import db
        db.session.rollback()
        return []
    first = {}
    for r in rows:                      # newest report of each question
        if r.question_id not in first and r.question is not None:
            first[r.question_id] = r
    picked = list(first.values())[:limit]
    full = {x['id']: x for x in serialize([r.question for r in picked if r.status != 'open'], student,
                                          shuffle_options=False)} if picked else {}
    order = {'fixed': 0, 'open': 1, 'dismissed': 2}
    out = []
    for r in picked:
        st = r.status if r.status in order else 'open'
        out.append({'id': r.id, 'question_id': r.question_id, 'status': st, 'reason': r.reason_label,
                    'note': r.note or '', 'new': st == 'fixed' and r.seen_at is None,
                    'reported': r.created_at.strftime('%d %b') if r.created_at else '',
                    'resolved': r.resolved_at.strftime('%d %b') if r.resolved_at else '',
                    'q': full.get(r.question_id) if st != 'open' else
                         {'html': str(_question_html(r.question.question_text)), 'subject': ''}})
    out.sort(key=lambda x: (order[x['status']], not x['new']))
    return out


def _question_html(text):
    from utils.mathtext import question_html
    return question_html(text)


def mark_fixed_seen(student):
    from models import db, QuestionReport, local_now
    n = (QuestionReport.query.filter(QuestionReport.student_id == student.id, QuestionReport.status == 'fixed',
                                     QuestionReport.seen_at.is_(None))
         .update({QuestionReport.seen_at: local_now()}, synchronize_session=False))
    db.session.commit()
    return n


# ---- weekly effort leaderboard ----------------------------------------------
def week_start(today=None):
    from models import local_now
    today = today or local_now().date()
    return today - timedelta(days=today.weekday())         # Monday


def leaderboard_on():
    from utils.study import setting, SETTING_LEADERBOARD
    return bool(setting(SETTING_LEADERBOARD, False))


def leaderboard(student, today=None, top=10):
    """This week's effort in the student's class (every arm): questions answered
    plus 5 points for each Daily mix finished. Ranked by effort, not marks."""
    from datetime import datetime
    from models import db, StudyAnswer, StudyDaily
    cid, _aid = placement(student)
    if not cid:
        return None
    mates = class_students(cid)
    ids = [s.id for s in mates]
    if student.id not in ids:
        ids.append(student.id)
        mates.append(student)
    start = week_start(today)
    since = datetime.combine(start, datetime.min.time())
    answered = dict(db.session.query(StudyAnswer.student_id, func.count(StudyAnswer.id))
                    .filter(StudyAnswer.student_id.in_(ids), StudyAnswer.created_at >= since)
                    .group_by(StudyAnswer.student_id).all())
    dailies = dict(db.session.query(StudyDaily.student_id, func.count(StudyDaily.id))
                   .filter(StudyDaily.student_id.in_(ids), StudyDaily.day >= start,
                           StudyDaily.completed_at.isnot(None)).group_by(StudyDaily.student_id).all())
    rows = []
    for s in mates:
        pts = answered.get(s.id, 0) + 5 * dailies.get(s.id, 0)
        rows.append({'id': s.id, 'name': '%s %s.' % (s.first_name or '', (s.surname or ' ')[:1]),
                     'points': pts, 'answered': answered.get(s.id, 0), 'dailies': dailies.get(s.id, 0),
                     'me': s.id == student.id})
    rows.sort(key=lambda r: (-r['points'], r['name'].lower()))
    rank = 0
    last = None
    for k, r in enumerate(rows, 1):
        if r['points'] != last:
            rank, last = k, r['points']
        r['rank'] = rank
    me = next((r for r in rows if r['me']), None)
    shown = [r for r in rows[:top] if r['points'] > 0]
    return {'rows': shown, 'me': me, 'size': len(rows), 'week_of': start,
            'me_shown': any(r['me'] for r in shown)}


# ---- parent summary ---------------------------------------------------------
def parent_summary(student, today=None):
    """The last 7 days of study, for the parent portal and the weekly email."""
    from datetime import datetime
    from models import db, StudyAnswer, StudyDaily, Subject, local_now
    today = today or local_now().date()
    since_day = today - timedelta(days=6)
    since = datetime.combine(since_day, datetime.min.time())
    rows = (db.session.query(StudyAnswer.subject_id, StudyAnswer.is_correct, StudyAnswer.created_at)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= since).all())
    ever = rows or StudyAnswer.query.filter_by(student_id=student.id).first() is not None
    if not ever:
        return None
    days = {at.date() for _s, _ok, at in rows if at}
    per = {}
    for sid, ok, _at in rows:
        x = per.setdefault(sid, [0, 0])
        x[0] += 1 if ok else 0
        x[1] += 1
    n = len(rows)
    c = sum(1 for _s, ok, _a in rows if ok)
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(list(per) or [-1])).all()}
    weakest = None
    cand = [(round(100 * a / b), names.get(sid, '')) for sid, (a, b) in per.items() if b >= 5]
    if cand:
        acc, nm = min(cand)
        if acc < 70:
            weakest = {'name': nm, 'accuracy': acc}
    dailies = StudyDaily.query.filter(StudyDaily.student_id == student.id, StudyDaily.day >= since_day,
                                      StudyDaily.completed_at.isnot(None)).count()
    by_subject = sorted(({'name': names.get(sid, ''), 'answered': b, 'accuracy': round(100 * a / b)}
                         for sid, (a, b) in per.items()), key=lambda r: -r['answered'])
    proj = None
    try:
        from utils.study import projection
        p = projection(student)
        if p and p.get('ready'):
            proj = {'total': p['total'], 'out_of': p['out_of']}
    except Exception:
        proj = None
    return {'days': len(days), 'answered': n, 'accuracy': round(100 * c / n) if n else None,
            'weakest': weakest, 'dailies': dailies, 'subjects': by_subject, 'projection': proj,
            'from': since_day, 'to': today}


def summary_text(student, s):
    name = student.first_name or student.full_name
    if not s['answered']:
        return (f"{name} did not study past questions in the school portal this week. "
                "A few minutes a day on the Daily mix helps a lot before JAMB.")
    parts = [f"{name} studied on {s['days']} of the last 7 days: {s['answered']} past questions, "
             f"{s['accuracy']}% correct."]
    if s['dailies']:
        parts.append(f"Daily mix finished {s['dailies']} time{'s' if s['dailies'] != 1 else ''}.")
    if s['weakest']:
        parts.append(f"Needs most work: {s['weakest']['name']} ({s['weakest']['accuracy']}%).")
    if s['projection']:
        parts.append(f"Projected JAMB score: about {s['projection']['total']} of {s['projection']['out_of']}.")
    return ' '.join(parts)


WEEK_FROM_HOUR = 17          # Sunday's summary goes out from 5 pm (school time)


def week_report_day(now=None):
    """The Sunday whose summary the student should see now (Sunday from 5 pm
    to Tuesday night), else None."""
    from models import local_now
    now = now or local_now()
    d = now.date()
    if d.weekday() == 6 and now.hour >= WEEK_FROM_HOUR:
        return d
    if d.weekday() in (0, 1):
        return d - timedelta(days=d.weekday() + 1)
    return None


def student_week_text(s):
    """The student's own weekly summary (second person), from parent_summary."""
    if not s['answered']:
        return "You didn't practise past questions this week. Ten minutes on the Daily mix tomorrow is a great restart."
    parts = ["You studied on %d of the last 7 days: %d questions, %d%% correct." % (s['days'], s['answered'], s['accuracy'])]
    if s['dailies']:
        parts.append("Daily mix finished %d time%s." % (s['dailies'], '' if s['dailies'] == 1 else 's'))
    if s.get('focus'):
        parts.append(s['focus'])
    elif s['weakest']:
        parts.append("Work on %s next (%d%%)." % (s['weakest']['name'], s['weakest']['accuracy']))
    if s['projection']:
        parts.append("Projected JAMB score: about %d." % s['projection']['total'])
    return ' '.join(parts)


def run_weekly_student_summary(app, now=None):
    """Sunday from 5 pm: send each student with reminders on a device their
    own week of study (Web Push). The app shows the same summary from the
    updates feed. Runs once per Sunday across all workers. Never raises."""
    from models import db, local_now, SchoolSettings
    now = now or local_now()
    day = now.date()
    if day.weekday() != 6 or now.hour < WEEK_FROM_HOUR or SchoolSettings.get('last_study_week_push') == day.isoformat():
        return 0
    SchoolSettings.set('last_study_week_push', day.isoformat(), 'string', 'Last Sunday the weekly study summary was sent')
    sent = 0
    try:
        from models import Student, StudentPushSubscription
        from utils.study_remind import available, push_students
        if not available(app):
            return 0
        ids = [i for (i,) in db.session.query(StudentPushSubscription.student_id).distinct().all()]
        for st in Student.query.filter(Student.id.in_(ids or [-1]), Student.is_active.isnot(False),
                                       Student.deleted_at.is_(None)).all():
            s = parent_summary(st, day)
            if s:
                try:                       # the JAMB subject that needs most work, for the week ahead
                    from utils.study_coach import focus_line, focus_subject
                    s['focus'] = focus_line(focus_subject(st, day))
                except Exception:
                    db.session.rollback()
            if s and push_students([st.id], 'Your study this week', student_week_text(s),
                                   '/exam/mock-jamb/study/progress', app=app):
                sent += 1
    except Exception:
        try:
            app.logger.exception('weekly student summary failed')
        except Exception:
            pass
    return sent


def run_weekly_parent_summary(app, today=None, force=False):
    """Once a week (from Sunday), email each parent with an email address a
    summary of their child's study. Opt in via the automation center
    (``study_parent_weekly``). Never raises."""
    from utils import automations
    from models import local_now
    today = today or local_now().date()
    if not force and (today.weekday() != 6 or not automations.is_enabled('study_parent_weekly')):
        return 0
    sent = 0
    try:
        from models import db, Student, StudyAnswer, ParentContact
        from utils.mailer import send_email, is_configured
        if not is_configured():
            return 0
        sids = [i for (i,) in db.session.query(func.distinct(StudyAnswer.student_id)).all()]
        for st in Student.query.filter(Student.id.in_(sids or [-1]), Student.is_active.isnot(False),
                                       Student.deleted_at.is_(None)).all():
            s = parent_summary(st, today)
            if not s:
                continue
            emails = [p.email for p in ParentContact.query.filter_by(student_id=st.id).all() if p.email]
            if not emails:
                continue
            body = summary_text(st, s) + '\n\nSee more in the parent portal.'
            if send_email(emails, f"{st.first_name}'s study this week", body):
                sent += 1
    except Exception:
        try:
            app.logger.exception('weekly study summary failed')
        except Exception:
            pass
    return sent


# ---- AI "why?" explanations --------------------------------------------------
AI_DAILY_LIMIT = 30                     # new explanations per student per day (cached ones are free)
_ai_counts = {}
_ai_lock = threading.Lock()


def ai_on():
    from utils.study import setting, SETTING_AI
    if not setting(SETTING_AI, False):
        return False
    cfg = _ai_cfg()
    return cfg['installed'] and cfg['has_key']


def _ai_cfg():
    from utils.waec_ocr import _vision_config
    from utils.study import setting, SETTING_AI_MODEL, AI_MODELS
    cfg = dict(_vision_config())
    m = (setting(SETTING_AI_MODEL, '') or '').strip()
    cfg['model'] = m if m in dict(AI_MODELS) else AI_MODELS[0][0]
    return cfg


def _ai_allowed(student_id, today):
    with _ai_lock:
        k = (student_id, today)
        for old in [x for x in _ai_counts if x[1] != today]:
            _ai_counts.pop(old, None)
        if _ai_counts.get(k, 0) >= AI_DAILY_LIMIT:
            return False
        _ai_counts[k] = _ai_counts.get(k, 0) + 1
        return True


def _image_block(url):
    import base64
    import os
    from flask import current_app
    if not url:
        return None
    if url.startswith('https://'):
        return {'type': 'image', 'source': {'type': 'url', 'url': url}}
    if url.startswith('/static/'):
        path = os.path.normpath(os.path.join(current_app.static_folder, url[len('/static/'):].split('?')[0]))
        if not path.startswith(os.path.normpath(current_app.static_folder)) or not os.path.isfile(path):
            return None
        ext = path.rsplit('.', 1)[-1].lower()
        mt = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'gif': 'image/gif',
              'webp': 'image/webp'}.get(ext)
        if not mt or os.path.getsize(path) > 4_000_000:
            return None
        with open(path, 'rb') as fh:
            return {'type': 'image', 'source': {'type': 'base64', 'media_type': mt,
                                                'data': base64.b64encode(fh.read()).decode()}}
    return None


def _prompt(q, subject_name):
    from utils.mathtext import strip_underline
    lines = [f"This is a {q.exam_body or 'JAMB'} {subject_name} past question"
             + (f" ({q.exam_year})" if q.exam_year else '') + '.']
    if q.passage is not None and q.passage.body:
        lines.append('Passage:\n' + strip_underline(q.passage.body)[:4000])
    lines.append('Question:\n' + (q.question_text or ''))
    for L, v in q.options:
        if v:
            lines.append(f'{L}. {v}')
    lines.append(f'The answer key says: {(q.correct_option or "").upper()}')
    lines.append(
        "Text marked [u]...[/u] is underlined and [b]...[/b] is bold in the original. "
        "Write a short explanation for a Nigerian secondary-school student preparing for JAMB: why the "
        "key is right, and the common mistake behind the most tempting wrong option. Keep it under 120 "
        "words, plain sentences, no headings; for maths use \\( ... \\) LaTeX. First check the key "
        "yourself. If the answer depends on a novel, play, poem, passage or other text you were not given "
        "and cannot recall with certainty, do not guess: set needs_text to true. Reply with ONLY a JSON "
        'object: {"needs_text": true or false, "key_ok": true or false, '
        '"answer": "<the letter you think is right>", "explanation": "<your explanation of the right answer>"}')
    return '\n\n'.join(lines)


def _parse(text):
    import re
    m = re.search(r'\{.*\}', text or '', re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def is_novel(question):
    """A question on JAMB's recommended novel (or another set text): the AI has
    not read it, so it must not explain one."""
    return (question.section or '') == 'novel'


def explain(question, student=None, today=None):
    """{'html', 'ai', 'flagged'} or {'error': code}. Uses a saved explanation
    when there is one; otherwise asks Claude once and saves it for everyone.
    When the AI thinks the key is wrong, nothing is saved: a report goes to
    staff instead."""
    from models import db, Subject, local_now
    from utils.mathtext import question_html
    if question.question_type == 'theory':
        return {'error': 'theory'}
    if is_novel(question) and question.explanation_source == 'ai':
        question.explanation, question.explanation_source = None, None     # an old guess
        db.session.commit()
    if question.explanation:
        return {'html': str(question_html(question.explanation)), 'ai': question.explanation_source == 'ai'}
    if is_novel(question):
        return {'error': 'novel'}
    if not ai_on():
        return {'error': 'off'}
    today = today or local_now().date()
    if student is not None and not _ai_allowed(student.id, today):
        return {'error': 'limit'}
    cfg = _ai_cfg()
    subj = db.session.get(Subject, question.subject_id)
    content = []
    img = _image_block(question.image_url or (question.passage.image_url if question.passage is not None else None))
    if img:
        content.append(img)
    content.append({'type': 'text', 'text': _prompt(question, subj.name if subj else '')})
    try:
        import anthropic
        from utils.ai_tag_params import create
        client = anthropic.Anthropic(api_key=cfg['key'])
        resp = create(client, cfg['model'], 700, messages=[{'role': 'user', 'content': content}])
        text = ''.join(getattr(b, 'text', '') for b in (resp.content or []))
    except Exception:
        return {'error': 'failed'}
    obj = _parse(text)
    if obj and obj.get('needs_text'):
        return {'error': 'needs_text'}
    if not obj or not (obj.get('explanation') or '').strip():
        return {'error': 'failed'}
    key = (question.correct_option or '').upper()
    said = (obj.get('answer') or '').strip().upper()[:1]
    if obj.get('key_ok') is False or (said and said != key):
        report(None, question, 'wrong_answer',
               f"AI check: the answer looks like {said or '?'}, not {key}. "
               + (obj.get('explanation') or '')[:380])
        db.session.commit()
        return {'error': 'disputed'}
    from utils.mathtext import keep_pictures
    question.explanation = keep_pictures(question.explanation, obj['explanation'].strip()[:3000])
    question.explanation_source = 'ai'
    db.session.commit()
    from utils.answer_ai import _calc_follow
    _calc_follow([question])        # calculation questions: rewritten in the calculation layout
    return {'html': str(question_html(question.explanation)), 'ai': True}
