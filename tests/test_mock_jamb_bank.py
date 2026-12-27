"""Central question bank + JAMB blueprint draw: a mock with NO in-exam questions
draws a per-student, JAMB-shaped paper from the shared bank (mock_exam_id NULL),
sampling each section to the blueprint counts and keeping passages whole."""
from datetime import date
from models import (db, Subject, Branch, AcademicSession, Student, MockJAMBExam,
                    MockJAMBQuestion, MockJAMBPassage, MockJAMBAttempt)

_SEQ = [0]


def _bank_maths(app, n_per_section=8):
    """A Mathematics bank (mock_exam_id NULL) with n questions in each of the
    five JAMB Maths sections, plus a published mock that owns no questions and a
    candidate registered for Maths."""
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        subj = Subject.query.filter_by(name='Mathematics').first() or Subject(name='Mathematics', is_active=True)
        db.session.add(subj); db.session.flush()
        sections = ['number', 'algebra', 'geometry', 'calculus', 'statistics']
        for sec in sections:
            for i in range(n_per_section):
                db.session.add(MockJAMBQuestion(
                    mock_exam_id=None, subject_id=subj.id, section=sec,
                    question_text=f'{sec} Q{i}', option_a='a', option_b='b',
                    option_c='c', option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'BANK-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name=f'Bank Mock {_SEQ[0]}', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True,
                          duration_minutes=90)
        db.session.add(ex); db.session.flush()
        st = Student(student_id=f'BNK{_SEQ[0]:03d}', first_name='B', surname='K',
                     gender='Male', is_active=True, branch_id=bid, jamb_subjects='Mathematics')
        db.session.add(st); db.session.commit()
        return ex.id, st.id, subj.id


def test_bank_draw_follows_blueprint(app):
    from utils.mock_jamb_sitting import subject_items, candidate_subject_ids
    eid, sid, subj_id = _bank_maths(app)
    with app.app_context():
        exam = db.session.get(MockJAMBExam, eid)
        student = db.session.get(Student, sid)
        # subject is discovered from the bank even though the exam owns nothing
        assert candidate_subject_ids(exam, student) == [subj_id]
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid); db.session.add(att); db.session.flush()
        items, served = subject_items(exam, subj_id, att)
        # Maths blueprint totals 40 (10+12+10+4+4); each section has 8 in the bank,
        # so number/algebra/geometry come up 8 short in all (2+4+2). The paper is
        # topped up to the full 40 from the spare calculus/statistics questions.
        assert len(served) == 40
        from collections import Counter
        by_sec = Counter(q.section for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(served)))
        assert by_sec['calculus'] == 8 and by_sec['statistics'] == 8
        # every served question really is a Maths bank question
        qs = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(served)).all()
        assert all(q.subject_id == subj_id and q.mock_exam_id is None for q in qs)


def test_bank_draw_differs_per_student(app):
    from utils.mock_jamb_sitting import subject_items
    eid, sid, subj_id = _bank_maths(app, n_per_section=12)
    with app.app_context():
        exam = db.session.get(MockJAMBExam, eid)
        a1 = MockJAMBAttempt(mock_exam_id=eid, student_id=sid); db.session.add(a1); db.session.flush()
        st2 = Student(student_id='BNK-OTHER', first_name='O', surname='T', gender='Male',
                      is_active=True, branch_id=exam.branch_id, jamb_subjects='Mathematics')
        db.session.add(st2); db.session.flush()
        a2 = MockJAMBAttempt(mock_exam_id=eid, student_id=st2.id); db.session.add(a2); db.session.flush()
        _i1, s1 = subject_items(exam, subj_id, a1)
        _i2, s2 = subject_items(exam, subj_id, a2)
        # both drew a full 40-question blueprint paper (12 available per section)
        assert len(s1) == 40 and len(s2) == 40
        # but from a larger pool the two papers are not identical
        assert s1 != s2
        # stable on reload for the same attempt
        _i1b, s1b = subject_items(exam, subj_id, a1)
        assert s1 == s1b


def test_bank_blueprint_override_per_mock(app):
    """A per-mock blueprint JSON override changes the section counts."""
    import json
    from utils.mock_jamb_sitting import subject_items
    eid, sid, subj_id = _bank_maths(app, n_per_section=12)
    with app.app_context():
        exam = db.session.get(MockJAMBExam, eid)
        # override: only 2 from each section => 10 total
        exam.blueprint = json.dumps({'mathematics': {'number': 2, 'algebra': 2,
                                                     'geometry': 2, 'calculus': 2, 'statistics': 2}})
        db.session.commit()
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid); db.session.add(att); db.session.flush()
        _items, served = subject_items(exam, subj_id, att)
        assert len(served) == 10


