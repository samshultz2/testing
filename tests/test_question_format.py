"""Students fix a question's formatting from the report box (utils.question_format).
The AI is replaced by a stand-in: these tests check the safety rules and the flow."""
import json

import pytest

from models import db, MockJAMBQuestion, QuestionFormatFix, QuestionReport, Student
from utils import question_format as qf
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)


def _before(text, **opts):
    return {'text': text, 'options': opts}


def test_safe_allows_formatting_only():
    b = _before('Find x if x2 = 16 and the angle is 30 degrees', A='4', B='sqrt(2)', C='1/2', D='H2SO4')
    ok = _before(r'Find \(x\) if \(x^{2} = 16\) and the angle is 30 degrees', A=r'\(4\)', B=r'\(\sqrt{2}\)',
                 C=r'\(\frac{1}{2}\)', D=r'\(\mathrm{H_2SO_4}\)')
    assert qf.safe(b, ok) == ''
    assert qf.safe(_before('angle θ is 30', A='a'), _before(r'angle \(\theta\) is 30', A='a')) == ''
    # a number changed, a word changed, a word added, an option lost, a dollar, unbalanced markers
    assert qf.safe(b, {**ok, 'text': ok['text'].replace('16', '18')}) == 'a number changed'
    assert qf.safe(b, {**ok, 'text': ok['text'].replace('angle', 'corner')}) == 'the wording changed'
    assert qf.safe(b, {**ok, 'text': ok['text'] + ' exactly'}) == 'the wording changed'
    assert qf.safe(b, {**ok, 'options': {k: v for k, v in ok['options'].items() if k != 'D'}}) == 'options changed'
    assert qf.safe(b, {**ok, 'text': '$x^2 = 16$ Find x if and the angle is 30 degrees'}) == 'maths markers do not match'
    assert qf.safe(b, {**ok, 'text': r'Find \(x if x^{2} = 16 and the angle is 30 degrees'}) == 'maths markers do not match'
    assert qf.safe(b, {**ok, 'options': {**ok['options'], 'A': r'\(5\)'}}) == 'a number changed'


def _question(app, sid, text='If x2 = 16, find x', a='4', b='-4', c='16', d='2'):
    with app.app_context():
        q = MockJAMBQuestion(subject_id=sid, question_text=text, option_a=a, option_b=b, option_c=c, option_d=d,
                             correct_option='A', marks=1, topic='Indices', exam_body='JAMB', exam_year='2015')
        db.session.add(q); db.session.commit()
        return q.id


def _fake(after):
    return lambda before: after


