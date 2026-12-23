"""Study coaching: confidence check, speed coach + drill, flashcards (Leitner)
and the weekly plan."""
import uuid
from datetime import timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyCard, StudyPlan,
                    TopicNote, local_now)

H = {'X-CSRFToken': 'tok', 'Content-Type': 'application/json'}


@pytest.fixture
def stu(app):
    with app.app_context():
        s = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        st = Student(student_id='SC' + uuid.uuid4().hex[:6], first_name='Ada', surname='Coach', gender='Female',
                     jamb_subjects=s.name)
        db.session.add(st); db.session.flush()
        for topic in ('Genetics', 'Ecology', 'Cells'):
            for i in range(8):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='%s Q%d?' % (topic, i),
                                                option_a='right', option_b='wrong', option_c='no', option_d='nope',
                                                correct_option='A', marks=1, topic=topic, exam_body='JAMB',
                                                exam_year=str(2010 + i)))
        db.session.add(TopicNote(subject_id=s.id, topic='Genetics', status='published', source='staff',
                                 body='## Key ideas\n- A **monohybrid** cross gives 3 : 1.\n- **Alleles** separate at meiosis.\n- no bold here'))
        db.session.commit()
        sid, stid = s.id, st.id
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sid, stid
    with app.app_context():
        StudyCard.query.filter_by(student_id=stid).delete()
        StudyPlan.query.filter_by(student_id=stid).delete()
        StudyAnswer.query.filter_by(student_id=stid).delete()
        TopicNote.query.filter_by(subject_id=sid).delete()
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Student, stid)); db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def _qids(app, sid, topic):
    with app.app_context():
        return [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid, topic=topic).order_by(MockJAMBQuestion.id)]


def _answer(c, qid, sel, sure=None, seconds=None):
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': qid, 'selected': sel, 'sure': sure, 'seconds': seconds},
               headers=H)
    assert r.status_code == 200, r.data
    return r.get_json()


def test_confidence_check_counts_and_lucky_guess_comes_back_sooner(app, stu):
    from utils import study, study_coach
    c, sid, stid = stu
    g = _qids(app, sid, 'Genetics')
    _answer(c, g[0], 'A', 'sure', 20)        # sure, right
    _answer(c, g[1], 'B', 'sure', 30)        # sure, wrong -> misconception
    _answer(c, g[2], 'A', 'guess', 50)       # lucky
    _answer(c, g[3], 'B', 'guess', 45)       # guessed wrong
    _answer(c, g[4], 'A', None, 25)          # not said
    with app.app_context():
        st = db.session.get(Student, stid)
        conf = study_coach.confidence(st)
        assert (conf['sure_right'], conf['sure_wrong'], conf['lucky'], conf['guess_wrong'], conf['said']) == (1, 1, 1, 1, 4)
        assert conf['misconception_ids'] == [g[1]] and conf['lucky_ids'] == [g[2]]
        sched = study.review_schedule(st)
        today = local_now().date()
        assert sched[g[0]][0] == today + timedelta(days=study.INTERVALS[1])   # sure & right: streak 1
        assert sched[g[2]][0] == today + timedelta(days=3) and sched[g[2]][1] == 0   # lucky: not learnt yet
        assert StudyAnswer.query.filter_by(student_id=stid, question_id=g[0]).one().seconds == 20
    page = c.get('/exam/mock-jamb/study/progress').get_data(as_text=True)
    assert 'How sure were you?' in page and 'Sure, but wrong' in page and 'Fix my "sure but wrong" (1)' in page
    s = c.get('/exam/mock-jamb/study/surewrong').get_data(as_text=True)
    assert 'Genetics Q1?' in s and 'Genetics Q0?' not in s
    # a quiz hand-in carries confidence and time too
    e = _qids(app, sid, 'Ecology')
    r = c.post('/exam/mock-jamb/study/submit', json={'answers': [{'qid': e[0], 'selected': 'A', 'sure': 'guess', 'seconds': 12}]},
               headers=H)
    assert r.status_code == 200
    with app.app_context():
        a = StudyAnswer.query.filter_by(student_id=stid, question_id=e[0]).one()
        assert a.confident is False and a.seconds == 12 and a.mode == 'quiz'


