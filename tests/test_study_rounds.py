"""Every finished practice set, timed quiz, quick drill and Learn in steps
round keeps its score, shown under "Your recent scores" on the website and in
the app."""
import pytest

from models import db, StudyRound, ApiToken
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)

H = {'X-CSRFToken': 'tok'}


@pytest.fixture
def rounds(app, four):
    c, sids, stid = four
    with c.session_transaction() as sess:
        sess['_csrf_token'] = 'tok'
    yield c, sids, stid
    with app.app_context():
        StudyRound.query.filter_by(student_id=stid).delete()
        ApiToken.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_website_saves_and_shows_the_score(app, rounds):
    c, sids, stid = rounds
    r = c.post('/exam/mock-jamb/study/round', headers=H,
               json={'subject_id': sids[1], 'mode': 'quiz', 'correct': 7, 'answered': 9, 'asked': 10, 'topic': 'Acids'})
    assert r.get_json()['ok']
    # impossible numbers are kept in range; nothing answered saves nothing
    c.post('/exam/mock-jamb/study/round', headers=H,
           json={'subject_id': sids[1], 'mode': 'drill', 'correct': 50, 'answered': 5, 'asked': 3})
    assert not c.post('/exam/mock-jamb/study/round', headers=H,
                      json={'subject_id': sids[1], 'mode': 'practice', 'correct': 0, 'answered': 0, 'asked': 10}).get_json()['ok']
    assert not c.post('/exam/mock-jamb/study/round', headers=H,
                      json={'subject_id': sids[1], 'mode': 'hack', 'correct': 1, 'answered': 1, 'asked': 1}).get_json()['ok']
    with app.app_context():
        rows = StudyRound.query.filter_by(student_id=stid).order_by(StudyRound.id).all()
        assert [(x.mode, x.correct, x.answered, x.asked) for x in rows] == [('quiz', 7, 9, 10), ('drill', 3, 3, 3)]
    page = c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    assert 'Your recent scores' in page and '7 of 9 right' in page and 'Timed quiz · Acids' in page
    assert '1 skipped' in page and '78%' in page


def test_session_page_sends_the_score(app, rounds):
    c, sids, _st = rounds
    html = c.get('/exam/mock-jamb/study/%d/go?mode=quiz&n=5' % sids[1]).get_data(as_text=True)
    assert '/exam/mock-jamb/study/round' in html and '"subject_id": %d' % sids[1] in html
    daily = c.get('/exam/mock-jamb/study/daily').get_data(as_text=True)
    assert '"round": ""' in daily


def test_app_saves_and_lists_the_score(app, client, rounds):
    _c, sids, stid = rounds
    t = _tok(app, client, stid)
    r = client.post('/api/v1/study/round', headers=_h(t),
                    json={'subject_id': sids[1], 'mode': 'steps', 'correct': 4, 'answered': 5, 'asked': 5,
                          'topic': 'Acids', 'step': 'Step 1: Basics'}).get_json()
    assert r['ok'] and r['rounds'][0]['label'] == 'Learn in steps' and r['rounds'][0]['pct'] == 80
    sub = client.get('/api/v1/study/subjects/%d' % sids[1], headers=_h(t)).get_json()
    assert sub['rounds'][0]['step'] == 'Step 1: Basics' and sub['rounds'][0]['correct'] == 4
    q = client.get('/api/v1/study/subjects/%d/questions?mode=practice&n=5&topic=Acids' % sids[1], headers=_h(t)).get_json()
    assert q.get('subject_id') == sids[1] or q.get('code') == 'empty'
