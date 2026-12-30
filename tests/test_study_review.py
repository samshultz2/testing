"""Keeping studied topics fresh: the "due for revision" schedule (gaps that
grow with each good revision, the final sweep before JAMB) and the weekend
review (this week's topics, missed questions, older topics due)."""
import datetime

import pytest

from models import db, MockJAMBQuestion, SchoolSettings, Student, StudyAnswer, StudyWeekly
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from utils import study_review as sr

MON = datetime.date(2027, 3, 1)                 # a Monday
SAT = MON + datetime.timedelta(days=5)


@pytest.fixture(autouse=True)
def _one_answer_is_studied(monkeypatch, request):
    """These tests are about the gaps, with a few answers per topic; the
    "studied on purpose" line has its own tests below (they set it back)."""
    if 'real_line' not in request.keywords:
        monkeypatch.setattr(sr, 'STUDIED_MIN', 1)


def _no_exam(app):
    with app.app_context():
        SchoolSettings.set('study_exam_date', '', 'string', 'test')


def _answer(app, stid, sid, topic, day, right, n=3, skip=0, mode='practice'):
    """n answers on one topic, on one day (right=True/False or a count right)."""
    with app.app_context():
        qs = [q for q in MockJAMBQuestion.query.filter_by(subject_id=sid, mock_exam_id=None, topic=topic)
              .order_by(MockJAMBQuestion.id).all() if q.question_type != 'theory'][skip:skip + n]
        good = n if right is True else (0 if right is False else right)
        for k, q in enumerate(qs):
            ok = k < good
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, selected='A' if ok else 'B',
                                       is_correct=ok, mode=mode,
                                       created_at=datetime.datetime.combine(day, datetime.time(17, 0))))
        db.session.commit()
        return [q.id for q in qs]


def _sched(app, stid, today):
    with app.app_context():
        return {(r['subject_id'], r['topic']): r for r in sr.schedule(db.session.get(Student, stid), today)}


def test_gaps_grow_with_good_revisions_and_shrink_after_bad():
    d = MON
    assert sr._level_walk([(d, 3, 3)])[0] == 0
    walk = [(d, 3, 3), (d + datetime.timedelta(days=1), 3, 3), (d + datetime.timedelta(days=4), 3, 3)]
    assert sr._level_walk(walk)[0] == 2                         # 1 day, then 3 days: on time and right
    early = [(d, 3, 3), (d, 3, 3)]
    assert sr._level_walk(early)[0] == 0                        # same day again: no credit
    assert sr._level_walk(walk + [(d + datetime.timedelta(days=11), 1, 2)])[0] == 1   # 50%: one gap back
    assert sr._level_walk(walk + [(d + datetime.timedelta(days=11), 0, 3)])[0] == 0   # poor: back to the start


def test_schedule_due_soon_fresh(app, four):
    _c, sids, stid = four
    _no_exam(app)
    _answer(app, stid, sids[1], 'T1', MON, True)
    s = _sched(app, stid, MON)
    r = s[(sids[1], 'T1')]
    assert r['level'] == 0 and r['due'] == (MON + datetime.timedelta(days=1)).isoformat() and r['status'] == 'soon'
    assert (sids[1], 'T2') not in s                             # never studied: not listed
    _answer(app, stid, sids[1], 'T1', MON + datetime.timedelta(days=1), True)
    r = _sched(app, stid, MON + datetime.timedelta(days=2))[(sids[1], 'T1')]
    assert r['level'] == 1 and r['days_left'] == 2 and r['status'] == 'fresh'
    r = _sched(app, stid, MON + datetime.timedelta(days=6))[(sids[1], 'T1')]
    assert r['status'] == 'due' and r['days_left'] == -2 and r['memory'] < 50


def test_final_sweep_before_jamb(app, four):
    _c, sids, stid = four
    exam = MON + datetime.timedelta(days=30)            # gap would end on day 25, after the sweep starts (day 16)
    with app.app_context():
        SchoolSettings.set('study_exam_date', exam.isoformat(), 'string', 'test')
    try:
        for k in (0, 1, 4, 11):                                 # up to the 14-day gap
            _answer(app, stid, sids[2], 'T1', MON + datetime.timedelta(days=k), True)
        r = _sched(app, stid, MON + datetime.timedelta(days=12))[(sids[2], 'T1')]
        assert r['level'] == 3
        assert r['due'] == (exam - datetime.timedelta(days=sr.SWEEP_DAYS)).isoformat()   # not after JAMB
    finally:
        _no_exam(app)


