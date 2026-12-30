"""Topic notes open where the student stopped reading (website and app)."""
from models import db, StudyNotePlace, TopicNote
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)

H = {'X-CSRFToken': 'tok'}


def _note(app, sid):
    with app.app_context():
        body = '## Key idea\n' + '\n'.join('- point %d about waves' % i for i in range(60)) + '\n## Later\nMore text.'
        db.session.add(TopicNote(subject_id=sid, topic='T1', body=body, status='published', source='staff'))
        db.session.commit()


def test_website_saves_and_reopens_the_place(app, four):
    c, sids, stid = four
    _note(app, sids[1])
    url = '/exam/mock-jamb/study/%d/notes' % sids[1]
    html = c.get(url + '?topic=T1').get_data(as_text=True)
    assert 'var place = null' in html                      # first visit: from the top
    assert c.post(url + '/place', json={'topic': 'T1', 'tab': 'lesson', 'block': 31, 'frac': 0.4, 'pct': 52,
                                        'label': 'Key idea'}).status_code in (400, 403)   # no CSRF token: refused
    r = c.post(url + '/place', headers=H, json={'topic': 'T1', 'tab': 'lesson', 'block': 31, 'frac': 0.4,
                                                'pct': 52, 'label': 'Key idea'})
    assert r.get_json()['ok'] is True
    html = c.get(url + '?topic=T1').get_data(as_text=True)
    assert '"block": 31' in html and '"label": "Key idea"' in html and 'Picked up where you stopped' in html
    page = c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    assert 'Continue reading: T1' in page and '52% read' in page and 'stopped at Key idea' in page
    # read to the end: no "Continue reading" card any more
    c.post(url + '/place', headers=H, json={'topic': 'T1', 'tab': 'lesson', 'block': 61, 'frac': 1, 'pct': 100})
    assert 'Continue reading' not in c.get('/exam/mock-jamb/study/%d' % sids[1]).get_data(as_text=True)
    with app.app_context():
        assert StudyNotePlace.query.filter_by(student_id=stid).count() == 1     # one row per topic, updated
        StudyNotePlace.query.filter_by(student_id=stid).delete()
        TopicNote.query.filter_by(subject_id=sids[1]).delete()
        db.session.commit()


def test_app_saves_the_place_and_it_opens_on_another_device(app, client, four):
    _c, sids, stid = four
    _note(app, sids[1])
    tok = _tok(app, client, stid)
    base = '/api/v1/study/subjects/%d' % sids[1]
    assert client.get(base + '/notes?topic=T1', headers=_h(tok)).get_json()['place'] is None
    r = client.post(base + '/notes/place', headers=_h(tok),
                    json={'topic': 'T1', 'tab': 'tricks', 'block': 4, 'frac': 7, 'pct': 30, 'label': 'x' * 400})
    assert r.get_json()['ok'] is True
    p = client.get(base + '/notes?topic=T1', headers=_h(tok)).get_json()['place']
    assert p['tab'] == 'tricks' and p['block'] == 4 and p['frac'] == 1 and len(p['label']) == 150   # kept in range
    assert client.get(base, headers=_h(tok)).get_json()['reading']['topic'] == 'T1'
    assert client.post(base + '/notes/place', headers=_h(tok), json={'topic': '', 'block': 2}).get_json()['ok'] is False
    with app.app_context():
        StudyNotePlace.query.filter_by(student_id=stid).delete()
        TopicNote.query.filter_by(subject_id=sids[1]).delete()
        db.session.commit()


def test_the_innermost_point_is_counted_not_the_point_around_it():
    """A sub-point inside a bullet is its own place, so the page reopens on the sub-point."""
    import pathlib
    web = pathlib.Path('templates/mock_jamb/study_topic_notes.html').read_text()
    app_js = pathlib.Path('mobile/src/components/notePlaceJs.ts').read_text()
    assert 'r.top <= TOP && r.bottom > TOP) i = j' in web            # last (deepest) match wins
    assert 'r.top<=TOP && r.bottom>TOP) i=j' in app_js