def test_speed_coach_and_drill(app, stu):
    from utils import study_coach
    c, sid, stid = stu
    for i, q in enumerate(_qids(app, sid, 'Genetics')[:6]):
        _answer(c, q, 'A', None, 70 + i)      # slow topic
    for q in _qids(app, sid, 'Cells')[:6]:
        _answer(c, q, 'A', None, 20)
    with app.app_context():
        sp = study_coach.speed(db.session.get(Student, stid))
        row = sp['subjects'][0]
        assert row['timed'] == 12 and row['within'] == 50
        assert [t['topic'] for t in sp['slow_topics']] == ['Genetics'] and sp['slow_topics'][0]['median'] >= 70
    page = c.get('/exam/mock-jamb/study/progress').get_data(as_text=True)
    assert 'Speed' in page and 'Slowest topics' in page and 'mode=drill' in page
    drill = c.get('/exam/mock-jamb/study/%d/go?mode=drill&topic=Genetics&n=10' % sid).get_data(as_text=True)
    assert 'id="sxPace"' in drill and 'Timed drill' in drill and '"mode": "drill"' in drill
    assert 'Speed drill' in c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)


def test_flashcards_made_and_scheduled(app, stu):
    from utils import study_coach as sc
    c, sid, stid = stu
    g = _qids(app, sid, 'Genetics')
    _answer(c, g[0], 'B')                     # a mistake -> a recall card
    page = c.get('/exam/mock-jamb/study/cards').get_data(as_text=True)
    assert 'id="fcData"' in page
    with app.app_context():
        cards = StudyCard.query.filter_by(student_id=stid).all()
        facts = [x for x in cards if x.kind == 'fact']
        assert {x.source for x in cards} >= {'mistake', 'note'}
        assert len(facts) == 2 and any('[b]_____[/b] cross gives 3 : 1' in x.front for x in facts)
        assert any('[b]monohybrid[/b]' in x.back for x in facts)
        mistake = next(x for x in cards if x.source == 'mistake')
        assert mistake.question_id == g[0] and '[b]A.[/b] right' in mistake.back
        cid = facts[0].id
        # no duplicates on a second visit
        n = len(cards)
    c.get('/exam/mock-jamb/study/cards')
    with app.app_context():
        assert StudyCard.query.filter_by(student_id=stid).count() == n
    today = local_now().date()
    steps = []
    for _ in range(5):
        r = c.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 1}, headers=H).get_json()
        steps.append((r['box'], r['due']))
    assert steps[0] == (1, (today + timedelta(days=1)).isoformat())
    assert steps[3] == (4, (today + timedelta(days=14)).isoformat())
    assert steps[4][0] == sc.MASTERED_BOX and steps[4][1] is None
    r = c.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 0}, headers=H).get_json()
    assert r['box'] == 1 and r['due'] == (today + timedelta(days=1)).isoformat()
    with app.app_context():
        assert sc.deck_counts(db.session.get(Student, stid))['total'] == n
    # someone else's card is out of reach
    other = app.test_client()
    with other.session_transaction() as sess:
        sess['cbt_student_id'] = stid + 99999
        sess['_csrf_token'] = 'tok'
    assert other.post('/exam/mock-jamb/study/cards/%d' % cid, json={'knew': 1}, headers=H).status_code in (302, 401, 404)


def test_week_plan_ticks_off(app, stu):
    from utils import study_coach as sc
    c, sid, stid = stu
    with app.app_context():
        st = db.session.get(Student, stid)
        pv = sc.plan_view(st)
        # a plan made mid-week starts today: Mon–Sat topic days still to come, then Sunday's review
        left = 6 - local_now().date().weekday()
        assert len(pv['days']) == 7 and pv['total'] == left + 1
        assert [it['kind'] for it in pv['items']][:left] == ['topic'] * left and pv['items'][-1]['kind'] in ('review', 'paper')
        assert all(it['day'] >= local_now().date().isoformat() for it in pv['items'])
        today_item = pv['today'][0]
        # Monday–Saturday are topic days, Sunday is the review day (by design):
        # take today's topic, or Monday's when the test runs on a Sunday.
        topic_item = today_item if today_item['kind'] == 'topic' else pv['items'][0]
        topic = topic_item['topic']
        assert topic in ('Genetics', 'Ecology', 'Cells') and topic_item['done'] == 0
    for q in _qids(app, sid, topic)[:5]:
        _answer(c, q, 'A')
    with app.app_context():
        it = sc.plan_view(db.session.get(Student, stid))['today'][0]
        if it['kind'] == 'topic':
            assert it['done'] == 5 and not it['complete']
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Your plan for today' in home and 'My week' in home and 'Flashcards' in home
    page = c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    assert 'My week' in page and 'Rebuild my plan' in page and 'Today' in page
    r = c.post('/exam/mock-jamb/study/plan', data={'_csrf_token': 'tok'})
    assert r.status_code in (302, 303)
    with app.app_context():
        assert StudyPlan.query.filter_by(student_id=stid).count() == 1


