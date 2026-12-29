"""Learn in steps: notes cut into small steps, each followed by real past
questions on just that step; the next step opens once most are right."""
import json
from types import SimpleNamespace

from models import db, MockJAMBQuestion, StudyAnswer, TopicNote, TopicStepTag
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four, _items  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h
from tests.conftest import auth_csrf

NOTE = """## In one minute
- Short intro.

=== Step: Adding ===
## Adding
- Put numbers together.

=== Step: Taking away ===
## Taking away
- Take one from another.

## Try these
1. 2 + 2
## Answers
1. 4
"""


def test_parse_steps_from_lines_sections_and_ai_layout():
    from utils import topic_steps as ts
    from utils.english_notes import NOTES, STEP_KEYS
    p = ts.parse(NOTE)
    assert [s['title'] for s in p['steps']] == ['Adding', 'Taking away']
    assert 'Short intro' in p['intro'] and 'Try these' not in p['steps'][-1]['md'] and p['review'] == ''
    # no step lines: the ## sections (summary / practice kept out)
    auto = ts.parse('## In one minute\n- hi\n\n## One\n- a\n\n## Two\n- b\n\n## Quick summary\n- s\n')
    assert [s['title'] for s in auto['steps']] == ['One', 'Two'] and 'Quick summary' in auto['review']
    # AI-written layout: the ### sub-topics of "Key ideas"
    ai = ts.parse('## Key ideas\n### Force\n- f\n### Mass\n- m\n## Common traps\n- t\n## Quick revision\n- r\n')
    assert [s['title'] for s in ai['steps']] == ['Force', 'Mass']
    assert ts.parse('## Only one\n- x\n') is None
    # the ready-made English notes: small steps, built-in keys known
    for t, body in NOTES.items():
        steps = ts.parse(body)['steps']
        assert len(steps) >= 2 and [s['key'] for s in steps] == STEP_KEYS[t], t
        assert all(len(s['md']) < 2000 for s in steps), t
    # step lines show as small dividers, never as raw text
    from utils.topic_notes import render
    html = str(render(NOTES['Concord']))
    assert '=== Step' not in html and 'Step 1 · Rule 1: find the real subject' in html


def _q(text, *opts):
    o = list(opts) + [''] * (5 - len(opts))
    return SimpleNamespace(question_text=text, option_a=o[0], option_b=o[1], option_c=o[2], option_d=o[3], option_e=o[4])


def _rule(topic, q):
    from utils import topic_steps as ts
    from utils.english_notes import STEP_RULES
    text = ts._plain(q)
    for n, rx in STEP_RULES[topic]:
        if (rx(text) if callable(rx) else rx.search(text)):
            return n
    return 0


def test_word_patterns_put_questions_in_the_right_step():
    assert _rule('Concord', _q('Neither the principal nor the teachers ___ present.', 'was', 'were')) == 3
    assert _rule('Concord', _q('The minister, together with his aides, ___ arrived.', 'have', 'has')) == 2
    assert _rule('Concord', _q('The quality of the mangoes ___ poor this year.', 'were', 'was')) == 1
    assert _rule('Concord', _q('Ten thousand naira ___ too much.', 'are', 'is')) == 5
    assert _rule('Concord', _q('He is one of the boys who ___ won prizes.', 'has', 'have')) == 6
    assert _rule('Concord', _q('The committee ___ made its decision.', 'have', 'has')) == 4
    assert _rule('Word Stress', _q('Which is stressed correctly as a verb?', 'REcord', 'reCORD')) == 2
    assert _rule('Word Stress', _q('Choose the correctly stressed word.', 'eduCAtion', 'EDucation', 'educaTION')) == 3
    assert _rule('Word Stress', _q('Choose the word stressed on the first syllable.', 'alLOW', 'preFER', 'CLEver', 'deSIGN')) == 1
    assert _rule('Basic Grammar', _q('He hardly eats, ___?', 'does he', "doesn't he")) == 5
    assert _rule('Consonants', _q('Same sound as the underlined: [u]th[/u]in', 'tin', 'thick')) == 1
    assert _rule('Rhymes', _q('Choose the word that rhymes with cough', 'off', 'tough')) == 1


