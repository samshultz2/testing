"""Keeping remembered answers from passing for understanding: number
variants (new numbers for a seen calculation question, read from its
worked solution with no AI), repeats counting less, the "remembering?"
flag, resting right answers, fresh questions for checks, shuffled options."""
import datetime
import random
import re
import time

import pytest

from models import db, MockJAMBQuestion, QuestionTemplate, QuestionVariantAnswer, Student, StudyAnswer
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from utils import question_variants as qv, study_fresh as sf

EXPLAIN = ('[b]Formula:[/b] \\(a = \\frac{v - u}{t}\\)[br][b]Where:[/b][ul][*]\\(a\\) = acceleration (in m/s²)[/ul]'
           '[b]Given:[/b][ul][*]\\(u = 10\\ \\text{m/s}\\)[*]\\(v = 30\\ \\text{m/s}\\)[*]\\(t = 5\\ \\text{s}\\)[/ul]'
           '[b]Find:[/b] \\(a\\)[br][b]Solution:[/b][br]\\(a = \\frac{30 - 10}{5}\\)[br]\\(a = 4\\)[br]'
           '[b]Answer:[/b] 4 m/s²[br][b]Watch out:[/b] Divide the change in speed by the time.')
TEXT = 'A car speeds up uniformly from 10 m/s to 30 m/s in 5 s. Find its acceleration.'
OPTS = [('A', '2 m/s²'), ('B', '4 m/s²'), ('C', '6 m/s²'), ('D', '8 m/s²')]


class FakeQ:
    def __init__(self, text=TEXT, explanation=EXPLAIN, options=OPTS, key='B', **kw):
        self.id = kw.get('id', 1)
        self.question_type = 'objective'
        self.image_url = kw.get('image_url')
        self.passage_id = None
        self.question_text = text
        self.explanation = explanation
        self.options = options
        self.correct_option = key


# ---- templates from the worked solution -------------------------------------------------
def test_template_read_from_worked_solution_and_variants_are_right():
    tpl, why = qv.build(FakeQ())
    assert why == '' and tpl['text'] == 'A car speeds up uniformly from {s0} m/s to {s1} m/s in {s2} s. Find its acceleration.'
    assert not qv.verify(tpl, FakeQ())
    seen = set()
    for seed in range(1, 40):
        v = qv.make(tpl, seed)
        assert v is not None
        nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', v['text'])]
        u, vv, t = nums
        want = (vv - u) / t
        opts = dict(v['options'])
        assert sorted(opts) == ['A', 'B', 'C', 'D'] and len(set(opts.values())) == 4
        assert abs(float(opts[v['correct']].split()[0]) - want) < 0.51       # the key is the formula's answer
        assert qv.letter_for(tpl, seed) == v['correct']                      # the same seed, the same question
        assert 'Formula:' in v['explain'] and 'Given:' in v['explain'] and str(int(vv)) in v['explain']
        seen.add(v['text'])
    assert len(seen) > 20                                                    # really different numbers


def test_template_refused_when_unsafe():
    assert qv.build(FakeQ(key='C'))[1] == "the formula doesn't give the marked answer"
    assert qv.build(FakeQ(image_url='/x.png'))[1] == 'has a picture or passage'
    assert qv.build(FakeQ(explanation='Just reason it out.'))[1].startswith('no Formula')
    assert qv.build(FakeQ(options=[('A', 'north'), ('B', '4 m/s²'), ('C', 'east'), ('D', 'west')]))[1] == \
        'options are not all plain numbers'
    two = TEXT.replace('in 5 s', 'in 10 s')                                  # 10 now appears twice
    assert qv.build(FakeQ(text=two, explanation=EXPLAIN.replace('t = 5', 't = 10'),
                          options=[('A', '1 m/s²'), ('B', '2 m/s²'), ('C', '3 m/s²'), ('D', '4 m/s²')]))[1] == \
        'a number appears more than once in the question'


def test_unknown_inside_the_formula_is_solved_and_constants_stay():
    ex = ('[b]Formula:[/b] \\(P = \\rho g h\\)[br][b]Given:[/b][ul][*]\\(P = 102000\\ \\text{Pa}\\)'
          '[*]\\(\\rho = 2600\\ \\text{kg/m}^{3}\\)[*]\\(g = 10\\ \\text{m/s}^{2}\\)[/ul][b]Find:[/b] \\(h\\)[br]'
          '[b]Solution:[/b][br]x[br][b]Answer:[/b] 3.92 m')
    q = FakeQ(text='What length of liquid supports a pressure of 102000 Pa if its density is 2600 kg/m³? [g = 10 m/s²]',
              explanation=ex, options=[('A', '0.75 m'), ('B', '0.76 m'), ('C', '3.92 m'), ('D', '39.23 m')], key='C')
    tpl, why = qv.build(q)
    assert why == '' and tpl['solve'] and '[g = 10 m/s²]' in tpl['text']             # g is not changed
    v = qv.make(tpl, 7)
    p, rho = [float(x) for x in re.findall(r'\d+', v['text'])[:2]]
    assert abs(float(dict(v['options'])[v['correct']].split()[0]) - p / (rho * 10)) < 0.006
    assert 'make \\(h\\) the subject' in v['explain']


def test_staff_template_by_hand():
    q = FakeQ(explanation='See the notes.')
    tpl, why = qv.build_from_parts(q, 'a = \\frac{v - u}{t}', 'u = 10\\ \\text{m/s}\nv = 30\\ \\text{m/s}\nt = 5\\ \\text{s}', 'a')
    assert why == '' and tpl['expr']
    assert qv.build_from_parts(q, 'a = \\frac{v + u}{t}', 'u = 10\nv = 30\nt = 5', 'a')[1] == \
        "the formula doesn't give the marked answer"
    assert qv.parts(tpl)['givens'].splitlines()[0] == 'u = 10 \\text{m/s}'


def test_formula_evaluator_is_arithmetic_only():
    assert qv.evaluate('s0 * 2 + sqrt(s1)', {'s0': 3, 's1': 16}) == 10
    assert abs(qv.evaluate('sin(s0)', {'s0': 30}) - 0.5) < 1e-9                         # degrees
    for bad in ("__import__('os')", 's0.__class__', '[1][0]', 'open("x")', 'lambda: 1'):
        assert qv.evaluate(bad, {'s0': 1}) is None
    t = time.time()
    assert qv.evaluate('9 ** 9 ** 9', {}) is None and time.time() - t < 1             # no runaway powers
    assert qv.to_expr('\\frac{v-u}{t}', {'v': 's0', 'u': 's1', 't': 's2'}) == '((s0-s1)/(s2))'
    assert qv.to_expr('2\\pi r', {'r': 's0'}) == '2*pi*s0'
    assert qv.to_expr('m y', {'m': 's0'}) is None                                      # a letter we don't know


# ---- served to a student who has seen the question, marked on the server ----------------------
@pytest.fixture()
def calc(app, four):
    c, sids, stid = four
    with app.app_context():
        q = MockJAMBQuestion(subject_id=sids[2], question_text=TEXT, option_a='2 m/s²', option_b='4 m/s²',
                             option_c='6 m/s²', option_d='8 m/s²', correct_option='B', marks=1, exam_body='JAMB',
                             topic='T1', exam_year='2021', explanation=EXPLAIN)
        db.session.add(q)
        db.session.commit()
        qv.save(q, qv.build(q)[0])
        db.session.commit()
        qid = q.id
        assert qv.template_for(qid) is None                      # waits for a teacher
        assert qv.approve([qid]) == 1
    yield c, sids, stid, qid
    with app.app_context():
        QuestionVariantAnswer.query.filter_by(student_id=stid).delete()
        QuestionTemplate.query.filter_by(question_id=qid).delete()
        db.session.commit()


def _seen(app, stid, sid, qid, n=1, ok=True, days_ago=10):
    with app.app_context():
        for k in range(n):
            db.session.add(StudyAnswer(student_id=stid, question_id=qid, subject_id=sid, selected='B', is_correct=ok,
                                       mode='practice', created_at=datetime.datetime.now() - datetime.timedelta(days=days_ago, minutes=k)))
        db.session.commit()