def test_fix_flow_preview_accept_and_undo(app, four):
    _c, sids, stid = four
    sid = sids[0]
    qid = _question(app, sid)
    good = {'changed': True, 'text': r'If \(x^{2} = 16\), find \(x\)', 'options': {'A': '4', 'B': r'\(-4\)', 'C': '16', 'D': '2'}}
    with app.app_context():
        from utils import study_work
        st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
        orig = study_work.ai_on
        study_work.ai_on = lambda: True
        try:
            r = qf.respond(st, q, 'propose', ask_fn=_fake(good))
            assert r['status'] == 'preview' and 'x^{2}' in r['after']['text']
            assert q.question_text == 'If x2 = 16, find x'                     # nothing saved yet
            assert qf.respond(st, q, 'accept', r['fix_id'])['status'] == 'applied'
            db.session.refresh(q)
            assert q.question_text == good['text'] and q.option_b == r'\(-4\)' and q.correct_option == 'A'
            # the next student sees it fixed, with no second AI call
            again = qf.respond(st, q, 'propose', ask_fn=lambda b: pytest.fail('asked the AI again'))
            assert again['status'] == 'already'
            # staff undo puts it back
            fix = db.session.get(QuestionFormatFix, r['fix_id'])
            assert qf.undo(fix.id, user_id=1)
            db.session.refresh(q)
            assert q.question_text == 'If x2 = 16, find x' and q.option_b == '-4'
            assert db.session.get(QuestionFormatFix, fix.id).status == 'undone'
        finally:
            study_work.ai_on = orig
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def test_each_question_goes_to_the_ai_once_only(app, four):
    """However it ends (unsafe, same, rejected, applied, undone), a question goes
    to the AI once; after that every student can only report it. Students have
    no daily limit. A run where the AI couldn't be reached doesn't count."""
    _c, sids, stid = four
    sid = sids[0]
    ids = [_question(app, sid, text='If x2 = 16, find x (%d)' % n) for n in range(6)]
    pic = _question(app, sid, text='Use the figure to find x2')
    good = {'changed': True, 'text': None, 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
    never = lambda b: pytest.fail('sent to the AI a second time')
    with app.app_context():
        from utils import study_work
        db.session.get(MockJAMBQuestion, pic).image_url = '/static/x.png'; db.session.commit()
        st = db.session.get(Student, stid)
        other = Student.query.filter(Student.id != stid).first() or st
        orig = study_work.ai_on
        study_work.ai_on = lambda: True
        try:
            def Q(i):
                return db.session.get(MockJAMBQuestion, ids[i])
            # 0: the AI changed a number -> refused, and the question is done with the fixer
            sneaky = {'changed': True, 'text': r'If \(x^{2} = 25\), find \(x\) (0)', 'options': {'A': '5', 'B': '-5', 'C': '25', 'D': '2'}}
            assert qf.respond(st, Q(0), 'propose', ask_fn=_fake(sneaky))['status'] == 'unsafe'
            assert Q(0).question_text == 'If x2 = 16, find x (0)'
            assert qf.respond(st, Q(0), 'propose', ask_fn=never)['status'] == 'tried'
            assert qf.respond(other, Q(0), 'propose', ask_fn=never)['status'] == 'tried'
            # 1: already looks right -> done
            same = {'changed': False, 'text': Q(1).question_text, 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
            assert qf.respond(st, Q(1), 'propose', ask_fn=_fake(same))['status'] == 'same'
            assert qf.respond(other, Q(1), 'propose', ask_fn=never)['status'] == 'tried'
            # 2: the AI couldn't be reached -> may be tried again; an unreadable answer counts
            def down(b):
                raise RuntimeError('network')
            assert qf.respond(st, Q(2), 'propose', ask_fn=down)['status'] == 'failed'
            assert qf.respond(st, Q(2), 'propose', ask_fn=lambda b: None)['status'] == 'failed'
            assert qf.respond(st, Q(2), 'propose', ask_fn=never)['status'] == 'tried'
            # 3: "Still wrong" -> nothing changes, a report goes to the teachers, done
            g3 = dict(good, text=r'If \(x^{2} = 16\), find \(x\) (3)')
            r = qf.respond(st, Q(3), 'propose', ask_fn=_fake(g3))
            assert qf.respond(st, Q(3), 'reject', r['fix_id'], 'the power is still wrong')['status'] == 'reported'
            assert Q(3).question_text == 'If x2 = 16, find x (3)'
            rep = QuestionReport.query.filter_by(question_id=ids[3], student_id=stid, status='open').one()
            assert rep.reason == 'broken_text' and 'power is still wrong' in rep.note
            assert qf.respond(other, Q(3), 'propose', ask_fn=never)['status'] == 'tried'
            # 4: closed the box before answering: the same student sees the same preview, others can't
            g4 = dict(good, text=r'If \(x^{2} = 16\), find \(x\) (4)')
            r = qf.respond(st, Q(4), 'propose', ask_fn=_fake(g4))
            again = qf.respond(st, Q(4), 'propose', ask_fn=never)
            assert again['status'] == 'preview' and again['fix_id'] == r['fix_id']
            if other.id != stid:
                assert qf.respond(other, Q(4), 'propose', ask_fn=never)['status'] == 'tried'
                assert qf.respond(other, Q(4), 'accept', r['fix_id'])['status'] == 'stale'     # not theirs
            # 5: fixed, then undone by staff -> still can't go back to the AI
            g5 = dict(good, text=r'If \(x^{2} = 16\), find \(x\) (5)')
            r = qf.respond(st, Q(5), 'propose', ask_fn=_fake(g5))
            qf.respond(st, Q(5), 'accept', r['fix_id'])
            assert qf.undo(r['fix_id'], 1)
            assert qf.respond(other, Q(5), 'propose', ask_fn=never)['status'] == 'tried'
            # no daily limit: one student can use the fixer on many questions in a day
            assert QuestionFormatFix.query.filter_by(student_id=stid).count() >= 7
            # pictures are not sent
            assert qf.respond(st, db.session.get(MockJAMBQuestion, pic), 'propose', ask_fn=never)['status'] == 'picture'
        finally:
            study_work.ai_on = orig
            QuestionReport.query.filter(QuestionReport.question_id.in_(ids + [pic])).delete()
            QuestionFormatFix.query.filter(QuestionFormatFix.question_id.in_(ids + [pic])).delete()
            for x in ids + [pic]:
                db.session.delete(db.session.get(MockJAMBQuestion, x))
            db.session.commit()


def test_app_route(app, client, four, monkeypatch):
    _c, sids, stid = four
    sid = sids[0]
    qid = _question(app, sid)
    good = {'changed': True, 'text': r'If \(x^{2} = 16\), find \(x\)', 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
    from utils import study_work
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)
    monkeypatch.setattr(qf, 'ask', lambda before: good)
    tok = _tok(app, client, stid)
    try:
        r = client.post('/api/v1/study/format-fix', json={'action': 'propose', 'qid': qid}, headers=_h(tok)).get_json()
        assert r['status'] == 'preview' and r['before']['text'] and len(r['after']['options']) == 4
        r2 = client.post('/api/v1/study/format-fix', json={'action': 'accept', 'qid': qid, 'fix_id': r['fix_id']},
                         headers=_h(tok)).get_json()
        assert r2['status'] == 'applied'
        with app.app_context():
            assert db.session.get(MockJAMBQuestion, qid).question_text == good['text']
    finally:
        with app.app_context():
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def test_staff_page_lists_fixes_and_undoes(app, four, auth_client):
    _c, sids, stid = four
    sid = sids[0]
    qid = _question(app, sid)
    good = {'changed': True, 'text': r'If \(x^{2} = 16\), find \(x\)', 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
    with app.app_context():
        from utils import study_work
        orig = study_work.ai_on
        study_work.ai_on = lambda: True
        try:
            st, q = db.session.get(Student, stid), db.session.get(MockJAMBQuestion, qid)
            r = qf.respond(st, q, 'propose', ask_fn=_fake(good))
            qf.respond(st, q, 'accept', r['fix_id'])
            fix_id = r['fix_id']
        finally:
            study_work.ai_on = orig
    try:
        html = auth_client.get('/mock-jamb/bank/format-fixes').get_data(as_text=True)
        assert 'Fixed by students' in html and 'x^{2}' in html and 'Undo' in html
        j = auth_client.get('/mock-jamb/bank/format-fixes', headers={'X-Requested-With': 'fetch'}).get_json()
        it = [x for x in j['items'] if x['id'] == fix_id][0]
        assert it['can_undo'] and it['status'] == 'applied' and it['after']['text']
        with auth_client.session_transaction() as sess:
            tok = sess.get('_csrf_token') or 'tok'
            sess['_csrf_token'] = tok
        rv = auth_client.post('/mock-jamb/bank/format-fixes/%d/undo' % fix_id, data={'_csrf_token': tok},
                              headers={'X-Requested-With': 'fetch'})
        assert rv.status_code == 200, rv.get_data(as_text=True)
        with app.app_context():
            assert db.session.get(MockJAMBQuestion, qid).question_text == 'If x2 = 16, find x'
        assert 'Fixed by students' in auth_client.get('/mock-jamb/bank/reports').get_data(as_text=True)
    finally:
        with app.app_context():
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def test_website_route(app, four, monkeypatch):
    c, sids, stid = four
    qid = _question(app, sids[0])
    good = {'changed': True, 'text': r'If \(x^{2} = 16\), find \(x\)', 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
    from utils import study_work
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)
    monkeypatch.setattr(qf, 'ask', lambda before: good)
    H = {'X-CSRFToken': 'tok'}
    try:
        r = c.post('/exam/mock-jamb/study/format-fix', json={'action': 'propose', 'qid': qid}, headers=H).get_json()
        assert r['status'] == 'preview'
        r2 = c.post('/exam/mock-jamb/study/format-fix', json={'action': 'reject', 'qid': qid, 'fix_id': r['fix_id']},
                    headers=H).get_json()
        assert r2['status'] == 'reported'
        with app.app_context():
            assert db.session.get(MockJAMBQuestion, qid).question_text == 'If x2 = 16, find x'
    finally:
        with app.app_context():
            QuestionReport.query.filter_by(question_id=qid).delete()
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def test_report_box_has_formatting_and_picture_reasons(app, four):
    """The report box offers poorly formatted question / options and broken / unclear
    pictures, and 'Still wrong' on an options fix files it under the options reason."""
    reasons = dict(QuestionReport.REASONS)
    for k in ('broken_text', 'broken_options', 'missing_picture', 'broken_picture', 'unclear_picture', 'wrong_answer', 'other'):
        assert k in reasons
    assert 'formatted' in reasons['broken_text'] and 'options' in reasons['broken_options']
    _c, sids, stid = four
    qid = _question(app, sids[0], text='Simplify x2 + x2 (opts)')
    with app.app_context():
        from utils import study_work
        orig = study_work.ai_on
        study_work.ai_on = lambda: True
        try:
            st = db.session.get(Student, stid)
            q = db.session.get(MockJAMBQuestion, qid)
            g = {'changed': True, 'text': r'Simplify \(x^{2} + x^{2}\) (opts)', 'options': {'A': '4', 'B': '-4', 'C': '16', 'D': '2'}}
            r = qf.respond(st, q, 'propose', ask_fn=_fake(g))
            assert qf.respond(st, q, 'reject', r['fix_id'], 'option B', reason='broken_options')['status'] == 'reported'
            assert QuestionReport.query.filter_by(question_id=qid, student_id=stid).one().reason == 'broken_options'
        finally:
            study_work.ai_on = orig
            QuestionReport.query.filter_by(question_id=qid).delete()
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()


def test_ai_gets_the_answer_and_explanation_as_background(app, four):
    """Knowing the answer helps it tell an atomic number from a subscript; only
    question content is sent, and the server checks still apply."""
    _c, sids, stid = four
    qid = _question(app, sids[0], text='The atoms are 20Q, 16R, 10S and 8T. Which is unreactive?', a='Q', b='R', c='S', d='T')
    seen = {}

    def fake(before, context):
        seen.update(context)
        return {'changed': True, 'text': r'The atoms are \( {}_{20}\text{Q} \), \( {}_{16}\text{R} \), \( {}_{10}\text{S} \) and \( {}_{8}\text{T} \). Which is unreactive?',
                'options': {'A': 'Q', 'B': 'R', 'C': 'S', 'D': 'T'}}
    with app.app_context():
        from utils import study_work
        orig = study_work.ai_on
        study_work.ai_on = lambda: True
        try:
            q = db.session.get(MockJAMBQuestion, qid)
            q.correct_option, q.explanation = 'C', '<p>S has atomic number 10: <b>neon</b>, a noble gas with a full outer shell.</p>'
            db.session.commit()
            r = qf.respond(db.session.get(Student, stid), q, 'propose', ask_fn=fake)
            assert r['status'] == 'preview'
            assert seen['correct_answer'] == 'C' and 'noble gas' in seen['explanation'] and '<' not in seen['explanation']
            assert set(seen) == {'subject', 'topic', 'correct_answer', 'explanation'}      # nothing about the student
        finally:
            study_work.ai_on = orig
            QuestionFormatFix.query.filter_by(question_id=qid).delete()
            db.session.delete(db.session.get(MockJAMBQuestion, qid)); db.session.commit()
