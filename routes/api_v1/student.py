"""Student home, results (scratch-card gated), timetable and notices."""
from flask import g, jsonify, request, send_file

from routes.api_v1 import api_v1_bp, api_error, body, student_required

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']


# ---------------------------------------------------------------- helpers ---

def _enrollment(student_id, term):
    from models import StudentEnrollment, ClassArmAssignment
    if term is None:
        return None
    return (StudentEnrollment.query
            .join(ClassArmAssignment,
                  StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
            .filter(StudentEnrollment.student_id == student_id,
                    StudentEnrollment.is_active.is_(True),
                    ClassArmAssignment.term_id == term.id).first())


def _term_dict(t):
    return {'id': t.id, 'name': t.name, 'session': t.session.name if t.session else '',
            'full_name': t.full_name if t.session else t.name, 'active': bool(t.is_active),
            'published': bool(t.results_published)}


def _unlocked(student_id, term_id):
    """Same rule as the parent portal: a term stays open for a student once a
    scratch card has unlocked it (on the website, the parent portal or here)."""
    from models import ResultCheckLog
    return ResultCheckLog.query.filter_by(student_id=student_id, term_id=term_id,
                                          success=True).first() is not None


def _num(v):
    if v is None:
        return None
    try:
        f = float(v)
        return int(f) if f == int(f) else round(f, 2)
    except (TypeError, ValueError):
        return None


def _report_json(report):
    ts = report.get('term_summary')
    subjects = []
    for row in report.get('subjects') or []:
        subj = row.get('subject')
        subjects.append({
            'subject': getattr(subj, 'name', '') or '',
            'short': getattr(subj, 'short_name', '') or '',
            'teacher': row.get('teacher') or '',
            'cells': [_num(c) for c in row.get('cells') or []],
            'total': _num(row.get('total')),
            'grade': row.get('grade') or '-',
            'remark': row.get('remark') or '-',
        })
    pos = None
    if ts is not None:
        pos = ts.position_in_arm or ts.position_in_class
    return {
        'columns': [c.get('label') for c in report.get('columns') or []],
        'subjects': subjects,
        'total_score': _num(report.get('total_score')),
        'scores_obtainable': _num(report.get('scores_obtainable')),
        'average': _num(report.get('average')),
        'average_pct': _num(report.get('average_pct')),
        'overall_grade': report.get('overall_grade') or '-',
        'result_status': report.get('result_status') or '',
        'subjects_passed': report.get('subjects_passed'),
        'subjects_failed': report.get('subjects_failed'),
        'total_subjects': report.get('total_subjects'),
        'position': pos,
        'no_in_class': report.get('no_in_class'),
        'attendance': {
            'days_present': report.get('attendance_days_present'),
            'days_opened': report.get('attendance_days_opened'),
            'pct': _num(report.get('attendance_pct')),
        },
        'teacher_comment': (ts.teacher_comment if ts is not None else '') or '',
        'principal_comment': (ts.principal_comment if ts is not None else '') or '',
        'next_term_begins': report.get('next_term_begins') or '',
        'next_term_fees': report.get('next_term_fees') or '',
        'grade_scale': [{'grade': getattr(b, 'grade', ''), 'min': _num(getattr(b, 'min_score', None)),
                         'max': _num(getattr(b, 'max_score', None)), 'remark': getattr(b, 'remark', '') or ''}
                        for b in (report.get('grade_scale') or [])],
    }


def _notices(limit=20, st=None):
    """The notices this student sees now (their class, posted, not ended).
    ``title``/``body`` stay plain text for older app versions; the app now
    draws ``title_html``/``html`` (maths, formatting) and the pictures."""
    from utils import announcements as N
    st = st or g.api_student
    rows = N.for_student(st, limit)
    ids = [a.id for a in rows]
    seen = N.seen_ids(st.id, ids)
    out = []
    for a in rows:
        d = N.public(a, seen=seen)
        d['title'], d['body'] = d['title_plain'], d['plain']
        out.append(d)
    return out


def _timetable(student, term):
    from models import ClassTimetable, TimetableSlot
    from routes.timetable import _slot_dict
    enr = _enrollment(student.id, term)
    if enr is None:
        return None
    caa = enr.class_arm_assignment
    slots = TimetableSlot.query.filter_by(is_active=True).order_by(TimetableSlot.order).all()
    entries = ClassTimetable.query.filter_by(class_arm_assignment_id=caa.id, is_active=True).all()
    grid = {}
    for e in entries:
        subj = e.subject
        grid.setdefault(e.day_of_week, {})[e.slot_id] = {
            'subject': subj.name if subj else '', 'short': (subj.short_name or subj.name) if subj else '',
            'teacher': e.teacher_name or '', 'room': e.room or ''}
    days = []
    for d, name in enumerate(DAYS):
        periods = []
        for s in slots:
            sd = _slot_dict(s)
            cell = grid.get(d, {}).get(s.id)
            periods.append({'slot': sd['name'] or '', 'start': sd['start'], 'end': sd['end'],
                            'm0': sd['m0'], 'm1': sd['m1'], 'is_break': bool(s.is_break),
                            **(cell or {'subject': '', 'short': '', 'teacher': '', 'room': ''})})
        days.append({'day': d, 'name': name, 'periods': periods})
    return {'class': caa.display_name, 'term': _term_dict(term), 'days': days,
            'has_entries': bool(entries)}


# --------------------------------------------------------------- endpoints ---

@api_v1_bp.route('/home')
@student_required
def home():
    from routes.api_v1.auth import student_payload, school_payload
    from utils.helpers import get_active_term
    st = g.api_student
    term = get_active_term()
    tt = _timetable(st, term) if term else None
    from utils import timeutil
    wd = timeutil.now().weekday()
    today = None
    if tt and tt['has_entries'] and wd < 5:
        today = tt['days'][wd]
    return jsonify(student=student_payload(st), school=school_payload(),
                   term=_term_dict(term) if term else None,
                   notices=_notices(5, st), today=today, now=_right_now(st), admission=_admission_card(st))


def _admission_card(st):
    """The Home "My admission target" card: for each choice on the student's
    profile, the current aggregate, the target (cut-off + safety margin) and
    how far apart they are, and where the JAMB score comes from. None when the
    profile has no choice. Read-only: nothing is saved."""
    from models import db
    try:
        from utils import admission_calc as ac
        if not ac.choices(st):
            return None
        from utils.helpers import get_active_session
        sess = get_active_session()
        v = ac.student_view(st, {}, sess.id if sess else None)
        js = v.get('jamb') or None
        rows = []
        for t in v['choices']:
            rows.append({k: t.get(k) for k in ('head', 'university', 'abbreviation', 'course', 'status', 'aggregate',
                                              'target', 'to_target', 'progress', 'label', 'label_text', 'scale',
                                              'eligible')})
            rows[-1]['reason'] = (t.get('reasons') or [None])[0]
        return {'choices': rows, 'olevel_source': v.get('olevel_source'),
                'jamb': {k: js.get(k) for k in ('score', 'source', 'label', 'detail')} if js else None}
    except Exception:
        db.session.rollback()
        return None


def _right_now(st):
    """What the Home "right now" card shows: today's tests, the next mock and
    the study streak. Each part is left out if it can't be worked out."""
    from models import db
    from utils import timeutil
    out = {}
    try:
        from models import CBTExam, CBTAttempt
        from routes.cbt import _active_term, _student_placement
        class_id, arm_id = _student_placement(st.id, _active_term())
        if class_id:
            q = CBTExam.query.filter(CBTExam.is_published.is_(True), CBTExam.exam_date == timeutil.today(),
                                     CBTExam.class_id == class_id)
            q = q.filter((CBTExam.arm_id.is_(None)) | (CBTExam.arm_id == arm_id))
            done = {a.exam_id for a in CBTAttempt.query.filter_by(student_id=st.id, status='Submitted').all()}
            out['tests_today'] = len([e for e in q.all() if e.id not in done])
    except Exception:
        db.session.rollback()
    try:
        from models import MockJAMBExam, MockJAMBAttempt
        nxt = None
        for e in (MockJAMBExam.query.filter(MockJAMBExam.is_published.is_(True), MockJAMBExam.is_active.is_(True),
                                            MockJAMBExam.exam_date >= timeutil.today())
                  .order_by(MockJAMBExam.exam_date).limit(5).all()):
            if e.branch_id and st.branch_id and e.branch_id != st.branch_id:
                continue
            att = MockJAMBAttempt.query.filter_by(mock_exam_id=e.id, student_id=st.id).first()
            if att is not None and att.status == 'Submitted':
                continue
            nxt = {'id': e.id, 'name': e.display_name, 'date': e.exam_date.isoformat(),
                   'days': (e.exam_date - timeutil.today()).days}
            break
        out['next_mock'] = nxt
    except Exception:
        db.session.rollback()
    try:
        from utils import study
        row = study.daily(st, create=False)
        dsubs = study.daily_subjects(st)
        out['study'] = {'streak': study.daily_streak(st), 'done': bool(row and row.completed_at),
                        'size': row.total if row else study.daily_per_subject() * len(dsubs),
                        'has_mix': bool(dsubs)}
    except Exception:
        db.session.rollback()
    return out


@api_v1_bp.route('/notices')
@student_required
def notices():
    return jsonify(notices=_notices(50))


@api_v1_bp.route('/notices/seen', methods=['POST'])
@student_required
def notices_seen():
    """The student opened these notices (the Notices screen)."""
    from utils import announcements as N
    st = g.api_student
    allowed = {a.id for a in N.for_student(st, 100)}
    want = [i for i in (body().get('ids') or []) if isinstance(i, int) and i in allowed]
    return jsonify(ok=True, marked=N.mark_seen(st.id, want))


@api_v1_bp.route('/timetable')
@student_required
def timetable():
    from utils.helpers import get_active_term
    term = get_active_term()
    tt = _timetable(g.api_student, term) if term else None
    if tt is None:
        return jsonify(timetable=None, message='You are not in a class for this term yet.')
    return jsonify(timetable=tt)


@api_v1_bp.route('/results/terms')
@student_required
def result_terms():
    """Released terms the student was in a class for, and whether each is
    already unlocked (no new card needed to view it again)."""
    from models import Term
    st = g.api_student
    out = []
    for t in Term.query.filter_by(results_published=True).order_by(Term.id.desc()).all():
        if _enrollment(st.id, t) is None:
            continue
        d = _term_dict(t)
        d['unlocked'] = _unlocked(st.id, t.id)
        out.append(d)
    return jsonify(terms=out)


def _load_report(st, term_id):
    """(term, report) when the term is released, unlocked and has a result;
    otherwise an error response."""
    from models import db, Term
    from utils.report_card import build_report_card
    term = db.session.get(Term, term_id)
    if term is None or not term.results_published:
        return None, None, api_error('Results for that term have not been released.', 404, 'not_released')
    if not _unlocked(st.id, term.id):
        return None, None, api_error('Use a result-checker card to open this term.', 403, 'needs_card')
    _, report = build_report_card(st.id, term.id)
    if not report:
        return None, None, api_error('No result found for that term.', 404, 'no_result')
    return term, report, None


@api_v1_bp.route('/results/<int:term_id>')
@student_required
def result_view(term_id):
    term, report, err = _load_report(g.api_student, term_id)
    if err is not None:
        return err
    return jsonify(term=_term_dict(term), report=_report_json(report))


@api_v1_bp.route('/results/check', methods=['POST'])
@student_required
def result_check():
    """Unlock a term with a scratch card — exactly the website checker's rules
    (generic errors, card bound to the first student, one use per check)."""
    from models import db, ScratchCard, Term
    from routes.result_portal import _log_check
    from utils.report_card import build_report_card
    from utils.security import login_limiter
    st = g.api_student
    rkey = f"result_check:{request.remote_addr or 'unknown'}"
    akey = f"result_check_acct:{st.id}"
    if (login_limiter.is_rate_limited(rkey, max_attempts=20, window_minutes=15)
            or login_limiter.is_rate_limited(akey, max_attempts=10, window_minutes=15)):
        wait = login_limiter.get_remaining_time(akey, 15) // 60 + 1
        return api_error(f'Too many attempts. Try again in about {wait} minute(s).', 429, 'locked')
    login_limiter.record_attempt(rkey)
    login_limiter.record_attempt(akey)
    data = body()
    pin = str(data.get('pin') or '').strip().replace(' ', '').replace('-', '').upper()
    try:
        term_id = int(data.get('term_id') or 0)
    except (TypeError, ValueError):
        term_id = 0
    bad = 'The card PIN is incorrect.'
    card = ScratchCard.query.filter_by(pin=pin).first() if pin else None
    if card is None:
        _log_check(None, st, None, False, 'invalid pin (app)')
        return api_error(bad, 400, 'bad_pin')
    if not card.can_use():
        _log_check(card, st, None, False, 'card exhausted/disabled (app)')
        return api_error('This card has no checks left or has been disabled.', 400, 'card_used')
    if card.student_id and card.student_id != st.id:
        _log_check(card, st, None, False, 'card bound to another student (app)')
        return api_error(bad, 400, 'bad_pin')
    term = db.session.get(Term, card.term_id) if card.term_id else (
        db.session.get(Term, term_id) if term_id else None)
    if term is None or not term.results_published:
        _log_check(card, st, term, False, 'term not published (app)')
        return api_error('Please choose a term whose results have been released.', 400, 'not_released')
    _, report = build_report_card(st.id, term.id)
    if not report:
        _log_check(card, st, term, False, 'no result for term (app)')
        return api_error('No result found for you in that term.', 404, 'no_result')
    card.used_count = (card.used_count or 0) + 1
    if card.student_id is None:
        card.student_id = st.id
    _log_check(card, st, term, True, f'viewed in app; {card.uses_left} left')
    return jsonify(term=_term_dict(term), report=_report_json(report), uses_left=card.uses_left)


@api_v1_bp.route('/results/<int:term_id>/pdf')
@student_required
def result_pdf(term_id):
    from models import SchoolSettings
    from utils.report_pdf import report_card_pdf
    from utils.report_card import active_traits, RATING_LABELS
    st = g.api_student
    term, report, err = _load_report(st, term_id)
    if err is not None:
        return err
    buf = report_card_pdf(st, report, term, SchoolSettings.get('school_name', 'School'),
                          active_traits(), RATING_LABELS)
    return send_file(buf, mimetype='application/pdf', as_attachment=True,
                     download_name=f'{st.student_id}_{term.name.replace(" ", "_")}_report.pdf')


# ---- Mock WAEC ("competence") results ---------------------------------------
# Released mocks (staff switch on the mock's Edit form) that the student sat,
# opened with a result-checker card like a term (utils.mock_waec_release).

@api_v1_bp.route('/results/mocks')
@student_required
def result_mocks():
    from utils import mock_waec_release as mr
    st = g.api_student
    out = []
    for e in mr.student_exams(st.id):
        d = mr.exam_dict(e)
        d['unlocked'] = mr.unlocked(st.id, e.id)
        out.append(d)
    return jsonify(mocks=out)


def _load_mock(st, exam_id):
    from models import db, MockWAECExam
    from utils import mock_waec_release as mr
    exam = db.session.get(MockWAECExam, exam_id)
    if exam is None or not mr.is_released(exam.id):
        return None, None, api_error('Results for that mock have not been released.', 404, 'not_released')
    if not mr.unlocked(st.id, exam.id):
        return None, None, api_error('Use a result-checker card to open this result.', 403, 'needs_card')
    res = mr.result_json(exam, st.id)
    if not res:
        return None, None, api_error('No result found for you in that mock.', 404, 'no_result')
    return exam, res, None


@api_v1_bp.route('/results/mock/<int:exam_id>')
@student_required
def result_mock_view(exam_id):
    from utils import mock_waec_release as mr
    exam, res, err = _load_mock(g.api_student, exam_id)
    if err is not None:
        return err
    return jsonify(mock=mr.exam_dict(exam), result=res)


@api_v1_bp.route('/results/mock/check', methods=['POST'])
@student_required
def result_mock_check():
    """Open a released mock with a result-checker card: the term checker's
    rules (limits, generic errors, card bound to its first student), one check."""
    from models import db, ScratchCard, MockWAECExam, ResultCheckLog
    from utils import mock_waec_release as mr
    from utils.security import login_limiter
    st = g.api_student
    rkey = f"result_check:{request.remote_addr or 'unknown'}"
    akey = f"result_check_acct:{st.id}"
    if (login_limiter.is_rate_limited(rkey, max_attempts=20, window_minutes=15)
            or login_limiter.is_rate_limited(akey, max_attempts=10, window_minutes=15)):
        wait = login_limiter.get_remaining_time(akey, 15) // 60 + 1
        return api_error(f'Too many attempts. Try again in about {wait} minute(s).', 429, 'locked')
    login_limiter.record_attempt(rkey)
    login_limiter.record_attempt(akey)
    data = body()
    pin = str(data.get('pin') or '').strip().replace(' ', '').replace('-', '').upper()
    try:
        exam_id = int(data.get('exam_id') or 0)
    except (TypeError, ValueError):
        exam_id = 0
    exam = db.session.get(MockWAECExam, exam_id) if exam_id else None

    def log(card, ok, detail):
        try:
            db.session.add(ResultCheckLog(card_id=card.id if card else None, student_id=st.id, term_id=None,
                                          success=ok, detail=(mr.tag(exam_id) + ' ' + detail)[:200],
                                          ip_address=request.remote_addr,
                                          user_agent=(request.headers.get('User-Agent') or '')[:300]))
            db.session.commit()
        except Exception:
            db.session.rollback()

    bad = 'The card PIN is incorrect.'
    card = ScratchCard.query.filter_by(pin=pin).first() if pin else None
    if card is None:
        log(None, False, 'invalid pin (app, mock)')
        return api_error(bad, 400, 'bad_pin')
    if not card.can_use():
        log(card, False, 'card exhausted/disabled (app, mock)')
        return api_error('This card has no checks left or has been disabled.', 400, 'card_used')
    if card.student_id and card.student_id != st.id:
        log(card, False, 'card bound to another student (app, mock)')
        return api_error(bad, 400, 'bad_pin')
    if exam is None or not mr.is_released(exam.id):
        log(card, False, 'mock not released (app)')
        return api_error('Results for that mock have not been released.', 400, 'not_released')
    res = mr.result_json(exam, st.id)
    if not res:
        log(card, False, 'no result in mock (app)')
        return api_error('No result found for you in that mock.', 404, 'no_result')
    card.used_count = (card.used_count or 0) + 1
    if card.student_id is None:
        card.student_id = st.id
    log(card, True, f'viewed in app; {card.uses_left} left')
    return jsonify(mock=mr.exam_dict(exam), result=res, uses_left=card.uses_left)


def _mock_slip_pdf(st, exam):
    """The printed competence result slip, as the school prints it (the print
    page's default look), for this student only."""
    from utils.mock_waec_pdf import result_slips_pdf
    from utils.school import school_profile
    from models import MockWAECAnalytics
    from routes.mock_waec import _PDF_FLAGS, _PDF_FLAGS_OFF
    slip = {'student': st, 'summary': MockWAECAnalytics.get_student_exam_summary(st.id, exam.id)}
    try:
        from routes.mock_waec import _with_class
        slip = _with_class([slip])[0]
    except Exception:
        pass
    opts = {f: f not in _PDF_FLAGS_OFF for f in _PDF_FLAGS}
    opts['name_fmt'] = None
    return result_slips_pdf([slip], exam, school_profile(), opts=opts, signers='both')


@api_v1_bp.route('/results/mock/<int:exam_id>/pdf')
@student_required
def result_mock_pdf(exam_id):
    st = g.api_student
    exam, res, err = _load_mock(st, exam_id)
    if err is not None:
        return err
    return send_file(_mock_slip_pdf(st, exam), mimetype='application/pdf', as_attachment=True,
                     download_name=f'{st.student_id}_{(exam.name or "mock").replace(" ", "_")}_result.pdf')


@api_v1_bp.route('/results/mock/<int:exam_id>/slip.png')
@student_required
def result_mock_slip_png(exam_id):
    """The slip's first page as a picture (about ?w pixels wide), for the preview on the result screen."""
    import fitz
    from flask import Response
    st = g.api_student
    exam, res, err = _load_mock(st, exam_id)
    if err is not None:
        return err
    data = _mock_slip_pdf(st, exam).getvalue()
    w = min(max(request.args.get('w', 1000, type=int), 300), 1600)
    with fitz.open(stream=data, filetype='pdf') as doc:
        page = doc[0]
        zoom = w / page.rect.width
        png = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).tobytes('png')
    return Response(png, mimetype='image/png', headers={'Cache-Control': 'private, no-store'})