def test_variant_only_after_seen_and_marked_against_its_own_key(app, calc):
    c, sids, stid, qid = calc
    from utils import study
    with app.app_context():
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        it = study.serialize([q], st, variants=True)[0]
        assert 'variant' not in it                                                   # first time: the real question
    _seen(app, stid, sids[2], qid)
    with app.app_context():
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        assert 'variant' not in study.serialize([q], st)[0]                            # only where asked for
        it = study.serialize([q], st, variants=True, rng=random.Random(5))[0]
        seed, key = it['variant'], it['correct']
        assert it['variant_note'] and '10 m/s to 30 m/s' not in it['html'] and it['year'] == ''
        assert key == qv.letter_for(qv.template_for(qid), seed)
    page = c.get('/exam/mock-jamb/study/%d/go?mode=practice&pick=all&n=20' % sids[2])
    assert page.status_code in (200, 302)
    tok = 'tok'
    wrong = next(L for L in 'ABCD' if L != key)
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': key, 'variant': seed},
               headers={'X-CSRFToken': tok, 'X-Requested-With': 'fetch'}).get_json()
    assert r['correct'] is True and r['key'] == key
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': wrong, 'variant': seed},
               headers={'X-CSRFToken': tok, 'X-Requested-With': 'fetch'}).get_json()
    assert r['correct'] is False and r['key'] == key
    with app.app_context():
        rows = QuestionVariantAnswer.query.filter_by(student_id=stid, question_id=qid).all()
        assert len(rows) == 2 and all(x.answer_id and x.seed == seed for x in rows)
        assert {x.answer_id for x in rows} <= sf.variant_ids(db.session.get(Student, stid))


def test_app_gets_variants_only_when_it_says_it_can(app, client, calc):
    _c, sids, stid, qid = calc
    _seen(app, stid, sids[2], qid)
    tok = _tok(app, client, stid)
    items = client.get('/api/v1/study/subjects/%d/questions?mode=practice&pick=all&n=60' % sids[2], headers=_h(tok)).get_json()['items']
    assert not any(x.get('variant') for x in items)                                  # an older app
    h = dict(_h(tok), **{'X-Study-Variants': '1'})
    items = client.get('/api/v1/study/subjects/%d/questions?mode=practice&pick=all&n=60' % sids[2], headers=h).get_json()['items']
    it = next(x for x in items if x['id'] == qid)
    assert it['variant'] and it['correct']
    r = client.post('/api/v1/study/answer', headers=h, json={'qid': qid, 'selected': it['correct'], 'variant': it['variant']}).get_json()
    assert r['correct'] is True and r['key'] == it['correct']
    r = client.post('/api/v1/study/submit', headers=h, json={'answers': [{'qid': qid, 'selected': it['correct'], 'variant': it['variant']}]}).get_json()
    assert r['results'][str(qid)]['correct'] is True


def test_staff_page_builds_and_switches_off(app, auth_client, calc):
    _c, sids, _stid, qid = calc
    page = auth_client.get('/mock-jamb/study/variants?subject_id=%d' % sids[2])
    assert page.status_code == 200 and 'New numbers for seen questions' in page.get_data(as_text=True)
    with auth_client.session_transaction() as s:
        tok = s.get('_csrf_token')
    with app.app_context():
        QuestionTemplate.query.filter_by(question_id=qid).delete()
        db.session.commit()
    r = auth_client.post('/mock-jamb/study/variants/build', data={'subject_id': sids[2], '_csrf_token': tok})
    assert r.status_code == 302
    with app.app_context():
        assert qv.template_for(qid) is None                                          # found, but waiting
    page = auth_client.get('/mock-jamb/study/variants?subject_id=%d&show=pending' % sids[2]).get_data(as_text=True)
    assert 'waiting for approval' in page and 'Example with new numbers' in page
    auth_client.post('/mock-jamb/study/variants/approve', data={'subject_id': sids[2], 'question_id': qid, '_csrf_token': tok})
    with app.app_context():
        assert qv.template_for(qid) is not None                                      # approved: in use
    one = auth_client.get('/mock-jamb/study/variants/%d' % qid).get_data(as_text=True)
    assert 'What students see' in one and 'Fix the formula' in one
    auth_client.post('/mock-jamb/study/variants/%d' % qid, data={'action': 'off', '_csrf_token': tok})
    with app.app_context():
        assert qv.template_for(qid) is None                                          # switched off: not used


# ---- repeats count less; "remembering?" -------------------------------------------------------
def test_repeats_count_less_and_memorised_flag():
    assert [sf.weight(n) for n in (1, 2, 3, 4, 5, 9)] == [1.0, 0.75, 0.5, 0.35, 0.2, 0.2]
    assert sf.weight(6, variant=True) == 1.0
    rows = []
    for q in range(1, 5):                     # four questions, first tries all wrong
        rows.append(('T', q, False, 30, None))
    for k in range(3):                        # then the same ones again and again, right
        for q in range(1, 5):
            rows.append(('T', q, True, 30, None))
    t = sf.tally(rows)['T']
    assert t.fresh() == 0 and t.repeat() == 100 and t.memorised()
    assert t.accuracy() == 62                                                        # not 75% as a plain count
    fast = sf.tally([('T', 1, True, 2, None), ('T', 2, True, 30, None)])['T']
    assert fast.accuracy() == 75                                                     # a 2-second right answer counts half
    var = sf.tally([('T', 1, False, 30, None), ('T', 1, True, 30, 77), ('T', 1, True, 30, 78)], {77, 78})['T']
    assert var.fresh() == 67 and var.repeat() is None                                # variants are fresh tries


def test_topic_stats_show_remembering(app, four):
    c, sids, stid = four
    sid = sids[1]
    with app.app_context():
        qs = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1').order_by(MockJAMBQuestion.id)][:4]
    for q in qs:
        _seen(app, stid, sid, q, 1, ok=False, days_ago=20)
    for q in qs:
        _seen(app, stid, sid, q, 3, ok=True, days_ago=5)
    from utils import study
    with app.app_context():
        st = db.session.get(Student, stid)
        r = next(x for x in study.topic_stats(st, sid) if x['topic'] == 'T1')
        assert r['memorised'] and r['fresh'] == 0 and r['repeat'] == 100 and r['tried'] == 16
        assert sf.memorised_report(st)[0]['topic'] == 'T1'
    page = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
    assert 'Remembering answers, not the method?' in page and 'remembering?' in page


# ---- resting right answers; fresh checks ---------------------------------------------------------
def test_right_answers_rest_and_come_back(app, four):
    _c, sids, stid = four
    sid = sids[1]
    with app.app_context():
        ids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid).order_by(MockJAMBQuestion.id)]
    _seen(app, stid, sid, ids[0], 1, ok=True, days_ago=1)        # right yesterday: rests 3 days
    _seen(app, stid, sid, ids[1], 1, ok=True, days_ago=5)        # right 5 days ago: rested enough
    _seen(app, stid, sid, ids[2], 1, ok=False, days_ago=1)       # wrong: never rests
    with app.app_context():
        st = db.session.get(Student, stid)
        rest = sf.resting_ids(st, sid)
        assert ids[0] in rest and ids[1] not in rest and ids[2] not in rest
        assert sf.rest_last([ids[0], ids[1], ids[2]], rest) == [ids[1], ids[2], ids[0]]
        from utils import study
        for _ in range(5):                                       # 9 of 10 can fill a set of 9
            got = [q.id for q in study.build_set(st, sid, n=9, pick='all', rng=random.Random(_))]
            assert ids[0] not in got
        got = [q.id for q in study.build_set(st, sid, n=10, pick='all')]
        assert ids[0] in got                                     # nothing else left: it comes back


def test_learn_in_steps_ignores_remembered_right_answers(app, four):
    _c, sids, stid = four
    from utils import topic_steps as ts
    with app.app_context():
        ids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sids[1]).order_by(MockJAMBQuestion.id)]
    _seen(app, stid, sids[1], ids[0], 3, ok=True)
    with app.app_context():
        st = db.session.get(Student, stid)
        tries = ts._latest_ids(st, ids)
        assert [t[1] for t in tries] == [False, True, True]       # newest first: the 3rd right doesn't count
        assert all(t[1] for t in ts._latest_ids(st, ids[:1]))     # but with nothing fresh left it does


def test_shuffled_options_everywhere():
    """Options are shuffled for every set; the only places that don't are a
    teacher's preview and the novel list for old apps."""
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    off = []
    for p in list((root / 'routes').rglob('*.py')) + list((root / 'utils').rglob('*.py')):
        for m in re.finditer(r'serialize\([^)]*shuffle_options=False', p.read_text()):
            off.append(p.relative_to(root).as_posix())
    assert sorted(off) == ['utils/study_work.py']


