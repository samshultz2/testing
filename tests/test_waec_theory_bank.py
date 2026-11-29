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


_Q55 = ('<p>The frequency table shows the marks scored by 32 students in a test.</p>\n\n'
        '<table border="2" cellpadding="4" cellspacing="0" style="width:500px"><tbody>'
        '<tr><td>Marks scored</td><td>1</td><td>2</td><td>3</td></tr>'
        '<tr><td>Number of students</td><td>2</td><td>3</td><td>4</td></tr></tbody></table>\n\n'
        '<p>a(i)&nbsp;Find the mean of the marks</p>\n\n<p>(ii) Find the median of the marks</p>')


def test_theory_table_kept_as_table_and_adverts_ignored():
    """A real myschool theory question: its table stays a table (not one cell per
    line), and the promo banner beside it is never taken as the figure."""
    from utils import myschool as ms
    from utils.mathtext import question_html
    html = ('<div class="q-area"><h1 class="mb-6">' + _Q55 + '</h1>'
            '<div class="ad"><a href="/cbt-challenge"><img src="https://myschool.ng/storage/banners/cbt-challenge.png" width="600" height="160"></a></div>'
            '</div><div class="bg-surface"><div class="flex"><h4> Explanation </h4></div>'
            '<p class="text-tx_secondary"><p>Mean = 5.3</p></p></div>'
            '<img src="https://myschool.ng/storage/classroom/promo-jamb-2027.jpg">')
    p = ms.parse_theory(html)
    lines = [x for x in p['stem'].split('\n') if x]
    assert lines[0] == 'The frequency table shows the marks scored by 32 students in a test.'
    assert lines[1] == '[table: Marks scored | 1 | 2 | 3 ; Number of students | 2 | 3 | 4]'
    assert lines[2] == 'a(i) Find the mean of the marks'
    assert p['image_url'] is None                      # neither banner
    assert '<table class="mjq-table">' in str(question_html(p['stem']))
    assert p['answer'] == 'Mean = 5.3'
    # a real figure inside the question is still kept
    fig = ms.parse_theory('<h1>Study the diagram <img src="https://myschool.ng/storage/classroom/abc123.png"></h1>')
    assert fig['image_url'] == 'https://myschool.ng/storage/classroom/abc123.png'


def test_theory_figure_on_its_own_line_kept_but_not_banners():
    from utils import myschool as ms
    html = ('<h1>Use the diagram to answer.</h1>'
            '<div><img src="https://myschool.ng/storage/classroom/fig77.png"></div>'
            '<div><img src="https://myschool.ng/storage/banners/promo.png"></div>')
    assert ms.parse_theory(html)['image_url'] == 'https://myschool.ng/storage/classroom/fig77.png'
    only_ad = '<h1>Explain demand.</h1><div><img src="https://myschool.ng/storage/banners/promo.png"></div>'
    assert ms.parse_theory(only_ad)['image_url'] is None


