"""Reading aids for the novel: where the student stopped and how far through
each chapter, saved on the server so the website and the app share it."""
import re
import time

from tests.test_novel_library import novel  # noqa: F401  (fixture)
from tests.test_mock_jamb_sitting_save import _portal_login
from tests.test_novel_marks import _chapter


def test_merge_keeps_the_newer_place_and_finished_chapters(app, novel):
    from models import Student
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    with app.app_context():
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        now = int(time.time() * 1000)
        nr.merge(sid, nid, {'chapters': {'1': {'para': 12, 'pct': 0.4, 'at': now}}, 'last': {'chapter': 1, 'para': 12, 'pct': 0.4, 'at': now}})
        # an older place from another device doesn't move them back
        r = nr.merge(sid, nid, {'chapters': {'1': {'para': 3, 'pct': 0.1, 'at': now - 5000}}, 'last': {'chapter': 1, 'para': 3, 'pct': 0.1, 'at': now - 5000}})
        assert r['chapters']['1']['para'] == 12 and r['last']['para'] == 12
        # finishing, then reading from the top again: still finished
        nr.merge(sid, nid, {'chapters': {'1': {'para': 40, 'pct': 0.99, 'at': now + 1}}})
        r = nr.merge(sid, nid, {'chapters': {'1': {'para': 0, 'pct': 0, 'at': now + 2}}})
        assert r['chapters']['1'] == {'para': 0, 'pct': 0.0, 'at': now + 2, 'done': True}
        # junk is ignored, numbers clamped
        r = nr.merge(sid, nid, {'chapters': {'x': {'para': 1}, '2': {'para': -5, 'pct': 7, 'at': 'no'}, '3': 'bad'}, 'last': {'chapter': 'z'}})
        assert '2' not in r['chapters'] and 'x' not in r['chapters'] and r['last']['para'] == 12
        r = nr.merge(sid, nid, {'chapters': {'2': {'para': -5, 'pct': 7, 'at': now}}})
        assert r['chapters']['2'] == {'para': 0, 'pct': 1.0, 'at': now, 'done': True}


def test_place_is_shared_between_website_and_app(app, client, novel):
    from models import db, Student, NovelReading
    nid = _chapter(app, novel)
    with app.app_context():
        NovelReading.query.delete(); db.session.commit()
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert 'id="nrGuide"' in page and 'spot=null' in page.replace(' ', '')
    csrf = re.search(r'csrf-token" content="([^"]+)"', page).group(1)
    now = int(time.time() * 1000)
    r = c.post('/exam/mock-jamb/study/novel/reading', headers={'X-CSRFToken': csrf},
               json={'chapters': {'1': {'para': 2, 'pct': 0.5, 'at': now}}, 'last': {'chapter': 1, 'para': 2, 'pct': 0.5, 'at': now}})
    assert r.status_code == 200 and r.get_json()['reading']['last']['chapter'] == 1
    # the novel page shows where they stopped; the chapter opens there
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'You stopped here' in home and '50% read' in home and 'Continue reading' in home
    assert '"para": 2' in c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)

    # the app sees the same place, and its reading shows on the website
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}
    g = client.get('/api/v1/study/novel/reading', headers=a).get_json()
    assert g['reading']['chapters']['1']['para'] == 2 and g['book']
    client.post('/api/v1/study/novel/reading', headers=a,
                json={'chapters': {'1': {'para': 5, 'pct': 0.99, 'at': now + 10}}, 'last': {'chapter': 1, 'para': 5, 'pct': 0.99, 'at': now + 10}})
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'Finished' in home and '1 of 1 chapters finished' in home

    # another student has their own (empty) place
    with app.app_context():
        other = Student(first_name='Oth', surname='Er', student_id=novel['student'] + 'Y', gender='Male', is_active=True)
        other.set_portal_password('pass123'); db.session.add(other); db.session.commit()
        oid = other.id
    t2 = client.post('/api/v1/auth/login', json={'student_id': novel['student'] + 'Y', 'password': 'pass123'}).get_json()['token']
    assert client.get('/api/v1/study/novel/reading', headers={'Authorization': 'Bearer ' + t2}).get_json()['reading'] == {'chapters': {}, 'last': None}
    assert client.get('/api/v1/study/novel/reading').status_code == 401
    with app.app_context():
        NovelReading.query.filter_by(novel_id=nid).delete()
        db.session.delete(db.session.get(Student, oid)); db.session.commit()