def test_wrong_options_are_the_questions_own_mistakes_with_new_numbers():
    """The original's wrong options come from slips (here: leaving out v, and
    adding instead of subtracting); each variant's wrong options are the same
    slips worked with the new numbers, and the solution names them."""
    q = FakeQ(options=[('A', '2 m/s²'), ('B', '4 m/s²'), ('C', '8 m/s²'), ('D', '9 m/s²')])
    tpl, why = qv.build(q)
    labels = [l for _e, l in tpl['slips']]
    assert why == '' and 'adding instead of subtracting' in labels and any(l.startswith('leaving out') for l in labels)
    for seed in range(1, 15):
        v = qv.make(tpl, seed)
        u, vv, t = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', v['text'])]
        vals = {float(x.split()[0]) for _L, x in v['options']}
        assert round((vv + u) / t) in vals and round(u / t) in vals or round(u / t) == round((vv - u) / t)
        assert 'Adding instead of subtracting gives' in v['explain']


def test_new_numbers_follow_common_sense():
    """Order kept ("from 10 to 30" never becomes 30 to 10), percentages at
    most 100, angles in range, fractions stay at most 1."""
    syms = {'s0': {'tex': 'u', 'value': 10, 'dec': 0, 'unit': 'm/s', 'var': True},
            's1': {'tex': 'v', 'value': 30, 'dec': 0, 'unit': 'm/s', 'var': True}}
    assert qv.sensible(syms, {'s0': 12, 's1': 40}) and not qv.sensible(syms, {'s0': 40, 's1': 12})
    pct = {'s0': {'tex': 'e', 'value': 80, 'dec': 0, 'unit': '\\%', 'var': True}}
    assert qv.sensible(pct, {'s0': 95}) and not qv.sensible(pct, {'s0': 120})
    ang = {'s0': {'tex': '\\theta', 'value': 30, 'dec': 0, 'unit': '^{\\circ}', 'var': True}}
    assert qv.sensible(ang, {'s0': 60}) and not qv.sensible(ang, {'s0': 100})
    frac = {'s0': {'tex': 'k', 'value': 0.8, 'dec': 1, 'unit': '', 'var': True}}
    assert not qv.sensible(frac, {'s0': 1.2})
    tpl, _ = qv.build(FakeQ())
    for seed in range(1, 30):                     # the car always speeds up
        u, v, _t = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', qv.make(tpl, seed)['text'])]
        assert u < v


def test_percentage_changes_and_never_the_same_answer():
    """Numbers can move by a percentage (+20%, -10% ...), rounded to whole
    numbers; and a new-number question never keeps the original answer."""
    s = {'value': 30, 'dec': 0}
    assert qv._by_percent(s, 20) == 36 and qv._by_percent(s, -10) == 27 and qv._by_percent(s, 25) == 38
    assert qv._by_percent({'value': 2.5, 'dec': 1}, 20) == 3.0
    tpl, _ = qv.build(FakeQ())
    for seed in range(1, 40):
        v = qv.make(tpl, seed)
        assert v['options'][[L for L, _t in v['options']].index(v['correct'])][1].split()[0] != '4'


def test_staff_app_sees_examples_and_approves(app, client, calc):
    """The staff app's New numbers screen: waiting examples with the right
    answer marked, approve from the phone, and the Study area count."""
    import inspect
    from tests.test_api_v1_staff import school as _school, _sign_in, _h
    _c, sids, _stid, qid = calc
    gen = inspect.unwrap(_school)(app)
    next(gen)
    try:
        with app.app_context():
            QuestionTemplate.query.filter_by(question_id=qid).update({'status': 'pending'})
            db.session.commit()
        tok = _sign_in(client, 'sapp_admin')
        home = client.get('/api/v1/staff/site/mock-jamb/study', headers=_h(tok)).get_json()
        assert home['variants_waiting'] >= 1
        d = client.get('/api/v1/staff/site/mock-jamb/study/variants?subject_id=%d&show=pending' % sids[2], headers=_h(tok)).get_json()
        assert 'rows' in d, sorted(d)
        row = [r for r in d['rows'] if r['row']['question_id'] == qid][0]
        assert row['row']['status'] == 'pending' and row['sample']['correct'] in 'ABCD' and row['sample']['options']
        assert d['counts']['pending'] >= 1
        r = client.post('/api/v1/staff/site/mock-jamb/study/variants/approve', headers=_h(tok),
                        data={'subject_id': sids[2], 'question_id': qid, 'show': 'pending'})
        assert r.status_code < 400, r.get_data(as_text=True)[:300]
        with app.app_context():
            assert qv.template_for(qid) is not None
        client.post('/api/v1/staff/site/mock-jamb/study/variants/%d' % qid, headers=_h(tok), data={'action': 'off'})
        with app.app_context():
            assert qv.template_for(qid) is None
    finally:
        next(gen, None)


def test_approval_page_has_20_per_page(app, auth_client, calc):
    """45 waiting templates: pages of 20, 20 and 5, on the website and in the app data."""
    _c, sids, _stid, qid = calc
    with app.app_context():
        base = db.session.get(QuestionTemplate, QuestionTemplate.query.filter_by(question_id=qid).first().id)
        made = []
        for i in range(44):
            q = MockJAMBQuestion(subject_id=sids[2], question_text=TEXT + ' (%d)' % i, option_a='2', option_b='4',
                                 option_c='6', option_d='8', correct_option='B', marks=1, exam_body='JAMB')
            db.session.add(q); db.session.flush()
            db.session.add(QuestionTemplate(question_id=q.id, subject_id=sids[2], data=base.data, source='auto', status='pending'))
            made.append(q.id)
        base.status = 'pending'
        db.session.commit()
    try:
        p1 = auth_client.get('/mock-jamb/study/variants?subject_id=%d&show=pending' % sids[2]).get_data(as_text=True)
        assert p1.count('name="question_id"') == 20 and 'Page 1 of 3' in p1 and '1–20 of 45' in p1
        p3 = auth_client.get('/mock-jamb/study/variants?subject_id=%d&show=pending&page=3' % sids[2]).get_data(as_text=True)
        assert p3.count('name="question_id"') == 5 and 'Page 3 of 3' in p3
        big = auth_client.get('/mock-jamb/study/variants?subject_id=%d&show=pending&page=99' % sids[2]).get_data(as_text=True)
        assert 'Page 3 of 3' in big                                   # past the end: the last page
    finally:
        with app.app_context():
            QuestionTemplate.query.filter(QuestionTemplate.question_id.in_(made)).delete(synchronize_session=False)
            MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(made)).delete(synchronize_session=False)
            db.session.commit()


def test_copy_gives_only_the_question_and_options(app, auth_client, client, calc):
    import inspect
    from tests.test_api_v1_staff import school as _school, _sign_in, _h
    _c, sids, _stid, qid = calc
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        tpl = qv.template_for(qid)
        sample = qv.make(tpl, qv.SAMPLE_SEEDS[0])
        text = qv.copy_text(q, sample, 'ok')
        lines = text.split('\n')
        assert lines[0] == sample['text'] and lines[1:] == ['%s. %s' % (L, t) for L, t in sample['options']]
        assert 'Answer' not in text and '#%d' % qid not in text and 'Worked' not in text
        plain = qv.copy_text(q)
        assert plain.split('\n')[1:] == ['A. 2 m/s²', 'B. 4 m/s²', 'C. 6 m/s²', 'D. 8 m/s²']
    page = auth_client.get('/mock-jamb/study/variants?subject_id=%d' % sids[2]).get_data(as_text=True)
    assert 'Copy all on this page' in page and 'data-qv-copy' in page and '> Edit</a>' in page
    one = auth_client.get('/mock-jamb/study/variants/%d' % qid).get_data(as_text=True)
    assert 'id="qvCopy"' in one
    gen = inspect.unwrap(_school)(app)
    next(gen)
    try:
        tok = _sign_in(client, 'sapp_admin')
        d = client.get('/api/v1/staff/site/mock-jamb/study/variants?subject_id=%d' % sids[2], headers=_h(tok)).get_json()
        row = [r for r in d['rows'] if r['row']['question_id'] == qid][0]
        assert row['copy'].split('\n')[0] == row['sample']['text']
        e = client.get('/api/v1/staff/site/mock-jamb/study/variants/%d' % qid, headers=_h(tok)).get_json()
        assert e['copy'] and e['q_options'][1] == ['B', '4 m/s²'] and len(e['samples']) >= 1 and 'formula' in e['form']
    finally:
        next(gen, None)


