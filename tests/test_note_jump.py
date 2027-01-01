"""A wrong answer opens the notes at the line that answers it."""
import uuid
from types import SimpleNamespace as NS

from tests.test_study_more import four  # noqa: F401
from utils import note_jump
from utils import topic_notes as tn

BODY = '''## Photosynthesis
- Green plants make glucose from carbon dioxide and water using light energy; chlorophyll traps the light.
- Oxygen is given off as a by-product.

## Respiration
- Glucose is broken down in the mitochondria to release energy as ATP.
- Anaerobic respiration in yeast gives ethanol and carbon dioxide.
'''


def q(text, right_text, expl=''):
    return NS(id=9, question_text=text, options=[('A', 'Starch'), ('B', right_text)], correct_option='B', explanation=expl)


def test_marks_the_line_that_answers_the_question():
    html, ok = note_jump.mark(tn.render(BODY), q('What does yeast produce in anaerobic respiration?', 'Ethanol and carbon dioxide'))
    assert ok
    s = str(html)
    at = s.index('id="tn-here"')
    assert s[at - 4:at] == '<li ' and 'yeast gives ethanol' in s[at:at + 300] and s.count('id="tn-here"') == 1
    assert '👉 This is what the question tested' in s


def test_no_fit_leaves_the_notes_alone():
    html, ok = note_jump.mark(tn.render(BODY), q('Who won the 1966 World Cup?', 'England'))
    assert not ok and 'tn-here' not in str(html)


def test_website_notes_open_at_the_line(app, four):
    from models import db, TopicNote, MockJAMBQuestion
    client, sids, stid = four
    topic = 'Plants ' + uuid.uuid4().hex[:4]
    with app.app_context():
        db.session.add(TopicNote(subject_id=sids[3], topic=topic, status='published', source='staff', body=BODY))
        qq = MockJAMBQuestion(subject_id=sids[3], question_text='Which gas is given off by green plants in light?',
                              option_a='Nitrogen', option_b='Oxygen', correct_option='B', marks=1, exam_body='JAMB',
                              topic=topic, exam_year='2020')
        db.session.add(qq)
        db.session.commit()
        qid = qq.id
    r = client.get('/exam/mock-jamb/study/%d/notes?q=%d' % (sids[3], qid))          # topic found from the question
    assert r.status_code == 200
    page = r.data.decode()
    at = page.index('id="tn-here"')
    assert 'Oxygen is given off' in page[at:at + 300] and "getElementById('tn-here')" in page
    # a question from another subject is ignored (no mark, no error)
    r2 = client.get('/exam/mock-jamb/study/%d/notes?topic=%s&q=%d' % (sids[0], 'T1', qid))
    assert r2.status_code == 200 and 'id="tn-here"' not in r2.data.decode()


def test_links_under_wrong_answers():
    from pathlib import Path
    js = Path('static/js/study_session.js').read_text()
    assert "Read this in the notes" in js and "'&q=' + q.id" in js
    for t in ('study_paper_result.html', 'study_round_review.html'):
        assert 'q=r.id' in Path('templates/mock_jamb/' + t).read_text()
    assert "type === 'notes'" in Path('mobile/src/screens/PaperScreens.tsx').read_text()
    assert "q: q.id" in Path('mobile/src/screens/PracticeScreen.tsx').read_text()


