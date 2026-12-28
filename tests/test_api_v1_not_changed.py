"""App data reads answer "nothing changed" (304, no body) when the app quotes
the fingerprint of the copy it holds and the page is the same; the page is
built afresh every time, so a change always comes through in full."""
from models import db, StudyAnswer
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)


def test_unchanged_page_is_a_short_no_change(app, client, four):
    _c, subs, stid = four
    tok = _tok(app, client, stid)
    r = client.get('/api/v1/study/progress', headers=_h(tok))
    assert r.status_code == 200
    tag = r.headers.get('ETag')
    assert tag and r.headers['Cache-Control'] == 'no-store'
    assert 'ETag' in r.headers.get('Access-Control-Expose-Headers', '')
    assert 'If-None-Match' in r.headers.get('Access-Control-Allow-Headers', '')
    # the same page again, quoting the copy: no change, no body
    r2 = client.get('/api/v1/study/progress', headers={**_h(tok), 'If-None-Match': tag})
    assert r2.status_code == 304 and r2.data == b''
    # nginx marks the tag weak when it compresses the reply: still matches
    r3 = client.get('/api/v1/study/progress', headers={**_h(tok), 'If-None-Match': 'W/' + tag})
    assert r3.status_code == 304
    # something changed (an answer): the new page comes in full, with a new tag
    with app.app_context():
        from models import MockJAMBQuestion
        q = MockJAMBQuestion.query.filter_by(subject_id=subs[1]).first()
        db.session.add(StudyAnswer(student_id=stid, subject_id=q.subject_id, question_id=q.id,
                                   selected='A', is_correct=True, mode='practice'))
        db.session.commit()
    r4 = client.get('/api/v1/study/progress', headers={**_h(tok), 'If-None-Match': tag})
    assert r4.status_code == 200 and r4.data and r4.headers['ETag'] != tag
    # a stale or made-up tag never gets a "no change"
    assert client.get('/api/v1/study/progress', headers={**_h(tok), 'If-None-Match': '"nope"'}).status_code == 200


def test_writes_and_errors_carry_no_fingerprint(app, client, four):
    _c, subs, stid = four
    tok = _tok(app, client, stid)
    r = client.post('/api/v1/study/goal', json={}, headers=_h(tok))
    assert 'ETag' not in r.headers
    r = client.get('/api/v1/study/progress')            # not signed in
    assert r.status_code == 401 and 'ETag' not in r.headers
