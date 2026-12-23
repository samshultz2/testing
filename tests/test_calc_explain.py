"""Calculation explanations: every calculation-subject question that is not
reported and not "AI unsure" is sent with its marked answer, taken as correct;
working that reaches it rewrites the explanation (a teacher's too) in the
Formula / Where / Given / Find / Solution layout; working that can't reach it
changes nothing; non-calculations are remembered and left alone; option
letters never get written."""
import json
import uuid
from types import SimpleNamespace as NS

from tests.test_mock_figures import _admin, _csrf, _q


def _seed(app, name='Physics'):
    from models import db, Subject, QuestionReport
    with app.app_context():
        s = Subject(name=f'{name} {uuid.uuid4().hex[:5]}', is_active=True)
        db.session.add(s); db.session.flush()
        rows = {}
        for k, check in [('calc', 'agree'), ('teacher', 'agree'), ('notcalc', 'agree'), ('differ', 'kept'),
                         ('letter', 'agree'), ('unsure', 'unsure'), ('unchecked', None), ('reported', 'agree')]:
            q = _q(s.id, f'{k}: a car starts at 5 m/s and accelerates at 2 m/s^2 for 4 s. Final speed?')
            q.option_a, q.option_b, q.option_c, q.option_d = '13 m/s', '8 m/s', '20 m/s', '10 m/s'
            q.ai_answer_check = check
            if k == 'teacher':
                q.explanation, q.explanation_source = 'Use v = u + at.', 'staff'
            db.session.add(q); db.session.flush()
            rows[k] = q.id
        db.session.add(QuestionReport(question_id=rows['reported'], student_id=None, reason='typo', note='x', status='open'))
        db.session.commit()
        return s.id, rows


PART = {'name': 'Equation of motion', 'formula': 'v = u + at',
        'where': [{'symbol': 'v', 'meaning': 'final velocity', 'unit': 'm/s'},
                  {'symbol': 'u', 'meaning': 'initial velocity', 'unit': 'm/s'},
                  {'symbol': 'a', 'meaning': 'acceleration', 'unit': 'm/s²'},
                  {'symbol': 't', 'meaning': 'time', 'unit': 's'}],
        'given': [{'symbol': 'u', 'value': '5\\ \\text{m/s}', 'note': ''},
                  {'symbol': 'a', 'value': '2\\ \\text{m/s}^{2}', 'note': ''},
                  {'symbol': 't', 'value': '4\\ \\text{s}', 'note': ''}],
        'find': 'v', 'working': ['v = 5 + 2 \\times 4', 'v = 5 + 8', 'v = 13\\ \\text{m/s}']}


def _reply(kind):
    if kind == 'notcalc':          # not a calculation: the other layout
        return {'calculation': False, 'reached': True, 'parts': [], 'kind': 'concept',
                'idea': 'Speed is distance covered per unit time.',
                'reasons': ['The question asks for a definition, not a working.'],
                'others': [{'option': '8 m/s', 'why': 'is only the change in speed.'}],
                'remember': '', 'answer_text': '13 m/s', 'mistake': ''}
    if kind == 'differ':          # can't reach the marked answer
        return {'calculation': True, 'reached': False, 'parts': []}
    r = {'calculation': True, 'reached': True, 'parts': [PART], 'answer_text': '13 m/s',
         'mistake': 'Adding 2 and 4 first gives 11, not 13.'}
    if kind == 'letter':
        r['answer_text'] = '13 m/s, so option A is the one'
    return r


class _Batches:
    def __init__(self, kinds):
        self.kinds, self.made = kinds, []

    def create(self, requests):
        self.made.append(requests)
        return NS(id='c%d' % len(self.made))

    def retrieve(self, bid):
        n = len(self.made[-1])
        return NS(processing_status='ended', request_counts=NS(processing=0, succeeded=n, errored=0, canceled=0, expired=0))

    def results(self, bid):
        for r in self.made[int(bid[1:]) - 1]:
            qid = int(r['custom_id'][1:])
            text = json.dumps({'id': qid, **_reply(self.kinds[qid])})
            yield NS(custom_id=r['custom_id'], result=NS(type='succeeded', message=NS(
                stop_reason='end_turn', content=[NS(type='text', text='Here:\n' + text)])))

    def cancel(self, bid):
        pass