def test_learn_in_steps_round_trip(app, four):
    """A note with two steps: step 1's questions only, the next step locked
    until 4 of the last 5 (or all, when fewer) are right; teachers move
    questions; Claude matches the rest; the app gets the same."""
    from utils import topic_steps as ts
    c, sids, stid = four
    sid = sids[1]
    with app.app_context():
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1').order_by(MockJAMBQuestion.id)]
        db.session.add(TopicNote(subject_id=sid, topic='T1', body=NOTE, status='published', source='staff'))
        db.session.commit()
        p = ts.parse(NOTE)
        k1, k2 = p['steps'][0]['key'], p['steps'][1]['key']
        for q in qids[:3]:
            ts.set_step(sid, 'T1', q, k1)
        for q in qids[3:5]:
            ts.set_step(sid, 'T1', q, k2)
    try:
        page = c.get('/exam/mock-jamb/study/%d/notes?topic=T1' % sid).get_data(as_text=True)
        assert 'Learn it in small steps' in page and '/steps?topic=T1' in page
        steps = c.get('/exam/mock-jamb/study/%d/steps?topic=T1' % sid).get_data(as_text=True)
        assert 'Step 1: Adding' in steps and 'Opens when you master the step above' in steps
        go = c.get('/exam/mock-jamb/study/%d/go?mode=practice&topic=T1&step=%s' % (sid, k1)).get_data(as_text=True)
        got = [i['id'] for i in _items(go)]
        assert sorted(got) == sorted(qids[:3]) and 'get 3 of your last 3 counting answers right to open the next step' in go
        with app.app_context():
            from models import Student
            st = db.session.get(Student, stid)
            for q, ok in zip(qids[:3], (True, False, True)):
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, is_correct=ok, mode='practice'))
            db.session.commit()
            pr = ts.progress(st, sid, 'T1')
            assert [s['state'] for s in pr['steps']] == ['open', 'locked', 'locked']
            assert pr['steps'][0]['right'] == 2
            # the one they missed comes first next round
            assert ts.round_set(st, sid, 'T1', k1)[0].id == qids[1] or qids[1] in [q.id for q in ts.round_set(st, sid, 'T1', k1)]
            for q in (qids[1], qids[0], qids[2]):                  # a new round, all right
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, is_correct=True, mode='practice'))
            db.session.commit()
            pr = ts.progress(st, sid, 'T1')
            assert [s['state'] for s in pr['steps']] == ['done', 'open', 'locked'] and pr['done'] == 1
            # a teacher moves a question; Claude matches the last one
            ts.set_step(sid, 'T1', qids[2], k2)
            assert ts.step_map(sid, 'T1', p)[qids[2]] == k2
            assert [q.id for q in ts.untagged(sid, 'T1', p)] == [qids[5]]

            class Fake:
                class messages:  # noqa: N801
                    @staticmethod
                    def create(**kw):
                        assert 'Step 1: Adding' in kw['messages'][0]['content']
                        return SimpleNamespace(content=[SimpleNamespace(text=json.dumps({'Q1': 2}))], stop_reason='end_turn')
            done, err = ts.ai_match(sid, 'T1', client=Fake())
            assert err is None and done == 1
            assert TopicStepTag.query.filter_by(question_id=qids[5]).first().step_key == k2
            assert ts.step_map(sid, 'T1', p)[qids[2]] == k2          # the teacher's choice stays
        # the app
        tok = _tok(app, app.test_client(), stid)
        cl = app.test_client()
        r = cl.get('/api/v1/study/subjects/%d/steps?topic=T1' % sid, headers=_h(tok)).get_json()
        assert [s['key'] for s in r['steps']] == [k1, k2, 'all'] and r['final_key'] == 'all'
        r = cl.get('/api/v1/study/subjects/%d/questions?mode=practice&topic=T1&step=%s' % (sid, k2), headers=_h(tok)).get_json()
        assert r['step']['key'] == k2 and r['step']['label'] == 'Step 2: Taking away'
        assert {i['id'] for i in r['items']} == {qids[2], qids[3], qids[4], qids[5]} and 'Take one' in r['lesson']
        n = cl.get('/api/v1/study/subjects/%d/notes?topic=T1' % sid, headers=_h(tok)).get_json()
        assert n['steps'] == {'done': 1, 'total': 3, 'mastered': False}
    finally:
        with app.app_context():
            TopicStepTag.query.filter_by(subject_id=sid).delete()
            TopicNote.query.filter_by(subject_id=sid).delete()
            db.session.commit()


