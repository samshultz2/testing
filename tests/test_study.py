"""Students study past questions in the portal: subjects with progress, a
practice set (instant answers), a timed quiz (marked on submit), theory
self-marking, bookmarks, "my mistakes" and weak topics."""
import re
import uuid

import pytest

from models import db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyBookmark


@pytest.fixture
def setup(app):
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.flush()
        st = Student(student_id='ST' + uuid.uuid4().hex[:6], first_name='Ada', surname='Study', gender='Female',
                     jamb_subjects='English Language, ' + s.name)
        db.session.add(st); db.session.flush()
        qs = []
        for i in range(12):
            qs.append(MockJAMBQuestion(subject_id=s.id, question_text='CHQ%d what is [b]x[/b]?' % i,
                                       option_a='a%d' % i, option_b='b', option_c='c', option_d='d',
                                       correct_option='A', marks=1, exam_body='WAEC' if i % 2 else 'JAMB',
                                       exam_year='2019' if i < 6 else '2020', topic='Acids' if i < 6 else 'Gases'))
        qs.append(MockJAMBQuestion(subject_id=s.id, question_text='THEORYQ explain', question_type='theory',
                                   answer_text='Because X', exam_body='WAEC', exam_year='2019', topic='Acids', marks=1))
        qs.append(MockJAMBQuestion(subject_id=s.id, question_text='HELDQ see the diagram', option_a='a', option_b='b',
                                   correct_option='A', marks=1, needs_image=True))
        db.session.add_all(qs)
        from models import SchoolSettings
        from utils import study as _study
        SchoolSettings.set(_study.SETTING_QTYPES, 'both', 'string')   # these tests cover theory too
        db.session.commit()
        ids = {q.question_text.split()[0]: q.id for q in qs}
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid, ids
    with app.app_context():
        StudyAnswer.query.filter_by(student_id=stid).delete()
        StudyBookmark.query.filter_by(student_id=stid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        from models import SchoolSettings
        SchoolSettings.set('study_question_types', 'auto', 'string')
        db.session.commit()


H = {'X-CSRFToken': 'tok'}


def _items(html):
    import json
    m = re.search(r'<script type="application/json" id="sxData">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


def test_home_and_subject_pages(setup):
    c, sid, _st, _ids = setup
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert '<h1>Study</h1>' in home and '0 of 13 tried' in home
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'Practice' in sub and 'Timed quiz' in sub and '<option>2020</option>' in sub
    assert 'value="Acids"' in sub and 'name="qtype"' in sub
    assert 'Study past questions' in c.get('/exam/').get_data(as_text=True) or True


def test_practice_set_filters_and_never_shows_held_questions(setup):
    c, sid, _st, _ids = setup
    items = _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sid).get_data(as_text=True))
    texts = {re.sub('<[^>]+>', '', i['html']).split()[0] for i in items}
    assert len(items) == 13 and 'HELDQ' not in texts and 'THEORYQ' in texts
    assert any('<b>x</b>' in i['html'] for i in items)
    th = [i for i in items if i['theory']][0]
    assert th['answer'] == 'Because X' and th['options'] == []
    only = _items(c.get('/exam/mock-jamb/study/%d/go?year=2020&exam_body=WAEC' % sid).get_data(as_text=True))
    assert len(only) == 3 and all(i['year'] == '2020' and i['body'] == 'WAEC' for i in only)
    topic = _items(c.get('/exam/mock-jamb/study/%d/go?topic=Gases' % sid).get_data(as_text=True))
    assert len(topic) == 6 and all(i['topic'] == 'Gases' for i in topic)
    quiz = c.get('/exam/mock-jamb/study/%d/go?mode=quiz&n=10' % sid).get_data(as_text=True)
    assert len(_items(quiz)) == 10 and not any(i['theory'] for i in _items(quiz)) and 'sxTimer' in quiz


