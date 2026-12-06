"""Offline Mock JAMB with the Exam Kit: the package a teacher's phone carries
(every student's drawn paper, no answer key) and the upload that turns the
kit's signed results into normal marked results."""
import io
import json
import re
import uuid
import zipfile

import pytest

from tests.conftest import auth_csrf, enroll_sss3
from tests.test_mock_jamb_sitting_save import _setup


@pytest.fixture
def mock(app):
    from models import db, MockJAMBQuestion, Student
    name = 'Offline ' + uuid.uuid4().hex[:5]
    qid, exid, sid = _setup(app, name)
    with app.app_context():
        q0 = db.session.get(MockJAMBQuestion, qid)
        for i in range(5):
            db.session.add(MockJAMBQuestion(mock_exam_id=None, subject_id=q0.subject_id,
                                            question_text='Offline q%d \\(x^%d\\)?' % (i, i), option_a='a%d' % i,
                                            option_b='b%d' % i, option_c='c%d' % i, option_d='d%d' % i,
                                            correct_option='ABCDA'[i], marks=1))
        db.session.commit()
        st = Student.query.filter_by(student_id=sid).one()
        stid, subj = st.id, q0.subject_id
    enroll_sss3(app, stid)
    with app.app_context():
        from models import MockJAMBExam
        from utils.helpers import get_active_term
        db.session.get(MockJAMBExam, exid).session_id = get_active_term().session_id
        db.session.commit()
        return {'exam': exid, 'student': stid, 'sid': sid, 'subject': subj}


def _package(auth_client, exid):
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/exam/%d/offline/package' % exid, data={'_csrf_token': tok})
    assert r.status_code == 200 and r.headers['Content-Type'] == 'application/zip', r.get_data(as_text=True)[:300]
    return zipfile.ZipFile(io.BytesIO(r.data))


def _result(z, student_db_id, letters, started=1767225600, submitted=1767231000):
    """Answer the paper as the kit would, signed with the student's key."""
    from utils.mock_jamb_offline import sign
    m = json.loads(z.read('manifest.json'))
    st = next(s for s in m['students'] if s['id'] == student_db_id)
    paper = json.loads(z.read('papers/%d.json' % st['i']))
    answers = ''.join(letters(q) for q in paper['order'])
    mac = sign(st['key'], m['nonce'], student_db_id, started, submitted, answers)
    return m, paper, {'s': student_db_id, 'started': started, 'submitted': submitted, 'answers': answers,
                      'mac': mac, 'final': True, 'via': 'wifi'}


def test_package_has_papers_but_no_answers(app, auth_client, mock):
    page = auth_client.get('/mock-jamb/exam/%d/offline' % mock['exam']).get_data(as_text=True)
    assert 'Download package' in page and 'Upload and mark' in page
    z = _package(auth_client, mock['exam'])
    names = z.namelist()
    assert 'manifest.json' in names and 'app/student.html' in names and 'app/kitcrypto.js' in names
    assert 'app/mathjax/tex-mml-chtml.js' in names
    m = json.loads(z.read('manifest.json'))
    assert m['format'] == 'examkit-1' and m['exam']['id'] == mock['exam']
    st = next(s for s in m['students'] if s['id'] == mock['student'])
    assert st['sid'] == mock['sid'] and st['pw'].startswith('scrypt:') and len(st['key']) == 64
    paper = json.loads(z.read('papers/%d.json' % st['i']))
    assert st['n'] == len(paper['order']) == 6
    text = z.read('papers/%d.json' % st['i']).decode()
    assert 'correct' not in text.lower().replace('correct_', ''), text[:200]   # no answer key
    assert 'explanation' not in text
    q = paper['subjects'][0]['items'][0]['q']
    assert {o[0] for o in q['o']} <= set('ABCDE') and q['h']
    with app.app_context():
        from models import MockJAMBOfflinePackage, MockJAMBAttempt
        pkg = MockJAMBOfflinePackage.query.filter_by(nonce=m['nonce']).one()
        assert str(mock['student']) in json.loads(pkg.papers)
        # drawing the papers starts no sitting
        assert MockJAMBAttempt.query.filter_by(mock_exam_id=mock['exam']).count() == 0