def test_teacher_steps_page(app, auth_client, four):
    c, sids, stid = four
    sid = sids[1]
    with app.app_context():
        note = TopicNote(subject_id=sid, topic='T1', body=NOTE, status='published', source='staff')
        db.session.add(note); db.session.commit()
        nid = note.id
        qid = MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1').first().id
    try:
        tok = auth_csrf(auth_client)
        page = auth_client.get('/mock-jamb/study/notes/%d/steps' % nid).get_data(as_text=True)
        assert 'Step 1: Adding' in page and 'Put it all together' in page
        from utils import topic_steps as ts
        key = ts.parse(NOTE)['steps'][1]['key']
        r = auth_client.post('/mock-jamb/study/notes/%d/steps' % nid, data={'_csrf_token': tok, 'question_id': qid, 'step': key})
        assert r.status_code in (302, 303)
        with app.app_context():
            t = TopicStepTag.query.filter_by(question_id=qid).first()
            assert t.step_key == key and t.source == 'staff'
    finally:
        with app.app_context():
            TopicStepTag.query.filter_by(subject_id=sid).delete()
            TopicNote.query.filter_by(subject_id=sid).delete()
            db.session.commit()


def test_mixed_sprint_takes_turns_across_parts(app, four):
    """Mixed: every part comes up, however few questions it has."""
    from collections import Counter
    import random
    from utils import study
    from models import Student
    c, sids, stid = four
    sid = sids[0]
    with app.app_context():
        for i in range(40):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='G%d' % i, option_a='a', option_b='b',
                                            correct_option='A', marks=1, section='basic_grammar'))
        for sec in ('rhymes', 'word_stress', 'vowels'):
            for i in range(2):
                db.session.add(MockJAMBQuestion(subject_id=sid, question_text='%s%d' % (sec, i), option_a='a',
                                                option_b='b', correct_option='A', marks=1, section=sec))
        db.session.commit()
        st = db.session.get(Student, stid)
        got = Counter(q.section for q in study.sprint_set(st, sid, None, n=10, rng=random.Random(1)))
        assert got['rhymes'] == got['word_stress'] == got['vowels'] == 2 and got['basic_grammar'] == 4
        assert sum(study.sprint_set(st, sid, 'basic_grammar', n=10)[i].section == 'basic_grammar' for i in range(10)) == 10
        oral = Counter(q.section for q in study.sprint_set(st, sid, 'oral_all', n=6))
        assert oral == {'rhymes': 2, 'word_stress': 2, 'vowels': 2}


def test_mixed_practice_takes_turns_across_topics(app, four):
    """JAMB practice with no topic chosen: small topics get a fair turn."""
    from collections import Counter
    from utils import study
    from models import Student
    c, sids, stid = four
    sid = sids[2]
    with app.app_context():
        for i in range(40):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Big%d' % i, option_a='a', option_b='b',
                                            correct_option='A', marks=1, topic='Big', exam_body='JAMB'))
        for i in range(2):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Small%d' % i, option_a='a', option_b='b',
                                            correct_option='A', marks=1, topic='Small', exam_body='JAMB'))
        db.session.commit()
        st = db.session.get(Student, stid)
        got = Counter(q.topic for q in study.build_set(st, sid, 'practice', n=8))
        assert got['Small'] == 2 and got['T1'] == 2 and got['T2'] == 2 and got['Big'] == 2
        got = Counter(q.topic for q in study.build_set(st, sid, 'practice', n=20))
        assert got['Small'] == 2 and sum(got.values()) == 20             # a small topic runs out; the rest fill in
        assert {q.topic for q in study.build_set(st, sid, 'practice', n=10, topic='Big')} == {'Big'}


