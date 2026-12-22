"""Results kept offline in the staff app: classes the person may see, each
class's ranked totals, and a tiny {same:true} answer when nothing changed."""
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)
from tests.test_api_v1_staff_offline import _hdr


def test_results_offline_scoped_and_versioned(client, school):
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    mt = client.get('/api/v1/staff/offline/results', headers=t)
    assert mt.status_code in (200, 403)
    ma = client.get('/api/v1/staff/offline/results', headers=a).get_json()
    ids = [c['id'] for c in ma['classes']]
    assert school['mine'] in ids and school['other'] in ids
    doc = client.get(f'/api/v1/staff/offline/results/{school["mine"]}', headers=a).get_json()
    assert school['kid'] in [r['id'] for r in doc['rows']] and 'subjects' in doc and doc['v']
    same = client.get(f'/api/v1/staff/offline/results/{school["mine"]}?v={doc["v"]}', headers=a).get_json()
    assert same == {'same': True, 'v': doc['v']}
    if mt.status_code == 200:                       # a form teacher sees only their own class
        assert school['other'] not in [c['id'] for c in mt.get_json()['classes']]
        assert client.get(f'/api/v1/staff/offline/results/{school["other"]}', headers=t).status_code == 403
