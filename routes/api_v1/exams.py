"""School CBT tests and Mock JAMB sittings for the mobile app.

Every rule comes from the website's own helpers (routes.cbt /
utils.mock_jamb_sitting): who may sit, the server-side deadline, the shuffle
per attempt, grading and when answers may be reviewed. Question and option
text is sent as the same sanitised HTML the website shows; the app renders it
(with MathJax) in a web view whose base address is the school's site, so
figures under /static load as they do on the website.
"""
import random

from flask import g, jsonify, request
from sqlalchemy.exc import IntegrityError

from routes.api_v1 import api_v1_bp, api_error, body, student_required


def _abs(url):
    if url and url.startswith('/'):
        return request.host_url.rstrip('/') + url
    return url or None


def _answers_map(data, letters='ABCD'):
    raw = data.get('answers') if isinstance(data.get('answers'), dict) else {}
    out = {}
    for k, v in raw.items():
        try:
            qid = int(k)
        except (TypeError, ValueError):
            continue
        opt = str(v or '').strip().upper()
        out[qid] = opt if opt in letters else None
    return out


# =================================================================== CBT ===

def _cbt_row(e, att):
    from utils.mock_jamb_sitting import is_calculation_subject
    state, msg = e.access_state()
    subject = e.subject.name if getattr(e, 'subject', None) else ''
    return {'id': e.id, 'title': e.title, 'subject': subject,
            'calculator': bool(subject and is_calculation_subject(subject)),   # Maths, Physics … get the JAMB calculator
            'date': e.exam_date.isoformat() if e.exam_date else None, 'window': e.window_label,
            'duration_minutes': e.duration_minutes or 30, 'questions': e.question_count,
            'needs_password': bool(e.access_password), 'instructions': e.instructions or '',
            'state': state, 'message': msg,
            'status': att.status if att else None,
            'score': att.score if att is not None and att.status == 'Submitted' else None,
            'total': att.total if att is not None and att.status == 'Submitted' else None}


@api_v1_bp.route('/cbt/exams')
@student_required
def cbt_exams():
    """Today's published tests for the student's class (as on the website)."""
    from models import CBTExam, CBTAttempt
    from routes.cbt import _active_term, _student_placement
    from utils import timeutil
    st = g.api_student
    class_id, arm_id = _student_placement(st.id, _active_term())
    rows = []
    if class_id:
        q = CBTExam.query.filter(CBTExam.is_published.is_(True), CBTExam.exam_date == timeutil.today(),
                                 CBTExam.class_id == class_id)
        q = q.filter((CBTExam.arm_id.is_(None)) | (CBTExam.arm_id == arm_id))
        for e in q.order_by(CBTExam.start_time, CBTExam.title).all():
            att = CBTAttempt.query.filter_by(exam_id=e.id, student_id=st.id).first()
            rows.append(_cbt_row(e, att))
    return jsonify(exams=rows, has_class=bool(class_id))


def _cbt_exam_for(exam_id):
    from models import db, CBTExam
    from routes.cbt import _student_can_access
    exam = db.session.get(CBTExam, exam_id)
    if exam is None or not exam.is_published or not _student_can_access(g.api_student, exam):
        return None
    return exam


@api_v1_bp.route('/cbt/<int:exam_id>/start', methods=['POST'])
@student_required
def cbt_start(exam_id):
    from models import db, CBTAttempt
    from routes.cbt import _record_login_event
    from utils import timeutil
    st = g.api_student
    exam = _cbt_exam_for(exam_id)
    if exam is None:
        return api_error('This test is not available for your class.', 404, 'not_available')
    att = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=st.id).first()
    if att and att.status in ('Submitted', 'Submitting'):
        return jsonify(status='submitted')
    state, msg = exam.access_state()
    if state != 'open' and not (att and att.status == 'In progress'):
        return api_error(f'This test is not open right now — {msg}.', 409, 'closed')
    if att is None:
        pw = str(body().get('password') or '').strip()
        if pw != (exam.access_password or ''):
            return api_error('Incorrect exam password.', 403, 'bad_password')
        att = CBTAttempt(exam_id=exam.id, student_id=st.id, started_at=timeutil.now(),
                         total=exam.total_marks, last_seen=timeutil.now(),
                         ip_address=(request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:50],
                         user_agent=('EduSyncra app ' + (request.headers.get('User-Agent') or ''))[:255])
        db.session.add(att)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            att = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=st.id).first()
        _record_login_event(st, event='start', exam_id=exam.id)
    return jsonify(status='started')


