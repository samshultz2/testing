"""The test student: an admin makes one student account, signs in to the
student app with it and everything works, while the school's own lists,
counts and classmates never see it."""
import pytest
from sqlalchemy import delete

from tests.test_api_v1_staff import school  # noqa: F401  (fixture)

JSON = {'Accept': 'application/json', 'X-Requested-With': 'fetch'}


def _wipe(app):
    """Remove every test student and the rows that point at it."""
    from models import db, Student
    from utils import test_student as ts
    with app.app_context():
        ids = [r[0] for r in db.session.execute(ts.everywhere(db.select(Student.id).where(Student.is_test.is_(True))))]
        if ids:
            from models import QuestionReport
            for t in [c.__table__ for c in ts._ref_classes().values()] + [QuestionReport.__table__]:
                db.session.execute(delete(t).where(t.c.student_id.in_(ids)))
            db.session.execute(delete(Student.__table__).where(Student.__table__.c.id.in_(ids)))
            db.session.commit()
        ts.forget()


@pytest.fixture()
def made(app, school, auth_client):  # noqa: F811
    from models import db, ClassArmAssignment
    from tests.conftest import page_token
    _wipe(app)
    with app.app_context():
        a = db.session.get(ClassArmAssignment, school['mine'])
        key = '%d:%d' % (a.class_id, a.arm_id)
    r = auth_client.post('/settings/test-student', data={
        '_csrf_token': page_token(auth_client), 'action': 'save', 'first_name': 'Tess', 'surname': 'Tester',
        'gender': 'Female', 'login_id': 'TST-KID', 'password': 'pass123', 'class_key': key}, headers=JSON)
    assert r.get_json()['ok'], r.get_json()
    yield dict(school, key=key)
    _wipe(app)


def _sign_in(client, pw='pass123'):
    return client.post('/api/v1/auth/login', json={'student_id': 'TST-KID', 'password': pw})


def test_it_signs_in_and_is_kept_out_of_school_data(app, made, client, auth_client):
    from models import db, Student
    from utils import study_work, study_challenge, test_student as ts
    r = _sign_in(client)
    assert r.status_code == 200, r.get_json()
    tok = r.get_json()['token']
    me = client.get('/api/v1/me', headers={'Authorization': 'Bearer ' + tok}).get_json()['student']
    assert me['is_test'] is True and 'Tess' in me['name'] and me['class']      # placed in its class
    with app.app_context():
        st = ts.current()
        assert st is not None and st.student_id == 'TST-KID'
        # the school's own reads never see it
        assert Student.query.filter_by(student_id='TST-KID').first() is None
        sid = st.id
        db.session.expunge_all()                      # not the copy already loaded above
        assert db.session.get(Student, sid) is None
        st = ts.current()
        import uuid
        from models import StudentEnrollment
        real = Student(student_id='RC' + uuid.uuid4().hex[:6], first_name='Real', surname='Mate', gender='Male', is_active=True)
        db.session.add(real); db.session.flush()
        db.session.add(StudentEnrollment(student_id=real.id, class_arm_assignment_id=made['mine'], is_active=True))
        db.session.commit()
        in_class = StudentEnrollment.query.filter_by(class_arm_assignment_id=made['mine'])
        seen = {e.student_id for e in in_class}
        assert st.id not in seen and real.id in seen                           # the class list
        assert st.id in {e.student_id for e in ts.everywhere(in_class)}       # …though it is enrolled
        # …and it can't reach real students
        assert study_challenge.classmates(st) == []
        assert st.id not in {s.id for s in study_challenge.classmates(real)}
        StudentEnrollment.query.filter_by(student_id=real.id).delete()
        db.session.delete(real); db.session.commit()
    # the staff students list doesn't show it
    page = auth_client.get('/students/', headers=JSON).get_data(as_text=True)
    assert 'TST-KID' not in page and 'Tester' not in page


def test_it_studies_every_subject(app, made, client):
    from models import db
    from utils import study, test_student as ts
    with app.app_context():
        st = ts.current()
        st.jamb_subjects = 'English Language,Mathematics,Physics,Chemistry'
        db.session.commit()
        assert study.jamb_focus(st) is False
        assert study.subjects_for(st) == study.all_subjects_for(st)
    tok = _sign_in(client).get_json()['token']
    assert client.get('/api/v1/study', headers={'Authorization': 'Bearer ' + tok}).status_code == 200


