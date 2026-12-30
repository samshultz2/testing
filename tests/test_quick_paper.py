"""The 35-minute practice paper: four subjects, Use of English 20 and 12 from
each of the others, out of 400, from studied topics, never-seen questions first.
The full 2-hour paper is unchanged."""
import uuid
import random
from datetime import timedelta

from models import db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyPaper, local_now
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from utils import study_paper as sp


def test_draw_prefers_unseen_from_studied_topics_then_old_misses(app):
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='QP' + uuid.uuid4().hex[:6], first_name='Quick', surname='Paper', gender='Male',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        qs = {}
        for topic, n in (('T1', 12), ('T2', 12), ('T3', 6)):
            for i in range(n):
                q = MockJAMBQuestion(subject_id=s.id, question_text='%s %d' % (topic, i), option_a='a', option_b='b',
                                     option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                     topic=topic)
                db.session.add(q); db.session.flush()
                qs.setdefault(topic, []).append(q.id)
        now = local_now()
        # T1 studied (6 answers): first 4 right long ago... 2 wrong; T2 only 3 answers (not studied)
        for k, qid in enumerate(qs['T1'][:6]):
            db.session.add(StudyAnswer(student_id=st.id, question_id=qid, subject_id=s.id, selected='A' if k < 4 else 'B',
                                       is_correct=k < 4, mode='practice', created_at=now - timedelta(days=10 - k)))
        for qid in qs['T2'][:3]:
            db.session.add(StudyAnswer(student_id=st.id, question_id=qid, subject_id=s.id, selected='A',
                                       is_correct=True, mode='practice', created_at=now - timedelta(days=1)))
        db.session.commit()
        ids = lambda n: {it['q'].id for it in sp._quick_draw(st, s.id, n, random.Random(1))}
        unseen_t1 = set(qs['T1'][6:])
        assert ids(6) == unseen_t1                                  # fresh first, only from studied topics
        assert ids(8) == unseen_t1 | set(qs['T1'][4:6])             # then the ones they got wrong
        got = ids(20)
        assert set(qs['T1']) <= got                                  # all of the studied topic
        assert not (got & set(qs['T2'][:3]))                        # seen questions elsewhere stay out
        assert len(got) == 20


def test_quick_paper_round_trip_and_full_paper_unchanged(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    try:
        home = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()
        assert home['quick'] == {'minutes': 35, 'english': 20, 'other': 12}
        assert client.post('/api/v1/study/papers', headers=_h(tok),
                           json={'subject_ids': sids[:2], 'quick': True}).status_code == 400   # needs all four
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'quick': True}).get_json()['id']
        d = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert 34 * 60 < d['remaining'] <= 35 * 60
        assert [s['count'] for s in d['subjects']] == [10, 10, 10, 10]    # each subject's whole small bank (< 12)
        qs = [q for s in d['subjects'] for g in s['groups'] for q in g['questions']]
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok),
                    json={'answers': {str(q['id']): 'A' for q in qs}})
        done = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert done['total'] == 400 and done['out_of'] == 400
        past = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()['past']
        assert past[0]['quick'] is True
        # the normal paper: still the full blueprint and 2 hours
        pid2 = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids}).get_json()['id']
        with app.app_context():
            p = db.session.get(StudyPaper, pid2)
            assert p.duration_minutes == 120 and not sp.is_quick(p)
    finally:
        with app.app_context():
            StudyPaper.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_english_gets_twenty(app):
    assert sp.quick_count(7, 7) == 20 and sp.quick_count(8, 7) == 12


def test_english_is_drawn_the_jamb_way_but_smaller(app):
    from models import MockJAMBPassage
    with app.app_context():
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        st = Student(student_id='QE' + uuid.uuid4().hex[:6], first_name='Quick', surname='English', gender='Female')
        db.session.add(st); db.session.flush()
        made_q, made_p = [], []

        def q(section, i, pid=None):
            x = MockJAMBQuestion(subject_id=eng.id, question_text='%s %d' % (section, i), option_a='a', option_b='b',
                                 option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                 section=section, topic=section, passage_id=pid)
            db.session.add(x); db.session.flush(); made_q.append(x.id)
            return x.id
        pids = {}
        for sec, n in (('comprehension', 5), ('cloze', 10)):
            p = MockJAMBPassage(subject_id=eng.id, section=sec, kind=sec, title=sec, body='Passage')
            db.session.add(p); db.session.flush(); made_p.append(p.id); pids[sec] = p.id
            for i in range(n):
                q(sec, i, p.id)
        for sec in ('sentence_interpretation', 'antonyms', 'synonyms', 'lexis_structure', 'oral'):
            for i in range(6):
                q(sec, i)
        db.session.commit()
        try:
            items = sp._quick_english(st, eng.id, 20, random.Random(3))
            count = lambda it: len(it['questions']) if it['kind'] == 'passage' else 1
            assert sum(count(it) for it in items) == 20
            got = {}
            for it in items:
                sec = it['passage'].section if it['kind'] == 'passage' else it['q'].section
                got[sec] = got.get(sec, 0) + count(it)
            # JAMB's 5/10/5/5/5/10/10 scaled to a third; no novel questions here, so
            # its 3 places are filled from the other stand-alone sections
            assert got['comprehension'] == 2 and got['cloze'] == 3
            assert all(got[s] >= 2 for s in ('sentence_interpretation', 'antonyms', 'synonyms'))
            assert got['lexis_structure'] >= 3 and got['oral'] >= 3
            cloze = next(it for it in items if it['kind'] == 'passage' and it['passage'].section == 'cloze')
            assert [x.id for x in cloze['questions']] == sorted(made_q)[5:8]       # the first three blanks
            order = [it['passage'].section if it['kind'] == 'passage' else it['q'].section for it in items][:2]
            assert order == ['comprehension', 'cloze']                             # JAMB's order
        finally:
            MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(made_q)).delete(synchronize_session=False)
            MockJAMBPassage.query.filter(MockJAMBPassage.id.in_(made_p)).delete(synchronize_session=False)
            db.session.delete(st)
            db.session.commit()


