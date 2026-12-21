"""Mobile app API: offline study (subject download, Daily mixes ahead, sync,
dropping reported questions, the usual study time) and the Home card."""
import datetime

from models import db, MockJAMBQuestion, QuestionReport, StudyAnswer, StudyDaily, Student
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from routes.api_v1.staff_offline import _ms, _now
import pytest


@pytest.fixture(autouse=True)
def _drop_tokens(app, four):
    yield
    from models import ApiToken, StudentPresence
    with app.app_context():
        ApiToken.query.filter_by(student_id=four[2]).delete()
        StudentPresence.query.filter_by(student_id=four[2]).delete()
        db.session.commit()


def test_pack_ahead_sync_and_drop(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    with app.app_context():
        n = MockJAMBQuestion.query.filter_by(subject_id=sids[2], mock_exam_id=None).count()
    pack = client.get('/api/v1/study/offline/pack/%d' % sids[2], headers=_h(tok)).get_json()
    assert pack['total'] == n and len(pack['items']) == n and pack['next'] is None
    assert 'topics' in pack and 'lessons' in pack and 'years' in pack
    assert all(x['correct'] == 'A' for x in pack['items'])
    assert client.get('/api/v1/study/offline/pack/999999', headers=_h(tok)).status_code == 404

    ahead = client.get('/api/v1/study/offline/ahead?days=7', headers=_h(tok)).get_json()
    days = [d['day'] for d in ahead['days']]
    assert len(days) == 7 and days[0] == _now().date().isoformat()
    have = {x['id'] for x in ahead['items']}
    assert all(set(d['ids']) <= have for d in ahead['days'])
    again = client.get('/api/v1/study/offline/ahead?days=7', headers=_h(tok)).get_json()
    assert [d['ids'] for d in again['days']] == [d['ids'] for d in ahead['days']]    # same mixes
    today_ids = ahead['days'][0]['ids']
    online = client.get('/api/v1/study/daily', headers=_h(tok)).get_json()
    assert [x['id'] for x in online['items']] == today_ids                         # online gets the same set

    # the phone is 10 minutes fast: answers two hours ago by its clock
    now = _now().replace(microsecond=0)
    fast = 10 * 60 * 1000
    sent = _ms(now) + fast
    at = _ms(now - datetime.timedelta(hours=2)) + fast
    ids = [x['id'] for x in pack['items']]
    body = {'sent_at': sent,
            'answers': [{'qid': ids[0], 'selected': 'A', 'at': at}, {'qid': ids[1], 'selected': 'B', 'at': at},
                        {'qid': 999999999, 'selected': 'A', 'at': at}],
            'reports': [{'qid': ids[2], 'reason': 'typo', 'note': 'spelt wrong'}],
            'daily': [{'day': now.date().isoformat(), 'correct': 3, 'at': at}],
            'have': {str(sids[2]): ids}}
    r = client.post('/api/v1/study/offline/sync', headers=_h(tok), json=body).get_json()
    assert r['saved'] == 2 and r['reports'] == 1 and r['daily'] == 1
    assert r['removed'] == {str(sids[2]): [ids[2]]}          # the reported one is held back
    assert r['streak'] >= 1 and now.date().isoformat() in r['done_days']
    with app.app_context():
        got = StudyAnswer.query.filter_by(student_id=stid, question_id=ids[0]).all()
        want = now - datetime.timedelta(hours=2)
        assert len(got) == 1 and abs((got[0].created_at - want).total_seconds()) <= 2
        assert StudyAnswer.query.filter_by(student_id=stid, question_id=ids[1]).first().is_correct is False
        row = StudyDaily.query.filter_by(student_id=stid, day=now.date()).first()
        assert row.completed_at is not None and row.correct == 3
        assert QuestionReport.query.filter_by(question_id=ids[2], student_id=stid, status='open').count() == 1
    # sent again after a lost reply: nothing doubles
    r2 = client.post('/api/v1/study/offline/sync', headers=_h(tok), json=body).get_json()
    assert r2['saved'] == 0 and r2['already'] == 2
    with app.app_context():
        assert StudyAnswer.query.filter_by(student_id=stid, question_id=ids[0]).count() == 1
        QuestionReport.query.filter_by(student_id=stid).delete()
        StudyDaily.query.filter_by(student_id=stid).delete()
        db.session.commit()
    assert client.post('/api/v1/study/offline/sync', json=body).status_code == 401


def test_usual_time_and_home_card(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    r = client.get('/api/v1/study/rhythm', headers=_h(tok)).get_json()
    assert r['usual'] is None and r['done'] is False
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        base = _now().replace(hour=19, minute=20, second=0, microsecond=0)
        for k, m in ((1, 10), (2, 20), (3, 40), (4, 5)):
            for extra in (0, 7):
                db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=q.subject_id, selected='A',
                                           is_correct=True, mode='practice',
                                           created_at=base.replace(minute=m) - datetime.timedelta(days=k, minutes=-extra)))
        db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=q.subject_id, selected='A',
                                   is_correct=True, mode='practice',
                                   created_at=base.replace(hour=7) - datetime.timedelta(days=5)))
        db.session.commit()
    try:
        r = client.get('/api/v1/study/rhythm', headers=_h(tok)).get_json()
        assert r['usual'] == '19:05'           # most days start in the 7 pm hour; median 19:20, 15 min earlier
        home = client.get('/api/v1/home', headers=_h(tok)).get_json()
        assert 'study' in home['now'] and 'next_mock' in home['now']
        assert home['now']['study']['done'] is False
    finally:
        with app.app_context():
            StudyAnswer.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_app_use_shows_on_student_activity(app, client, four):
    from models import StudentPresence
    from utils import student_presence
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    assert client.get('/api/v1/study/subjects/%d' % sids[2], headers=_h(tok)).status_code == 200
    with app.app_context():
        p = StudentPresence.query.filter_by(student_id=stid).one()
        assert p.activity.startswith('App: Studying:') and p.area == 'study'
        assert p.device.startswith('EduSyncra app') and p.last_seen >= student_presence.online_cut()
    # an answer only refreshes the time; the screen label stays
    client.get('/api/v1/study/daily', headers=_h(tok))
    with app.app_context():
        assert StudentPresence.query.filter_by(student_id=stid).one().activity == 'App: Daily mix'
    client.post('/api/v1/auth/logout', headers=_h(tok))
    with app.app_context():
        p = StudentPresence.query.filter_by(student_id=stid).one()
        assert p.area == 'out' and p.last_seen < student_presence.online_cut()
        StudentPresence.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_saved_subject_updates_only_what_changed(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    pack = client.get('/api/v1/study/offline/pack/%d' % sids[2], headers=_h(tok)).get_json()
    have = {x['id']: x['v'] for x in pack['items']}
    assert all(have.values())
    v = client.get('/api/v1/study/offline/versions/%d' % sids[2], headers=_h(tok)).get_json()
    assert dict((i, h) for i, h in v['versions']) == have          # nothing changed yet
    ids = sorted(have)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, ids[0])
        q.explanation = (q.explanation or '') + ' Edited.'
        db.session.commit()
    v = dict((i, h) for i, h in client.get('/api/v1/study/offline/versions/%d' % sids[2], headers=_h(tok)).get_json()['versions'])
    changed = [i for i in v if have.get(i) != v[i]]
    assert changed == [ids[0]]
    got = client.post('/api/v1/study/offline/items/%d' % sids[2], headers=_h(tok), json={'ids': changed}).get_json()
    assert [x['id'] for x in got['items']] == [ids[0]] and got['items'][0]['v'] == v[ids[0]]
    assert 'Edited.' in got['items'][0]['explain'] and 'topics' in got and 'lessons' in got