def test_weekend_review_picks_this_weeks_topics_and_mistakes(app, four):
    _c, sids, stid = four
    _no_exam(app)
    old = MON - datetime.timedelta(days=10)
    _answer(app, stid, sids[3], 'T2', old, True)                # an older topic, due by Saturday
    asked = _answer(app, stid, sids[1], 'T1', MON + datetime.timedelta(days=2), 1, n=3)   # 2 missed
    with app.app_context():
        st = db.session.get(Student, stid)
        assert sr.review(st, MON + datetime.timedelta(days=2)) is None      # a weekday: not open
        state = sr.review_state(st, SAT)
        assert state['open'] and state['topics'] == 1 and state['due'] >= 1
        row = sr.review(st, SAT)
        ids = sr.questions(row)
        got = {q.id for q in ids}
        topics = {(q.subject_id, q.topic) for q in ids}
        assert (sids[1], 'T1') in topics and (sids[3], 'T2') in topics
        assert got & set(asked[1:])                             # a question missed this week, asked again
        assert len(got) == len(ids) <= sr.REVIEW_MAX
        assert all(q.question_type != 'theory' for q in ids)
        again = sr.review(st, SAT + datetime.timedelta(days=1))  # Sunday: the same set
        assert again.id == row.id
        assert sr.reminder(st, SAT)[0] == 'Your weekend review is ready'
        sr.mark_done(row, 99)
        assert row.correct == row.total and sr.reminder(st, SAT) is None
        StudyWeekly.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_website_and_app(app, client, four, monkeypatch):
    c, sids, stid = four
    _no_exam(app)
    _answer(app, stid, sids[1], 'T1', MON - datetime.timedelta(days=9), True)
    _answer(app, stid, sids[1], 'T2', SAT - datetime.timedelta(days=1), 1, n=3)
    monkeypatch.setattr(sr, '_today', lambda today=None: today or SAT)
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Weekend review' in home and 'Due for revision' in home
    page = c.get('/exam/mock-jamb/study/revise').get_data(as_text=True)
    assert 'Revise now' in page and 'T1' in page and 'Start the weekend review' in page
    assert 'n=15' in page.split('Revise now')[1]            # each due topic: 15 questions
    sub = c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    assert 'revise now' in sub
    r = c.get('/exam/mock-jamb/study/review')
    assert r.status_code == 200 and 'Weekend review' in r.get_data(as_text=True)
    assert c.post('/exam/mock-jamb/study/review/done', json={'correct': 2},
                  headers={'X-CSRFToken': 'tok'}).get_json()['ok'] is True
    tok = _tok(app, client, stid)
    data = client.get('/api/v1/study', headers=_h(tok)).get_json()['revise']
    assert data['due'] >= 1 and data['review']['done'] is True
    rv = client.get('/api/v1/study/revise', headers=_h(tok)).get_json()
    assert any(t['topic'] == 'T1' and t['status'] == 'due' for t in rv['topics'])
    info = client.get('/api/v1/study/subjects/%d' % sids[1], headers=_h(tok)).get_json()
    assert {t['topic']: t['revise'] for t in info['topics']}['T1'] == 'due'
    items = client.get('/api/v1/study/review', headers=_h(tok)).get_json()['items']
    assert items and all(i['why'] == 'review' for i in items)
    assert client.post('/api/v1/study/answer', headers=_h(tok),
                       json={'qid': items[0]['id'], 'selected': 'A', 'mode': 'review'}).get_json()['ok']
    with app.app_context():
        assert StudyAnswer.query.filter_by(student_id=stid, mode='review').count() == 1
        from utils import study_nudge
        plan = study_nudge.daily_plan(db.session.get(Student, stid), SAT)
        StudyWeekly.query.filter_by(student_id=stid).delete()
        db.session.commit()
    assert plan[0]['kind'] == 'mix'                             # done this weekend: back to the Daily mix
    monkeypatch.setattr(sr, '_today', lambda today=None: today or MON + datetime.timedelta(days=2))
    r = c.get('/exam/mock-jamb/study/review')
    assert r.status_code == 302 and '/study/revise' in r.headers['Location']
    assert client.get('/api/v1/study/review', headers=_h(tok)).status_code == 404


# ---- the final month before JAMB ---------------------------------------------------
def _plan_items(app, stid, week):
    from utils import study_coach as sc
    with app.app_context():
        return sc.build_plan(db.session.get(Student, stid), week)


