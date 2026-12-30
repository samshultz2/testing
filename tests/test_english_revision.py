"""English in the revision features: each part JAMB sets is a topic (Vowels,
Word Stress, Synonyms, Novel · Chapter 3 …), every Daily mix has an oral and
a novel question, the weekly plan has an oral and a novel block, the novel
reading plan spreads the chapters to finish 8 weeks before JAMB, and the
weakest sound gets more questions."""
import datetime
import random
import uuid

import pytest

from models import (db, JambNovel, JambNovelChapter, MockJAMBQuestion, NovelReading, SchoolSettings, Student,
                    StudyAnswer, Subject)
from tests.test_novel_library import novel  # noqa: F401  (fixture)
from utils import english_revision as er, novel_plan, study

TODAY = datetime.date(2027, 3, 3)       # a Wednesday


def _q(sid, section, text, sub=None, topic=None):
    q = MockJAMBQuestion(subject_id=sid, section=section, question_text=text, subtopic=sub, topic=topic,
                         option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A', marks=1,
                         exam_body='JAMB', exam_year='2024')
    db.session.add(q)
    return q


@pytest.fixture
def eng(app, novel):
    """The novel fixture's English subject with oral, lexis and chapter questions,
    and seven published chapters."""
    with app.app_context():
        sid = novel['eng']
        made = []
        for i in range(4):
            made.append(_q(sid, 'vowels', 'Vowels %d: choose the word that has the same vowel sound as ship' % i))
            made.append(_q(sid, 'word_stress', 'Stress %d: which word is stressed on the second syllable' % i))
            made.append(_q(sid, 'synonyms', 'Syn %d: nearest in meaning' % i))
        made.append(_q(sid, 'oral', 'Choose the word that rhymes with cat'))
        for ch in (1, 2, 3):
            for i in range(2):
                made.append(_q(sid, 'novel', 'Chapter %d q%d: why did Tola go?' % (ch, i), sub='Chapter %d' % ch,
                               topic=novel['full']))
        from utils import novels
        row = novels.get(novel['full'], create=True)
        for n in range(1, 8):
            db.session.add(JambNovelChapter(novel_id=row.id, number=n, title='Ch %d' % n, body='Text.', words=900,
                                            published=True))
        db.session.commit()
        st = Student.query.filter_by(student_id=novel['student']).first()
        info = dict(novel, sid=sid, ids=[q.id for q in made], stid=st.id, novel_id=row.id)
    yield info
    with app.app_context():
        StudyAnswer.query.filter_by(student_id=info['stid']).delete()
        NovelReading.query.filter_by(student_id=info['stid']).delete()
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(info['ids'])).delete(synchronize_session=False)
        SchoolSettings.set('study_exam_date', '', 'string', 'test')
        db.session.commit()


def _answer(app, stid, sid, qids, right, day=TODAY):
    with app.app_context():
        for k, qid in enumerate(qids):
            ok = right if isinstance(right, bool) else k < right
            db.session.add(StudyAnswer(student_id=stid, question_id=qid, subject_id=sid, selected='A' if ok else 'B',
                                       is_correct=ok, mode='practice',
                                       created_at=datetime.datetime.combine(day, datetime.time(17))))
        db.session.commit()


def _ids(app, sid, section, like=''):
    with app.app_context():
        return [q.id for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.subject_id == sid,
                                                              MockJAMBQuestion.section == section,
                                                              MockJAMBQuestion.question_text.like(like + '%')).all()]


def test_english_questions_are_revised_by_section(app, eng):
    with app.app_context():
        sid = eng['sid']
        assert er.topic_for('vowels', '', None) == 'Vowels'
        assert er.topic_for('novel', '', 'Chapter 3') == 'Novel · Chapter 3'
        assert er.topic_for('novel', '', None) == 'Novel'
        assert er.topic_for('oral', 'Choose the word that rhymes with cat', None) == 'Rhymes'
        assert er.handles(sid, 'Word Stress') and er.handles(sid, 'Novel · Chapter 2')
        assert not er.handles(sid, 'Algebra')
        from routes.mock_jamb import _bank_query_filter
        base = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(eng['ids']))
        assert _bank_query_filter(sid, topic='Vowels')(base).count() == 4
        assert _bank_query_filter(sid, topic='Rhymes')(base).count() == 1          # from the 'oral' section
        assert _bank_query_filter(sid, topic='Novel · Chapter 2')(base).count() == 2
        assert _bank_query_filter(sid, topic='Oral Forms')(base).count() == 9
    _answer(app, eng['stid'], eng['sid'], _ids(app, eng['sid'], 'vowels', 'Vowels'), True)
    _answer(app, eng['stid'], eng['sid'], _ids(app, eng['sid'], 'novel', 'Chapter 2'), True)
    from utils import study_review as sr
    with app.app_context():
        st = db.session.get(Student, eng['stid'])
        topics = {r['topic'] for r in sr.schedule(st, TODAY) if r['subject_id'] == eng['sid']}
        assert {'Vowels', 'Novel · Chapter 2'} <= topics
        stats = {t['topic'] for t in study.topic_stats(st, eng['sid'])}
        assert {'Vowels', 'Word Stress', 'Synonyms', 'Rhymes'} <= stats


