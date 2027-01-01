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
