"""Staff app API: sign-in, the website's own permission rules, and the pages it reuses."""
from datetime import date, timedelta

import pytest

from models import (db, Attendance, Branch, ClassArm, ClassArmAssignment, SchoolClass, Student,
                    StudentEnrollment, Teacher, TeacherClassAssignment, Term, User, Week, AcademicSession)
from tests.conftest import activate_term

PW = 'Staff-app-Pass1!'


def _user(username, role, perms=None, **kw):
    u = User.query.filter_by(username=username).first()
    if u is None:
        u = User(username=username, role=role, scope=kw.pop('scope', 'branch'),
                 branch_id=Branch.get_default().id, full_name=username.title(), **kw)
        db.session.add(u)
    u.is_active, u.must_change_password, u.mfa_enabled = True, False, False
    u.set_password(PW)
    if perms is not None:
        u.set_permissions(perms)
    db.session.flush()
    return u


@pytest.fixture()
def school(app):
    with app.app_context():
        bid = Branch.get_default().id
        s = AcademicSession.query.filter_by(name='SAPP-Session').first()
        if s is None:
            s = AcademicSession(name='SAPP-Session'); db.session.add(s); db.session.flush()
        term = Term.query.filter_by(name='SAPP-Term').first()
        if term is None:
            term = Term(session_id=s.id, term_number=1, name='SAPP-Term')
            db.session.add(term); db.session.flush()
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        if not Week.query.filter_by(term_id=term.id, week_number=1).first():
            db.session.add(Week(term_id=term.id, week_number=1, start_date=monday,
                                end_date=monday + timedelta(days=4)))
        classes = SchoolClass.query.order_by(SchoolClass.level).all()
        arm = ClassArm.query.first()
        caas = []
        for c in classes[:2]:
            a = ClassArmAssignment.query.filter_by(class_id=c.id, arm_id=arm.id, term_id=term.id).first()
            if a is None:
                a = ClassArmAssignment(class_id=c.id, arm_id=arm.id, term_id=term.id, branch_id=bid)
                db.session.add(a); db.session.flush()
            caas.append(a)
        sts = []
        for i, a in enumerate(caas):
            st = Student.query.filter_by(student_id='SAPP%d' % i).first()
            if st is None:
                st = Student(student_id='SAPP%d' % i, first_name='Kid%d' % i, surname='Sapp',
                             gender='Female', is_active=True, branch_id=bid)
                db.session.add(st); db.session.flush()
                db.session.add(StudentEnrollment(student_id=st.id, class_arm_assignment_id=a.id, is_active=True))
            sts.append(st)
        teacher = _user('sapp_teacher', 'teacher')
        t = Teacher.query.filter_by(user_id=teacher.id).first()
        if t is None:
            t = Teacher(user_id=teacher.id, employee_id='SAPP001', branch_id=bid)
            db.session.add(t); db.session.flush()
            db.session.add(TeacherClassAssignment(teacher_id=t.id, class_arm_assignment_id=caas[0].id,
                                                  is_form_teacher=True))
        _user('sapp_admin', 'admin', scope='central')
        _user('sapp_clerk', 'staff', perms={'students': 'view'})
        db.session.commit()
        restore = activate_term(term.id)
        out = {'term': term.id, 'mine': caas[0].id, 'other': caas[1].id,
               'kid': sts[0].id, 'other_kid': sts[1].id}
    yield out
    with app.app_context():
        restore()


def _login(client, username, password=PW):
    return client.post('/api/v1/staff/login', json={'username': username, 'password': password,
                                                    'device': 'Test phone', 'platform': 'android'})


def _h(tok):
    return {'Authorization': 'Bearer ' + tok, 'X-Requested-With': 'fetch'}