def test_editing_the_bank_question_rebuilds_its_new_numbers(app, auth_client, calc):
    import json as _json
    _c, sids, _stid, qid = calc
    page = auth_client.get('/mock-jamb/study/variants/%d' % qid).get_data(as_text=True)
    assert 'Edit in question bank' in page and '/mock-jamb/bank/question/%d/edit?next=' % qid in page
    back = '/mock-jamb/study/variants/%d' % qid
    form = auth_client.get('/mock-jamb/bank/question/%d/edit?next=%s' % (qid, back)).get_data(as_text=True)
    assert 'name="next" value="%s"' % back in form
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', form).group(1)
    base = {'_csrf_token': tok, 'next': back, 'option_a': '2 m/s²', 'option_b': '4 m/s²', 'option_c': '6 m/s²',
            'option_d': '8 m/s²', 'correct_option': 'B', 'exam_body': 'JAMB', 'exam_year': '2021', 'explanation': EXPLAIN}
    # reworded: the template follows the new wording and waits for approval again
    r = auth_client.post('/mock-jamb/bank/question/%d/edit' % qid, data=dict(base, question_text=TEXT.replace('A car', 'A lorry')))
    assert r.status_code == 302 and r.headers['Location'].endswith(back)
    with app.app_context():
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        assert row.status == 'pending' and 'A lorry' in _json.loads(row.data)['text']
        assert qv.template_for(qid) is None                          # students don't get it until approved
    # an edit the formula no longer fits: new numbers switch off for it
    r = auth_client.post('/mock-jamb/bank/question/%d/edit' % qid, data=dict(base, question_text=TEXT, correct_option='C'))
    with app.app_context():
        assert QuestionTemplate.query.filter_by(question_id=qid).first().status == 'off'
    assert 'switched off' in auth_client.get(back).get_data(as_text=True)


def test_edit_page_preview_shows_examples_without_saving(app, auth_client, calc):
    import json as _json
    _c, sids, _stid, qid = calc
    url = '/mock-jamb/study/variants/%d' % qid
    page = auth_client.get(url).get_data(as_text=True)
    assert 'What students see' in page and 'Change in each example' in page and 'Stay as they are' in page
    assert 'Examples look wrong? Fix the formula' in page and 'value="preview"' in page
    with app.app_context():
        before = QuestionTemplate.query.filter_by(question_id=qid).first().data
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', page).group(1)
    good = {'formula': 'a = \\frac{v - u}{t}', 'givens': 'u = 10\\ \\text{m/s}\nv = 30\\ \\text{m/s}\nt = 5\\ \\text{s}', 'find': 'a'}
    r = auth_client.post(url, data=dict(good, _csrf_token=tok, action='preview')).get_data(as_text=True)
    assert 'Preview — not saved yet' in r and r.count('class="qv-ex"') >= 4          # 3 current + preview ones
    bad = dict(good, formula='a = v + u')
    r = auth_client.post(url, data=dict(bad, _csrf_token=tok, action='preview')).get_data(as_text=True)
    assert "This formula can't be used" in r
    with app.app_context():
        assert QuestionTemplate.query.filter_by(question_id=qid).first().data == before   # nothing saved
    # the staff app previews with a GET
    from urllib.parse import urlencode
    from tests.test_api_v1_staff import school as _school, _sign_in, _h
    import inspect
    gen = inspect.unwrap(_school)(app); next(gen)
    try:
        client = app.test_client()
        tk = _sign_in(client, 'sapp_admin')
        d = client.get('/api/v1/staff/site' + url + '?' + urlencode(dict(good, preview=1)), headers=_h(tk)).get_json()
        assert d['preview']['ok'] and len(d['preview']['samples']) == 3 and d['preview']['numbers']['changes']
        assert d['numbers']['changes'][0]['text'] and d['formula_html']
    finally:
        next(gen, None)


def test_worked_out_value_not_in_question_blocks_new_numbers():
    # the half-life question: the mass left (62.5 g) is worked out, not printed;
    # it must not stay fixed while the starting mass changes
    text = ('The half-life of a radioactive substance is 10 hours. If at some instance, the sample has a mass of 500 g, '
            'calculate the time it will take \\(\\frac{7}{8}\\) of the sample to decay')
    ex = ('[b]Formula:[/b] \\(t = T \\frac{\\log(N_0 / N)}{\\log 2}\\)[br][b]Given:[/b][ul][*]\\(T = 10\\ \\text{hours}\\)'
          '[*]\\(N_0 = 500\\ \\text{g}\\)[*]\\(N = 62.5\\ \\text{g}\\)[/ul][b]Find:[/b] \\(t\\)[br][b]Answer:[/b] 30 hours')
    q = FakeQ(text=text, explanation=ex, options=[('A', '10 hours'), ('B', '30 hours'), ('C', '20 hours'), ('D', '3 hours')], key='B')
    tpl, why = qv.build(q)
    assert tpl is None and 'N = 62.5' in why and 'not in the question' in why
    # a value printed in another unit (200 g -> 0.2 kg) is fine: it stays as printed
    stone = ('A stone of mass 200 g attached to a string is made to revolve in a vertical circle of radius 1.5 m at a '
             'steady speed of 5 m/s. Calculate the tension in the string at the bottom of the circle.')
    ex2 = ('[b]Formula:[/b] \\(T = mg + \\frac{mv^{2}}{r}\\)[br][b]Given:[/b][ul][*]\\(m = 0.2\\ \\text{kg}\\)'
           '[*]\\(v = 5\\ \\text{m/s}\\)[*]\\(r = 1.5\\ \\text{m}\\)[*]\\(g = 9.8\\ \\text{m/s}^{2}\\)[/ul][b]Find:[/b] \\(T\\)'
           '[br][b]Answer:[/b] 5.3 N')
    tpl2, why2 = qv.build(FakeQ(text=stone, explanation=ex2, options=[('A', '5.3 N'), ('B', '3.3 N'), ('C', '2.0 N'), ('D', '1.3 N')], key='A'))
    assert tpl2 is not None, why2
    v = qv.make(tpl2, 11)
    r, sp = [float(x) for x in re.findall(r'radius ([\d.]+) m at a steady speed of ([\d.]+)', v['text'])[0]]
    right = dict(v['options'])[v['correct']]
    assert abs(float(right.split()[0]) - round(0.2 * 9.8 + 0.2 * sp * sp / r, 1)) < 1e-9


def test_saved_templates_breaking_the_rule_are_switched_off(app, calc):
    import json as _json
    _c, sids, _stid, qid = calc
    with app.app_context():
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        tpl = _json.loads(row.data)
        tpl['v'] = 1
        k = next(iter(tpl['syms']))
        tpl['syms'][k]['var'] = False
        tpl['syms'][k]['value'] = 77.7                           # a fixed value the question doesn't print
        row.data, row.status = _json.dumps(tpl), 'ok'
        db.session.commit()
        qv._RECHECKED.clear()
        assert qv.template_for(qid) is None
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        assert row.status == 'off' and _json.loads(row.data)['v'] == qv.VERSION


def test_report_on_new_numbers_keeps_what_was_seen_and_takes_them_out(app, auth_client, calc):
    from models import QuestionReport, QuestionReportVariant
    from utils import study, study_work
    c, sids, stid, qid = calc
    _seen(app, stid, sids[2], qid)
    with app.app_context():
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        it = study.serialize([q], st, variants=True, rng=random.Random(7))[0]
        wrong = next(L for L, _t in it['options'] if L != it['correct'])
        study.record(st, q, selected=wrong, mode='practice', variant=it['variant'])
        db.session.commit()
        # the app doesn't say which version: found from the last answer
        rep = study_work.report(st, q, 'wrong_answer', 'the answer is not there')
        db.session.commit()
        saw = QuestionReportVariant.query.filter_by(report_id=rep.id).first()
        assert saw is not None and _json_loads(saw.shown)['selected'] == wrong
        assert qv.template_for(qid) is None                                    # out of use at once
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        assert row.status == 'check' and 'reported' in qv.check_why(row)
    page = auth_client.get('/mock-jamb/bank/reports').get_data(as_text=True)
    assert 'They saw it with new numbers' in page and 'they picked' in page and 'Check its new numbers' in page
    lst = auth_client.get('/mock-jamb/study/variants?subject_id=%d&show=check' % sids[2]).get_data(as_text=True)
    assert 'Taken out of use' in lst and 'needs another look' in lst
    one = auth_client.get('/mock-jamb/study/variants/%d' % qid).get_data(as_text=True)
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', one).group(1)
    assert 'Taken out of use' in one and 'value="approve"' in one
    auth_client.post('/mock-jamb/study/variants/%d' % qid, data={'action': 'approve', '_csrf_token': tok})
    with app.app_context():
        assert qv.template_for(qid) is not None and 'check_why' not in qv.template_for(qid)
        QuestionReportVariant.query.delete()
        QuestionReport.query.filter_by(question_id=qid).delete()
        StudyAnswer.query.filter_by(question_id=qid).delete()
        db.session.commit()


