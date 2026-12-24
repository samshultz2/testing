"""Formula / fact sheets: ready-made per subject, a teacher can rewrite or
hide one, students see it on the subject page, in practice and offline."""
from types import SimpleNamespace

from models import db, SubjectSheet, StudyPaper
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four, _items  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h
from tests.conftest import auth_csrf


def test_ready_made_sheets_by_subject_name():
    from utils import fact_sheets as fs
    from utils import topic_notes as tn
    for name in ('Mathematics', 'General Mathematics', 'Physics', 'Chemistry', 'Biology', 'Economics',
                 'Principles of Accounts', 'Geography'):
        body = fs.ready_body(SimpleNamespace(name=name))
        assert body and '## ' in body, name
        html = str(tn.render(body))
        assert '<h3>' in html and '<script' not in html
    assert 'v = u + at' in fs.ready_body(SimpleNamespace(name='Physics'))
    assert fs.ready_body(SimpleNamespace(name='Literature in English')) == ''


def test_teacher_sheet_reaches_students_everywhere(app, client, auth_client, four):
    c, sids, stid = four
    sid = sids[2]
    try:
        tok = auth_csrf(auth_client)
        assert auth_client.get('/mock-jamb/study/sheet/%d' % sid).status_code == 200
        # nothing yet (the test subject's name carries a tag, so no ready-made sheet)
        assert 'Formula sheet' not in c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
        auth_client.post('/mock-jamb/study/sheet/%d' % sid, data={'_csrf_token': tok, 'action': 'save',
                                                                  'body': '## Motion\n- \\( v = u + at \\)\n'})
        page = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
        assert 'Formula sheet' in page
        assert 'v = u + at' in c.get('/exam/mock-jamb/study/%d/sheet' % sid).get_data(as_text=True)
        sess = c.get('/exam/mock-jamb/study/%d/go?mode=practice&n=5' % sid).get_data(as_text=True)
        assert 'id="sxSheet"' in sess and 'v = u + at' in sess
        quiz = c.get('/exam/mock-jamb/study/%d/go?mode=quiz&n=5' % sid).get_data(as_text=True)
        assert 'id="sxSheet"' not in quiz
        # never in a practice paper (it is timed like the real exam)
        r = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': [sid]})
        paper = c.get(r.headers['Location']).get_data(as_text=True)
        assert 'sxSheet' not in paper and 'v = u + at' not in paper and 'sxNotes' not in paper
        # app
        t = _tok(app, client, stid)
        assert client.get('/api/v1/study/subjects/%d' % sid, headers=_h(t)).get_json()['sheet'] is True
        assert 'v = u + at' in client.get('/api/v1/study/subjects/%d/sheet' % sid, headers=_h(t)).get_json()['html']
        assert client.get('/api/v1/study/subjects/%d/questions?mode=practice&n=5' % sid, headers=_h(t)).get_json()['sheet'] is True
        r = client.post('/api/v1/study/offline/items/%d' % sid, json={'ids': []}, headers=_h(t)).get_json()
        assert 'v = u + at' in r['lessons']['__sheet__']
        # hidden: gone for students
        auth_client.post('/mock-jamb/study/sheet/%d' % sid, data={'_csrf_token': tok, 'action': 'hide'})
        assert client.get('/api/v1/study/subjects/%d/sheet' % sid, headers=_h(t)).status_code == 404
        assert c.get('/exam/mock-jamb/study/%d/sheet' % sid).status_code in (302, 303)
        # back to ready-made (none for this name) removes the row
        auth_client.post('/mock-jamb/study/sheet/%d' % sid, data={'_csrf_token': tok, 'action': 'reset'})
        with app.app_context():
            assert SubjectSheet.query.filter_by(subject_id=sid).first() is None
    finally:
        with app.app_context():
            SubjectSheet.query.filter_by(subject_id=sid).delete()
            StudyPaper.query.filter_by(student_id=stid).delete()
            db.session.commit()
