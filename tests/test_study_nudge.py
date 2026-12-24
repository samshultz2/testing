"""Study reminders: a varied daily plan for the phone, and at most one study
nudge a day from the school (running paper, streak saver, come back), never at
night and switchable off by the student."""
from datetime import datetime, timedelta

from models import db, Student, StudyAnswer, StudyDaily, StudyPaper, StudyPrefs, MockJAMBQuestion
from models.analytics_models import AnalyticsCache
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)

DAY = datetime(2027, 3, 10)     # a Wednesday


def _at(h, m=0):
    return DAY.replace(hour=h, minute=m)


def _clean(stid):
    StudyPaper.query.filter_by(student_id=stid).delete()
    StudyPrefs.query.filter_by(student_id=stid).delete()
    AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('nudgeplan-%d-%%' % stid)).delete(synchronize_session=False)
    db.session.commit()


def test_streak_saver_comes_back_and_quiet_hours(app, four):  # noqa: F811
    from utils import study_nudge as sn
    _c, sids, stid = four
    with app.app_context():
        st = db.session.get(Student, stid)
        try:
            for k in (1, 2, 3):
                d = DAY.date() - timedelta(days=k)
                db.session.add(StudyDaily(student_id=stid, day=d, total=5, completed_at=datetime.combine(d, datetime.min.time())))
            db.session.commit()
            assert sn.nudge(st, _at(18, 0)) is None                     # before the evening window
            n = sn.nudge(st, _at(19, 30))
            assert n['kind'] == 'streak' and '3-day' in n['title'] and n['key'] == 'nudge-2027-03-10'
            assert n['screen'] == 'Study'
            assert sn.nudge(st, _at(21, 30)) is None and sn.nudge(st, _at(6, 0)) is None   # quiet hours
            # studied today: no streak nag
            q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sids[1], selected='A',
                                       is_correct=True, created_at=_at(12)))
            db.session.commit()
            assert sn.nudge(st, _at(19, 30)) is None
            # three days away -> "come back" in the late afternoon; four days -> nothing
            StudyAnswer.query.filter_by(student_id=stid).delete()
            StudyDaily.query.filter_by(student_id=stid).delete()
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sids[1], selected='A',
                                       is_correct=True, created_at=_at(12) - timedelta(days=3)))
            db.session.commit()
            b = sn.nudge(st, _at(17))
            assert b['kind'] == 'back' and '3 days' in b['body']
            assert sn.nudge(st, _at(17) + timedelta(days=1)) is None
            # switched off: nothing
            sn.set_enabled(st, False)
            assert sn.nudge(st, _at(17)) is None
        finally:
            _clean(stid)


def test_running_paper_nudge(app, four):  # noqa: F811
    from utils import study_nudge as sn
    _c, sids, stid = four
    with app.app_context():
        st = db.session.get(Student, stid)
        try:
            db.session.add(StudyPaper(student_id=stid, subject_ids=','.join(map(str, sids)), paper='{}', answers='{}',
                                      duration_minutes=120, status='In progress', started_at=_at(10)))
            db.session.commit()
            assert sn.nudge(st, _at(10, 10)) is None                    # just started: leave them be
            p = sn.nudge(st, _at(10, 40))
            assert p['kind'] == 'paper' and '1h 20m' in p['body'] and p['screen'] == 'PaperHome'
            t = sn.nudge(st, _at(13))
            assert t['kind'] == 'paper' and "Time's up" in t['title']
        finally:
            _clean(stid)


def test_daily_plan_takes_turns_and_switch_reaches_the_app(app, client, four, monkeypatch):  # noqa: F811
    from utils import study_nudge as sn
    _c, sids, stid = four
    monkeypatch.setattr(sn, '_weak_note_topics', lambda st, limit=2: [(sids[2], 'Physics', 'Waves'), (sids[1], 'Maths', 'Sets')])
    monkeypatch.setattr(sn, '_steps_in_progress', lambda st, topics: (sids[2], 'Waves', 2, 5, 'Wave speed'))
    t = _tok(app, client, stid)
    try:
        r = client.get('/api/v1/study/rhythm', headers=_h(t)).get_json()
        assert r['reminders'] is True and len(r['plan']) == 7
        kinds = {p['kind'] for p in r['plan']}
        assert kinds == {'mix', 'notes', 'steps'}
        steps = next(p for p in r['plan'] if p['kind'] == 'steps')
        assert steps['screen'] == 'TopicSteps' and steps['params'] == {'subjectId': sids[2], 'topic': 'Waves'}
        assert 'Step 2 of 5' in steps['body']
        notes = [p for p in r['plan'] if p['kind'] == 'notes']
        assert notes[0]['screen'] == 'TopicNotes' and {n['params']['topic'] for n in notes} <= {'Waves', 'Sets'}
        assert client.post('/api/v1/study/reminders', json={'on': False}, headers=_h(t)).get_json()['on'] is False
        assert client.get('/api/v1/study/rhythm', headers=_h(t)).get_json()['reminders'] is False
        # the nudge rides along with the school news (push and the app's own check)
        client.post('/api/v1/study/reminders', json={'on': True}, headers=_h(t))
        monkeypatch.setattr(sn, 'nudge', lambda st, now=None: {'key': 'nudge-x', 'kind': 'streak', 'title': 'Keep it',
                                                               'body': 'b', 'screen': 'Study'})
        items = client.get('/api/v1/updates', headers=_h(t)).get_json()['items']
        assert any(i['key'] == 'nudge-x' and i['kind'] == 'nudge' for i in items)
    finally:
        with app.app_context():
            _clean(stid)


def test_plan_with_no_notes_is_all_daily_mix(app, four):  # noqa: F811
    from utils import study_nudge as sn
    _c, _sids, stid = four
    with app.app_context():
        try:
            plan = sn.daily_plan(db.session.get(Student, stid), DAY.date())
            assert len(plan) == 7 and {p['kind'] for p in plan} == {'mix'}
            assert plan[0]['day'] == '2027-03-10' and plan[0]['screen'] == 'Study'
        finally:
            _clean(stid)
