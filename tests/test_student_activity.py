"""Student activity (who's online, doing what, last login, timeline) and
repeated past questions (reworded repeats grouped for students)."""
import uuid
from datetime import timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudentPresence, CBTLoginEvent,
                    local_now)
from tests.conftest import auth_csrf


@pytest.fixture
def kid(app):
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='AC' + uuid.uuid4().hex[:6], first_name='Ngozi', surname='Okafor', gender='Female',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        qs = [
            ('Which gas is produced when zinc reacts with dilute hydrochloric acid?', ['hydrogen', 'oxygen', 'chlorine', 'nitrogen'], 'A', '2010'),
            ('When dilute HCl is added to zinc granules, the gas given off is', ['chlorine', 'hydrogen', 'oxygen', 'carbon dioxide'], 'B', '2014'),
            ('The gas evolved when zinc is treated with dilute hydrochloric acid is', ['hydrogen', 'oxygen', 'chlorine', 'nitrogen'], 'A', '2019'),
            ('Which of these is a noble gas?', ['neon', 'sodium', 'chlorine', 'iron'], 'A', '2011'),
            ('Which element has atomic number 10?', ['neon', 'sodium', 'chlorine', 'iron'], 'A', '2016'),
            ('Calculate the number of moles in 4 g of NaOH (Na = 23, O = 16, H = 1)', ['0.1', '0.2', '1.0', '0.4'], 'A', '2012'),
        ]
        for text, (a, b, c, d), key, year in qs:
            db.session.add(MockJAMBQuestion(subject_id=s.id, question_text=text, option_a=a, option_b=b, option_c=c,
                                            option_d=d, correct_option=key, marks=1, topic='Gases', exam_body='JAMB',
                                            exam_year=year))
        db.session.commit()
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid
    with app.app_context():
        StudentPresence.query.filter_by(student_id=stid).delete()
        CBTLoginEvent.query.filter_by(student_id=stid).delete()
        StudyAnswer.query.filter_by(student_id=stid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def test_presence_tracks_what_a_student_is_doing(app, kid):
    from utils import student_presence
    c, sid, stid = kid
    assert c.get('/exam/mock-jamb/study/%d' % sid).status_code == 200
    with app.app_context():
        p = StudentPresence.query.filter_by(student_id=stid).one()
        assert p.activity.startswith('Studying: Chemistry') and p.area == 'study' and p.last_seen
    c.get('/exam/mock-jamb/study/%d/go?mode=drill&topic=Gases' % sid)
    with app.app_context():
        assert 'speed drill' in StudentPresence.query.filter_by(student_id=stid).one().activity
    # a background save only refreshes the time, not the label
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sid).first().id
        p = StudentPresence.query.filter_by(student_id=stid).one()
        p.last_seen = local_now() - timedelta(minutes=2); db.session.commit()
    c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': 'A'},
           headers={'X-CSRFToken': 'tok'})
    with app.app_context():
        p = StudentPresence.query.filter_by(student_id=stid).one()
        assert 'speed drill' in p.activity and (local_now() - p.last_seen).total_seconds() < 30
    c.get('/exam/logout')
    with app.app_context():
        p = StudentPresence.query.filter_by(student_id=stid).one()
        assert p.area == 'out' and p.last_seen < student_presence.online_cut()


def test_staff_activity_page_with_names_and_timeline(app, kid, auth_client):
    c, sid, stid = kid
    with app.app_context():
        db.session.add(CBTLoginEvent(student_id=stid, event='login', device_type='Mobile', device_model='Redmi 13C',
                                     browser='Chrome', created_at=local_now() - timedelta(minutes=3)))
        db.session.commit()
    c.get('/exam/mock-jamb/study/%d' % sid)
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sid).first().id
    for _ in range(3):
        c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': 'A', 'seconds': 20},
               headers={'X-CSRFToken': 'tok'})
    page = auth_client.get('/cbt/activity').get_data(as_text=True)
    assert 'Student activity' in page and 'Okafor Ngozi' in page and 'Studying: Chemistry' in page
    assert 'Redmi 13C' in page
    allp = auth_client.get('/cbt/activity?show=all&q=okafor').get_data(as_text=True)
    assert 'Okafor Ngozi' in allp
    part = auth_client.get('/cbt/activity?partial=1').get_data(as_text=True)
    assert '<html' not in part and 'Okafor Ngozi' in part
    x = auth_client.get('/cbt/activity?show=all&format=xlsx')
    assert x.status_code == 200 and x.data[:2] == b'PK'
    d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
    assert 'Online now' in d and 'Logged in' in d and 'Practised Chemistry' in d and 'Gases' in d
    assert '3 of 3 right (100%)' in d


