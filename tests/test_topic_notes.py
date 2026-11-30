"""Topic notes: lesson notes per topic written from past questions (AI draft →
teacher publishes) and the free past-questions-with-answers list."""
import sys
import types
import uuid

import pytest

from models import db, Subject, Student, MockJAMBQuestion, TopicNote
from tests.conftest import auth_csrf

H = {'X-CSRFToken': 'tok'}

NOTES = """## Key ideas
### Mendel's laws
- A **monohybrid** cross of two hybrids gives a 3 : 1 ratio.
- <script>alert(1)</script> is shown as text.
## Worked examples
1. Cross Tt x Tt, the tall : short ratio is \\(3:1\\).
## Common traps
- 1 : 2 : 1 is the genotype ratio, not the phenotype ratio.
## Quick revision
- Alleles separate at meiosis."""


@pytest.fixture
def bio(app):
    with app.app_context():
        s = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='TN' + uuid.uuid4().hex[:6], first_name='Tola', surname='Notes', gender='Male',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        for i in range(6):
            db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='Genetics Q%d: ratio of Tt x Tt?' % i,
                                            option_a='3:1', option_b='1:1', option_c='1:2:1', option_d='2:1',
                                            correct_option='A', marks=1, topic='Genetics', exam_body='JAMB',
                                            exam_year=str(2010 + i), explanation='Dominant hides recessive.' if i == 0 else None))
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='Ecology Q: a food chain starts with',
                                        option_a='producers', option_b='herbivores', option_c='decomposers',
                                        option_d='carnivores', correct_option='A', marks=1, topic='Ecology'))
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='Novel-like Q', option_a='x', option_b='y',
                                        correct_option='A', marks=1, topic='Genetics', section='novel'))
        db.session.commit()
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid
    with app.app_context():
        TopicNote.query.filter_by(subject_id=sid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def _fake_ai(monkeypatch, text=NOTES, calls=None):
    from utils import study_work
    calls = calls if calls is not None else []

    def fake_create(client, model, max_tokens, **kw):
        calls.append(kw['messages'][0]['content'])
        return types.SimpleNamespace(content=[types.SimpleNamespace(text=text)], stop_reason='end_turn')
    monkeypatch.setitem(sys.modules, 'anthropic', types.SimpleNamespace(Anthropic=lambda api_key=None: object()))
    monkeypatch.setattr('utils.ai_tag_params.create', fake_create)
    monkeypatch.setattr(study_work, '_ai_cfg', lambda: {'installed': True, 'has_key': True, 'key': 'k',
                                                        'model': 'claude-opus-5-5'})
    return calls


def test_render_is_safe_and_structured():
    from utils.topic_notes import render
    html = str(render(NOTES))
    assert '<h3>Key ideas</h3>' in html and "<h4>Mendel&#39;s laws</h4>" in html
    assert '<b>monohybrid</b>' in html and '<ol>' in html and '<ul>' in html
    assert '<script>' not in html and '&lt;script&gt;' in html
    assert '\\(3:1\\)' in html                                         # maths left for MathJax


def test_students_see_past_questions_before_any_lesson(app, bio):
    c, sid, _st = bio
    page = c.get('/exam/mock-jamb/study/%d/notes?topic=Genetics' % sid).get_data(as_text=True)
    assert 'Lesson notes for this topic are coming' in page and 'class="tn-tabs"' not in page
    assert page.count('class="tn-q"') == 6 and 'Novel-like' not in page   # novel questions left out
    assert '3:1' in page and 'Dominant hides recessive.' in page and 'Practise Genetics' in page
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'study/%d/notes?topic=Genetics' % sid in sub


def test_ai_draft_teacher_publishes_then_students_read(app, bio, auth_client, monkeypatch):
    c, sid, _st = bio
    calls = _fake_ai(monkeypatch)
    tok = auth_csrf(auth_client)
    page = auth_client.get('/mock-jamb/study/notes?subject_id=%d' % sid).get_data(as_text=True)
    assert 'Genetics' in page and 'Ecology' in page and '6 past questions' in page
    r = auth_client.post('/mock-jamb/study/notes/write', data={'_csrf_token': tok, 'subject_id': sid, 'topic': 'Genetics'})
    assert r.status_code in (302, 303)
    assert len(calls) == 1 and 'Genetics Q0' in calls[0] and 'Answer: A. 3:1' in calls[0] and 'Novel-like' not in calls[0]
    with app.app_context():
        note = TopicNote.query.filter_by(subject_id=sid, topic='Genetics').one()
        assert note.status == 'draft' and note.source == 'ai' and note.question_count == 6
        nid = note.id
    # a draft is not shown to students
    assert 'Mendel' not in c.get('/exam/mock-jamb/study/%d/notes?topic=Genetics' % sid).get_data(as_text=True)
    edit = auth_client.get('/mock-jamb/study/notes/%d' % nid).get_data(as_text=True)
    assert 'What students see' in edit and '<b>monohybrid</b>' in edit
    auth_client.post('/mock-jamb/study/notes/%d' % nid, data={'_csrf_token': tok, 'action': 'publish',
                                                             'body': NOTES + '\n- Checked by Mr Ade.'})
    with app.app_context():
        note = db.session.get(TopicNote, nid)
        assert note.status == 'published' and note.source == 'staff'
    page = c.get('/exam/mock-jamb/study/%d/notes?topic=Genetics' % sid).get_data(as_text=True)
    assert 'class="tn-tabs"' in page and 'Mendel' in page and 'Checked by Mr Ade' in page and 'From your teachers' in page
    assert 'ss-nb' in c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)   # "notes" badge on the topic
    auth_client.post('/mock-jamb/study/notes/%d' % nid, data={'_csrf_token': tok, 'action': 'unpublish', 'body': NOTES})
    assert 'Mendel' not in c.get('/exam/mock-jamb/study/%d/notes?topic=Genetics' % sid).get_data(as_text=True)


