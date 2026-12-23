"""SSS3 Mock WAEC ("competence") results in the student app: shown once staff
release the mock, opened with a result-checker card like a term."""
import datetime
import uuid

from tests.test_api_v1_auth import _h, _login, student  # noqa: F401  (fixture)
from tests.test_api_v1_student import _card


def _mock(app, student_id, n):
    from models import db, AcademicSession, MockWAECExam, MockWAECResult
    with app.app_context():
        ses = AcademicSession.query.first() or AcademicSession(name='2026/2027')
        db.session.add(ses); db.session.flush()
        e = MockWAECExam(name='Mock %s' % uuid.uuid4().hex[:4], exam_number=n, session_id=ses.id,
                         exam_date=datetime.date(2026, 11, 10))
        db.session.add(e); db.session.flush()
        for subj, score in (('English Language', 85), ('Mathematics', 58), ('Physics', 35), ('Chemistry', 66), ('Biology', 61)):
            r = MockWAECResult(student_id=student_id, mock_exam_id=e.id, subject=subj)
            r.apply_score(score)
            db.session.add(r)
        db.session.add(MockWAECResult(student_id=student_id, mock_exam_id=e.id, subject='Economics', is_absent=True))
        db.session.commit()
        return e.id


def test_competence_result_released_then_opened_with_a_card(app, client, student):  # noqa: F811
    from utils.mock_waec_release import set_released
    eid = _mock(app, student['id'], 7)
    tok = _login(client, student).get_json()['token']
    # not released: not listed, can't be opened, a card can't open it
    assert all(m['id'] != eid for m in client.get('/api/v1/results/mocks', headers=_h(tok)).get_json()['mocks'])
    assert client.get('/api/v1/results/mock/%d' % eid, headers=_h(tok)).status_code == 404
    pin = _card(app)
    r = client.post('/api/v1/results/mock/check', headers=_h(tok), json={'pin': pin, 'exam_id': eid})
    assert r.status_code == 400 and r.get_json()['code'] == 'not_released'

    with app.app_context():
        set_released(eid, True)
    m = next(x for x in client.get('/api/v1/results/mocks', headers=_h(tok)).get_json()['mocks'] if x['id'] == eid)
    assert m['unlocked'] is False and 'Competence' in m['title']
    r = client.get('/api/v1/results/mock/%d' % eid, headers=_h(tok))
    assert r.status_code == 403 and r.get_json()['code'] == 'needs_card'
    assert client.get('/api/v1/results/mock/%d/pdf' % eid, headers=_h(tok)).status_code == 403
    r = client.post('/api/v1/results/mock/check', headers=_h(tok), json={'pin': 'NOTACARD1234', 'exam_id': eid})
    assert r.status_code == 400 and r.get_json()['code'] == 'bad_pin'

    # one check of the card opens it (the failed try above used none)
    r = client.post('/api/v1/results/mock/check', headers=_h(tok), json={'pin': pin.lower(), 'exam_id': eid})
    assert r.status_code == 200, r.get_data(as_text=True)
    d = r.get_json()
    assert d['uses_left'] == 2
    res = d['result']
    assert res['credits'] == 4 and res['sat'] == 5 and res['absences'] == 1 and res['five_credits_with_core'] is False
    eco = next(s for s in res['subjects'] if s['subject'] == 'Economics')
    assert eco['absent'] and eco['remark'] == 'Absent' and eco['grade'] == ''
    eng = next(s for s in res['subjects'] if s['subject'] == 'English Language')
    assert eng['grade'] == 'A1' and eng['remark'] == 'Excellent'

    # stays open: no card needed again, and the slip downloads
    assert next(x for x in client.get('/api/v1/results/mocks', headers=_h(tok)).get_json()['mocks'] if x['id'] == eid)['unlocked']
    assert client.get('/api/v1/results/mock/%d' % eid, headers=_h(tok)).status_code == 200
    r = client.get('/api/v1/results/mock/%d/pdf' % eid, headers=_h(tok))
    assert r.status_code == 200 and r.mimetype == 'application/pdf' and r.data[:4] == b'%PDF'

    # the card is now this student's; opening a term with it still works as before (not checked here),
    # and unlocking a mock does not unlock a term
    from routes.api_v1.student import _unlocked
    with app.app_context():
        from models import Term
        assert all(not _unlocked(student['id'], t.id) for t in Term.query.all())
        set_released(eid, False)
    assert client.get('/api/v1/results/mock/%d' % eid, headers=_h(tok)).status_code == 404


def test_release_switch_on_the_edit_form(app, auth_client, student):  # noqa: F811
    """Staff turn it on from the mock's Edit form; a form without the switch (an
    older staff app copy) leaves it alone."""
    from tests.conftest import auth_csrf
    from utils.mock_waec_release import is_released
    eid = _mock(app, student['id'], 9)
    page = auth_client.get('/mock-waec/exam/%d/edit' % eid).get_data(as_text=True)
    assert 'Release results to students' in page
    base = {'name': 'Mock X', 'exam_date': '2026-11-10', '_csrf_token': auth_csrf(auth_client)}
    auth_client.post('/mock-waec/exam/%d/edit' % eid, data=dict(base, release_field='1', results_released='1'))
    with app.app_context():
        assert is_released(eid)
    assert 'Released' in auth_client.get('/mock-waec/').get_data(as_text=True)
    auth_client.post('/mock-waec/exam/%d/edit' % eid, data=dict(base, _csrf_token=auth_csrf(auth_client)))
    with app.app_context():
        assert is_released(eid)                      # no switch on the form: unchanged
    auth_client.post('/mock-waec/exam/%d/edit' % eid, data=dict(base, release_field='1', _csrf_token=auth_csrf(auth_client)))
    with app.app_context():
        assert not is_released(eid)