def test_upload_marks_results_and_rejects_tampering(app, auth_client, mock):
    from models import db, MockJAMBQuestion, MockJAMBAttempt, MockJAMBResult
    z = _package(auth_client, mock['exam'])
    with app.app_context():
        keys = {q.id: q.correct_option for q in MockJAMBQuestion.query.filter_by(subject_id=mock['subject'])}
    right = {}

    def letters(qid):                       # 4 right, 1 wrong, 1 blank
        n = len(right)
        right[qid] = n
        return keys[qid] if n < 4 else ('-' if n == 5 else ('B' if keys[qid] != 'B' else 'C'))
    m, paper, res = _result(z, mock['student'], letters)
    tok = auth_csrf(auth_client)

    def upload(payload):
        body = json.dumps(payload).encode()
        return auth_client.post('/mock-jamb/exam/%d/offline/upload' % mock['exam'],
                                data={'_csrf_token': tok, 'results': (io.BytesIO(body), 'results.json')},
                                content_type='multipart/form-data').get_data(as_text=True)

    bad = dict(res, answers=res['answers'].replace('-', 'A', 1))           # edited after signing
    html = upload({'format': 'examkit-results-1', 'nonce': m['nonce'], 'results': [bad]})
    assert 'changed after it was saved' in html
    with app.app_context():
        assert MockJAMBAttempt.query.filter_by(mock_exam_id=mock['exam']).count() == 0

    html = upload({'format': 'examkit-results-1', 'nonce': m['nonce'], 'results': [res]})
    assert 'Added 1 result' in html
    with app.app_context():
        att = MockJAMBAttempt.query.filter_by(mock_exam_id=mock['exam'], student_id=mock['student']).one()
        assert att.status == 'Submitted' and att.submitted_at.year >= 2026
        assert json.loads(att.paper) and att.answers.count() == 5
        assert sum(1 for a in att.answers if a.is_correct) == 4
        r = MockJAMBResult.query.filter_by(mock_exam_id=mock['exam'], student_id=mock['student']).one()
        assert r.total_score == round(4 / 6 * 100) and r.subject1_score == round(4 / 6 * 100)
    # the same file again: nothing doubled
    html = upload({'format': 'examkit-results-1', 'nonce': m['nonce'], 'results': [res]})
    assert 'already uploaded' in html
    with app.app_context():
        assert MockJAMBAttempt.query.filter_by(mock_exam_id=mock['exam']).count() == 1


def test_qr_lines_and_online_sitting_wins(app, auth_client, mock):
    from models import db, MockJAMBAttempt
    z = _package(auth_client, mock['exam'])
    m, paper, res = _result(z, mock['student'], lambda q: 'A')
    line = '.'.join(['EK1', m['nonce'], str(res['s']), _b36(res['started']), _b36(res['submitted']),
                     res['answers'], res['mac']])
    tok = auth_csrf(auth_client)
    # the student also sat online: that result is kept
    with app.app_context():
        db.session.add(MockJAMBAttempt(mock_exam_id=mock['exam'], student_id=mock['student'], status='Submitted'))
        db.session.commit()
    html = auth_client.post('/mock-jamb/exam/%d/offline/upload' % mock['exam'],
                            data={'_csrf_token': tok, 'qr': line + '\nnot a code'}).get_data(as_text=True)
    assert 'already sat this mock online' in html and 'Not an Exam Kit QR code' in html
    with app.app_context():
        MockJAMBAttempt.query.filter_by(mock_exam_id=mock['exam']).delete()
        db.session.commit()
    html = auth_client.post('/mock-jamb/exam/%d/offline/upload' % mock['exam'],
                            data={'_csrf_token': tok, 'qr': line}).get_data(as_text=True)
    assert 'Added 1 result' in html
    # a package for another mock is refused
    other = auth_client.post('/mock-jamb/exam/%d/offline/upload' % (mock['exam'] + 9999),
                             data={'_csrf_token': tok, 'qr': line})
    assert other.status_code == 404


def _b36(n):
    s = ''
    while n:
        n, r = divmod(n, 36)
        s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
    return s or '0'


def test_js_and_python_signatures_agree(app):
    """The student's phone signs with offline_kit/web/kitcrypto.js; the server
    checks with Python. Same key, same message, same 16 characters."""
    import shutil
    import subprocess
    if not shutil.which('node'):
        pytest.skip('node not installed')
    from utils.mock_jamb_offline import sign
    key = 'ab' * 32
    js = ("const vm=require('vm'),fs=require('fs');const c={TextEncoder,TextDecoder};c.window=c;vm.createContext(c);"
          "vm.runInContext(fs.readFileSync('offline_kit/web/kitcrypto.js','utf8').replace('})(this);','})(window);'),c);"
          "process.stdout.write(c.KitCrypto.hmac16('%s','n1|42|100|200|AB-C'))" % key)
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, cwd=app.root_path).stdout
    assert out == sign(key, 'n1', 42, 100, 200, 'AB-C')


