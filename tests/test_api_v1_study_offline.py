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


def test_empty_offline_check_in_keeps_the_screen_label(app, client, four):
    """The app syncs every few minutes; with nothing to send it must not
    replace the label with a sync message over what the student is really doing."""
    from models import StudentPresence
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    client.get('/api/v1/study/daily', headers=_h(tok))
    client.post('/api/v1/study/offline/sync', headers=_h(tok), json={'sent_at': _ms(_now()), 'answers': [], 'have': {}})
    with app.app_context():
        assert StudentPresence.query.filter_by(student_id=stid).one().activity == 'App: Daily mix'
    ids = [x['id'] for x in client.get('/api/v1/study/offline/pack/%d' % sids[2], headers=_h(tok)).get_json()['items']]
    at = _ms(_now())
    try:
        # answers made hours ago with no data say nothing about now
        with app.app_context():
            before = StudentPresence.query.filter_by(student_id=stid).one().activity
        client.post('/api/v1/study/offline/sync', headers=_h(tok), json={
            'sent_at': at, 'answers': [{'qid': ids[0], 'selected': 'A', 'at': at - 3 * 3600 * 1000}], 'have': {}})
        with app.app_context():
            assert StudentPresence.query.filter_by(student_id=stid).one().activity == before
        # answers marked on the phone a moment ago: practising now
        client.post('/api/v1/study/offline/sync', headers=_h(tok), json={
            'sent_at': at, 'answers': [{'qid': i, 'selected': 'A', 'at': at - 2000} for i in ids[1:3]], 'have': {}})
        with app.app_context():
            name = db.session.get(MockJAMBQuestion, ids[2]).subject.name
            assert StudentPresence.query.filter_by(student_id=stid).one().activity == 'App: Practising ' + name
    finally:
        with app.app_context():
            StudyAnswer.query.filter_by(student_id=stid).delete()
            db.session.commit()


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


def test_phone_sized_pictures_and_subject_size(app, client, four, tmp_path):
    """Question pictures go to phones as small copies, and a subject says how
    much it takes to save before downloading."""
    import os
    from PIL import Image
    from utils import phone_pics
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    folder = os.path.join(app.root_path, 'static', 'uploads', 'mock_jamb')
    os.makedirs(folder, exist_ok=True)
    name = 'phonepic_test_%d.png' % stid
    path = os.path.join(folder, name)
    im = Image.new('RGB', (2400, 1600))
    px = im.load()
    for x in range(0, 2400, 3):                  # a busy "photo" so the PNG is big
        for y in range(0, 1600, 3):
            px[x, y] = ((x * 7) % 255, (y * 3) % 255, (x + y) % 255)
    im.save(path, 'PNG')
    app.config['PHONE_PICS_DIR'] = str(tmp_path / 'pp')
    old_text = None
    try:
        with app.app_context():
            q = MockJAMBQuestion.query.filter_by(subject_id=sids[2], mock_exam_id=None).first()
            q.image_url, qid = '/static/uploads/mock_jamb/' + name, q.id
            old_text = q.question_text
            q.question_text = (old_text or '') + ' [img: /static/uploads/mock_jamb/%s]' % name
            db.session.commit()
        r = client.get('/api/v1/pic/mock_jamb/' + name)
        assert r.status_code == 200 and r.mimetype in ('image/jpeg', 'image/png')
        assert len(r.data) < os.path.getsize(path) / 3                  # much smaller
        assert Image.open(__import__('io').BytesIO(r.data)).width == phone_pics.WIDTH
        assert 'no-store' not in r.headers.get('Cache-Control', '') and 'max-age' in r.headers['Cache-Control']
        assert client.get('/api/v1/pic/mock_jamb/' + name).data == r.data            # made once, kept
        assert client.get('/api/v1/pic/../config.py').status_code == 404
        assert client.get('/api/v1/pic/mock_jamb/nothere.png').status_code == 404
        pack = client.get('/api/v1/study/offline/pack/%d' % sids[2], headers=_h(tok)).get_json()
        it = next(x for x in pack['items'] if x['id'] == qid)
        assert it['image'].endswith('/api/v1/pic/mock_jamb/' + name) and it['image'].startswith('http')
        assert '/api/v1/pic/mock_jamb/' + name in it['html'] and '/static/uploads/' not in it['html']
        z = client.get('/api/v1/study/offline/size/%d' % sids[2], headers=_h(tok)).get_json()
        assert z['questions'] == pack['total'] and z['pictures'] == 1
        assert z['text_mb'] >= 0 and 0 < z['pictures_mb'] < 1 and z['total_mb'] >= z['pictures_mb']
        assert client.get('/api/v1/study/offline/size/999999', headers=_h(tok)).status_code == 404
    finally:
        os.remove(path)
        with app.app_context():
            q = db.session.get(MockJAMBQuestion, qid)
            q.image_url = None; q.question_text = old_text; db.session.commit()
