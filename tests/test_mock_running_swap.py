"""Reported questions in Mock JAMB sittings that are already running: swapping
the question out of papers where it isn't answered yet (answers given from a
page opened before the swap still count), and re-marking after a key fix."""
import json
from datetime import date

from models import (db, AcademicSession, Branch, MockJAMBAnswer, MockJAMBAttempt, MockJAMBExam,
                    MockJAMBQuestion, MockJAMBResult, QuestionReport, Student, Subject)
from tests.test_mock_jamb_sitting import _admin, _csrf


def _setup(app):
    import uuid
    tag = uuid.uuid4().hex[:6]
    with app.app_context():
        bid = Branch.get_default().id
        mth = Subject.query.filter_by(name='Mathematics').first() or Subject(name='Mathematics', is_active=True)
        db.session.add(mth); db.session.flush()
        s = AcademicSession(name=f'SWAP-{tag}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Swap mock', exam_number=1, session_id=s.id, exam_date=date(2025, 3, 1),
                          branch_id=bid, is_published=True, duration_minutes=600)
        db.session.add(ex); db.session.flush()
        qs = []
        for i, (topic, key) in enumerate([('Algebra', 'A'), ('Algebra', 'B'), ('Algebra', 'C'), ('Geometry', 'D')]):
            q = MockJAMBQuestion(mock_exam_id=ex.id, subject_id=mth.id, question_text=f'Swap Q{i}', topic=topic,
                                 option_a='a', option_b='b', option_c='c', option_d='d', correct_option=key,
                                 marks=1, order=i)
            db.session.add(q); qs.append(q)
        st = Student(student_id=f'SWAP{tag}', first_name='Swap', surname='Sitter', gender='Male', is_active=True,
                     branch_id=bid, jamb_subjects='Mathematics')
        db.session.add(st); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=st.id, status='In progress',
                              paper=json.dumps({str(mth.id): [{'q': qs[0].id}, {'q': qs[1].id}]}))
        db.session.add(att); db.session.flush()
        db.session.add(QuestionReport(question_id=qs[0].id, student_id=st.id, reason='wrong_answer'))
        db.session.commit()
        return ex.id, att.id, mth.id, [q.id for q in qs]


def test_swap_running_and_remark(app):
    from utils import mock_running
    from utils.mock_jamb_sitting import grade_attempt
    eid, aid, mth_id, (q0, q1, q2, q3) = _setup(app)
    with app.app_context():
        assert mock_running.running_use(q0) == {'can_swap': 1, 'answered': 0, 'in_passage': 0, 'offline_papers': 0}
    # Staff swap it from the Reported questions page.
    c = _admin(app)
    r = c.post(f'/mock-jamb/bank/question/{q0}/swap-running', data={'_csrf_token': _csrf(c)},
               headers={'X-Requested-With': 'fetch'})
    d = r.get_json()
    assert r.status_code == 200 and d['swapped'] == 1, d
    with app.app_context():
        paper = json.loads(db.session.get(MockJAMBAttempt, aid).paper)[str(mth_id)]
        # the clean Algebra question not already in the paper (Q2), noting what it replaced
        assert paper[0] == {'q': q2, 'was': q0} and paper[1] == {'q': q1}
        assert mock_running.running_use(q0)['can_swap'] == 0
        # The student's page was open before the swap: they answer the OLD question, rightly.
        att = db.session.get(MockJAMBAttempt, aid)
        db.session.add(MockJAMBAnswer(attempt_id=aid, question_id=q0, selected_option='A', is_correct=True))
        db.session.add(MockJAMBAnswer(attempt_id=aid, question_id=q1, selected_option='C', is_correct=False))
        db.session.commit()
        grade_attempt(db.session.get(MockJAMBAttempt, aid))
        res = MockJAMBResult.query.filter_by(mock_exam_id=eid).first()
        assert res.subject1_score == 50          # the old answer counted in the new question's place
        when = db.session.get(MockJAMBAttempt, aid).submitted_at
        # Q1's key was wrong (C is right): fixing it re-marks the answer and the result.
        q = db.session.get(MockJAMBQuestion, q1)
        q.correct_option = 'C'; db.session.commit()
        out = mock_running.remark(q)
        assert out == {'answers': 1, 'results': 1}
        assert MockJAMBResult.query.filter_by(mock_exam_id=eid).first().subject1_score == 100
        assert db.session.get(MockJAMBAttempt, aid).submitted_at == when
        # A submitted sitting is no longer "running".
        assert mock_running.running_use(q1)['can_swap'] == 0
