"""The study plan counting down to JAMB: phases by days left, more days for
weaker subjects, missed blocks carried into the next week, a rest day before
the exam and the road to exam day."""
import datetime
import json

from models import db, Student, StudyAnswer, StudyPlan, SchoolSettings, MockJAMBQuestion
from tests.test_study_more import four  # noqa: F401  (fixture)

MON = datetime.date(2027, 3, 1)                 # a Monday


def _set_exam(app, day):
    with app.app_context():
        SchoolSettings.set('study_exam_date', day.isoformat() if day else '', 'string', 'test')


def _answers(app, stid, sid, right, n=10):
    with app.app_context():
        qs = [q for q in MockJAMBQuestion.query.filter_by(subject_id=sid, mock_exam_id=None).all()
              if q.question_type != 'theory'][:n]
        assert qs
        for q in qs:
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, selected='A' if right else 'B',
                                       is_correct=right, mode='practice'))
        db.session.commit()


def _plan(app, stid, week=MON):
    from utils import study_coach as sc
    with app.app_context():
        return sc.build_plan(db.session.get(Student, stid), week)


def test_no_date_one_block_a_day(app, four):
    _c, sids, stid = four
    _set_exam(app, None)
    items = _plan(app, stid)
    assert [i['kind'] for i in items] == ['topic'] * 6 + ['review']
    from utils.study_coach import PLAN_VERSION
    assert all(i['v'] == PLAN_VERSION for i in items)
    assert {i['subject_id'] for i in items if i['kind'] == 'topic'} == set(sids)     # every subject at least once


def test_weaker_subject_gets_more_days(app, four):
    _c, sids, stid = four
    _set_exam(app, MON + datetime.timedelta(days=120))          # "cover every topic"
    for s in sids:
        _answers(app, stid, s, right=(s != sids[1]))
    items = [i for i in _plan(app, stid) if i['kind'] == 'topic']
    count = {s: sum(1 for i in items if i['subject_id'] == s) for s in sids}
    assert count[sids[1]] == 3 and all(count[s] == 1 for s in sids if s != sids[1])
    assert all(i['why'] == 'Your weakest subject' for i in items if i['subject_id'] == sids[1])
    days = [i['subject_id'] for i in items]
    assert all(a != b for a, b in zip(days, days[1:]))                                # never twice running


def test_phases_by_days_left(app, four):
    _c, _sids, stid = four
    _set_exam(app, MON + datetime.timedelta(days=50))           # strengthen: Sunday paper
    items = _plan(app, stid)
    assert [i['kind'] for i in items] == ['topic'] * 6 + ['paper']
    _set_exam(app, MON + datetime.timedelta(days=20))           # exam practice: 2 a day, Wed + Sun papers
    items = _plan(app, stid)
    by_day = {}
    for i in items:
        by_day.setdefault(i['day'], []).append(i['kind'])
    assert by_day[(MON + datetime.timedelta(days=2)).isoformat()] == ['paper']
    assert by_day[(MON + datetime.timedelta(days=6)).isoformat()] == ['paper']
    assert by_day[MON.isoformat()] == ['topic', 'topic'] and sum(len(v) for v in by_day.values()) == 12
    _set_exam(app, MON + datetime.timedelta(days=5))            # final week, exam on Saturday
    kinds = [i['kind'] for i in _plan(app, stid)]
    assert kinds == ['review', 'review', 'paper', 'review', 'rest', 'exam']             # nothing after the exam