def test_bank_comprehension_keeps_passages_whole(app):
    """English comprehension draws whole passages from the bank."""
    from utils.mock_jamb_sitting import subject_items
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        # two comprehension passages, 5 questions each, in the bank
        for p in range(2):
            pas = MockJAMBPassage(mock_exam_id=None, subject_id=eng.id, section='comprehension',
                                  kind='comprehension', title=f'Passage {p}', body='text', order=p)
            db.session.add(pas); db.session.flush()
            for i in range(5):
                db.session.add(MockJAMBQuestion(
                    mock_exam_id=None, subject_id=eng.id, section='comprehension',
                    passage_id=pas.id, question_text=f'P{p}Q{i}', option_a='a', option_b='b',
                    option_c='c', option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'ENGB-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Eng bank', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True)
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        items, served = subject_items(ex, eng.id, att)
        # JAMB comprehension is 10 questions = TWO whole passages of 5, kept intact.
        assert len(served) == 10
        passage_items = [it for it in items if it['kind'] == 'passage']
        assert len(passage_items) == 2
        assert all(len(pi['questions']) == 5 for pi in passage_items)


def test_bank_novel_defaults_to_one_recommended_text(app, monkeypatch):
    """With no novel named on the mock, the draw serves questions from only ONE
    novel — the one students study now — never an older year's text."""
    from utils.mock_jamb_sitting import subject_items
    from utils import study
    monkeypatch.setattr(study, 'current_novel', lambda today=None: 'The Life Changer — Khadija Abubakar Jalli')
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        for title, yr in [('Old Novel', '2016'), ('The Life Changer', '2024')]:
            for i in range(10):
                db.session.add(MockJAMBQuestion(
                    mock_exam_id=None, subject_id=eng.id, section='novel', topic=title,
                    exam_year=yr, question_text=f'{title} Q{i}', option_a='a', option_b='b',
                    option_c='c', option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'NOV-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Nov mock', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True)
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        items, served = subject_items(ex, eng.id, att)
        topics = {db.session.get(MockJAMBQuestion, qid).topic for qid in served}
        assert topics == {'The Life Changer'}          # only the current novel, not both


def test_draw_paper_arrange_keeps_section_order():
    """arrange=True emits sections in blueprint order (JAMB English layout) instead
    of shuffling them together."""
    import random
    from utils.jamb_blueprint import draw_paper, _sec

    class Q:
        def __init__(self, s): self.id = id(self); self.section = s
    bp = {'sections': [_sec('a', 'A', 3), _sec('b', 'B', 3)]}
    qbs = {'a': [Q('a') for _ in range(3)], 'b': [Q('b') for _ in range(3)]}
    items, _ = draw_paper(bp, {}, qbs, random.Random(1), arrange=True)
    secs = [it['q'].section for it in items]
    assert secs == ['a', 'a', 'a', 'b', 'b', 'b']       # all of A, then all of B


def test_auto_submit_expired_finalises_abandoned_attempt(app):
    """Server-side safety net: an in-progress attempt whose time fully elapsed
    (tab closed, client auto-submit never fired) is graded on the next admin view."""
    from datetime import datetime, timedelta
    from utils.mock_jamb_sitting import auto_submit_expired, attempt_expired
    from models import MockJAMBResult
    eid, sid, subj_id = _bank_maths(app)
    with app.app_context():
        ex = db.session.get(MockJAMBExam, eid)
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid, duration_minutes=30,
                              started_at=datetime.now() - timedelta(minutes=45))
        db.session.add(att); db.session.commit()
        assert attempt_expired(att) is True
        assert auto_submit_expired(exam=ex) == 1
        att = db.session.get(MockJAMBAttempt, att.id)
        assert att.submitted_at is not None and att.status == 'Submitted'
        assert MockJAMBResult.query.filter_by(mock_exam_id=eid, student_id=sid).first() is not None
        # idempotent: a second sweep does nothing (already submitted)
        assert auto_submit_expired(exam=ex) == 0


def test_auto_submit_leaves_live_attempt_alone(app):
    """An attempt still within its time (plus grace) is NOT force-submitted."""
    from datetime import datetime, timedelta
    from utils.mock_jamb_sitting import auto_submit_expired, attempt_expired
    eid, sid, subj_id = _bank_maths(app)
    with app.app_context():
        ex = db.session.get(MockJAMBExam, eid)
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid, duration_minutes=120,
                              started_at=datetime.now() - timedelta(minutes=5))
        db.session.add(att); db.session.commit()
        assert attempt_expired(att) is False
        assert auto_submit_expired(exam=ex) == 0
        assert db.session.get(MockJAMBAttempt, att.id).submitted_at is None


