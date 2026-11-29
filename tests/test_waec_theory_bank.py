"""WAEC/NECO questions and theory in the bank: kept out of JAMB mocks unless a
mock opts in (objective only; theory never), shown and edited in the bank, and
downloaded from myschool.ng with their model answers."""
import uuid

import pytest

from models import db, Subject, MockJAMBQuestion, MockJAMBExam, AcademicSession
from tests.conftest import auth_csrf


@pytest.fixture
def bank(app):
    with app.app_context():
        s = Subject(name='Geography ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()

        def q(text, body, qtype='objective', **kw):
            return MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, section=None, question_text=text,
                                    option_a='a', option_b='b', correct_option='A', marks=1,
                                    exam_body=body, question_type=qtype, **kw)
        rows = [q('JAMBQ', 'JAMB'), q('BOTHQ', 'Both'), q('NONEQ', None), q('WAECQ', 'WAEC'),
                q('NECOQ', 'NECO'),
                MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, question_text='THEORYQ explain',
                                 exam_body='WAEC', question_type='theory', answer_text='Because MODEL', marks=1)]
        db.session.add_all(rows)
        ses = AcademicSession.query.first() or AcademicSession(name='2025/2026', is_active=True)
        db.session.add(ses); db.session.flush()
        import datetime as _dt
        ex = MockJAMBExam(name='Pool test ' + uuid.uuid4().hex[:4], exam_number=1, session_id=ses.id,
                          exam_date=_dt.date(2026, 3, 1))
        db.session.add(ex); db.session.commit()
        ids = {r.question_text.split()[0]: r.id for r in rows}
        sid, eid = s.id, ex.id
    yield sid, eid, ids
    with app.app_context():
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(MockJAMBExam, eid))
        db.session.delete(db.session.get(Subject, sid)); db.session.commit()


def _pool_texts(app, eid, sid):
    from utils.mock_jamb_sitting import _subject_pool
    with app.app_context():
        _p, rows = _subject_pool(db.session.get(MockJAMBExam, eid), sid)
        return {r.question_text.split()[0] for r in rows}


def test_jamb_mock_skips_waec_neco_and_theory_by_default(app, bank):
    sid, eid, _ = bank
    assert _pool_texts(app, eid, sid) == {'JAMBQ', 'BOTHQ', 'NONEQ'}


def test_mock_can_opt_in_to_waec_objective_but_never_theory(app, bank):
    sid, eid, _ = bank
    with app.app_context():
        db.session.get(MockJAMBExam, eid).extra_bodies = 'WAEC'; db.session.commit()
    assert _pool_texts(app, eid, sid) == {'JAMBQ', 'BOTHQ', 'NONEQ', 'WAECQ'}


def test_blueprint_page_saves_the_opt_in(app, auth_client, bank):
    sid, eid, _ = bank
    html = auth_client.get('/mock-jamb/exam/%d/blueprint' % eid).get_data(as_text=True)
    assert 'Also use WAEC objective questions' in html and 'name="extra_bodies" value="NECO"' in html
    tok = auth_csrf(auth_client)
    auth_client.post('/mock-jamb/exam/%d/blueprint' % eid,
                     data={'_csrf_token': tok, 'extra_bodies_present': '1', 'extra_bodies': ['WAEC', 'BOGUS']})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).extra_bodies == 'WAEC'
    auth_client.post('/mock-jamb/exam/%d/blueprint' % eid, data={'_csrf_token': tok, 'extra_bodies_present': '1'})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).extra_bodies is None


def test_bank_shows_theory_with_answer_and_filters_by_type(app, auth_client, bank):
    sid, _eid, _ = bank
    html = auth_client.get('/mock-jamb/bank?subject_id=%d' % sid).get_data(as_text=True)
    assert 'THEORYQ' in html and 'Model answer' in html and 'Because MODEL' in html and 'name="qtype"' in html
    th = auth_client.get('/mock-jamb/bank?subject_id=%d&qtype=theory' % sid).get_data(as_text=True)
    assert 'THEORYQ' in th and 'JAMBQ' not in th
    ob = auth_client.get('/mock-jamb/bank?subject_id=%d&qtype=objective' % sid).get_data(as_text=True)
    assert 'THEORYQ' not in ob and 'JAMBQ' in ob


def test_edit_theory_question_without_options(app, auth_client, bank):
    sid, _eid, ids = bank
    qid = ids['THEORYQ']
    html = auth_client.get('/mock-jamb/bank/question/%d/edit' % qid).get_data(as_text=True)
    assert 'name="answer_text"' in html and 'name="option_a"' not in html
    tok = auth_csrf(auth_client)
    auth_client.post('/mock-jamb/bank/question/%d/edit' % qid,
                     data={'_csrf_token': tok, 'question_text': 'THEORYQ revised', 'answer_text': 'New answer',
                           'exam_body': 'WAEC', 'marks': '10'})
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        assert q.question_text == 'THEORYQ revised' and q.answer_text == 'New answer'
        assert q.question_type == 'theory' and q.exam_body == 'WAEC' and q.marks == 10


