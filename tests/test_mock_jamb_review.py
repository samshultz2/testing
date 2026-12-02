"""After submitting a Mock JAMB, students see each question they were served
(in the order and option order they saw), what they picked and the correct
answer — when the mock allows it."""
import re

import pytest

from models import db, MockJAMBExam, MockJAMBAttempt, MockJAMBQuestion, Subject
from tests.conftest import auth_csrf
from tests.test_mock_jamb_slip import build_demo


@pytest.fixture
def sat(app):
    with app.app_context():
        eid, sids = build_demo(n=2, manual=0, numbers=(41, 42), unique_names=True)
        att = MockJAMBAttempt.query.filter_by(mock_exam_id=eid, student_id=sids[0]).one()
        # give one question an explanation
        q = MockJAMBQuestion.query.filter_by(mock_exam_id=eid).first()
        q.explanation = 'Because the slope of the line is constant.'
        db.session.commit()
        other = MockJAMBAttempt.query.filter_by(mock_exam_id=eid, student_id=sids[1]).one()
        info = (eid, sids[0], att.id, sids[1], other.id)
    c = app.test_client()
    with c.session_transaction() as s:
        s['cbt_student_id'] = info[1]
    return c, info


def _cards(html):
    return re.findall(r'<article class="rv-q (\w+)" data-state="\w+"( hidden)?>', html)


def test_review_shows_wrong_answers_with_the_correct_one(app, sat):
    from utils.mock_jamb_sitting import sitting_payload, subject_ids_for_attempt
    c, (eid, stid, aid, _o, _oa) = sat
    done = c.get('/exam/mock-jamb/%d/done' % eid).get_data(as_text=True)
    assert 'See my answers' in done
    r = c.get('/exam/mock-jamb/%d/review' % eid)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    cards = _cards(html)
    with app.app_context():
        ex = db.session.get(MockJAMBExam, eid)
        att = db.session.get(MockJAMBAttempt, aid)
        from models import Student
        sids = subject_ids_for_attempt(ex, db.session.get(Student, stid), att)
        payload = sitting_payload(ex, [sids[0]], att)[0]
        picks = {a.question_id: a.selected_option for a in att.answers}
        served = [qd for g in payload['groups'] for qd in g['questions']] + payload['standalone']
        want = []
        for qd in served:
            p = picks.get(qd['q'].id)
            want.append('skipped' if not p else ('correct' if p == qd['q'].correct_option else 'wrong'))
        assert [k for k, _h in cards] == want                        # same order the student saw
        # by default only the ones to look at again are shown
        assert all(bool(h) == (k == 'correct') for k, h in cards)
        first_wrong = next(i for i, k in enumerate(want) if k == 'wrong')
        qd = served[first_wrong]
        labels = {letter: 'ABCDE'[i] for i, (letter, _t) in enumerate(qd['options'])}
        msg = 'You picked <b>%s</b> — the correct answer is <b>%s</b>' % (
            labels[picks[qd['q'].id]], labels[qd['q'].correct_option])
        assert msg in html
    assert 'Wrong <em>%d</em>' % want.count('wrong') in html
    assert 'Correct <em>%d</em>' % want.count('correct') in html
    # every subject has its own tab; show=all shows everything
    nav = re.search(r'<nav class="rv-tabs".*?</nav>', html, re.S).group(0)
    assert nav.count('<a ') == 4 and nav.count(' correct</small>') == 4
    allp = c.get('/exam/mock-jamb/%d/review?show=all' % eid).get_data(as_text=True)
    assert not any(h for _k, h in _cards(allp))
    # the explanation shows on its question (wherever it falls)
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(mock_exam_id=eid).filter(MockJAMBQuestion.explanation.isnot(None)).one()
        sub = q.subject_id
    page = c.get('/exam/mock-jamb/%d/review?s=%d&show=all' % (eid, sub)).get_data(as_text=True)
    assert 'Because the slope of the line is constant.' in page


def test_only_own_submitted_paper(app, sat):
    c, (eid, stid, aid, other_st, other_aid) = sat
    anon = app.test_client()
    r = anon.get('/exam/mock-jamb/%d/review' % eid)
    assert r.status_code in (302, 303) and '/exam/login' in r.headers['Location']
    with app.app_context():
        att = db.session.get(MockJAMBAttempt, aid)
        att.status = 'In progress'; att.submitted_at = None
        db.session.commit()
    r = c.get('/exam/mock-jamb/%d/review' % eid)
    assert r.status_code in (302, 303) and '/review' not in r.headers['Location']   # no answers mid-exam


def test_review_setting_straight_away_after_close_or_never(app, sat, auth_client):
    c, (eid, *_rest) = sat
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/exam/%d/review-mode' % eid, data={'_csrf_token': tok, 'review_mode': 'closed'})
    assert r.status_code in (302, 303)
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).review_mode == 'closed'
    r = c.get('/exam/mock-jamb/%d/review' % eid)
    assert r.status_code in (302, 303)                     # sitting still open
    done = c.get('/exam/mock-jamb/%d/done' % eid).get_data(as_text=True)
    assert 'See my answers' not in done and 'after your teacher closes this mock' in done
    with app.app_context():
        db.session.get(MockJAMBExam, eid).is_published = False; db.session.commit()
    assert c.get('/exam/mock-jamb/%d/review' % eid).status_code == 200
    auth_client.post('/mock-jamb/exam/%d/review-mode' % eid, data={'_csrf_token': tok, 'review_mode': 'off'})
    assert c.get('/exam/mock-jamb/%d/review' % eid).status_code in (302, 303)
    auth_client.post('/mock-jamb/exam/%d/review-mode' % eid, data={'_csrf_token': tok, 'review_mode': 'bogus'})
    with app.app_context():
        assert db.session.get(MockJAMBExam, eid).review_mode == 'off'
    page = auth_client.get('/mock-jamb/exam/%d/questions' % eid).get_data(as_text=True)
    assert 'Students see the answers' in page and 'Only after I close the sitting' in page