def test_start_fresh_and_remove(app, made, client, auth_client):
    from tests.conftest import page_token
    from utils import test_student as ts
    tok = _sign_in(client).get_json()['token']
    with app.app_context():
        old = ts.current().id
    r = auth_client.post('/settings/test-student', data={'_csrf_token': page_token(auth_client), 'action': 'fresh'}, headers=JSON)
    assert r.get_json()['ok']
    with app.app_context():
        new = ts.current()
        assert new.id != old and new.student_id == 'TST-KID'
    assert client.get('/api/v1/me', headers={'Authorization': 'Bearer ' + tok}).status_code == 401   # old phone signed out
    assert _sign_in(client).status_code == 200                                                        # same password
    r = auth_client.post('/settings/test-student', data={'_csrf_token': page_token(auth_client), 'action': 'remove'}, headers=JSON)
    assert r.get_json()['ok']
    assert _sign_in(client).status_code == 401


def test_page_and_rules(app, made, auth_client):
    from tests.conftest import page_token
    d = auth_client.get('/settings/test-student', headers=JSON).get_json()
    assert d['page'] == 'test_student' and d['exists'] and d['login_id'] == 'TST-KID' and d['class_key'] == made['key']
    assert 'password' not in d and 'portal_password_hash' not in str(d)
    assert auth_client.get('/settings/test-student').status_code == 200
    assert auth_client.get('/settings/', headers=JSON).get_json()['urls']['test_student']
    # a Student ID that a real student already has is refused
    r = auth_client.post('/settings/test-student', data={'_csrf_token': page_token(auth_client), 'action': 'save',
                         'first_name': 'Tess', 'surname': 'Tester', 'gender': 'Female', 'login_id': 'SAPP0'}, headers=JSON)
    assert r.status_code == 400 and 'already used' in r.get_json()['error']


def test_website_student_portal_works_for_it(app, made):
    import re
    c = app.test_client()
    html = c.get('/exam/login').get_data(as_text=True)
    tok = (re.search(r'name="_csrf_token" value="([^"]+)"', html) or re.search(r'name="csrf-token" content="([^"]+)"', html)).group(1)
    r = c.post('/exam/login', data={'_csrf_token': tok, 'student_id': 'TST-KID', 'password': 'pass123'})
    assert r.status_code in (302, 303) and '/login' not in r.headers['Location']
    assert c.get('/exam/mock-jamb/study').status_code == 200


def test_admin_gives_it_jamb_subjects_for_the_daily_mix(app, made, client, auth_client):
    from tests.conftest import page_token
    from utils import test_student as ts
    with app.app_context():
        opts = ts.jamb_options()
    assert len(opts) >= 5
    base = {'action': 'save', 'first_name': 'Tess', 'surname': 'Tester', 'gender': 'Female',
            'login_id': 'TST-KID', 'class_key': made['key'], 'jamb_subjects_sent': '1'}
    r = auth_client.post('/settings/test-student', headers=JSON,
                         data={**base, '_csrf_token': page_token(auth_client), 'jamb_subjects[]': opts[:5]})
    assert not r.get_json()['ok'] and 'at most 4' in r.get_json()['error']
    r = auth_client.post('/settings/test-student', headers=JSON,
                         data={**base, '_csrf_token': page_token(auth_client), 'jamb_subjects[]': opts[:4]})
    assert r.get_json()['ok'], r.get_json()
    with app.app_context():
        assert ts.current().jamb_subject_list == opts[:4]
        assert ts.summary()['jamb_subjects'] == opts[:4]
    page = auth_client.get('/settings/test-student').get_data(as_text=True)
    assert 'name="jamb_subjects[]"' in page and 'checked' in page
    # saving without touching the subjects keeps them
    auth_client.post('/settings/test-student', headers=JSON,
                     data={k: v for k, v in base.items() if k != 'jamb_subjects_sent'} | {'_csrf_token': page_token(auth_client)})
    with app.app_context():
        assert ts.current().jamb_subject_list == opts[:4]
    tok = _sign_in(client).get_json()['token']
    me = client.get('/api/v1/me', headers={'Authorization': 'Bearer ' + tok}).get_json()
    assert me['student']['is_test'] is True
    r = client.get('/api/v1/study/daily', headers={'Authorization': 'Bearer ' + tok})
    assert r.status_code in (200, 404)              # 404 only when the bank has no questions
    if r.status_code == 404:
        assert r.get_json()['code'] == 'empty'
    # start fresh keeps the subjects
    auth_client.post('/settings/test-student', headers=JSON, data={'_csrf_token': page_token(auth_client), 'action': 'fresh'})
    with app.app_context():
        assert ts.current().jamb_subject_list == opts[:4]