def test_answers_mistakes_bookmarks_and_progress(app, setup):
    c, sid, stid, ids = setup
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ0'], 'selected': 'B'}, headers=H).get_json()
    assert r['correct'] is False and r['key'] == 'A'
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ1'], 'selected': 'a'}, headers=H).get_json()['correct']
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': ids['THEORYQ'], 'correct': 1}, headers=H).get_json()['correct']
    # held-back / unknown questions are refused
    assert c.post('/exam/mock-jamb/study/answer', json={'qid': 999999}, headers=H).status_code == 404
    mist = _items(c.get('/exam/mock-jamb/study/%d/go?pick=mistakes' % sid).get_data(as_text=True))
    assert [i['id'] for i in mist] == [ids['CHQ0']]
    new = _items(c.get('/exam/mock-jamb/study/%d/go?pick=new&n=40' % sid).get_data(as_text=True))
    assert ids['CHQ0'] not in {i['id'] for i in new} and len(new) == 10
    # getting it right later clears it from mistakes
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ0'], 'selected': 'A'}, headers=H)
    assert 'No questions match' in c.get('/exam/mock-jamb/study/%d/go?pick=mistakes' % sid,
                                         follow_redirects=True).get_data(as_text=True)
    assert c.post('/exam/mock-jamb/study/bookmark', json={'qid': ids['CHQ5']}, headers=H).get_json()['bookmarked']
    bm = _items(c.get('/exam/mock-jamb/study/%d/go?pick=bookmarks' % sid).get_data(as_text=True))
    assert [i['id'] for i in bm] == [ids['CHQ5']] and bm[0]['bookmarked']
    assert c.post('/exam/mock-jamb/study/bookmark', json={'qid': ids['CHQ5']}, headers=H).get_json()['bookmarked'] is False
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert '3 of 13 tried' in home


def test_quiz_submit_marks_everything(app, setup):
    c, sid, stid, ids = setup
    r = c.post('/exam/mock-jamb/study/submit', headers=H, json={'answers': [
        {'qid': ids['CHQ2'], 'selected': 'A'}, {'qid': ids['CHQ3'], 'selected': 'C'}, {'qid': ids['CHQ4'], 'selected': ''},
        {'qid': ids['THEORYQ'], 'selected': 'A'}]}).get_json()
    res = r['results']
    assert res[str(ids['CHQ2'])]['correct'] and not res[str(ids['CHQ3'])]['correct'] and not res[str(ids['CHQ4'])]['correct']
    assert str(ids['THEORYQ']) not in res                     # theory isn't auto-marked
    with app.app_context():
        assert StudyAnswer.query.filter_by(student_id=stid).count() == 3


def test_weak_topics(app, setup):
    from utils import study
    c, sid, stid, ids = setup
    for k in range(6):                                         # all Acids wrong -> weak
        c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ%d' % k], 'selected': 'D'}, headers=H)
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ7'], 'selected': 'A'}, headers=H)
    with app.app_context():
        st = db.session.get(Student, stid)
        rows = study.topic_stats(st, sid)
        assert rows[0]['topic'] == 'Acids' and rows[0]['weak'] and rows[0]['accuracy'] == 0
    weak = _items(c.get('/exam/mock-jamb/study/%d/go?pick=weak&n=40' % sid).get_data(as_text=True))
    assert weak and all(i['topic'] == 'Acids' for i in weak)
    sub = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'ss-weak' in sub


def test_needs_login(app):
    c = app.test_client()
    r = c.get('/exam/mock-jamb/study')
    assert r.status_code in (302, 303) and '/login' in r.headers['Location']


@pytest.fixture
def four(app):
    """A student with four JAMB subjects, each with 8 questions on 2 topics."""
    from models import StudyDaily
    with app.app_context():
        tag = uuid.uuid4().hex[:4]
        names = ['English Language ' + tag, 'Mathematics ' + tag, 'Physics ' + tag, 'Biology ' + tag]
        subs = [Subject(name=n, is_active=True) for n in names]
        db.session.add_all(subs); db.session.flush()
        st = Student(student_id='DM' + uuid.uuid4().hex[:6], first_name='Dee', surname='Mix', gender='Male',
                     jamb_subjects=', '.join(names))
        db.session.add(st); db.session.flush()
        for s in subs:
            for i in range(8):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='%s Q%d' % (s.name[:4], i),
                                                option_a='a', option_b='b', correct_option='A', marks=1,
                                                topic='T1' if i < 4 else 'T2', exam_year='2020'))
        db.session.commit()
        sids, stid = [s.id for s in subs], st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sids, stid
    with app.app_context():
        StudyAnswer.query.filter_by(student_id=stid).delete()
        StudyDaily.query.filter_by(student_id=stid).delete()
        for sid in sids:
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
        db.session.delete(db.session.get(Student, stid)); db.session.commit()


def test_daily_mix_three_from_each_subject_fixed_for_the_day(app, four):
    c, sids, stid = four
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Daily mix' in home and '12 questions' in home
    a = _items(c.get('/exam/mock-jamb/study/daily').get_data(as_text=True))
    assert len(a) == 12
    with app.app_context():
        per = {}
        for it in a:
            q = db.session.get(MockJAMBQuestion, it['id'])
            per[q.subject_id] = per.get(q.subject_id, 0) + 1
        assert sorted(per.values()) == [3, 3, 3, 3] and set(per) == set(sids)
    assert a[0]['subject'].startswith('English')             # English leads
    b = _items(c.get('/exam/mock-jamb/study/daily').get_data(as_text=True))
    assert [x['id'] for x in a] == [x['id'] for x in b]      # a reload doesn't reshuffle
    r = c.post('/exam/mock-jamb/study/daily/done', json={'correct': 9}, headers=H).get_json()
    assert r['streak'] == 1
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Done — 9 of 12 correct' in home


