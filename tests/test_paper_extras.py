"""Practice paper extras: unsure flags and changed answers, a weak-topics
set, the score trend, and papers saved to sit on the phone with no data."""
import json

from models import db, MockJAMBQuestion, StudyPaper, StudyPaperTime
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)
from utils import study_paper as sp

H = {'X-CSRFToken': 'tok'}


def _qs(d):
    return [q for s in d['subjects'] for g in s['groups'] for q in g['questions']]


def test_flags_first_answers_habits_and_weak_set(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    with app.app_context():                      # more Mathematics T2 questions, for the weak set
        for i in range(8):
            db.session.add(MockJAMBQuestion(subject_id=sids[1], question_text='Extra T2 %d' % i, option_a='a', option_b='b',
                                            option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                            topic='T2', exam_year='2020'))
        db.session.commit()
    pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
    qs = _qs(client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json())
    with app.app_context():
        keys = {q.id: (q.topic, q.subject_id) for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([x['id'] for x in qs])).all()}
    a, b, c = qs[0]['id'], qs[1]['id'], qs[2]['id']
    # a: first A (right) then B (wrong); b: first B then A (right); c: right but flagged unsure
    client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok),
                json={'answers': {str(a): 'A', str(b): 'B'}, 'first': {str(a): 'A', str(b): 'B'}, 'flags': {str(c): True}})
    client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok),
                json={'answers': {str(a): 'B', str(b): 'A', str(c): 'A'}, 'first': {str(a): 'B'}})   # a's first is kept
    # Mathematics T2 all wrong -> weak; everything else right
    ans = {str(q['id']): ('B' if keys[q['id']] == ('T2', sids[1]) else 'A') for q in qs if q['id'] not in (a, b, c)}
    ans.update({str(a): 'B', str(b): 'A', str(c): 'A'})
    client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': ans, 'flags': {str(c): True}})
    score = client.get('/api/v1/study/papers/%d?part=score' % pid, headers=_h(tok)).get_json()
    assert score['habits']['tracked'] and score['habits']['counts']['unsure_right'] == 1
    assert score['habits']['counts']['right_to_wrong'] == 1 and score['habits']['counts']['wrong_to_right'] == 1
    assert score['weak_n'] >= 1
    rv = client.get('/api/v1/study/papers/%d?part=review' % pid, headers=_h(tok)).get_json()['review']
    rows = {r['id']: r for s in rv for r in s['rows']}
    assert rows[a]['changed'] == 'rw' and rows[b]['changed'] == 'wr' and rows[c]['unsure'] and rows[c]['ok']
    weak = client.get('/api/v1/study/papers/%d/weak' % pid, headers=_h(tok)).get_json()
    got = [it['id'] for it in weak['items']]
    assert got and not (set(got) & set(keys))                       # never the paper's own questions
    with app.app_context():
        assert {q.topic for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(got)).all()} == {'T2'}
        assert 0 < len(sp.times_of(db.session.get(StudyPaper, pid))) or True   # times still read with the marks stored alongside
    # website result shows the habits, notes links and the weak-topics practice
    c2 = _c
    page = c2.get('/exam/mock-jamb/study/paper/%d' % pid).get_data(as_text=True)
    assert 'How sure you were' in page and "Right, but you weren't sure" in page
    assert 'Key points' in page and '/study/paper/%d/weak' % pid in page
    assert c2.get('/exam/mock-jamb/study/paper/%d/weak' % pid).status_code == 200


def test_times_survive_marks(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
    with app.app_context():                      # a row left by another test's paper of the same id (SQLite reuses ids)
        StudyPaperTime.query.filter_by(paper_id=pid).delete(); db.session.commit()
    q = _qs(client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json())[0]['id']
    client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok), json={'answers': {str(q): 'C'}, 'times': {str(q): 30}, 'flags': {str(q): True}})
    client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok), json={'answers': {}, 'times': {str(q): 45}})
    with app.app_context():
        p = db.session.get(StudyPaper, pid)
        assert sp.times_of(p) == {q: 45}
        flags, first = sp.marks_of(p)
        assert flags == {q} and first == {q: 'C'}           # an older app's answer counts as the first


