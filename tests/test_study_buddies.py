"""Study with a friend: classmates only, ask then yes, each sees the other's
effort (streak, this week's count, today, goal) and never scores."""
from models import db, StudyBuddy, StudyAnswer, MockJAMBQuestion
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_challenges import pair  # noqa: F401  (fixture)
from tests.test_study_more import four  # noqa: F401  (fixture)


def test_study_friends_end_to_end(app, client, four, pair):
    c, _sids, _stid = four
    sids, stid, mid, oid = pair
    from models import SchoolSettings
    from utils.study import SETTING_CHALLENGES
    with app.app_context():       # an earlier test may have saved the settings with challenges off
        SchoolSettings.set(SETTING_CHALLENGES, True, 'boolean')
    try:
        t_me, t_mate = _tok(app, client, stid), _tok(app, client, mid)
        r = client.get('/api/v1/study/friends', headers=_h(t_me)).get_json()
        assert [m['id'] for m in r['classmates']] == [mid] and r['classmates'][0]['name'] == 'Tobi A.'
        # outsiders can't be asked
        assert client.post('/api/v1/study/friends', json={'friend_id': oid}, headers=_h(t_me)).status_code == 400
        assert client.post('/api/v1/study/friends', json={'friend_id': mid}, headers=_h(t_me)).status_code == 201
        assert client.post('/api/v1/study/friends', json={'friend_id': mid}, headers=_h(t_me)).status_code == 409
        # the mate sees the request (app home and website home), says yes
        assert client.get('/api/v1/study', headers=_h(t_mate)).get_json()['friends']['waiting'] == 1
        inc = client.get('/api/v1/study/friends', headers=_h(t_mate)).get_json()['incoming']
        assert inc[0]['name'].startswith('Sola')
        assert client.post('/api/v1/study/friends/%d/accept' % inc[0]['id'], headers=_h(t_mate)).status_code == 200
        with app.app_context():
            q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
            db.session.add(StudyAnswer(student_id=mid, question_id=q.id, subject_id=sids[1], selected='A',
                                       is_correct=True, mode='practice'))
            db.session.commit()
        r = client.get('/api/v1/study/friends', headers=_h(t_me)).get_json()
        f = r['friends'][0]
        assert f['name'] == 'Tobi A.' and f['week'] == 1 and f['today'] is True and f['streak'] == 1
        assert not ({'accuracy', 'score', 'answers', 'weak'} & set(f))         # effort only
        assert r['classmates'] == []                                             # already friends
        # website
        page = c.get('/exam/mock-jamb/study/friends').get_data(as_text=True)
        assert 'Tobi A.' in page and 'never your scores' in page
        c.post('/exam/mock-jamb/study/friends', data={'_csrf_token': 'tok', 'action': 'remove', 'id': f['id']})
        with app.app_context():
            assert StudyBuddy.query.filter((StudyBuddy.from_id == stid) | (StudyBuddy.to_id == stid)).count() == 0
        # website ask, and the mate asking back turns it into a yes
        c.post('/exam/mock-jamb/study/friends', data={'_csrf_token': 'tok', 'action': 'ask', 'friend_id': mid})
        assert client.post('/api/v1/study/friends', json={'friend_id': stid}, headers=_h(t_mate)).get_json()['status'] == 'accepted'
    finally:
        with app.app_context():
            StudyBuddy.query.filter((StudyBuddy.from_id.in_([stid, mid])) | (StudyBuddy.to_id.in_([stid, mid]))).delete(synchronize_session=False)
            StudyAnswer.query.filter_by(student_id=mid).delete()
            db.session.commit()