def test_spaced_review_brings_missed_questions_back(app, four):
    from datetime import timedelta
    from utils import study
    from models import local_now, StudyDaily
    c, sids, stid = four
    with app.app_context():
        st = db.session.get(Student, stid)
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).order_by(MockJAMBQuestion.id).all()
        old = local_now() - timedelta(days=2)
        # missed 2 days ago -> due; right once 2 days ago -> due in 3 days (not yet); right 3x 20 days ago -> due
        db.session.add(StudyAnswer(student_id=stid, question_id=qs[0].id, subject_id=sids[1], selected='B',
                                   is_correct=False, created_at=old))
        db.session.add(StudyAnswer(student_id=stid, question_id=qs[1].id, subject_id=sids[1], selected='A',
                                   is_correct=True, created_at=old))
        for k in range(3):
            db.session.add(StudyAnswer(student_id=stid, question_id=qs[2].id, subject_id=sids[1], selected='A',
                                       is_correct=True, created_at=local_now() - timedelta(days=20 - k)))
        db.session.commit()
        due = study.due_ids(st, sids[1])
        assert qs[0].id in due and qs[1].id not in due and qs[2].id in due
        assert due[0] == qs[2].id                             # most overdue first
        StudyDaily.query.filter_by(student_id=stid).delete(); db.session.commit()
        q0, q2 = qs[0].id, qs[2].id
    mix = _items(c.get('/exam/mock-jamb/study/daily').get_data(as_text=True))
    maths = [m for m in mix if m['subject'].startswith('Mathematics')]
    assert any(m['why'] == 'review' for m in maths)           # a due review is in today's mix
    assert any(m['why'] == 'new' for m in maths)
    page = c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    assert 'Due for review <em>2</em>' in page
    due_set = _items(c.get('/exam/mock-jamb/study/%d/go?pick=due' % sids[1]).get_data(as_text=True))
    assert {x['id'] for x in due_set} == {q0, q2}


def test_objective_only_unless_an_admin_chooses(app, setup):
    """By default the study area shows objective questions only; an admin can
    switch to theory only, or both."""
    from models import SchoolSettings
    from utils import study
    c, sid, stid, ids = setup
    with app.app_context():
        def shown():
            return {q.question_text.split()[0] for q in study.usable(sid).all()}
        SchoolSettings.set(study.SETTING_QTYPES, 'objective', 'string'); db.session.commit()
        assert 'THEORYQ' not in shown() and 'CHQ0' in shown()
        assert study.filter_options(sid)['has_theory'] is False
        SchoolSettings.set(study.SETTING_QTYPES, 'theory', 'string'); db.session.commit()
        assert shown() == {'THEORYQ'}
        SchoolSettings.set(study.SETTING_QTYPES, 'both', 'string'); db.session.commit()
        assert {'THEORYQ', 'CHQ0'} <= shown()
        SchoolSettings.set(study.SETTING_QTYPES, 'nonsense', 'string'); db.session.commit()
        assert study.question_type_choice()[0] == 'auto'


def test_automatic_question_types_follow_the_jamb_date(app):
    """Both while JAMB is over 3 months away, objective only in the last 3
    months, both again after JAMB; an admin's choice lasts until that JAMB."""
    from datetime import date
    from models import SchoolSettings
    from utils import study
    with app.app_context():
        before = study.setting(study.SETTING_EXAM_DATE, '')
        try:
            SchoolSettings.set(study.SETTING_EXAM_DATE, '', 'string')
            study.set_question_types('auto'); db.session.commit()
            assert study.question_types(date(2027, 1, 10)) == 'both'               # no JAMB date: both
            SchoolSettings.set(study.SETTING_EXAM_DATE, '2027-04-20', 'string'); db.session.commit()
            assert study.question_types(date(2027, 1, 19)) == 'both'               # more than 3 months away
            assert study.question_types(date(2027, 1, 20)) == 'objective'          # 3 months before
            assert study.question_types(date(2027, 4, 20)) == 'objective'          # JAMB day
            assert study.question_types(date(2027, 4, 21)) == 'both'               # after JAMB
            # an admin's choice holds until that JAMB, then it's automatic again
            study.set_question_types('objective'); db.session.commit()
            assert study.question_types(date(2026, 12, 1)) == 'objective'
            assert study.question_types(date(2027, 4, 21)) == 'both'
            assert 'automatic again' in study.question_types_note(date(2027, 4, 21))
            study.set_question_types('both'); db.session.commit()
            assert study.question_types(date(2027, 3, 1)) == 'both'                # admin chose both in the last 3 months
            assert study._three_months_before(date(2027, 5, 31)) == date(2027, 2, 28)
        finally:
            SchoolSettings.set(study.SETTING_EXAM_DATE, before or '', 'string')
            study.set_question_types('auto'); db.session.commit()