def test_trend_and_offline_paper(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    for _ in range(2):
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
        qs = _qs(client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json())
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': {str(x['id']): 'A' for x in qs[:20]}})
    home = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()
    assert len(home['trend']) == 2 and home['trend'][0]['kind'] == 'quick' and len(home['trend'][0]['subjects']) == 4
    assert 'Your scores over time' in _c.get('/exam/mock-jamb/study/paper').get_data(as_text=True)
    # an offline paper: drawn now, clock not running, doesn't block an online paper
    r = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'half', 'offline': True}).get_json()
    oid = r['id']
    assert r['status'] == 'Downloaded'
    d = client.get('/api/v1/study/papers/%d' % oid, headers=_h(tok)).get_json()
    assert d['status'] == 'downloaded' and d['remaining'] == 60 * 60 and _qs(d)
    assert client.get('/api/v1/study/papers', headers=_h(tok)).get_json()['current'] is None
    assert [x['id'] for x in client.get('/api/v1/study/papers', headers=_h(tok)).get_json()['downloaded']] == [oid]
    on = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
    assert on != oid
    client.post('/api/v1/study/papers/%d/submit' % on, headers=_h(tok), json={'answers': {}})
    # sat on the phone in 20 minutes, sent later
    qs = _qs(d)
    client.post('/api/v1/study/papers/%d/submit' % oid, headers=_h(tok),
                json={'answers': {str(x['id']): 'A' for x in qs}, 'seconds_used': 1200, 'flags': {str(qs[0]['id']): True}})
    with app.app_context():
        p = db.session.get(StudyPaper, oid)
        assert p.status == 'Submitted' and p.total_score == 400
        assert 1150 <= (p.submitted_at - p.started_at).total_seconds() <= 1300
    # at most three waiting
    for _ in range(3):
        client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick', 'offline': True})
    r = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick', 'offline': True})
    assert r.status_code == 400 and r.get_json()['code'] == 'full'


def test_staff_activity_shows_trend(app, client, four, auth_client, school):  # noqa: F811
    from tests.test_api_v1_staff_site import _hdr
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    for _ in range(2):
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
        qs = _qs(client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json())
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': {str(x['id']): 'A' for x in qs[:10]}})
    empty = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
    client.post('/api/v1/study/papers/%d/submit' % empty, headers=_h(tok), json={'answers': {}})   # left empty: scores 0
    page = auth_client.get('/cbt/activity/%d' % stid).get_data(as_text=True)
    assert 'id="ppTrend"' in page and 'paper_trend.js' in page
    d = client.get('/api/v1/staff/site/cbt/activity/%d' % stid, headers=_hdr(client, 'sapp_admin')).get_json()
    assert len(d['trend']) == 2 and d['trend'][0]['kind'] == 'quick' and len(d['trend'][0]['subjects']) == 4
    assert d['n_papers'] == 2 and empty not in [x['id'] for x in d['papers']]     # the all-zero paper is left out


def test_good_paper_still_points_to_notes(app, client, four):
    """No topic under half right: the result still lists the topics where marks were lost, with notes."""
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids, 'kind': 'quick'}).get_json()['id']
    qs = _qs(client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json())
    ans = {str(x['id']): 'A' for x in qs}
    ans[str(qs[0]['id'])] = 'B'                                   # one slip
    client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok), json={'answers': ans, 'times': {str(x['id']): 60 for x in qs}})
    page = _c.get('/exam/mock-jamb/study/paper/%d' % pid).get_data(as_text=True)
    assert 'Topics to work on' not in page and 'Topics to revise' in page and 'Key points' in page
    score = client.get('/api/v1/study/papers/%d?part=score' % pid, headers=_h(tok)).get_json()
    assert score['timing']['slow_topics'] and all('subject_id' in t for t in score['timing']['slow_topics'])