def _sign_in(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return r.get_json()['token']


def test_sign_in_follows_the_website_rules(app, client, school):
    assert _login(client, 'sapp_teacher', 'wrong').status_code == 401
    assert _login(client, 'nobody-here').status_code == 401
    r = _login(client, 'sapp_teacher')
    d = r.get_json()
    assert r.status_code == 200 and d['token'].startswith('ess_')
    assert d['user']['role'] == 'teacher' and d['user']['is_teacher'] and not d['user']['is_admin']
    assert d['features']['attendance'] and not d['features']['fees'] and not d['features']['dashboard']
    assert 'Set-Cookie' not in r.headers               # nothing that works on the website
    me = client.get('/api/v1/staff/me', headers=_h(d['token']))
    assert me.status_code == 200 and 'Set-Cookie' not in me.headers
    assert me.get_json()['user']['username'] == 'sapp_teacher'
    with app.app_context():
        u = User.query.filter_by(username='sapp_teacher').first()
        u.is_active = False; db.session.commit()
    try:
        assert client.get('/api/v1/staff/me', headers=_h(d['token'])).status_code == 401
        assert _login(client, 'sapp_teacher').status_code == 403
    finally:
        with app.app_context():
            User.query.filter_by(username='sapp_teacher').first().is_active = True
            db.session.commit()


def test_staff_and_student_tokens_do_not_mix(app, client, school):
    tok = _sign_in(client, 'sapp_admin')
    assert client.get('/api/v1/me', headers=_h(tok)).status_code == 401
    assert client.get('/api/v1/staff/me', headers=_h('esa_' + 'x' * 40)).status_code == 401
    assert client.get('/api/v1/staff/me').status_code == 401
    # the token never opens website pages
    assert client.get('/students', headers=_h(tok)).status_code in (302, 401)


def test_password_change_or_sign_out_everywhere_ends_the_token(app, client, school):
    tok = _sign_in(client, 'sapp_admin')
    with app.app_context():
        u = User.query.filter_by(username='sapp_admin').first()
        u.token_version = (u.token_version or 1) + 1; db.session.commit()
    assert client.get('/api/v1/staff/me', headers=_h(tok)).status_code == 401
    tok = _sign_in(client, 'sapp_admin')
    assert client.post('/api/v1/staff/logout', headers=_h(tok)).status_code == 200
    assert client.get('/api/v1/staff/me', headers=_h(tok)).status_code == 401


def test_must_change_password_then_change_it_in_the_app(app, client, school):
    with app.app_context():
        User.query.filter_by(username='sapp_clerk').first().must_change_password = True
        db.session.commit()
    tok = _sign_in(client, 'sapp_clerk')
    assert client.get('/api/v1/staff/me', headers=_h(tok)).get_json()['user']['must_change_password']
    r = client.get('/api/v1/staff/w/students', headers=_h(tok))
    assert r.status_code == 403 and r.get_json()['code'] == 'change_password'
    bad = client.post('/api/v1/staff/password', headers=_h(tok),
                      json={'current_password': 'nope', 'new_password': 'Another-Pass9!'})
    assert bad.status_code == 400
    weak = client.post('/api/v1/staff/password', headers=_h(tok),
                       json={'current_password': PW, 'new_password': 'abc'})
    assert weak.status_code == 400
    ok = client.post('/api/v1/staff/password', headers=_h(tok),
                     json={'current_password': PW, 'new_password': 'Another-Pass9!x'})
    assert ok.status_code == 200
    # this phone stays signed in; the account no longer has to change it
    assert client.get('/api/v1/staff/w/students', headers=_h(tok)).status_code == 200
    assert _login(client, 'sapp_clerk', 'Another-Pass9!x').status_code == 200


def test_two_step_code(app, client, school):
    from utils import totp
    with app.app_context():
        u = User.query.filter_by(username='sapp_admin').first()
        u.mfa_enabled, u.mfa_secret = True, totp.generate_secret()
        secret = u.mfa_secret
        db.session.commit()
    try:
        d = _login(client, 'sapp_admin').get_json()
        assert d['mfa_required'] and 'token' not in d
        bad = client.post('/api/v1/staff/login/verify', json={'ticket': d['ticket'], 'code': '000000'})
        assert bad.status_code == 401
        r = client.post('/api/v1/staff/login/verify', json={'ticket': d['ticket'], 'code': totp.totp_at(secret)})
        assert r.status_code == 200 and r.get_json()['token'].startswith('ess_')
        assert client.post('/api/v1/staff/login/verify',
                           json={'ticket': d['ticket'] + 'x', 'code': totp.totp_at(secret)}).status_code == 401
    finally:
        with app.app_context():
            u = User.query.filter_by(username='sapp_admin').first()
            u.mfa_enabled, u.mfa_secret = False, None
            db.session.commit()


def test_form_teacher_marks_attendance_for_their_class_only(app, client, school):
    tok = _sign_in(client, 'sapp_teacher')
    ctx = client.get('/api/v1/staff/w/attendance/context', headers=_h(tok)).get_json()
    assert [c['id'] for c in ctx['classes']] == [school['mine']] and ctx['can_mark']
    today = date.today()
    day = today - timedelta(days=max(0, today.weekday() - 4))           # a weekday this week
    roster = client.get('/api/v1/staff/w/attendance/roster?assignment_id=%d&date=%s'
                        % (school['mine'], day.isoformat()), headers=_h(tok))
    assert roster.status_code == 200
    enr = roster.get_json()['students'][0]['enrollment_id']
    assert client.get('/api/v1/staff/w/attendance/roster?assignment_id=%d' % school['other'],
                      headers=_h(tok)).status_code == 403
    r = client.post('/api/v1/staff/w/attendance/mark', headers=_h(tok),
                    json={'assignment_id': school['mine'], 'date': day.isoformat(),
                          'mode': 'dual', 'am': [], 'pm': [enr]})
    assert r.status_code == 200 and r.get_json()['ok'], r.get_json()
    with app.app_context():
        a = Attendance.query.filter_by(enrollment_id=enr, date=day).first()
        assert a.morning_present is False and a.afternoon_present is True
    r = client.post('/api/v1/staff/w/attendance/mark', headers=_h(tok),
                    json={'assignment_id': school['other'], 'date': day.isoformat(), 'mode': 'dual', 'am': [], 'pm': []})
    assert r.status_code == 403
    assert client.get('/api/v1/staff/w/attendance/mark', headers=_h(tok)).status_code == 405


def test_each_area_follows_the_website_permissions(app, client, school):
    teacher = _sign_in(client, 'sapp_teacher')
    admin = _sign_in(client, 'sapp_admin')
    clerk = _sign_in(client, 'sapp_clerk')
    # fees: admins only here
    assert client.get('/api/v1/staff/w/fees/payments', headers=_h(teacher)).status_code == 403
    r = client.get('/api/v1/staff/w/fees/payments', headers=_h(admin))
    assert r.status_code == 200 and r.is_json
    # students: view-only clerk can look, the teacher sees only their own class
    assert client.get('/api/v1/staff/w/students', headers=_h(clerk)).status_code == 200
    seen = client.get('/api/v1/staff/w/students?search=SAPP', headers=_h(teacher)).get_json()
    ids = {s['id'] for s in seen.get('students', seen.get('items', []))}
    assert school['other_kid'] not in ids
    assert client.get('/api/v1/staff/w/students/%d' % school['other_kid'], headers=_h(teacher)).status_code in (403, 404)
    assert client.get('/api/v1/staff/w/students/%d' % school['kid'], headers=_h(admin)).status_code == 200
    # a view-only user can't post a notice; the admin overview is admin-only
    assert client.post('/api/v1/staff/w/notices/add', headers=_h(clerk), data={'title': 'x'}).status_code == 403
    assert client.get('/api/v1/staff/w/stats', headers=_h(admin)).status_code == 200
    f = client.get('/api/v1/staff/me', headers=_h(clerk)).get_json()['features']
    assert f['students'] and not f['attendance'] and not f['post_notice'] and not f['dashboard']
    assert client.get('/api/v1/staff/w/nowhere', headers=_h(admin)).status_code == 404
    assert client.get('/api/v1/staff/me/hr', headers=_h(admin)).status_code == 200


def test_admin_records_a_payment_and_posts_a_notice(app, client, school):
    from models import Announcement, FeePayment
    admin = _sign_in(client, 'sapp_admin')
    bill = client.get('/api/v1/staff/w/fees/record?student_id=%d&term_id=%d' % (school['kid'], school['term']),
                      headers=_h(admin))
    assert bill.status_code == 200 and bill.get_json()['student']['id'] == school['kid']
    r = client.post('/api/v1/staff/w/fees/record', headers=_h(admin),
                    data={'student_id': school['kid'], 'term_id': school['term'], 'amount': '2500',
                          'method': 'Cash', 'reference': 'SAPP-REF-1'})
    d = r.get_json()
    assert r.status_code == 200 and d['ok'] and 'receipt' in d['message'], d
    again = client.post('/api/v1/staff/w/fees/record', headers=_h(admin),
                        data={'student_id': school['kid'], 'term_id': school['term'], 'amount': '2500',
                              'reference': 'SAPP-REF-1'})
    assert again.status_code == 400 and not again.get_json()['ok']      # same reference twice
    with app.app_context():
        assert FeePayment.query.filter_by(reference='SAPP-REF-1').count() == 1
    r = client.post('/api/v1/staff/w/notices/add', headers=_h(admin),
                    data={'title': 'SAPP notice', 'body': 'From the staff app', 'audience': 'All'})
    assert r.status_code == 200 and r.get_json()['ok']
    titles = [n['title'] for n in client.get('/api/v1/staff/w/notices', headers=_h(admin)).get_json()['items']]
    assert 'SAPP notice' in titles
    with app.app_context():
        Announcement.query.filter_by(title='SAPP notice').delete(); db.session.commit()


def test_teacher_sees_photos_of_their_own_students_only(app, client, school):
    from models import StudentPhoto
    with app.app_context():
        for sid in (school['kid'], school['other_kid']):
            if not StudentPhoto.query.filter_by(student_id=sid).first():
                db.session.add(StudentPhoto(student_id=sid, data=b'\xff\xd8\xffphoto', mime='image/jpeg'))
        db.session.commit()
    teacher = _sign_in(client, 'sapp_teacher')
    r = client.get('/api/v1/staff/students/%d/photo' % school['kid'], headers=_h(teacher))
    assert r.status_code == 200 and r.data.startswith(b'\xff\xd8') and r.mimetype == 'image/jpeg'
    assert client.get('/api/v1/staff/students/%d/photo' % school['other_kid'],
                      headers=_h(teacher)).status_code in (403, 404)
    assert client.get('/api/v1/staff/students/%d/photo' % school['kid']).status_code == 401
