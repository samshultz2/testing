"""Mobile app API: the rest of the study area (papers, novel, notes, plan,
leaderboard, study work, sprint, repeats, offline packs, question tools)."""
import datetime

from models import (db, JambNovel, JambNovelChapter, MockJAMBQuestion, QuestionReport, SchoolSettings,
                    StudyAnswer, StudyAssignment, StudyNote, StudyPaper, Student, TopicNote)
from tests.test_api_v1_auth import _h
from tests.test_novel_library import novel  # noqa: F401  (fixture)
from tests.test_study_more import four  # noqa: F401  (fixture)


def _tok(app, client, stid):
    with app.app_context():
        st = db.session.get(Student, stid)
        st.set_portal_password('pass123')
        st.is_active = True
        db.session.commit()
        sid = st.student_id
    r = client.post('/api/v1/auth/login', json={'student_id': sid, 'password': 'pass123'})
    assert r.status_code == 200, r.get_data(as_text=True)
    return r.get_json()['token']


def test_home_extras_and_question_tools(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    home = client.get('/api/v1/study', headers=_h(tok)).get_json()
    for k in ('report_reasons', 'fix', 'paper_open', 'past_papers', 'sprint', 'novel', 'work', 'leaderboard'):
        assert k in home, k
    assert home['leaderboard'] is None          # off by default
    info = client.get('/api/v1/study/subjects/%d' % sids[1], headers=_h(tok)).get_json()
    assert {'bookmarks', 'noted', 'repeats'} <= set(info)
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first().id
    r = client.post('/api/v1/study/note', headers=_h(tok), json={'qid': qid, 'text': ' remember SOH CAH '})
    assert r.get_json()['note'] == 'remember SOH CAH'
    item = client.get('/api/v1/study/subjects/%d/questions?n=10' % sids[1], headers=_h(tok)).get_json()['items']
    assert any(x['note'] == 'remember SOH CAH' for x in item if x['id'] == qid)
    assert client.post('/api/v1/study/note', headers=_h(tok), json={'qid': qid, 'text': ''}).get_json()['note'] == ''
    with app.app_context():
        assert StudyNote.query.filter_by(student_id=stid).count() == 0
    assert client.post('/api/v1/study/report', headers=_h(tok), json={'qid': qid, 'reason': 'nope'}).status_code == 400
    r = client.post('/api/v1/study/report', headers=_h(tok), json={'qid': qid, 'reason': 'typo', 'note': 'spelling'})
    assert r.get_json()['ok'] is True
    with app.app_context():
        assert QuestionReport.query.filter_by(question_id=qid, reason='typo').count() == 1
    r = client.post('/api/v1/study/explain', headers=_h(tok), json={'qid': qid})
    assert r.status_code == 409 and r.get_json()['code'] == 'off'          # no saved explanation, AI off


def test_leaderboard_work_and_sprint(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    assert client.get('/api/v1/study/leaderboard', headers=_h(tok)).status_code == 404
    with app.app_context():
        SchoolSettings.set('study_leaderboard', True, 'bool')
        from utils import study_work
        cid, aid = study_work.placement(db.session.get(Student, stid))
        a = study_work.create_work('Algebra drill', sids[1], cid, n=5,
                                   due=datetime.date.today() + datetime.timedelta(days=3))
        db.session.commit()
        wid = a.id
    client.post('/api/v1/study/answer', headers=_h(tok), json={'qid': _any_q(app, sids[1]), 'selected': 'A', 'correct': True})
    b = client.get('/api/v1/study/leaderboard', headers=_h(tok)).get_json()
    assert b['me']['points'] >= 1 and b['me']['name'].startswith('Sola')
    work = client.get('/api/v1/study/work', headers=_h(tok)).get_json()['work']
    assert [w['id'] for w in work] == [wid] and work[0]['done'] is False and work[0]['days_left'] == 3
    qs = client.get('/api/v1/study/work/%d' % wid, headers=_h(tok)).get_json()
    assert qs['title'] == 'Algebra drill' and len(qs['items']) == 5
    r = client.post('/api/v1/study/work/%d/done' % wid, headers=_h(tok), json={'correct': 4}).get_json()
    assert r == {'ok': True, 'best': 4, 'total': 5}
    assert client.get('/api/v1/study/work', headers=_h(tok)).get_json()['work'][0]['done'] is True
    sprint = client.get('/api/v1/study/sprint', headers=_h(tok))
    assert sprint.status_code in (200, 404)      # the bank's English has no sprint sections tagged here


def _any_q(app, subject_id):
    with app.app_context():
        return MockJAMBQuestion.query.filter_by(subject_id=subject_id).first().id


def test_practice_paper_round_trip(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    try:
        home = client.get('/api/v1/study/papers', headers=_h(tok)).get_json()
        assert home['current'] is None and home['max_subjects'] == 4
        assert client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': []}).status_code == 400
        pid = client.post('/api/v1/study/papers', headers=_h(tok), json={'subject_ids': sids[:2]}).get_json()['id']
        p = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok))
        d = p.get_json()
        assert d['status'] == 'in_progress' and d['remaining'] > 59 * 60
        assert '"correct' not in p.get_data(as_text=True)                   # no answer key
        qs = [q for s in d['subjects'] for grp in s['groups'] for q in grp['questions']]
        assert len(qs) == 20
        first = {str(q['id']): 'A' for q in qs[:10]}
        assert client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok),
                           json={'answers': first}).get_json()['saved'] == 10
        again = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert again['answers'] == first
        client.post('/api/v1/study/papers/%d/submit' % pid, headers=_h(tok),
                    json={'answers': {str(q['id']): 'B' for q in qs[10:15]}})
        res = client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok)).get_json()
        assert res['status'] == 'submitted' and res['total'] == 100 and res['out_of'] == 200
        assert res['wrong'] == 10 and len(res['review']) == 2
        assert client.post('/api/v1/study/papers/%d/answers' % pid, headers=_h(tok),
                           json={'answers': {}}).status_code == 409
        mist = client.get('/api/v1/study/papers/%d/mistakes' % pid, headers=_h(tok)).get_json()
        assert len(mist['items']) == 10
        # someone else's paper is not found
        with app.app_context():
            other = Student(student_id='OT' + str(stid), first_name='O', surname='T', gender='Male')
            other.set_portal_password('pass123'); db.session.add(other); db.session.commit()
            oid = other.id
        tok2 = _tok(app, client, oid)
        assert client.get('/api/v1/study/papers/%d' % pid, headers=_h(tok2)).status_code == 404
    finally:
        with app.app_context():
            StudyPaper.query.filter_by(student_id=stid).delete()
            Student.query.filter_by(student_id='OT' + str(stid)).delete()
            db.session.commit()


