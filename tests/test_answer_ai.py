"""AI answer check on the Mock JAMB bank: it solves questions blind, files a
"wrong answer" report (never changes the key) when it disagrees, writes
solutions only where it agrees and never over a staff one unless asked,
walks "all matching" in batches, skips novel/theory questions, and
remembers a dismissed dispute."""
import uuid

from tests.test_mock_figures import _admin, _csrf, _q


def _fake(monkeypatch, answers, seen=None):
    from utils import answer_ai as ai
    monkeypatch.setattr(ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))

    def ask(rows, subject, body, solutions, cfg, effort='medium', timeout=80):
        if seen is not None:
            seen.extend(r.id for r in rows)
        return {r.id: answers(r, solutions) for r in rows}
    monkeypatch.setattr(ai, 'ask', ask)


def _seed(app, n=3, **kw):
    from models import db, Subject
    with app.app_context():
        s = Subject(name='AiAns ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        qs = []
        for i in range(n):
            q = _q(s.id, 'What is %d + 1?' % i, **kw)
            q.option_a, q.option_b, q.option_c, q.option_d = str(i + 1), str(i + 2), str(i + 3), str(i)
            q.correct_option = 'A'
            qs.append(q)
        db.session.add_all(qs); db.session.commit()
        return s.id, [q.id for q in qs]


def _post(c, **data):
    data['_csrf_token'] = _csrf(c)
    return c.post('/mock-jamb/bank/ai-answers', data=data)


def test_disagreement_is_reported_and_key_is_kept(app, monkeypatch):
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 3)
    agree, differ, unsure = ids

    def ans(r, sol):
        if r.id == agree:
            return {'answer': 'A', 'confident': True, 'solution': 'Step 1: add one.\nSo the answer is A.'}
        if r.id == differ:
            return {'answer': 'C', 'confident': True, 'solution': 'It is C because ...'}
        return {'answer': '', 'confident': False, 'solution': ''}
    _fake(monkeypatch, ans)
    c = _admin(app)
    j = _post(c, question_ids=','.join(map(str, ids)), solutions='1').get_json()
    assert j['ok'] and j['checked'] == 3 and j['solutions'] == 1
    assert [x['id'] for x in j['agree']] == [agree]
    assert j['differ'] == [{'id': differ, 'ai': 'C', 'key': 'A', 'sure': True}]
    assert [x['id'] for x in j['unsure']] == [unsure]
    with app.app_context():
        a = db.session.get(MockJAMBQuestion, agree)
        assert a.ai_answer_check == 'agree' and a.explanation.startswith('Step 1') and a.explanation_source == 'ai'
        d = db.session.get(MockJAMBQuestion, differ)
        assert d.correct_option == 'A' and d.ai_answer_check == 'differ' and d.ai_answer == 'C'
        assert not d.explanation                       # no solution for a disputed question
        reps = QuestionReport.query.filter_by(question_id=differ, status='open').all()
        assert len(reps) == 1 and reps[0].reason == 'wrong_answer' and reps[0].student_id is None
        assert 'not A' in reps[0].note
        assert db.session.get(MockJAMBQuestion, unsure).ai_answer_check == 'unsure'
    # a re-run updates the same report rather than adding another
    _post(c, question_ids=str(differ))
    with app.app_context():
        assert QuestionReport.query.filter_by(question_id=differ, status='open').count() == 1
    # dismissing the report keeps the key and marks it confirmed
    c.post('/mock-jamb/bank/reports/%d/resolve' % differ, data={'_csrf_token': _csrf(c), 'action': 'dismissed'})
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, differ).ai_answer_check == 'kept'


def test_staff_solutions_are_kept_unless_asked(app, monkeypatch):
    from models import db, MockJAMBQuestion
    sid, ids = _seed(app, 1)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, ids[0])
        q.explanation, q.explanation_source = 'Mine.', 'staff'
        db.session.commit()
    _fake(monkeypatch, lambda r, s: {'answer': 'A', 'confident': True, 'solution': 'AI steps'})
    c = _admin(app)
    j = _post(c, question_ids=str(ids[0]), solutions='1').get_json()
    assert j['solutions'] == 0
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, ids[0]).explanation == 'Mine.'
    j = _post(c, question_ids=str(ids[0]), solutions='1', replace_staff='1').get_json()
    assert j['solutions'] == 1
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, ids[0]).explanation == 'AI steps'