def _today_block(app, stid, sid, topic):
    """Make today's plan block a given topic of the fixture subject."""
    import json
    from utils import study_coach as sc
    with app.app_context():
        st = db.session.get(Student, stid)
        row, items = sc.plan(st)
        items = [it for it in items if it['day'] != local_now().date().isoformat()]
        items.append({'day': local_now().date().isoformat(), 'kind': 'topic', 'subject_id': sid,
                      'subject': db.session.get(Subject, sid).name, 'topic': topic, 'n': 20, 'v': sc.PLAN_VERSION})
        row.items = json.dumps(items)
        db.session.commit()


def test_plan_reads_the_note_first_then_the_questions(app, stu):
    """A planned topic with a published lesson: the card opens the lesson first;
    opening it ticks "note read" and the card then goes to the questions. A
    topic with no lesson goes straight to the questions."""
    from utils import study_coach as sc
    c, sid, stid = stu
    _today_block(app, stid, sid, 'Genetics')
    with app.app_context():
        it = sc.plan_view(db.session.get(Student, stid), only_today=True)['today'][0]
        assert it['note'] and it['read_first'] and not it['note_read']
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'read the note, then 20 questions' in home and 'Read first' in home
    assert '/notes?topic=Genetics&amp;plan=20' in home
    page = c.get('/exam/mock-jamb/study/%d/notes?topic=Genetics&plan=20' % sid).get_data(as_text=True)
    assert 'monohybrid' in page and 'Start the 20 questions' in page and 'n=20' in page
    with app.app_context():
        it = sc.plan_view(db.session.get(Student, stid), only_today=True)['today'][0]
        assert it['note_read'] and not it['read_first']
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'note read ✓ · 20 questions' in home and 'mode=practice' in home and 'plan=20' not in home
    week = c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    assert 'Note read ✓ · 20 questions' in week

    _today_block(app, stid, sid, 'Ecology')            # no lesson for Ecology
    with app.app_context():
        it = sc.plan_view(db.session.get(Student, stid), only_today=True)['today'][0]
        assert not it['note'] and not it['read_first']
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Read first' not in home and 'topic=Ecology' in home and 'mode=practice' in home


def test_plan_and_daily_mix_use_only_jamb_subjects(app, stu):
    """WAEC-only subjects never appear in the plan or the Daily mix; a plan
    saved with one is remade; with no JAMB subjects recorded there's no plan
    and the student is told to ask the school."""
    from utils import study, study_coach as sc
    c, sid, stid = stu
    with app.app_context():
        chem = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(chem); db.session.flush()
        for i in range(6):
            db.session.add(MockJAMBQuestion(subject_id=chem.id, question_text='Chem Q%d?' % i, option_a='a',
                                            option_b='b', option_c='c', option_d='d', correct_option='A', marks=1,
                                            topic='Separation and purification', exam_body='JAMB'))
        st = db.session.get(Student, stid)
        st.waec_subjects = chem.name                         # WAEC only, not JAMB
        db.session.commit()
        cid = chem.id
    _today_block(app, stid, cid, 'Separation and purification')   # a plan saved under the old rule
    try:
        with app.app_context():
            st = db.session.get(Student, stid)
            assert cid not in {s.id for s in sc.my_subjects(st)} and sid in {s.id for s in sc.my_subjects(st)}
            assert cid not in {r['id'] for r in study.daily_subjects(st)}
            pv = sc.plan_view(st)
            assert all(it.get('subject_id') != cid for it in pv['items'])        # remade without Chemistry
        home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
        assert 'Separation and purification' not in home

        with app.app_context():
            st = db.session.get(Student, stid)
            st.jamb_subjects = None
            db.session.commit()
            assert sc.my_subjects(st) == [] and study.daily_subjects(st) == []
            assert all(it['kind'] != 'topic' for it in sc.plan_view(st)['items'])
        home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
        assert "Your JAMB subjects aren't recorded yet" in home
        assert "Your JAMB subjects aren't recorded yet" in c.get('/exam/mock-jamb/study/plan').get_data(as_text=True)
    finally:
        with app.app_context():
            StudyPlan.query.filter_by(student_id=stid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=cid).delete()
            db.session.delete(db.session.get(Subject, cid))
            db.session.commit()


def test_notes_can_be_opened_again_while_answering(app, stu):
    """Practising a topic that has a lesson: the question screen has a Notes
    button opening the lesson over the questions (not in a timed quiz, and not
    for a topic without a lesson)."""
    c, sid, stid = stu
    page = c.get('/exam/mock-jamb/study/%d/go?mode=practice&topic=Genetics&n=20' % sid).get_data(as_text=True)
    assert 'id="sxNotesTg"' in page and 'id="sxNotes"' in page and 'monohybrid' in page
    quiz = c.get('/exam/mock-jamb/study/%d/go?mode=quiz&topic=Genetics&n=5' % sid).get_data(as_text=True)
    assert 'sxNotesTg' not in quiz and 'monohybrid' not in quiz
    other = c.get('/exam/mock-jamb/study/%d/go?mode=practice&topic=Ecology&n=5' % sid).get_data(as_text=True)
    assert 'sxNotesTg' not in other