def test_refresh_theory_fixes_existing(app):
    from utils import myschool_harvest as mh
    with app.app_context():
        s = Subject(name='Mathematics ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.flush()
        q = MockJAMBQuestion(subject_id=s.id, question_type='theory', exam_body='WAEC', exam_year='2025',
                             source='myschool', source_ref='75923', marks=1,
                             question_text='The frequency table...\nMarks scored\n1\n2',
                             image_url='/static/uploads/mock_jamb/ad-banner.png')
        db.session.add(q); db.session.commit()
        page = ('<h1>' + _Q55 + '</h1><div><a href="/x"><img src="https://myschool.ng/storage/banners/a.png"></a></div>'
                '<div class="bg-surface"><div><h4>Explanation</h4></div><p class="t"><p>Mean = 5.3</p></p></div>')
        r = mh.refresh_theory(fetch=lambda url: page, restart=True)
        assert r['updated'] == 1 and r['pictures_removed'] == 1
        q = db.session.get(MockJAMBQuestion, q.id)
        assert '[table: Marks scored | 1 | 2 | 3 ; Number of students | 2 | 3 | 4]' in q.question_text
        assert q.image_url is None and q.answer_text == 'Mean = 5.3'
        db.session.delete(q); db.session.delete(s); db.session.commit()


_BOX = ('<div class="bg-surface"><div class="flex"><h4 class="fancy-text"> Explanation </h4><!----></div><!---->'
        '<p class="text-tx_secondary">{}</p></div>'
        '<div><button>Get Myschool\'s Detailed AI Explanation</button></div>'
        '<div><h4>Video Explanation</h4><p>No video available</p></div>')


def test_theory_answer_skips_ai_and_video_buttons_and_keeps_pictures():
    from utils import myschool as ms
    from utils.mathtext import question_html
    page = '<h1>' + _Q55 + '</h1>' + _BOX.format(
        '<p><img src="https://myschool.ng/storage/classroom/expl-table.png"></p>'
        '<p>a(i) Σfx = 167</p><p>Mean = 5.22</p>')
    p = ms.parse_theory(page)
    assert 'Detailed AI' not in p['answer'] and 'video' not in p['answer'].lower()
    lines = [x for x in p['answer'].split('\n') if x]
    assert lines == ['[img: https://myschool.ng/storage/classroom/expl-table.png]', 'a(i) Σfx = 167', 'Mean = 5.22']
    assert '<img src="https://myschool.ng/storage/classroom/expl-table.png"' in str(question_html(p['answer']))


def test_theory_answer_from_nuxt_data_when_box_is_empty():
    """The downloaded page's Explanation box can be empty — the browser fills it
    from Nuxt's embedded data — so the answer is read from there."""
    import json
    from utils import myschool as ms
    payload = json.dumps([{'question': 1, 'explanation': 2}, 'The frequency table...',
                          '<p>a(i) Mean = <strong>5.22</strong></p><table><tr><td>x</td><td>1</td></tr></table>'])
    page = ('<h1>The frequency table...</h1>' + _BOX.format('')
            + '<script type="application/json" id="__NUXT_DATA__">' + payload + '</script>')
    p = ms.parse_theory(page)
    lines = [x for x in p['answer'].split('\n') if x]
    assert lines == ['a(i) Mean = [b]5.22[/b]', '[table: x | 1]']
    # a plain JSON field works too
    page2 = '<h1>Q</h1>' + _BOX.format('') + '<script>window.x={"explanation":"<p>y = 3 + \\\\(\\\\frac{1}{2}\\\\)</p>"}</script>'
    assert ms.parse_theory(page2)['answer'] == 'y = 3 + \\(\\frac{1}{2}\\)'


def test_refresh_clears_saved_button_text(app):
    from utils import myschool_harvest as mh
    with app.app_context():
        s = Subject(name='Maths ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.flush()
        q = MockJAMBQuestion(subject_id=s.id, question_type='theory', exam_body='WAEC', exam_year='2025',
                             source='myschool', source_ref='7001', marks=1, question_text='Q',
                             answer_text="Get Myschool's Detailed AI Explanation\nVideo Explanation\nNo video available")
        db.session.add(q); db.session.commit()
        mh.refresh_theory(fetch=lambda url: '<h1>Q</h1>' + _BOX.format(''), restart=True)
        assert db.session.get(MockJAMBQuestion, q.id).answer_text is None
        db.session.delete(db.session.get(MockJAMBQuestion, q.id)); db.session.delete(s); db.session.commit()


def test_theory_answer_as_downloaded_picture_in_box_text_in_nuxt_data():
    """What myschool.ng actually sends (from the check script on a live page):
    the Explanation box holds only the worked-table picture; the written
    solution is in __NUXT_DATA__. Both are kept, picture first."""
    import json
    from utils import myschool as ms
    payload = json.dumps([{'explanation': 1},
                          '<p>a(i)&nbsp; &Sigma;fx = 167</p> <p>Mean = \\(\\frac{167}{32}\\) = 5.22</p>'])
    page = ('<h1>' + _Q55 + '</h1>'
            '<div class="bg-surface"><div class="flex"><h4 class="fancy-text"> Explanation </h4><!----></div>'
            '<div class="mb-4"><div class="relative overflow-hidden"><script src="/cdn-cgi/rocket-loader.min.js"></script>'
            '<img data-nuxt-img srcset="https://myschool.ng/storage/classroom_answers/lDp1.png 1x" alt loading="lazy" '
            'src="https://myschool.ng/storage/classroom_answers/lDp1.png"><!----></div></div>'
            '<p class="text-tx_secondary"></p></div>'
            '<div><button>Get Myschool\'s Detailed AI Explanation</button></div>'
            '<script type="application/json" id="__NUXT_DATA__">' + payload + '</script>')
    p = ms.parse_theory(page)
    lines = [x for x in p['answer'].split('\n') if x]
    assert lines == ['[img: https://myschool.ng/storage/classroom_answers/lDp1.png]',
                     'a(i) Σfx = 167', 'Mean = \\(\\frac{167}{32}\\) = 5.22']
    assert p['image_url'] is None                     # the answer's picture is not the question's


def test_download_runs_on_server_when_jobs_worker_is_on(app, auth_client, monkeypatch):
    """With the background worker on, Start hands the download to a server job
    (the page can close); each job works a slice then queues the next; Stop
    ends it; a lost job is re-queued when the page checks status."""
    from models import BackgroundJob
    from utils import myschool as ms, myschool_harvest as mh, jobs
    from tests.test_myschool import _fixture
    monkeypatch.setenv('ASYNC_JOBS', '1')
    app.config['ASYNC_JOBS'] = True
    monkeypatch.setattr(ms, 'fetch', lambda url, session, retries=3: _fixture('Q%s?' % url.split('/')[-1].split('?')[0]))
    monkeypatch.setattr(ms, 'list_question_ids', lambda *a, **k: [str(i) for i in range(500, 512)])
    monkeypatch.setattr(ms, '_session', lambda: None)
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.commit()
        sid = s.id
        BackgroundJob.query.filter_by(kind='bank_harvest').delete(); db.session.commit()
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/bank/scrape/start', data={'_csrf_token': tok, 'subject_ids': str(sid),
                                                               'exam': 'waec', 'year_from': '2019', 'year_to': '2020'})
    pub = r.get_json()
    assert pub['runner'] == 'server' and pub['status'] == 'running'
    # the page's step call no longer drives it
    assert auth_client.post('/mock-jamb/bank/scrape/step', data={'_csrf_token': tok}).get_json()['added'] == 0
    with app.app_context():
        job = BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').one()
        job.status = 'running'; db.session.commit()        # as the worker does before calling it
        mh.run_harvest_job(job, budget_s=0.01)            # a tiny slice -> queues the next
        job.status = 'done'; db.session.commit()
        assert BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').count() == 1
        for _ in range(10):                                 # the worker keeps going until done
            nxt = BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').first()
            if not nxt:
                break
            jobs.run_job(nxt.id)
        st = mh.get_state()
        assert st['status'] == 'done' and MockJAMBQuestion.query.filter_by(subject_id=sid).count() == 12
        # a lost job (worker restart) is re-queued when the page checks status
        st['status'] = 'running'; mh.save_state(st)
        BackgroundJob.query.filter_by(kind='bank_harvest').delete(); db.session.commit()
    auth_client.get('/mock-jamb/bank/scrape/status')
    with app.app_context():
        assert BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').count() == 1
    # Stop pauses it; the queued job then does nothing and queues no more
    auth_client.post('/mock-jamb/bank/scrape/stop', data={'_csrf_token': tok})
    with app.app_context():
        jobs.run_job(BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').one().id)
        assert BackgroundJob.query.filter_by(kind='bank_harvest', status='queued').count() == 0
        MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
        db.session.delete(db.session.get(Subject, sid)); db.session.commit()
    app.config['ASYNC_JOBS'] = False


def test_progress_moves_per_question_with_time_left(app, monkeypatch):
    from utils import myschool as ms, myschool_harvest as mh
    from tests.test_myschool import _fixture
    monkeypatch.setattr(ms, 'fetch', lambda url, session, retries=3: _fixture('P%s?' % url.split('/')[-1].split('?')[0]))
    monkeypatch.setattr(ms, 'list_question_ids', lambda *a, **k: [str(i) for i in range(900, 910)])
    monkeypatch.setattr(ms, '_session', lambda: None)
    with app.app_context():
        s = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.commit()
        mh.start_harvest([{'id': s.id, 'name': s.name}], exam='waec', year_min=2019, year_max=2020)
        pub = mh.harvest_step(max_questions=4)            # 4 of the first year's 10
        assert pub['cells_total'] == 2 and pub['cells_done'] == 0
        assert pub['percent'] == 20.0                      # (0 + 4/10) / 2
        assert pub['cell_done'] == 4 and pub['cell_total'] == 10
        st = mh.get_state(); st['run_base_s'] = 100; mh.save_state(st)
        pub = mh._public(mh.get_state())
        assert pub['eta_s'] is not None and 350 <= pub['eta_s'] <= 420   # 100s for 20% -> ~400s left
        paused = mh.pause_harvest()
        assert paused['eta_s'] is None and paused['elapsed_s'] >= 100
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete()
        db.session.delete(s); db.session.commit()


_COMPLETE = ('<table><tr><td>x</td><td>0°</td><td>30°</td><td>60°</td><td>90°</td><td>120°</td><td>150°</td><td>180°</td></tr>'
             '<tr><td>y</td><td>1.0</td><td>0</td><td></td><td>&nbsp;</td><td></td><td></td><td>1.0</td></tr></table>')


def test_complete_the_table_keeps_blank_cells_in_place():
    """'Copy and complete the table': blanks keep their columns, so 1.0 stays
    under 180°, not under 60°."""
    from utils import myschool as ms
    from utils.mathtext import question_html
    from tests.test_myschool import _fixture
    want = '[table: x | 0° | 30° | 60° | 90° | 120° | 150° | 180° ; y | 1.0 | 0 |  |  |  |  | 1.0]'
    th = ms.parse_theory('<h1><p>(a) Copy and complete the table.</p>' + _COMPLETE + '</h1>')
    assert str(question_html(th['stem'])).count('<td></td>') == 4 and '<td>0</td><td></td>' in str(question_html(th['stem']))
    ob = ms.parse_detail(_fixture('Complete the table. ' + _COMPLETE))
    assert ob['stem'].endswith(want)
    html = str(question_html(want))
    assert html.count('<td></td>') == 4 and html.endswith('<td>1.0</td></tr></table></div>')
    # merged cells keep the columns too
    from bs4 import BeautifulSoup
    t = BeautifulSoup('<table><tr><td colspan="2">A</td><td>B</td></tr><tr><td>1</td><td>2</td><td>3</td></tr></table>',
                      'html.parser').table
    assert ms._serialize_table(t) == 'A |  | B ; 1 | 2 | 3'


def test_refresh_tables_fixes_slid_values(app):
    from utils import myschool_harvest as mh
    from tests.test_myschool import _fixture
    with app.app_context():
        s = Subject(name='Maths ' + uuid.uuid4().hex[:4], is_active=True); db.session.add(s); db.session.flush()
        old = 'Complete the table. [table: x | 0° | 30° | 60° | 90° | 120° | 150° | 180° ; y | 1.0 | 0 | 1.0]'
        q = MockJAMBQuestion(subject_id=s.id, source='myschool', source_ref='4242', exam_body='WAEC', exam_year='1995',
                             question_text=old, option_a='a', option_b='b', correct_option='A', marks=1)
        db.session.add(q); db.session.commit()
        r = mh.refresh_tables(fetch=lambda url: _fixture('Complete the table. ' + _COMPLETE), restart=True)
        assert r['updated'] == 1
        assert db.session.get(MockJAMBQuestion, q.id).question_text.endswith('y | 1.0 | 0 |  |  |  |  | 1.0]')
        db.session.delete(db.session.get(MockJAMBQuestion, q.id)); db.session.delete(s); db.session.commit()


def test_bold_inside_table_cells():
    """Bold header cells ([b]x[/b]) stay bold and don't end the table early;
    marks an earlier download saved as '[b)x[/b)' are read as bold too."""
    from bs4 import BeautifulSoup
    from utils import myschool as ms
    from utils.mathtext import question_html
    soup = BeautifulSoup('<h1>Copy and complete<table><tr><td><strong>x</strong></td><td><strong>0°</strong></td>'
                         '<td><strong>60°</strong></td></tr><tr><td><strong>y</strong></td><td><strong>2.0</strong></td>'
                         '<td></td></tr></table></h1>', 'html.parser')
    p = ms.parse_theory(str(soup))
    html = str(question_html(p['stem']))
    assert '<th><b>x</b></th><th><b>0°</b></th><th><b>60°</b></th>' in html
    assert '<td><b>y</b></td><td><b>2.0</b></td><td></td>' in html and '[b' not in html
    old = str(question_html('[table: [b)x[/b) | [b)0°[/b) ; [b)y[/b) | [b)2.0[/b)]'))
    assert '<th><b>x</b></th>' in old and '<td><b>2.0</b></td>' in old and '[b' not in old