def test_missed_blocks_come_first_next_week(app, four):
    _c, sids, stid = four
    _set_exam(app, MON + datetime.timedelta(days=120))
    last = MON - datetime.timedelta(days=7)
    with app.app_context():
        db.session.add(StudyPlan(student_id=stid, week=last, items=json.dumps([
            {'day': last.isoformat(), 'kind': 'topic', 'subject_id': sids[3], 'subject': 'Bio', 'topic': 'T2', 'n': 20, 'v': 2},
            {'day': (last + datetime.timedelta(days=1)).isoformat(), 'kind': 'paper', 'subject': 'Practice paper', 'topic': None, 'n': 0}])))
        db.session.commit()
    try:
        items = _plan(app, stid)
        assert items[0]['catchup'] and items[0]['subject_id'] == sids[3] and items[0]['topic'] == 'T2'
        assert items[0]['why'] == 'Missed last week' and items[0]['day'] == MON.isoformat()
        assert sum(1 for i in items if i.get('catchup')) == 1 and len([i for i in items if i['kind'] == 'topic']) == 6
    finally:
        with app.app_context():
            StudyPlan.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_road_to_jamb_and_api(app, client, four):
    from utils import study_coach as sc
    from tests.test_api_v1_auth import _h
    from tests.test_api_v1_study_more import _tok
    from models import local_now
    _c, _sids, stid = four
    today = local_now().date()
    _set_exam(app, today + datetime.timedelta(days=120))
    with app.app_context():
        r = sc.road(db.session.get(Student, stid), today)
    assert [x['phase'] for x in r] == ['build', 'strengthen', 'practice', 'final']
    assert r[0]['is_now'] and not any(x['is_now'] for x in r[1:]) and r[0]['weeks'] >= 4
    tok = _tok(app, client, stid)
    d = client.get('/api/v1/study/plan', headers=_h(tok)).get_json()
    assert d['phase']['key'] == 'build' and [x['phase'] for x in d['road']] == ['build', 'strengthen', 'practice', 'final']
    assert sum(f['blocks'] for f in d['focus']) >= 1
    page = _c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    assert 'Your road to JAMB' in page and 'Cover every topic' in page
    # the day before the exam is a rest day, shown on the website and in the app
    _set_exam(app, today + datetime.timedelta(days=1))
    with app.app_context():
        sc.plan(db.session.get(Student, stid), rebuild=True)
    page = _c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    home = _c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Rest day' in page and 'Rest day' in home and 'JAMB day' in page
    d = client.get('/api/v1/study/plan', headers=_h(tok)).get_json()
    assert any(b['kind'] == 'rest' and b['state'] == 'rest' for day in d['days'] for b in day['blocks'])
    with app.app_context():
        from models import ApiToken
        ApiToken.query.filter_by(student_id=stid).delete(); StudyPlan.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_rebuilt_mid_week_plans_from_today(app, four):
    from utils import study_coach as sc
    from models import local_now
    _c, _sids, stid = four
    _set_exam(app, None)
    today = local_now().date()
    items = _plan(app, stid, sc.week_start(today))
    assert items and all(i['day'] >= today.isoformat() for i in items)


def test_weekly_focus_names_the_weakest_jamb_subject(app, four):
    from utils import study_coach as sc
    from utils.study_remind import reminder_text
    _c, sids, stid = four
    _set_exam(app, MON + datetime.timedelta(days=40))
    for sid in sids[:3]:
        _answers(app, stid, sid, True)
    _answers(app, stid, sids[3], False)            # Biology: all wrong
    with app.app_context():
        st = db.session.get(Student, stid)
        f = sc.focus_subject(st, MON)
        assert f['name'].startswith('Biology') and f['days_left'] == 40
        line = sc.focus_line(f)
        assert 'Biology' in line and '40 days to JAMB' in line
        title, body = reminder_text(st, MON + datetime.timedelta(days=7))      # the next Monday
        assert title.startswith('This week: focus on Biology') and 'Daily mix' in body
    _set_exam(app, MON - datetime.timedelta(days=1))                          # JAMB is over
    with app.app_context():
        assert sc.focus_subject(db.session.get(Student, stid), MON) is None
    _set_exam(app, None)


def test_week_goal_in_focus_subject_then_well_done(app, client, four):
    from models import StudyWeekGoal
    from utils import study_coach as sc
    _c, sids, stid = four
    today = datetime.date.today()
    _set_exam(app, today + datetime.timedelta(days=60))
    for sid in sids[:3]:
        _answers(app, stid, sid, True)
    _answers(app, stid, sids[3], False)            # Biology weakest
    with app.app_context():
        st = db.session.get(Student, stid)
        StudyWeekGoal.__table__.create(bind=db.engine, checkfirst=True)
        StudyWeekGoal.query.filter_by(student_id=stid).delete(); db.session.commit()
        g = sc.week_goal(st, today)
        assert g['subject'].startswith('Biology') and g['target'] == 80 and g['done'] == 10 and not g['met']
        assert g['line'].startswith('70 more Biology') and 'questions this week' in g['line']
        row = StudyWeekGoal.query.filter_by(student_id=stid).one()
        row.target = 10; db.session.commit()               # pretend the goal was small
        g = sc.week_goal(st, today)
        assert g['met'] and g['just_met'] and g['pct'] == 100 and g['line'].startswith('Well done!')
        assert sc.week_goal(st, today)['just_met'] is False   # "well done" fires once
        assert StudyWeekGoal.query.filter_by(student_id=stid).count() == 1   # fixed for the week
    _set_exam(app, today - datetime.timedelta(days=1))  # JAMB over: no goal
    with app.app_context():
        assert sc.week_goal(db.session.get(Student, stid), today) is None
        StudyWeekGoal.query.filter_by(student_id=stid).delete(); db.session.commit()
    _set_exam(app, None)
