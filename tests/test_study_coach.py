"""Study coaching: confidence check, speed coach + drill, flashcards (Leitner)
and the weekly plan."""
import uuid
from datetime import timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyCard, StudyPlan,
                    TopicNote, local_now)

H = {'X-CSRFToken': 'tok', 'Content-Type': 'application/json'}


@pytest.fixture
def stu(app):
    with app.app_context():
        s = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='SC' + uuid.uuid4().hex[:6], first_name='Ada', surname='Coach', gender='Female',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        for topic in ('Genetics', 'Ecology', 'Cells'):
            for i in range(8):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='%s Q%d?' % (topic, i),
                                                option_a='right', option_b='wrong', option_c='no', option_d='nope',
                                                correct_option='A', marks=1, topic=topic, exam_body='JAMB',
                                                exam_year=str(2010 + i)))
        db.session.add(TopicNote(subject_id=s.id, topic='Genetics', status='published', source='staff',
                                 body='## Key ideas\n- A **monohybrid** cross gives 3 : 1.\n- **Alleles** separate at meiosis.\n- no bold here'))
        db.session.commit()
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid
    with app.app_context():
        StudyCard.query.filter_by(student_id=stid).delete()
        StudyPlan.query.filter_by(student_id=stid).delete()
        StudyAnswer.query.filter_by(student_id=stid).delete()
        TopicNote.query.filter_by(subject_id=sid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def _qids(app, sid, topic):
    with app.app_context():
        return [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic=topic).order_by(MockJAMBQuestion.id)]


def _answer(c, qid, sel, sure=None, seconds=None):
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': sel, 'sure': sure, 'seconds': seconds},
               headers=H)
    assert r.status_code == 200, r.data
    return r.get_json()


def test_confidence_check_counts_and_lucky_guess_comes_back_sooner(app, stu):
    from utils import study, study_coach
    c, sid, stid = stu
    g = _qids(app, sid, 'Genetics')
    _answer(c, g[0], 'A', 'sure', 20)        # sure, right
    _answer(c, g[1], 'B', 'sure', 30)        # sure, wrong -> misconception
    _answer(c, g[2], 'A', 'guess', 50)       # lucky
    _answer(c, g[3], 'B', 'guess', 45)       # guessed wrong
    _answer(c, g[4], 'A', None, 25)          # not said
    with app.app_context():
        st = db.session.get(Student, stid)
        conf = study_coach.confidence(st)
        assert (conf['sure_right'], conf['sure_wrong'], conf['lucky'], conf['guess_wrong'], conf['said']) == (1, 1, 1, 1, 4)
        assert conf['misconception_ids'] == [g[1]] and conf['lucky_ids'] == [g[2]]
        sched = study.review_schedule(st)
        today = local_now().date()
        assert sched[g[0]][0] == today + timedelta(days=study.INTERVALS[1])   # sure & right: streak 1
        assert sched[g[2]][0] == today + timedelta(days=3) and sched[g[2]][1] == 0   # lucky: not learnt yet
        assert StudyAnswer.query.filter_by(student_id=stid, question_id=g[0]).one().seconds == 20
    page = c.get('/exam/mock-jamb/study/progress').get_data(as_text=True)
    assert 'How sure were you?' in page and 'Sure, but wrong' in page and 'Fix my "sure but wrong" (1)' in page
    s = c.get('/exam/mock-jamb/study/surewrong').get_data(as_text=True)
    assert 'Genetics Q1?' in s and 'Genetics Q0?' not in s
    # a quiz hand-in carries confidence and time too
    e = _qids(app, sid, 'Ecology')
    r = c.post('/exam/mock-jamb/study/submit', json={'answers': [{'qid': e[0], 'selected': 'A', 'sure': 'guess', 'seconds': 12}]},
               headers=H)
    assert r.status_code == 200
    with app.app_context():
        a = StudyAnswer.query.filter_by(student_id=stid, question_id=e[0]).one()
        assert a.confident is False and a.seconds == 12 and a.mode == 'quiz'