def _json_loads(s):
    import json as _j
    return _j.loads(s)


def test_new_numbers_answered_wrong_far_more_often_are_taken_out(app, calc):
    from utils import study
    c, sids, stid, qid = calc
    _seen(app, stid, sids[2], qid, n=6, ok=True, days_ago=20)                 # own numbers: right every time
    with app.app_context():
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        for k in range(qv.WATCH_MIN):
            it = study.serialize([q], st, variants=True, rng=random.Random(100 + k))[0]
            wrong = next(L for L, _t in it['options'] if L != it['correct'])
            assert qv.template_for(qid) is not None
            study.record(st, q, selected=wrong, mode='practice', variant=it['variant'])
            db.session.commit()
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        assert row.status == 'check' and 'right only 0%' in qv.check_why(row) and '100%' in qv.check_why(row)
        StudyAnswer.query.filter_by(question_id=qid).delete()
        db.session.commit()


def test_staff_app_gets_the_reason_and_what_was_seen(app, calc):
    from tests.test_api_v1_staff import school as _school, _sign_in, _h
    import inspect
    c, sids, stid, qid = calc
    with app.app_context():
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        qv.put_aside(row, 'A student reported the answer as wrong.')
        db.session.commit()
    gen = inspect.unwrap(_school)(app); next(gen)
    try:
        client = app.test_client()
        tk = _sign_in(client, 'sapp_admin')
        d = client.get('/api/v1/staff/site/mock-jamb/study/variants/%d' % qid, headers=_h(tk)).get_json()
        assert d['check_why'].startswith('A student reported')
        d = client.get('/api/v1/staff/site/mock-jamb/study/variants?subject_id=%d&show=check' % sids[2], headers=_h(tk)).get_json()
        assert d['rows'][0]['row']['why'] and d['counts']['check'] == 1
        d = client.get('/api/v1/staff/site/mock-jamb/bank/reports', headers=_h(tk)).get_json()
        assert 'shown' in d
    finally:
        next(gen, None)


def test_units_with_powers_are_read_and_edits_rebuild_on_the_page(app, auth_client, calc):
    assert qv.option_number('10ms^{-1}') == (10.0, 0, '', 'ms^{-1}')
    assert qv.option_number('\\(4\\ \\text{m s}^{-2}\\)')[0] == 4.0
    assert qv.option_number('2^{3}') is None
    c, sids, stid, qid = calc
    url = '/mock-jamb/study/variants/%d' % qid
    first = auth_client.get(url).get_data(as_text=True)
    assert 'was edited since' not in first                                    # nothing changed: approved stays approved
    with app.app_context():
        assert QuestionTemplate.query.filter_by(question_id=qid).first().status == 'ok'
        q = db.session.get(MockJAMBQuestion, qid)
        q.option_a, q.option_b, q.option_c, q.option_d = ['%d ms^{-2}' % n for n in (2, 4, 6, 8)]
        db.session.commit()                                                   # edited elsewhere, follow_edit not run
    page = auth_client.get(url).get_data(as_text=True)
    assert 'was edited since' in page and 'wait for approval' in page
    assert 'ms^{-2}' in page and 'ms^{-1}' not in page
    with app.app_context():
        assert QuestionTemplate.query.filter_by(question_id=qid).first().status == 'pending'
    again = auth_client.get(url).get_data(as_text=True)
    assert 'was edited since' not in again                                    # said once


def test_stated_g_in_brackets_with_a_power_stays_and_powers_are_not_numbers():
    text = 'A stone falls from rest for 2 s. Find its speed. [g = 10 m/s\\(^2\\)]'
    ex = ('[b]Formula:[/b] \\(v = gt\\)[br][b]Given:[/b][ul][*]\\(t = 2\\ \\text{s}\\)'
          '[*]\\(g = 10\\ \\text{m/s}^{2}\\)[/ul][b]Find:[/b] \\(v\\)[br][b]Answer:[/b] 20 m/s')
    tpl, why = qv.build(FakeQ(text=text, explanation=ex, options=[('A', '20 m/s'), ('B', '5 m/s'), ('C', '12 m/s'), ('D', '40 m/s')], key='A'))
    assert tpl is not None, why
    for s in qv.SAMPLE_SEEDS[:3]:
        v = qv.make(tpl, s)
        t = float(re.search(r'for ([\d.]+) s', v['text']).group(1))
        assert v['text'].endswith('[g = 10 m/s\\(^2\\)]')                    # g and its power untouched
        assert float(dict(v['options'])[v['correct']].split()[0]) == 10 * t


# ---- LaTeX number forms (utils/num_forms): every new version checked independently ----------------
def _fq(text, formula, givens, find, opts, key):
    ex = '[b]Formula:[/b] \\(%s\\)[br][b]Given:[/b][ul]%s[/ul][b]Find:[/b] \\(%s\\)[br][b]Answer:[/b] x' % (
        formula, ''.join('[*]\\(%s\\)' % g for g in givens), find)
    return FakeQ(text=text, explanation=ex, options=list(zip('ABCD', opts)), key=key)


def _versions(q):
    tpl, why = qv.build(q, 'Physics')
    assert tpl is not None, why
    out = [qv.make(tpl, s) for s in qv.SAMPLE_SEEDS]
    out = [v for v in out if v]
    assert len(out) >= 4
    return out


def _nums(text):
    from utils import num_forms as nf
    return [t['value'] for t in nf.scan(text) if t['ok']]


def _marked(v):
    from utils import num_forms as nf
    return nf.read_option(dict(v['options'])[v['correct']])['value']


def test_forms_scientific_notation_physics():
    import math
    q = _fq('Light of frequency 5 \\times 10^{14} Hz travels in air. Find its wavelength. [c = 3 \\times 10^{8} m/s]',
            '\\lambda = \\frac{c}{f}', ['f = 5 \\times 10^{14}\\ \\text{Hz}', 'c = 3 \\times 10^{8}\\ \\text{m/s}'], '\\lambda',
            ['6 \\times 10^{-7} m', '1.5 \\times 10^{-6} m', '6 \\times 10^{-6} m', '2 \\times 10^{-7} m'], 'A')
    for v in _versions(q):
        f, c = _nums(v['text'])
        assert c == 3e8 and math.isclose(_marked(v), round(c / f / 10 ** math.floor(math.log10(c / f)), 1) * 10 ** math.floor(math.log10(c / f)), rel_tol=1e-9)
        assert all(re.fullmatch(r'\d+(\.\d)? \\times 10\^\{-?\d+\} m', t) for _L, t in v['options'])


def test_forms_fractions_surds_pi_maths():
    import math
    from fractions import Fraction
    q = _fq('Simplify \\frac{1}{2} + \\frac{1}{3}', 'x = a + b', ['a = \\frac{1}{2}', 'b = \\frac{1}{3}'], 'x',
            ['\\frac{5}{6}', '\\frac{2}{5}', '\\frac{1}{6}', '\\frac{1}{5}'], 'A')
    for v in _versions(q):
        a, b = _nums(v['text'])
        assert not a.is_integer() and not b.is_integer()                       # fractions stay fractions
        assert Fraction(_marked(v)).limit_denominator(1000) == Fraction(a).limit_denominator(100) + Fraction(b).limit_denominator(100)
    q = _fq('Find the length of the diagonal of a square of side 3 cm.', 'd = a\\sqrt{2}', ['a = 3\\ \\text{cm}'], 'd',
            ['3\\sqrt{2} cm', '6\\sqrt{2} cm', '\\frac{3\\sqrt{2}}{2} cm', '9\\sqrt{2} cm'], 'A')
    for v in _versions(q):
        (a,) = _nums(v['text'])
        assert math.isclose(_marked(v), a * math.sqrt(2)) and all('\\sqrt{2}' in t for _L, t in v['options'])
    q = _fq('Find the circumference of a circle of radius 7 cm, leaving your answer in terms of \\(\\pi\\).', 'C = 2\\pi r',
            ['r = 7\\ \\text{cm}'], 'C', ['14\\pi cm', '7\\pi cm', '49\\pi cm', '28\\pi cm'], 'A')
    for v in _versions(q):
        r, pi = _nums(v['text'])                                             # "in terms of \\(\\pi\\)" reads as π
        assert math.isclose(pi, math.pi) and math.isclose(_marked(v), 2 * math.pi * r) and dict(v['options'])[v['correct']] == '%d\\pi cm' % (2 * r)