def test_write_all_missing_topics_and_outdated(app, bio, auth_client, monkeypatch):
    from utils import topic_notes as tn
    c, sid, _st = bio
    calls = _fake_ai(monkeypatch)
    tok = auth_csrf(auth_client)
    auth_client.post('/mock-jamb/study/notes/write', data={'_csrf_token': tok, 'subject_id': sid})
    with app.app_context():
        assert {n.topic for n in TopicNote.query.filter_by(subject_id=sid).all()} == {'Genetics', 'Ecology'}
        assert len(calls) == 2
        note = tn.note_for(sid, 'Genetics')
        assert not tn.is_outdated(note, 6) and tn.is_outdated(note, 16)
    # a broken reply is recorded, nothing published
    _fake_ai(monkeypatch, text='Sorry, I cannot help with that.')
    with app.app_context():
        n = tn.write_note(sid, 'Ecology')
        assert n.error and 'incomplete' in n.error


def test_school_adds_and_removes_a_jamb_novel(app, auth_client):
    from models import SchoolSettings
    from utils import myschool as ms
    tok = auth_csrf(auth_client)
    try:
        r = auth_client.post('/mock-jamb/study/novels', data={
            '_csrf_token': tok, 'title': 'Morning   Rain', 'author': 'Ada Obi', 'first': 2031,
            'characters': 'Ezinne, Kachi'})
        assert r.status_code in (302, 303)
        with app.test_request_context():
            assert ms.novel_for_year(2031) == 'Morning Rain — Ada Obi'
            assert ms.current_novel(2040) == 'Morning Rain — Ada Obi'          # no last year: still current
            assert 'Wounds to Wings' in ms.novel_for_year(2028)                # built-in years untouched
            assert any(c['title'] == 'Morning Rain' and c['years'] == '2031 onwards' for c in ms.novel_catalogue())
            assert ms.book_from_characters('Why did Ezinne leave the village?') == 'Morning Rain — Ada Obi'
        page = auth_client.get('/mock-jamb/study').get_data(as_text=True)
        assert 'JAMB novels' in page and 'Morning Rain' in page and 'added by your school' in page
        auth_client.post('/mock-jamb/study/novels', data={'_csrf_token': tok, 'action': 'remove', 'title': 'Morning Rain'})
        with app.test_request_context():
            assert not any(c['title'] == 'Morning Rain' for c in ms.novel_catalogue())
    finally:
        with app.app_context():
            SchoolSettings.query.filter_by(key=ms.CUSTOM_NOVELS_KEY).delete(); db.session.commit()
