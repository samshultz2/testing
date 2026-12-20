"""Needs-images queue: every bank question whose wording points at a picture it
doesn't have is listed (not only ones flagged on import), held out of exams,
and stays cleared once an admin rules it a false alarm."""
import re
import uuid

from config import Config
from tests.conftest import login_token


def _admin(app):
    c = app.test_client()
    c.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': login_token(c)})
    return c


def _csrf(c):
    return re.search(r'name="csrf-token" content="([0-9a-f]+)"',
                     c.get('/students').get_data(as_text=True)).group(1)


def _q(subject_id, text, **kw):
    from models import MockJAMBQuestion
    return MockJAMBQuestion(mock_exam_id=None, subject_id=subject_id, question_text=text,
                            option_a='a', option_b='b', option_c='c', option_d='d',
                            correct_option='A', marks=1, **kw)


def test_mentions_figure_words_and_false_alarms():
    from utils.mock_figures import mentions_figure as m
    for t in ('Use the diagram above', 'In Fig. 2, find x', 'From the graph shown, find the slope',
              'The circuit shown below', 'Study the map below', 'the figure shown is a rhombus',
              'Name the part labelled X'):
        assert m(t), t
    for t in ('Identify the figure of speech', 'Correct to 3 significant figures', 'Graphite is',
              'Read paragraph 2', 'What is 2 + 2?', None, '',
              # ask about or for a picture, but none is shown with the question
              'The slope of a straight line displacement time graph indicates the',
              'not drawing current continuously for long periods',
              '(a) Explain with the aid of a diagram what is meant by the moment of a force',
              '(a) Draw a labelled diagram of a vacuum flask.', 'Sketch the graph of y = x^2',
              'What is the gradient of the graph of y = 2x + 3?', 'Plot a graph of V against I'):
        assert not m(t), t
    assert m('Choose one', 'see the diagram')                 # options count too


