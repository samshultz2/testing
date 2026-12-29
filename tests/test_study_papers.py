"""Study area, round 4: students' own practice papers (kept apart from school
mocks), Fix your mock, target vs projection, progress, reminders, English
sprint and the app manifest."""
import json
import re
import uuid
from datetime import timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, MockJAMBExam, MockJAMBAttempt, MockJAMBAnswer,
                    MockJAMBResult, StudyAnswer, StudyDaily, StudyPaper, StudyProgress, StudyPrefs,
                    StudentPushSubscription, AcademicSession)
from tests.test_study_more import four, H, _items  # noqa: F401  (fixture)


def _data(html):
    return json.loads(re.search(r'id="pqData">(.*?)</script>', html, re.S).group(1))


@pytest.fixture
def cleanup(app, four):
    yield four
    c, sids, stid = four
    with app.app_context():
        for M in (StudyPaper, StudyProgress, StudyPrefs, StudentPushSubscription):
            M.query.filter_by(student_id=stid).delete()
        for att in MockJAMBAttempt.query.filter_by(student_id=stid).all():
            MockJAMBAnswer.query.filter_by(attempt_id=att.id).delete()
            db.session.delete(att)
        MockJAMBResult.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_practice_paper_is_the_students_own_and_never_a_school_mock(app, cleanup):
    c, sids, stid = cleanup
    with app.app_context():
        before = (MockJAMBAttempt.query.count(), MockJAMBResult.query.count(), MockJAMBAnswer.query.count(),
                  MockJAMBExam.query.count())
    home = c.get('/exam/mock-jamb/study/paper').get_data(as_text=True)
    assert 'Practice paper' in home and "doesn't count towards school mocks" in home
    r = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': sids[:2]})
    assert r.status_code in (302, 303)
    page = c.get(r.headers['Location']).get_data(as_text=True)
    d = _data(page)
    assert [s['id'] for s in d['paper']] == sids[:2]
    qs = [q for s in d['paper'] for g in s['groups'] for q in g['questions']]
    assert len(qs) == 20 and 'correct' not in json.dumps(d['paper'])        # no answer keys sent
    assert d['seconds_left'] > 59 * 60                                     # 30 min a subject
    # answer half right (key is A), save, then submit with the rest
    first = {str(q['id']): 'A' for q in qs[:10]}
    assert c.post('/exam/mock-jamb/study/paper/%d/save' % d['id'], json={'answers': first}, headers=H).get_json()['saved'] == 10
    rest = {str(q['id']): 'B' for q in qs[10:15]}
    r = c.post('/exam/mock-jamb/study/paper/%d/submit' % d['id'], json={'answers': rest}, headers=H).get_json()
    result = c.get(r['url']).get_data(as_text=True)
    assert '10<small>/ 200' in result.replace('\n', '') or '/ 200' in result
    with app.app_context():
        p = db.session.get(StudyPaper, d['id'])
        assert p.status == 'Submitted' and p.total_score == 100              # 10/20 → 50 + 50
        assert StudyAnswer.query.filter_by(student_id=stid, mode='paper').count() == 15
        after = (MockJAMBAttempt.query.count(), MockJAMBResult.query.count(), MockJAMBAnswer.query.count(),
                 MockJAMBExam.query.count())
        assert before == after                                              # school mock data untouched
    mistakes = c.get('/exam/mock-jamb/study/paper/%d/mistakes' % d['id']).get_data(as_text=True)
    assert len(_items(mistakes)) == 10
    assert 'just for you' in c.get('/exam/mock-jamb/study').get_data(as_text=True)


