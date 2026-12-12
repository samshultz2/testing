"""Mobile app API (/api/v1): CBT tests, Mock JAMB sittings and the study area."""
import datetime
import uuid

import pytest

from tests.conftest import enroll_sss3
from tests.test_api_v1_auth import _h
from tests.test_mock_jamb_sitting_save import _setup


def _token(client, sid, pw='pass123'):
    r = client.post('/api/v1/auth/login', json={'student_id': sid, 'password': pw})
    assert r.status_code == 200, r.get_data(as_text=True)
    return r.get_json()['token']


@pytest.fixture
def mock(app):
    from models import db, MockJAMBQuestion, MockJAMBExam, Student
    name = 'AppMock ' + uuid.uuid4().hex[:5]
    qid, exid, sid = _setup(app, name)
    with app.app_context():
        q0 = db.session.get(MockJAMBQuestion, qid)
        for i in range(4):
            db.session.add(MockJAMBQuestion(mock_exam_id=None, subject_id=q0.subject_id,
                                            question_text='App q%d \\(x^%d\\)?' % (i, i), option_a='a',
                                            option_b='b', option_c='c', option_d='d',
                                            correct_option='ABCD'[i], marks=1, explanation='Because %d' % i))
        db.session.commit()
        stid = Student.query.filter_by(student_id=sid).one().id
        subj = q0.subject_id
    enroll_sss3(app, stid)
    with app.app_context():
        from utils.helpers import get_active_term
        db.session.get(MockJAMBExam, exid).session_id = get_active_term().session_id
        db.session.commit()
    return {'exam': exid, 'student': stid, 'sid': sid, 'subject': subj}


def test_mock_sitting_round_trip(app, client, mock):
    tok = _token(client, mock['sid'])
    exams = client.get('/api/v1/mock/exams', headers=_h(tok)).get_json()['exams']
    assert any(e['id'] == mock['exam'] and not e['submitted'] for e in exams)
    r = client.post('/api/v1/mock/%d/start' % mock['exam'], headers=_h(tok))
    assert r.status_code == 200, r.get_data(as_text=True)
    paper = r.get_json()
    assert paper['status'] == 'in_progress' and 0 < paper['remaining'] <= 90 * 60
    qs = [q for s in paper['subjects'] for it in s['items'] for q in it['questions']]
    assert len(qs) == 5
    text = r.get_data(as_text=True)
    assert 'correct_option' not in text and 'Because' not in text      # no answer key
    # Answer everything correctly, via the batch save + submit.
    from models import db, MockJAMBQuestion
    with app.app_context():
        key = {q.id: q.correct_option for q in MockJAMBQuestion.query.filter(
            MockJAMBQuestion.id.in_([q['id'] for q in qs])).all()}
    half = dict(list(key.items())[:2])
    r = client.post('/api/v1/mock/%d/answers' % mock['exam'], headers=_h(tok),
                    json={'answers': {str(k): v for k, v in half.items()}})
    assert r.get_json()['saved'] == 2
    resume = client.post('/api/v1/mock/%d/start' % mock['exam'], headers=_h(tok)).get_json()
    assert resume['saved'] == {str(k): v for k, v in half.items()}
    r = client.post('/api/v1/mock/%d/submit' % mock['exam'], headers=_h(tok),
                    json={'answers': {str(k): v for k, v in key.items()}})
    res = r.get_json()
    assert res['status'] == 'submitted' and res['total'] == 100, res
    rev = client.get('/api/v1/mock/%d/review' % mock['exam'], headers=_h(tok)).get_json()
    assert len(rev['rows']) == 5 and all(r_['state'] == 'correct' for r_ in rev['rows'])
    # Cannot change answers after submitting.
    r = client.post('/api/v1/mock/%d/answers' % mock['exam'], headers=_h(tok), json={'answers': {}})
    assert r.status_code == 409


def test_unpublished_mock_is_refused(app, client, mock):
    from models import db, MockJAMBExam
    with app.app_context():
        db.session.get(MockJAMBExam, mock['exam']).is_published = False
        db.session.commit()
    tok = _token(client, mock['sid'])
    try:
        r = client.post('/api/v1/mock/%d/start' % mock['exam'], headers=_h(tok))
        assert r.status_code == 404 and r.get_json()['code'] == 'not_available'
        assert not any(e['id'] == mock['exam'] for e in
                       client.get('/api/v1/mock/exams', headers=_h(tok)).get_json()['exams'])
    finally:
        with app.app_context():
            db.session.get(MockJAMBExam, mock['exam']).is_published = True
            db.session.commit()


@pytest.fixture
def cbt(app, mock):
    """A published CBT test for the student's class, open today."""
    from models import db, CBTExam, CBTQuestion, StudentEnrollment, ClassArmAssignment
    with app.app_context():
        enr = StudentEnrollment.query.filter_by(student_id=mock['student']).first()
        caa = db.session.get(ClassArmAssignment, enr.class_arm_assignment_id)
        ex = CBTExam(title='App test ' + uuid.uuid4().hex[:4], class_id=caa.class_id, term_id=caa.term_id,
                     exam_date=datetime.date.today(), duration_minutes=20, access_password='go',
                     is_published=True, shuffle=True, strict_mode=True, violation_limit=2)
        db.session.add(ex); db.session.flush()
        for i in range(3):
            db.session.add(CBTQuestion(exam_id=ex.id, question_text='CBT q%d' % i, option_a='a',
                                       option_b='b', option_c='c', option_d='d',
                                       correct_option='ABC'[i], marks=1, order=i))
        db.session.commit()
        return dict(mock, cbt=ex.id)