def _setup(monkeypatch, kinds):
    import anthropic
    from utils import answer_ai, jobs
    monkeypatch.setattr(answer_ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))
    b = _Batches(kinds)
    monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS(messages=NS(batches=b)))
    queue = []
    monkeypatch.setattr(jobs, 'enqueue', lambda kind, params, branch_id=None: queue.append((kind, params)))
    monkeypatch.setattr(jobs, 'async_enabled', lambda app=None: True)
    from utils import calc_explain
    monkeypatch.setattr(calc_explain, 'QUICK_MAX', 0)     # these tests cover the batch path
    return b, queue


def _drain(app, queue):
    from utils.calc_explain import run_job
    with app.app_context():
        while queue:
            kind, params = queue.pop(0)
            assert kind == 'bank_calc_explain'
            run_job(NS(branch_id=None), **params)


def test_render_layout_and_html():
    from utils.calc_explain import render
    from utils.mathtext import question_html
    t = render(_reply('calc'))
    assert t.startswith('[b]Formula (Equation of motion):[/b] \\(v = u + at\\)')
    assert '[b]Where:[/b][ul][*]\\(v\\) = final velocity (in m/s)' in t
    assert '[b]Given:[/b][ul][*]\\(u = 5\\ \\text{m/s}\\)' in t
    assert '[b]Find:[/b] \\(v\\)' in t and '[b]Solution:[/b][br]\\(v = 5 + 2 \\times 4\\)[br]' in t
    assert t.endswith('[b]Answer:[/b] 13 m/s[br][b]Watch out:[/b] Adding 2 and 4 first gives 11, not 13.')
    html = str(question_html(t))
    assert '<ul' in html and '<li>' in html and '[*]' not in html and '<b>Find:</b>' in html
    # two formulas: numbered steps
    two = render({**_reply('calc'), 'parts': [PART, {**PART, 'name': 'Kinetic energy'}]})
    assert '[b]Step 1: Equation of motion[/b]' in two and '[b]Step 2: Kinetic energy[/b]' in two
    # nothing to lay out: nothing written
    assert render({'parts': [{'formula': 'x', 'working': []}], 'answer_text': '1'}) == ''


def test_unreported_not_unsure_questions_are_sent_with_their_answer(app, monkeypatch):
    from models import db, MockJAMBQuestion, QuestionReport
    from utils import calc_explain
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    b, queue = _setup(monkeypatch, kinds)
    c = _admin(app)
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'], j
    _drain(app, queue)
    sent = {int(r['custom_id'][1:]) for r in b.made[0]}
    assert sent == {rows[k] for k in ('calc', 'teacher', 'notcalc', 'differ', 'letter', 'unchecked')}
    # question content only, with the marked answer as its value (no letter)
    item = json.loads(b.made[0][0]['params']['messages'][0]['content'][-1]['text'].split('\n', 1)[1])
    assert item['correct_answer'] == '13 m/s' and set(item) <= {'id', 'question', 'options', 'year', 'passage', 'correct_answer'}
    with app.app_context():
        get = lambda k: db.session.get(MockJAMBQuestion, rows[k])
        for k in ('calc', 'teacher', 'unchecked'):
            assert calc_explain.MARK in get(k).explanation and get(k).explanation_source == 'ai'
        nc = get('notcalc').explanation          # not a calculation: written in the other layout
        assert nc.startswith('[b]Key idea:[/b] Speed is distance') and '[b]Why the others are wrong:[/b]' in nc
        assert calc_explain.MARK not in nc
        d = get('differ')
        assert d.explanation is None and d.ai_answer_check == 'kept' and d.correct_option == 'A'
        assert QuestionReport.query.filter_by(question_id=rows['differ']).count() == 0
        assert get('letter').explanation is None          # named an option letter: not written
        st = calc_explain.state(sid)
        assert st['stage'] == 'done' and (st['rewritten'], st['concept'], st['unreached'], st['left']) == (4, 1, 1, 1)
        # the incomplete one (option letter in it) was sent once more, alone
        assert len(b.made) == 2 and [int(r['custom_id'][1:]) for r in b.made[1]] == [rows['letter']]
        # couldn't reach the answer: remembered, not counted as waiting
        assert calc_explain.unreached_ids(sid) == {rows['differ']}
        # a second run sends nothing already done (either layout) or reported; the one that came
        # back bad still waits (an ordinary rerun sends it), it's only set aside after 3 runs
        assert set(calc_explain.eligible_ids(sid)) == {rows['letter']} and calc_explain.aside_ids(sid) == set()
        assert set(calc_explain.eligible_ids(sid, redo=True)) == {rows[k] for k in ('calc', 'teacher', 'notcalc', 'differ', 'letter', 'unchecked')}


