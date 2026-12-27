"""AI model answers for theory questions: only ones without an answer (never
a teacher's or an imported one), part by part with the AI note; unanswerable
ones are remembered; teachers' edits make the answer theirs; new theory
questions saved without an answer get one in the background."""
import json
import uuid
from types import SimpleNamespace as NS

from tests.test_mock_figures import _admin, _csrf


def _seed(app):
    from models import db, Subject, MockJAMBQuestion, QuestionReport
    with app.app_context():
        s = Subject(name=f'Agricultural Science {uuid.uuid4().hex[:5]}', is_active=True)
        db.session.add(s); db.session.flush()
        rows = {}
        for k in ('empty', 'teacher', 'figure', 'calc', 'reported', 'novel', 'objective'):
            q = MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, question_type='theory',
                                 question_text=f'{k}: (a) Define soil. (b) State two functions of soil.', marks=4)
            if k == 'teacher':
                q.answer_text = 'Teacher answer.'
            if k == 'novel':
                q.section = 'novel'
            if k == 'objective':
                q.question_type, q.option_a, q.option_b, q.correct_option = 'objective', 'x', 'y', 'A'
            db.session.add(q); db.session.flush()
            rows[k] = q.id
        db.session.add(QuestionReport(question_id=rows['reported'], student_id=None, reason='typo', note='x', status='open'))
        db.session.commit()
        return s.id, rows


def _reply(kind):
    if kind == 'figure':
        return {'answerable': False, 'parts': []}
    if kind == 'calc':
        return {'answerable': True, 'parts': [
            {'label': '(a)', 'marks': 3, 'points': [], 'diagram': '', 'answer': '30 W',
             'steps': [{'name': 'Power', 'formula': 'P = \\frac{W}{t}',
                        'where': [{'symbol': 'P', 'meaning': 'power', 'unit': 'W'}, {'symbol': 'W', 'meaning': 'work done', 'unit': 'J'},
                                  {'symbol': 't', 'meaning': 'time', 'unit': 's'}],
                        'given': [{'symbol': 'W', 'value': '600\\ \\text{J}', 'note': ''}, {'symbol': 't', 'value': '20\\ \\text{s}', 'note': ''}],
                        'find': 'P',
                        'working': [{'say': 'Substitute the values:'}, 'P = \\frac{600}{20}', 'P = 30\\ \\text{W}']}]}],
            'tip': ''}
    return {'answerable': True, 'parts': [
        {'label': '(a)', 'points': ['Soil is the loose top layer of the earth\'s crust in which plants grow.'],
         'working': [], 'diagram': ''},
        {'label': '(b)', 'points': ['It anchors plants.', 'It supplies water and nutrients.'], 'working': [], 'diagram': ''}],
        'tip': 'Two functions means two separate points: one mark each.'}


def _setup(monkeypatch, kinds, asked):
    import anthropic
    from utils import answer_ai, jobs
    monkeypatch.setattr(answer_ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))

    def create(**p):
        item = json.loads(p['messages'][0]['content'][-1]['text'].split('\n', 1)[1])
        asked.append(item)
        text = json.dumps({'id': item['id'], **_reply(kinds[item['id']])})
        return NS(stop_reason='end_turn', content=[NS(type='text', text=text)])
    monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS(messages=NS(create=create)))
    queue = []
    monkeypatch.setattr(jobs, 'enqueue', lambda kind, params, branch_id=None: queue.append((kind, params)))
    monkeypatch.setattr(jobs, 'async_enabled', lambda app=None: True)
    return queue


def _drain(app, queue):
    from utils import theory_answer
    with app.app_context():
        while queue:
            kind, params = queue.pop(0)
            fn = {'bank_theory_answers': theory_answer.run_job, 'theory_answers_follow': theory_answer.run_follow}[kind]
            fn(None, **params)