def test_queue_lists_unflagged_figure_questions_and_sync_round_trip(app):
    from models import db, Subject, MockJAMBQuestion, MockJAMBPassage
    from utils import mock_figures
    with app.app_context():
        s = Subject(name='Fig ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        worded = _q(s.id, 'In the diagram above, find angle PQR.')
        plain = _q(s.id, 'Solve 2x + 3 = 11.')
        has_img = _q(s.id, 'Use the graph below.', image_url='/static/img/logo-mark.svg')
        gone = _q(s.id, 'Name the parts.', image_url='/static/uploads/mock_jamb/gone-%s.png' % uuid.uuid4().hex)
        p = MockJAMBPassage(subject_id=s.id, body='Study the figure below.', image_url='/static/favicon.ico')
        db.session.add(p); db.session.flush()
        via_passage = _q(s.id, 'What does the passage show?', passage_id=p.id)
        flagged = _q(s.id, 'Name this organ.', needs_image=True, image_required=True, source='myschool')
        loose = _q(s.id, 'A velocity-time graph is a straight line when', needs_image=True, source='myschool')
        db.session.add_all([worded, plain, has_img, gone, via_passage, flagged, loose]); db.session.commit()
        ids = dict(worded=worded.id, plain=plain.id, has_img=has_img.id, passage=via_passage.id,
                   flagged=flagged.id, gone=gone.id, subject=s.id, loose=loose.id)
        mock_figures.sync(force=True)
        get = lambda k: db.session.get(MockJAMBQuestion, ids[k])
        db.session.expire_all()
        assert get('worded').needs_image is True
        assert not get('plain').needs_image and not get('has_img').needs_image
        assert not get('passage').needs_image                       # passage carries the picture
        assert get('flagged').needs_image is True                   # staff said it needs one
        assert get('loose').needs_image is False                    # an old word-only flag clears
        assert get('gone').needs_image is True                      # its file is missing
        assert mock_figures.reason(get('gone')) == 'Picture file is missing'
        assert mock_figures.reason(get('worded')).startswith('Mentions')
        assert mock_figures.reason(get('flagged')) == 'Marked as needing a picture'

    c = _admin(app)
    html = c.get('/mock-jamb/bank/needs-images?subject_id=%d' % ids['subject']).get_data(as_text=True)
    assert 'find angle PQR' in html and 'Name this organ' in html
    assert 'Solve 2x + 3 = 11' not in html and 'What does the passage show' not in html
    assert 'Questions needing images' in html

    # "No image needed" sticks: the wording still matches, but it never re-enters the queue.
    r = c.post('/mock-jamb/bank/question/%d/set-image' % ids['worded'],
               data={'_csrf_token': _csrf(c), 'dismiss': '1'}, follow_redirects=True)
    assert r.status_code == 200
    with app.app_context():
        mock_figures.sync(force=True)
        q = db.session.get(MockJAMBQuestion, ids['worded'])
        assert q.needs_image is False and q.image_not_needed is True
    html = c.get('/mock-jamb/bank/needs-images?subject_id=%d' % ids['subject']).get_data(as_text=True)
    assert 'find angle PQR' not in html


def test_bulk_dismiss_marks_not_needed(app):
    from models import db, Subject, MockJAMBQuestion
    with app.app_context():
        s = Subject(name='FigB ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        a, b = _q(s.id, 'From the graph, find y.'), _q(s.id, 'Fig. 3 shows a lever.')
        db.session.add_all([a, b]); db.session.commit()
        ids = [a.id, b.id]
    c = _admin(app)
    c.get('/mock-jamb/bank/needs-images')                          # sync flags them
    c.post('/mock-jamb/bank/needs-images/bulk',
           data={'_csrf_token': _csrf(c), 'action': 'dismiss', 'question_ids': ','.join(map(str, ids))})
    with app.app_context():
        from utils import mock_figures
        mock_figures.sync(force=True)
        for qid in ids:
            q = db.session.get(MockJAMBQuestion, qid)
            assert q.needs_image is False and q.image_not_needed is True


def test_fix_degrees():
    from utils.mock_figures import fix_degrees
    assert fix_degrees('185 o') == '185°' and fix_degrees('22.5o') == '22.5°'
    assert fix_degrees('zero') == 'zero' and fix_degrees('2 or 3') == '2 or 3' and fix_degrees(None) is None


def test_import_copies_outside_pictures_and_repair(app, monkeypatch):
    """A pasted link to another site's picture is saved on this server; one that
    can't be downloaded sends the question to the needs-images list. The repair
    button does the same for links already in the bank, and fixes '185 o'."""
    from models import db, Subject, MockJAMBQuestion
    from utils import mock_figures
    monkeypatch.setattr(mock_figures, 'save_copy',
                        lambda url: None if 'bad' in url else '/static/img/logo-mark.svg')
    with app.app_context():
        s = Subject(name='FigImp ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.commit()
        sid = s.id
    c = _admin(app)
    rows = ('Q good? | 185 o | 200 o | b | c | A | | | | 2020 | https://myschool.ng/storage/good.png\n'
            'Q bad? | a | b | c | d | A | | | | 2020 | https://myschool.ng/storage/bad.png')
    c.post('/mock-jamb/bank/import', data={'_csrf_token': _csrf(c), 'subject_id': sid, 'rows': rows})
    with app.app_context():
        good = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='Q good?').one()
        bad = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='Q bad?').one()
        assert good.image_url == '/static/img/logo-mark.svg' and good.option_a == '185°'
        assert bad.image_url is None and bad.needs_image is True
        old = MockJAMBQuestion(mock_exam_id=None, subject_id=sid, question_text='Old link',
                               option_a='90 o', option_b='b', option_c='c', option_d='d', correct_option='A',
                               marks=1, image_url='https://myschool.ng/storage/old.png')
        db.session.add(old); db.session.commit()
        oid = old.id
    r = c.post('/mock-jamb/bank/images/repair', data={'_csrf_token': _csrf(c)}, follow_redirects=True)
    assert 'saved' in r.get_data(as_text=True)
    with app.app_context():
        o = db.session.get(MockJAMBQuestion, oid)
        assert o.image_url == '/static/img/logo-mark.svg' and o.option_a == '90°'


def test_myschool_source_links(app):
    """Questions from myschool link back to their page; pasted ones keep the
    link from the 12th column; anything else gets a myschool.ng search."""
    from models import db, Subject, MockJAMBQuestion
    from utils.mock_figures import source_link
    with app.app_context():
        s = Subject(name='Mathematics' if not Subject.query.filter_by(name='Mathematics').first()
                    else 'Maths ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        harvested = _q(s.id, 'In the diagram, find x.', source='myschool', source_ref='4321',
                       exam_body='JAMB', exam_year='2015')
        pasted = _q(s.id, 'In the figure, AB is parallel to CD then x + y + z is', source='paste')
        db.session.add_all([harvested, pasted]); db.session.commit()
        url, exact = source_link(harvested)
        assert exact and '/classroom/' in url and url.split('?')[0].endswith('/4321')
        assert 'exam_type=jamb' in url and 'exam_year=2015' in url
        url, exact = source_link(pasted)
        assert not exact and url.startswith('https://www.google.com/search?q=') and 'myschool.ng' in url
        sid = s.id
    c = _admin(app)
    row = ('Q with link? | a | b | c | d | A | | | | 2016 | | '
           'https://myschool.ng/classroom/mathematics/98765?exam_type=jamb&exam_year=2016')
    c.post('/mock-jamb/bank/import', data={'_csrf_token': _csrf(c), 'subject_id': sid, 'rows': row})
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='Q with link?').one()
        assert q.source == 'myschool' and q.source_ref == '98765'
        assert source_link(q)[0].split('?')[0].endswith('/98765')
    html = c.get('/mock-jamb/bank/needs-images?subject_id=%d' % sid).get_data(as_text=True)
    assert 'Open on myschool.ng' in html and 'Find on myschool.ng' in html