def test_only_the_mocks_classes_in_its_session(app, mock):
    """The package holds only students enrolled, in the mock's session, in a
    class allowed to sit it — not everyone the lenient online check lets in."""
    from models import (db, Student, SchoolClass, ClassArm, ClassArmAssignment, StudentEnrollment, Term,
                        AcademicSession, MockJAMBExam)
    from utils.helpers import get_active_term
    from utils.mock_jamb_offline import eligible_students
    tag = uuid.uuid4().hex[:5]
    with app.app_context():
        term = get_active_term()
        exam = db.session.get(MockJAMBExam, mock['exam'])

        def stu(n):
            st = Student(first_name=n, surname='T' + tag, student_id=n + tag, gender='Male', is_active=True)
            st.set_portal_password('pw'); db.session.add(st); db.session.flush()
            return st

        def enrol(st, cls, t):
            arm = ClassArm.query.first()
            caa = (ClassArmAssignment.query.filter_by(class_id=cls.id, term_id=t.id).first()
                   or ClassArmAssignment(class_id=cls.id, arm_id=arm.id, term_id=t.id))
            db.session.add(caa); db.session.flush()
            db.session.add(StudentEnrollment(student_id=st.id, class_arm_assignment_id=caa.id, is_active=True))

        sss2 = SchoolClass.query.filter_by(name='SSS2').first() or SchoolClass(name='SSS2', level=5)
        db.session.add(sss2); db.session.flush()
        sss3 = SchoolClass.query.filter_by(name='SSS3').one()
        old_s = AcademicSession(name='OLD-' + tag); db.session.add(old_s); db.session.flush()
        old_t = Term(session_id=old_s.id, term_number=1, name='First Term'); db.session.add(old_t); db.session.flush()
        a, b, c, d = stu('Unplaced'), stu('Junior'), stu('Graduated'), stu('Current')
        enrol(b, sss2, term)                    # wrong class
        enrol(c, sss3, old_t)                   # SSS3, but another session
        enrol(d, sss3, term)                    # the right one
        db.session.commit()
        ids = {s.id for s in eligible_students(exam)}
        assert d.id in ids and mock['student'] in ids
        assert not ids & {a.id, b.id, c.id}
        # choosing SSS2 on the mock switches the package to SSS2
        exam.eligible_levels = 'SSS2'
        db.session.commit()
        ids = {s.id for s in eligible_students(exam)}
        assert b.id in ids and d.id not in ids
        exam.eligible_levels = None
        db.session.commit()


def test_package_names_its_site_and_signals_the_download(app, auth_client, mock):
    """The kit hands its results file only to the site that made the package
    (one-tap upload from the Offline sitting page), and the page learns the
    download has started from a short-lived cookie."""
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/exam/%d/offline/package' % mock['exam'],
                         data={'_csrf_token': tok, 'dl_token': '12345'})
    z = zipfile.ZipFile(io.BytesIO(r.data))
    m = json.loads(z.read('manifest.json'))
    assert m['origin'] == 'http://localhost'
    assert any('ofpkg=12345' in h for h in r.headers.getlist('Set-Cookie'))
    page = auth_client.get('/mock-jamb/exam/%d/offline' % mock['exam']).get_data(as_text=True)
    assert 'Get results from the Exam Kit' in page and 'http://127.0.0.1:8080/t/api/export' in page
    csp = auth_client.get('/mock-jamb/exam/%d/offline' % mock['exam']).headers.get('Content-Security-Policy', '')
    assert "connect-src 'self' http://127.0.0.1:8080" in csp


def test_pin_slips_and_package_pins(app, auth_client, mock):
    """Each student's 4-digit exam PIN: on the printable slips, the same in every
    package of the mock (only its hash is in the package), different per mock."""
    import hashlib
    from utils.mock_jamb_offline import exam_pin, pin_hash
    with app.app_context():
        pin = exam_pin(mock['exam'], mock['student'])
        assert re.fullmatch(r'\d{4}', pin)
        assert exam_pin(mock['exam'], mock['student']) == pin
        others = {exam_pin(mock['exam'] + k, mock['student']) for k in range(1, 30)}
        assert len(others) > 20                       # not one PIN for every mock
    page = auth_client.get('/mock-jamb/exam/%d/offline' % mock['exam']).get_data(as_text=True)
    assert 'Print PIN slips' in page
    r = auth_client.get('/mock-jamb/exam/%d/offline/slips' % mock['exam'])
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and mock['sid'] in html and pin in html and 'SSS3' in html
    assert r.headers['Cache-Control'].startswith('private')
    for _ in range(2):                                 # two downloads, same PIN
        z = _package(auth_client, mock['exam'])
        m = json.loads(z.read('manifest.json'))
        st = next(s for s in m['students'] if s['id'] == mock['student'])
        assert pin not in json.dumps(st)
        with app.app_context():
            assert st['pin'] == pin_hash(m['nonce'], mock['student'], pin)
        # the formula the Exam Kit app checks (KitServer.checkPin)
        assert st['pin'] == hashlib.sha256(('examkit-pin|%s|%d|%s' % (m['nonce'], st['id'], pin)).encode()).hexdigest()
        assert st['cls'].startswith('SSS3')