def test_model_answers_for_theory_questions(app, monkeypatch):
    from models import db, MockJAMBQuestion
    from utils import theory_answer as ta
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    asked = []
    queue = _setup(monkeypatch, kinds, asked)
    monkeypatch.setattr(ta, 'CHUNK', 2)                 # several chunks, one job each
    c = _admin(app)
    s = c.get(f'/mock-jamb/bank/theory-answers/status?subject_id={sid}').get_json()
    assert s['ok'] and s['pending'] == 3                # empty, figure, calc
    page = c.get(f'/mock-jamb/bank?subject_id={sid}').get_data(as_text=True)
    assert 'Theory model answers' in page and 'Only those without a model answer (3)' in page
    assert 'Also redo the AI' in page and 'imported too (4)' in page
    j = c.post('/mock-jamb/bank/theory-answers', data={'subject_id': sid, '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'], j
    _drain(app, queue)
    # question content only (and its marks)
    assert {a['id'] for a in asked} == {rows['empty'], rows['figure'], rows['calc']}
    assert set(asked[0]) <= {'id', 'question', 'year', 'marks', 'passage'} and asked[0]['marks'] == 4
    with app.app_context():
        get = lambda k: db.session.get(MockJAMBQuestion, rows[k])
        e = get('empty')
        assert e.answer_source == 'ai' and e.answer_text == (
            '[b](a)[/b][br][ul][*]Soil is the loose top layer of the earth\'s crust in which plants grow.[/ul]'
            '[b](b)[/b][br][ul][*]It anchors plants.[*]It supplies water and nutrients.[/ul]'
            "[b]Examiner's tip:[/b] Two functions means two separate points: one mark each.")
        calc = get('calc').answer_text                   # the objective questions' calculation layout
        from utils.calc_explain import render as calc_render
        assert calc.startswith('[b](a)[/b] [3 marks][br]' + calc_render({'parts': _reply('calc')['parts'][0]['steps'],
                                                                           'answer_text': '30 W', 'mistake': ''}))
        assert '[b]Formula (Power):[/b]' in calc and '[b]Where:[/b]' in calc and '[b]Given:[/b]' in calc and '[b]Solution:[/b]' in calc
        assert get('teacher').answer_text == 'Teacher answer.' and get('teacher').answer_source is None
        assert get('figure').answer_text is None and ta.unreached_ids(sid) == {rows['figure']}
        assert get('reported').answer_text is None and get('novel').answer_text is None
        st = ta.state(sid)
        assert st['stage'] == 'done' and (st['written'], st['unreached'], st['done']) == (2, 1, 3)
        assert ta.eligible_ids(sid) == []
        assert set(ta.eligible_ids(sid, redo=True)) == {rows['empty'], rows['figure'], rows['calc']}

    # what students see: the answer, with no note about who wrote it
    from utils.study import serialize
    with app.app_context():
        st = NS(id=0)
        monkeypatch.setattr('utils.study.notes_for', lambda s, ids: {})
        item = serialize([db.session.get(MockJAMBQuestion, rows['empty'])], st)[0]
        assert item['theory'] and 'It anchors plants.' in item['answer'] and 'written by AI' not in item['answer']

    # a teacher's edit makes it theirs, without the note
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, rows['empty'])
        text = q.answer_text
    r = c.post(f'/mock-jamb/bank/question/{rows["empty"]}/edit', data={
        '_csrf_token': _csrf(c), 'question_text': 'Define soil.', 'answer_text': text.replace('It anchors plants.', 'It holds plants firmly.'),
        'marks': '4'})
    assert r.status_code in (302, 303)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, rows['empty'])
        assert q.answer_source is None and 'holds plants firmly' in q.answer_text and ta.NOTE not in q.answer_text
        assert rows['empty'] not in ta.eligible_ids(sid, redo=True)
    assert queue == []                                  # it has an answer: nothing follows


def test_imported_theory_question_without_an_answer_gets_one(app, monkeypatch):
    from models import db, MockJAMBQuestion
    from utils import myschool as ms, myschool_harvest as mh
    sid, rows = _seed(app)
    asked, kinds = [], {}
    queue = _setup(monkeypatch, kinds, asked)
    monkeypatch.setattr(ms, 'parse_detail', lambda html: None)
    monkeypatch.setattr(ms, 'has_option_letters', lambda html: False)
    monkeypatch.setattr(ms, 'classify', lambda *a, **k: (None, None, None))
    state = {'skipped': 0, 'added': 0, 'images': 0, 'per_subject': {}, 'exam': 'waec'}
    cell = {'subject_id': sid, 'subject': 'Agricultural Science', 'year': 2019}
    with app.app_context():
        for n, ans in ((1, ''), (2, 'An imported answer.')):
            monkeypatch.setattr(ms, 'parse_theory', lambda html, n=n, ans=ans: {'stem': f'Theory {n}: state three uses of water.', 'answer': ans})
            mh._save_theory(cell, f'x{n}{sid}', state, '<p>x</p>')
        q = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='Theory 1: state three uses of water.').one()
        qid = q.id
    kinds[qid] = 'empty'
    assert queue == [('theory_answers_follow', {'ids': [qid]})]      # not the one that came with an answer
    _drain(app, queue)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        assert q.answer_source == 'ai' and '[b](b)[/b]' in q.answer_text