def test_weakest_sound_leads_the_sprint_and_daily_mix(app, eng):
    sid, stid = eng['sid'], eng['stid']
    stress = _ids(app, sid, 'word_stress', 'Stress')
    vowels = _ids(app, sid, 'vowels', 'Vowels')
    _answer(app, stid, sid, stress, 1)               # 1 of 4 right
    _answer(app, stid, sid, vowels, True)
    with app.app_context():
        st = db.session.get(Student, stid)
        focus = er.weakest_sound(st, sid)
        assert focus and focus['topic'] == 'Word Stress' and focus['accuracy'] == 25
        assert 'Word Stress' in focus['why'] and 'ids' not in er.public(focus)
        pick = [q.id for q in study.sprint_set(st, sid, section='word_stress', n=5, rng=random.Random(1))]
        assert set(stress) & set(pick)
        share = er.sprint_share(st, sid, None, 10, random.Random(2))
        assert share and set(share) <= set(stress)
        assert er.sprint_share(st, sid, 'synonyms', 10, random.Random(2)) == []
        daily = er.daily_picks(st, sid, set(eng['ids']), random.Random(3))
        assert any(i in stress for i in daily)                                  # one oral, the weakest
        novel_q = {q.id for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(eng['ids']),
                                                                 MockJAMBQuestion.section == 'novel')}
        assert any(i in novel_q for i in daily)                                 # and one on the novel


def test_novel_reading_plan_spreads_chapters_to_finish_early(app, eng, monkeypatch):
    with app.app_context():
        st = db.session.get(Student, eng['stid'])
        p = novel_plan.plan(st, TODAY)
        assert p['total'] == 7 and p['per_week'] == novel_plan.DEFAULT_PER_WEEK   # no JAMB date: 2 a week
        assert [c['number'] for c in p['this_week']] == [1, 2]
        assert novel_plan.line(p).startswith('This week: read chapters 1–2')
        exam = TODAY + datetime.timedelta(weeks=10)                             # finish 8 weeks before: 7 chapters over 3 weeks
        SchoolSettings.set('study_exam_date', exam.isoformat(), 'string', 'test')
        db.session.commit()
        p = novel_plan.plan(st, TODAY)
        assert p['per_week'] == 3 and p['finish_by'] == (exam - datetime.timedelta(weeks=8)).isoformat()
        assert p['final'] is None
        from utils import novel_reading
        monkeypatch.setattr(novel_reading, '_now_ms', lambda: 10 ** 14)        # TODAY is in the future
        at = int(datetime.datetime.combine(TODAY, datetime.time(9)).timestamp() * 1000)   # read this week
        novel_reading.merge(st.id, eng['novel_id'], {'chapters': {'1': {'pct': 1, 'done': True, 'at': at}}})
        p = novel_plan.plan(st, TODAY)
        c1 = p['this_week'][0]
        assert c1['number'] == 1 and c1['read'] and c1['questions'] == 2 and not c1['quiz_done']
        assert novel_plan.week_chapters(st, TODAY) == [1]
        # the final month: every chapter with questions once more
        SchoolSettings.set('study_exam_date', (TODAY + datetime.timedelta(days=20)).isoformat(), 'string', 'test')
        db.session.commit()
        p = novel_plan.plan(st, TODAY)
        assert [c['number'] for c in p['final']] == [1, 2, 3] and not any(c['done'] for c in p['final'])


def test_week_plan_has_oral_and_novel_blocks(app, eng):
    from utils import study_coach as sc
    with app.app_context():
        st = db.session.get(Student, eng['stid'])
        items = sc.build_plan(st, sc.week_start(TODAY))
        eng_topics = [it.get('topic') for it in items if it.get('subject_id') == eng['sid']]
        assert any(t in er.ORAL_TOPICS + (er.ORAL_ALL,) for t in eng_topics)
        assert any((t or '').startswith('Novel') for t in eng_topics)


def test_pages_show_novel_plan_and_weakest_sound(app, client, eng):
    sid, stid = eng['sid'], eng['stid']
    _answer(app, stid, sid, _ids(app, sid, 'word_stress', 'Stress'), False)
    r = client.post('/api/v1/auth/login', json={'student_id': eng['student'], 'password': 'pass123'})
    h = {'Authorization': 'Bearer ' + r.get_json()['token']}
    nov = client.get('/api/v1/study/novel', headers=h).get_json()
    assert nov['plan']['total'] == 7 and nov['plan_line'].startswith('This week')
    sp = client.get('/api/v1/study/sprint', headers=h).get_json()
    assert sp['sound']['topic'] == 'Word Stress'
    home = client.get('/api/v1/study', headers=h).get_json()
    assert home['english']['sound']['topic'] == 'Word Stress' and home['english']['novel']['total'] == 7
    web = app.test_client()
    with web.session_transaction() as sess:
        sess['cbt_student_id'] = stid
    page = web.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'Your reading plan' in page and 'This week: read chapters' in page
    page = web.get('/exam/mock-jamb/study/sprint').get_data(as_text=True)
    assert 'Your weakest sound' in page