def test_offline_pack_and_sync(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    pack = client.get('/api/v1/study/subjects/%d/pack?n=10' % sids[2], headers=_h(tok)).get_json()
    assert pack['subject_id'] == sids[2] and len(pack['items']) == 10
    assert all(x['correct'] == 'A' for x in pack['items'])                 # marked on the phone
    when = (datetime.datetime.now() - datetime.timedelta(days=2)).replace(microsecond=0)
    rows = [{'qid': x['id'], 'selected': 'A', 'at': when.isoformat()} for x in pack['items'][:3]]
    rows.append({'qid': 999999999, 'selected': 'A'})
    r = client.post('/api/v1/study/sync', headers=_h(tok), json={'answers': rows}).get_json()
    assert r['saved'] == 3
    with app.app_context():
        got = StudyAnswer.query.filter_by(student_id=stid, mode='offline').all()
        assert len(got) == 3 and all(a.created_at == when for a in got)


def test_plan_notes_and_repeats(app, client, four):
    _c, sids, stid = four
    tok = _tok(app, client, stid)
    plan = client.get('/api/v1/study/plan', headers=_h(tok))
    assert plan.status_code == 200, plan.get_data(as_text=True)
    p = plan.get_json()
    assert len(p['days']) == 7 and 'blocks' in p['days'][0]
    assert client.post('/api/v1/study/plan/rebuild', headers=_h(tok)).status_code == 200
    with app.app_context():
        TopicNote.query.filter_by(subject_id=sids[1]).delete()  # e.g. ready-made notes an earlier test installed
        db.session.add(TopicNote(subject_id=sids[1], topic='T1', body='## Key idea\n- **one** thing', status='published'))
        db.session.commit()
    try:
        n = client.get('/api/v1/study/subjects/%d/notes?topic=T1' % sids[1], headers=_h(tok)).get_json()
        assert '<h3>Key idea</h3>' in n['lesson'] and '<b>one</b>' in n['lesson'] and n['total'] == 6
        assert n['facts'] and n['facts'][0]['letter'] == 'A'
        info = client.get('/api/v1/study/subjects/%d' % sids[1], headers=_h(tok)).get_json()
        assert info['noted'] == ['T1']
        # each question carries its subject and whether its topic has notes (the
        # summary's "Study the notes" button)
        qs = client.get('/api/v1/study/subjects/%d/questions?topic=T1&mode=practice' % sids[1], headers=_h(tok)).get_json()
        assert qs['items'] and all(i['subject_id'] == sids[1] and i['has_notes'] for i in qs['items'])
        rep = client.get('/api/v1/study/subjects/%d/repeats' % sids[1], headers=_h(tok)).get_json()
        assert rep['groups'] == [] and rep['total'] == 0
    finally:
        with app.app_context():
            TopicNote.query.filter_by(subject_id=sids[1]).delete()
            db.session.commit()


def test_novel_home_chapters_and_questions(app, client, novel):
    with app.app_context():
        row = JambNovel.query.filter_by(key=novel['key']).first()
        if row is None:
            from utils import novels
            row = novels.get(novel['full'], create=True)
        db.session.add(JambNovelChapter(novel_id=row.id, number=1, title='The Arrival', body='Tola came\nhome late.',
                                        words=4, published=True))
        db.session.add(JambNovelChapter(novel_id=row.id, number=2, title='Secret', body='Hidden.', published=False))
        db.session.commit()
    r = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'})
    tok = r.get_json()['token']
    home = client.get('/api/v1/study/novel', headers=_h(tok)).get_json()
    assert home['short'] == novel['title'] and [c['number'] for c in home['chapters']] == [1]
    # its one question waits until the student has read the novel's chapters
    assert home['progress']['questions'] == 0 and home['progress']['locked'] == 1 and home['pdf'] is False
    import time
    client.post('/api/v1/study/novel/reading', headers=_h(tok),
                json={'chapters': {'1': {'para': 1, 'pct': 1, 'at': int(time.time() * 1000)}}})
    home = client.get('/api/v1/study/novel', headers=_h(tok)).get_json()
    assert home['progress']['questions'] == 1 and home['progress']['locked'] == 0
    ch = client.get('/api/v1/study/novel/chapters/1', headers=_h(tok)).get_json()
    assert '<p>Tola came' in ch['html'] and ch['next'] is None and ch['chapter_title'] == 'The Arrival'
    assert client.get('/api/v1/study/novel/chapters/2', headers=_h(tok)).status_code == 404
    qs = client.get('/api/v1/study/novel/questions?n=5', headers=_h(tok)).get_json()
    assert [x['id'] for x in qs['items']] == [novel['real']]
    # Older apps (no shuffle=1) keep A-D; the new app gets options in a new order.
    assert [o[0] for o in qs['items'][0]['options']] == ['A', 'B', 'C', 'D']
    orders = set()
    for _ in range(12):
        it = client.get('/api/v1/study/novel/questions?n=5&shuffle=1', headers=_h(tok)).get_json()['items'][0]
        assert it['correct'] == 'A' and {o[0]: o[1] for o in it['options']} == {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'}
        orders.add(tuple(o[0] for o in it['options']))
    assert len(orders) > 1
    assert client.get('/api/v1/study/novel/pdf', headers=_h(tok)).status_code == 404


def test_app_plan_reads_the_note_first(app, client):
    """The app's plan block says to read the note first; opening the note in
    the app ticks it, and the block then goes to the questions."""
    import uuid
    from tests.test_study_coach import _today_block
    from models import Subject, StudyPlan
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='AN' + uuid.uuid4().hex[:6], first_name='Obi', surname='Note', gender='Male',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        for i in range(6):
            db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='Wave Q%d?' % i, option_a='a',
                                            option_b='b', option_c='c', option_d='d', correct_option='A',
                                            marks=1, topic='Waves', exam_body='JAMB'))
        db.session.add(TopicNote(subject_id=s.id, topic='Waves', status='published', source='staff',
                                 body='## Waves\n- **Frequency** is cycles per second.'))
        db.session.commit()
        sid, stid = s.id, st.id
    try:
        tok = _tok(app, client, stid)
        _today_block(app, stid, sid, 'Waves')
        b = client.get('/api/v1/study', headers=_h(tok)).get_json()['plan_today'][0]
        assert b['read_first'] and b['note'] and not b['note_read']
        r = client.get('/api/v1/study/subjects/%d/notes?topic=Waves' % sid, headers=_h(tok)).get_json()
        assert 'Frequency' in r['lesson']
        assert '⚡' in r['shortcuts']             # Physics: competition shortcuts in their own tab
        b = client.get('/api/v1/study', headers=_h(tok)).get_json()['plan_today'][0]
        assert b['note_read'] and not b['read_first']
        # practising the topic: the lesson comes with the questions, to open again
        qs = client.get('/api/v1/study/subjects/%d/questions?mode=practice&n=5&topic=Waves' % sid,
                        headers=_h(tok)).get_json()
        assert 'Frequency' in qs['lesson'] and qs['lesson_topic'] == 'Waves'
        quiz = client.get('/api/v1/study/subjects/%d/questions?mode=quiz&n=5&topic=Waves' % sid,
                          headers=_h(tok)).get_json()
        assert quiz['lesson'] == ''
    finally:
        with app.app_context():
            StudyPlan.query.filter_by(student_id=stid).delete()
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
            db.session.commit()


