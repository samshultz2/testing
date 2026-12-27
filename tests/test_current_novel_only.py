"""Use of English: questions on JAMB's older novels never reach students — not
in study practice, not in Mock JAMB papers — only the novel set now. This
covers questions filed in the Novel section and ones filed elsewhere that name
an older text in their tag or wording."""
from datetime import date

from models import db, Subject, MockJAMBQuestion, MockJAMBExam, MockJAMBAttempt, AcademicSession, Branch

CURRENT = 'The Lekki Headmaster — Kabir Alabi Garba'


def _q(eng, text, section=None, topic=None, year='2025'):
    q = MockJAMBQuestion(mock_exam_id=None, subject_id=eng.id, section=section, topic=topic, exam_year=year,
                         question_text=text, option_a='a', option_b='b', option_c='c', option_d='d',
                         correct_option='A', marks=1, exam_body='JAMB')
    db.session.add(q)
    return q


def _bank(app):
    eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
    db.session.add(eng); db.session.flush()
    qs = {
        'current': _q(eng, 'Who is the headmaster in the novel?', 'novel', CURRENT),
        'current_short_tag': _q(eng, 'Which school does Eric attend?', 'novel', 'The Lekki Headmaster'),
        'old_tagged': _q(eng, 'Who changes Salma\u2019s life?', 'novel', 'The Life Changer — Khadija Abubakar Jalli', '2022'),
        'old_by_year': _q(eng, 'Who is the principal?', 'novel', 'Recommended Novel', '2018'),
        'old_misfiled': _q(eng, 'In The Last Days at Forcados High School, who is Jide?', 'lexis', None, '2019'),
        'old_topic_only': _q(eng, 'Who is Zara\u2019s friend?', None, 'Sweet Sixteen', '2014'),
        'lexis': _q(eng, 'Choose the word nearest in meaning to the word in italics.', 'lexis'),
        'independence': _q(eng, 'Nigeria celebrated her independence day in which month?', 'lexis'),
    }
    db.session.flush()
    return eng, {k: q.id for k, q in qs.items()}


def test_fits_novel_rules(app):
    from utils.novels import fits_novel
    with app.app_context():
        _eng, ids = _bank(app)
        got = {k: fits_novel(db.session.get(MockJAMBQuestion, i), CURRENT) for k, i in ids.items()}
        assert got == {'current': True, 'current_short_tag': True, 'old_tagged': False, 'old_by_year': False,
                       'old_misfiled': False, 'old_topic_only': False, 'lexis': True, 'independence': True}
        # no current novel known: nothing is filtered
        assert fits_novel(db.session.get(MockJAMBQuestion, ids['old_tagged']), '') is True
        db.session.rollback()


def test_study_practice_hides_older_novels(app, monkeypatch):
    from utils import study
    monkeypatch.setattr(study, 'current_novel', lambda today=None: CURRENT)
    with app.test_request_context():
        eng, ids = _bank(app)
        have = {i for (i,) in study.usable(eng.id).with_entities(MockJAMBQuestion.id).all()}
        assert {ids['current'], ids['current_short_tag'], ids['lexis'], ids['independence']} <= have
        assert not have & {ids['old_tagged'], ids['old_by_year'], ids['old_misfiled'], ids['old_topic_only']}
        # staff lists of novels in the bank still see every book
        names = {t for t, _n in study.novel_titles(eng.id)}
        assert any('Life Changer' in t for t in names)
        db.session.rollback()


def test_mock_paper_serves_only_the_papers_novel(app, monkeypatch):
    from utils import study
    from utils.mock_jamb_sitting import subject_items
    monkeypatch.setattr(study, 'current_novel', lambda today=None: CURRENT)
    with app.app_context():
        eng, ids = _bank(app)
        s = AcademicSession(name='NOVCUR-%s' % ids['current']); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Novel now', exam_number=1, session_id=s.id, exam_date=date(2026, 3, 1),
                          branch_id=Branch.get_default().id, is_published=True)      # names no novel
        db.session.add(ex); db.session.flush()
        att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=1); db.session.add(att); db.session.flush()
        _items, served = subject_items(ex, eng.id, att)
        assert {ids['current'], ids['current_short_tag']} <= set(served)
        assert not set(served) & {ids['old_tagged'], ids['old_by_year'], ids['old_misfiled'], ids['old_topic_only']}
        db.session.rollback()


def test_questions_naming_only_characters(app, monkeypatch):
    """A question filed outside the Novel section that names no book but only
    its characters ("What did Mr Bepo tell the staff?") still counts as a
    question on that book."""
    from utils import study
    from utils.novels import book_of, fits_novel
    with app.test_request_context():
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language', is_active=True)
        db.session.add(eng); db.session.flush()
        lekki = _q(eng, 'What did Mr Bepo tell the staff at Stardom?', 'lexis', None, None)
        changer = _q(eng, 'Who is Ummi\u2019s best friend?', None, None, '2022')
        grammar = _q(eng, 'Choose the option that best completes the sentence: Mary and Grace ___ here.', 'lexis')
        db.session.flush()
        assert book_of(lekki).startswith('The Lekki Headmaster')
        assert book_of(changer).startswith('The Life Changer')
        assert book_of(grammar) is None
        assert fits_novel(lekki, CURRENT) and not fits_novel(changer, CURRENT)
        monkeypatch.setattr(study, 'current_novel', lambda today=None: CURRENT)
        have = {i for (i,) in study.usable(eng.id).with_entities(MockJAMBQuestion.id).all()}
        assert lekki.id in have and grammar.id in have and changer.id not in have
        db.session.rollback()