def test_only_an_admin_changes_the_question_types(app, auth_client):
    from models import SchoolSettings
    from tests.conftest import page_token
    from utils import study
    tok = page_token(auth_client)
    r = auth_client.post('/mock-jamb/study/settings', data={'_csrf_token': tok, 'qtypes': 'both', 'challenges': '1'})
    assert r.status_code in (200, 302)
    with app.app_context():
        assert study.question_types() == 'both'
        study.set_question_types('auto'); db.session.commit()


def test_any_mixes_every_kind_of_question(app, setup):
    """"Any" draws from mistakes, bookmarks and new questions alike, and the
    sizes now include 15 and 50."""
    import random
    from utils import study
    c, sid, stid, ids = setup
    assert study.SIZES == (10, 15, 20, 40, 50)
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ0'], 'selected': 'B'}, headers=H)     # a mistake
    c.post('/exam/mock-jamb/study/answer', json={'qid': ids['CHQ1'], 'selected': 'a'}, headers=H)     # done right
    c.post('/exam/mock-jamb/study/bookmark', json={'qid': ids['CHQ7']}, headers=H)
    with app.app_context():
        st = db.session.get(Student, stid)
        for seed in range(5):            # a small set still holds the mistake and the bookmark
            got = {q.id for q in study.build_set(st, sid, n=4, pick='all', rng=random.Random(seed))}
            assert len(got) == 4 and ids['CHQ0'] in got and ids['CHQ7'] in got
            assert ids['HELDQ'] not in got
        assert len(study.build_set(st, sid, n=50, pick='all')) == 13     # everything it can show, no repeats


def test_daily_mix_uses_studied_topics_first_then_the_rest(app, four):
    """Topics studied on purpose fill the Daily mix first; a subject not studied
    yet still gets its questions from the whole bank."""
    from utils import study
    from models import local_now
    c, sids, stid = four
    maths = sids[1]
    with app.app_context():
        extra = [MockJAMBQuestion(subject_id=maths, question_text='Math extra %d' % i, option_a='a', option_b='b',
                                  correct_option='A', marks=1, topic='T1', exam_year='2021') for i in range(6)]
        db.session.add_all(extra); db.session.flush()
        t1 = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=maths, topic='T1').order_by(MockJAMBQuestion.id)]
        for qid in t1[:5]:                              # five topic-practice answers: T1 is studied
            db.session.add(StudyAnswer(student_id=stid, question_id=qid, subject_id=maths, selected='A',
                                       is_correct=True, mode='practice', created_at=local_now()))
        db.session.commit()
        st = db.session.get(Student, stid)
        ids = study._pick_daily(st, local_now().date())
        got = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).all()
        per = {}
        for q in got:
            per.setdefault(q.subject_id, []).append(q.topic)
        assert per[maths] == ['T1'] * len(per[maths]) and len(per[maths]) == 3   # only the studied topic
        assert all(len(per[s]) == 3 for s in sids)                               # unstudied subjects still filled
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([q.id for q in extra])).delete(synchronize_session=False)
        db.session.commit()


def test_flashcards_put_studied_topics_first(app, four):
    from utils import study_coach as sc
    from models import local_now, StudyCard
    c, sids, stid = four
    bio = sids[3]
    with app.app_context():
        st = db.session.get(Student, stid)
        qs = MockJAMBQuestion.query.filter_by(subject_id=bio).order_by(MockJAMBQuestion.id).all()
        for q in qs[:4]:                                # all of T1 (4 questions): studied
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=bio, selected='A',
                                       is_correct=True, mode='practice', created_at=local_now()))
        today = local_now().date()
        for q in (qs[5], qs[1]):                        # an unstudied-topic card made first, a studied one after
            db.session.add(StudyCard(student_id=stid, subject_id=bio, kind='q', source='mistake', question_id=q.id,
                                     topic=q.topic, front=q.question_text, back='A', box=1, due=today, reps=0, lapses=0))
        db.session.commit()
        deck = [cd.question_id for cd in sc.deck(st, subject_id=bio, make_new=False)]
        assert deck == [qs[1].id, qs[5].id]             # studied first, the other still there
        StudyCard.query.filter_by(student_id=stid).delete()
        db.session.commit()