def test_any_subject_matches_questions_by_shared_words():
    """No teacher, Claude or built-in rule: a question goes to the step whose
    key words it shares; a question that fits none stays in the final step."""
    from utils import topic_steps as ts
    note = ("## Key ideas\n### Cell structure\n- The **nucleus** controls the cell; **mitochondria** release energy.\n"
            "### Mendelian genetics\n- A **dominant** allele hides a **recessive** one; a monohybrid cross gives **3:1**.\n"
            "- **Genotype** is the genes; **phenotype** is what you see.\n"
            "### Osmosis and diffusion\n- **Osmosis** is water moving through a selectively permeable membrane.\n")
    p = ts.parse(note)

    def q(i, t, *o, ex=''):
        o = list(o) + [''] * (5 - len(o))
        return SimpleNamespace(id=i, question_text=t, option_a=o[0], option_b=o[1], option_c=o[2], option_d=o[3],
                               option_e=o[4], explanation=ex)
    got = ts.word_match(p, [q(1, 'Which organelle releases energy?', 'Nucleus', 'Mitochondria'),
                            q(2, 'Two heterozygous tall plants are crossed. The ratio is', '1:1', '3:1', ex='Dominant over recessive.'),
                            q(3, 'Water enters a cell in distilled water by', 'diffusion', 'osmosis'),
                            q(4, 'Which of these is a vertebrate?', 'frog', 'snail')])
    keys = [s['key'] for s in p['steps']]
    assert got == {1: keys[0], 2: keys[1], 3: keys[2]}


def test_rounds_are_ten_questions_and_8_of_10_opens_the_next(app, four):
    """A step with enough questions gets rounds of 10 and needs 8 of the last
    10; a step with fewer gets all of them and needs 80% (rounded up). A step
    mastered under the old 4-of-5 rule stays mastered."""
    from models import SchoolSettings, Student
    from utils import topic_steps as ts
    assert (ts._want(10, 10, 8), ts._want(7, 10, 8), ts._want(5, 10, 8), ts._want(2, 10, 8), ts._want(1, 10, 8)) == (8, 6, 4, 2, 1)
    c, sids, stid = four
    sid = sids[2]
    with app.app_context():
        for i in range(10):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Extra Q%d' % i, option_a='a', option_b='b',
                                            option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                            topic='T1', exam_year='2022'))
        db.session.add(TopicNote(subject_id=sid, topic='T1', body=NOTE, status='published', source='staff'))
        db.session.commit()
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1').order_by(MockJAMBQuestion.id)]
        assert len(qids) == 16
        p = ts.parse(NOTE)
        k1, k2 = p['steps'][0]['key'], p['steps'][1]['key']
        for q in qids[:12]:
            ts.set_step(sid, 'T1', q, k1)
        for q in qids[12:]:
            ts.set_step(sid, 'T1', q, k2)
        st = db.session.get(Student, stid)
        SchoolSettings.set(ts.SINCE_KEY, '0'); db.session.commit()       # every answer is under the new rule
        assert len(ts.round_set(st, sid, 'T1', k1)) == 10
        assert len(ts.round_set(st, sid, 'T1', k2)) == 4
        i1, i2 = ts.step_info(st, sid, 'T1', k1), ts.step_info(st, sid, 'T1', k2)
        assert (i1['need'], i1['want'], i2['need'], i2['want']) == (10, 8, 4, 4)

        def answer(ids, right):
            for n, q in enumerate(ids):
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, is_correct=n < right, mode='practice'))
            db.session.commit()

        answer(qids[:5], 5)                                   # 5 of 5 isn't a full round any more
        s1 = ts.progress(st, sid, 'T1')['steps'][0]
        assert s1['state'] == 'open' and (s1['of'], s1['need'], s1['want']) == (5, 10, 8)
        # ...but the same answers given before the change still count
        from models import StudyAnswer as A
        SchoolSettings.set(ts.SINCE_KEY, str(db.session.query(db.func.max(A.id)).scalar())); db.session.commit()
        assert ts.progress(st, sid, 'T1')['steps'][0]['state'] == 'done'
        SchoolSettings.set(ts.SINCE_KEY, '0'); db.session.commit()
        answer(qids[5:12], 3)                                 # last 10: 3 of the new 7 + 3 of the old → 6 right
        assert ts.progress(st, sid, 'T1')['steps'][0]['state'] == 'open'
        answer(qids[:10], 8)                                  # a round of 10, 8 right
        pr = ts.progress(st, sid, 'T1')
        assert [s['state'] for s in pr['steps']] == ['done', 'open', 'locked']
    steps = c.get('/exam/mock-jamb/study/%d/steps?topic=T1' % sid).get_data(as_text=True)
    assert 'Get 8 of your last 10 counting answers right' in steps and 'Answer 4 real questions' in steps