# --- bank management UI + bulk import ------------------------------------

def _admin(app):
    from config import Config
    from tests.conftest import login_token
    c = app.test_client()
    c.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': login_token(c)})
    return c


def _bank_csrf(c):
    import re
    html = c.get('/students').get_data(as_text=True)
    m = re.search(r'name="csrf-token" content="([0-9a-f]+)"', html)
    return m.group(1) if m else None


def test_bank_page_and_add_question(app):
    with app.app_context():
        _SEQ[0] += 1
        subj = Subject.query.filter_by(name='Mathematics').first() or Subject(name='Mathematics', is_active=True)
        db.session.add(subj); db.session.commit()
        sid = subj.id
    c = _admin(app); tok = _bank_csrf(c)
    r = c.get(f'/mock-jamb/bank?subject_id={sid}')
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert 'Question Bank' in body and 'Section coverage' in body
    # add a bank question tagged to the 'algebra' section
    r = c.post('/mock-jamb/bank/question/add', data={
        '_csrf_token': tok, 'subject_id': sid, 'question_text': 'Solve x+1=3',
        'option_a': '1', 'option_b': '2', 'option_c': '3', 'option_d': '4',
        'correct_option': 'B', 'section': 'algebra', 'exam_body': 'JAMB', 'marks': '1',
    }, follow_redirects=True)
    assert r.status_code == 200
    with app.app_context():
        q = (MockJAMBQuestion.query.filter_by(subject_id=sid, mock_exam_id=None,
             question_text='Solve x+1=3').first())
        assert q is not None and q.section == 'algebra' and q.exam_body == 'JAMB'


def test_bank_bulk_import(app):
    with app.app_context():
        _SEQ[0] += 1
        subj = Subject.query.filter_by(name='Mathematics').first() or Subject(name='Mathematics', is_active=True)
        db.session.add(subj); db.session.commit()
        sid = subj.id
        before = MockJAMBQuestion.query.filter_by(subject_id=sid, mock_exam_id=None).count()
    c = _admin(app); tok = _bank_csrf(c)
    rows = ('What is 2+2? | 3 | 4 | 5 | 6 | B | number\n'
            'What is 3x2? | 5 | 6 | 7 | 8 | B | algebra | Polynomials\n'
            'malformed line only two | fields')
    r = c.post('/mock-jamb/bank/import', data={
        '_csrf_token': tok, 'subject_id': sid, 'default_section': 'number',
        'exam_body': 'JAMB', 'rows': rows,
    }, follow_redirects=True)
    assert r.status_code == 200
    with app.app_context():
        after = MockJAMBQuestion.query.filter_by(subject_id=sid, mock_exam_id=None).count()
        assert after == before + 2                       # two good rows, one skipped
        q = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='What is 3x2?').first()
        assert q.section == 'algebra' and q.topic == 'Polynomials'


def test_blueprint_editor_saves_override(app):
    """The blueprint editor renders and persists a per-mock section override that
    the draw then honours."""
    import json
    from utils.mock_jamb_sitting import subject_items
    eid, sid, subj_id = _bank_maths(app, n_per_section=12)
    c = _admin(app); tok = _bank_csrf(c)
    r = c.get(f'/mock-jamb/exam/{eid}/blueprint')
    assert r.status_code == 200 and 'Paper Blueprint' in r.get_data(as_text=True)
    # set every Maths section to 2 (=> 10 total), leave others at default
    data = {'_csrf_token': tok}
    for section in ('number', 'algebra', 'geometry', 'calculus', 'statistics'):
        data[f'mathematics__{section}'] = '2'
    r = c.post(f'/mock-jamb/exam/{eid}/blueprint', data=data, follow_redirects=True)
    assert r.status_code == 200
    with app.app_context():
        exam = db.session.get(MockJAMBExam, eid)
        assert exam.blueprint and 'mathematics' in json.loads(exam.blueprint)
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid); db.session.add(att); db.session.flush()
        _items, served = subject_items(exam, subj_id, att)
        assert len(served) == 10


