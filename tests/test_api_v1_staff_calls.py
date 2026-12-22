"""Parent call log from the staff app: logged offline and sent in a batch,
saved once per phone key, and limited to students the user may open."""
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)
from tests.test_api_v1_staff_offline import _hdr


def _call(sid, key, **kw):
    c = {'key': key, 'student_id': sid, 'contact_name': 'Mrs Ade', 'contact_phone': '0803 000 0000',
         'relationship': 'Mother', 'outcome': 'spoke', 'reason': 'absence', 'note': 'Unwell, back Monday.'}
    c.update(kw)
    return c


def test_calls_sync_once_and_list(client, school):
    from models import local_now
    t = _hdr(client, 'sapp_teacher')
    now = local_now().isoformat(timespec='minutes')
    body = {'calls': [_call(school['kid'], 'k-aaaaaaaa1', called_at=now),
                      _call(school['other_kid'], 'k-aaaaaaaa2', called_at=now),     # not the teacher's student
                      _call(school['kid'], 'k-aaaaaaaa3', called_at='2001-01-01T09:00')]}
    r = client.post('/api/v1/staff/calls/sync', json=body, headers=t).get_json()
    assert r['saved'] == ['k-aaaaaaaa1']
    assert {x['key'] for x in r['rejected']} == {'k-aaaaaaaa2', 'k-aaaaaaaa3'}
    again = client.post('/api/v1/staff/calls/sync', json={'calls': [body['calls'][0]]}, headers=t).get_json()
    assert again['saved'] == ['k-aaaaaaaa1'] and not again['rejected']
    rows = client.get('/api/v1/staff/students/%d/calls' % school['kid'], headers=t).get_json()['calls']
    assert len(rows) == 1 and rows[0]['mine'] and rows[0]['note'] == 'Unwell, back Monday.'
    assert client.get('/api/v1/staff/students/%d/calls' % school['other_kid'], headers=t).status_code == 403
    a = _hdr(client, 'sapp_admin')
    rows = client.get('/api/v1/staff/students/%d/calls' % school['kid'], headers=a).get_json()['calls']
    assert len(rows) == 1 and not rows[0]['mine']
    assert client.get('/api/v1/staff/students/%d/calls' % school['kid']).status_code == 401


def test_last_call_lookup_is_scoped(client, school):
    from models import local_now
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    now = local_now().isoformat(timespec='minutes')
    for key, sid in (('l-call-0001', school['kid']), ('l-call-0002', school['other_kid'])):
        client.post('/api/v1/staff/calls/sync', headers=a, json={'calls': [
            {'key': key, 'student_id': sid, 'called_at': now, 'outcome': 'spoke', 'reason': 'absence'}]})
    ids = f"{school['kid']},{school['other_kid']},x"
    mine = client.get(f'/api/v1/staff/calls/last?ids={ids}', headers=t).get_json()['last']
    assert set(mine) == {str(school['kid'])} and mine[str(school['kid'])]['called_at'][:10] == now[:10]
    allc = client.get(f'/api/v1/staff/calls/last?ids={ids}', headers=a).get_json()['last']
    assert set(allc) == {str(school['kid']), str(school['other_kid'])}
