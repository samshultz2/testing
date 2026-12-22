"""Staff app offline: the students directory (scoped like the website list,
tiny answer when unchanged) and the "your class / your subject" flags that
make the phone keep a teacher's own work offline without asking."""
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)
from tests.test_api_v1_staff_offline import _hdr


def test_students_directory_is_scoped_and_skips_unchanged(client, school):
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    mine = client.get('/api/v1/staff/offline/students', headers=t).get_json()
    ids = {s['id'] for s in mine['students']}
    assert school['kid'] in ids and school['other_kid'] not in ids      # only the teacher's class
    row = next(s for s in mine['students'] if s['id'] == school['kid'])
    assert row['name'] and row['class'] and 'contacts' in row and 'medical' not in row
    everyone = client.get('/api/v1/staff/offline/students', headers=a).get_json()
    assert {school['kid'], school['other_kid']} <= {s['id'] for s in everyone['students']}
    again = client.get('/api/v1/staff/offline/students?v=' + mine['v'], headers=t).get_json()
    assert again == {'same': True, 'v': mine['v']}
    assert client.get('/api/v1/staff/offline/students').status_code == 401


def test_own_class_is_flagged_for_the_phone(client, school):
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    meta = client.get('/api/v1/staff/offline/attendance', headers=t).get_json()
    assert [c['mine'] for c in meta['classes']] == [True]
    meta = client.get('/api/v1/staff/offline/attendance', headers=a).get_json()
    assert not any(c['mine'] for c in meta['classes'])
    sc = client.get('/api/v1/staff/offline/scores', headers=t)
    if sc.status_code == 200:
        assert all('mine' in x for x in sc.get_json()['sheets'])


def test_full_profiles_in_batches_are_scoped(client, school):
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    ids = '%d,%d,999999' % (school['kid'], school['other_kid'])
    r = client.get('/api/v1/staff/offline/students/profiles?ids=' + ids, headers=t).get_json()
    assert list(r['profiles']) == [str(school['kid'])] and set(r['skipped']) == {school['other_kid'], 999999}
    assert r['profiles'][str(school['kid'])]['student']['id'] == school['kid']
    r = client.get('/api/v1/staff/offline/students/profiles?ids=' + ids, headers=a).get_json()
    assert set(r['profiles']) == {str(school['kid']), str(school['other_kid'])}