def test_one_paper_at_a_time_and_time_running_out_submits_it(app, cleanup):
    from models import local_now
    c, sids, stid = cleanup
    r1 = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': [sids[0]]})
    r2 = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': [sids[1]]})
    assert r1.headers['Location'] == r2.headers['Location']               # carries on the open one
    pid = int(r1.headers['Location'].rstrip('/').split('/')[-1])
    with app.app_context():
        p = db.session.get(StudyPaper, pid)
        p.started_at = local_now() - timedelta(minutes=31)
        db.session.commit()
    page = c.get('/exam/mock-jamb/study/paper/%d' % pid).get_data(as_text=True)
    assert 'Your answers' in page                                         # marked, not the sitting page
    with app.app_context():
        assert db.session.get(StudyPaper, pid).status == 'Submitted'


def test_fix_your_mock_reads_school_mock_without_changing_it(app, cleanup):
    from models import local_now
    c, sids, stid = cleanup
    with app.app_context():
        ssn = AcademicSession.query.first() or AcademicSession(name='FX ' + uuid.uuid4().hex[:4])
        db.session.add(ssn); db.session.flush()
        ex = MockJAMBExam(name='Mock 2', exam_number=2, session_id=ssn.id, exam_date=local_now().date())
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=stid, status='Submitted', total_score=150,
                              submitted_at=local_now() - timedelta(days=1))
        db.session.add(att); db.session.flush()
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).order_by(MockJAMBQuestion.id).all()
        for q in qs[:3]:
            db.session.add(MockJAMBAnswer(attempt_id=att.id, question_id=q.id, selected_option='B', is_correct=False))
        db.session.add(MockJAMBAnswer(attempt_id=att.id, question_id=qs[3].id, selected_option='A', is_correct=True))
        db.session.commit()
        wrong = [q.id for q in qs[:3]]
        snapshot = sorted((a.question_id, a.selected_option, a.is_correct)
                          for a in MockJAMBAnswer.query.filter_by(attempt_id=att.id).all())
        ex_id = ex.id
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Fix your mock' in home and '3 of 3 missed questions' in home and 'School mock' in home
    items = _items(c.get('/exam/mock-jamb/study/fix').get_data(as_text=True))
    assert sorted(i['id'] for i in items) == sorted(wrong)
    c.post('/exam/mock-jamb/study/answer', json={'qid': wrong[0], 'selected': 'A'}, headers=H)   # put right
    assert '2 of 3 missed questions' in c.get('/exam/mock-jamb/study').get_data(as_text=True)
    mix = _items(c.get('/exam/mock-jamb/study/daily').get_data(as_text=True))
    assert any(m['id'] in wrong[1:] and m['why'] == 'review' for m in mix)   # still-wrong ones come back
    with app.app_context():
        assert snapshot == sorted((a.question_id, a.selected_option, a.is_correct)
                                  for a in MockJAMBAnswer.query.filter_by(attempt_id=att.id).all())
        assert MockJAMBResult.query.filter_by(mock_exam_id=ex_id).count() == 0
        MockJAMBAnswer.query.filter_by(attempt_id=att.id).delete()
        db.session.delete(db.session.get(MockJAMBAttempt, att.id)); db.session.delete(db.session.get(MockJAMBExam, ex_id))
        db.session.commit()


def test_target_progress_and_settings_pages(app, cleanup):
    from tests.test_study_more import _answer
    c, sids, stid = cleanup
    with app.app_context():
        db.session.get(Student, stid).jamb_target = 250
        db.session.commit()
    for sid in sids:
        _answer(app, stid, sid, 5, 1)
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Target <b>250</b>' in home and 'manifest-study.webmanifest' in home
    with app.app_context():
        assert StudyProgress.query.filter_by(student_id=stid).count() == 1     # this week's point saved
    prog = c.get('/exam/mock-jamb/study/progress').get_data(as_text=True)
    assert 'Projected JAMB score' in prog and 'Target 250' in prog and '<circle' in prog
    st = c.get('/exam/mock-jamb/study/settings').get_data(as_text=True)
    assert 'Daily reminder' in st and 'Data saver' in st and 'Add to home screen' in st
    r = c.post('/exam/mock-jamb/study/settings', json={'remind': True, 'remind_at': '07:30',
                                                       'subscription': {'endpoint': 'https://push.example/x' + str(stid),
                                                                        'keys': {'p256dh': 'k', 'auth': 'a'}}},
               headers=H).get_json()
    assert r == {'ok': True, 'remind': True, 'remind_at': '07:30', 'at': '07:30'}
    assert c.post('/exam/mock-jamb/study/settings', json={'remind_at': '25:00'}, headers=H).get_json()['remind_at'] == '07:30'