def test_student_page_shows_topic_scores_revision_flashcards_and_struggling_topics(app, kid, auth_client):
    """One student's page: each practice session with its topics and score,
    a day spent revising topics that were due (and which), flashcards with how
    many were known, and the studied topics still below 60% right."""
    from models import StudyCard, StudyCardReview
    from utils import study_coach as sc
    c, sid, stid = kid
    now = local_now().replace(microsecond=0)
    with app.app_context():
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid).order_by(MockJAMBQuestion.id)]
        first, later = now - timedelta(days=10), now - timedelta(days=2)
        for i, q in enumerate(qids[:5]):            # studied on purpose: 2 of 5 right
            db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, selected='A', mode='practice',
                                       is_correct=i < 2, created_at=first + timedelta(minutes=i)))
        for i, q in enumerate(qids[:5]):            # came back after it was due: 1 of 5 right
            db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, selected='A', mode='practice',
                                       is_correct=i < 1, created_at=later + timedelta(minutes=i)))
        card = StudyCard(student_id=stid, subject_id=sid, kind='q', source='mistake', question_id=qids[0],
                         topic='Gases', box=0)
        db.session.add(card); db.session.flush()
        for knew in (True, True, False):
            sc.grade(card, knew)
        db.session.commit()
    try:
        d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
        assert 'Practised Chemistry' in d and '2 of 5 right (40%)' in d and '1 of 5 right (20%)' in d
        assert 'Due for revision: revised 1 topic' in d and 'Gases (Chemistry' in d
        assert 'Flashcards' in d and 'knew 2 of 3 (67%)' in d
        assert 'still struggle' in d and '30%' in d
    finally:
        with app.app_context():
            StudyCardReview.query.filter_by(student_id=stid).delete()
            StudyCard.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_repeated_questions_grouped_for_students(app, kid, auth_client):
    from utils import question_repeats as qr
    c, sid, stid = kid
    r = auth_client.post('/mock-jamb/study/repeats', data={'_csrf_token': auth_csrf(auth_client)})
    assert r.status_code in (302, 303)
    with app.app_context():
        rows = {q.question_text[:24]: (q.repeat_group, q.repeat_count)
                for q in MockJAMBQuestion.query.filter_by(subject_id=sid)}
        zinc = [(q.repeat_group, q.repeat_count) for q in MockJAMBQuestion.query.filter_by(subject_id=sid)
                if 'zinc' in q.question_text]
        assert len(zinc) == 3 and len({g for g, _n in zinc}) == 1 and zinc[0][0] is not None and zinc[0][1] == 3
        assert rows['Which of these is a nobl'][0] is None      # same options & answer, different question
        assert rows['Calculate the number of '][0] is None
        assert qr.counts_by_subject([sid]) == {sid: 1}
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'Repeated questions' in sub and 'value="repeats"' in sub
    page = c.get('/exam/mock-jamb/study/%d/repeats' % sid).get_data(as_text=True)
    assert 'Asked 3×' in page and 'JAMB 2019' in page and 'How it was asked in 2 other papers' in page
    s = c.get('/exam/mock-jamb/study/%d/go?pick=repeats&n=10' % sid).get_data(as_text=True)
    assert s.count('"repeat": 3') == 1        # one wording per repeated question


def test_purging_a_student_clears_study_and_portal_records(app, auth_client):
    """Students → Trash → delete forever works for a student who studied and
    was online (Postgres enforces these foreign keys)."""
    from models import StudyCard, StudyPlan, QuestionReport
    with app.app_context():
        s = Subject(name='Purge ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='PG' + uuid.uuid4().hex[:6], first_name='Old', surname='Leaver', gender='Male',
                     is_active=False)
        db.session.add(st); db.session.flush()
        # SQLite can reuse a deleted student's id; drop any row another test left behind
        StudentPresence.query.filter_by(student_id=st.id).delete()
        q = MockJAMBQuestion(subject_id=s.id, question_text='Q?', option_a='a', option_b='b', correct_option='A', marks=1)
        db.session.add(q); db.session.flush()
        db.session.add_all([
            StudyAnswer(student_id=st.id, question_id=q.id, subject_id=s.id, selected='A', is_correct=True),
            StudentPresence(student_id=st.id, last_seen=local_now(), activity='Flashcards', area='study'),
            CBTLoginEvent(student_id=st.id, event='login'),
            StudyCard(student_id=st.id, kind='fact', fact_key=uuid.uuid4().hex, front='x', back='y', box=0),
            StudyPlan(student_id=st.id, week=local_now().date(), items='[]'),
            QuestionReport(question_id=q.id, student_id=st.id, reason='other'),
        ])
        db.session.commit()
        stid, sid, qid = st.id, s.id, q.id
    r = auth_client.post('/students/%d/purge' % stid, data={'_csrf_token': auth_csrf(auth_client)})
    assert r.status_code in (200, 302, 303)
    with app.app_context():
        assert db.session.get(Student, stid) is None
        for m in (StudyAnswer, StudentPresence, CBTLoginEvent, StudyCard, StudyPlan):
            assert m.query.filter_by(student_id=stid).count() == 0
        rep = QuestionReport.query.filter_by(question_id=qid).one()
        assert rep.student_id is None                      # kept for teachers, without the name
        db.session.delete(rep)
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Subject, sid)); db.session.commit()