def test_all_matching_walks_in_batches_and_skips_checked(app, monkeypatch):
    from utils import answer_ai as ai
    monkeypatch.setattr(ai, 'BATCH_CHECK', 2)
    sid, ids = _seed(app, 5)
    seen = []
    _fake(monkeypatch, lambda r, s: {'answer': 'A', 'confident': True, 'solution': 'x'}, seen)
    c = _admin(app)

    def walk():
        after, calls = 0, 0
        while True:
            j = _post(c, scope='all', subject_id=sid, after=after, skip_checked='1').get_json()
            assert j['ok']
            if j['checked']:
                calls += 1
            if j['done']:
                return calls
            after = j['after']
    assert walk() == 3 and sorted(seen) == sorted(ids)
    seen.clear()
    assert walk() == 0 and seen == []            # already checked: nothing sent again


def test_novel_and_theory_are_never_sent(app, monkeypatch):
    from models import db, MockJAMBQuestion
    sid, ids = _seed(app, 2)
    with app.app_context():
        a, b = (db.session.get(MockJAMBQuestion, i) for i in ids)
        a.section = 'novel'
        b.question_type = 'theory'
        db.session.commit()
    seen = []
    _fake(monkeypatch, lambda r, s: {'answer': 'B', 'confident': True, 'solution': ''}, seen)
    c = _admin(app)
    j = _post(c, question_ids=str(ids[0])).get_json()
    assert seen == [] and j['skipped'][0]['why'] == 'novel'


def test_no_key_sends_nothing(app, monkeypatch):
    from utils import answer_ai as ai
    monkeypatch.setattr(ai, 'config', lambda: (False, 'No AI key is set up. Add an Anthropic API key in Settings → OCR.'))
    sid, ids = _seed(app, 1)
    c = _admin(app)
    r = _post(c, question_ids=str(ids[0]))
    assert r.status_code == 400 and 'key' in r.get_json()['error']


def test_prompt_hides_the_key():
    from types import SimpleNamespace as N
    from utils import answer_ai as ai
    q = N(id=7, question_text='<p>2 + 2 = ?</p>', options=[('A', '3'), ('B', '4'), ('C', ''), ('D', '5')],
          exam_year='2019', passage=None, correct_option='B')
    it = ai._item(q)
    assert it['question'] == '2 + 2 = ?' and it['options'] == {'A': '3', 'B': '4', 'D': '5'}
    assert 'B' not in str(ai._instructions(False, 'Maths', 'JAMB')).split('answer key')[0][-5:]
    assert 'correct' not in it and 'key' not in it
    assert ai._extract('noise [{"id": 7, "answer": "b"}] tail') == [{'id': 7, 'answer': 'b'}]


def test_reports_page_gives_the_app_sources_and_passages(app, monkeypatch):
    """The staff app's Reported questions screen gets each question's source
    link and passage in the page data (it can't call the template helpers)."""
    from models import db, MockJAMBPassage, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 1)
    with app.app_context():
        pa = MockJAMBPassage(subject_id=sid, title='Read this', body='Once upon a time.')
        db.session.add(pa); db.session.flush()
        q = db.session.get(MockJAMBQuestion, ids[0]); q.passage_id = pa.id
        db.session.add(QuestionReport(question_id=ids[0], reason='wrong_answer', note='x', status='open'))
        db.session.commit()
    seen = {}
    c = _admin(app)
    import flask
    orig = flask.templating._render

    def spy(app_, template, context):
        if template.name == 'mock_jamb/bank_reports.html':
            seen.update(context)
        return orig(app_, template, context)
    monkeypatch.setattr(flask.templating, '_render', spy)
    assert c.get('/mock-jamb/bank/reports').status_code == 200
    assert seen['passages'][ids[0]] == {'title': 'Read this', 'body': 'Once upon a time.'}
    assert ids[0] in seen['sources']