def test_daily_todo_reminders_come_at_their_own_times(app, eng):
    from utils import study_nudge as sn
    sid, stid = eng['sid'], eng['stid']
    with app.app_context():
        st = db.session.get(Student, stid)
        morning = datetime.datetime.combine(TODAY, datetime.time(9))
        assert sn.todos(st, morning) == []                               # nothing before its time
        late = datetime.datetime.combine(TODAY, datetime.time(21, 30))
        assert sn.todos(st, late) == []                                  # quiet hours
        eve = datetime.datetime.combine(TODAY, datetime.time(18))
        kinds = {t['kind']: t for t in sn.todos(st, eve)}
        assert 'sprint' in kinds and kinds['sprint']['screen'] == 'Sprint'
        assert kinds['sprint']['key'] == 'todo-sprint-%s' % TODAY.isoformat()
        assert 'novel' in kinds and 'read chapters' in kinds['novel']['body']   # a Wednesday
        assert 'due' not in kinds                                        # not 19:00 yet
    _answer(app, stid, sid, _ids(app, sid, 'synonyms', 'Syn'), True,
            day=TODAY)                                                   # practised English today
    with app.app_context():
        st = db.session.get(Student, stid)
        eve = datetime.datetime.combine(TODAY, datetime.time(20))
        kinds = {t['kind'] for t in sn.todos(st, eve)}
        assert 'sprint' not in kinds
        sn.set_enabled(st, False)
        assert sn.todos(st, eve) == []                                   # reminders off
        sn.set_enabled(st, True)


def test_website_todo_pushes_once_and_not_to_app_users(app, eng, monkeypatch):
    from models import StudyPrefs, StudentPushSubscription
    from models.analytics_models import AnalyticsCache
    from utils import study_remind as rm
    stid = eng['stid']
    sent = []
    monkeypatch.setattr(rm, 'available', lambda app=None: True)
    monkeypatch.setattr(rm, 'push_students', lambda ids, t, b='', url=None, app=None, wait=False: sent.append((t, url)) or 1)
    with app.app_context():
        p = rm.prefs_for(db.session.get(Student, stid), create=True)
        p.remind, p.nudges = True, True
        db.session.add(StudentPushSubscription(student_id=stid, endpoint='https://push.example/%s' % uuid.uuid4().hex,
                                               p256dh='k', auth='a'))
        db.session.commit()
    try:
        eve = datetime.datetime.combine(TODAY, datetime.time(18))
        with app.app_context():
            n = rm.run_todo_pushes(app, eve, force=True)
        assert n == len(sent) and n >= 2
        assert ('Quick English sprint ⚡', '/exam/mock-jamb/study/sprint') in sent
        with app.app_context():
            assert rm.run_todo_pushes(app, eve, force=True) == 0        # each to-do once a day
    finally:
        with app.app_context():
            StudyPrefs.query.filter_by(student_id=stid).delete()
            StudentPushSubscription.query.filter_by(student_id=stid).delete()
            AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('webtodo-%d-%%' % stid)).delete(synchronize_session=False)
            db.session.commit()


def test_activity_page_shows_how_far_the_student_is_in_the_novel(app, eng, auth_client):
    from utils import novel_reading
    import time
    now = int(time.time() * 1000)
    with app.app_context():
        novel_reading.merge(eng['stid'], eng['novel_id'], {
            'chapters': {'1': {'pct': 1, 'done': True, 'at': now - 9000}, '2': {'pct': 1, 'done': True, 'at': now - 5000},
                         '3': {'pct': 0.4, 'para': 12, 'at': now}},
            'last': {'chapter': 3, 'pct': 0.4, 'para': 12, 'at': now}})
        v = novel_plan.teacher_view(db.session.get(Student, eng['stid']))
        assert (v['total'], v['finished'], v['furthest']) == (7, 2, 3)
        assert v['place']['chapter'] == 3 and v['place']['pct'] == 40 and v['place']['title'] == 'Ch 3'
        assert v['overall'] == round((100 + 100 + 40) / 7)
        assert [c['pct'] for c in v['chapters'][:4]] == [100, 100, 40, 0]
    page = auth_client.get('/cbt/activity/%d' % eng['stid']).get_data(as_text=True)
    assert 'id="asNovel"' in page and '2 of 7 chapters finished' in page
    assert 'Chapter 3: Ch 3 · 40% through it' in page and 'Last read' in page