def test_final_month_plan_revises_every_studied_topic(app, four, monkeypatch):
    from utils import study_coach as sc
    _c, sids, stid = four
    week = MON + datetime.timedelta(days=28)                    # 4 weeks on: the exam is 20 days later
    exam = week + datetime.timedelta(days=20)
    monkeypatch.setattr(sc, '_today', lambda: week)
    with app.app_context():
        SchoolSettings.set('study_exam_date', exam.isoformat(), 'string', 'test')
    try:
        for s in sids:                                          # 8 topics studied a month or more ago
            _answer(app, stid, s, 'T1', MON, True)
            _answer(app, stid, s, 'T2', MON + datetime.timedelta(days=1), 1)
        with app.app_context():
            st = db.session.get(Student, stid)
            fm = sc.final_month(st, week)
            assert fm['studied'] == 8 and fm['revised'] == 0 and fm['left'] == 8 and len(fm['next']) == 5
            assert fm['next'][0]['topic'] == 'T2'               # most forgotten (weakest) first
            assert sc.final_month(st, exam - datetime.timedelta(days=sc.FINAL_MONTH + 1)) is None
        items = _plan_items(app, stid, week)
        rv = [i for i in items if i.get('revise')]
        assert {(i['subject_id'], i['topic']) for i in rv} == {(s, t) for s in sids for t in ('T1', 'T2')}
        assert all(i['why'] == 'Revise for JAMB' and i['n'] == sc.REVISE_BLOCK and i['fm'] for i in rv)
        order = [i['subject_id'] for i in rv]
        assert all(a != b for a, b in zip(order, order[1:]))   # never the same subject twice running
        assert any(i['kind'] == 'paper' for i in items)
        # revised since the month began: no longer in the list
        _answer(app, stid, sids[0], 'T1', week, True)
        with app.app_context():
            fm = sc.final_month(db.session.get(Student, stid), week)
            assert fm['revised'] == 1 and fm['left'] == 7
        # the final week: light, one revision topic a day beside the flashcards
        last = sc.week_start(exam - datetime.timedelta(days=3))
        monkeypatch.setattr(sc, '_today', lambda: last)
        items = _plan_items(app, stid, last)
        days = {i['day'] for i in items if i.get('revise')}
        reviews = {i['day'] for i in items if i['kind'] == 'review'}
        assert days and days <= reviews and len(days) == sum(1 for i in items if i.get('revise'))
    finally:
        _no_exam(app)


def test_final_month_on_pages(app, client, four, monkeypatch):
    from utils import study_coach as sc
    c, sids, stid = four
    from models import local_now
    today = local_now().date()
    with app.app_context():
        SchoolSettings.set('study_exam_date', (today + datetime.timedelta(days=12)).isoformat(), 'string', 'test')
    try:
        _answer(app, stid, sids[1], 'T1', today - datetime.timedelta(days=40), True)
        assert 'JAMB revision: 0 of 1 topics revised' in c.get('/exam/mock-jamb/study').get_data(as_text=True)
        assert 'JAMB revision: 0 of 1' in c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
        assert 'JAMB revision: 0 of 1' in c.get('/exam/mock-jamb/study/revise').get_data(as_text=True)
        tok = _tok(app, client, stid)
        assert client.get('/api/v1/study', headers=_h(tok)).get_json()['final_month']['left'] == 1
        plan = client.get('/api/v1/study/plan', headers=_h(tok)).get_json()
        assert plan['final']['studied'] == 1
        assert client.get('/api/v1/study/revise', headers=_h(tok)).get_json()['final_month']['revised'] == 0
    finally:
        _no_exam(app)
    assert c.get('/exam/mock-jamb/study').status_code == 200
    with app.app_context():
        assert sc.final_month(db.session.get(Student, stid)) is None   # no date: nothing