def test_daily_reminder_goes_once_and_not_after_studying(app, cleanup, monkeypatch):
    from datetime import datetime
    from utils import study_remind
    c, sids, stid = cleanup
    sent = []
    monkeypatch.setattr(study_remind, 'available', lambda app=None: True)
    monkeypatch.setattr(study_remind, 'push_students', lambda ids, title, body='', url=None, app=None, wait=False:
                        sent.append((tuple(ids), title, body)) or 1)
    with app.app_context():
        db.session.add(StudyPrefs(student_id=stid, remind=True, remind_at='18:00'))
        db.session.add(StudentPushSubscription(student_id=stid, endpoint='https://push.example/r' + str(stid),
                                               p256dh='k', auth='a'))
        db.session.commit()
        day = datetime(2031, 3, 3, 17, 59)
        study_remind.run_reminders(app, now=day)
        assert sent == []                                                     # not yet 18:00
        study_remind.run_reminders(app, now=day.replace(hour=18, minute=5))
        assert len(sent) == 1 and sent[0][0] == (stid,)
        # a Monday: the week's JAMB focus subject leads, else the plain daily title
        assert sent[0][1] == 'Your Daily mix is ready' or sent[0][1].startswith('This week: focus on')
        study_remind.run_reminders(app, now=day.replace(hour=19))
        assert len(sent) == 1                                                 # once a day
        db.session.add(StudyAnswer(student_id=stid, question_id=MockJAMBQuestion.query.filter_by(
            subject_id=sids[0]).first().id, subject_id=sids[0], selected='A', is_correct=True,
            created_at=datetime(2031, 3, 4, 9, 0)))
        db.session.commit()
        study_remind.run_reminders(app, now=datetime(2031, 3, 4, 18, 30))
        assert len(sent) == 1                                                 # studied already that day
        StudyAnswer.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_reminder_when_the_student_usually_studies(app, cleanup, monkeypatch):
    from datetime import datetime
    from utils import study_remind
    c, sids, stid = cleanup
    sent = []
    monkeypatch.setattr(study_remind, 'available', lambda app=None: True)
    monkeypatch.setattr(study_remind, 'push_students', lambda ids, title, body='', url=None, app=None, wait=False:
                        sent.append(tuple(ids)) or 1)
    study_remind._usual_cache.clear()
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sids[0]).first().id
        for d in (1, 2, 3):                       # studies around 20:10 most days
            db.session.add(StudyAnswer(student_id=stid, question_id=qid, subject_id=sids[0], selected='A',
                                       is_correct=True, created_at=datetime(2031, 5, d, 20, 10)))
        db.session.add(StudyPrefs(student_id=stid, remind=True, remind_at='auto'))
        db.session.add(StudentPushSubscription(student_id=stid, endpoint='https://push.example/a' + str(stid),
                                               p256dh='k', auth='a'))
        db.session.commit()
    monkeypatch.setattr(study_remind, 'usual_time', lambda st, days=30, now=None: '19:55')
    try:
        with app.app_context():
            study_remind.run_reminders(app, now=datetime(2031, 5, 5, 18, 30))
            assert sent == []                              # not 18:00 any more: waits for their time
            study_remind.run_reminders(app, now=datetime(2031, 5, 5, 19, 56))
            assert sent == [(stid,)]
        H = {'X-CSRFToken': 'tok'}
        r = c.post('/exam/mock-jamb/study/settings', json={'remind_at': 'auto'}, headers=H).get_json()
        assert r['remind_at'] == 'auto' and r['at'] == '19:55'
        assert 'When I usually study' in c.get('/exam/mock-jamb/study/settings').get_data(as_text=True)
    finally:
        with app.app_context():
            StudyAnswer.query.filter_by(student_id=stid).delete(); db.session.commit()
        study_remind._usual_cache.clear()


