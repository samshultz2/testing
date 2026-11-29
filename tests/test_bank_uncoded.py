"""The 'Not yet coded' page: every coded subject's uncoded questions in one
place, and coding several of them with one syllabus item."""
import uuid

import pytest

from models import db, Subject, MockJAMBSyllabus, MockJAMBSyllabusNode, MockJAMBQuestion
from tests.conftest import auth_csrf


@pytest.fixture
def econ(app):
    from utils.jamb_syllabus_import import import_syllabus
    with app.app_context():
        s = Subject(name='Economics', is_active=True); db.session.add(s); db.session.commit()
        import_syllabus(s, open('data/jamb_syllabi/economics.json').read(), fmt='json')
        qs = [MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, exam_year='2018', section='micro',
                               topic='Demand and Supply', question_text='UNC%d %s' % (i, uuid.uuid4().hex[:5]),
                               option_a='a', option_b='b', correct_option='A', marks=1) for i in range(3)]
        novel = MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, section='novel', question_text='NOVELQ',
                                 option_a='a', option_b='b', correct_option='A', marks=1)
        db.session.add_all(qs + [novel]); db.session.commit()
        ids = [q.id for q in qs]
        sid = s.id
    yield sid, ids
    with app.app_context():
        y = MockJAMBSyllabus.query.filter_by(subject_id=sid).first()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        MockJAMBSyllabusNode.query.filter_by(syllabus_id=y.id).delete()
        db.session.delete(y); db.session.delete(db.session.get(Subject, sid)); db.session.commit()


def test_page_lists_uncoded_with_counts(app, auth_client, econ):
    sid, ids = econ
    html = auth_client.get('/mock-jamb/bank/uncoded?subject_id=%d' % sid).get_data(as_text=True)
    assert html.count('class="uc-q"') == 3 and 'NOVELQ' not in html          # Novel questions aren't listed
    assert 'Economics<em>3</em>' in html and 'was: Demand and Supply' in html
    assert 'The Theory of Demand' in html                                     # coded syllabus picker


def test_code_several_at_once(app, auth_client, econ):
    from utils.coded_topics import coded_tree
    sid, ids = econ
    with app.app_context():
        dem = next(t for t in coded_tree(sid) if t['title'] == 'The Theory of Demand')
        code = dem['subtopics'][0]['id']
    r = auth_client.post('/mock-jamb/bank/uncoded/assign', data={
        '_csrf_token': auth_csrf(auth_client), 'subject_id': sid, 'code': code, 'ids': ids[:2]})
    assert r.status_code == 302
    with app.app_context():
        a, b, c = (db.session.get(MockJAMBQuestion, i) for i in ids)
        assert a.syllabus_item_code == code and b.syllabus_item_code == code and not c.syllabus_item_code
        assert a.section == 'dem' and a.topic == dem['title'] and a.subtopic == dem['subtopics'][0]['title']
    html = auth_client.get('/mock-jamb/bank/uncoded?subject_id=%d' % sid).get_data(as_text=True)
    assert html.count('class="uc-q"') == 1


def test_code_from_another_subject_refused(app, auth_client, econ):
    sid, ids = econ
    r = auth_client.post('/mock-jamb/bank/uncoded/assign', data={
        '_csrf_token': auth_csrf(auth_client), 'subject_id': sid, 'code': 'MATH.NUM.1', 'ids': ids})
    assert r.status_code == 302
    with app.app_context():
        assert all(not db.session.get(MockJAMBQuestion, i).syllabus_item_code for i in ids)


def test_filter_by_downloaded_topic(app, auth_client, econ):
    sid, ids = econ
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, ids[0]); q.topic = 'Elasticity'; db.session.commit()
    html = auth_client.get('/mock-jamb/bank/uncoded?subject_id=%d' % sid).get_data(as_text=True)
    assert 'Demand and Supply (2)' in html and 'Elasticity (1)' in html
    html = auth_client.get('/mock-jamb/bank/uncoded', query_string={'subject_id': sid, 'was': 'Elasticity'}).get_data(as_text=True)
    assert html.count('class="uc-q"') == 1 and 'name="was" value="Elasticity"' in html