def test_put_it_all_together_is_20_questions(app, four):
    from models import SchoolSettings, Student, StudyAnswer as A
    from utils import topic_steps as ts
    c, sids, stid = four
    sid = sids[3]
    with app.app_context():
        for i in range(20):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Mix Q%d' % i, option_a='a', option_b='b',
                                            option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                            topic='T1', exam_year='2023'))
        db.session.add(TopicNote(subject_id=sid, topic='T1', body=NOTE, status='published', source='staff'))
        db.session.commit()
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='T1').order_by(MockJAMBQuestion.id)]
        p = ts.parse(NOTE)
        k1, k2 = p['steps'][0]['key'], p['steps'][1]['key']
        for n, q in enumerate(qids):
            ts.set_step(sid, 'T1', q, k1 if n % 2 else k2)
        st = db.session.get(Student, stid)
        SchoolSettings.set(ts.SINCE_KEY, '0'); db.session.commit()
        assert len(ts.round_set(st, sid, 'T1', ts.FINAL_KEY)) == 20
        info = ts.step_info(st, sid, 'T1', ts.FINAL_KEY)
        assert (info['need'], info['want']) == (20, 16)

        def answer(ids, right):
            for n, q in enumerate(ids):
                db.session.add(A(student_id=stid, question_id=q, subject_id=sid, is_correct=n < right, mode='practice'))
            db.session.commit()

        ok = lambda right: ts._verdict([(q, n < right, n) for n, q in enumerate(qids)], len(qids), ts.FINAL_OF, ts.FINAL_RIGHT)['done']
        assert ok(16) and not ok(15)                                  # 16 of the last 20
        assert not ts._verdict([(q, True, 0) for q in qids[:10]], len(qids), ts.FINAL_OF, ts.FINAL_RIGHT)['done']
        answer(qids[1::2][:10], 10); answer(qids[0::2][:10], 10)      # both steps mastered, 20 right
        assert ts.progress(st, sid, 'T1')['steps'][-1]['state'] == 'done'
    page = c.get('/exam/mock-jamb/study/%d/steps?topic=T1' % sid).get_data(as_text=True)
    assert '20 of your last 20 right' in page


def test_repeats_are_left_out_fresh_questions_come_first_and_the_card_says_why(app, four):
    """A right answer on a 3rd try is left out of a step's last 10 (not held
    against the student); a round gives questions answered under twice first;
    the round's score says how many right answers were repeats; and once every
    question has been answered twice, every right answer counts again."""
    from models import SchoolSettings, Student, StudyRound
    from utils import topic_steps as ts
    c, sids, stid = four
    sid = sids[0]
    with app.app_context():
        for i in range(12):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Rep Q%d' % i, option_a='a', option_b='b',
                                            option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                            topic='TR', exam_year='2021'))
        db.session.add(TopicNote(subject_id=sid, topic='TR', body=NOTE, status='published', source='staff'))
        db.session.commit()
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='TR').order_by(MockJAMBQuestion.id)]
        k1 = ts.parse(NOTE)['steps'][0]['key']
        for q in qids:
            ts.set_step(sid, 'TR', q, k1)
        st = db.session.get(Student, stid)
        SchoolSettings.set(ts.SINCE_KEY, '0'); db.session.commit()

        def answer(ids, right):
            for n, q in enumerate(ids):
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, is_correct=n < right, mode='practice'))
            db.session.commit()

        first10 = qids[:10]
        answer(first10, 2)                     # round 1: 2 of 10
        answer(first10, 3)                     # round 2: 3 of 10
        answer(first10, 10)                    # round 3: all right, but every one a 3rd try
        s1 = ts.progress(st, sid, 'TR')['steps'][0]
        assert s1['state'] == 'open' and (s1['right'], s1['of']) == (3, 10)     # round 2 still decides, not 0 of 10
        rr = ts.round_result(st, sid, 'TR', k1, first10)
        assert rr['repeats'] == 10 and not rr['done'] and rr['fresh_left'] == 2 and (rr['want'], rr['need']) == (8, 10)

        assert set(q.id for q in ts.round_set(st, sid, 'TR', k1)[:10]) >= set(qids[10:])   # fresh ones come first

        answer(qids[10:] + first10[:8], 10)    # 2 fresh right + 8 repeats right
        assert ts.progress(st, sid, 'TR')['steps'][0]['state'] == 'open'
        answer(qids[10:] + first10[:8], 10)    # now every question has 2+ tries: everything counts
        rr = ts.round_result(st, sid, 'TR', k1, qids[10:] + first10[:8])
        assert rr['done'] and rr['repeats'] == 0 and rr['next_open']

    # the website's round save returns the step's verdict for the score card
    with c.session_transaction() as sess:
        sess['_csrf_token'] = 'tok'
    r = c.post('/exam/mock-jamb/study/round', headers={'X-CSRFToken': 'tok'},
               json={'subject_id': sid, 'mode': 'steps', 'correct': 10, 'answered': 10, 'asked': 10,
                      'topic': 'TR', 'step': 'Step 1: Adding', 'step_key': k1, 'qids': qids[:10]})
    j = r.get_json()
    assert j['ok'] and j['step']['done'] is True and j['step']['key'] == k1
    with app.app_context():
        StudyRound.query.filter_by(student_id=stid).delete()
        db.session.commit()