def test_missed_weekend_review_can_be_caught_up_on_monday(app, client, four, monkeypatch):
    c, sids, stid = four
    _no_exam(app)
    _answer(app, stid, sids[1], 'T1', MON + datetime.timedelta(days=2), 1, n=3)
    nxt = MON + datetime.timedelta(days=7)                       # the Monday after
    with app.app_context():
        st = db.session.get(Student, stid)
        assert sr.review_day(st, nxt) == nxt - datetime.timedelta(days=1)
        state = sr.review_state(st, nxt)
        assert state['open'] and state['catch_up'] and state['topics'] == 1
        assert sr.reminder(st, nxt - datetime.timedelta(days=1), catch_up=True)[0].startswith('Catch up')
        assert sr.review_day(st, nxt + datetime.timedelta(days=1)) == nxt + datetime.timedelta(days=1)   # Tuesday: gone
    monkeypatch.setattr(sr, '_today', lambda today=None: today or nxt)
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert "Catch up on last weekend" in home and 'Today only' in home
    r = c.get('/exam/mock-jamb/study/review')
    assert r.status_code == 200
    assert c.post('/exam/mock-jamb/study/review/done', json={'correct': 1},
                  headers={'X-CSRFToken': 'tok'}).get_json()['ok'] is True
    with app.app_context():
        st = db.session.get(Student, stid)
        assert sr.review_day(st, nxt) == nxt and not sr.review_state(st, nxt)['open']   # done: back to normal
        StudyWeekly.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_finished_items_fold_into_done_today(app, four, monkeypatch):
    c, sids, stid = four
    _no_exam(app)
    _answer(app, stid, sids[1], 'T1', MON + datetime.timedelta(days=2), 1, n=3)
    monkeypatch.setattr(sr, '_today', lambda today=None: today or SAT)
    with app.app_context():
        st = db.session.get(Student, stid)
        sr.mark_done(sr.review(st, SAT), 2)
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    left, _sep, folded = home.partition('Done today (')
    assert folded and 'Weekend review' in folded and 'Weekend review' not in left
    with app.app_context():
        StudyWeekly.query.filter_by(student_id=stid).delete()
        db.session.commit()


# ---- only topics studied on purpose --------------------------------------------------

@pytest.mark.real_line
def test_papers_and_mixes_alone_dont_make_a_topic_due(app, four):
    """A topic met only in a practice paper or the Daily mix is "not learnt
    yet", never due for revision; 5 answers on purpose make it studied, and
    from then on paper answers move its date too."""
    c, sids, stid = four
    _no_exam(app)
    assert sr.STUDIED_MIN == 5
    _answer(app, stid, sids[1], 'T1', MON, False, n=4, mode='paper')       # 4 wrong in a paper
    _answer(app, stid, sids[1], 'T2', MON, 1, n=2, mode='daily')           # 2 in the Daily mix
    _answer(app, stid, sids[2], 'T1', MON, True, n=4, mode='practice')     # 4 on purpose: not yet
    with app.app_context():
        st = db.session.get(Student, stid)
        assert sr.schedule(st, MON + datetime.timedelta(days=3)) == []
        rows, total = sr.not_learnt(st, MON)
        assert total == 3
        assert [(r['subject_id'], r['topic'], r['wrong']) for r in rows][0] == (sids[1], 'T1', 4)  # most missed first
        p2 = next(r for r in rows if r['subject_id'] == sids[2])
        assert p2['on_purpose'] == 4 and p2['need'] == 1
        assert sr.week_topics(st, MON) == []                               # nor in the weekend review
    _answer(app, stid, sids[2], 'T1', MON, True, n=1, skip=4, mode='drill')  # the 5th: studied
    sched = _sched(app, stid, MON + datetime.timedelta(days=1))
    assert list(sched) == [(sids[2], 'T1')] and sched[(sids[2], 'T1')]['status'] == 'due'
    # once studied, a bad paper day brings it back sooner
    _answer(app, stid, sids[2], 'T1', MON + datetime.timedelta(days=1), False, n=5, mode='paper')
    assert _sched(app, stid, MON + datetime.timedelta(days=2))[(sids[2], 'T1')]['level'] == 0
    with app.app_context():
        st = db.session.get(Student, stid)
        assert {(r['subject_id'], r['topic']) for r in sr.not_learnt(st, MON)[0]} == {(sids[1], 'T1'), (sids[1], 'T2')}


@pytest.mark.real_line
def test_not_learnt_on_the_revise_page_and_app(app, four):
    c, sids, stid = four
    _no_exam(app)
    _answer(app, stid, sids[1], 'T1', MON, False, n=3, mode='paper')
    html = c.get('/exam/mock-jamb/study/revise').get_data(as_text=True)
    assert 'Not learnt yet' in html and 'Start this topic' in html and 'T1' in html
    client = app.test_client()
    tok = _tok(app, client, stid)
    d = client.get('/api/v1/study/revise', headers=_h(tok)).get_json()
    assert d['topics'] == [] and d['not_learnt_total'] == 1
    assert d['not_learnt'][0]['topic'] == 'T1' and d['not_learnt'][0]['wrong'] == 3 and d['studied_min'] == 5


def test_weekend_review_is_up_to_30_questions():
    assert sr.REVIEW_MAX == 30
    assert sr.REVIEW_TOPICS * sr.PER_WEEK_TOPIC >= sr.REVIEW_MAX    # a full week can fill all 30
