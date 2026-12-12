"""Class tests in calculation subjects (Maths, Physics, …) get the same
JAMB-style on-screen calculator as Mock JAMB and the study area; other
subjects don't."""
from models import db, CBTExam, Subject
from tests.test_exam_mathjax_skip import _cbt_exam, _cbt_take, _get_or_create

_TOGGLE = b'id="calcToggle"'
_PANEL = b'id="jcCalc"'


def _set_subject(app, eid, name):
    with app.app_context():
        subj = _get_or_create(Subject, name=name)
        db.session.get(CBTExam, eid).subject_id = subj.id
        db.session.commit()


def test_maths_class_test_has_calculator(app):
    eid, sid = _cbt_exam(app, 'CALCMATH', 'What is 12 x 12?', ('144', '124', '142', '122'))
    _set_subject(app, eid, 'Mathematics')
    r = _cbt_take(app, eid, sid)
    assert r.status_code == 200
    assert _TOGGLE in r.data and _PANEL in r.data
    assert r.data.lstrip().startswith(b'<!DOCTYPE html>')


def test_english_class_test_has_no_calculator(app):
    eid, sid = _cbt_exam(app, 'CALCENG', 'Pick the synonym of big.', ('large', 'small', 'thin', 'short'))
    _set_subject(app, eid, 'English Language')
    r = _cbt_take(app, eid, sid)
    assert r.status_code == 200
    assert _TOGGLE not in r.data and _PANEL not in r.data
