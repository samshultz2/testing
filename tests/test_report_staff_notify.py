"""When a student reports a question, the staff who look after it hear about
it (bell, website push and the staff app): admins, anyone given the question
bank, and teachers of that subject — once per question until it's closed."""
from models import db, Notification, QuestionReport, MockJAMBQuestion, Student, ClassArmAssignment
from models.models.users import Teacher, TeacherSubjectAssignment
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_api_v1_staff import _user
from tests.test_study_more import four  # noqa: F401  (fixture)


def test_report_tells_the_right_staff_once(app, client, four):  # noqa: F811
    _c, sids, stid = four
    with app.app_context():
        adm = _user('rq_admin', 'admin', scope='central')
        mine = _user('rq_maths', 'teacher')
        other = _user('rq_bio', 'teacher')
        bank = _user('rq_bank', 'staff', perms={'external_exams.mock_jamb_bank_view': 'view'})
        clerk = _user('rq_clerk', 'staff', perms={'students': 'view'})
        caa = ClassArmAssignment.query.first()
        for u, sid in ((mine, sids[1]), (other, sids[3])):
            t = Teacher.query.filter_by(user_id=u.id).first() or Teacher(user_id=u.id, employee_id='RQ%d' % u.id)
            db.session.add(t); db.session.flush()
            db.session.add(TeacherSubjectAssignment(teacher_id=t.id, class_arm_assignment_id=caa.id, subject_id=sid))
        db.session.commit()
        ids = {k: u.id for k, u in (('adm', adm), ('mine', mine), ('other', other), ('bank', bank), ('clerk', clerk))}
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        qid = q.id
        # a second student, to report the same question afterwards
        st2 = Student(student_id='RQ2' + str(stid), first_name='Ade', surname='Two', gender='Male', is_active=True)
        db.session.add(st2); db.session.commit()
        st2id = st2.id
    t = _tok(app, client, stid)
    try:
        r = client.post('/api/v1/study/report', json={'qid': qid, 'reason': 'wrong_answer', 'note': 'B is right'},
                        headers=_h(t))
        assert r.status_code in (200, 201), r.get_data(as_text=True)
        with app.app_context():
            got = {n.user_id: n for n in Notification.query.filter(Notification.url == '/mock-jamb/bank/reports').all()}
            assert ids['adm'] in got and ids['mine'] in got and ids['bank'] in got
            assert ids['other'] not in got and ids['clerk'] not in got
            n = got[ids['mine']]
            assert 'Question reported' in n.title and 'Mathematics' in n.title and 'B is right' in n.body
            assert n.category == 'question'
            before = Notification.query.filter(Notification.url == '/mock-jamb/bank/reports').count()
            # another student reports the same open question: no second round
            from utils import study_work
            study_work.report(db.session.get(Student, st2id), db.session.get(MockJAMBQuestion, qid), 'typo')
            db.session.commit()
            assert Notification.query.filter(Notification.url == '/mock-jamb/bank/reports').count() == before
    finally:
        with app.app_context():
            QuestionReport.query.filter_by(question_id=qid).delete()
            Notification.query.filter(Notification.url == '/mock-jamb/bank/reports').delete()
            TeacherSubjectAssignment.query.filter(TeacherSubjectAssignment.subject_id.in_(sids)).delete(synchronize_session=False)
            Student.query.filter_by(id=st2id).delete()
            db.session.commit()


def test_question_reports_have_their_own_push_topic():
    from utils import notify_prefs as np
    assert 'questions' in np.PUSH_TOPICS and np.topic_for_category('question') == 'questions'
