"""The projected JAMB score on the study page counts the student's Mock JAMB:
its answers like practice answers, and its result blended in — 40% right after
the mock, fading as the student practises that subject afterwards."""
import uuid
from datetime import date, timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, StudyAnswer, MockJAMBExam, MockJAMBResult,
                    MockJAMBAttempt, MockJAMBAnswer, AcademicSession)


@pytest.fixture
def one(app):
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='PJ' + uuid.uuid4().hex[:6], first_name='Ada', surname='Proj', gender='Female',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        for topic in ('Motion', 'Waves', 'Heat'):
            for i in range(10):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='%s Q%d?' % (topic, i), option_a='r',
                                                option_b='w', option_c='x', option_d='y', correct_option='A', marks=1,
                                                topic=topic, exam_body='JAMB', exam_year=str(2005 + i)))
        sess = AcademicSession.query.first() or AcademicSession(name='PJ-' + uuid.uuid4().hex[:4])
        db.session.add(sess)
        db.session.commit()
        ids = (s.id, st.id, sess.id)
    yield ids
    with app.app_context():
        sid, stid, _ = ids
        MockJAMBAnswer.query.filter(MockJAMBAnswer.attempt_id.in_(
            [a.id for a in MockJAMBAttempt.query.filter_by(student_id=stid)])).delete(synchronize_session=False)
        MockJAMBAttempt.query.filter_by(student_id=stid).delete()
        ex_ids = [r.mock_exam_id for r in MockJAMBResult.query.filter_by(student_id=stid)]
        MockJAMBResult.query.filter_by(student_id=stid).delete()
        MockJAMBExam.query.filter(MockJAMBExam.id.in_(ex_ids or [-1])).delete(synchronize_session=False)
        StudyAnswer.query.filter_by(student_id=stid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def _practice(sid, stid, n, right):
    qs = MockJAMBQuestion.query.filter_by(subject_id=sid).order_by(MockJAMBQuestion.id).limit(n).all()
    for i, q in enumerate(qs):
        ok = i < right
        db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, selected='A' if ok else 'B',
                                   is_correct=ok, mode='practice'))
    db.session.commit()


def _mock(sid, stid, sess_id, score, when):
    ex = MockJAMBExam(name='Mock P', exam_number=7, session_id=sess_id, exam_date=when)
    db.session.add(ex); db.session.flush()
    subj = db.session.get(Subject, sid)
    db.session.add(MockJAMBResult(student_id=stid, mock_exam_id=ex.id, total_score=score,
                                  subject1=subj.name, subject1_score=score))
    db.session.commit()
    return ex


def test_mock_blended_at_40_percent_then_fades(app, one):
    from utils import study
    sid, stid, sess_id = one
    with app.app_context():
        _practice(sid, stid, 24, 22)                       # strong in practice
        st = db.session.get(Student, stid)
        practice = study.projection(st)['subjects'][0]['score']
        assert practice >= 70
        _mock(sid, stid, sess_id, 30, date.today() + timedelta(days=1))   # weak mock, nothing practised since
        p = study.projection(st)
        row = p['subjects'][0]
        assert row['practice'] == practice and row['mock'] == 30 and abs(row['mock_weight'] - 0.4) < 1e-9
        assert row['score'] == round(0.6 * practice + 0.4 * 30)
        assert p['mock']['name'] and p['mock']['weight'] == 40
        # the same mock, but 24 practice answers since: its weight fades
        ex = MockJAMBExam.query.join(MockJAMBResult, MockJAMBResult.mock_exam_id == MockJAMBExam.id).filter(
            MockJAMBResult.student_id == stid).one()
        ex.exam_date = date.today() - timedelta(days=3); db.session.commit()
        row = study.projection(st)['subjects'][0]
        assert abs(row['mock_weight'] - 0.4 * 60 / 84) < 1e-9 and row['score'] > round(0.6 * practice + 0.4 * 30)


def test_typed_in_mock_alone_gives_a_projection(app, one):
    from utils import study
    sid, stid, sess_id = one
    with app.app_context():
        st = db.session.get(Student, stid)
        assert study.projection(st)['ready'] is False
        _mock(sid, stid, sess_id, 55, date.today() - timedelta(days=10))
        p = study.projection(st)
        assert p['ready'] and p['subjects'][0]['score'] == 55 and p['confidence'] == 'fair'


def test_online_mock_answers_count_like_practice(app, one):
    from utils import study
    sid, stid, sess_id = one
    with app.app_context():
        ex = _mock(sid, stid, sess_id, 40, date.today() + timedelta(days=1))
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=stid, status='Submitted')
        db.session.add(att); db.session.flush()
        qs = MockJAMBQuestion.query.filter_by(subject_id=sid, topic='Motion').all()
        for i, q in enumerate(qs):                          # 10 answered, 3 right — all in Motion
            db.session.add(MockJAMBAnswer(attempt_id=att.id, question_id=q.id, selected_option='A' if i < 3 else 'C',
                                          is_correct=i < 3))
        db.session.commit()
        p = study.projection(db.session.get(Student, stid))
        assert p['answered'] == 10                          # mock answers count towards the 15-answer minimum
        motion = {r['topic']: r for r in study.topic_stats(db.session.get(Student, stid), sid)}['Motion']
        assert motion['tried'] == 10 and motion['accuracy'] == 30