def test_one_hour_paper(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    try:
        home = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()
        assert [(k['kind'], k['minutes'], k['questions']) for k in home['short']] == [('quick', 35, 56), ('half', 60, 90)]
        assert client.post('/api/v1/study/papers', headers=_h(tok),
                           json={'subject_ids': sids, 'kind': 'nope'}).status_code == 400
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'half'}).get_json()['id']
        d = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert 59 * 60 < d['remaining'] <= 60 * 60
        with app.app_context():
            p = db.session.get(StudyPaper, pid)
            assert sp.kind_of(p) == 'half' and sp.short_minutes(p) == 60
    finally:
        with app.app_context():
            StudyPaper.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_half_paper_english_split():
    from utils.syllabus_sections import bundled_blueprint
    from utils.jamb_blueprint import JAMB_BLUEPRINT
    for bp in (JAMB_BLUEPRINT['english language']['sections'], bundled_blueprint('English Language')):
        for seed in range(5):
            got = sp._scaled(bp, 30, random.Random(seed))
            assert sum(got.values()) == 30 and got['cloze'] == 5
            assert got.get('novel', got.get('reading_text')) == 5
            assert got.get('lexis_structure', got.get('basic_grammar')) == 5
            if 'vowels' in got:              # every oral form once
                assert [got[k] for k in ('vowels', 'consonants', 'rhymes', 'word_stress', 'emphatic_stress')] == [1] * 5
    assert sp.quick_count(7, 7, 'half') == 30 and sp.quick_count(8, 7, 'half') == 20


def test_website_offers_both_shorter_papers(app, four):
    c, sids, stid = four
    try:
        home = c.get('/exam/mock-jamb/study/paper').get_data(as_text=True)
        assert '35-minute paper' in home and '1-hour paper' in home and 'Start full UTME paper' in home
        r = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': sids, 'kind': 'half'})
        assert r.status_code in (302, 303) and '/study/paper/' in r.headers['Location']
        with app.app_context():
            p = StudyPaper.query.filter_by(student_id=stid).first()
            assert p.duration_minutes == 60 and sp.kind_of(p) == 'half'
    finally:
        with app.app_context():
            StudyPaper.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_scores_kept_with_topics_history_and_staff_page(app, client, four, auth_client):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    try:
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
        d = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert d['look']['name'] == '35-minute paper' and d['look']['color'] == sp.LOOK['quick']['color']
        qs = [q for s in d['subjects'] for g in s['groups'] for q in g['questions']]
        ans = {str(q['id']): 'B' for q in qs[:3]}
        ans[str(qs[0]['id'])] = 'A'                               # one right, so it isn't an all-zero paper
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': ans})
        done = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert done['look']['kind'] == 'quick'
        t1 = done['subjects'][0]['topics']
        assert {t['topic'] for t in t1} == {'T1', 'T2'} and all(t['pct'] < 50 for t in t1)
        assert done['review'] and any(not r['ok'] for r in done['review'][0]['rows'])      # errors kept for review
        with app.app_context():                                   # topic scores saved with the paper
            import json as _j
            p = db.session.get(StudyPaper, pid)
            assert 'topics' in _j.loads(p.scores)[0]
        for i in range(12):                                       # history keeps every paper, not just 10
            with app.app_context():
                db.session.add(StudyPaper(student_id=stid, subject_ids=str(sids[0]), status='Submitted',
                                          total_score=50, scores='[]', submitted_at=local_now() - timedelta(days=i + 1)))
                db.session.commit()
        home = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()
        assert len(home['past']) == 13 and home['past'][0]['look']['kind'] == 'quick'
        page = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
        assert 'Practice papers' in page and '35-minute paper' in page and ('weak: T1' in page or 'weak: T2' in page)
    finally:
        with app.app_context():
            StudyPaper.query.filter_by(student_id=stid).delete()
            db.session.commit()


def test_result_comes_in_two_parts_score_first(app, client, four):
    """The app asks for the score first (small) and the answers separately,
    so the score shows at once; with no part both come, as before."""
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    with app.app_context():
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
        assert client.get('/api/v1/study/papers/%d?part=score' % pid, headers=_h(tok)).get_json() == {'status': 'in_progress', 'id': pid}
        d = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        qs = [q for s in d['subjects'] for g in s['groups'] for q in g['questions']]
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': {str(q['id']): 'A' for q in qs[:5]}})
        full = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        score = client.get('/api/v1/study/papers/%d?part=score' % pid, headers=_h(tok)).get_json()
        rv = client.get('/api/v1/study/papers/%d?part=review' % pid, headers=_h(tok)).get_json()
    assert 'review' not in score and 'subjects' not in rv
    assert score['total'] == full['total'] and score['subjects'] == full['subjects'] and score['look'] == full['look']
    assert score['wrong'] == full['wrong']                      # counted from the scores, no question lookup
    assert rv['review'] == full['review']
    assert [s['name'] for s in rv['review']] == [s['name'] for s in score['subjects']]   # same order: the app maps one to the other