def test_english_sprint_by_part(app, cleanup):
    c, sids, stid = cleanup
    with app.app_context():
        eng = db.session.get(Subject, sids[0])
        orig = eng.name
        eng.name = 'English Language'
        clash = [s.id for s in Subject.query.filter(Subject.name == 'English Language', Subject.id != eng.id).all()]
        for sid_ in clash:
            db.session.get(Subject, sid_).name = 'English Language (x)'
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[0], question_type='objective').order_by(MockJAMBQuestion.id).all()
        for k, q in enumerate(qs):
            q.section = 'synonyms' if k < 6 else 'antonyms'
        db.session.commit()
        syn = {q.id for q in qs[:6]}
    try:
        page = c.get('/exam/mock-jamb/study/sprint').get_data(as_text=True)
        assert 'Synonyms' in page and 'Antonyms' in page
        items = _items(c.get('/exam/mock-jamb/study/sprint?section=synonyms').get_data(as_text=True))
        assert {i['id'] for i in items} == syn
        html = c.get('/exam/mock-jamb/study/sprint?section=').get_data(as_text=True)
        assert len(_items(html)) == 10 and '"mode": "sprint"' in html
        assert 'name="n" value="5"' in page and 'value="60"' in page
        assert len(_items(c.get('/exam/mock-jamb/study/sprint?section=&n=5').get_data(as_text=True))) == 5
    finally:
        with app.app_context():
            db.session.get(Subject, sids[0]).name = orig
            for sid_ in clash:
                db.session.get(Subject, sid_).name = 'English Language'
            db.session.commit()


def test_english_sprint_includes_grammar_and_every_oral_form(app, cleanup):
    """With the English syllabus imported, questions sit in basic_grammar and
    the five oral sections: the sprint offers each, an "All oral forms" choice,
    and a mixed sprint draws from all of them."""
    c, sids, stid = cleanup
    parts = ['synonyms', 'synonyms', 'basic_grammar', 'basic_grammar', 'vowels', 'consonants',
             'rhymes', 'word_stress', 'emphatic_stress', 'emphatic_stress']
    with app.app_context():
        eng = db.session.get(Subject, sids[0])
        orig = eng.name
        eng.name = 'English Language'
        clash = [s.id for s in Subject.query.filter(Subject.name == 'English Language', Subject.id != eng.id).all()]
        for sid_ in clash:
            db.session.get(Subject, sid_).name = 'English Language (x)'
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[0], question_type='objective').order_by(MockJAMBQuestion.id).all()
        for k, q in enumerate(qs):
            q.section = parts[k % len(parts)]
        db.session.commit()
        oral = {q.id for q in qs if q.section in ('vowels', 'consonants', 'rhymes', 'word_stress', 'emphatic_stress')}
        grammar = {q.id for q in qs if q.section == 'basic_grammar'}
    try:
        page = c.get('/exam/mock-jamb/study/sprint').get_data(as_text=True)
        for label in ('Basic grammar', 'Vowels', 'Consonants', 'Rhymes', 'Word stress', 'Emphatic stress', 'All oral forms'):
            assert label in page, label
        items = _items(c.get('/exam/mock-jamb/study/sprint?section=oral_all&n=60').get_data(as_text=True))
        got = {i['id'] for i in items}
        assert got == oral
        # each oral question says which kind it is (the app's "Listen" row); others say nothing
        assert {i['oral'] for i in items} == {'vowels', 'consonants', 'rhymes', 'word_stress', 'emphatic_stress'}
        assert all(not i['oral'] for i in _items(c.get('/exam/mock-jamb/study/sprint?section=basic_grammar&n=60').get_data(as_text=True)))
        got = {i['id'] for i in _items(c.get('/exam/mock-jamb/study/sprint?section=basic_grammar&n=60').get_data(as_text=True))}
        assert got == grammar
        mixed = {i['id'] for i in _items(c.get('/exam/mock-jamb/study/sprint?section=&n=60').get_data(as_text=True))}
        assert mixed == {q.id for q in qs}
    finally:
        with app.app_context():
            db.session.get(Subject, sids[0]).name = orig
            for sid_ in clash:
                db.session.get(Subject, sid_).name = 'English Language'
            db.session.commit()