def test_non_calculation_subjects_and_bank_page(app, monkeypatch):
    # every subject has it now: calculations get one layout, the rest the other
    sid, _ = _seed(app, name='Biology')
    psid, _ = _seed(app, name='Further Mathematics')
    _setup(monkeypatch, {})
    c = _admin(app)
    for x in (sid, psid):
        s = c.get(f'/mock-jamb/bank/calc-explain/status?subject_id={x}').get_json()
        assert s['ok'] and s['pending'] == 6
        page = c.get(f'/mock-jamb/bank?subject_id={x}').get_data(as_text=True)
        assert 'AI explanations' in page and 'Rewrite up to 6 explanations' in page


def test_stop(app, monkeypatch):
    from utils import calc_explain
    sid, rows = _seed(app)
    _, queue = _setup(monkeypatch, {v: k for k, v in rows.items()})
    c = _admin(app)
    assert c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()['ok']
    j = c.post('/mock-jamb/bank/calc-explain/cancel', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['stage'] == 'cancelled'
    _drain(app, queue)
    with app.app_context():
        assert calc_explain.state(sid)['stage'] == 'cancelled'


def test_answer_check_never_overwrites_a_calculation_explanation(app, monkeypatch):
    """The normal AI answer check is separate: its solutions don't replace a
    calculation explanation, and the rewrite leaves the check's fields alone."""
    from models import db, MockJAMBQuestion
    from utils import answer_ai, calc_explain
    sid, rows = _seed(app)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, rows['calc'])
        calc_explain.apply([q], {q.id: _reply('calc')}, {'rewritten': 0, 'not_calc': 0, 'left': 0, 'failed': 0})
        assert q.ai_checked_at is None and q.ai_answer_check == 'agree'
        text = q.explanation
        res = {'agree': [], 'differ': [], 'unsure': [], 'skipped': [], 'solutions': 0, 'error': None}
        answer_ai.settle([q], {q.id: {'answer': 'A', 'confident': True, 'solution': 'Step 1: add.'}}, set(), {}, set(),
                         True, True, res)
        assert q.explanation == text and res['solutions'] == 0
        assert answer_ai.CALC_MARK == calc_explain.MARK


def test_try_on_picked_questions(app, monkeypatch):
    """A trial on picked questions sends only those (even one done before),
    never a reported or "AI unsure" one."""
    from utils import calc_explain
    sid, rows = _seed(app)
    b, queue = _setup(monkeypatch, {v: k for k, v in rows.items()})
    c = _admin(app)
    pick = [rows['calc'], rows['unsure'], rows['reported']]
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, 'question_ids': ','.join(map(str, pick)),
                                                     '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['total'] == 1 and '2 picked question(s) left out' in j['message']
    _drain(app, queue)
    assert [int(r['custom_id'][1:]) for r in b.made[0]] == [rows['calc']]
    with app.app_context():
        assert calc_explain.state(sid)['rewritten'] == 1
    # done already: a trial still sends it again
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, 'question_ids': str(rows['calc']),
                                                     '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['total'] == 1
    _drain(app, queue)
    # only reported / unsure picked: nothing to send
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, 'question_ids': f"{rows['unsure']},{rows['reported']}",
                                                     '_csrf_token': _csrf(c)})
    assert j.status_code == 400 and 'None of those' in j.get_json()['error']