def test_admin_sets_first_and_second_choice(app, made, client, auth_client):
    from tests.conftest import page_token
    from models import db, University, Course, effective_cutoff
    from utils import test_student as ts
    with app.app_context():
        u1 = University(name='Tess University', abbreviation='TSU', is_active=True)
        u2 = University(name='Second Tess University', is_active=True)
        c1 = Course(name='Tess Medicine', base_cutoff=250, is_active=True)
        c2 = Course(name='Tess Nursing', base_cutoff=200, is_active=True)
        db.session.add_all([u1, u2, c1, c2]); db.session.commit()
        ids = dict(u1=u1.id, u2=u2.id, c1=c1.id, c2=c2.id)
        want = effective_cutoff(u1, c1)
    base = {'action': 'save', 'first_name': 'Tess', 'surname': 'Tester', 'gender': 'Female',
            'login_id': 'TST-KID', 'class_key': made['key'], 'choices_sent': '1'}
    try:
        r = auth_client.post('/settings/test-student', headers=JSON, data={**base, '_csrf_token': page_token(auth_client),
                             'target_university_id': '999999', 'target_course_id': str(ids['c1'])})
        assert not r.get_json()['ok']
        r = auth_client.post('/settings/test-student', headers=JSON, data={**base, '_csrf_token': page_token(auth_client),
                             'target_university_id': ids['u1'], 'target_course_id': ids['c1'],
                             'target2_university_id': ids['u2'], 'target2_course_id': ids['c2']})
        assert r.get_json()['ok'], r.get_json()
        with app.app_context():
            st = ts.current()
            assert (st.target_university_id, st.target_course_id) == (ids['u1'], ids['c1'])
            assert (st.target2_university_id, st.target2_course_id) == (ids['u2'], ids['c2'])
            assert st.jamb_target == want
            sm = ts.summary()
            assert sm['choices']['target_course_id'] == ids['c1'] and sm['jamb_target'] == want
            assert any(u['name'] == 'Tess University (TSU)' for u in sm['universities'])
        page = auth_client.get('/settings/test-student').get_data(as_text=True)
        assert 'name="target2_course_id"' in page and 'Tess Nursing' in page
        # saving without the section keeps the choices; start fresh keeps them too
        auth_client.post('/settings/test-student', headers=JSON,
                         data={k: v for k, v in base.items() if k != 'choices_sent'} | {'_csrf_token': page_token(auth_client)})
        auth_client.post('/settings/test-student', headers=JSON, data={'_csrf_token': page_token(auth_client), 'action': 'fresh'})
        with app.app_context():
            st = ts.current()
            assert (st.target_course_id, st.target2_course_id, st.jamb_target) == (ids['c1'], ids['c2'], want)
        tok = _sign_in(client).get_json()['token']
        assert client.get('/api/v1/me', headers={'Authorization': 'Bearer ' + tok}).status_code == 200
    finally:
        with app.app_context():
            from models import Student
            for s in ts.everywhere(Student.query.filter_by(is_test=True)):
                for k in ts.CHOICE_FIELDS:
                    setattr(s, k, None)
            db.session.commit()
            for m, k in ((University, 'u1'), (University, 'u2'), (Course, 'c1'), (Course, 'c2')):
                db.session.delete(db.session.get(m, ids[k]))
            db.session.commit()


def test_its_question_reports_reach_the_staff(app, made, client):
    from models import db, QuestionReport, MockJAMBQuestion, Subject
    from utils import study_work, test_student as ts
    with app.app_context():
        subj = Subject.query.first()
        if subj is None:
            subj = Subject(name='Tess Subject'); db.session.add(subj); db.session.flush()
        q = MockJAMBQuestion(subject_id=subj.id, question_text='Tess report question?', option_a='1', option_b='2',
                             option_c='3', option_d='4', correct_option='A')
        db.session.add(q); db.session.commit()
        qid = q.id
    try:
        tok = _sign_in(client).get_json()['token']
        r = client.post('/api/v1/study/report', json={'qid': qid, 'reason': 'wrong_answer', 'note': 'B is right'},
                        headers={'Authorization': 'Bearer ' + tok})
        assert r.status_code == 200 and r.get_json()['ok'], r.get_json()
        with app.app_context():
            st = ts.current()
            rows = [g for g in study_work.grouped_reports('open') if g['question'].id == qid]
            assert rows, 'the staff see the report'
            assert QuestionReport.query.filter_by(question_id=qid, student_id=st.id).count() == 1
            assert Student_hidden(st.id)
    finally:
        with app.app_context():
            QuestionReport.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def Student_hidden(sid):
    from models import Student
    return Student.query.filter_by(id=sid).first() is None      # still out of every student list


