"""Students fix an unclear picture from the report box (utils.picture_fix).
The AI is replaced by stand-ins: these tests check the clean-up, the drawing
safety rules and the flow (only the picked picture is kept, undo, report)."""
import os
import uuid

import pytest
from PIL import Image, ImageDraw

from models import db, MockJAMBQuestion, QuestionPictureFix, QuestionReport, Student, Subject
from utils import picture_fix as pf
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)

SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 120"><polygon points="10,110 190,110 100,10" fill="none" stroke="#000"/>'
       '<text x="95" y="8">A</text><text x="2" y="118">B</text><text x="190" y="118">C</text><text x="90" y="118">5 cm</text></svg>')
READ = {'simple': True, 'readable': True, 'labels': ['A', 'B', 'C', '5 cm']}


def _faint_scan(path):
    """A faint, grey, slightly turned triangle with labels, like a poor scan."""
    im = Image.new('RGB', (360, 240), (205, 205, 200))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 210), (330, 210), (180, 30)], outline=(150, 150, 150))
    d.text((175, 12), 'A', fill=(140, 140, 140))
    im.rotate(3, fillcolor=(205, 205, 200)).save(path)


def test_clean_image_makes_a_whiter_bigger_copy(app, tmp_path):
    src, out = tmp_path / 'scan.png', tmp_path / 'clean.png'
    _faint_scan(src)
    with app.app_context():
        assert pf.clean_image(str(src), str(out))
    a, b = Image.open(src).convert('L'), Image.open(out).convert('L')
    assert max(b.size) > max(a.size)                           # enlarged
    corner = b.getpixel((2, 2))
    assert corner == 255                                       # white paper
    assert b.getextrema()[0] < a.getextrema()[0]                 # darker lines (more contrast)


def test_clean_up_keeps_small_dots_like_decimal_points(app, tmp_path):
    """A decimal point or degree sign is a small dot with white round it: it must survive."""
    src, out = tmp_path / 'dot.png', tmp_path / 'dot-clean.png'
    im = Image.new('L', (300, 200), 200)
    d = ImageDraw.Draw(im)
    d.line([(20, 180), (280, 180)], fill=90, width=2)
    d.rectangle([150, 100, 151, 101], fill=90)              # the dot of "1.5"
    im.save(src)
    with app.app_context():
        pf.clean_image(str(src), str(out))
    b = Image.open(out).convert('L')
    # the line is the bottom of the drawing; the dot sits well above it, near the middle
    w, h = b.size
    region = b.crop((int(w * 0.35), 0, int(w * 0.65), int(h * 0.75)))
    assert region.getextrema()[0] < 128, 'the dot was lost'


def test_clean_svg_keeps_shapes_and_text_only():
    svg, texts = pf.clean_svg(SVG)
    assert svg and texts == ['A', 'B', 'C', '5 cm'] and 'polygon' in svg
    bad = [
        SVG.replace('<text x="95" y="8">A</text>', '<script>alert(1)</script><text x="95" y="8">A</text>'),
        SVG.replace('<polygon', '<image href="https://x.example/a.png"/><polygon'),
        '<!DOCTYPE svg [<!ENTITY a "b">]>' + SVG,
        SVG.replace('fill="none"', 'fill="url(https://x.example/#a)"'),
        'not a drawing', '<html></html>',
    ]
    for b in bad:
        assert pf.clean_svg(b)[0] is None, b
    # attributes like onclick and style are dropped, not kept
    svg2, _ = pf.clean_svg(SVG.replace('<polygon ', '<polygon onclick="x()" style="fill:red" '))
    assert 'onclick' not in svg2 and 'style' not in svg2


def test_redraw_must_hold_exactly_the_labels_read():
    assert pf.redraw_safe(['A', 'B', 'C', '5 cm'], ['C', 'A', '5cm', 'B']) == ''
    assert pf.redraw_safe(['A', 'B', 'C', '5 cm'], ['A', 'B', 'C', '6 cm']) == 'labels differ'
    assert pf.redraw_safe(['A', 'B', 'C', '5 cm'], ['A', 'B', 'C']) == 'labels differ'
    assert pf.redraw_safe(['A', 'B'], ['A', 'B', 'D']) == 'labels differ'
    assert pf.redraw_safe([], ['A']) != ''