@api_v1_bp.route('/cbt/<int:exam_id>/paper')
@student_required
def cbt_paper(exam_id):
    """Questions in this attempt's order with shuffled options (labels A–D,
    values the original letters, exactly as the website), saved picks and the
    seconds left on the server clock. No answer key."""
    from models import CBTAttempt, CBTQuestion
    from routes.cbt import _deadline, _finalize, OFFLINE_GRACE_SECONDS
    from utils import timeutil
    from utils.latex_wrap import cbt_html, normalize as wrap_bare
    st = g.api_student
    exam = _cbt_exam_for(exam_id)
    if exam is None:
        return api_error('This test is not available for your class.', 404, 'not_available')
    att = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=st.id).first()
    if att is None:
        return api_error('Start the test first.', 409, 'not_started')
    if att.status in ('Submitted', 'Submitting'):
        return jsonify(status='submitted')
    remaining = int((_deadline(att, exam) - timeutil.now()).total_seconds())
    if remaining <= -OFFLINE_GRACE_SECONDS:
        _finalize(att, exam)
        return jsonify(status='submitted')
    questions = exam.questions.order_by(CBTQuestion.order, CBTQuestion.id).all()
    if exam.shuffle:
        random.Random(att.id).shuffle(questions)
    out = []
    for q in questions:
        opts = [(letter, text) for letter, text in q.options if text]
        if exam.shuffle:
            random.Random(att.id * 1009 + q.id).shuffle(opts)
        out.append({'id': q.id, 'html': str(cbt_html(q.question_text)), 'image': _abs(q.image_url),
                    'options': [{'label': 'ABCD'[i], 'value': orig, 'html': str(cbt_html(wrap_bare(text)))}
                                for i, (orig, text) in enumerate(opts)]})
    saved = {str(a.question_id): a.selected_option for a in att.answers if a.selected_option}
    limit = exam.violation_limit if exam.violation_limit is not None else 3
    return jsonify(status='in_progress', exam=_cbt_row(exam, att), questions=out, saved=saved,
                   remaining=max(remaining, 0), strict=bool(exam.strict_mode),
                   violations=att.violations or 0, max_violations=limit)


def _cbt_live_attempt(exam_id):
    from models import db, CBTAttempt, CBTExam
    from routes.cbt import _past_deadline, _finalize
    att = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=g.api_student.id).first()
    if att is None or att.status in ('Submitted', 'Submitting'):
        return None, None, api_error('This test is already submitted.', 409, 'submitted')
    exam = db.session.get(CBTExam, exam_id)
    if exam is not None and _past_deadline(att, exam):
        _finalize(att, exam)
        return None, None, api_error('Time is up — your test was submitted.', 409, 'expired')
    return att, exam, None


def _cbt_save(att, exam_id, answers):
    from models import db, CBTAnswer
    from routes.cbt import _exam_answer_key
    key = _exam_answer_key(exam_id)
    existing = {a.question_id: a for a in att.answers}
    n = 0
    for qid, sel in answers.items():
        if qid not in key:
            continue
        ans = existing.get(qid)
        if ans is None:
            ans = CBTAnswer(attempt_id=att.id, question_id=qid)
            db.session.add(ans)
            existing[qid] = ans
        ans.selected_option = sel
        ans.is_correct = (sel == key[qid])
        n += 1
    if n:
        db.session.commit()
    return n