def _two_topic_answers(app, st_id):
    """Two questions in two topics answered by this student, plus a flashcard."""
    from models import db, MockJAMBQuestion, Subject, StudyAnswer, StudyCard
    with app.app_context():
        subj = Subject.query.first()
        if subj is None:
            subj = Subject(name='Tess Subject'); db.session.add(subj); db.session.flush()
        qs = []
        for t in ('Tess Topic One', 'Tess Topic Two'):
            q = MockJAMBQuestion(subject_id=subj.id, question_text='Tess %s?' % t, option_a='1', option_b='2',
                                 option_c='3', option_d='4', correct_option='A', topic=t)
            db.session.add(q); db.session.flush(); qs.append(q.id)
            db.session.add(StudyAnswer(student_id=st_id, question_id=q.id, subject_id=subj.id, selected='B',
                                       is_correct=False, mode='practice'))
        db.session.add(StudyCard(student_id=st_id, subject_id=subj.id, kind='q', source='mistake', question_id=qs[0],
                                 topic='Tess Topic One', front='f', back='b', box=0))
        db.session.commit()
        return subj.id, qs


def _drop(app, qs):
    from models import db, MockJAMBQuestion, StudyAnswer, StudyCard
    from utils.test_student import everywhere
    with app.app_context():
        everywhere(StudyAnswer.query.filter(StudyAnswer.question_id.in_(qs))).delete(synchronize_session=False)
        everywhere(StudyCard.query.filter(StudyCard.question_id.in_(qs))).delete(synchronize_session=False)
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(qs)).delete(synchronize_session=False)
        db.session.commit()


def test_admin_removes_chosen_topics_from_its_history(app, made, auth_client):
    from tests.conftest import page_token
    from models import StudyAnswer, StudyCard
    from utils import test_student as ts
    with app.app_context():
        sid = ts.current().id
    subj, qs = _two_topic_answers(app, sid)
    try:
        r = auth_client.get('/settings/test-student', headers=JSON).get_json()
        mine = [t for t in r['topics'] if t['topic'].startswith('Tess Topic')]
        assert len(mine) == 2 and 'ids' not in mine[0]
        one = [t['key'] for t in mine if t['topic'] == 'Tess Topic One']
        r = auth_client.post('/settings/test-student', data={'_csrf_token': page_token(auth_client),
                                                              'action': 'clear_topics', 'topic': one}, headers=JSON)
        assert r.get_json()['ok'], r.get_json()
        with app.app_context():
            left = ts.everywhere(StudyAnswer.query.filter(StudyAnswer.student_id == sid)).all()
            assert [a.question_id for a in left] == [qs[1]]                 # the other topic stays
            assert ts.everywhere(StudyCard.query.filter(StudyCard.student_id == sid)).count() == 0
        r = auth_client.post('/settings/test-student', data={'_csrf_token': page_token(auth_client),
                                                              'action': 'clear_topics'}, headers=JSON)
        assert not r.get_json()['ok']                                       # nothing ticked
    finally:
        _drop(app, qs)


def test_admin_removes_chosen_topics_for_any_student(app, school, auth_client):  # noqa: F811
    from tests.conftest import page_token
    from models import db, Student, StudyAnswer
    with app.app_context():
        st = Student.query.filter(Student.is_active.is_(True)).first()
        sid = st.id
    subj, qs = _two_topic_answers(app, sid)
    try:
        url = '/cbt/activity/%d/topics' % sid
        r = auth_client.get(url, headers=JSON)
        assert r.status_code == 200, r.data[:300]
        d = r.get_json()
        assert {'Tess Topic One', 'Tess Topic Two'} <= {t['topic'] for t in d['topics']}
        key = [t['key'] for t in d['topics'] if t['topic'] == 'Tess Topic Two']
        r = auth_client.post(url, data={'_csrf_token': page_token(auth_client), 'topic': key}, headers=JSON)
        assert r.get_json()['ok'], r.get_json()
        with app.app_context():
            assert {a.question_id for a in StudyAnswer.query.filter(StudyAnswer.student_id == sid,
                                                                     StudyAnswer.question_id.in_(qs))} == {qs[0]}
        assert auth_client.get(url).status_code == 200                      # the website page
        assert auth_client.get('/cbt/activity/%d' % sid).status_code == 200
    finally:
        _drop(app, qs)