def test_fix_powers_raises_lost_exponents_only_in_maths():
    from utils.mock_figures import fix_powers as f
    assert f('y = kx 2') == 'y = kx²'
    assert f('x 2 = y 2 - k') == 'x² = y² - k'
    assert f('(x + 1) 2 = 9') == '(x + 1)² = 9'
    assert f('2x 2 + 3x - 1') == '2x² + 3x - 1'
    assert f('Area = 12 cm 2') == 'Area = 12 cm²'
    for t in ('Paper 2', 'x = 2', 'y = 3x + 2', 'If a = 3, b is 2 more', '10 2 = 100', None, ''):
        assert f(t) == t


def test_parser_keeps_superscripts_and_subscripts():
    from utils import myschool as ms
    from tests.test_myschool import _fixture
    html = _fixture('Simplify x<sup>2</sup> + H<sub>2</sub>O').replace('<p>Lagos</p>', '<p>y = kx<sup>2</sup></p>')
    p = ms.parse_detail(html)
    assert p['stem'] == 'Simplify x² + H₂O' and p['options'][0] == 'y = kx²'


def test_sync_repairs_existing_powers(app):
    from models import db, Subject, MockJAMBQuestion
    from utils import mock_figures
    with app.app_context():
        s = Subject(name='Pow ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        q = MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, correct_option='B', marks=1,
                             question_text='If K is a constant, which equation best describes the parabola?',
                             option_a='y = kx 2', option_b='x = y 2 - k', option_c='y = k - x 2', option_d='x 2 = y 2 - k')
        db.session.add(q); db.session.commit()
        mock_figures.sync(force=True)
        q = db.session.get(MockJAMBQuestion, q.id)
        assert [q.option_a, q.option_b, q.option_c, q.option_d] == ['y = kx²', 'x = y² - k', 'y = k - x²', 'x² = y² - k']