def test_speed_coach_and_drill(app, stu):
    from utils import study_coach
    c, sid, stid = stu
    for i, q in enumerate(_qids(app, sid, 'Genetics')[:6]):
        _answer(c, q, 'A', None, 70 + i)      # slow topic
    for q in _qids(app, sid, 'Cells')[:6]:
        _answer(c, q, 'A', None, 20)
    with app.app_context():
        sp = study_coach.speed(db.session.get(Student, stid))
        row = sp['subjects'][0]
        assert row['timed'] == 12 and row['within'] == 50
        assert [t['topic'] for t in sp['slow_topics']] == ['Genetics'] and sp['slow_topics'][0]['median'] >= 70
    page = c.get('/exam/mock-jamb/study/progress').get_data(as_text=True)
    assert 'Speed' in page and 'Slowest topics' in page and 'mode=drill' in page
    drill = c.get('/exam/mock-jamb/study/%d/go?mode=drill&topic=Genetics&n=10' % sid).get_data(as_text=True)
    assert 'id="sxPace"' in drill and 'Timed drill' in drill and '"mode": "drill"' in drill
    assert 'Speed drill' in c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)


def test_flashcards_made_and_scheduled(app, stu):
    from utils import study_coach as sc
    c, sid, stid = stu
    g = _qids(app, sid, 'Genetics')
    _answer(c, g[0], 'B')                     # a mistake -> a recall card
    page = c.get('/exam/mock-jamb/study/cards').get_data(as_text=True)
    assert 'id="fcData"' in page
    with app.app_context():
        cards = StudyCard.query.filter_by(student_id=stid).all()
        facts = [x for x in cards if x.kind == 'fact']
        assert {x.source for x in cards} >= {'mistake', 'note'}
        assert len(facts) == 2 and any('[b]_____[/b] cross gives 3 : 1' in x.front for x in facts)
        assert any('[b]monohybrid[/b]' in x.back for x in facts)
        mistake = next(x for x in cards if x.source == 'mistake')
        assert mistake.question_id == g[0] and '[b]A.[/b] right' in mistake.back
        cid = facts[0].id
        # no duplicates on a second visit
        n = len(cards)
    c.get('/exam/mock-jamb/study/cards')
    with app.app_context():
        assert StudyCard.query.filter_by(student_id=stid).count() == n
    today = local_now().date()
    steps = []
    for _ in range(5):
        r = c.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 1}, headers=H).get_json()
        steps.append((r['box'], r['due']))
    assert steps[0] == (1, (today + timedelta(days=1)).isoformat())
    assert steps[3] == (4, (today + timedelta(days=14)).isoformat())
    assert steps[4][0] == sc.MASTERED_BOX and steps[4][1] is None
    r = c.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 0}, headers=H).get_json()
    assert r['box'] == 1 and r['due'] == (today + timedelta(days=1)).isoformat()
    with app.app_context():
        assert sc.deck_counts(db.session.get(Student, stid))['total'] == n
    # someone else's card is out of reach
    other = app.test_client()
    with other.session_transaction() as sess:
        sess['cbt_student_id'] = stid + 99999
        sess['_csrf_token'] = 'tok'
    assert other.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 1}, headers=H).status_code in (302, 401, 404)


def test_week_plan_ticks_off(app, stu):
    from utils import study_coach as sc
    c, sid, stid = stu
    with app.app_context():
        st = db.session.get(Student, stid)
        pv = sc.plan_view(st)
        assert len(pv['days']) == 7 and pv['total'] == 7
        assert [it['kind'] for it in pv['items']][:6] == ['topic'] * 6 and pv['items'][6]['kind'] in ('review', 'paper')
        today_item = pv['today'][0]
        # Monday–Saturday are topic days, Sunday is the review day (by design):
        # take today's topic, or Monday's when the test runs on a Sunday.
        topic_item = today_item if today_item['kind'] == 'topic' else pv['items'][0]
        topic = topic_item['topic']
        assert topic in ('Genetics', 'Ecology', 'Cells') and topic_item['done'] == 0
    for q in _qids(app, sid, topic)[:5]:
        _answer(c, q, 'A')
    with app.app_context():
        it = sc.plan_view(db.session.get(Student, stid))['today'][0]
        if it['kind'] == 'topic':
            assert it['done'] == 5 and not it['complete']
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Your plan for today' in home and 'My week' in home and 'Flashcards' in home
    page = c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    assert 'My week' in page and 'Rebuild my plan' in page and 'Today' in page
    r = c.post('/exam/mock-jamb/study/plan', data={'_csrf_token': 'tok'})
    assert r.status_code in (302, 303)
    with app.app_context():
        assert StudyPlan.query.filter_by(student_id=stid).count() == 1
