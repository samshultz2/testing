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
            for cls in ts._ref_classes().values():
                db.session.execute(delete(cls.__table__).where(cls.__table__.c.student_id.in_(ids)))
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