def test_forms_accounting_amounts_with_commas():
    q = _fq('A trader started business with capital of N12,000. Net profit for the year was N3,500 and drawings N1,200. '
            'Find the closing capital.', 'C = A + P - D', ['A = 12000', 'P = 3500', 'D = 1200'], 'C',
            ['N14,300', 'N16,700', 'N13,700', 'N10,300'], 'A')
    for v in _versions(q):
        a, p, d = _nums(v['text'])
        assert _marked(v) == a + p - d
        assert re.search(r'N\d{1,2},\d{3}\.', v['text']) and all(re.fullmatch(r'N\d{1,3}(,\d{3})*', t) for _L, t in v['options'])
    from utils import num_forms as nf
    assert nf.read_option('(1,200)')['value'] == -1200 and nf.read_option('N(1,200)')['value'] == -1200


def test_forms_chemistry_subscripts_and_unit_powers():
    q = _fq('Calculate the amount of CO_{2} in 4.4 g of the gas (molar mass of CO_{2} = 44 g mol^{-1}).', 'n = \\frac{m}{M}',
            ['m = 4.4\\ \\text{g}', 'M = 44\\ \\text{g mol}^{-1}'], 'n', ['0.1 mol', '0.2 mol', '1.0 mol', '10 mol'], 'A')
    for v in _versions(q):
        assert v['text'].count('CO_{2}') == 2 and 'mol^{-1}' in v['text']      # subscripts and powers untouched
        m, mm = _nums(v['text'])
        assert abs(_marked(v) - m / mm) <= 0.05 + 1e-9                           # written to 1 decimal place


def test_forms_misread_or_mixed_options_are_refused():
    base = ('Find the length of the diagonal of a square of side 3 cm.', 'd = a\\sqrt{2}', ['a = 3\\ \\text{cm}'], 'd')
    tpl, why = qv.build(_fq(*base, ['3\\sqrt{2} cm', '2\\sqrt{3} cm', '6\\sqrt{2} cm', '9 cm'], 'A'), 'Physics')
    assert tpl is None and 'not all written the same way' in why                # √2 and √3 mixed: not written alike
    q = _fq('Find the number of molecules in 2 mol of a gas. [L = 6.02*10^23]', 'N = nL', ['n = 2', 'L = 6.02*10^23'], 'N',
            ['1.204*10^24', '3.01*10^23', '6.02*10^23', '1.2*10^23'], 'A')
    assert qv.build(q, 'Chemistry')[0] is None                                   # 10^23 without braces: not read, refused
    from utils import num_forms as nf
    for t in ('2^{3}', 'x^2', 'P1', '1:2', '6.02*10^23'):
        assert nf.read_option(t) is None, t


def test_zero_given_from_rest_is_allowed_and_options_not_padded():
    q = _fq('A ball is released from rest and falls freely. Find the height from which it fell if it hits the ground '
            'at 5.0 m/s. [g = 10 m/s\\(^2\\)]', 'v^2 = u^2 + 2gH',
            ['v = 5.0\\ \\text{m/s}', 'u = 0\\ \\text{m/s}', 'g = 10\\ \\text{m/s}^{2}'], 'H',
            ['1.25 m', '2.5 m', '0.25 m', '12.5 m'], 'A')
    for v in _versions(q):
        speed = _nums(v['text'])[0]
        assert abs(_marked(v) - speed ** 2 / 20) < 1e-9                         # u = 0 stays 0: correct
        assert not any(re.search(r'\.\d*0 m$', t) for _L, t in v['options'])    # 24.2 m, not 24.20 m


# ---- h is a height unless it has Planck's value; a fall stays under the starting height --------------
def _ke_q():
    return FakeQ(text='A body of mass 2 kg is released from a point 100 m above the ground. Calculate its kinetic '
                      'energy 80m from the point of release. [g = 10 m/s\\(^2\\)]', explanation='',
                 options=list(zip('ABCD', ['1600 J', '900 J', '600 J', '200 J'])), key='A')


def test_letters_of_constants_change_unless_they_have_the_constants_value():
    tpl, why = qv.build_from_parts(_ke_q(), 'KE = mgh', 'm = 2 \\text{kg}\ng = 10 \\text{m/s}^{2}\nh = 80 \\text{m}', 'KE')
    assert tpl, why
    n = qv.numbers(tpl)
    assert any(x.startswith('h = 80') for x in n['changes']) and any(x.startswith('g = 10') for x in n['fixed'])
    assert qv.is_constant({'tex': 'h', 'value': 6.63e-34}) and not qv.is_constant({'tex': 'h', 'value': 80})
    assert qv.is_constant({'tex': 'F', 'value': 96500}) and not qv.is_constant({'tex': 'F', 'value': 20})


def test_a_changing_number_stays_on_its_side_of_a_fixed_one():
    tpl, _ = qv.build_from_parts(_ke_q(), 'KE = mgh', 'm = 2 \\text{kg}\ng = 10 \\text{m/s}^{2}\nh = 80 \\text{m}', 'KE')
    seen = 0
    for seed in range(60):
        v = qv.make(tpl, seed)
        if not v:
            continue
        m, start, fall, _g = _nums(v['text'])
        assert fall < start, v['text']                                           # never "104 m" from 100 m up
        assert _marked(v) == m * 10 * fall
        seen += 1
    assert seen >= 10


def test_work_it_out_for_me_checks_every_suggestion_and_retries_with_the_reason():
    import json as _json
    from utils import formula_ai
    calls = []

    def fake(msgs):
        calls.append(msgs)
        if len(calls) == 1:                      # a worked-out value: refused, sent back with why
            return _json.dumps([{'formula': 'KE = mgh', 'givens': ['m = 2 \\text{kg}', 'g = 10', 'h = 20 \\text{m}'], 'find': 'KE'}])
        return 'Here: ' + _json.dumps([{'formula': 'KE = mgh', 'givens': ['m = 2\\ \\text{kg}', 'g = 10', 'h = 80\\ \\text{m}'], 'find': 'KE'}])
    got, why = formula_ai.suggest(_ke_q(), 'Physics', ask=fake)
    assert got and not why and 'h = 80' in got['givens']
    assert len(calls) == 2 and 'refused' in calls[1][-1]['content']                 # told why the first failed
    sent = _json.loads(calls[0][0]['content'].split('Question:\n', 1)[1])
    assert set(sent) == {'question', 'options', 'marked_answer'}                  # only the question goes out
    got, why = formula_ai.suggest(_ke_q(), 'Physics', ask=lambda m: '[]')
    assert got is None and "doesn't look like" in why
    got, why = formula_ai.suggest(_ke_q(), 'Physics', ask=lambda m: (_ for _ in ()).throw(TimeoutError()))
    assert got is None and 'could not be reached' in why


def test_edit_page_work_it_out_button_shows_a_preview_and_saves_nothing(app, auth_client, calc, monkeypatch):
    from utils import formula_ai
    _c, _sids, _stid, qid = calc
    url = '/mock-jamb/study/variants/%d' % qid
    page = auth_client.get(url).get_data(as_text=True)
    assert 'value="suggest"' in page and 'Numbers in the question' in page
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', page).group(1)
    with app.app_context():
        before = QuestionTemplate.query.filter_by(question_id=qid).first().data
    good = {'formula': 'a = \\frac{v - u}{t}', 'givens': 'u = 10\\ \\text{m/s}\nv = 30\\ \\text{m/s}\nt = 5\\ \\text{s}', 'find': 'a'}
    monkeypatch.setattr(formula_ai, 'suggest', lambda q, s: (good, ''))
    r = auth_client.post(url, data={'action': 'suggest', '_csrf_token': tok}).get_data(as_text=True)
    assert 'Worked out for you' in r and 'Preview — not saved yet' in r
    monkeypatch.setattr(formula_ai, 'suggest', lambda q, s: (None, 'no key'))
    r = auth_client.post(url, data={'action': 'suggest', '_csrf_token': tok}).get_data(as_text=True)
    assert "Couldn&#39;t work out a formula: no key" in r or "Couldn't work out a formula: no key" in r
    with app.app_context():
        assert QuestionTemplate.query.filter_by(question_id=qid).first().data == before


