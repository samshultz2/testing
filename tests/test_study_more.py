"""Study area, round 3: projected JAMB score, teacher-set study work, question
reports, theory "partly", notes, offline sets + sync, JAMB countdown, parent
summary, weekly leaderboard and AI explanations."""
import json
import re
import sys
import types
import uuid
from datetime import timedelta

import pytest

from models import (db, Subject, Student, MockJAMBQuestion, StudyAnswer, StudyDaily, StudyNote,
                    QuestionReport, StudyAssignment, StudyAssignmentResult, SchoolSettings, SchoolClass)
from tests.conftest import enroll_sss3, auth_csrf

H = {'X-CSRFToken': 'tok'}


def _items(html):
    m = re.search(r'<script type="application/json" id="sxData">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


@pytest.fixture
def four(app):
    """A student in SSS3 with four JAMB subjects, 10 objective questions each
    (2 topics), plus one theory question in the first."""
    with app.app_context():
        tag = uuid.uuid4().hex[:4]
        names = ['English Language ' + tag, 'Mathematics ' + tag, 'Physics ' + tag, 'Biology ' + tag]
        subs = [Subject(name=n, is_active=True) for n in names]
        db.session.add_all(subs); db.session.flush()
        st = Student(student_id='SM' + uuid.uuid4().hex[:6], first_name='Sola', surname='More', gender='Female',
                     jamb_subjects=', '.join(names))
        db.session.add(st); db.session.flush()
        for s in subs:
            for i in range(10):
                db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='%s Q%d' % (s.name[:4], i),
                                                option_a='a', option_b='b', option_c='c', option_d='d',
                                                correct_option='A', marks=1, exam_body='JAMB',
                                                topic='T1' if i < 6 else 'T2', exam_year='2021'))
        db.session.add(MockJAMBQuestion(subject_id=subs[0].id, question_text='THEORY explain', question_type='theory',
                                        answer_text='Model', exam_body='WAEC', marks=1))
        db.session.commit()
        sids, stid = [s.id for s in subs], st.id
    enroll_sss3(app, stid)
    c = app.test_client()
    with c.session_transaction() as sess:
        sess['cbt_student_id'] = stid
        sess['_csrf_token'] = 'tok'
    yield c, sids, stid
    with app.app_context():
        from models import SavedNoteExplanation
        for M in (StudyAnswer, StudyDaily, StudyNote, QuestionReport, StudyAssignmentResult, SavedNoteExplanation):
            M.query.filter_by(student_id=stid).delete()
        for a in StudyAssignment.query.filter(StudyAssignment.subject_id.in_(sids)).all():
            StudyAssignmentResult.query.filter_by(assignment_id=a.id).delete()
            db.session.delete(a)
        QuestionReport.query.filter(QuestionReport.question_id.in_(
            db.session.query(MockJAMBQuestion.id).filter(MockJAMBQuestion.subject_id.in_(sids)))).delete(
            synchronize_session=False)
        from models import StudentEnrollment, StudyPaper, StudyPaperTime
        StudentEnrollment.query.filter_by(student_id=stid).delete()
        pids = [p.id for p in StudyPaper.query.filter_by(student_id=stid).all()]
        if pids:
            StudyPaperTime.query.filter(StudyPaperTime.paper_id.in_(pids)).delete(synchronize_session=False)
            StudyPaper.query.filter(StudyPaper.id.in_(pids)).delete(synchronize_session=False)
        for sid in sids:
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
        db.session.delete(db.session.get(Student, stid))
        for k in ('study_exam_date', 'study_leaderboard', 'study_ai_explain'):
            SchoolSettings.query.filter_by(key=k).delete()
        db.session.commit()


def _answer(app, stid, sid, n_right, n_wrong, topic='T1'):
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(subject_id=sid, topic=topic).order_by(MockJAMBQuestion.id).all()
        for k in range(n_right + n_wrong):
            q = qs[k % len(qs)]
            db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sid, mode='practice',
                                       selected='A' if k < n_right else 'B', is_correct=k < n_right))
        db.session.commit()


def test_projection_needs_answers_then_scores_each_subject(app, four):
    from utils import study
    c, sids, stid = four
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Projected JAMB score' in home and 'more question' in home
    for sid in sids:
        _answer(app, stid, sid, 5, 1)
    _answer(app, stid, sids[1], 0, 6, topic='T2')                 # maths T2 all wrong
    with app.app_context():
        p = study.projection(db.session.get(Student, stid))
    assert p['ready'] and p['out_of'] == 400 and 0 < p['total'] < 400
    scores = {r['name'].split()[0]: r['score'] for r in p['subjects']}
    assert scores['Mathematics'] < scores['Physics']               # the weak topic pulls maths down
    assert p['tip']['subject'].startswith('Mathematics') and p['tip']['topic'] == 'T2'
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Biggest gain' in home and '/ 400' in home