def test_novel_practice_current_text_and_staff_choice(app, cleanup, auth_client):
    from models import SchoolSettings
    from tests.conftest import auth_csrf
    c, sids, stid = cleanup
    with app.app_context():
        eng = db.session.get(Subject, sids[0])
        orig = eng.name
        eng.name = 'English Language'
        clash = [s.id for s in Subject.query.filter(Subject.name == 'English Language', Subject.id != eng.id).all()]
        for sid_ in clash:
            db.session.get(Subject, sid_).name = 'English Language (x)'
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[0], question_type='objective').order_by(MockJAMBQuestion.id).all()
        for k, q in enumerate(qs):
            q.section = 'novel'
            q.topic = 'Wounds to Wings — Samuel Adekoya' if k < 7 else 'The Life Changer'
        db.session.commit()
        lekki = {q.id for q in qs[:7]}                               # (the 2027 novel's questions)
        SchoolSettings.set('study_exam_date', '2027-05-01', 'string')        # UTME 2027
        db.session.commit()
        life = {q.id for q in qs[7:]}
    try:
        home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
        assert '>Novel<' in home and 'Wounds to Wings' in home         # JAMB's text for the coming UTME
        page = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
        assert 'Wounds to Wings' in page and 'by Samuel Adekoya' in page and '>7<' in page
        assert 'value="5"' in page and 'All 7' in page and 'value="10"' not in page   # sizes up to what it has
        assert len(_items(c.get('/exam/mock-jamb/study/novel?n=5').get_data(as_text=True))) == 5
        items = _items(c.get('/exam/mock-jamb/study/novel?n=20').get_data(as_text=True))
        assert {i['id'] for i in items} == lekki                       # only the current novel
        tok = auth_csrf(auth_client)
        auth_client.post('/mock-jamb/study/settings', data={'_csrf_token': tok, 'novel': 'The Life Changer',
                                                           'exam_date': ''})
        items = _items(c.get('/exam/mock-jamb/study/novel?n=20').get_data(as_text=True))
        assert {i['id'] for i in items} == life                        # staff picked another text
        assert 'Novel to study' in auth_client.get('/mock-jamb/study').get_data(as_text=True)
    finally:
        with app.app_context():
            SchoolSettings.query.filter(SchoolSettings.key.in_(('study_novel', 'study_exam_date'))).delete(
                synchronize_session=False)
            db.session.get(Subject, sids[0]).name = orig
            for sid_ in clash:
                db.session.get(Subject, sid_).name = 'English Language'
            db.session.commit()