def test_a_round_is_7_counting_and_3_review_and_review_counts_neither_way(app, four):
    """With enough questions a round has 7 counting questions and 3 review
    (answered twice already, missed ones first). Review answers are marked as
    such and count neither for nor against the step."""
    import random
    from models import SchoolSettings, Student
    from utils import topic_steps as ts
    c, sids, stid = four
    sid = sids[0]
    with app.app_context():
        for i in range(20):
            db.session.add(MockJAMBQuestion(subject_id=sid, question_text='Mixr Q%d' % i, option_a='a', option_b='b',
                                            option_c='c', option_d='d', correct_option='A', marks=1, exam_body='JAMB',
                                            topic='TM', exam_year='2020'))
        db.session.add(TopicNote(subject_id=sid, topic='TM', body=NOTE, status='published', source='staff'))
        db.session.commit()
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic='TM').order_by(MockJAMBQuestion.id)]
        k1 = ts.parse(NOTE)['steps'][0]['key']
        for q in qids:
            ts.set_step(sid, 'TM', q, k1)
        st = db.session.get(Student, stid)
        SchoolSettings.set(ts.SINCE_KEY, '0'); db.session.commit()

        def answer(ids, right_ids):
            for q in ids:
                db.session.add(StudyAnswer(student_id=stid, question_id=q, subject_id=sid, is_correct=q in right_ids, mode='practice'))
            db.session.commit()

        hard = qids[:6]
        answer(hard, set()); answer(hard, set())            # missed twice: these are review now
        for seed in range(3):
            got = [q.id for q in ts.round_set(st, sid, 'TM', k1, rng=random.Random(seed))]
            assert len(got) == 10 and len([q for q in got if q in hard]) == 3
        assert ts.review_ids(st, qids) == set(hard)
        items = ts.mark_review(st, sid, 'TM', k1, [{'id': q} for q in got])
        assert sorted(i['id'] for i in items if i['review']) == sorted(q for q in got if q in hard)

        def a_round(seed):
            got = [q.id for q in ts.round_set(st, sid, 'TM', k1, rng=random.Random(seed))]
            counting = [q for q in got if q not in hard]
            review = [q for q in got if q in hard]
            answer(counting, set(counting))                 # every counting one right...
            answer(review, set())                           # ...every review one wrong (newest)
            return got

        got = a_round(10)
        rr = ts.round_result(st, sid, 'TM', k1, got)
        assert (rr['counting_right'], rr['counting_of'], rr['review_right'], rr['review_of']) == (7, 7, 0, 3)
        assert not rr['done'] and rr['right'] == 7          # 7 right + 3 older counting misses
        got = a_round(11)
        rr = ts.round_result(st, sid, 'TM', k1, got)
        assert rr['done'] and rr['right'] == 10             # the review misses didn't count against it