def test_parse_theory_page():
    from utils import myschool as ms
    html = """<div class="card"><div class="qwrap"><h1>(a) Define <b>weathering</b>.</h1>
      <p>(b) State <u>two</u> factors that affect it.</p></div>
      <div class="ans"><h3>Explanation</h3><p>(a) Weathering is the breakdown of rocks in place.</p>
      <p>(b) Climate; rock type.</p></div>
      <div><h3>Contributions</h3><p>Nice one</p></div></div>"""
    p = ms.parse_theory(html)
    assert p['stem'].startswith('(a) Define [b]weathering[/b].')
    assert '(b) State [u]two[/u] factors' in p['stem']
    assert p['answer'].startswith('(a) Weathering is the breakdown') and 'Climate; rock type.' in p['answer']
    assert 'Nice one' not in p['answer']
    assert ms.listing_url('geography', 'waec', 2019, 2, 'theory').endswith('&page=2&type=theory')


def test_harvest_saves_theory_tagged(app, monkeypatch):
    from utils import myschool as ms, myschool_harvest as mh
    page = """<h1>Explain the term <b>erosion</b>.</h1><div><h3>Answer</h3><p>Removal of soil.</p></div>"""
    monkeypatch.setattr(ms, 'fetch', lambda url, session, retries=3: page)
    monkeypatch.setattr(ms, 'list_question_ids', lambda *a, **k: ['9001'] if k.get('kind') == 'theory' else [])
    monkeypatch.setattr(ms, '_session', lambda: None)
    with app.app_context():
        s = Subject(name='Agric ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.commit()
        mh.start_harvest([{'id': s.id, 'name': s.name}], exam='waec', year_min=2019, year_max=2019,
                         kinds=['objective', 'theory'])
        for _ in range(5):
            st = mh.harvest_step(10)
            if st['status'] == 'done':
                break
        q = MockJAMBQuestion.query.filter_by(subject_id=s.id).one()
        assert q.question_type == 'theory' and q.exam_body == 'WAEC'
        assert q.question_text == 'Explain the term [b]erosion[/b].' and q.answer_text == 'Removal of soil.'
        assert not q.option_a and not q.correct_option
        # JAMB downloads never fetch theory
        st = mh.start_harvest([{'id': s.id, 'name': s.name}], exam='jamb', kinds=['theory'])
        assert st.get('kinds') == ['objective']
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete()
        db.session.delete(s); db.session.commit()


_MJ = ('<span class="MathJax_Preview" style="display:none;"></span><span class="MathJax" id="MathJax-Element-120-Frame">'
       '<nobr aria-hidden="true"><span class="math"><span class="mn">1</span><span class="mi">x</span>'
       '<span class="mn">2</span></span></nobr><span class="MJX_Assistive_MathML" role="presentation"><math>'
       '<mfrac><mn>1</mn><msup><mi>x</mi><mn>2</mn></msup></mfrac></math></span></span>'
       '<script type="math/tex" id="MathJax-Element-120">\\frac{1}{x^2}</script>')


def _real_page(answer_html):
    return ('<div><h1 class="mb-6 text-xl font-semibold">Write an article for your school magazine.</h1></div>'
            '<div class="bg-surface px-4 py-3 rounded-xl flex-1 space-y-1"><div class="flex justify-between items-center">'
            '<h4 class="font-semibold fancy-text text-sm"> Explanation </h4><!----></div><!---->'
            '<p class="text-tx_secondary">' + answer_html + '</p></div>')


def test_parse_theory_real_myschool_explanation():
    """The answer box as myschool.ng renders it: the 'Explanation' heading in its
    own title row, the answer in the next block, bold paragraphs kept."""
    from utils import myschool as ms
    p = ms.parse_theory(_real_page(
        '<p><strong>REVIVING THE HEARTBEAT OF LEARNING: THE CASE FOR SCHOOL CLUBS AND SOCIETIES</strong></p>\n\n'
        '<p><strong>By: Oluoma Chidi</strong></p>\n\n<p>In the modern educational landscape, there is a growing, '
        'dangerous tendency&nbsp;to view schools solely as "grade factories."</p>\n\n<p>Firstly, clubs and societies...</p>'))
    assert p['stem'] == 'Write an article for your school magazine.'
    lines = [x for x in p['answer'].split('\n') if x]
    assert lines[0] == '[b]REVIVING THE HEARTBEAT OF LEARNING: THE CASE FOR SCHOOL CLUBS AND SOCIETIES[/b]'
    assert lines[1] == '[b]By: Oluoma Chidi[/b]'
    assert 'dangerous tendency to view schools' in p['answer'] and 'Firstly, clubs' in p['answer']


def test_parse_theory_keeps_mathjax_as_tex():
    """myschool's maths is rendered MathJax; the source formula is kept."""
    from utils import myschool as ms
    p = ms.parse_theory(_real_page('<p>a.&nbsp;y = c + k(' + _MJ + ') where c and k are constant</p>\n\n'
                                   '<p>b.&nbsp;when x = 1, y = 11</p>'))
    a = [x for x in p['answer'].split('\n') if x]
    assert a[0] == 'a. y = c + k(\\(\\frac{1}{x^2}\\)) where c and k are constant'
    assert a[1] == 'b. when x = 1, y = 11'
    # objective pages get the same treatment
    from tests.test_myschool import _fixture
    q = ms.parse_detail(_fixture('Simplify ' + _MJ))
    assert q['stem'] == 'Simplify \\(\\frac{1}{x^2}\\)'


def test_theory_pass_skips_objective_pages_and_objective_pass_keeps_theory(app, monkeypatch):
    from utils import myschool as ms, myschool_harvest as mh
    from tests.test_myschool import _fixture
    pages = {'1': _fixture('An objective question?'), '2': _real_page('<p>The model answer.</p>')}
    monkeypatch.setattr(ms, 'fetch', lambda url, session, retries=3: pages[url.split('/')[-1].split('?')[0]])
    monkeypatch.setattr(ms, 'list_question_ids', lambda *a, **k: ['1', '2'])
    monkeypatch.setattr(ms, '_session', lambda: None)
    with app.app_context():
        s = Subject(name='English ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.commit()
        mh.start_harvest([{'id': s.id, 'name': s.name}], exam='waec', year_min=2020, year_max=2020,
                         kinds=['objective', 'theory'])
        for _ in range(6):
            if mh.harvest_step(10)['status'] == 'done':
                break
        rows = {q.source_ref: q for q in MockJAMBQuestion.query.filter_by(subject_id=s.id).all()}
        assert set(rows) == {'1', '2'}                      # each saved once
        assert rows['1'].question_type in (None, 'objective') and rows['1'].correct_option
        assert rows['2'].question_type == 'theory' and rows['2'].answer_text == 'The model answer.'
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete()
        db.session.delete(s); db.session.commit()


def test_delete_everything_matching_filters_and_selected(app, auth_client, bank):
    """'Delete all N matching these filters' (e.g. WAEC 2026) and Select mode."""
    from models import MockJAMBPassage
    sid, _eid, ids = bank
    with app.app_context():
        for i, q in enumerate(MockJAMBQuestion.query.filter_by(subject_id=sid).all()):
            q.exam_year = '2026' if q.exam_body == 'WAEC' else '2020'
        p = MockJAMBPassage(subject_id=sid, title='P', body='A passage body ' * 20)
        db.session.add(p); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=sid, passage_id=p.id, question_text='PASSQ', option_a='a',
                                        option_b='b', correct_option='A', marks=1, exam_body='WAEC', exam_year='2026'))
        db.session.commit()
        pid = p.id
    html = auth_client.get('/mock-jamb/bank?subject_id=%d&exam_body=WAEC&year=2026' % sid).get_data(as_text=True)
    assert 'Delete all 3' in html and 'data-qsel="qbSel"' in html and 'class="qsel-box"' in html
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/bank/delete-bulk', data={
        '_csrf_token': tok, 'subject_id': sid, 'scope': 'filtered', 'exam_body': 'WAEC', 'year': '2026',
        'next': '/mock-jamb/bank?subject_id=%d&exam_body=WAEC&year=2026' % sid})
    assert r.status_code == 302 and 'exam_body=WAEC' in r.headers['Location']
    with app.app_context():
        left = {q.question_text.split()[0] for q in MockJAMBQuestion.query.filter_by(subject_id=sid).all()}
        assert left == {'JAMBQ', 'BOTHQ', 'NONEQ', 'NECOQ'}            # WAEC 2026 (incl. theory + passage) gone
        assert db.session.get(MockJAMBPassage, pid) is None            # its emptied passage too
    # no filters -> refused (that's what "Everything" is for)
    auth_client.post('/mock-jamb/bank/delete-bulk', data={'_csrf_token': tok, 'subject_id': sid, 'scope': 'filtered'})
    with app.app_context():
        assert MockJAMBQuestion.query.filter_by(subject_id=sid).count() == 4
    # Select mode: tick two
    auth_client.post('/mock-jamb/bank/delete-selected', data={'_csrf_token': tok, 'ids': [ids['JAMBQ'], ids['NECOQ']],
                                                              'next': '/mock-jamb/bank?subject_id=%d' % sid})
    with app.app_context():
        left = {q.question_text.split()[0] for q in MockJAMBQuestion.query.filter_by(subject_id=sid).all()}
        assert left == {'BOTHQ', 'NONEQ'}