def test_scanner_paths_get_a_plain_404(app):
    c = app.test_client()
    for p in ('/.git/HEAD', '/.git/index', '/.env', '/wp-login.php', '/vendor/phpunit/x', '/admin/config.php'):
        r = c.get(p)
        assert r.status_code == 404 and r.data == b'Not found', p
    assert c.get('/login').status_code == 200          # real pages unaffected


def test_week_usage_app_web_and_not_studied(app, kid, auth_client):
    """'This week' on the activity page: app vs website users, who studied,
    study minutes, and the 'Not studied this week' tab."""
    from models import ApiToken, local_now
    from utils import student_activity as sa
    _c, sid, stid = kid
    row = lambda week: [{'id': stid, 'where': 'SS3 Gold', 'week': week, 'last_seen': None, 'device': ''}]
    with app.app_context():
        u = sa.week_usage(row(0))
        assert (u['total'], u['studied'], u['app'], u['web'], u['not_studied']) == (1, 0, 0, 0, 1)
        q = MockJAMBQuestion.query.filter_by(subject_id=sid).first()
        db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, selected='A', is_correct=True,
                                   mode='practice', seconds=90, created_at=local_now()))
        db.session.add(ApiToken(kind='student', student_id=stid, token_hash='wk' + uuid.uuid4().hex,
                                last_used_at=local_now()))
        db.session.add(CBTLoginEvent(student_id=stid, event='login', created_at=local_now()))
        db.session.commit()
        u = sa.week_usage(row(1))
        assert (u['studied'], u['app'], u['web'], u['not_studied']) == (1, 1, 1, 0)
        assert u['minutes'] == 2 and u['classes'][0] == {'name': 'SS3 Gold', 'total': 1, 'app': 1, 'web': 1,
                                                         'studied': 1, 'minutes': 2, 'pct': 100}
        ApiToken.query.filter_by(student_id=stid).delete()
        db.session.commit()
    page = auth_client.get('/cbt/activity?show=all').get_data(as_text=True)
    assert 'This week' in page and 'Used the app' in page and 'Not studied this week' in page
    assert auth_client.get('/cbt/activity?show=nostudy').status_code == 200


def test_student_week_summary_text_and_feed_window(app):
    import datetime as dt
    from utils import study_work as sw
    sun = dt.datetime(2026, 12, 20, 18, 0)              # a Sunday, 6 pm
    assert sw.week_report_day(sun) == sun.date()
    assert sw.week_report_day(sun.replace(hour=9)) is None
    assert sw.week_report_day(sun + dt.timedelta(days=2)) == sun.date()       # Tuesday
    assert sw.week_report_day(sun + dt.timedelta(days=3)) is None             # Wednesday
    s = {'answered': 40, 'days': 4, 'accuracy': 65, 'dailies': 2, 'weakest': {'name': 'Physics', 'accuracy': 48},
         'projection': {'total': 231, 'out_of': 400}}
    t = sw.student_week_text(s)
    assert t.startswith('You studied on 4 of the last 7 days: 40 questions, 65% correct.')
    assert 'Work on Physics next (48%)' in t and 'about 231' in t
    assert "didn't practise" in sw.student_week_text(dict(s, answered=0))


def test_admins_see_the_projected_jamb_score(app, kid, auth_client):
    c, sid, stid = kid
    with app.app_context():
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid)]
        for i in range(20):
            db.session.add(StudyAnswer(student_id=stid, question_id=qids[i % len(qids)], subject_id=sid,
                                       selected='A', is_correct=i % 4 != 0, mode='practice'))
        db.session.commit()
    d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
    assert 'Projected JAMB score' in d and '/ 400' in d
    j = auth_client.get('/cbt/activity/%d' % stid, headers={'Accept': 'application/json', 'X-Requested-With': 'fetch'})
    if j.is_json and j.get_json() and 'jamb' in j.get_json():
        assert j.get_json()['jamb']['ready'] is True