def test_fix_powers_without_space():
    from utils.mock_figures import fix_powers as f
    assert f('y = kx2') == 'y = kx²'
    assert f('2x2 + 3x - 1') == '2x² + 3x - 1'
    assert f('(x + 1)2 = 9') == '(x + 1)² = 9'
    assert f('v2 = u2 + 2as') == 'v² = u² + 2as'
    assert f('Area = 12 cm2') == 'Area = 12 cm²'
    # subscripts and chemical formulas are left alone
    for t in ('(y2 - y1)/(x2 - x1)', 'x1 + x2 = 5', 'H2O + CO2 = ?', 'CaCl2 + H2SO4 =', 'x23 + 1 ='):
        assert f(t) == t


def test_needs_images_page_size(app):
    from models import db, Subject, MockJAMBQuestion
    with app.app_context():
        s = Subject(name='PerPage ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        for i in range(45):
            db.session.add(_q(s.id, 'Use the diagram above to answer item %d.' % i))
        db.session.commit()
        sid = s.id
    c = _admin(app)
    count = lambda html: len(re.findall(r'class="ni-q"', html))
    assert count(c.get(f'/mock-jamb/bank/needs-images?subject_id={sid}').get_data(as_text=True)) == 20
    html = c.get(f'/mock-jamb/bank/needs-images?subject_id={sid}&per_page=40').get_data(as_text=True)
    assert count(html) == 40 and 'per_page=40' in html                # kept in the pager links
    assert html.count('class="ni-copytext"') == 40 and 'Copy question &amp; options' in html
    assert 'Use the diagram above to answer item 0.\nA. ' in html     # question then its options, as text
    bank = c.get(f'/mock-jamb/bank?subject_id={sid}').get_data(as_text=True)
    assert bank.count('class="qb-copytext"') == bank.count('class="qb-q ') > 0 and 'qb-copy' in bank
    assert count(c.get(f'/mock-jamb/bank/needs-images?subject_id={sid}&per_page=100').get_data(as_text=True)) == 45
    assert count(c.get(f'/mock-jamb/bank/needs-images?subject_id={sid}&per_page=9999').get_data(as_text=True)) == 20


def test_needs_images_actions_answer_json_for_the_page(app):
    """The page sends its actions with fetch() and updates in place; without the
    header the old redirect + flash still works."""
    from models import db, Subject, MockJAMBQuestion
    with app.app_context():
        s = Subject(name='Ajax ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        qs = [_q(s.id, 'Use the diagram above, item %d.' % i, needs_image=True) for i in range(3)]
        db.session.add_all(qs); db.session.commit()
        ids = [q.id for q in qs]
    c = _admin(app)
    tok = _csrf(c)
    h = {'X-Requested-With': 'fetch'}
    r = c.post(f'/mock-jamb/bank/question/{ids[0]}/set-image', data={'_csrf_token': tok, 'dismiss': '1'}, headers=h)
    assert r.status_code == 200 and r.get_json()['removed'] == [ids[0]]
    r = c.post(f'/mock-jamb/bank/question/{ids[1]}/set-image', data={'_csrf_token': tok}, headers=h)
    assert r.status_code == 400 and r.get_json()['ok'] is False            # no file chosen
    r = c.post('/mock-jamb/bank/needs-images/bulk', headers=h,
               data={'_csrf_token': tok, 'action': 'delete', 'question_ids': f'{ids[1]},{ids[2]}'})
    assert sorted(r.get_json()['removed']) == sorted(ids[1:])
    with app.app_context():
        assert MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids[1:])).count() == 0
    html = c.get('/mock-jamb/bank/needs-images').get_data(as_text=True)
    assert 'id="niLive"' in html and 'data-autosubmit' not in html.split('id="niFilter"')[1].split('</form>')[0]