def test_novel_section_draws_only_approved_novel(app):
    """The English Novel section serves only questions tagged with the mock's
    approved novel (novel_title), so each year tests the correct text."""
    from utils.mock_jamb_sitting import subject_items
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        def nq(i, novel):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=eng.id, section='novel', topic=novel,
                question_text=f'Novel Q{i} {novel}', option_a='a', option_b='b',
                option_c='c', option_d='d', correct_option='A', marks=1, order=i))
        for i in range(4): nq(i, 'The Life Changer')
        for i in range(4, 8): nq(i, 'Sweet Sixteen')
        s = AcademicSession(name=f'NOV-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Novel mock', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True,
                          novel_title='The Life Changer')
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        _items, served = subject_items(ex, eng.id, att)
        got = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(served)).all()
        novels = {q.topic for q in got if q.section == 'novel'}
        assert novels == {'The Life Changer'}          # never serves Sweet Sixteen
        assert len([q for q in got if q.section == 'novel']) == 4


def test_cloze_passage_trimmed_to_section_count(app):
    """A scraped cloze passage with more blanks than the blueprint's cloze count is
    trimmed to the target (10, as the JAMB syllabus sets it) instead of
    overshooting the paper (regression: 65)."""
    from utils.mock_jamb_sitting import subject_items
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        # one cloze passage carrying FOURTEEN blanks
        pas = MockJAMBPassage(mock_exam_id=None, subject_id=eng.id, section='cloze',
                              kind='cloze', title='Cloze', body='text', order=0)
        db.session.add(pas); db.session.flush()
        for i in range(14):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=eng.id, section='cloze', passage_id=pas.id,
                question_text=f'blank {i}', option_a='a', option_b='b', option_c='c',
                option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'CLZ-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Cloze mock', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True)
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        items, served = subject_items(ex, eng.id, att)
        # cloze section target is 10 -> only 10 of the 14 blanks are served
        assert len(served) == 10
        MockJAMBQuestion.query.filter_by(subject_id=eng.id).delete()
        MockJAMBPassage.query.filter_by(subject_id=eng.id).delete()
        db.session.commit()


def test_untagged_non_blueprint_subject_capped_to_default(app):
    """A JAMB subject with NO bespoke blueprint (Commerce, Government, ...) and an
    untagged pool must cap to the DEFAULT JAMB paper size (40), not dump the whole
    bank. This is the exact case that was still serving every question."""
    from utils.mock_jamb_sitting import subject_items
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        subj = Subject(name='Commerce', is_active=True); db.session.add(subj); db.session.flush()
        # 120 untagged bank questions (section left NULL) -> paper must cap at 40
        for i in range(120):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=subj.id, section=None,
                question_text=f'Q{i}', option_a='a', option_b='b', option_c='c',
                option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'UNT-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Untagged mock', exam_number=1, session_id=s.id,
                          exam_date=date(2025, 3, 1), branch_id=bid, is_published=True)
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        items, served = subject_items(ex, subj.id, att)
        assert len(served) == 40
        MockJAMBQuestion.query.filter_by(subject_id=subj.id).delete()
        db.session.delete(db.session.get(Subject, subj.id)); db.session.commit()


def test_paper_is_cached_and_stable_across_reloads(app):
    """The drawn paper is cached on the attempt: a second call returns the SAME
    served set (rebuilt from the cache) even after the bank grows — proving the
    pool isn't re-drawn on every reload (the mass-start scaling win)."""
    from utils.mock_jamb_sitting import subject_items
    eid, sid, subj_id = _bank_maths(app, n_per_section=8)   # 40 in bank -> 40 drawn
    with app.app_context():
        ex = db.session.get(MockJAMBExam, eid)
        att = MockJAMBAttempt(mock_exam_id=eid, student_id=sid); db.session.add(att); db.session.commit()
        _items1, served1 = subject_items(ex, subj_id, att)
        db.session.commit()
        att = db.session.get(MockJAMBAttempt, att.id)
        assert att.paper                                   # cached JSON was stored
        # grow the bank a lot; a cached paper must ignore the new questions
        for i in range(50):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=subj_id, section='number',
                question_text=f'new {i}', option_a='a', option_b='b', option_c='c',
                option_d='d', correct_option='A', marks=1, order=100 + i))
        db.session.commit()
        _items2, served2 = subject_items(ex, subj_id, att)
        assert served2 == served1                          # same paper, rebuilt from cache


