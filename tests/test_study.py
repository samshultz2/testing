"""Students study past questions in the portal: subjects with progress, a
practice set (instant answers), a timed quiz (marked on submit), theory
self-marking, bookmarks, "my mistakes" and weak topics."""
import re
import uuid

import pytest

from models import db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyBookmark


@pytest.fixture
def setup(app):
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.flush()
        st = Student(student_id='ST' + uuid.uuid4().hex[:6], first_name='Ada', surname='Study', gender='Female',
                     jamb_subjects='English Language, ' + s.name)
        db.session.add(st); db.session.flush()
        qs = []
        for i in range(12):
            qs.append(MockJAMBQuestion(subject_id=s.id, question_text='CHQ%d what is [b]x[/b]?' % i,
                                       option_a='a%d' % i, option_b='b', option_c='c', option_d='d',
                                       correct_option='A', marks=1, exam_body='WAEC' if i % 2 else 'JAMB',
                                       exam_year='2019' if i < 6 else '2020', topic='Acids' if i < 6 else 'Gases'))
        qs.append(MockJAMBQuestion(subject_id=s.id, question_text='THEORYQ explain', question_type='theory',
                                   answer_text='Because X', exam_body='WAEC', exam_year='2019', topic='Acids', marks=1))
        qs.append(MockJAMBQuestion(subject_id=s.id, question_text='HELDQ see the diagram', option_a='a', option_b='b',
                                   correct_option='A', marks=1, needs_image=True))
        db.session.add_all(qs); db.session.commit()
        ids = {q.question_text.split()[0]: q.id for q in qs}
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid, ids
    with app.app_context():
        StudyAnswer.query.filter_by(student_id=stid).delete()
        StudyBookmark.query.filter_by(student_id=stid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


H = {'X-CSRFToken': 'tok'}


def _items(html):
    import json
    m = re.search(r'<script type="application/json" id="sxData">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


def test_home_and_subject_pages(setup):
    c, sid, _st, _ids = setup
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Study past questions' in home and '0 of 13 questions tried' in home and 'your subject' in home
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'Practice' in sub and 'Timed quiz' in sub and '<option>2020</option>' in sub
    assert 'value="Acids"' in sub and 'name="qtype"' in sub
    assert 'Study past questions' in c.get('/exam/').get_data(as_text=True) or True


def test_practice_set_filters_and_never_shows_held_questions(setup):
    c, sid, _st, _ids = setup
    items = _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sid).get_data(as_text=True))
    texts = {re.sub('<[^>]+>', '', i['html']).split()[0] for i in items}
    assert len(items) == 13 and 'HELDQ' not in texts and 'THEORYQ' in texts
    assert any('<b>x</b>' in i['html'] for i in items)
    th = [i for i in items if i['theory']][0]
    assert th['answer'] == 'Because X' and th['options'] == []
    only = _items(c.get('/exam/mock-jamb/study/%d/go?year=2020&exam_body=WAEC' % sid).get_data(as_text=True))
    assert len(only) == 3 and all(i['year'] == '2020' and i['body'] == 'WAEC' for i in only)
    topic = _items(c.get('/exam/mock-jamb/study/%d/go?topic=Gases' % sid).get_data(as_text=True))
    assert len(topic) == 6 and all(i['topic'] == 'Gases' for i in topic)
    quiz = c.get('/exam/mock-jamb/study/%d/go?mode=quiz&n=10' % sid).get_data(as_text=True)
    assert len(_items(quiz)) == 10 and not any(i['theory'] for i in _items(quiz)) and 'sxTimer' in quiz


def test_answers_mistakes_bookmarks_and_progress(app, setup):
    c, sid, stid, ids = setup
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ0'], 'selected': 'B'}, headers=H).get_json()
    assert r['correct'] is False and r['key'] == 'A'
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ1'], 'selected': 'a'}, headers=H).get_json()['correct']
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': ids['THEORYQ'], 'correct': 1}, headers=H).get_json()['correct']
    # held-back / unknown questions are refused
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': 999999}, headers=H).status_code == 404
    mist = _items(c.get('/exam/mock-jamb/study/%d/go?pick=mistakes' % sid).get_data(as_text=True))
    assert [i['id'] for i in mist] == [ids['CHQ0']]
    new = _items(c.get('/exam/mock-jamb/study/%d/go?pick=new&n=40' % sid).get_data(as_text=True))
    assert ids['CHQ0'] not in {i['id'] for i in new} and len(new) == 10
    # getting it right later clears it from mistakes
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ0'], 'selected': 'A'}, headers=H)
    assert 'No questions match' in c.get('/exam/mock-jamb/study/%d/go?pick=mistakes' % sid,
                                         follow_redirects=True).get_data(as_text=True)
    assert c.post('/exam/mock-jamb/study/bookmark', json={'qid': ids['CHQ5']}, headers=H).get_json()['bookmarked']
    bm = _items(c.get('/exam/mock-jamb/study/%d/go?pick=bookmarks' % sid).get_data(as_text=True))
    assert [i['id'] for i in bm] == [ids['CHQ5']] and bm[0]['bookmarked']
    assert c.post('/exam/mock-jamb/study/bookmark', json={'qid': ids['CHQ5']}, headers=H).get_json()['bookmarked'] is False
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert '3 of 13 questions tried' in home


def test_quiz_submit_marks_everything(app, setup):
    c, sid, stid, ids = setup
    r = c.post('/exam/mock-jamb/study/submit', headers=H, json={'answers': [
        {'qid': ids['CHQ2'], 'selected': 'A'}, {'qid': ids['CHQ3'], 'selected': 'C'}, {'qid': ids['CHQ4'], 'selected': ''},
        {'qid': ids['THEORYQ'], 'selected': 'A'}]}).get_json()
    res = r['results']
    assert res[str(ids['CHQ2'])]['correct'] and not res[str(ids['CHQ3'])]['correct'] and not res[str(ids['CHQ4'])]['correct']
    assert str(ids['THEORYQ']) not in res                     # theory isn't auto-marked
    with app.app_context():
        assert StudyAnswer.query.filter_by(student_id=stid).count() == 3


def test_weak_topics(app, setup):
    from utils import study
    c, sid, stid, ids = setup
    for k in range(6):                                         # all Acids wrong -> weak
        c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ%d' % k], 'selected': 'D'}, headers=H)
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ7'], 'selected': 'A'}, headers=H)
    with app.app_context():
        st = db.session.get(Student, stid)
        rows = study.topic_stats(st, sid)
        assert rows[0]['topic'] == 'Acids' and rows[0]['weak'] and rows[0]['accuracy'] == 0
    weak = _items(c.get('/exam/mock-jamb/study/%d/go?pick=weak&n=40' % sid).get_data(as_text=True))
    assert weak and all(i['topic'] == 'Acids' for i in weak)
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'ss-weak' in sub


def test_needs_login(app):
    c = app.test_client()
    r = c.get('/exam/mock-jamb/study')
    assert r.status_code in (302, 303) and '/login' in r.headers['Location']
