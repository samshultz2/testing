"""The JAMB-style basic calculator on the study pages: offered when the set
has a calculation subject (Maths, Physics, Chemistry, Economics, …), not for
an English-only set."""
import uuid

import pytest

from models import db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyDaily


@pytest.fixture
def two(app):
    with app.app_context():
        made = []
        maths = Subject.query.filter_by(name='Further Mathematics').first()
        if maths is None:
            maths = Subject(name='Further Mathematics', is_active=True); db.session.add(maths); made.append(maths)
        eng = Subject(name='English Language ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(eng); made.append(eng); db.session.flush()
        st = Student(student_id='CL' + uuid.uuid4().hex[:6], first_name='Cal', surname='Culator', gender='Male',
                     jamb_subjects='%s, %s' % (eng.name, maths.name))
        db.session.add(st); db.session.flush()
        for s in (maths, eng):
            for i in range(6):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='CALCQ %s %d' % (s.name[:5], i),
                                                option_a='1', option_b='2', option_c='3', option_d='4',
                                                correct_option='A', marks=1, topic='T', exam_year='2021'))
        db.session.commit()
        ids = (maths.id, eng.id, st.id, [m.id for m in made])
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = ids[2]
        sess['_csrf_token'] = 'tok'
    yield c, ids
    with app.app_context():
        from models import StudyCard
        StudyCard.query.filter_by(student_id=ids[2]).delete()
        StudyAnswer.query.filter_by(student_id=ids[2]).delete()
        StudyDaily.query.filter_by(student_id=ids[2]).delete()
        MockJAMBQuestion.query.filter(MockJAMBQuestion.question_text.like('CALCQ %')).delete(synchronize_session=False)
        db.session.delete(db.session.get(Student, ids[2]))
        for sid in ids[3]:
            db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def _has_calc(html):
    return 'id="calcToggle"' in html and 'id="jcCalc"' in html


def test_calculator_for_maths_practice_not_english(two):
    c, (maths, eng, _st, _m) = two
    m = c.get('/exam/mock-jamb/study/%d/go?n=5' % maths).get_data(as_text=True)
    assert _has_calc(m)
    assert 'sqrt' not in m.lower() and 'data-k="="' in m                   # basic keys only, like JAMB's
    e = c.get('/exam/mock-jamb/study/%d/go?n=5' % eng).get_data(as_text=True)
    assert 'CALCQ' in e and not _has_calc(e)


def test_calculator_in_daily_mix_with_maths(two):
    c, _ids = two
    d = c.get('/exam/mock-jamb/study/daily').get_data(as_text=True)
    assert 'CALCQ' in d and _has_calc(d)


def test_calculator_on_flashcards_for_maths_cards(app, two):
    from models import StudyCard, local_now
    c, (maths, eng, st, _m) = two
    today = local_now().date()
    with app.app_context():
        db.session.add(StudyCard(student_id=st, subject_id=eng, kind='fact', source='note', front='E fact', back='E', box=1, due=today))
        db.session.commit()
    html = c.get('/exam/mock-jamb/study/cards').get_data(as_text=True)
    assert 'E fact' in html and not _has_calc(html)
    with app.app_context():
        db.session.add(StudyCard(student_id=st, subject_id=maths, kind='fact', source='note', front='M fact', back='M', box=1, due=today))
        db.session.commit()
    assert _has_calc(c.get('/exam/mock-jamb/study/cards').get_data(as_text=True))
