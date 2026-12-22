"""Challenge a friend: classmates only, same 10 questions, answers only after
playing, scored on the server, notifications, decline and the school switch."""
import uuid

import pytest

from models import (db, Student, StudyAnswer, StudyChallenge, StudyChallengeEntry, SchoolSettings,
                    StudentEnrollment, ApiToken, StudentPresence)
from tests.conftest import enroll_sss3, auth_csrf
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)


@pytest.fixture
def pair(app, four):
    """``four``'s student plus a classmate (also SSS3) and an outsider (no class)."""
    _c, sids, stid = four
    with app.app_context():
        mate = Student(student_id='CH' + uuid.uuid4().hex[:6], first_name='Tobi', surname='Ade', gender='Male')
        out = Student(student_id='CX' + uuid.uuid4().hex[:6], first_name='Out', surname='Sider', gender='Male')
        db.session.add_all([mate, out]); db.session.commit()
        mid, oid = mate.id, out.id
    enroll_sss3(app, mid)
    yield sids, stid, mid, oid
    with app.app_context():
        ids = [c.id for c in StudyChallenge.query.filter(StudyChallenge.created_by.in_([stid, mid, oid])).all()]
        StudyChallengeEntry.query.filter(StudyChallengeEntry.challenge_id.in_(ids or [-1])).delete(synchronize_session=False)
        StudyChallenge.query.filter(StudyChallenge.id.in_(ids or [-1])).delete(synchronize_session=False)
        for i in (mid, oid):
            StudyAnswer.query.filter_by(student_id=i).delete()
            ApiToken.query.filter_by(student_id=i).delete()
            StudentEnrollment.query.filter_by(student_id=i).delete()
            StudentPresence.query.filter_by(student_id=i).delete()
            db.session.delete(db.session.get(Student, i))
        ApiToken.query.filter_by(student_id=stid).delete()
        SchoolSettings.query.filter_by(key='study_challenges').delete()
        db.session.commit()


def test_challenge_a_classmate_end_to_end(app, client, pair):
    sids, stid, mid, oid = pair
    a, b = _tok(app, client, stid), _tok(app, client, mid)
    home = client.get('/api/v1/study/challenges', headers=_h(a)).get_json()
    # other tests may leave students in the same class: check who is and isn't listed
    ids = [m['id'] for m in home['classmates']]
    assert mid in ids and oid not in ids and stid not in ids
    assert next(m['name'] for m in home['classmates'] if m['id'] == mid) == 'Tobi A.'
    assert any(s['id'] == sids[1] for s in home['subjects'])
    # only classmates
    r = client.post('/api/v1/study/challenges', headers=_h(a), json={'friend_id': oid, 'subject_id': sids[1]})
    assert r.status_code == 400 and r.get_json()['code'] == 'not_classmate'
    r = client.post('/api/v1/study/challenges', headers=_h(a), json={'friend_id': mid, 'subject_id': sids[1]})
    assert r.status_code == 201
    cid = r.get_json()['challenge']['id']
    items = r.get_json()['items']
    assert len(items) == 10 and all('correct' not in x and 'explain' not in x for x in items)
    # the friend is told; can't see my score before playing
    upd = client.get('/api/v1/updates', headers=_h(b)).get_json()['items']
    note = next(x for x in upd if x['key'] == 'chal-%d' % cid)
    assert note['screen'] == 'Challenge' and note['params'] == {'id': cid} and 'Sola M.' in note['title']
    # I play: 7 right
    ids = [x['id'] for x in items]
    mine = {str(q): ('A' if k < 7 else 'B') for k, q in enumerate(ids)}
    r = client.post('/api/v1/study/challenges/%d/submit' % cid, headers=_h(a), json={'answers': mine, 'seconds': 95}).get_json()
    assert r['challenge']['my_score'] == 7 and r['challenge']['status'] == 'waiting'
    assert all(x['correct'] == 'A' for x in r['review']) and r['review'][0]['mine'] == 'A'
    assert client.post('/api/v1/study/challenges/%d/submit' % cid, headers=_h(a), json={'answers': mine}).status_code == 409
    # friend's view: questions without answers, my score hidden
    fv = client.get('/api/v1/study/challenges/%d' % cid, headers=_h(b)).get_json()
    assert fv['challenge']['status'] == 'your_turn' and fv['challenge']['friend_score'] is None
    assert [x['id'] for x in fv['items']] == ids and 'correct' not in fv['items'][0]
    # an outsider can't see it
    o = _tok(app, client, oid)
    assert client.get('/api/v1/study/challenges/%d' % cid, headers=_h(o)).status_code == 404
    # friend plays: 9 right → friend wins
    theirs = {str(q): ('A' if k < 9 else 'C') for k, q in enumerate(ids)}
    r = client.post('/api/v1/study/challenges/%d/submit' % cid, headers=_h(b), json={'answers': theirs, 'seconds': 200}).get_json()
    assert r['challenge']['result'] == 'win' and r['challenge']['friend_score'] == 7
    mine_view = client.get('/api/v1/study/challenges/%d' % cid, headers=_h(a)).get_json()
    assert mine_view['challenge']['result'] == 'lose' and mine_view['review'][9]['friend'] == 'C'
    upd = client.get('/api/v1/updates', headers=_h(a)).get_json()['items']
    assert any(x['key'] == 'chaldone-%d' % cid and 'Tobi A. won' in x['title'] for x in upd)
    assert not any(x['key'] == 'chal-%d' % cid for x in client.get('/api/v1/updates', headers=_h(b)).get_json()['items'])
    # answers count as study
    with app.app_context():
        assert StudyAnswer.query.filter_by(student_id=mid, mode='challenge').count() == 10
    lst = client.get('/api/v1/study/challenges', headers=_h(b)).get_json()
    assert lst['wins'] == 1 and lst['played'] == 1
    assert client.get('/api/v1/study', headers=_h(b)).get_json()['challenges'] == {'waiting': 0}


def test_decline_and_school_switch(app, client, pair, auth_client):
    sids, stid, mid, _oid = pair
    a, b = _tok(app, client, stid), _tok(app, client, mid)
    cid = client.post('/api/v1/study/challenges', headers=_h(a), json={'friend_id': mid, 'subject_id': sids[2]}).get_json()['challenge']['id']
    assert client.post('/api/v1/study/challenges/%d/decline' % cid, headers=_h(a)).status_code == 400   # not mine to decline
    assert client.post('/api/v1/study/challenges/%d/decline' % cid, headers=_h(b)).get_json()['ok']
    st = client.get('/api/v1/study/challenges/%d' % cid, headers=_h(a)).get_json()['challenge']
    assert st['status'] == 'declined'
    r = client.post('/api/v1/study/challenges/%d/submit' % cid, headers=_h(a), json={'answers': {}})
    assert r.status_code == 409
    # the school turns challenges off
    auth_client.post('/mock-jamb/study/settings', data={'_csrf_token': auth_csrf(auth_client), 'exam_date': ''})
    assert client.get('/api/v1/study/challenges', headers=_h(a)).status_code == 404
    r = client.post('/api/v1/study/challenges', headers=_h(a), json={'friend_id': mid, 'subject_id': sids[2]})
    assert r.status_code == 404 and r.get_json()['code'] == 'off'