def test_cbt_round_trip(app, client, cbt):
    tok = _token(client, cbt['sid'])
    exams = client.get('/api/v1/cbt/exams', headers=_h(tok)).get_json()['exams']
    row = next(e for e in exams if e['id'] == cbt['cbt'])
    assert row['needs_password'] and row['state'] == 'open'
    from utils.mock_jamb_sitting import is_calculation_subject
    assert row['calculator'] == bool(row['subject'] and is_calculation_subject(row['subject']))
    assert is_calculation_subject('Mathematics') and not is_calculation_subject('English Language')
    assert client.get('/api/v1/cbt/%d/paper' % cbt['cbt'], headers=_h(tok)).status_code == 409
    r = client.post('/api/v1/cbt/%d/start' % cbt['cbt'], headers=_h(tok), json={'password': 'nope'})
    assert r.status_code == 403
    assert client.post('/api/v1/cbt/%d/start' % cbt['cbt'], headers=_h(tok),
                       json={'password': 'go'}).get_json()['status'] == 'started'
    paper = client.get('/api/v1/cbt/%d/paper' % cbt['cbt'], headers=_h(tok)).get_json()
    assert len(paper['questions']) == 3 and paper['remaining'] > 0 and paper['max_violations'] == 2
    assert 'correct' not in str(paper['questions'])
    from models import CBTQuestion
    with app.app_context():
        key = {q.id: q.correct_option for q in CBTQuestion.query.filter_by(exam_id=cbt['cbt']).all()}
    first = next(iter(key))
    client.post('/api/v1/cbt/%d/answers' % cbt['cbt'], headers=_h(tok),
                json={'answers': {str(first): key[first]}})
    r = client.post('/api/v1/cbt/%d/flag' % cbt['cbt'], headers=_h(tok), json={'type': 'tab_switch', 'away': 4})
    assert r.get_json()['violations'] == 1 and not r.get_json()['autosubmit']
    res = client.post('/api/v1/cbt/%d/submit' % cbt['cbt'], headers=_h(tok),
                      json={'answers': {str(k): v for k, v in key.items()}}).get_json()
    assert res['status'] == 'submitted' and res['raw_score'] == 3
    assert all(r_['is_correct'] for r_ in res['review'])


def test_cbt_leaving_app_too_often_submits(app, client, cbt):
    tok = _token(client, cbt['sid'])
    client.post('/api/v1/cbt/%d/start' % cbt['cbt'], headers=_h(tok), json={'password': 'go'})
    client.post('/api/v1/cbt/%d/flag' % cbt['cbt'], headers=_h(tok), json={'type': 'tab_switch'})
    r = client.post('/api/v1/cbt/%d/flag' % cbt['cbt'], headers=_h(tok), json={'type': 'tab_switch'})
    assert r.get_json()['autosubmit'] is True
    assert client.get('/api/v1/cbt/%d/result' % cbt['cbt'], headers=_h(tok)).get_json()['status'] == 'submitted'


def test_study_home_practice_and_quiz(app, client, mock):
    tok = _token(client, mock['sid'])
    home = client.get('/api/v1/study', headers=_h(tok))
    assert home.status_code == 200, home.get_data(as_text=True)
    assert 'overview' in home.get_json()
    info = client.get('/api/v1/study/subjects/%d' % mock['subject'], headers=_h(tok)).get_json()
    assert info['total'] >= 5
    prac = client.get('/api/v1/study/subjects/%d/questions?mode=practice&n=10' % mock['subject'],
                      headers=_h(tok)).get_json()
    it = prac['items'][0]
    assert it['correct'] in 'ABCD' and it['html']
    # Each question says whether it gets the JAMB calculator, by its subject.
    from utils.mock_jamb_sitting import is_calculation_subject
    assert all(x['calc'] == is_calculation_subject(x['subject']) for x in prac['items'])
    assert prac['calculator'] == is_calculation_subject(it['subject'])
    r = client.post('/api/v1/study/answer', headers=_h(tok),
                    json={'qid': it['id'], 'selected': it['correct'], 'correct': True})
    assert r.get_json()['correct'] is True
    quiz = client.get('/api/v1/study/subjects/%d/questions?mode=quiz&n=10' % mock['subject'],
                      headers=_h(tok)).get_json()
    assert quiz['minutes'] and all(x['correct'] is None for x in quiz['items'])   # key held back
    res = client.post('/api/v1/study/submit', headers=_h(tok),
                      json={'answers': [{'qid': x['id'], 'selected': 'A'} for x in quiz['items']]}).get_json()
    assert len(res['results']) == len(quiz['items'])
    b = client.post('/api/v1/study/bookmark', headers=_h(tok), json={'qid': it['id']}).get_json()
    assert b['bookmarked'] is True
    assert client.get('/api/v1/study/progress', headers=_h(tok)).status_code == 200
    cards = client.get('/api/v1/study/cards', headers=_h(tok))
    assert cards.status_code == 200 and 'counts' in cards.get_json()
    assert isinstance(cards.get_json()['calculator'], bool)
    daily = client.get('/api/v1/study/daily', headers=_h(tok))
    assert daily.status_code in (200, 404)
    if daily.status_code == 200:
        assert client.post('/api/v1/study/daily/done', headers=_h(tok),
                           json={'correct': 1}).get_json()['ok'] is True
