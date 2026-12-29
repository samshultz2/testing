"""Topic notes grouped the way the coded JAMB syllabus groups them."""
from types import SimpleNamespace

from models import db, TopicNote
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four, _items  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h


def test_groups_follow_the_coded_syllabus(app):
    from utils import topic_groups as tg
    with app.app_context():
        phy = SimpleNamespace(id=-1, name='Physics')        # no imported syllabus: the bundled one
        g = tg.groups(phy, ['Classification', 'Friction', 'Production and propagation', 'Units',
                            'My own topic', 'Characteristics/properties'])
        assert [x['name'] for x in g] == ['Measurements and Units', 'Friction', 'Waves', 'Other topics']
        waves = g[2]
        assert waves['n'] == 20 and waves['topics'] == ['Production and propagation', 'Classification',
                                                        'Characteristics/properties']
        assert g[0]['n'] == 1 and g[0]['topics'] == ['Units'] and g[1]['n'] == 6
        assert g[-1] == {'n': None, 'code': '', 'name': 'Other topics', 'topics': ['My own topic']}
        both = [x['name'] for x in tg.groups(phy, ['Liquids', 'Gases', 'Solids'])]
        assert both == ['Thermal Expansion', 'Conduction of Electricity Through Liquids and Gases']
        assert tg.groups(SimpleNamespace(id=-1, name='Underwater basket weaving'), ['A']) is None


def test_app_and_website_show_the_groups(app, client, four, monkeypatch):
    from utils import topic_groups as tg
    c, sids, stid = four
    sid = sids[1]
    monkeypatch.setattr(tg, 'outline', lambda subject: [
        {'code': 'A', 'name': 'Section one', 'topics': ['T1', 'T2']},
        {'code': 'B', 'name': 'Section two', 'topics': ['T3']}])
    with app.app_context():
        TopicNote.query.filter_by(subject_id=sid).delete()
        for t in ('T3', 'T1', 'T2', 'Extra'):
            db.session.add(TopicNote(subject_id=sid, topic=t, body='## Key idea\n- x', status='published'))
        db.session.commit()
    try:
        tok = _tok(app, client, stid)
        info = client.get('/api/v1/study/subjects/%d' % sid, headers=_h(tok)).get_json()
        got = info['noted_groups']           # (ready-made notes the subject gets go under "Other topics" too)
        assert [(x['n'], x['name'], x['topics']) for x in got[:2]] == [
            (1, 'Section one', ['T1', 'T2']), (2, 'Section two', ['T3'])]
        assert got[-1]['name'] == 'Other topics' and got[-1]['n'] is None and 'Extra' in got[-1]['topics']
        page = c.get('/exam/mock-jamb/study/%d' % sid).get_data(as_text=True)
        assert 'Syllabus order' in page and '<b>Section one</b>' in page and '2 subtopics' in page
        assert '<b>Other topics</b>' in page and page.index('<b>T1</b>') < page.index('<b>T2</b>')
    finally:
        with app.app_context():
            TopicNote.query.filter_by(subject_id=sid).delete()
            db.session.commit()