def test_second_opinion_before_reporting(app, monkeypatch):
    """A different answer is worked out again on its own, more carefully:
    only two runs picking the same wrong option file a report. A second run
    that agrees with the key counts as agreed; runs that disagree are unsure."""
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 3)
    flip, split, twice = ids
    calls = {}

    def ask(rows, subject, body, solutions, cfg, effort='medium', timeout=80):
        out = {}
        for r in rows:
            n = calls[r.id] = calls.get(r.id, 0) + 1
            if n > 1:
                assert effort == 'high' and len(rows) == 1
            a = {flip: 'CA', split: 'CB', twice: 'CC'}[r.id][min(n, 2) - 1]
            out[r.id] = {'answer': a, 'confident': True, 'solution': 'Step 1: add one. So the answer is 1.'}
        return out
    from utils import answer_ai as ai
    monkeypatch.setattr(ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))
    monkeypatch.setattr(ai, 'ask', ask)
    c = _admin(app)
    j = _post(c, question_ids=','.join(map(str, ids)), solutions='1').get_json()
    assert [x['id'] for x in j['agree']] == [flip] and j['solutions'] == 1
    assert [x['id'] for x in j['unsure']] == [split]
    assert [x['id'] for x in j['differ']] == [twice]
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, flip).ai_answer_check == 'agree'
        assert db.session.get(MockJAMBQuestion, split).ai_answer_check == 'unsure'
        reps = QuestionReport.query.filter(QuestionReport.question_id.in_(ids)).all()
        assert [r.question_id for r in reps] == [twice]


def test_unsure_questions_are_tried_again(app, monkeypatch):
    from models import db, MockJAMBQuestion
    sid, ids = _seed(app, 2)
    seen = []
    _fake(monkeypatch, lambda r, sol: {'answer': 'A', 'confident': True, 'solution': ''}, seen)
    with app.app_context():
        db.session.get(MockJAMBQuestion, ids[0]).ai_answer_check = 'unsure'
        db.session.get(MockJAMBQuestion, ids[1]).ai_answer_check = 'agree'
        db.session.commit()
    c = _admin(app)
    j = _post(c, scope='all', subject_id=sid, skip_checked='1').get_json()
    assert j['ok'] and seen == [ids[0]]


def test_solutions_never_name_option_letters():
    """Students see the options shuffled, so the solution prompt forbids letters."""
    from utils.answer_ai import _instructions
    t = _instructions(True, 'Physics', 'JAMB')
    assert 'NEVER mention an option letter' in t and '<letter>' not in t


def test_bank_filters_by_ai_check(app):
    """The bank's AI check filter lists, e.g., only the questions the AI was unsure about."""
    from models import db, MockJAMBQuestion
    sid, ids = _seed(app, 3)
    with app.app_context():
        for qid, v in zip(ids, ('unsure', 'agree', None)):
            db.session.get(MockJAMBQuestion, qid).ai_answer_check = v
        db.session.commit()
    c = _admin(app)
    html = c.get(f'/mock-jamb/bank?subject_id={sid}&ai=unsure').get_data(as_text=True)
    assert 'What is 0 + 1?' in html and 'What is 1 + 1?' not in html and 'What is 2 + 1?' not in html
    html = c.get(f'/mock-jamb/bank?subject_id={sid}&ai=none').get_data(as_text=True)
    assert 'What is 2 + 1?' in html and 'What is 0 + 1?' not in html