def test_novel_picker_on_blueprint_and_bank(app):
    """The novel is picked from cards (incl. The Lekki Headmaster), or typed via
    "Something else…"; both the blueprint and the bank tagging save it."""
    eid, sid, subj_id = _bank_maths(app, n_per_section=2)
    c = _admin(app); tok = _bank_csrf(c)
    page = c.get(f'/mock-jamb/exam/{eid}/blueprint').get_data(as_text=True)
    assert 'The Lekki Headmaster' in page and 'Kabir Alabi Garba' in page
    assert 'value="__other__"' in page and 'No specific novel' in page
    c.post(f'/mock-jamb/exam/{eid}/blueprint',
           data={'_csrf_token': tok, 'novel_title': 'The Lekki Headmaster — Kabir Alabi Garba'})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).novel_title == 'The Lekki Headmaster — Kabir Alabi Garba'
    page = c.get(f'/mock-jamb/exam/{eid}/blueprint').get_data(as_text=True)
    assert 'value="The Lekki Headmaster — Kabir Alabi Garba" checked' in page          # shows as picked
    c.post(f'/mock-jamb/exam/{eid}/blueprint',
           data={'_csrf_token': tok, 'novel_title': '__other__', 'novel_title_other': 'A New Text — Some Author'})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).novel_title == 'A New Text — Some Author'
    c.post(f'/mock-jamb/exam/{eid}/blueprint', data={'_csrf_token': tok, 'novel_title': ''})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).novel_title is None

    with app.app_context():
        q = MockJAMBQuestion(mock_exam_id=None, subject_id=subj_id, section='novel', question_text='Who said it?',
                             option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A', marks=1)
        db.session.add(q); db.session.commit(); qid = q.id
    c.post('/mock-jamb/bank/assign-novel', data={'_csrf_token': tok, 'subject_id': subj_id, 'scope': 'untagged',
                                                 'novel_title': 'The Lekki Headmaster — Kabir Alabi Garba'})
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, qid).topic == 'The Lekki Headmaster — Kabir Alabi Garba'
    bank = c.get(f'/mock-jamb/bank?subject_id={subj_id}&section=novel&all=1').get_data(as_text=True)
    assert 'Which novel?' in bank and '1 question in bank' in bank


def test_novel_count_and_draw_tolerate_spelling(app):
    """Bank questions tagged "The Lekki Head Master" (myschool's spelling) count
    toward The Lekki Headmaster card, and placeholder tags are flagged."""
    eid, sid, subj_id = _bank_maths(app, n_per_section=2)
    with app.app_context():
        for i, tag in enumerate(['The Lekki Head Master', 'the lekki headmaster.', 'Recommended Novel', '']):
            db.session.add(MockJAMBQuestion(mock_exam_id=None, subject_id=subj_id, section='novel',
                                            question_text=f'Lekki spelling Q{i}', topic=tag or None,
                                            option_a='a', option_b='b', option_c='c', option_d='d',
                                            correct_option='A', marks=1))
        db.session.commit()
    c = _admin(app); tok = _bank_csrf(c)
    with app.test_request_context():
        from routes.mock_jamb import _novel_choices, _novel_untagged
        cards, _p, _o = _novel_choices()
        lekki = next(x for x in cards if x['title'] == 'The Lekki Headmaster')
        assert lekki['count'] >= 2
        assert not any(x['title'].lower().startswith('the lekki head master') for x in cards)   # no duplicate card
        assert _novel_untagged()[0] >= 2
    page = c.get(f'/mock-jamb/exam/{eid}/blueprint').get_data(as_text=True)
    assert 'have no novel title' in page
    c.post('/mock-jamb/bank/assign-novel', data={'_csrf_token': tok, 'subject_id': subj_id, 'scope': 'untagged',
                                                 'novel_title': 'The Lekki Headmaster — Kabir Alabi Garba'})
    with app.app_context():
        left = MockJAMBQuestion.query.filter(MockJAMBQuestion.question_text.like('Lekki spelling Q%')).all()
        assert {q.topic for q in left if q.question_text in ('Lekki spelling Q2', 'Lekki spelling Q3')} == \
            {'The Lekki Headmaster — Kabir Alabi Garba'}
        assert {q.topic for q in left if q.question_text == 'Lekki spelling Q0'} == {'The Lekki Head Master'}   # real tags kept