@api_v1_bp.route('/cbt/<int:exam_id>/answers', methods=['POST'])
@student_required
def cbt_answers(exam_id):
    att, _exam, err = _cbt_live_attempt(exam_id)
    if err is not None:
        return err
    return jsonify(ok=True, saved=_cbt_save(att, exam_id, _answers_map(body())))


@api_v1_bp.route('/cbt/<int:exam_id>/flag', methods=['POST'])
@student_required
def cbt_flag(exam_id):
    """The app left the foreground during a strict test (counts like a tab
    switch on the website)."""
    from models import db, CBTAttempt, CBTExam, CBTViolation
    from routes.cbt import _COUNTING_TYPES, _finalize
    from utils import timeutil
    att = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=g.api_student.id).first()
    if att is None or att.status != 'In progress':
        return api_error('No test in progress.', 400, 'not_active')
    exam = db.session.get(CBTExam, exam_id)
    d = body()
    vtype = str(d.get('type') or 'tab_switch').strip()[:30]
    try:
        away = max(int(d.get('away') or 0), 0)
    except (TypeError, ValueError):
        away = 0
    paused = bool(att.paused_until and timeutil.now() < att.paused_until)
    counts = (vtype in _COUNTING_TYPES) and not paused
    db.session.add(CBTViolation(attempt_id=att.id, vtype=vtype, away_seconds=away, counted=counts,
                                detail=(str(d.get('detail') or '')[:450] or None)))
    if counts:
        att.violations = (att.violations or 0) + 1
    att.last_seen = timeutil.now()
    db.session.commit()
    limit = exam.violation_limit if exam.violation_limit is not None else 3
    over = counts and bool(limit) and att.violations >= limit
    if over:
        _finalize(att, exam)
    return jsonify(ok=True, violations=att.violations, max=limit, counted=counts, autosubmit=over)


@api_v1_bp.route('/cbt/<int:exam_id>/submit', methods=['POST'])
@student_required
def cbt_submit(exam_id):
    from models import db, CBTAttempt, CBTExam
    from routes.cbt import _past_deadline, _finalize
    att = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=g.api_student.id).first()
    if att is None:
        return api_error('No test to submit.', 404, 'not_started')
    exam = db.session.get(CBTExam, exam_id)
    if att.status not in ('Submitted', 'Submitting'):
        if not _past_deadline(att, exam):          # late picks are ignored, as on the website
            _cbt_save(att, exam_id, _answers_map(body()))
        _finalize(att, exam)
    return cbt_result(exam_id)


@api_v1_bp.route('/cbt/<int:exam_id>/result')
@student_required
def cbt_result(exam_id):
    from models import db, CBTAttempt, CBTExam
    from routes.cbt import _finalize, _review_rows
    from utils import timeutil
    from utils.latex_wrap import cbt_html
    att = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=g.api_student.id).first()
    exam = db.session.get(CBTExam, exam_id)
    if att is None or exam is None:
        return api_error('No result.', 404, 'none')
    if att.status == 'Submitting':
        if att.submitted_at and (timeutil.now() - att.submitted_at).total_seconds() > 60:
            _finalize(att, exam)
        else:
            return jsonify(status='grading')
    if att.status != 'Submitted':
        return api_error('This test is not submitted yet.', 409, 'in_progress')
    rows = []
    for r in _review_rows(exam, att):
        q = r['q']
        rows.append({'id': q.id, 'html': str(cbt_html(q.question_text)), 'image': _abs(q.image_url),
                     'options': [{'value': L, 'html': str(cbt_html(t))} for L, t in q.options if t],
                     'selected': r['selected'], 'correct': q.correct_option, 'is_correct': r['is_correct']})
    return jsonify(status='submitted', exam=_cbt_row(exam, att), score=att.score, total=att.total,
                   raw_score=att.raw_score, raw_total=att.raw_total, review=rows)


# ============================================================= Mock JAMB ===