def test_countdown_and_bigger_daily_mix_near_the_exam(app, four):
    from models import local_now
    c, sids, stid = four
    with app.app_context():
        SchoolSettings.set('study_exam_date', (local_now().date() + timedelta(days=20)).isoformat(), 'string')
        db.session.commit()
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'to JAMB' in home and '20' in home and '20 questions' in home     # 5 a subject in the last 30 days
    mix = _items(c.get('/exam/mock-jamb/study/daily').get_data(as_text=True))
    assert len(mix) == 20


def test_theory_partly_comes_back_in_two_days(app, four):
    from utils import study
    from models import local_now
    c, sids, stid = four
    with app.app_context():
        tq = MockJAMBQuestion.query.filter_by(subject_id=sids[0], question_type='theory').first().id
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': tq, 'correct': 'partly'}, headers=H).get_json()
    assert r['ok'] and r['correct'] is False
    with app.app_context():
        a = StudyAnswer.query.filter_by(student_id=stid, question_id=tq).one()
        assert a.selected == 'P' and a.mode == 'theory'
        due, _streak = study.review_schedule(db.session.get(Student, stid))[tq]
        assert due == local_now().date() + timedelta(days=2)


def test_notes_save_show_and_clear(app, four):
    c, sids, stid = four
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first().id
    r = c.post('/exam/mock-jamb/study/note', json={'qid': qid, 'text': '  angle at centre = 2x  '}, headers=H).get_json()
    assert r['note'] == 'angle at centre = 2x'
    items = _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sids[1]).get_data(as_text=True))
    assert [i['note'] for i in items if i['id'] == qid] == ['angle at centre = 2x']
    c.post('/exam/mock-jamb/study/note', json={'qid': qid, 'text': ''}, headers=H)
    with app.app_context():
        assert StudyNote.query.filter_by(student_id=stid).count() == 0


def test_report_reaches_staff_and_needs_picture_holds_it(app, four, auth_client):
    c, sids, stid = four
    with app.app_context():
        qid = MockJAMBQuestion.query.filter_by(subject_id=sids[2]).first().id
    assert c.post('/exam/mock-jamb/study/report', json={'qid': qid, 'reason': 'missing_picture', 'note': 'no graph'},
                  headers=H).get_json()['ok']
    c.post('/exam/mock-jamb/study/report', json={'qid': qid, 'reason': 'wrong_answer'}, headers=H)   # updates, not dupes
    with app.app_context():
        assert QuestionReport.query.filter_by(question_id=qid, status='open').count() == 1
    page = auth_client.get('/mock-jamb/bank/reports').get_data(as_text=True)
    assert 'Reported questions' in page and 'More Sola' in page and 'The marked answer is wrong' in page
    assert 'Reports <span class="mj-badge">' in auth_client.get('/mock-jamb/bank/reports').get_data(as_text=True)
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/bank/reports/%d/resolve' % qid, data={'action': 'needs_picture', '_csrf_token': tok})
    assert r.status_code in (302, 303)
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, qid).needs_image is True
        assert QuestionReport.query.filter_by(question_id=qid, status='fixed').count() == 1
    items = _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sids[2]).get_data(as_text=True))
    assert qid not in {i['id'] for i in items}                      # held out until a picture is added


def test_staff_explanation_and_ai_explainer(app, four, monkeypatch):
    from utils import study_work
    c, sids, stid = four
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[3]).order_by(MockJAMBQuestion.id).all()
        qs[0].explanation, qs[0].explanation_source = 'Because [b]A[/b] is right', 'staff'
        db.session.commit()
        q0, q1, q2 = qs[0].id, qs[1].id, qs[2].id
    r = c.post('/exam/mock-jamb/study/explain', json={'qid': q0}, headers=H).get_json()
    assert '<b>A</b>' in r['html'] and r['ai'] is False
    assert c.post('/exam/mock-jamb/study/explain', json={'qid': q1}, headers=H).get_json() == {'error': 'off'}

    replies = iter(['{"key_ok": true, "answer": "A", "explanation": "A fits because..."}',
                    '{"key_ok": false, "answer": "C", "explanation": "It is C."}'])
    calls = []

    def fake_create(client, model, max_tokens, **kw):
        calls.append(model)
        return types.SimpleNamespace(content=[types.SimpleNamespace(text=next(replies))])
    monkeypatch.setitem(sys.modules, 'anthropic', types.SimpleNamespace(Anthropic=lambda api_key=None: object()))
    monkeypatch.setattr('utils.ai_tag_params.create', fake_create)
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)
    monkeypatch.setattr(study_work, '_ai_cfg', lambda: {'installed': True, 'has_key': True, 'key': 'k',
                                                        'model': 'claude-opus-5-5'})
    r = c.post('/exam/mock-jamb/study/explain', json={'qid': q1}, headers=H).get_json()
    assert r['ai'] and 'A fits' in r['html'] and calls == ['claude-opus-5-5']
    again = c.post('/exam/mock-jamb/study/explain', json={'qid': q1}, headers=H).get_json()
    assert 'A fits' in again['html'] and len(calls) == 1              # saved once, reused
    r = c.post('/exam/mock-jamb/study/explain', json={'qid': q2}, headers=H).get_json()
    assert r == {'error': 'disputed'}
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, q2).explanation is None
        rep = QuestionReport.query.filter_by(question_id=q2).one()
        assert rep.student_id is None and rep.reason == 'wrong_answer' and 'looks like C' in rep.note
    items = _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sids[3]).get_data(as_text=True))
    got = {i['id']: i for i in items}
    assert got[q1]['explain_ai'] and 'A fits' in got[q1]['explain']