def test_accept_the_ai_answer_from_reports(app, monkeypatch):
    """Reported questions: accepting the AI's answer makes it the key, writes
    the solution (only when the AI lands on it again) and closes the reports."""
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 2)
    a, b = ids
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, b)
        q.explanation, q.explanation_source = 'Old reasoning for A.', 'staff'
        db.session.commit()
    _fake(monkeypatch, lambda r, sol: {'answer': 'C', 'confident': True, 'solution': 'Step 1: count on.\nSo the answer is 3.'})
    c = _admin(app)
    _post(c, question_ids='%d,%d' % (a, b))                       # both reported: AI says C, key A
    page = c.get('/mock-jamb/bank/reports').get_data(as_text=True)
    assert "Accept the AI&#39;s answer: C" in page or "Accept the AI's answer: C" in page
    r = c.post('/mock-jamb/bank/reports/%d/resolve' % a, data={'_csrf_token': _csrf(c), 'action': 'accept_ai', 'answer': 'C'},
               headers={'X-Requested-With': 'fetch'}).get_json()
    assert r['ok'] and r['answer'] == 'C' and r['solution']
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, a)
        assert q.correct_option == 'C' and q.explanation.startswith('Step 1') and q.explanation_source == 'ai'
        assert q.ai_answer_check == 'agree'
        assert QuestionReport.query.filter_by(question_id=a, status='open').count() == 0
        assert QuestionReport.query.filter_by(question_id=a, status='fixed').count() == 1
    # this time the AI wanders off: the key still changes, the old (staff) reasoning for A goes, no new solution
    _fake(monkeypatch, lambda r, sol: {'answer': 'B', 'confident': True, 'solution': 'It is B.'})
    r = c.post('/mock-jamb/bank/reports/%d/resolve' % b, data={'_csrf_token': _csrf(c), 'action': 'accept_ai', 'answer': 'C'},
               headers={'X-Requested-With': 'fetch'}).get_json()
    assert r['ok'] and not r['solution'] and 'No solution written' in r['message']
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, b)
        assert q.correct_option == 'C' and not q.explanation
    # nothing left to accept
    r = c.post('/mock-jamb/bank/reports/%d/resolve' % b, data={'_csrf_token': _csrf(c), 'action': 'accept_ai', 'answer': 'C'},
               headers={'X-Requested-With': 'fetch'})
    assert r.status_code == 400


def test_suggestion_from_the_why_explainer_note(app):
    from types import SimpleNamespace as NS
    from utils.answer_ai import suggested
    q = NS(options=[('A', '1'), ('B', '2'), ('C', '3'), ('D', '4')], correct_option='B', ai_answer=None, ai_answer_check=None)
    rep = NS(student_id=None, reason='wrong_answer', note='AI check: the answer looks like D, not B. Because…')
    assert suggested(q, [rep]) == 'D'
    assert suggested(q, [NS(student_id=5, reason='wrong_answer', note='looks like D')]) == ''


def test_accept_all_ai_answers_in_bulk(app, monkeypatch):
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 3)
    calls = []

    def ans(r, sol):
        return {'answer': 'C', 'confident': True, 'solution': 'Step 1: count on.\nSo the answer is 3.'}
    _fake(monkeypatch, ans, seen=calls)
    c = _admin(app)
    _post(c, question_ids=','.join(map(str, ids[:2])))              # two disputed: AI says C
    page = c.get('/mock-jamb/bank/reports?subject_id=%d' % sid).get_data(as_text=True)
    assert 'Accept all 2 AI answers' in page
    calls.clear()
    j = c.post('/mock-jamb/bank/reports/accept-ai', data={'_csrf_token': _csrf(c), 'question_ids': ','.join(map(str, ids))}).get_json()
    assert j['ok'] and sorted(x['id'] for x in j['accepted']) == sorted(ids[:2]) and j['skipped'] == [ids[2]]
    assert j['solutions'] == 2 and sorted(calls) == sorted(ids[:2])  # one call for the subject, the third never sent
    with app.app_context():
        for i in ids[:2]:
            q = db.session.get(MockJAMBQuestion, i)
            assert q.correct_option == 'C' and q.explanation_source == 'ai'
            assert QuestionReport.query.filter_by(question_id=i, status='open').count() == 0
        assert db.session.get(MockJAMBQuestion, ids[2]).correct_option == 'A'