def test_small_run_goes_straight_to_claude(app, monkeypatch):
    """Up to QUICK_MAX questions skip the batch queue: each is asked directly
    (same request), saved as it returns, and Stop is honoured."""
    import anthropic
    from models import db, MockJAMBQuestion
    from utils import calc_explain
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    b, queue = _setup(monkeypatch, kinds)
    monkeypatch.setattr(calc_explain, 'QUICK_MAX', 20)
    asked = []

    def create(**p):
        item = json.loads(p['messages'][0]['content'][-1]['text'].split('\n', 1)[1])
        asked.append(item['id'])
        assert 'output_config' not in p
        text = json.dumps({'id': item['id'], **_reply(kinds[item['id']])})
        return NS(stop_reason='end_turn', content=[NS(type='text', text=text)])
    monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS(messages=NS(batches=b, create=create)))
    c = _admin(app)
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and 'a few minutes' in j['message']
    assert queue[0][1]['phase'] == 'quick'
    _drain(app, queue)
    assert not b.made                                   # no batch was made
    assert set(asked) == {rows[k] for k in ('calc', 'teacher', 'notcalc', 'differ', 'letter', 'unchecked')}
    with app.app_context():
        st = calc_explain.state(sid)
        assert st['stage'] == 'done' and st['done'] == 6, st['message']
        assert (st['rewritten'], st['concept'], st['unreached'], st['left']) == (4, 1, 1, 1)
        assert asked.count(rows['letter']) == 2 and asked.count(rows['calc']) == 1
        assert calc_explain.MARK in db.session.get(MockJAMBQuestion, rows['teacher']).explanation


def test_rearranging_is_said_in_words():
    """Say lines (e.g. making a variable the subject) render as words between
    the maths lines; a part with only say lines and no maths is not enough."""
    from utils.calc_explain import render
    from utils.mathtext import question_html
    part = {**PART, 'find': 'a', 'given': [], 'working': [
        {'say': 'Make \\(a\\) the subject of the formula.'}, {'say': 'Subtract \\(u\\) from both sides:'},
        'v - u = at', {'say': 'Divide both sides by \\(t\\):'}, 'a = \\frac{v - u}{t}',
        {'say': 'Substitute the given values:'}, 'a = \\frac{13 - 5}{4}', 'a = \\frac{8}{4}', 'a = 2\\ \\text{m/s}^{2}']}
    t = render({'calculation': True, 'reached': True, 'parts': [part], 'answer_text': '2 m/s²'})
    assert '[b]Solution:[/b][br]Make \\(a\\) the subject of the formula.[br]Subtract \\(u\\) from both sides:[br]\\(v - u = at\\)' in t
    html = str(question_html(t))
    assert '<br>Make \\(a\\) the subject of the formula.<br>' in html
    only_words = {**part, 'working': [{'say': 'Make a the subject.'}]}
    assert render({'parts': [only_words], 'answer_text': '2'}) == ''


def test_lost_replies_are_retried_once_and_counted_by_reason(app, monkeypatch):
    """A reply cut off (max_tokens) is sent once more; if it's lost again the
    summary says why. One that comes back the second time is saved."""
    from utils import calc_explain
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    b, queue = _setup(monkeypatch, kinds)
    first = {'n': 0}
    real = b.results

    def results(bid):
        for e in real(bid):
            qid = int(e.custom_id[1:])
            if qid == rows['calc'] or (qid == rows['teacher'] and bid == 'c1'):
                e.result.message.stop_reason = 'max_tokens'
                e.result.message.content[0].text = '{"id": %d, "calculation": true, "parts": [' % qid
            yield e
    b.results = results
    c = _admin(app)
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
    assert j['ok']
    _drain(app, queue)
    assert sorted(int(r['custom_id'][1:]) for r in b.made[1]) == sorted([rows['calc'], rows['teacher'], rows['letter']])
    with app.app_context():
        st = calc_explain.state(sid)
        assert st['stage'] == 'done' and st['failed'] == 1 and st['why'] == {'cut_off': 1}
        assert 'cut off: 1' in st['message'] and 'second try' in st['message']
        assert st['rewritten'] == 3            # unchecked, notcalc (other layout), and teacher on its second go