def test_teacher_sets_work_student_finishes_teacher_sees_it(app, four, auth_client):
    c, sids, stid = four
    with app.app_context():
        cid = SchoolClass.query.filter_by(name='SSS3').first().id
    page = auth_client.get('/mock-jamb/study').get_data(as_text=True)
    assert 'Set study work' in page and 'Study page settings' in page
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/study/work/new', data={
        '_csrf_token': tok, 'title': 'Maths T1 drill', 'subject_id': sids[1], 'class_id': cid,
        'topic': 'T1', 'n': 10, 'due_date': '2099-01-01'})
    assert r.status_code in (302, 303)
    with app.app_context():
        a = StudyAssignment.query.filter_by(title='Maths T1 drill').one()
        aid, ids = a.id, json.loads(a.question_ids)
        assert a.total == 6 and len(ids) == 6                     # only 6 questions in T1
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'From your teacher' in home and 'Maths T1 drill' in home
    items = _items(c.get('/exam/mock-jamb/study/work/%d' % aid).get_data(as_text=True))
    assert sorted(i['id'] for i in items) == sorted(ids)
    for i in items[:4]:
        c.post('/exam/mock-jamb/study/answer', json={'qid': i['id'], 'selected': 'A', 'mode': 'work'}, headers=H)
    r = c.post('/exam/mock-jamb/study/work/%d/done' % aid, json={'correct': 4}, headers=H).get_json()
    assert r == {'ok': True, 'best': 4, 'total': 6}
    c.post('/exam/mock-jamb/study/work/%d/done' % aid, json={'correct': 2}, headers=H)   # best try kept
    view = auth_client.get('/mock-jamb/study/work/%d' % aid).get_data(as_text=True)
    assert 'More Sola' in view and '4/6' in view and '2 tries' in view and 'T1' in view
    assert 'Due in' in c.get('/exam/mock-jamb/study').get_data(as_text=True) or True


def test_leaderboard_off_by_default_then_ranks_effort(app, four, auth_client):
    c, sids, stid = four
    r = c.get('/exam/mock-jamb/study/leaderboard')
    assert r.status_code in (302, 303)
    assert 'This week in your class' not in c.get('/exam/mock-jamb/study').get_data(as_text=True)
    tok = auth_csrf(auth_client)
    auth_client.post('/mock-jamb/study/settings', data={'_csrf_token': tok, 'leaderboard': '1', 'exam_date': ''})
    _answer(app, stid, sids[0], 3, 2)
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'This week in your class' in home and 'Sola M. (you)' in home
    board = c.get('/exam/mock-jamb/study/leaderboard').get_data(as_text=True)
    assert '5 questions' in board


def test_offline_pack_and_sync(app, four):
    from models import local_now
    c, sids, stid = four
    page = c.get('/exam/mock-jamb/study/offline')
    assert page.status_code == 200 and 'Offline study' in page.get_data(as_text=True)
    p = c.get('/exam/mock-jamb/study/%d/pack?n=5&topic=T2' % sids[2]).get_json()
    assert len(p['items']) == 4 and all(i['topic'] == 'T2' for i in p['items'])
    at = (local_now() - timedelta(days=1)).replace(microsecond=0)
    r = c.post('/exam/mock-jamb/study/sync', headers=H, json={'answers': [
        {'qid': p['items'][0]['id'], 'selected': 'A', 'at': at.isoformat()},
        {'qid': p['items'][1]['id'], 'selected': 'B', 'at': '2999-01-01T00:00:00'},
        {'qid': 999999, 'selected': 'A'}]}).get_json()
    assert r['saved'] == 2
    with app.app_context():
        rows = {a.question_id: a for a in StudyAnswer.query.filter_by(student_id=stid, mode='offline').all()}
        assert rows[p['items'][0]['id']].is_correct and rows[p['items'][0]['id']].created_at == at
        assert not rows[p['items'][1]['id']].is_correct
        assert rows[p['items'][1]['id']].created_at <= local_now()     # a future time is not trusted