@pytest.fixture
def mkq(app, four):
    """Makes Physics questions with a poor scan as their picture: mkq() -> (qid, url)."""
    _c, sids, stid = four
    made = []
    with app.app_context():
        subj = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(subj); db.session.commit()
        sid = subj.id

    def make():
        with app.app_context():
            name = 'test-%s.png' % uuid.uuid4().hex[:8]
            _faint_scan(os.path.join(pf._folder(), name))
            q = MockJAMBQuestion(subject_id=sid, question_text='In the triangle ABC shown, find the side opposite A.',
                                 option_a='5 cm', option_b='6 cm', option_c='7 cm', option_d='8 cm', correct_option='A',
                                 marks=1, topic='Triangles', exam_body='JAMB', exam_year='2015', image_url=pf._url(name))
            db.session.add(q); db.session.commit()
            made.append((q.id, q.image_url))
            return q.id, q.image_url
    yield make, sid, stid
    with app.app_context():
        for qid, url in made:
            for r in QuestionPictureFix.query.filter_by(question_id=qid).all():
                for u in (r.clean_url, r.redraw_url):
                    pf._remove(u)
            QuestionPictureFix.query.filter_by(question_id=qid).delete()
            QuestionReport.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid))
            p = pf.local_path(url)
            if p:
                os.remove(p)
        db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


@pytest.fixture
def picq(mkq):
    make, _sid, stid = mkq
    qid, url = make()
    return qid, url, stid


def _ai_on(monkeypatch):
    from utils import study_work
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)


def test_flow_pick_redrawn_keeps_only_it_then_undo(app, picq, monkeypatch):
    qid, url, stid = picq
    _ai_on(monkeypatch)
    with app.app_context():
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        r = pf.respond(st, q, 'propose', read_fn=lambda q: READ, draw_fn=lambda q: {'svg': SVG})
        assert r['status'] == 'preview' and [c['key'] for c in r['choices']] == ['clean', 'redraw']
        clean, redraw = (c['url'] for c in r['choices'])
        assert pf.local_path(clean) and pf.local_path(redraw).endswith('.svg')
        assert db.session.get(MockJAMBQuestion, qid).image_url == url            # nothing changed yet
        assert pf.respond(st, q, 'accept', r['fix_id'], 'redraw')['status'] == 'applied'
        q = db.session.get(MockJAMBQuestion, qid)
        assert q.image_url == redraw                                             # one picture for everyone
        assert pf.local_path(clean) is None                                      # the one not picked is gone
        assert pf.local_path(url)                                                # the original is kept, for undo
        assert pf.respond(st, q, 'propose')['status'] == 'already'               # the next student: fixed already
        fix = QuestionPictureFix.query.filter_by(question_id=qid, status='applied').one()
        assert pf.undo(fix.id, 1)
        assert db.session.get(MockJAMBQuestion, qid).image_url == url


def test_flow_unsafe_redraw_is_dropped_and_clean_up_still_offered(app, mkq, monkeypatch):
    make, _sid, stid = mkq
    _ai_on(monkeypatch)
    never = lambda q: pytest.fail('sent to the fixer a second time')
    wrong = SVG.replace('5 cm', '6 cm')
    with app.app_context():
        st = db.session.get(Student, stid)
        other = Student.query.filter(Student.id != stid).first()
        # a redraw with a changed label is dropped; the clean-up is still offered
        qid, url = make()
        q = db.session.get(MockJAMBQuestion, qid)
        r = pf.respond(st, q, 'propose', read_fn=lambda q: READ, draw_fn=lambda q: {'svg': wrong})
        assert r['status'] == 'preview' and [c['key'] for c in r['choices']] == ['clean']
        assert 'labels differ' in db.session.get(QuestionPictureFix, r['fix_id']).note
        # the same student closes the box and opens it again: the same versions, no new run
        again = pf.respond(st, q, 'propose', read_fn=never, draw_fn=never)
        assert again['status'] == 'preview' and again['fix_id'] == r['fix_id']
        # anyone else can only report it now
        if other is not None:
            assert pf.respond(other, q, 'propose', read_fn=never)['status'] == 'tried'
            assert pf.respond(other, q, 'accept', r['fix_id'], 'clean')['status'] == 'stale'
        # "Still unclear": nothing changes, the new file goes, the teachers get a report, done for good
        made = r['choices'][0]['url']
        assert pf.respond(st, q, 'reject', r['fix_id'], note='labels too small')['status'] == 'reported'
        assert db.session.get(MockJAMBQuestion, qid).image_url == url and pf.local_path(made) is None
        rep = QuestionReport.query.filter_by(question_id=qid, student_id=stid, status='open').one()
        assert rep.reason == 'unclear_picture' and 'too small' in rep.note
        assert pf.respond(st, q, 'propose', read_fn=never)['status'] == 'tried'
        # not sure it can read the picture: no redraw is even attempted
        qid2, _u = make()
        r2 = pf.respond(st, db.session.get(MockJAMBQuestion, qid2), 'propose', read_fn=lambda q: {**READ, 'readable': False},
                        draw_fn=lambda q: pytest.fail('drew a picture it could not read'))
        assert [c['key'] for c in r2['choices']] == ['clean']
        # after a staff undo it still can't go back to the fixer
        qid3, url3 = make()
        q3 = db.session.get(MockJAMBQuestion, qid3)
        r3 = pf.respond(st, q3, 'propose', read_fn=lambda q: READ, draw_fn=lambda q: {'svg': SVG})
        pf.respond(st, q3, 'accept', r3['fix_id'], 'clean')
        assert pf.undo(r3['fix_id'], 1) and db.session.get(MockJAMBQuestion, qid3).image_url == url3
        assert pf.respond(st, db.session.get(MockJAMBQuestion, qid3), 'propose', read_fn=never)['status'] == 'tried'