def test_new_explanations_of_calculations_follow_the_calculation_layout(app, monkeypatch):
    """The normal answer check (when it agrees), accepting a key on a reported /
    "AI unsure" question, and a student's "Why is that the answer?" queue the
    calculation layout for calculation subjects; the follow-up rewrites only
    calculations that are still unreported and not "AI unsure"."""
    import anthropic
    from models import db, MockJAMBQuestion, Subject
    from utils import answer_ai, calc_explain, jobs, study_work
    sid, rows = _seed(app)
    queue = []
    monkeypatch.setattr(jobs, 'enqueue', lambda kind, params=None, **kw: queue.append((kind, params)))
    monkeypatch.setattr(jobs, 'async_enabled', lambda app=None: True)
    monkeypatch.setattr(answer_ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))
    with app.app_context():
        # 1. the answer check agrees with the key: queued (with solutions on only)
        qs = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([rows['calc'], rows['unchecked']])).all()
        monkeypatch.setattr(answer_ai, 'ask', lambda questions, *a, **k: {
            q.id: {'answer': q.correct_option, 'confident': True, 'solution': 'Step 1: v = u + at.'} for q in questions})
        answer_ai.check(qs, 'Physics', solutions=False)
        assert queue == []
        answer_ai.check(qs, 'Physics', solutions=True)
        db.session.commit()
        assert queue and queue[-1][0] == 'calc_explain_follow'
        assert set(queue[-1][1]['ids']) == {rows['calc'], rows['unchecked']}
        queue.clear()
        # any subject now: the other layout for non-calculations
        other = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(other); db.session.flush()
        bq = _q(other.id, 'Which organ pumps blood?'); db.session.add(bq); db.session.commit()
        answer_ai.check([bq], 'Biology', solutions=True)
        assert queue == [('calc_explain_follow', {'ids': [bq.id]})]
        queue.clear()
        # 2. a student's "Why is that the answer?"
        q = db.session.get(MockJAMBQuestion, rows['teacher'])
        q.explanation = None; db.session.commit()
        monkeypatch.setattr(study_work, 'ai_on', lambda: True)
        monkeypatch.setattr(study_work, '_ai_cfg', lambda: {'key': 'k', 'model': 'm'})
        import utils.ai_tag_params as atp
        monkeypatch.setattr(atp, 'create', lambda *a, **k: NS(content=[NS(text=json.dumps(
            {'needs_text': False, 'key_ok': True, 'answer': q.correct_option, 'explanation': 'v = u + at gives 13 m/s.'}))]))
        monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS())
        assert study_work.explain(q).get('html')
        assert queue == [('calc_explain_follow', {'ids': [rows['teacher']]})]
        # 3. the follow-up job: calculations rewritten, reported ones left alone
        kinds = {rows['calc']: 'calc', rows['notcalc']: 'notcalc', rows['reported']: 'calc'}
        monkeypatch.setattr(calc_explain, '_ask_one', lambda cfg, params, why=None: {
            'id': int(json.loads(params['messages'][0]['content'][-1]['text'].split('\n', 1)[1])['id']),
            **_reply(kinds[int(json.loads(params['messages'][0]['content'][-1]['text'].split('\n', 1)[1])['id'])])})
        out = calc_explain.run_follow(None, ids=[rows['calc'], rows['notcalc'], rows['reported']])
        assert out['rewritten'] == 2 and out['concept'] == 1
        assert calc_explain.MARK in db.session.get(MockJAMBQuestion, rows['calc']).explanation
        assert calc_explain.MARK not in (db.session.get(MockJAMBQuestion, rows['reported']).explanation or '')
        # already in the layout: not queued again
        queue.clear()
        calc_explain.follow_up([db.session.get(MockJAMBQuestion, rows['calc'])])
        assert queue == []


def test_non_calculation_layout():
    """Key idea / why right / why others wrong / answer / remember; a rule
    question gets Rule / Applying it; incomplete replies give ''."""
    from utils import calc_explain as ce
    r = {'calculation': False, 'kind': 'concept', 'idea': 'Aerobic respiration releases energy using oxygen.',
         'reasons': ['The Krebs cycle runs in the [b]mitochondrion[/b].', 'Most ATP is made there.'],
         'others': [{'option': 'Ribosome', 'why': 'makes proteins.'}, {'option': '', 'why': 'x'}],
         'remember': 'Mighty mitochondria make energy.', 'answer_text': 'mitochondrion', 'mistake': ''}
    t = ce.render_concept(r)
    assert t == ('[b]Key idea:[/b] Aerobic respiration releases energy using oxygen.[br]'
                 '[b]Why the answer is right:[/b][ul][*]The Krebs cycle runs in the mitochondrion.[*]Most ATP is made there.[/ul]'
                 '[b]Why the others are wrong:[/b][ul][*]Ribosome: makes proteins.[/ul]'
                 '[b]Answer:[/b] mitochondrion[br][b]Remember:[/b] Mighty mitochondria make energy.')
    assert ce.done(t) and not ce.done('Old explanation')
    g = ce.render_concept({**r, 'kind': 'rule', 'others': [], 'remember': '',
                           'idea': 'With neither … nor, the verb agrees with the nearer noun.',
                           'mistake': 'Picking “was” because “teacher” comes first.'})
    assert g.startswith('[b]Rule:[/b] With neither') and '[b]Applying it:[/b][ul]' in g
    assert 'Why the others' not in g and g.endswith('[b]Watch out:[/b] Picking “was” because “teacher” comes first.')
    assert ce.render_concept({**r, 'reasons': []}) == '' and ce.render_concept({**r, 'answer_text': ''}) == ''