def _mock_guard(exam_id):
    """(exam, None) when the student may sit it, else (None, error)."""
    from models import db, MockJAMBExam
    from utils.mock_jamb_sitting import student_eligible
    st = g.api_student
    exam = db.session.get(MockJAMBExam, exam_id)
    if (exam is None or not exam.is_published or not exam.is_active
            or (exam.branch_id and st.branch_id and exam.branch_id != st.branch_id)
            or not student_eligible(exam, st)):
        return None, api_error('This mock is not open for you.', 404, 'not_available')
    return exam, None


@api_v1_bp.route('/mock/exams')
@student_required
def mock_exams():
    from models import MockJAMBExam, MockJAMBAttempt
    from routes.mock_jamb import _portal_record
    from utils.mock_jamb_sitting import (candidate_subject_ids_from_pool, exam_subject_pool,
                                         eligible_class_ids, _exam_owns_questions)
    from routes.cbt import _student_placement
    from utils.helpers import get_active_term
    st = g.api_student
    exams = (MockJAMBExam.query.filter_by(is_published=True, is_active=True)
             .order_by(MockJAMBExam.exam_date.desc()).all())
    exams = [e for e in exams if not (e.branch_id and st.branch_id and e.branch_id != st.branch_id)]
    try:
        class_id, _arm = _student_placement(st.id, get_active_term())
    except Exception:
        class_id = None
    rows, pools = [], {}
    atts = {a.mock_exam_id: a for a in MockJAMBAttempt.query.filter(
        MockJAMBAttempt.student_id == st.id,
        MockJAMBAttempt.mock_exam_id.in_([e.id for e in exams] or [-1])).all()}
    for e in exams:
        ids = eligible_class_ids(e)
        if ids and class_id is not None and class_id not in ids:
            continue
        key = e.id if _exam_owns_questions(e) else 'bank'
        if key not in pools:
            pools[key] = exam_subject_pool(e)
        subj_ids, subjects = pools[key]
        subs = candidate_subject_ids_from_pool(subj_ids, subjects, st)
        if not subs:
            continue
        att = atts.get(e.id)
        rows.append({'id': e.id, 'name': e.display_name, 'date': e.exam_date.isoformat() if e.exam_date else None,
                     'duration_minutes': e.duration_minutes or 120, 'subjects': len(subs),
                     'description': e.description or '',
                     'submitted': bool(att and att.status == 'Submitted'),
                     'in_progress': bool(att and att.status != 'Submitted'),
                     'score': att.total_score if att and att.status == 'Submitted' else None})
    rec = _portal_record(st)
    record = None
    if rec:
        record = {'items': [{'name': i['name'], 'date': i['date'].isoformat() if i['date'] else None,
                             'total': i['total'], 'max': i['max'], 'exam_id': i['exam_id'],
                             'online': i['online'], 'subjects': i['subjects']} for i in rec['items']],
                  'best': rec['best']['total'], 'last': rec['last']['total'], 'change': rec['change']}
    return jsonify(exams=rows, record=record)