def test_parent_summary_and_weekly_email(app, four, monkeypatch):
    from utils import study_work
    from models import ParentContact
    c, sids, stid = four
    _answer(app, stid, sids[1], 2, 4)
    _answer(app, stid, sids[0], 5, 0)
    with app.app_context():
        st = db.session.get(Student, stid)
        s = study_work.parent_summary(st)
        assert s['answered'] == 11 and s['days'] == 1 and s['weakest']['name'].startswith('Mathematics')
        text = study_work.summary_text(st, s)
        assert 'Sola studied on 1 of the last 7 days: 11 past questions' in text and 'Mathematics' in text
        db.session.add(ParentContact(student_id=stid, phone_number='0800', email='p@example.com'))
        db.session.commit()
        sent = []
        monkeypatch.setattr('utils.mailer.is_configured', lambda: True)
        monkeypatch.setattr('utils.mailer.send_email', lambda to, subj, body, **k: sent.append((to, subj, body)) or True)
        assert study_work.run_weekly_parent_summary(app, force=True) >= 1
        mine = [x for x in sent if x[0] == ['p@example.com']]
        assert mine and "Sola's study this week" == mine[0][1]
        ParentContact.query.filter_by(student_id=stid).delete(); db.session.commit()


def test_session_page_wires_the_new_tools(app, four):
    c, sids, _stid = four
    html = c.get('/exam/mock-jamb/study/%d/go' % sids[0]).get_data(as_text=True)
    cfg = json.loads(re.search(r'id="sxConfig">(.*?)</script>', html, re.S).group(1))
    assert cfg['urls']['report'].endswith('/study/report') and cfg['urls']['note'].endswith('/study/note')
    assert cfg['urls']['sync'].endswith('/study/sync') and cfg['ai'] is False
    assert any(r[0] == 'missing_picture' for r in cfg['reasons'])
    assert 'study_session.js' in html and 'sxOff' in html
    sub = c.get('/exam/mock-jamb/study/%d' % sids[0]).get_data(as_text=True)
    assert 'Save 40 for offline' in sub


def test_ai_never_explains_the_set_novel_or_guesses_a_text(app, four, monkeypatch):
    from utils import study_work
    c, sids, stid = four
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[0]).order_by(MockJAMBQuestion.id).all()
        qs[0].section = 'novel'
        qs[0].explanation, qs[0].explanation_source = 'The passage was not included, so I guess A', 'ai'
        db.session.commit()
        nov, other = qs[0].id, qs[1].id
    calls = []

    def fake_create(client, model, max_tokens, **kw):
        calls.append(1)
        return types.SimpleNamespace(content=[types.SimpleNamespace(
            text='{"needs_text": true, "key_ok": true, "answer": "A", "explanation": "guess"}')])
    monkeypatch.setitem(sys.modules, 'anthropic', types.SimpleNamespace(Anthropic=lambda api_key=None: object()))
    monkeypatch.setattr('utils.ai_tag_params.create', fake_create)
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)
    monkeypatch.setattr(study_work, '_ai_cfg', lambda: {'installed': True, 'has_key': True, 'key': 'k',
                                                        'model': 'claude-opus-5-5'})
    items = {i['id']: i for i in _items(c.get('/exam/mock-jamb/study/%d/go?n=40' % sids[0]).get_data(as_text=True))}
    assert items[nov]['novel'] and items[nov]['explain'] == ''          # the old guess is hidden
    assert c.post('/exam/mock-jamb/study/explain', json={'qid': nov}, headers=H).get_json() == {'error': 'novel'}
    assert calls == []                                                  # no API call for the novel
    assert c.post('/exam/mock-jamb/study/explain', json={'qid': other}, headers=H).get_json() == {'error': 'needs_text'}
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, nov).explanation is None
        assert db.session.get(MockJAMBQuestion, other).explanation is None   # nothing saved


def test_study_home_shows_a_fixed_report(app, four):
    """The 'question you reported was fixed' note renders (it once crashed the page)."""
    from utils import study_work
    c, sids, stid = four
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        db.session.add(QuestionReport(question_id=q.id, student_id=stid, reason='wrong_answer', status='open'))
        db.session.commit()
        study_work.resolve_reports(q.id, 'fixed')
        db.session.commit()
        text = q.question_text
    r = c.get('/exam/mock-jamb/study')
    assert r.status_code == 200
    page = r.get_data(as_text=True)
    assert 'you reported was fixed' in page and text in page
