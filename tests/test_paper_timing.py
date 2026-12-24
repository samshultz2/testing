"""Practice paper: the UTME's rules (Use of English always in and first, four
subjects in 2 hours on one clock) and the "where your time went" report."""
from models import db, StudyPaper, StudyPaperTime, MockJAMBQuestion
from tests.test_study_papers import _data, cleanup  # noqa: F401  (fixture)
from tests.test_study_more import four, H  # noqa: F401  (fixture)
from tests.test_api_v1_study_more import _tok
from tests.test_api_v1_auth import _h


def test_utme_rules():
    from utils import study_paper as sp
    assert sp.minutes_for(4) == 120 and sp.minutes_for(3) == 90 and sp.minutes_for(1) == 30
    subs = [{'id': 7, 'name': 'Physics'}, {'id': 3, 'name': 'Use of English'}, {'id': 9, 'name': 'English Language'}]
    eng = sp.english_id(subs)
    assert eng in (3, 9)
    assert sp._english_first([7, 5, 2, 8], eng)[0] == eng
    assert sp.english_id([{'id': 1, 'name': 'Literature in English'}]) is None


def test_time_per_question_report(app, cleanup):
    c, sids, stid = cleanup
    r = c.post('/exam/mock-jamb/study/paper/start', data={'_csrf_token': 'tok', 'subject_id': sids[:2]})
    d = _data(c.get(r.headers['Location']).get_data(as_text=True))
    qs = [q['id'] for s in d['paper'] for g in s['groups'] for q in g['questions']]
    with app.app_context():
        for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(qs)).all():
            q.topic = 'Slow topic' if q.subject_id == sids[0] else 'Quick topic'
        db.session.commit()
    a, b = [q for q in qs[:10]], [q for q in qs[10:]]
    times = {str(q): 90 for q in a}
    times.update({str(q): 20 for q in b})
    c.post('/exam/mock-jamb/study/paper/%d/save' % d['id'], json={'answers': {}, 'times': times}, headers=H)
    # a resend with smaller running totals never lowers a time; junk is ignored
    c.post('/exam/mock-jamb/study/paper/%d/save' % d['id'],
           json={'answers': {}, 'times': {str(a[0]): 5, '999999999': 50, str(b[0]): 'x'}}, headers=H)
    r = c.post('/exam/mock-jamb/study/paper/%d/submit' % d['id'], json={'answers': {str(q): 'A' for q in a}}, headers=H).get_json()
    page = c.get(r['url']).get_data(as_text=True)
    assert 'Where your time went' in page and 'Slow topic' in page and 'Quick topic' not in page.split('Topics that slowed')[1].split('</ul>')[0]
    with app.app_context():
        from utils import study_paper as sp
        p = db.session.get(StudyPaper, d['id'])
        t = sp.timing(p)
        assert t['average'] == 55 and t['pace'] == 40
        assert [(x['name'], x['average']) for x in t['subjects']][0][1] == 90
        assert t['slow_topics'][0]['topic'] == 'Slow topic' and t['slow_topics'][0]['right'] == 10
        assert len(t['slow_questions']) == 5 and t['slow_questions'][0]['seconds'] == 90
        assert 999999999 not in sp.times_of(p)
    # the app gets it too
    tok = _tok(app, app.test_client(), stid)
    j = app.test_client().get('/api/v1/study/papers/%d' % d['id'], headers=_h(tok)).get_json()
    assert j['timing']['average'] == 55
    with app.app_context():
        StudyPaperTime.query.filter_by(paper_id=d['id']).delete(); db.session.commit()
