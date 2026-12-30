"""A bank question saved as the wrong type (theory/objective) can be changed
on the website and in the staff app's editor."""
import uuid

from tests.test_mock_figures import _admin, _csrf
from tests.test_api_v1_staff_site import _hdr
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)


def _theory(app, **kw):
    from models import db, Subject, MockJAMBQuestion
    with app.app_context():
        s = Subject(name=f'Chemistry {uuid.uuid4().hex[:5]}', is_active=True)
        db.session.add(s); db.session.flush()
        q = MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, question_type='theory', marks=1,
                             question_text='When a crystal was added to its solution, it did not dissolve. The solution was', **kw)
        db.session.add(q); db.session.commit()
        return q.id


def test_website_changes_theory_to_objective_and_back(app):
    from models import db, MockJAMBQuestion
    qid = _theory(app, answer_text='Saturated.')
    c = _admin(app)
    url = f'/mock-jamb/bank/question/{qid}/edit'
    page = c.get(url).get_data(as_text=True)
    assert 'Theory (written, no options)' in page and 'Change to objective' in page and 'name="option_a"' not in page
    page = c.get(url + '?as=objective').get_data(as_text=True)
    assert 'name="option_a"' in page and 'changes when you save' in page and 'value="objective"' in page
    form = {'_csrf_token': _csrf(c), 'question_type': 'objective', 'question_text': 'The solution was',
            'option_a': 'saturated', 'option_b': '', 'option_c': '', 'option_d': '', 'correct_option': 'A'}
    r = c.post(url, data=form)                                # options missing: refused, nothing changed
    assert r.status_code in (302, 303) and 'as=objective' in r.headers['Location']
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, qid).question_type == 'theory'
    form.update(_csrf_token=_csrf(c), option_b='unsaturated', option_c='supersaturated', option_d='dilute')
    assert c.post(url, data=form).status_code in (302, 303)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        assert (q.question_type, q.correct_option, q.option_c) == ('objective', 'A', 'supersaturated')
        assert q.answer_text == 'Saturated.'                  # kept: switching back brings it back
    r = c.post(url, data={'_csrf_token': _csrf(c), 'question_type': 'theory', 'question_text': 'The solution was',
                          'answer_text': 'Saturated.', 'marks': '1'})
    assert r.status_code in (302, 303)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        assert q.question_type == 'theory' and q.option_a == 'saturated'


def test_staff_app_editor_offers_the_switch_for_a_saved_question(client, school, app):
    qid = _theory(app)
    h = _hdr(client, 'sapp_admin')
    page = client.get(f'/api/v1/staff/cbt/question-editor?mock_question_id={qid}', headers=h).get_data(as_text=True)
    assert 'Type of question' in page and 'name="question_type" value="objective"' in page