def test_student_sees_the_questions_they_reported(app, client, four):
    """Fixed questions open in full with the right answer and the explanation
    (website and app); open ones show as being checked; opening the list
    clears the "fixed" note but the list stays reachable; the fixed ones can
    be answered as a practice set."""
    from utils import study_work
    c, sids, stid = four
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).order_by(MockJAMBQuestion.id).limit(3).all()
        fixed, still, ok = qs
        fixed.question_text, fixed.correct_option, fixed.explanation = 'Corrected: 2 + 2 = ?', 'C', 'Two and two make four.'
        for q, reason in ((fixed, 'wrong_answer'), (still, 'typo'), (ok, 'wrong_answer')):
            db.session.add(QuestionReport(question_id=q.id, student_id=stid, reason=reason, note='hmm' if q is fixed else None, status='open'))
        db.session.commit()
        study_work.resolve_reports(fixed.id, 'fixed', tell=False)
        study_work.resolve_reports(ok.id, 'dismissed', tell=False)
        db.session.commit()
        fid, sid_, oid = fixed.id, still.id, ok.id
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert '1 question you reported was fixed' in home and '/exam/mock-jamb/study/reports' in home
    page = c.get('/exam/mock-jamb/study/reports').get_data(as_text=True)
    assert 'Corrected: 2 + 2 = ?' in page and 'Two and two make four.' in page and 'class="ok"' in page
    assert 'Being checked' in page and 'Checked: no change needed' in page and 'Your note: “hmm”' in page
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'you reported was fixed' not in home and 'Questions you reported' in home   # still reachable
    # the app
    h = {'Authorization': 'Bearer ' + _tok(app, client, stid)}
    d = client.get('/api/v1/study/reports', headers=h).get_json()
    by = {x['question_id']: x for x in d['items']}
    assert d['fixed'] == 1 and [x['status'] for x in d['items']] == ['fixed', 'open', 'dismissed']
    f = by[fid]['q']
    assert f['correct'] == 'C' and 'Two and two' in f['explain'] and [o[0] for o in f['options']] == ['A', 'B', 'C', 'D']
    assert 'options' not in by[sid_]['q'] and by[oid]['q']['correct'] == 'A'
    p = client.get('/api/v1/study/reports/practice', headers=h).get_json()
    assert [x['id'] for x in p['items']] == [fid]
