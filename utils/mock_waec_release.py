"""Mock WAEC ("competence") results for SSS3 students in the app.

A mock's results are shown to its students only after staff release them (a
switch on the mock's Edit form). A student then opens one with a result-checker
card, like a term: one check of the card per mock, and the mock stays open for
that student afterwards. The unlock is the successful entry in the same audit
log the term checker uses (ResultCheckLog), marked ``mock_waec:<id>;`` with no term.
"""

_KEY = 'mock_waec_released'


def released_ids():
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(_KEY)
    except Exception:
        return set()
    return {int(x) for x in v} if isinstance(v, list) else set()


def is_released(exam_id):
    return int(exam_id) in released_ids()


def set_released(exam_id, on):
    from models import SchoolSettings
    have = released_ids()
    if on:
        have.add(int(exam_id))
    else:
        have.discard(int(exam_id))
    SchoolSettings.set(_KEY, sorted(have), 'json', 'Mock WAEC exams whose results students can open in the app')


def tag(exam_id):
    return 'mock_waec:%d;' % int(exam_id)


def unlocked(student_id, exam_id):
    from models import ResultCheckLog
    return ResultCheckLog.query.filter(
        ResultCheckLog.student_id == student_id, ResultCheckLog.term_id.is_(None),
        ResultCheckLog.success.is_(True), ResultCheckLog.detail.like(tag(exam_id) + '%')).first() is not None


def exam_dict(exam):
    from utils.mock_slip_modern import competence_title
    try:
        title = competence_title(exam)
    except Exception:
        title = exam.display_name
    return {'id': exam.id, 'name': exam.name or exam.display_name, 'title': title,
            'session': exam.session.name if exam.session else '',
            'date': exam.exam_date.strftime('%d %b %Y') if exam.exam_date else ''}


def student_exams(student_id):
    """Released mocks the student has results in, newest first."""
    from models import db, MockWAECExam, MockWAECResult
    ids = released_ids()
    if not ids:
        return []
    rows = (MockWAECExam.query.filter(MockWAECExam.id.in_(list(ids)))
            .filter(MockWAECExam.id.in_(db.session.query(MockWAECResult.mock_exam_id)
                                        .filter(MockWAECResult.student_id == student_id)))
            .order_by(MockWAECExam.exam_date.desc(), MockWAECExam.id.desc()).all())
    return rows


def result_json(exam, student_id):
    """The competence result: subjects with score, grade and remark, and the summary."""
    from models import MockWAECAnalytics
    from utils.mock_waec_pdf import _waec_remark
    s = MockWAECAnalytics.get_student_exam_summary(student_id, exam.id)
    if not s:
        return None
    subjects = [{'subject': r.subject, 'absent': bool(r.is_absent),
                 'score': None if r.is_absent else r.score, 'grade': '' if r.is_absent else (r.grade or ''),
                 'remark': 'Absent' if r.is_absent else (_waec_remark(r.grade) if r.grade else '')}
                for r in s['results']]
    return {'subjects': subjects, 'credits': s['credits'], 'distinctions': s['distinctions'],
            'fails': s['fails'], 'average': s['average_score'], 'sat': s['subjects_sat'],
            'absences': s['absences'], 'five_credits_with_core': s['has_5_incl_core'],
            'missing_core': s['missing_core']}
