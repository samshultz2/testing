"""The Daily mix is chosen overnight for students who study, and the first
open of the day gets that same mix."""
from datetime import datetime, timedelta
from models import db, StudyAnswer, StudyDaily, MockJAMBQuestion, local_now
from tests.test_study_more import four  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok


def _night():
    n = local_now()
    return n.replace(hour=2, minute=0)


def test_prebuild_makes_the_mix_the_student_then_opens(app, client, four):
    _c, sids, stid = four
    from utils import study_prebuild as pb
    pb._tried.clear()
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sids[1], selected='A',
                                   is_correct=True, mode='practice'))
        db.session.commit()
        today = _night().date()
        assert pb.run(app, only=[stid], now=_night()) == 0               # off in tests unless asked
        app.config['STUDY_PREBUILD'] = True
        try:
            assert pb.run(app, only=[stid], now=_night().replace(hour=9)) == 0   # only overnight
            assert StudyDaily.query.filter_by(student_id=stid, day=today).first() is None
            assert pb.run(app, only=[stid], now=_night()) >= 1
            row = StudyDaily.query.filter_by(student_id=stid, day=today).first()
            assert row is not None and row.total > 0 and row.completed_at is None
            built = row.question_ids
            assert pb.run(app, only=[stid], now=_night()) == 0             # never twice
        finally:
            app.config['STUDY_PREBUILD'] = False
    if today == local_now().date():                     # the open gets the same questions
        t = _tok(app, client, stid)
        r = client.get('/api/v1/study/daily', headers=_h(t)).get_json()
        import json
        assert [it['id'] for it in r['items']] == json.loads(built) or \
            sorted(it['id'] for it in r['items']) == sorted(json.loads(built))
        assert client.get('/api/v1/study', headers=_h(t)).get_json()['daily']['done'] is False


def test_prebuild_skips_students_who_dont_study(app, four):
    _c, sids, stid = four
    from utils import study_prebuild as pb
    pb._tried.clear()
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        old = datetime.now() - timedelta(days=30)
        db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sids[1], selected='A',
                                   is_correct=True, mode='practice', created_at=old))
        db.session.commit()
        app.config['STUDY_PREBUILD'] = True
        try:
            pb.run(app, only=[stid], now=_night())
            assert StudyDaily.query.filter_by(student_id=stid, day=_night().date()).first() is None
        finally:
            app.config['STUDY_PREBUILD'] = False


def test_study_home_in_two_parts(app, client, four):
    """The app asks for the page (?part=1) and its slower cards (/study/more)
    side by side; together they are the whole page, which older apps still get."""
    _c, _sids, stid = four
    t = _tok(app, client, stid)
    full = client.get('/api/v1/study', headers=_h(t)).get_json()
    first = client.get('/api/v1/study?part=1', headers=_h(t)).get_json()
    more = client.get('/api/v1/study/more', headers=_h(t)).get_json()
    slow = {'revise', 'english', 'badges'}
    assert slow <= set(full) and not (slow & set(first)) and set(more) == slow
    assert first['more'] == '/study/more'
    assert set(first) - {'more'} | set(more) == set(full)
    assert more['badges'] == full['badges'] and more['revise'] == full['revise']
    assert first['daily'] == full['daily'] and first['subjects'] == full['subjects']
    assert client.get('/api/v1/study/more').status_code == 401