def test_waiting_count_reaches_zero_after_a_run(app, monkeypatch):
    """Questions a run can't finish are not counted as waiting: ones waiting
    for a picture, and ones that came back incomplete twice (set aside, with
    their own "send again"). So a run doesn't end with "N waiting" for good."""
    import anthropic
    from models import db, MockJAMBQuestion
    from utils import calc_explain
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    b, queue = _setup(monkeypatch, kinds)
    monkeypatch.setattr(calc_explain, 'QUICK_MAX', 20)
    with app.app_context():
        pic = MockJAMBQuestion(subject_id=db.session.get(MockJAMBQuestion, rows['calc']).subject_id, mock_exam_id=None,
                               question_text='Use the figure.', option_a='1', option_b='2', correct_option='A',
                               needs_image=True, marks=1)
        db.session.add(pic); db.session.commit()
        pic_id = pic.id

    def create(**p):
        item = json.loads(p['messages'][0]['content'][-1]['text'].split('\n', 1)[1])
        text = json.dumps({'id': item['id'], **_reply(kinds[item['id']])})
        return NS(stop_reason='end_turn', content=[NS(type='text', text=text)])
    monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS(messages=NS(batches=b, create=create)))
    c = _admin(app)
    before = c.get(f'/mock-jamb/bank/calc-explain/status?subject_id={sid}').get_json()
    assert before['pending'] == 6 and before['picture'] == 1 and before['aside'] == 0
    c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)})
    _drain(app, queue)
    after = c.get(f'/mock-jamb/bank/calc-explain/status?subject_id={sid}').get_json()
    # 'letter' came back bad: it still waits, so an ordinary rerun sends it (not set aside after one run)
    assert (after['pending'], after['aside'], after['picture']) == (1, 0, 1)
    assert 'running it again sends them' in after['state']['message']
    for n in (2, 3):                                                                   # the same in 2 more runs
        j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
        assert j['ok'] and j['state']['total'] == 1
        _drain(app, queue)
    after = c.get(f'/mock-jamb/bank/calc-explain/status?subject_id={sid}').get_json()
    assert (after['pending'], after['aside']) == (0, 1)                                # now set aside
    page = c.get(f'/mock-jamb/bank?subject_id={sid}').get_data(as_text=True)
    assert 'Send the 1 set-aside one again' in page and 'Nothing waiting' in page
    kinds[rows['letter']] = 'calc'                                                     # this time it comes back fine
    j = c.post('/mock-jamb/bank/calc-explain', data={'subject_id': sid, 'aside': '1', '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['total'] == 1
    _drain(app, queue)
    last = c.get(f'/mock-jamb/bank/calc-explain/status?subject_id={sid}').get_json()
    assert (last['pending'], last['aside']) == (0, 0)
    with app.app_context():
        assert calc_explain.MARK in db.session.get(MockJAMBQuestion, rows['letter']).explanation
        db.session.delete(db.session.get(MockJAMBQuestion, pic_id)); db.session.commit()



def test_a_question_that_comes_back_later_is_not_set_aside(app, monkeypatch):
    """Lost in one run, written in the next: its count starts again."""
    from models import db, MockJAMBQuestion
    from utils import calc_explain as ce
    sid, rows = _seed(app)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, rows['calc'])
        ce._settle_lost([q], [q.id]); ce._settle_lost([q], [q.id])
        assert ce._lost_counts(sid) == {q.id: 2} and ce.aside_ids(sid) == set()
        ce.apply([q], {q.id: _reply('calc')}, {'rewritten': 0, 'concept': 0, 'unreached': 0, 'left': 0, 'failed': 0})
        assert ce._lost_counts(sid) == {}