@api_v1_bp.route('/mock/<int:exam_id>/start', methods=['POST'])
@student_required
def mock_start(exam_id):
    """Start or resume: the candidate's drawn paper, saved picks and seconds
    left (server clock)."""
    from models import db, MockJAMBAttempt
    from utils.mathtext import question_html
    from utils.mock_jamb_sitting import (sitting_payload, subject_ids_for_attempt, auto_submit_expired,
                                         is_calculation_subject)
    st = g.api_student
    exam, err = _mock_guard(exam_id)
    if err is not None:
        return err
    att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=st.id).first()
    subject_ids = subject_ids_for_attempt(exam, st, att)
    if not subject_ids:
        return api_error('You have no subjects to sit in this mock.', 409, 'no_subjects')
    auto_submit_expired(exam=exam, student=st)
    if att and (att.status == 'Submitted' or att.submitted_at):
        return jsonify(status='submitted')
    if att is None:
        att = MockJAMBAttempt(mock_exam_id=exam.id, student_id=st.id,
                              duration_minutes=exam.duration_minutes or 120)
        db.session.add(att)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=st.id).first()
    payload = sitting_payload(exam, subject_ids, att)
    from utils.timeutil import server_now      # started_at is written with the server clock
    elapsed = (server_now() - att.started_at).total_seconds() if att.started_at else 0
    remaining = max(0, int((att.duration_minutes or 120) * 60 - elapsed))

    def qd(d):
        q = d['q']
        return {'id': q.id, 'html': str(question_html(q.question_text)), 'image': _abs(q.image_url),
                'options': [{'label': 'ABCDE'[i], 'value': L, 'html': str(question_html(t))}
                            for i, (L, t) in enumerate(d['options'])]}
    subjects = []
    for s in payload:
        subj = s['subject']
        items = []
        for grp in s['groups']:
            p = grp['passage']
            items.append({'passage': {'title': p.title or '', 'kind': p.kind_label if p.title else '',
                                      'html': str(question_html(p.body)), 'image': _abs(p.image_url)},
                          'questions': [qd(x) for x in grp['questions']]})
        for x in s['standalone']:
            items.append({'passage': None, 'questions': [qd(x)]})
        subjects.append({'id': subj.id if subj else None, 'name': subj.name if subj else '',
                         'calculator': bool(subj and is_calculation_subject(subj.name)),
                         'count': s['count'], 'items': items})
    _sess = db.session()
    _sess.expire_on_commit = False
    try:
        db.session.commit()                 # keep the freshly drawn paper on the attempt
    except Exception:
        db.session.rollback()
    finally:
        _sess.expire_on_commit = True
    saved = {str(a.question_id): a.selected_option for a in att.answers if a.selected_option}
    return jsonify(status='in_progress', exam={'id': exam.id, 'name': exam.display_name,
                                               'duration_minutes': att.duration_minutes or 120},
                   subjects=subjects, saved=saved, remaining=remaining)


@api_v1_bp.route('/mock/<int:exam_id>/answers', methods=['POST'])
@student_required
def mock_answers(exam_id):
    from models import db, MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion
    from utils.mock_jamb_sitting import _pool_condition, attempt_expired
    exam, err = _mock_guard(exam_id)
    if err is not None:
        return err
    att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=g.api_student.id).first()
    if att is None or att.status == 'Submitted' or att.submitted_at:
        return api_error('This mock is already submitted.', 409, 'submitted')
    if attempt_expired(att):
        return api_error('Time is up.', 409, 'expired')
    norm = {k: v for k, v in _answers_map(body(), 'ABCDE').items() if v}
    if not norm:
        return jsonify(ok=True, saved=0)
    qs = {q.id: q for q in MockJAMBQuestion.query.filter(
        MockJAMBQuestion.id.in_(list(norm)), _pool_condition(MockJAMBQuestion, exam)).all()}
    existing = {a.question_id: a for a in MockJAMBAnswer.query.filter(
        MockJAMBAnswer.attempt_id == att.id, MockJAMBAnswer.question_id.in_(list(norm))).all()}
    n = 0
    for qid, opt in norm.items():
        q = qs.get(qid)
        if q is None:
            continue
        ans = existing.get(qid)
        if ans is None:
            ans = MockJAMBAnswer(attempt_id=att.id, question_id=qid)
            db.session.add(ans)
        ans.selected_option = opt
        ans.is_correct = (opt == (q.correct_option or '').upper())
        n += 1
    db.session.commit()
    return jsonify(ok=True, saved=n)


@api_v1_bp.route('/mock/<int:exam_id>/submit', methods=['POST'])
@student_required
def mock_submit(exam_id):
    from models import MockJAMBAttempt
    from utils.mock_jamb_sitting import grade_attempt, attempt_expired
    att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=g.api_student.id).first()
    if att is None:
        return api_error('No attempt to submit.', 404, 'not_started')
    if att.status not in ('Submitted', 'Submitting'):
        if body().get('answers') and not attempt_expired(att):
            resp = mock_answers(exam_id)
            if resp.status_code >= 400:
                return resp
        grade_attempt(att)
    return mock_result(exam_id)


