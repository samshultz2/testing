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


def test_scores_leave_the_list_an_hour_after_the_set(app, client, rounds):
    """'Your recent scores' shows only sets finished in the last hour; older
    ones stay saved but are no longer listed (website and app)."""
    from datetime import timedelta
    from utils.timeutil import now
    _c, sids, stid = rounds
    with app.app_context():
        db.session.add_all([
            StudyRound(student_id=stid, subject_id=sids[1], mode='quiz', correct=3, answered=4, asked=4,
                       created_at=now() - timedelta(minutes=20)),
            StudyRound(student_id=stid, subject_id=sids[1], mode='drill', correct=1, answered=4, asked=4,
                       created_at=now() - timedelta(minutes=70))])
        db.session.commit()
    t = _tok(app, client, stid)
    r = client.post('/api/v1/study/round', headers=_h(t),
                    json={'subject_id': sids[1], 'mode': 'steps', 'correct': 2, 'answered': 2, 'asked': 2}).get_json()
    assert [x['mode'] for x in r['rounds']] == ['steps', 'quiz']
    with app.app_context():
        assert StudyRound.query.filter_by(student_id=stid).count() == 3     # the old one is still saved


# ---- reviewing a set from the list ---------------------------------------------------

def _answers(app, stid, sid, picks, mode='practice', ago_min=5):
    """Answer the subject's T1 questions: picks = 'A' (right) / 'B' (wrong) each."""
    from datetime import datetime, timedelta
    from models import MockJAMBQuestion, StudyAnswer
    with app.app_context():
        qs = (MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1')
              .order_by(MockJAMBQuestion.id).all())[:len(picks)]
        at = datetime.now() - timedelta(minutes=ago_min)
        for q, p in zip(qs, picks):
            if q.id == qs[0].id:
                q.explanation = 'Because \\( x = 2 \\).'
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, selected=p,
                                       is_correct=p == 'A', mode=mode, created_at=at))
        db.session.commit()
        return [q.id for q in qs]


def test_review_a_recent_score_website_and_app(app, client, rounds):
    c, sids, stid = rounds
    ids = _answers(app, stid, sids[1], ['A', 'B', 'B', 'A'])
    r = c.post('/exam/mock-jamb/study/round', headers=H,
               json={'subject_id': sids[1], 'mode': 'practice', 'correct': 2, 'answered': 4, 'asked': 4,
                     'topic': 'T1', 'qids': ids + ['x', -3]}).get_json()
    rid = r['id']
    with app.app_context():
        assert db.session.get(StudyRound, rid).question_ids == '[%s]' % ', '.join(map(str, ids))
    page = c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    assert '/exam/mock-jamb/study/round/%d' % rid in page and 'Review' in page
    html = c.get('/exam/mock-jamb/study/round/%d' % rid).get_data(as_text=True)
    assert '50%' in html and '2 of 4 right' in html and 'What I got wrong (2)' in html and 'All 4' in html
    assert html.count('You chose:') == 2 and 'Because \\( x = 2 \\).' in html and 'Why is that the answer?' in html
    t = _tok(app, client, stid)
    d = client.get('/api/v1/study/round/%d' % rid, headers=_h(t)).get_json()
    assert d['pct'] == 50 and d['wrong'] == 2 and [x['ok'] for x in d['rows']] == [True, False, False, True]
    assert d['rows'][1]['mine'] == 'B' and d['rows'][1]['key'] == 'A' and d['rows'][0]['explain']
    # a set saved by an older app (no question list): found from the answers just before it
    ids2 = _answers(app, stid, sids[2], ['B', 'A', 'A'], ago_min=2)
    old = client.post('/api/v1/study/round', headers=_h(t),
                      json={'subject_id': sids[2], 'mode': 'quiz', 'correct': 2, 'answered': 3, 'asked': 3}).get_json()['id']
    d2 = client.get('/api/v1/study/round/%d' % old, headers=_h(t)).get_json()
    assert [x['id'] for x in d2['rows']] == ids2 and d2['wrong'] == 1


def test_review_only_while_on_the_list_and_only_your_own(app, client, rounds):
    from datetime import timedelta
    from models import Student
    from utils.timeutil import now
    c, sids, stid = rounds
    with app.app_context():
        gone = StudyRound(student_id=stid, subject_id=sids[1], mode='quiz', correct=1, answered=2, asked=2,
                          created_at=now() - timedelta(minutes=61))
        other = Student(student_id='RVX1', first_name='Other', surname='One', gender='Male')
        db.session.add_all([gone, other]); db.session.flush()
        theirs = StudyRound(student_id=other.id, subject_id=sids[1], mode='quiz', correct=1, answered=2, asked=2,
                            created_at=now())
        db.session.add(theirs); db.session.commit()
        gone_id, theirs_id, other_id = gone.id, theirs.id, other.id
    r = c.get('/exam/mock-jamb/study/round/%d' % gone_id)
    assert r.status_code == 302                                     # left the list after an hour
    assert c.get('/exam/mock-jamb/study/round/%d' % theirs_id).status_code == 302
    t = _tok(app, client, stid)
    assert client.get('/api/v1/study/round/%d' % gone_id, headers=_h(t)).status_code == 404
    assert client.get('/api/v1/study/round/%d' % theirs_id, headers=_h(t)).status_code == 404
    with app.app_context():
        StudyRound.query.filter_by(student_id=other_id).delete()
        db.session.delete(db.session.get(Student, other_id)); db.session.commit()