def test_note_practice_questions_and_answers_are_not_flashcards(app):
    """A note's worked examples ("Q18: ... Options: ...", "Answer: x (C)") made
    cards that were all blank or blanked the label; only real facts make cards,
    and cards already made from such lines are dropped from the deck."""
    import uuid
    from datetime import date
    from models import db, Student, StudyCard
    body = ('- **Q18:** "Nobody is ______." Options: incorrigible, imperfect, infallible.\n'
            '- **Answer: infallible (C)**\n'
            '- Answer: **obliterate** (C)\n'
            '- **Example:** the cat sat on the mat\n'
            '- **Infallible** means incapable of making mistakes.\n')
    from utils import study_coach as sc
    cards = sc._fact_cards(1, 'Cloze passage', body)
    # the question line and its answer line are one card; the label isn't blanked
    assert [c['front'] for c in cards] == ['"Nobody is ______."\nOptions: incorrigible | imperfect | infallible',
                                          '[b]_____[/b] means incapable of making mistakes.']
    assert cards[0]['back'] == '[b]infallible[/b]'
    view = sc.card_view(type('C', (), {'id': 1, 'kind': 'fact', 'source': 'note', 'topic': '', 'box': 0,
                                      'front': cards[0]['front'], 'back': cards[0]['back'], 'question_id': None})())
    assert 'Nobody is ______.' in view['front'] and 'Options' not in view['front'] and view['correct'] == 'C'
    assert [o[1] for o in view['options']] == ['incorrigible', 'imperfect', 'infallible']
    with app.app_context():
        st = Student(student_id='FC' + uuid.uuid4().hex[:6], first_name='Fay', surname='Card', gender='Female')
        db.session.add(st); db.session.flush()
        today = date.today()
        old = StudyCard(student_id=st.id, kind='fact', source='note', fact_key=uuid.uuid4().hex, box=0, due=today,
                        front='[b]_____[/b]', back='[b]Answer: infallible (C)[/b]')
        good = StudyCard(student_id=st.id, kind='fact', source='note', fact_key=uuid.uuid4().hex, box=0, due=today,
                         front='[b]_____[/b] means incapable of making mistakes.',
                         back='[b]Infallible[/b] means incapable of making mistakes.')
        db.session.add_all([old, good]); db.session.commit()
        oid, gid = old.id, good.id
        ids = [c.id for c in sc.deck(db.session.get(Student, st.id), today=today, make_new=False)]
        assert gid in ids and oid not in ids and db.session.get(StudyCard, oid) is None
        StudyCard.query.filter_by(student_id=st.id).delete()
        db.session.delete(db.session.get(Student, st.id)); db.session.commit()


def test_exercises_in_notes_are_not_flashcards():
    """'**Solve ...** (WAEC 2023, options 8, 6, 9, 7)' blanked the whole
    question; exercises without an answer line make no card."""
    from utils import study_coach as sc
    body = ('- **Solve \\(\\log_2 x + \\log_2(x - 8) = 2\\)** (WAEC 2023, options 8, 6, 9, 7)\n'
            '- **Which** organ pumps blood?\n'
            '- The **logarithm** of a product is the sum of the logarithms.\n')
    assert [c['front'] for c in sc._fact_cards(1, 'Logs', body)] == [
        'The [b]_____[/b] of a product is the sum of the logarithms.']


def test_mistake_tips_and_question_references_make_no_flashcards():
    from utils.study_coach import _usable_fact, _fact_cards
    # a "common mistake" note about a practice question: no sense on its own
    assert not _usable_fact("**Common mistake:** In Q58 (50 readers, 40 read Champion, 30 read Guardian), 10 is "
                            "wrong because it subtracts groups without accounting for overlap.", "Common mistake:")
    assert not _usable_fact("**Watch out** In Q58, 10 is wrong because it subtracts groups.", "Watch out")
    assert not _usable_fact("**Trap** 10 is wrong because it ignores the overlap.", "Trap")
    assert not _usable_fact("In question 12 the **overlap** is counted twice.", "overlap")
    # real facts still do
    assert _usable_fact("The **union** of A and B is the set of elements in A or B or both.", "union")
    assert _usable_fact("**Photosynthesis**: the process by which green plants make food using light.", "Photosynthesis")
    assert _usable_fact("Carbon has atomic No. 6 and is the basis of **organic** chemistry.", "organic")
    body = ("- The **union** of A and B is the set of elements in A or B or both.\n"
            "- **Common mistake:** In Q58, 10 is wrong because it subtracts groups.\n")
    assert [c['answer'] for c in _fact_cards(1, 'Sets', body)] == ['union']