@api_v1_bp.route('/mock/<int:exam_id>/result')
@student_required
def mock_result(exam_id):
    from models import db, MockJAMBAttempt, MockJAMBExam, MockJAMBResult
    from routes.mock_jamb import _portal_done_stats
    from utils.mock_jamb_sitting import grade_attempt
    from utils import timeutil
    st = g.api_student
    exam = db.session.get(MockJAMBExam, exam_id)
    att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=st.id).first() if exam else None
    if att is None:
        return api_error('No result.', 404, 'none')
    if att.status == 'Submitting':
        if att.submitted_at and (timeutil.now() - att.submitted_at).total_seconds() > 60:
            grade_attempt(att)
        else:
            return jsonify(status='grading')
    if att.status != 'Submitted':
        return api_error('This mock is not submitted yet.', 409, 'in_progress')
    res = MockJAMBResult.query.filter_by(student_id=st.id, mock_exam_id=exam_id).first()
    stats, prev = _portal_done_stats(exam, st, att)
    return jsonify(status='submitted', exam={'id': exam.id, 'name': exam.display_name},
                   total=res.total_score if res else att.total_score,
                   subjects=res.subjects_list if res else [], stats=stats, previous=prev,
                   can_review=exam.answers_visible())


@api_v1_bp.route('/mock/<int:exam_id>/review')
@student_required
def mock_review(exam_id):
    """One subject of the submitted paper with picks, answers and explanations
    (only when the mock allows answers to be seen)."""
    from models import db, MockJAMBAttempt, MockJAMBExam
    from utils.mathtext import question_html
    from utils.mock_jamb_sitting import sitting_payload, subject_ids_for_attempt
    st = g.api_student
    exam = db.session.get(MockJAMBExam, exam_id)
    att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=st.id).first() if exam else None
    if att is None or att.status != 'Submitted':
        return api_error('Submit the mock first.', 409, 'not_submitted')
    if not exam.answers_visible():
        return api_error('Your teacher will open the answers for this mock later.'
                         if exam.review_mode == 'closed' else 'Answers for this mock are not shown.',
                         403, 'hidden')
    subject_ids = subject_ids_for_attempt(exam, st, att)
    sid = request.args.get('s', type=int)
    if sid not in subject_ids:
        sid = subject_ids[0] if subject_ids else None
    if sid is None:
        return jsonify(subjects=[], rows=[])
    payload = sitting_payload(exam, [sid], att)[0]
    picks = {a.question_id: (a.selected_option or None) for a in att.answers}
    rows = []

    def row(d, passage=None):
        q = d['q']
        pick, right = picks.get(q.id), (q.correct_option or '').upper()
        rows.append({'n': len(rows) + 1, 'id': q.id, 'html': str(question_html(q.question_text)),
                     'image': _abs(q.image_url),
                     'passage': ({'title': passage.title or '', 'html': str(question_html(passage.body))}
                                 if passage is not None else None),
                     'options': [{'label': 'ABCDE'[i], 'value': L, 'html': str(question_html(t)),
                                  'pick': L == pick, 'right': L == right}
                                 for i, (L, t) in enumerate(d['options'])],
                     'state': 'skipped' if not pick else ('correct' if pick == right else 'wrong'),
                     'explanation': str(question_html(q.explanation)) if q.explanation else ''})
    for grp in payload['groups']:
        for d in grp['questions']:
            row(d, grp['passage'])
    for d in payload['standalone']:
        row(d)
    db.session.expire(att, ['paper'])
    from models import Subject
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(subject_ids)).all()}
    return jsonify(subject_id=sid, subjects=[{'id': i, 'name': names.get(i, '')} for i in subject_ids],
                   rows=rows)