def test_pictures_in_explanations(app):
    """Staff upload a diagram for an explanation; [img: url] shows it to
    students, survives the maths fixer, and an AI rewrite keeps it."""
    import io, os
    from PIL import Image
    from utils.mathtext import question_html, keep_pictures
    c = _admin(app); tok = _bank_csrf(c)
    buf = io.BytesIO(); Image.new('RGB', (8, 8), 'red').save(buf, 'PNG'); buf.seek(0)
    r = c.post('/mock-jamb/bank/picture', data={'image': (buf, 'tri.png')}, headers={'X-CSRFToken': tok},
               content_type='multipart/form-data')
    d = r.get_json()
    assert d['ok'] and d['url'].startswith('/static/uploads/mock_jamb/') and d['marker'] == '[img: %s]' % d['url']
    assert c.post('/mock-jamb/bank/picture', data={'image': (io.BytesIO(b'not a picture'), 'x.txt')},
                  headers={'X-CSRFToken': tok}, content_type='multipart/form-data').status_code == 400
    text = r'The angle is \frac{\pi}{2}.[br]' + d['marker'] + '[br]So the answer is B.'
    h = str(question_html(text))
    assert ('<img src="%s"' % d['url']) in h and r'\(\frac{\pi}{2}\)' in h
    assert keep_pictures(text, 'New AI text.') == 'New AI text.[br]' + d['marker']
    assert keep_pictures('No pictures', 'New') == 'New'
    with app.app_context():
        os.remove(os.path.join(app.root_path, d['url'].lstrip('/')))


def test_cloze_blanks_keep_their_order_and_options_while_others_shuffle(app):
    """Cloze blanks are numbered in the passage: every candidate gets them as
    1, 2, 3 ... with options A-D as set. A comprehension passage's questions
    and options are still shuffled."""
    from utils.mock_jamb_sitting import sitting_payload
    with app.app_context():
        _SEQ[0] += 1
        bid = Branch.get_default().id
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        clz = MockJAMBPassage(mock_exam_id=None, subject_id=eng.id, section='cloze', kind='cloze',
                              title='Cloze', body='text', order=0)
        comp = MockJAMBPassage(mock_exam_id=None, subject_id=eng.id, section='comprehension',
                               kind='comprehension', title='Read', body='text', order=1)
        db.session.add_all([clz, comp]); db.session.flush()
        for i in range(12):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=eng.id, section='cloze', passage_id=clz.id,
                question_text=f'blank {i + 1}', option_a=f'a{i}', option_b=f'b{i}', option_c=f'c{i}',
                option_d=f'd{i}', correct_option='A', marks=1, order=i))
        for i in range(5):
            db.session.add(MockJAMBQuestion(
                mock_exam_id=None, subject_id=eng.id, section='comprehension', passage_id=comp.id,
                question_text=f'comp {i}', option_a='a', option_b='b', option_c='c',
                option_d='d', correct_option='A', marks=1, order=i))
        s = AcademicSession(name=f'CLO-{_SEQ[0]}'); db.session.add(s); db.session.flush()
        comp_orders, comp_opts = set(), set()
        try:
            for n in range(8):
                ex = MockJAMBExam(name='Cloze order mock', exam_number=n + 1, session_id=s.id,
                                  exam_date=date(2025, 3, 1), branch_id=bid, is_published=True)
                db.session.add(ex); db.session.flush()
                att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
                groups = sitting_payload(ex, [eng.id], att)[0]['groups']
                cz = [g for g in groups if g['passage'].id == clz.id][0]['questions']
                assert [x['q'].question_text for x in cz] == [f'blank {i + 1}' for i in range(10)]
                for x in cz:
                    assert [L for L, _ in x['options']] == ['A', 'B', 'C', 'D']
                cp = [g for g in groups if g['passage'].id == comp.id][0]['questions']
                comp_orders.add(tuple(x['q'].question_text for x in cp))
                comp_opts.update(tuple(L for L, _ in x['options']) for x in cp)
            assert len(comp_orders) > 1 and len(comp_opts) > 1          # others still shuffled
        finally:
            db.session.rollback()
            MockJAMBQuestion.query.filter_by(subject_id=eng.id).delete()
            MockJAMBPassage.query.filter_by(subject_id=eng.id).delete()
            db.session.commit()
