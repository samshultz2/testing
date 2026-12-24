"""Staff app phone notifications: token registration and the push fan-out."""
from tests.test_api_v1_staff import _h, _sign_in, school  # noqa: F401  (fixture)

TOK = 'ExponentPushToken[abcdefghijklmnop1234]'


def test_register_clear_and_validate_push_token(client, school, app):
    from models.models_api import ApiToken
    t = _sign_in(client, 'sapp_admin')
    r = client.post('/api/v1/staff/push', json={'token': 'not-a-token'}, headers=_h(t))
    assert r.status_code == 400
    r = client.post('/api/v1/staff/push', json={'token': TOK}, headers=_h(t))
    assert r.status_code == 200 and r.get_json()['push'] is True
    with app.app_context():
        assert ApiToken.query.filter_by(push_token=TOK).count() == 1
    # another account signing in on the same phone takes the token over
    t2 = _sign_in(client, 'sapp_teacher')
    client.post('/api/v1/staff/push', json={'token': TOK}, headers=_h(t2))
    with app.app_context():
        rows = ApiToken.query.filter_by(push_token=TOK).all()
        assert len(rows) == 1 and rows[0].user.username == 'sapp_teacher'
    # signing out ends it
    client.post('/api/v1/staff/logout', headers=_h(t2))
    with app.app_context():
        assert ApiToken.query.filter_by(push_token=TOK).count() == 0
    r = client.post('/api/v1/staff/push', json={'token': ''}, headers=_h(t))
    assert r.get_json()['push'] is False


def test_bell_notification_reaches_the_phone(client, school, app, monkeypatch):
    import threading
    from models import User
    from utils import app_push
    from utils.notify import notify
    t = _sign_in(client, 'sapp_admin')
    client.post('/api/v1/staff/push', json={'token': TOK}, headers=_h(t))
    sent = []
    monkeypatch.setattr(app_push, '_enabled', lambda app=None: True)
    monkeypatch.setattr(app_push, '_post', lambda batch, timeout=10, tally=None, **kw: (sent.extend(batch), [batch[0]['to']])[1])

    class Now:
        def __init__(self, target, args, **kw): self.f, self.a = target, args
        def start(self): self.f(*self.a)
    monkeypatch.setattr(threading, 'Thread', Now)
    with app.test_request_context():
        uid = User.query.filter_by(username='sapp_admin').first().id
        notify('Fees paid', 'Ada paid 5,000', '/finance/payments/3', user_id=uid)
        assert sent and sent[0]['to'] == TOK and sent[0]['data'] == {'url': '/finance/payments/3'}
        assert sent[0]['title'] == 'Fees paid'
        # Expo said the phone is gone: it is cleared on the next send
        assert TOK in app_push._GONE
        sent.clear()
        assert app_push.push_to_users([uid], 'Again') == 0
        from models.models_api import ApiToken
        assert ApiToken.query.filter_by(push_token=TOK).count() == 0


def test_push_messages_carry_only_a_site_path():
    from utils.app_push import messages, valid_token
    m = messages([TOK], 'T', 'B', 'https://evil.example/x')[0]
    assert m['data'] == {'url': ''}
    assert messages([TOK], 'T', 'B', '//evil')[0]['data'] == {'url': ''}
    assert valid_token(TOK) and valid_token('ExpoPushToken[abcdefghijk_-12]') and not valid_token('x')


def test_staff_test_button_explains_googles_answer(client, school, app, monkeypatch):
    import json as _j, requests, time
    from utils import app_push
    t = _sign_in(client, 'sapp_admin')
    assert client.post('/api/v1/staff/push/test', headers=_h(t)).get_json()['code'] in ('off', 'not_registered')
    client.post('/api/v1/staff/push', json={'token': TOK}, headers=_h(t))
    monkeypatch.setattr(app_push, '_enabled', lambda *a: True)
    monkeypatch.setattr(time, 'sleep', lambda s: None)
    sent = []

    class R:
        def __init__(self, d): self.d = d
        def json(self): return self.d

    def fake(url, data=None, **kw):
        if url == app_push.EXPO_URL:
            sent.extend(_j.loads(data))
            return R({'data': [{'status': 'ok', 'id': 'z1'}]})
        return R({'data': {'z1': {'status': 'error', 'details': {'error': 'InvalidCredentials'}}}})
    monkeypatch.setattr(requests, 'post', fake)
    r = client.post('/api/v1/staff/push/test', headers=_h(t)).get_json()
    assert r['code'] == 'InvalidCredentials' and 'com.edusyncra.staff' in r['message'] and 'com.edusyncra.app' not in r['message']
    assert sent[0]['channelId'] == 'default' and sent[0]['data'] == {'url': '/'}
