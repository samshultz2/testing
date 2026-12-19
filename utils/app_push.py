"""Push notifications to the staff app (Expo push service).

The staff app registers its phone's Expo push token against its sign-in
(``ApiToken.push_token``). Whenever a bell notification is created for a user
(utils.notify), the same title, body and page path go to each of that user's
signed-in phones. Only those three travel: never a password, token or record.

Sending is best-effort, off the request thread, and switched off in tests or
with APP_PUSH_ENABLED=0. Phones Expo reports as gone are cleared on the next
send attempt for that user (DeviceNotRegistered).
"""
import json
import re
import threading

EXPO_URL = 'https://exp.host/--/api/v2/push/send'
TOKEN_RE = re.compile(r'^Expo(nent)?PushToken\[[A-Za-z0-9_-]{10,120}\]$')


def valid_token(t):
    return bool(t) and bool(TOKEN_RE.match(str(t)))


def _enabled(app=None):
    from flask import current_app
    a = app or current_app
    try:
        if a.config.get('TESTING'):
            return False
        return str(a.config.get('APP_PUSH_ENABLED', '1')).lower() not in ('0', 'false', 'no', 'off')
    except Exception:
        return False


def tokens_for(user_ids):
    """Live phone push tokens for these users (signed in, not revoked)."""
    from models import db
    from models.models_api import ApiToken
    ids = list({u for u in (user_ids or []) if u})
    if not ids:
        return []
    try:
        rows = (ApiToken.query.filter(ApiToken.user_id.in_(ids), ApiToken.kind == 'staff',
                                      ApiToken.revoked_at.is_(None), ApiToken.push_token.isnot(None))
                .with_entities(ApiToken.push_token).all())
    except Exception:
        db.session.rollback()
        return []
    return sorted({r[0] for r in rows if valid_token(r[0])})


def messages(tokens, title, body='', url=None):
    path = url if isinstance(url, str) and url.startswith('/') and not url.startswith('//') else ''
    return [{'to': t, 'title': (title or '')[:150], 'body': (body or '')[:400], 'sound': None,
             'channelId': 'default', 'priority': 'high', 'data': {'url': path[:300]}} for t in tokens]


def _post(batch, timeout=10):
    """Send one batch (<=100); returns the tokens Expo says are gone."""
    import requests
    gone = []
    try:
        r = requests.post(EXPO_URL, data=json.dumps(batch), timeout=timeout,
                          headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
        tickets = (r.json() or {}).get('data') or []
        for msg, tk in zip(batch, tickets if isinstance(tickets, list) else []):
            if (tk or {}).get('status') == 'error' and \
                    ((tk.get('details') or {}).get('error') == 'DeviceNotRegistered'):
                gone.append(msg['to'])
    except Exception:
        pass
    return gone


def _send_all(msgs, on_gone=None):
    gone = []
    for i in range(0, len(msgs), 100):
        gone += _post(msgs[i:i + 100])
    if gone and on_gone:
        try:
            on_gone(gone)
        except Exception:
            pass


# Tokens Expo reported gone; cleared from the database on the next send that
# runs inside a request for this school (the sending thread has no database).
_GONE = set()


def _prune(dead):
    """Forget tokens Expo reported gone."""
    from models import db
    from models.models_api import ApiToken
    dead = list(dead or [])
    if not dead:
        return
    try:
        ApiToken.query.filter(ApiToken.push_token.in_(dead)).update(
            {ApiToken.push_token: None}, synchronize_session=False)
        db.session.commit()
        _GONE.difference_update(dead)
    except Exception:
        db.session.rollback()


def push_to_users(user_ids, title, body='', url=None, app=None):
    """Push to every signed-in phone of these users, in the background.
    Returns how many phones were addressed (0 when off or nobody has one)."""
    if not _enabled(app):
        return 0
    toks = tokens_for(user_ids)
    if not toks:
        return 0
    dead = {t for t in toks if t in _GONE}
    toks = [t for t in toks if t not in dead]
    _prune(dead)
    if not toks:
        return 0
    msgs = messages(toks, title, body, url)

    threading.Thread(target=_send_all, args=(msgs, _GONE.update), daemon=True, name='app-push').start()
    return len(msgs)