def test_explain_answers_are_kept_under_their_line(app, four):
    from models import db, TopicNote, NoteExplanation, SavedNoteExplanation, Student
    from utils import note_saved
    client, sids, stid = four
    topic = 'Plants ' + uuid.uuid4().hex[:4]
    with app.app_context():
        db.session.add(TopicNote(subject_id=sids[3], topic=topic, status='published', source='staff', body=BODY))
        e = NoteExplanation(subject_id=sids[3], topic=topic, key=uuid.uuid4().hex[:40],
                            text='Oxygen is given off as a by-product.', body='Plants release the oxygen from water.')
        lost = NoteExplanation(subject_id=sids[3], topic=topic, key=uuid.uuid4().hex[:40],
                               text='a line the note no longer has at all', body='Still kept.')
        db.session.add_all([e, lost]); db.session.commit()
        st = db.session.get(Student, stid)
        a = note_saved.save(st, e.id, sids[3], topic)
        assert a and note_saved.save(st, e.id, sids[3], topic) == a          # once only
        note_saved.save(st, lost.id, sids[3], topic)
    r0 = client.get('/exam/mock-jamb/study/%d/notes?topic=%s' % (sids[3], topic))
    page = r0.data.decode()
    assert 'Oxygen is given off' in page, (r0.status_code, r0.headers.get('Location'), page[:300])
    at = page.index('Oxygen is given off')
    box = page.index('data-saved="%d"' % a)
    assert at < box < page.index('Respiration', at), 'shown under its own line'
    assert 'Plants release the oxygen' in page and '💡 Your explanations' in page and 'Still kept.' in page
    assert 'study_note_unsave' not in page and '/notes/unsave' in page
    r = client.post('/exam/mock-jamb/study/%d/notes/unsave' % sids[3], json={'id': a}, headers={'X-CSRFToken': 'tok'})
    assert r.get_json()['ok']
    with app.app_context():
        assert SavedNoteExplanation.query.filter_by(id=a).first() is None
        SavedNoteExplanation.query.filter_by(student_id=stid).delete()
        NoteExplanation.query.filter(NoteExplanation.topic == topic).delete()
        db.session.commit()


def test_explain_saves_for_the_student(app, four):
    from models import db, TopicNote, SavedNoteExplanation, Subject, Student, NoteExplanation
    from utils import note_explain as ne, note_saved
    client, sids, stid = four
    topic = 'Plants ' + uuid.uuid4().hex[:4]
    with app.app_context():
        db.session.add(TopicNote(subject_id=sids[3], topic=topic, status='published', source='staff', body=BODY))
        db.session.commit()
        import utils.study_work as sw
        old = sw.ai_on
        sw.ai_on = lambda: True
        try:
            r = ne.explain(db.session.get(Student, stid), db.session.get(Subject, sids[3]), topic,
                           'Oxygen is given off as a by-product.', ask_fn=lambda *a: 'Because water is split.')
        finally:
            sw.ai_on = old
        assert r['status'] == 'ok' and r['id']
        sid = note_saved.save(db.session.get(Student, stid), r['id'], sids[3], topic)
        assert db.session.get(SavedNoteExplanation, sid).topic == topic
        SavedNoteExplanation.query.filter_by(student_id=stid).delete()
        NoteExplanation.query.filter(NoteExplanation.topic == topic).delete()
        db.session.commit()


def test_text_size_is_kept_for_the_student(app, four):
    from models import db, TopicNote
    client, sids, stid = four
    topic = 'Plants ' + uuid.uuid4().hex[:4]
    with app.app_context():
        db.session.add(TopicNote(subject_id=sids[3], topic=topic, status='published', source='staff', body=BODY))
        db.session.commit()
    url = '/exam/mock-jamb/study/%d/notes?topic=%s' % (sids[3], topic)
    page = client.get(url).data.decode()
    assert '.tn-pane .tn-lesson{font-size:100%}' in page and 'aria-label="Bigger text"' in page
    r = client.post('/exam/mock-jamb/study/notes/size', json={'size': 128}, headers={'X-CSRFToken': 'tok'})
    assert r.get_json() == {'ok': True, 'size': 130}                 # nearest allowed size
    assert '.tn-pane .tn-lesson{font-size:130%}' in client.get(url).data.decode()
    assert client.post('/exam/mock-jamb/study/notes/size', json={'size': 'big'},
                       headers={'X-CSRFToken': 'tok'}).get_json()['ok'] is False
    from pathlib import Path
    app_src = Path('mobile/src/screens/StudyMoreScreens.tsx').read_text()
    assert "api.post('/study/notes/size'" in app_src and 'NOTE_SIZES = [85, 100, 115, 130, 150]' in app_src
    from utils.note_places import SIZES
    assert SIZES == (85, 100, 115, 130, 150)