def test_numbers_not_in_the_formula_change_too_unless_constants():
    tpl, why = qv.build_from_parts(_ke_q(), 'KE = mgh', 'm = 2 \\text{kg}\ng = 10 \\text{m/s}^{2}\nh = 80 \\text{m}', 'KE')
    assert tpl, why
    assert any('not in the formula' in x for x in qv.numbers(tpl)['changes'])
    starts, seen = set(), 0
    for seed in range(40):
        v = qv.make(tpl, seed)
        if not v:
            continue
        m, start, fall, g = _nums(v['text'])
        assert g == 10 and fall < start and _marked(v) == m * 10 * fall           # [g = 10] stays: a constant
        starts.add(start)
        seen += 1
    assert seen >= 10 and len(starts) >= 3 and starts != {100}                     # "always 100 m" no more
    # a fraction without a unit that the formula doesn't use stays (changing it alone would break t = 3T)
    q = FakeQ(text='The half-life of a radioactive substance is 15 hours. If at some instance, the sample has a mass of '
                   '512 g, calculate the time it will take \\(\\frac{7}{8}\\) of the sample to decay', explanation='',
              options=list(zip('ABCD', ['15 hours', '30 hours', '45 hours', '60 hours'])), key='C')
    tpl, why = qv.build_from_parts(q, 't = 3T', 'T = 15\\ \\text{hours}', 't')
    assert tpl, why
    for v in filter(None, (qv.make(tpl, s) for s in range(20))):
        assert '\\frac{7}{8}' in v['text'] and _marked(v) == 3 * _nums(v['text'])[0]


def test_upgrade_saved_brings_templates_up_to_date_and_keeps_status(app, calc):
    import json as _json
    _c, _sids, _stid, qid = calc
    with app.app_context():
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        old = _json.loads(row.data)
        old['v'] = 1
        old.pop('free', None)
        status = row.status
        row.data = _json.dumps(old)
        db.session.commit()
        qv.upgrade_saved()
        row = QuestionTemplate.query.filter_by(question_id=qid).first()
        new = _json.loads(row.data)
        assert new['v'] == qv.VERSION and 'free' in new and new['expr'] == old['expr'] and row.status == status
        assert qv.upgrade_saved() == 0                                           # a second run changes nothing


# ---- AI help: a switch, and the bulk run for questions the formula reader skipped ----------------
def _ai_q(app, sid, text, opts, key, img=None):
    with app.app_context():
        q = MockJAMBQuestion(subject_id=sid, question_text=text, option_a=opts[0], option_b=opts[1],
                             option_c=opts[2], option_d=opts[3], correct_option=key, image_url=img)
        db.session.add(q)
        db.session.commit()
        # the test database reuses a deleted question's id: drop any template left behind
        QuestionTemplate.query.filter_by(question_id=q.id).delete()
        from models import QuestionAIVersion
        from utils import question_variants as qv
        qv.ensure_table()
        QuestionAIVersion.query.filter_by(question_id=q.id).delete()
        db.session.commit()
        return q.id


def test_ai_switch_candidates_and_bulk_run(app, calc, monkeypatch):
    import json as _json
    from utils import formula_ai
    _c, sids, _stid, _qid = calc
    sid = sids[2]
    good = _ai_q(app, sid, 'A body of mass 2 kg is released from a point 100 m above the ground. Calculate its kinetic '
                           'energy 80m from the point of release. [g = 10 m/s\\(^2\\)]', ['1600 J', '900 J', '600 J', '200 J'], 'A')
    words = _ai_q(app, sid, 'Which of these is a vector?', ['mass', 'speed', 'force', 'time'], 'C')
    pic = _ai_q(app, sid, 'From the graph, find the speed.', ['2 m/s', '4 m/s', '6 m/s', '8 m/s'], 'B', img='/x.png')
    with app.app_context():
        ids = formula_ai.candidates(sid)
        assert good in ids and words not in ids and pic not in ids          # numbers only, no unseen figure
        formula_ai.set_enabled(False)
        assert not formula_ai.enabled()
        assert formula_ai.run_bulk(sid, [good])['stopped'] == 'AI was switched off'
        formula_ai.set_enabled(True)
        reply = _json.dumps([{'formula': 'KE = mgh', 'givens': ['m = 2\\ \\text{kg}', 'g = 10', 'h = 80\\ \\text{m}'], 'find': 'KE'}])
        res = formula_ai.run_bulk(sid, [good], ask=lambda m: reply)
        assert res['made'] == 1
        row = QuestionTemplate.query.filter_by(question_id=good).first()
        assert row.source == 'ai' and row.status == 'pending'                # waits for a teacher
        assert good not in formula_ai.candidates(sid)
        # the key ran out: it stops after a few failures instead of trying them all
        more = [_ai_q(app, sid, 'A car of mass %d kg moves at 10 m/s. Find its kinetic energy.' % m,
                      ['%d J' % (m * 50), '1 J', '2 J', '3 J'], 'A') for m in (3, 4, 5, 6, 7)]

        def down(_m):
            raise TimeoutError()
        res = formula_ai.run_bulk(sid, more, ask=down)
        assert res['tried'] == formula_ai.STOP_AFTER_ERRORS and 'could not be reached' in res['stopped']


def test_ai_pages_switch_and_run(app, auth_client, calc, monkeypatch):
    from utils import formula_ai
    _c, sids, _stid, qid = calc
    page = auth_client.get('/mock-jamb/study/variants?subject_id=%d' % sids[2]).get_data(as_text=True)
    assert 'AI help:' in page
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', page).group(1)
    auth_client.post('/mock-jamb/study/variants/ai', data={'subject_id': sids[2], 'action': 'off', '_csrf_token': tok})
    with app.app_context():
        assert not formula_ai.enabled()
    edit = auth_client.get('/mock-jamb/study/variants/%d' % qid).get_data(as_text=True)
    assert 'value="suggest"' not in edit and 'AI help is switched off' in edit
    r = auth_client.post('/mock-jamb/study/variants/%d' % qid, data={'action': 'suggest', '_csrf_token': tok}).get_data(as_text=True)
    assert 'switched off' in r
    auth_client.post('/mock-jamb/study/variants/ai', data={'subject_id': sids[2], 'action': 'on', '_csrf_token': tok})
    _ai_q(app, sids[2], 'A car of mass 9 kg moves at 10 m/s. Find its kinetic energy.', ['450 J', '1 J', '2 J', '3 J'], 'A')
    monkeypatch.setattr(formula_ai, 'status', lambda: {'on': True, 'ready': True, 'why': ''})
    seen = []
    monkeypatch.setattr(formula_ai, 'run_bulk', lambda sid, ids, job=None, ask=None: seen.append(ids) or
                        {'tried': len(ids), 'made': 1, 'skipped': len(ids) - 1, 'stopped': ''})
    r = auth_client.post('/mock-jamb/study/variants/ai', data={'subject_id': sids[2], 'action': 'run', '_csrf_token': tok},
                         follow_redirects=True).get_data(as_text=True)
    assert seen and 'can now get new numbers' in r, re.findall(r'(AI[^<]{0,120}|No questions[^<]{0,80})', r)


# ---- versions written by AI ----------------------------------------------------------------------
def _fake_ai(versions, solve_letter=None):
    """ask(prompt, what): writes ``versions``; solves by reading the options shown
    and picking the one equal to the version's marked option text."""
    import json as _json

    def ask(prompt, what):
        if what == 'write':
            return _json.dumps(versions)
        if solve_letter:
            return _json.dumps({'answer': solve_letter})
        for v in versions:
            if v['question'] in prompt:
                right = v['options'][v['answer']]
                for line in prompt.splitlines():
                    if len(line) > 3 and line[1:3] == '. ' and line[3:].strip() == right:
                        return _json.dumps({'answer': line[0]})
        return '{}'
    return ask


