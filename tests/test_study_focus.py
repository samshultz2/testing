"""Until JAMB is over the study area stays on the student's JAMB subjects;
flashcards show the explanation after an answer (AI-written ones marked)."""
import datetime
import uuid

from models import db, Subject, Student, MockJAMBQuestion, SchoolSettings
from tests.test_study import setup  # noqa: F401  (fixture)


def _set_exam(app, day):
    with app.app_context():
        SchoolSettings.set('study_exam_date', day.isoformat() if day else '', 'string', 'test')


def test_only_jamb_subjects_until_jamb_is_over(app, setup):
    from utils import study
    c, sid, stid, ids = setup
    with app.app_context():
        other = Subject(name='Geography ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(other); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=other.id, question_text='GEOQ', option_a='a', option_b='b',
                                        correct_option='A', marks=1))
        db.session.commit()
        oid = other.id
    try:
        for day, focused in ((datetime.date.today() + datetime.timedelta(days=30), True), (None, True),
                             (datetime.date.today() - datetime.timedelta(days=1), False)):
            _set_exam(app, day)
            with app.test_request_context():
                st = db.session.get(Student, stid)
                got = {s['id'] for s in study.subjects_for(st)}
                assert study.jamb_focus(st) is focused
                assert sid in got and (oid in got) is (not focused)
        # direct links to another subject go back to the study home until JAMB is over
        _set_exam(app, datetime.date.today() + datetime.timedelta(days=30))
        r = c.get('/exam/mock-jamb/study/%d' % oid)
        assert r.status_code == 302 and r.headers['Location'].rstrip('/').endswith('/exam/mock-jamb/study')
        assert c.get('/exam/mock-jamb/study/%d' % sid).status_code == 200
        with app.test_request_context():
            st = db.session.get(Student, stid)
            assert study.subject_allowed(st, sid) and not study.subject_allowed(st, oid)
        _set_exam(app, datetime.date.today() - datetime.timedelta(days=1))
        assert c.get('/exam/mock-jamb/study/%d' % oid).status_code == 200
        # a student with no JAMB subjects keeps every subject
        _set_exam(app, None)
        with app.test_request_context():
            st = db.session.get(Student, stid)
            st.jamb_subjects = None
            assert not study.jamb_focus(st) and oid in {s['id'] for s in study.subjects_for(st)}
            db.session.rollback()
    finally:
        _set_exam(app, None)
        with app.app_context():
            MockJAMBQuestion.query.filter_by(subject_id=oid).delete()
            db.session.delete(db.session.get(Subject, oid)); db.session.commit()


def test_flashcards_show_ai_explanations_marked_but_not_on_novel_questions(app):
    from utils.study_coach import _shows_why
    q = MockJAMBQuestion(explanation='Because', explanation_source='ai', section='')
    assert _shows_why(q)
    q.section = 'novel'
    assert not _shows_why(q)
    assert _shows_why(MockJAMBQuestion(explanation='Because', explanation_source='staff', section='novel'))
    assert not _shows_why(MockJAMBQuestion(explanation='', explanation_source='staff'))
