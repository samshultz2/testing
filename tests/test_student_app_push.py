"""Student app push: the phone's token, and the job that sends new school news."""
from tests.test_api_v1_auth import _h, _login, student  # noqa: F401  (fixture)
from tests.test_api_v1_student import scored  # noqa: F401  (fixture)

TOKEN = 'ExponentPushToken[abcdefghij0123456789]'


def test_push_token_saved_and_cleared_on_sign_out(app, client, student):  # noqa: F811
    from models.models_api import ApiToken
    tok = _login(client, student).get_json()['token']
    r = client.post('/api/v1/push', headers=_h(tok), json={'token': 'not a token'})
    assert r.status_code == 400
    assert client.post('/api/v1/push', headers=_h(tok), json={'token': TOKEN}).get_json()['push'] is True
    with app.app_context():
        assert ApiToken.query.filter_by(push_token=TOKEN).count() == 1
    client.post('/api/v1/auth/logout', headers=_h(tok))
    with app.app_context():
        assert ApiToken.query.filter_by(push_token=TOKEN).count() == 0
    assert client.post('/api/v1/push', json={'token': TOKEN}).status_code == 401


def test_new_news_is_pushed_once_and_old_news_never(app, client, scored, monkeypatch):  # noqa: F811
    import utils.app_push as ap
    from models import db, Announcement
    from models.analytics_models import AnalyticsCache
    monkeypatch.setattr(ap, '_enabled', lambda app=None: True)
    tok = _login(client, scored).get_json()['token']
    client.post('/api/v1/push', headers=_h(tok), json={'token': TOKEN})
    with app.app_context():
        # registering already noted what the phone had, so a notice right after is new
        a0 = Announcement(title='Posted straight after', body='x', audience='Students')
        db.session.add(a0); db.session.commit()
        assert [m['title'] for m in ap.run_student_push(app, send=False)] == ['Posted straight after']
        a = Announcement(title='Sports day moved', body='Now on Friday at 10am', audience='Students')
        db.session.add(a); db.session.commit()
        msgs = ap.run_student_push(app, send=False)
        assert [m['title'] for m in msgs] == ['Sports day moved']
        m = msgs[0]
        assert m['to'] == TOKEN and m['data'] == {'screen': 'Notices', 'params': {}}
        assert m['channelId'] == 'school'
        # only the title, a short line and the screen travel: no sign-in token, no marks
        assert {k for k in m if not k.startswith('_')} == {'to', 'title', 'body', 'sound', 'channelId', 'priority', 'data'}  # _keys/_tok never go out
        assert ap.run_student_push(app, send=False) == []          # never twice
    # signed out: no more pushes, and what the job kept for that phone goes
    client.post('/api/v1/auth/logout', headers=_h(tok))
    with app.app_context():
        assert ap.run_student_push(app, send=False) == []
        assert AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('apppush-%')).count() == 0


def test_many_new_items_are_grouped():
    import utils.app_push as ap
    items = [{'key': str(i), 'title': 'T%d' % i, 'body': 'b', 'screen': 'Exams', 'params': {'id': i}} for i in range(5)]
    msgs = ap.student_messages(TOKEN, items)
    assert [m['title'] for m in msgs] == ['T0', 'T1', '3 more updates from school']
    assert msgs[0]['data'] == {'screen': 'Exams', 'params': {'id': 0}}


def test_push_answers_are_logged_without_personal_data(app, monkeypatch):
    """Each student send keeps a short record of Expo's answers (counts only)."""
    from utils import app_push as ap

    class R:
        status_code = 200
        def json(self):
            return {'data': [{'status': 'error', 'message': 'x', 'details': {'error': 'InvalidCredentials'}}]}
    monkeypatch.setattr('requests.post', lambda *a, **k: R())
    with app.app_context():
        tally = {}
        ap._send_all([{'to': 'ExponentPushToken[abc]', 'title': 't', 'body': 'b'}], tally=tally)
        assert tally == {'InvalidCredentials': 1}
        ap._log({'phones': 1, 'messages': 1, 'answers': tally})
        last = ap.recent_log()[-1]
        assert last['answers'] == {'InvalidCredentials': 1} and 'at' in last
        assert 'ExponentPushToken' not in str(ap.recent_log())


def test_posting_a_student_notice_pushes_straight_away(app, client, scored, monkeypatch):  # noqa: F811
    """Posting a notice for students sends it at once, not at the next minute job."""
    import threading
    import utils.app_push as ap
    from config import Config
    from tests.conftest import login_token
    monkeypatch.setattr(ap, '_enabled', lambda app=None: True)
    tok = _login(client, scored).get_json()['token']
    client.post('/api/v1/push', headers=_h(tok), json={'token': TOKEN})
    sent = []
    monkeypatch.setattr(ap, '_post', lambda batch, timeout=10, tally=None, **kw: (sent.extend(batch), [])[1])

    class Now:
        def __init__(self, target, **kw): self.f = target
        def start(self): self.f()
    monkeypatch.setattr(threading, 'Thread', Now)
    admin = app.test_client()
    admin.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': login_token(admin)})
    html = admin.get('/students').get_data(as_text=True)
    import re
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', html) or re.search(r'name="_csrf_token" value="([^"]+)"', html)
    r = admin.post('/communication/announcements/add', headers={'X-Requested-With': 'fetch'},
                   data={'title': 'Exams start Monday', 'body': 'Revise well', 'audience': 'Students',
                         '_csrf_token': csrf.group(1)}).get_json()
    assert r['ok']
    assert [m['title'] for m in sent] == ['Exams start Monday']
    with app.app_context():
        assert ap.recent_log()[-1]['messages'] == 1