def test_model_answer_follows_waec_marking():
    """Marks per part, key words a marker looks for, how to score full marks,
    common mistakes to avoid; the request says what WAEC marking rewards."""
    from utils import theory_answer as ta
    t = ta.render({'answerable': True, 'parts': [
        {'label': '(a)', 'marks': 2, 'points': ['Osmosis is the movement of water molecules ...'],
         'keywords': ['water molecules', 'selectively permeable membrane'], 'working': [], 'diagram': ''},
        {'label': '(b)', 'marks': 'x', 'points': ['It anchors plants.', 'Also accepted: it stores water.'],
         'keywords': [], 'working': [], 'diagram': ''}],
        'full_marks': ['1 mark for each correct difference, up to 2.'],
        'pitfalls': ['Giving only one side of a difference.', 'Writing "semi-permeable" without "membrane".'],
        'tip': ''})
    assert t.startswith('[b](a)[/b] [2 marks][br][ul][*]Osmosis')
    assert '[b]Key words:[/b] water molecules; selectively permeable membrane' in t
    assert '[b](b)[/b][br]' in t and 'Also accepted: it stores water.' in t       # unreadable marks: none shown
    assert '[b]How to score full marks:[/b][ul][*]1 mark for each correct difference, up to 2.[/ul]' in t
    assert '[b]Common mistakes to avoid:[/b][ul][*]Giving only one side' in t and ta.NOTE not in t
    ins = ta.instructions('Biology', 'WAEC')
    assert 'Chief Examiners' in ins and '"full_marks"' in ins and '"pitfalls"' in ins and 'never claim it is the official' in ins



def test_choose_which_theory_answers_to_write(app, monkeypatch):
    """Only those without one (default); also the AI's own; or replace all,
    a teacher's answer included."""
    from models import db, MockJAMBQuestion
    from utils import theory_answer as ta
    sid, rows = _seed(app)
    kinds = {v: k for k, v in rows.items()}
    queue = _setup(monkeypatch, kinds, [])
    c = _admin(app)
    with app.app_context():
        db.session.get(MockJAMBQuestion, rows['empty']).answer_text = 'Old AI answer.'
        db.session.get(MockJAMBQuestion, rows['empty']).answer_source = 'ai'
        db.session.commit()
    s = c.get(f'/mock-jamb/bank/theory-answers/status?subject_id={sid}').get_json()
    assert s['counts'] == {'missing': 2, 'ai': 3, 'all': 4}          # figure, calc / + empty / + teacher
    j = c.post('/mock-jamb/bank/theory-answers', data={'subject_id': sid, 'mode': 'ai', '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['total'] == 3
    _drain(app, queue)
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, rows['empty']).answer_text.startswith('[b](a)[/b]')
        assert db.session.get(MockJAMBQuestion, rows['teacher']).answer_text == 'Teacher answer.'
    j = c.post('/mock-jamb/bank/theory-answers', data={'subject_id': sid, 'mode': 'missing', '_csrf_token': _csrf(c)}).get_json()
    assert not j['ok'] and 'Replace all' in j['error']                # nothing left without one (figure is skipped)
    j = c.post('/mock-jamb/bank/theory-answers', data={'subject_id': sid, 'mode': 'all', '_csrf_token': _csrf(c)}).get_json()
    assert j['ok'] and j['state']['total'] == 4 and j['state']['mode'] == 'all'
    _drain(app, queue)
    with app.app_context():
        t = db.session.get(MockJAMBQuestion, rows['teacher'])
        assert t.answer_source == 'ai' and 'It anchors plants.' in t.answer_text
        assert db.session.get(MockJAMBQuestion, rows['figure']).answer_text is None   # couldn't answer: left as it was
        assert db.session.get(MockJAMBQuestion, rows['reported']).answer_text is None


def test_old_ai_note_is_hidden(app):
    """Answers saved with the old "(Model answer written by AI …)" line show
    without it, on the site and in the staff app's raw text."""
    from utils import theory_answer as ta
    from utils.mathtext import drop_ai_note, question_html
    old = '[b](a)[/b][br][ul][*]p[/ul][b]Examiner\'s tip:[/b] t[br]' + ta.NOTE + '[br][img: /static/x.png]'
    assert drop_ai_note(old) == '[b](a)[/b][br][ul][*]p[/ul][b]Examiner\'s tip:[/b] t[br][img: /static/x.png]'
    assert 'written by AI' not in str(question_html(old)) and 'x.png' in str(question_html(old))
    assert drop_ai_note('Teacher answer.') == 'Teacher answer.' and drop_ai_note(None) is None