def test_practice_paper_reading_text_is_the_novel_students_are_studying(app):
    """The practice paper names no novel, so it uses the one on the study page
    (staff's choice): the school's own practice questions on a new novel are
    drawn even though an older novel has real JAMB past questions with a more
    recent exam year."""
    from types import SimpleNamespace
    from models import SchoolSettings
    from utils import study, study_paper
    from utils.mock_jamb_sitting import subject_items
    tag = uuid.uuid4().hex[:5]
    new, old = 'Fresh Book %s — A Writer' % tag, 'Old Book %s — B Writer' % tag
    with app.app_context():
        eng = Subject(name='English Language', is_active=False); db.session.add(eng); db.session.flush()
        qs = []
        for i in range(12):
            qs.append(MockJAMBQuestion(mock_exam_id=None, subject_id=eng.id, section='novel', exam_body='JAMB',
                                       topic=old, exam_year='2025', question_text='old %d' % i,
                                       option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A'))
            qs.append(MockJAMBQuestion(mock_exam_id=None, subject_id=eng.id, section='novel', exam_body='JAMB',
                                       source='practice', topic=new, question_text='new %d' % i,
                                       option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A'))
        db.session.add_all(qs); db.session.commit()
        before = SchoolSettings.get(study.SETTING_NOVEL, '')
        try:
            SchoolSettings.set(study.SETTING_NOVEL, new, 'string')
            exam = study_paper._stand_in_exam()
            assert exam.novel_title == new
            items, served = subject_items(exam, eng.id, SimpleNamespace(id=900000 + len(tag), paper=None))
            novel_qs = [it['q'] for it in items if it['kind'] == 'question' and it['q'].section == 'novel']
            # 10 from the reading-text section (a thin test bank tops up with more of the same book)
            assert len(novel_qs) >= 10 and {q.topic for q in novel_qs} == {new}
        finally:
            SchoolSettings.set(study.SETTING_NOVEL, before or '', 'string')
            for q in qs:
                db.session.delete(q)
            db.session.delete(eng); db.session.commit()


def test_android_students_on_the_website_get_a_gentle_app_nudge(app, cleanup, monkeypatch):
    """Signed-in students on an Android phone see the app invitation; not on a
    desktop, not while sitting a paper, and not once they use the app."""
    from datetime import timedelta
    from models import ApiToken, local_now
    import routes.mobile_app as ma
    c, sids, stid = cleanup
    with app.app_context():      # a sign-in left by an earlier test's student with this id
        ApiToken.query.filter_by(student_id=stid).delete(); db.session.commit()
    monkeypatch.setattr(ma, 'app_info', lambda *a, **k: {'has_apk': True, 'size_mb': 9.5, 'play_url': ''})
    android = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13; SM-A145F) AppleWebKit/537.36 Chrome/120 Mobile'}
    desktop = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120'}
    page = c.get('/exam/mock-jamb/study', headers=android).get_data(as_text=True)
    assert 'id="appNudge"' in page and 'href="/app"' in page and '9.5 MB' in page
    assert 'id="appNudge"' not in c.get('/exam/mock-jamb/study', headers=desktop).get_data(as_text=True)
    r = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': sids[:1]})
    sit = c.get(r.headers['Location'], headers=android).get_data(as_text=True)
    assert 'id="appNudge"' not in sit                                   # never while sitting a paper
    with app.app_context():
        t = ApiToken(kind='student', student_id=stid, token_hash=uuid.uuid4().hex * 2,
                     last_used_at=local_now() - timedelta(days=3))
        db.session.add(t); db.session.commit()
        tid = t.id
    try:
        assert 'id="appNudge"' not in c.get('/exam/mock-jamb/study', headers=android).get_data(as_text=True)
    finally:
        with app.app_context():
            db.session.delete(db.session.get(ApiToken, tid)); db.session.commit()


def test_practice_paper_keeps_cloze_options_in_order(app, monkeypatch):
    """Practice papers shuffle options, except a cloze passage's (A-D as set)."""
    from types import SimpleNamespace as NS
    import utils.study_paper as sp
    clz = NS(section='cloze', kind='cloze', body='p', title='Cloze', kind_label='Cloze', image_url='')
    comp = NS(section='comprehension', kind='comprehension', body='p', title='Read', kind_label='Read', image_url='')

    def q(i, p):
        return NS(id=i, section=p.section, passage=p, passage_id=1, question_text=f'q{i}', image_url='',
                  options=[('A', 'w'), ('B', 'x'), ('C', 'y'), ('D', 'z')])
    items = [{'kind': 'passage', 'passage': clz, 'questions': [q(i, clz) for i in range(10)]},
             {'kind': 'passage', 'passage': comp, 'questions': [q(100 + i, comp) for i in range(10)]}]
    monkeypatch.setattr(sp, 'subject_id_list', lambda paper: [1])
    monkeypatch.setattr(sp, '_items', lambda paper, sid: (items, set()))
    with app.app_context():
        groups = sp.payload(NS(id=7))[0]['groups']
    assert all([o[0] for o in x['options']] == ['A', 'B', 'C', 'D'] for x in groups[0]['questions'])
    assert any([o[0] for o in x['options']] != ['A', 'B', 'C', 'D'] for x in groups[1]['questions'])


def test_ready_made_english_notes(app, cleanup):
    """English gets seven published notes (rules + practice questions) once;
    each lists its section's past questions; a question in an oral section
    points the summary at its note; a note a teacher deletes stays deleted."""
    from models import TopicNote, SchoolSettings
    from utils import english_notes, topic_notes as tn, study
    c, sids, stid = cleanup
    with app.app_context():
        eng = db.session.get(Subject, sids[0])
        orig = eng.name
        eng.name = 'English Language'
        clash = [s.id for s in Subject.query.filter(Subject.name == 'English Language', Subject.id != eng.id).all()]
        for sid_ in clash:
            db.session.get(Subject, sid_).name = 'English Language (x)'
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[0], question_type='objective').order_by(MockJAMBQuestion.id).all()
        old = [(q.section, q.explanation) for q in qs]
        qids = [q.id for q in qs]
        qs[0].section = 'word_stress'
        qs[1].section = 'basic_grammar'; qs[1].explanation = 'The subject is singular, so it takes a singular verb: concord.'
        qs[2].section = 'basic_grammar'; qs[2].explanation = 'Tense.'
        TopicNote.query.filter_by(subject_id=eng.id).delete()
        SchoolSettings.set(english_notes.SETTING, '', 'string', '')
        db.session.commit()
        __import__('utils.ready_notes', fromlist=['x']).reset()
    try:
        page = c.get('/exam/mock-jamb/study/%d' % sids[0]).get_data(as_text=True)
        for t in english_notes.NOTES:
            assert t in page, t
        with app.app_context():
            rows = TopicNote.query.filter_by(subject_id=sids[0]).all()
            assert {r.topic for r in rows} == set(english_notes.NOTES) and all(r.status == 'published' for r in rows)
            ws = next(r for r in rows if r.topic == 'Word Stress')
            assert 'Nouns in front, verbs at the back' in ws.body and '🧠' in ws.body and '## Answers' in ws.body
            assert [f['id'] for f in tn.facts(sids[0], 'Word Stress')] == [qids[0]]
            f0 = tn.facts(sids[0], 'Word Stress')[0]          # the Past questions tab shows the options too
            assert len(f0['options']) >= 2 and 'pq-opts' in f0['html'] and f0['options'][0]['letter'] == 'A'
            assert [f['id'] for f in tn.facts(sids[0], 'Concord')] == [qids[1]]
            items = {i['id']: i for i in study.serialize([db.session.get(MockJAMBQuestion, i) for i in qids[:3]],
                                                        db.session.get(Student, stid))}
            assert items[qids[0]]['notes_topic'] == 'Word Stress' and items[qids[0]]['has_notes']
            assert items[qids[1]]['notes_topic'] == 'Concord' and items[qids[2]]['notes_topic'] == 'Basic Grammar'
            # a teacher deletes one: it is not put back
            TopicNote.query.filter_by(subject_id=sids[0], topic='Rhymes').delete(); db.session.commit()
        __import__('utils.ready_notes', fromlist=['x']).reset()
        # "Practise Word Stress" on the note page draws from the section
        prac = c.get('/exam/mock-jamb/study/%d/go?mode=practice&topic=Word%%20Stress&n=10' % sids[0]).get_data(as_text=True)
        assert [i['id'] for i in _items(prac)] == [qids[0]]
        note = c.get('/exam/mock-jamb/study/%d/notes?topic=Concord' % sids[0]).get_data(as_text=True)
        assert 'Nearest neighbour wins' in note
        assert 'Neither the teacher nor the students' in note          # the full notes are kept too
        assert 'Full notes' in note and 'Easy to remember' in note and 'data-pane="tricks"' in note
        assert '=== Easy ways' not in note
        with app.app_context():
            assert TopicNote.query.filter_by(subject_id=sids[0], topic='Rhymes').first() is None
    finally:
        with app.app_context():
            for q, (sec, ex) in zip(MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(qids)).order_by(MockJAMBQuestion.id).all(), old):
                q.section, q.explanation = sec, ex
            TopicNote.query.filter_by(subject_id=sids[0]).delete()
            db.session.get(Subject, sids[0]).name = orig
            for sid_ in clash:
                db.session.get(Subject, sid_).name = 'English Language'
            db.session.commit()
        __import__('utils.ready_notes', fromlist=['x']).reset()


def test_english_notes_upgrade_keeps_teacher_edits(app, cleanup, monkeypatch):
    from models import TopicNote, SchoolSettings
    from utils import english_notes
    c, sids, stid = cleanup
    with app.app_context():
        eng = db.session.get(Subject, sids[0])
        orig = eng.name
        eng.name = 'English Language'
        clash = [s.id for s in Subject.query.filter(Subject.name == 'English Language', Subject.id != eng.id).all()]
        for sid_ in clash:
            db.session.get(Subject, sid_).name = 'English Language (x)'
        TopicNote.query.filter_by(subject_id=eng.id).delete()
        for t in english_notes.NOTES:
            if t != 'Concord' and t not in english_notes.ADDED_IN:   # Concord: deleted by a teacher; the rest new since
                db.session.add(TopicNote(subject_id=eng.id, topic=t, status='published', source='staff',
                                         body='old text\n' if t != 'Rhymes' else 'teacher edited\n'))
        SchoolSettings.set(english_notes.SETTING, '1:%d' % eng.id, 'string', '')
        db.session.commit()
        monkeypatch.setattr(english_notes, 'OLD_BODIES', {t: (english_notes._sha('old text\n'),) for t in english_notes.NOTES})
        __import__('utils.ready_notes', fromlist=['x']).reset()
        try:
            english_notes.ensure(eng.id)
            rows = {r.topic: r for r in TopicNote.query.filter_by(subject_id=eng.id).all()}
            assert '🧠' in rows['Vowels'].body and 'Say, my boy, go now' in rows['Vowels'].body
            assert rows['Rhymes'].body == 'teacher edited\n'
            assert 'Concord' not in rows
            # notes added in a later version reach a school that installed an earlier one
            for t in english_notes.ADDED_IN:
                assert t in rows and '## Past questions, step by step' in rows[t].body, t
        finally:
            TopicNote.query.filter_by(subject_id=eng.id).delete()
            SchoolSettings.set(english_notes.SETTING, '', 'string', '')
            db.session.get(Subject, sids[0]).name = orig
            for sid_ in clash:
                db.session.get(Subject, sid_).name = 'English Language'
            db.session.commit()
            __import__('utils.ready_notes', fromlist=['x']).reset()


def test_note_tricks_split():
    from utils import topic_notes as tn
    from utils.english_notes import NOTES
    a, b = tn.split(NOTES['Concord'])
    assert 'Neither the teacher nor the students' in a and 'The S see-saw' in b and 'See-saw' not in a
    full, tricks = tn.render_parts(NOTES['Word Stress'])
    assert '<h3>' in full and 'Nouns in front' in str(tricks) and 'Easy ways' not in str(full)
    one = str(tn.render(NOTES['Vowels']))             # pages without tabs: both, under a heading
    assert tn.TRICKS_HTML in one and 'Easy ways to remember</h3>' in one
    plain = 'A teacher note\n\n- one point'
    assert tn.split(plain) == (plain, '') and tn.TRICKS_HTML not in str(tn.render(plain))