def test_ai_versions_checked_saved_served_marked(app, calc):
    from utils import ai_versions, study
    from utils import question_variants as qv
    _c, sids, stid, _qid = calc
    sid = sids[2]
    qid = _ai_q(app, sid, 'Which of these quantities is a vector?', ['mass', 'speed', 'force', 'time'], 'C')
    good = {'kind': 'reword', 'question': 'Which one of the following has both size and direction?',
            'options': {'A': 'time', 'B': 'displacement', 'C': 'energy', 'D': 'volume'}, 'answer': 'B',
            'explanation': 'Displacement has direction.'}
    dollar = dict(good, question='A vector costs $5. Which is a vector?')
    same = dict(good, options={'A': 'time', 'B': 'time', 'C': 'energy', 'D': 'volume'})
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        kept, refused, err = ai_versions.write(q, 'Physics', ask=_fake_ai([good, dollar, same]))
        assert not err and len(kept) == 1 and len(refused) == 2
        assert any('$' in r for r in refused) and any('same' in r for r in refused)
        # the two solves must both agree with the marked answer
        k2, r2, _ = ai_versions.write(q, 'Physics', ask=_fake_ai([good], solve_letter='A'))
        assert not k2 and 'two separate solves' in r2[0]
        ai_versions.save(q, kept)
        db.session.commit()
        from models import QuestionAIVersion, Student
        row = QuestionAIVersion.query.filter_by(question_id=qid).one()
        assert row.status == 'pending' and qid not in ai_versions.candidates(sid)
        student = db.session.get(Student, stid)
        # a student who has met the question: nothing until a teacher approves
        study.record(student, q, selected='C')
        db.session.commit()
        items = [{'id': qid, 'html': 'x', 'options': [], 'correct': 'C'}]
        qv.apply_to_items(items, [q], student)
        assert 'variant' not in items[0]
        row.status = 'ok'
        db.session.commit()
        items = [{'id': qid, 'html': 'x', 'options': [], 'correct': 'C'}]
        qv.apply_to_items(items, [q], student)
        assert items[0]['variant'] == -row.id and items[0]['correct'] == 'B'
        assert 'size and direction' in items[0]['html']
        # marked against the version's own answer, and remembered
        assert study.record(student, q, selected='B', variant=-row.id) is True
        assert study.variant_key(q, -row.id) == 'B'
        db.session.commit()
        # another question's version id is not accepted for this one
        other = _ai_q(app, sid, 'Which is a scalar?', ['force', 'mass', 'velocity', 'weight'], 'B')
        assert qv.mark(db.session.get(MockJAMBQuestion, other), -row.id) is None


def test_ai_version_formula_check_and_wrong_answer_report(app, calc):
    from utils import ai_versions
    from utils import question_variants as qv
    _c, sids, stid, _qid = calc
    sid = sids[2]
    qid = _ai_q(app, sid, 'A car of mass 4 kg moves at 10 m/s. Find its kinetic energy.', ['200 J', '40 J', '400 J', '20 J'], 'A')
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        tpl, why = qv.build_from_parts(q, 'KE = \\frac{1}{2} m v^2', 'm = 4\\ \\text{kg}\nv = 10\\ \\text{m/s}', 'KE')
        assert tpl, why
        qv.save(q, tpl, 'staff')
        db.session.commit()
        right = {'kind': 'numbers', 'question': 'A ball of mass 6 kg moves at 10 m/s. Find its kinetic energy.',
                 'options': {'A': '60 J', 'B': '300 J', 'C': '600 J', 'D': '30 J'}, 'answer': 'B',
                 'givens': ['m = 6\\ \\text{kg}', 'v = 10\\ \\text{m/s}'], 'explanation': ''}
        wrong = dict(right, question='A ball of mass 8 kg moves at 10 m/s. Find its kinetic energy.',
                     givens=['m = 8\\ \\text{kg}', 'v = 10\\ \\text{m/s}'])    # marks 300 J: the formula says 400 J
        kept, refused, err = ai_versions.write(q, 'Physics', ask=_fake_ai([right, wrong]))
        assert len(kept) == 1 and 'formula' in kept[0]['checks'] and 'formula check' in refused[0]
        ai_versions.save(q, kept)
        db.session.commit()
        from models import QuestionAIVersion, QuestionReport, Student
        row = QuestionAIVersion.query.filter_by(question_id=qid).one()
        row.status = 'ok'
        db.session.commit()
        student = db.session.get(Student, stid)
        rep = QuestionReport(question_id=qid, student_id=stid, reason='wrong_answer')
        db.session.add(rep)
        db.session.flush()
        qv.note_report(student, q, rep, 'wrong_answer', -row.id)
        db.session.commit()
        assert row.status == 'check'
        assert qv.shown_for_reports([rep.id])[rep.id]['correct'] == 'B'
        assert QuestionTemplate.query.filter_by(question_id=qid).one().status == 'ok'   # the formula stays


def test_ai_versions_page(app, auth_client, calc, monkeypatch):
    from utils import ai_versions, formula_ai
    _c, sids, _stid, _qid = calc
    page = auth_client.get('/mock-jamb/study/versions?subject_id=%d' % sids[2]).get_data(as_text=True)
    assert 'Versions written by AI' in page
    tok = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', page).group(1)
    qid = _ai_q(app, sids[2], 'Which of these quantities is a vector?', ['mass', 'speed', 'force', 'time'], 'C')
    monkeypatch.setattr(formula_ai, 'status', lambda: {'on': True, 'ready': True, 'why': ''})
    good = {'kind': 'reword', 'question': 'Which one of the following has both size and direction?',
            'options': {'A': 'time', 'B': 'displacement', 'C': 'energy', 'D': 'volume'}, 'answer': 'B', 'explanation': ''}
    real = ai_versions.write
    monkeypatch.setattr(ai_versions, 'write', lambda q, name='', ask=None, n=3: real(q, name, ask=_fake_ai([good]), n=n))
    monkeypatch.setattr(ai_versions, 'candidates', lambda sid, limit=3000: [qid])
    r = auth_client.post('/mock-jamb/study/versions', data={'subject_id': sids[2], 'action': 'write', '_csrf_token': tok},
                         follow_redirects=True).get_data(as_text=True)
    assert 'AI wrote 1 versions' in r and 'size and direction' in r
    from models import QuestionAIVersion
    with app.app_context():
        vid = QuestionAIVersion.query.filter_by(question_id=qid).one().id
    auth_client.post('/mock-jamb/study/versions', data={'subject_id': sids[2], 'action': 'approve', 'version_id': vid,
                                                       '_csrf_token': tok})
    with app.app_context():
        assert db.session.get(QuestionAIVersion, vid).status == 'ok'


def test_find_letter_not_in_the_formula_uses_its_left_side():
    """Find m_2 with M = ...: the formula's own left side is what it works out
    (the answer check still has to pass); a find that fits nothing is named."""
    from utils import question_variants as qv

    class Q:
        id, question_type, image_url, passage_id, correct_option = 1, 'objective', None, None, 'B'
        question_text = ('A uniform bar AB of length 100 cm is balanced on a knife-edge which is 60 cm from B by a '
                         'mass of 22 g which hangs at C, 10 cm from A. Calculate the mass of the bar.')
        options = [('A', '133.2g'), ('B', '66.0g'), ('C', '60.0g'), ('D', '22.0g')]
    f = 'M = \\frac{m(L - b - c)}{b - \\frac{L}{2}}'
    g = 'm = 22 \\text{g}\nL = 100 \\text{cm}\nb = 60 \\text{cm}\nc = 10 \\text{cm}'
    tpl, why = qv.build_from_parts(Q, f, g, 'm_{2}')
    assert tpl, why
    assert tpl['find_tex'] == 'M' and not tpl['solve']
    v = qv.make(tpl, qv.SAMPLE_SEEDS[0])
    assert v is not None
    # a wrong formula is still refused, even with the left side taken as the answer
    bad, why = qv.build_from_parts(Q, 'M = \\frac{m(L - b)}{b - \\frac{L}{2}}', g, 'm_{2}')
    assert bad is None


def test_value_a_word_implies_may_be_a_given():
    """"equilateral" fixes the prism angle at 60 degrees though 60 isn't printed."""
    from utils import question_variants as qv

    class Q:
        id, question_type, image_url, passage_id, correct_option = 1, 'objective', None, None, 'C'
        question_text = ('A ray undergoes a minimum deviation at \\(40^{\\circ}\\) when it is incident on equilateral '
                         'triangular glass prism. Calculate the refractive index of the prism')
        options = [('A', '1.48'), ('B', '1.50'), ('C', '1.53'), ('D', '1.67')]
    f = 'n = \\frac{\\sin(\\frac{A + D}{2})}{\\sin(\\frac{A}{2})}'
    tpl, why = qv.build_from_parts(Q, f, 'A = 60^{\\circ}\nD = 40^{\\circ}', 'n')
    assert tpl, why
    import math
    for s in qv.SAMPLE_SEEDS[:3]:
        v = qv.make(tpl, s)
        if v:
            d = float(re.search(r'(\d+)\^', v['text']).group(1))
            right = dict(v['options'])[v['correct']]
            assert abs(float(right) - math.sin(math.radians((60 + d) / 2)) / 0.5) < 0.01
    # without the word, 60 is still refused (it would stay while it should change)
    Q.question_text = Q.question_text.replace('equilateral', 'a')
    bad, why = qv.build_from_parts(Q, f, 'A = 60^{\\circ}\nD = 40^{\\circ}', 'n')
    assert bad is None and 'inside the formula' in why