def test_busy_hours_and_daily_trend_add_up_in_the_database(app):
    """The busy-hours grid and the 30-day trend are summed by the database:
    a stretch counts its minutes (at least one) at the hour it started, and a
    student counts once a day whether seen in the history or a login."""
    from datetime import datetime
    from models import StudentActivityLog as L
    from utils import student_activity as sa
    from utils.student_presence import _ensure_log
    with app.app_context():
        _ensure_log()
        a = Student(student_id='BH' + uuid.uuid4().hex[:6], first_name='Busy', surname='A', gender='Male', is_active=True)
        b = Student(student_id='BH' + uuid.uuid4().hex[:6], first_name='Busy', surname='B', gender='Male', is_active=True)
        db.session.add_all([a, b]); db.session.flush()
        now = datetime(2026, 3, 18, 20, 0)                 # a Wednesday
        mon = datetime(2026, 3, 16, 9, 10)                 # Monday 09:10
        db.session.add_all([
            L(student_id=a.id, started_at=mon, ended_at=mon + timedelta(minutes=25), area='study', activity='x', source='app'),
            L(student_id=a.id, started_at=mon + timedelta(minutes=30), ended_at=None, area='study', activity='y', source='app'),
            L(student_id=b.id, started_at=mon + timedelta(minutes=5), ended_at=mon + timedelta(minutes=15), area='cbt', activity='z', source='web'),
            L(student_id=a.id, started_at=now - timedelta(days=40), ended_at=now - timedelta(days=40), area='study', activity='old', source='web'),
            CBTLoginEvent(student_id=b.id, event='login', created_at=datetime(2026, 3, 17, 8, 0)),
            CBTLoginEvent(student_id=a.id, event='login', created_at=mon),
        ])
        db.session.commit()
        ids = [a.id, b.id]
        g = sa.busy_hours(ids, 30, now)
        assert g['cells'][0][9]['m'] == 36                 # 25 + 1 (still open) + 10
        assert sum(c['m'] for row in g['cells'] for c in row) == 36 and g['busiest'] == 'Mon 09:00'
        d = {x['day']: x['n'] for x in sa.daily_active(ids, 30, now)['days']}
        assert d[mon.date()] == 2 and d[datetime(2026, 3, 17).date()] == 1
        assert sum(d.values()) == 3
        assert sa.daily_active([a.id], 30, now)['peak'] == 1


def test_back_to_back_sets_show_separately_with_the_score_the_student_saw(app, kid, auth_client):
    """Two finished sets on one topic within minutes (4 of 11, then 9 of 10)
    were joined into one "13 of 21" entry. Each finished set is now its own entry;
    answers of a set never finished still group by time."""
    import json as _json
    from datetime import datetime as _dt
    from models import StudyRound
    from utils.timeutil import now as school_now
    c, sid, stid = kid
    skew = school_now() - _dt.now()                       # sets use the school's clock, answers the server's
    t0 = _dt.now().replace(microsecond=0) - timedelta(hours=2)
    with app.app_context():
        for i in range(25):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Elasticity %d: Hooke law question' % i, option_a='a',
                                            option_b='b', option_c='c', option_d='d', correct_option='A', marks=1,
                                            topic='Elasticity', exam_body='JAMB', exam_year='2015'))
        db.session.commit()
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='Elasticity').order_by(MockJAMBQuestion.id)]

        def answer(ids, right, start):
            for i, q in enumerate(ids):
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, selected='A', mode='practice',
                                           is_correct=i < right, seconds=40, created_at=start + timedelta(seconds=50 * i)))
            end = start + timedelta(seconds=50 * len(ids))
            return end
        e1 = answer(qids[:11], 4, t0)                                         # set 1: 4 of 11
        db.session.add(StudyRound(student_id=stid, subject_id=sid, mode='practice', topic='Elasticity', correct=4, answered=11,
                                  asked=11, question_ids=_json.dumps(qids[:11]), created_at=e1 + skew))
        s2 = e1 + timedelta(minutes=2)
        e2 = answer(qids[11:21], 9, s2)                                       # set 2: 9 of 10, straight after
        db.session.add(StudyRound(student_id=stid, subject_id=sid, mode='practice', topic='Elasticity', correct=9, answered=10,
                                  asked=10, question_ids=_json.dumps(qids[11:21]), created_at=e2 + skew))
        answer(qids[21:24], 1, e2 + timedelta(minutes=3))                     # a third set left unfinished: 1 of 3
        db.session.commit()
    try:
        d = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
        assert '4 of 11 right' in d and '9 of 10 right (90%)' in d and '1 of 3 right' in d
        assert '13 of 21' not in d and '14 of 24' not in d
    finally:
        with app.app_context():
            StudyRound.query.filter_by(student_id=stid).delete()
            db.session.commit()