def test_reports_page_is_paged_but_accept_all_covers_every_page(app, monkeypatch):
    sid, ids = _seed(app, 23)
    _fake(monkeypatch, lambda r, sol: {'answer': 'C', 'confident': True, 'solution': ''})
    c = _admin(app)
    for i in range(0, 23, 6):
        _post(c, question_ids=','.join(map(str, ids[i:i + 6])))
    page1 = c.get('/mock-jamb/bank/reports?subject_id=%d' % sid).get_data(as_text=True)
    assert page1.count('class="qr-item"') == 20 and 'Page 1 of 2' in page1
    assert 'Accept all 23 AI answers' in page1
    assert page1.count('class="qr-copytext"') == 20 and 'Copy question &amp; options' in page1
    page2 = c.get('/mock-jamb/bank/reports?subject_id=%d&page=2' % sid).get_data(as_text=True)
    assert page2.count('class="qr-item"') == 3 and 'Page 2 of 2' in page2
    # a page past the end shows the last one
    assert c.get('/mock-jamb/bank/reports?subject_id=%d&page=9' % sid).get_data(as_text=True).count('class="qr-item"') == 3


def test_plain_question_filter_for_copying(app):
    f = app.jinja_env.filters['plain_question']
    assert f(r'Solve \( x^2 = \frac{1}{2} \) <b>now</b>') == 'Solve x² = 1/2 now'
    assert f('a<br>b &amp; c') == 'a\nb & c'
    assert f(None) == ''


def test_reported_questions_are_held_back_until_fixed_or_dismissed(app):
    """An open report (a student's or the AI check's) keeps a question out of
    the study area, novel practice and new Mock JAMB papers; fixing or
    dismissing it brings the question back."""
    from models import db, MockJAMBExam, MockJAMBQuestion, QuestionReport
    from utils import study
    from utils.mock_jamb_sitting import _load_subject_pool
    sid, ids = _seed(app, n=3)
    with app.app_context():
        r = QuestionReport(question_id=ids[0], reason='wrong_answer', status='open')
        db.session.add(r); db.session.commit()
        rid = r.id
        exam = MockJAMBExam(name='Held back check')        # a bank-drawn mock (not saved)
        study_ids = {q.id for q in study.usable(sid).all()}
        pool_ids = {q.id for q in _load_subject_pool(exam, sid)[1]}
        assert ids[0] not in study_ids and {ids[1], ids[2]} <= study_ids
        assert ids[0] not in pool_ids and {ids[1], ids[2]} <= pool_ids
        db.session.get(QuestionReport, rid).status = 'dismissed'
        db.session.commit()
        assert ids[0] in {q.id for q in study.usable(sid).all()}
        assert ids[0] in {q.id for q in _load_subject_pool(exam, sid)[1]}
        QuestionReport.query.filter_by(id=rid).delete()
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).delete(synchronize_session=False)
        db.session.commit()


def test_student_is_told_when_their_report_is_fixed(app, monkeypatch):
    """Fixing a question tells the students who reported it (a phone notice
    with a site path only, and a note on the study page they can clear)."""
    from models import db, Student, MockJAMBQuestion, QuestionReport
    from utils import study_work, study_remind
    sent = []
    monkeypatch.setattr(study_remind, 'push_students', lambda ids, title, body='', url=None, **kw: sent.append((ids, url)) or 1)
    sid, ids = _seed(app, n=2)
    with app.app_context():
        st = Student(student_id='RF' + uuid.uuid4().hex[:6], first_name='Rae', surname='Fixed', gender='Female')
        db.session.add(st); db.session.flush()
        db.session.add(QuestionReport(question_id=ids[0], student_id=st.id, reason='wrong_answer', status='open'))
        db.session.add(QuestionReport(question_id=ids[1], reason='wrong_answer', status='open'))   # AI check
        db.session.commit()
        assert study_work.fixed_for(st)['count'] == 0
        study_work.resolve_reports(ids[0], 'fixed')
        study_work.resolve_reports(ids[1], 'dismissed')
        db.session.commit()
        assert sent == [([st.id], '/exam/mock-jamb/study')]
        f = study_work.fixed_for(st)
        assert f['count'] == 1 and f['items'][0]['question']
        assert study_work.mark_fixed_seen(st) == 1
        assert study_work.fixed_for(st)['count'] == 0
        QuestionReport.query.filter(QuestionReport.question_id.in_(ids)).delete(synchronize_session=False)
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).delete(synchronize_session=False)
        db.session.delete(db.session.get(Student, st.id))
        db.session.commit()