def test_no_redraw_outside_the_four_subjects_or_with_ai_off(app, mkq, monkeypatch):
    make, sid, stid = mkq
    with app.app_context():
        st = db.session.get(Student, stid)
        # AI off: the clean-up still works, the AI is never asked
        qid, _u = make()
        r = pf.respond(st, db.session.get(MockJAMBQuestion, qid), 'propose', read_fn=lambda q: pytest.fail('asked the AI'))
        assert [c['key'] for c in r['choices']] == ['clean']
        _ai_on(monkeypatch)
        db.session.get(Subject, sid).name = 'Biology ' + uuid.uuid4().hex[:4]; db.session.commit()
        qid2, _u = make()
        r = pf.respond(st, db.session.get(MockJAMBQuestion, qid2), 'propose', read_fn=lambda q: pytest.fail('asked the AI for Biology'))
        assert [c['key'] for c in r['choices']] == ['clean']


def test_routes(app, client, four, picq, monkeypatch, auth_client):
    c, _sids, _stid = four
    qid, url, stid = picq
    _ai_on(monkeypatch)
    monkeypatch.setattr(pf, 'ask_read', lambda q: READ)
    monkeypatch.setattr(pf, 'ask_draw', lambda q: {'svg': SVG})
    tok = _tok(app, client, stid)
    r = client.post('/api/v1/study/picture-fix', json={'action': 'propose', 'qid': qid}, headers=_h(tok)).get_json()
    assert r['status'] == 'preview' and len(r['choices']) == 2
    r2 = client.post('/api/v1/study/picture-fix', json={'action': 'accept', 'qid': qid, 'fix_id': r['fix_id'], 'choice': 'clean'},
                     headers=_h(tok)).get_json()
    assert r2['status'] == 'applied'
    # the website's own route answers too
    w = c.post('/exam/mock-jamb/study/picture-fix', json={'action': 'propose', 'qid': qid}, headers={'X-CSRFToken': 'tok'}).get_json()
    assert w['status'] == 'already'
    # staff see it and can undo it
    j = auth_client.get('/mock-jamb/bank/format-fixes', headers={'X-Requested-With': 'fetch'}).get_json()
    it = [x for x in j['pictures'] if x['question_id'] == qid][0]
    assert it['can_undo'] and it['kind'] == 'Cleaned up'
    assert 'Pictures' in auth_client.get('/mock-jamb/bank/format-fixes').get_data(as_text=True)
    with auth_client.session_transaction() as sess:
        tk = sess.get('_csrf_token') or 'tok'; sess['_csrf_token'] = tk
    rv = auth_client.post('/mock-jamb/bank/picture-fixes/%d/undo' % it['id'], data={'_csrf_token': tk},
                          headers={'X-Requested-With': 'fetch'})
    assert rv.status_code == 200
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, qid).image_url == url
