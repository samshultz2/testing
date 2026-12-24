"""Student push: Google's answer (the receipt) decides what counts as sent; the
app is told which news really went out, and the test button explains failures."""
import json

from models import db
from models.models_api import ApiToken
from models.analytics_models import AnalyticsCache
from tests.test_api_v1_auth import _h
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)

PT = 'ExponentPushToken[abcdefghijk1234567]'


class _R:
    def __init__(self, data, code=200):
        self._d, self.status_code = data, code

    def json(self):
        return self._d


def test_receipts_confirm_news_and_explain_failures(app, client, four, monkeypatch):
    import requests, time
    from utils import app_push
    _c, _sids, stid = four
    t = _tok(app, client, stid)
    try:
        assert client.post('/api/v1/push', json={'token': PT}, headers=_h(t)).get_json()['push'] is True
        with app.app_context():
            tok = ApiToken.query.filter_by(push_token=PT).first()
            tid = tok.id
        # nothing confirmed yet
        assert client.get('/api/v1/updates', headers=_h(t)).get_json()['pushed'] == []
        receipts = {'r1': {'status': 'ok'}, 'r2': {'status': 'error', 'details': {'error': 'InvalidCredentials'}}}
        monkeypatch.setattr(requests, 'post', lambda url, **kw: _R({'data': receipts}))
        with app.app_context():
            app_push._keep_pending([{'id': 'r1', 'tok': tid, 'keys': ['notice-1']},
                                    {'id': 'r2', 'tok': tid, 'keys': ['notice-2']}])
            row = AnalyticsCache.query.filter_by(cache_key=app_push.PENDING_KEY).first()
            assert PT not in row.cache_value                     # no push addresses kept
            tally = app_push.check_receipts(min_age_seconds=0)
            assert tally == {'ok': 1, 'InvalidCredentials': 1}
            assert app_push.confirmed(tid) == ['notice-1']
            assert any(e.get('receipts') == tally for e in app_push.recent_log())
        assert client.get('/api/v1/updates', headers=_h(t)).get_json()['pushed'] == ['notice-1']

        # the test button: Expo takes it, Google refuses it
        monkeypatch.setattr(app_push, '_enabled', lambda *a: True)
        monkeypatch.setattr(time, 'sleep', lambda s: None)

        def fake(url, **kw):
            if url == app_push.EXPO_URL:
                return _R({'data': [{'status': 'ok', 'id': 'x9'}]})
            return _R({'data': {'x9': {'status': 'error', 'details': {'error': 'InvalidCredentials'}}}})
        monkeypatch.setattr(requests, 'post', fake)
        r = client.post('/api/v1/push/test', headers=_h(t)).get_json()
        assert r['code'] == 'InvalidCredentials' and 'expo.dev' in r['message']
        # and when it works
        monkeypatch.setattr(requests, 'post', lambda url, **kw: _R({'data': [{'status': 'ok', 'id': 'x9'}]})
                            if url == app_push.EXPO_URL else _R({'data': {'x9': {'status': 'ok'}}}))
        assert client.post('/api/v1/push/test', headers=_h(t)).get_json()['code'] == 'ok'
        # a phone that never signed up
        client.post('/api/v1/push', json={'token': ''}, headers=_h(t))
        assert client.post('/api/v1/push/test', headers=_h(t)).get_json()['code'] == 'not_registered'
    finally:
        with app.app_context():
            AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('apppush-%')).delete(synchronize_session=False)
            db.session.commit()


def test_messages_keep_keys_private():
    from utils import app_push
    items = [{'key': 'n%d' % i, 'title': 'T', 'body': 'B', 'screen': 'Home'} for i in range(5)]
    msgs = app_push.student_messages(PT, items, 7)
    assert msgs[0]['_keys'] == ['n0'] and msgs[2]['_keys'] == ['n2', 'n3', 'n4'] and msgs[0]['_tok'] == 7


def test_private_fields_never_sent(monkeypatch):
    import requests
    from utils import app_push
    sent = {}
    monkeypatch.setattr(requests, 'post', lambda url, data=None, **kw: (sent.update(body=data), _R({'data': [{'status': 'ok', 'id': 'a'}]}))[1])
    acc = []
    app_push._post(app_push.student_messages(PT, [{'key': 'n1', 'title': 'T', 'screen': 'Home'}], 3), accepted=acc)
    assert '_keys' not in sent['body'] and '_tok' not in sent['body']
    assert acc == [{'id': 'a', 'to': PT, 'tok': 3, 'keys': ['n1']}]
