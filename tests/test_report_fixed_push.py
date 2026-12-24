"""A student who reported a question hears about it in the app once a teacher
fixes it: straight away (the push runs as the fix is saved), in the Updates
list, opening "Questions you reported"; and it drops off once they've looked."""
from models import db, QuestionReport, MockJAMBQuestion
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)


def test_fixed_report_reaches_the_app(app, client, four, monkeypatch):  # noqa: F811
    from utils import app_push, study_work
    _c, sids, stid = four
    t = _tok(app, client, stid)
    ran = []
    monkeypatch.setattr(app_push, 'student_push_now', lambda a: ran.append(a))
    with app.app_context():
        q = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).first()
        db.session.add(QuestionReport(question_id=q.id, student_id=stid, reason='wrong_answer', status='open'))
        db.session.commit()
        qid = q.id
    items = client.get('/api/v1/updates', headers=_h(t)).get_json()['items']
    assert not [i for i in items if i['kind'] == 'fixed']
    with app.test_request_context():
        assert study_work.resolve_reports(qid, 'fixed', tell=True) == 1
        assert not ran                       # nothing before the fix is saved
        db.session.commit()
        assert len(ran) == 1                 # ...then the app push runs at once
    items = client.get('/api/v1/updates', headers=_h(t)).get_json()['items']
    fx = [i for i in items if i['kind'] == 'fixed']
    assert len(fx) == 1 and fx[0]['screen'] == 'MyReports' and 'fixed' in fx[0]['title']
    assert 'Q' in fx[0]['body']             # a snippet of the question
    # pushed like any other news
    msgs = app_push.student_messages('ExponentPushToken[abcdefghijk1234567]', fx, 1)
    assert msgs[0]['data']['screen'] == 'MyReports'
    # once they've looked at their reports, it's no longer "new"
    client.post('/api/v1/study/reports/seen', headers=_h(t))
    items = client.get('/api/v1/updates', headers=_h(t)).get_json()['items']
    assert not [i for i in items if i['kind'] == 'fixed']
    with app.app_context():
        QuestionReport.query.filter_by(student_id=stid).delete()
        db.session.commit()
