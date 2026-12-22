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


def _post(batch, timeout=10, tally=None):
    """Send one batch (<=100); returns the tokens Expo says are gone. When
    ``tally`` is a dict, counts each answer ('ok' or Expo's error code)."""
    import requests
    gone = []
    try:
        r = requests.post(EXPO_URL, data=json.dumps(batch), timeout=timeout,
                          headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
        body = r.json() or {}
        tickets = body.get('data') or []
        if tally is not None and not isinstance(tickets, list):
            tickets = []
        if tally is not None and not tickets:
            err = (body.get('errors') or [{}])[0]
            tally[err.get('code') or ('HTTP %s' % r.status_code)] = tally.get(err.get('code') or ('HTTP %s' % r.status_code), 0) + len(batch)
        for msg, tk in zip(batch, tickets):
            tk = tk or {}
            if tally is not None:
                k = 'ok' if tk.get('status') == 'ok' else ((tk.get('details') or {}).get('error') or 'error')
                tally[k] = tally.get(k, 0) + 1
            if tk.get('status') == 'error' and \
                    ((tk.get('details') or {}).get('error') == 'DeviceNotRegistered'):
                gone.append(msg['to'])
    except Exception as e:
        if tally is not None:
            k = 'could not reach Expo (%s)' % e.__class__.__name__
            tally[k] = tally.get(k, 0) + len(batch)
    return gone


def _send_all(msgs, on_gone=None, tally=None):
    gone = []
    for i in range(0, len(msgs), 100):
        gone += _post(msgs[i:i + 100], tally=tally)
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


# ---- the student app ------------------------------------------------------------
# The student app's "what's new" list (routes/api_v1/updates.items_for) is
# worked out here for each phone that has push on, about once a minute (the jobs
# worker's tick), and anything new goes to that phone straight away. Each phone's
# seen keys are kept in AnalyticsCache ("apppush-<sign-in id>"), so nothing is
# sent twice; the first look at a phone only remembers, so old news isn't sent.
# A push holds the title, a short line and the app screen to open, nothing else.

SEEN_PREFIX = 'apppush-'
SEEN_DAYS = 60


def student_messages(token, items):
    """Expo messages for these new items (at most two, then "N more")."""
    show = items if len(items) <= 3 else items[:2] + [
        {'title': '%d more updates from school' % (len(items) - 2), 'body': 'Open the app to see them.',
         'screen': 'Home', 'params': {}}]
    out = []
    for x in show:
        params = x.get('params') or {}
        out.append({'to': token, 'title': (x.get('title') or '')[:150], 'body': (x.get('body') or '')[:400],
                    'sound': None, 'channelId': 'school', 'priority': 'high',
                    'data': {'screen': str(x.get('screen') or 'Home')[:40],
                             'params': {k: v for k, v in params.items() if isinstance(v, (int, str))}}})
    return out


LOG_KEY = 'apppush-log'


def _log(entry):
    """Keep the last 20 student push sends (time, how many, Expo's answers);
    no names, no push addresses. Shown by scripts/push_check.py."""
    import json as _json
    from datetime import timedelta
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    try:
        row = AnalyticsCache.query.filter_by(cache_key=LOG_KEY).first()
        if row is None:
            row = AnalyticsCache(cache_key=LOG_KEY, cache_value='[]')
            db.session.add(row)
        try:
            rows = _json.loads(row.cache_value) or []
        except ValueError:
            rows = []
        entry['at'] = local_now().strftime('%Y-%m-%d %H:%M:%S')
        row.cache_value = _json.dumps((rows + [entry])[-20:])
        row.expires_at = local_now() + timedelta(days=365)
        db.session.commit()
    except Exception:
        db.session.rollback()


def recent_log():
    import json as _json
    from models.analytics_models import AnalyticsCache
    row = AnalyticsCache.query.filter_by(cache_key=LOG_KEY).first()
    try:
        return _json.loads(row.cache_value) if row else []
    except ValueError:
        return []


def remember_seen(api_token, items):
    """Record ``items`` as already seen by this phone (on registering)."""
    import json as _json
    from datetime import timedelta
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    key = SEEN_PREFIX + str(api_token.id)
    row = AnalyticsCache.query.filter_by(cache_key=key).first()
    if row is None:
        row = AnalyticsCache(cache_key=key, cache_value='[]')
        db.session.add(row)
    try:
        seen = _json.loads(row.cache_value) or []
    except ValueError:
        seen = []
    keys = [x['key'] for x in items]
    row.cache_value = _json.dumps((seen + [k for k in keys if k not in set(seen)])[-300:])
    row.expires_at = local_now() + timedelta(days=SEEN_DAYS)
    db.session.commit()


def run_student_push(app, send=True):
    """One pass for the current school; returns the messages sent."""
    if not _enabled(app):
        return []
    import json as _json
    from datetime import timedelta
    from flask import g, has_request_context
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    from models.models_api import ApiToken
    try:
        toks = ApiToken.query.filter(ApiToken.kind == 'student', ApiToken.revoked_at.is_(None),
                                     ApiToken.push_token.isnot(None)).all()
        kept = {c.cache_key: c for c in AnalyticsCache.query.filter(
            AnalyticsCache.cache_key.like(SEEN_PREFIX + '%')).all()}
    except Exception:
        db.session.rollback()
        return []
    live = {SEEN_PREFIX + str(t.id) for t in toks}
    for k, row in kept.items():                       # signed out or switched off
        if k not in live:
            db.session.delete(row)
    msgs = []
    from routes.api_v1.updates import items_for

    def one_pass():
        prev_student = g.get('api_student')
        try:
            for t in toks:
                st = t.student
                if st is None or not valid_token(t.push_token) or not getattr(st, 'is_active', True):
                    continue
                try:
                    items = items_for(st)
                except Exception:
                    db.session.rollback()
                    continue
                key = SEEN_PREFIX + str(t.id)
                row = kept.get(key)
                keys = [x['key'] for x in items]
                if row is None:                       # first look at this phone: just remember
                    row = AnalyticsCache(cache_key=key, cache_value=_json.dumps(keys))
                    db.session.add(row)
                    kept[key] = row
                else:
                    try:
                        seen = _json.loads(row.cache_value) or []
                    except ValueError:
                        seen = []
                    had = set(seen)
                    fresh = [x for x in items if x['key'] not in had]
                    if fresh:
                        msgs.extend(student_messages(t.push_token, fresh))
                        row.cache_value = _json.dumps((seen + [x['key'] for x in fresh])[-300:])
                row.expires_at = local_now() + timedelta(days=SEEN_DAYS)
        finally:
            g.api_student = prev_student

    if has_request_context():
        one_pass()
    else:
        with app.test_request_context('/'):
            one_pass()
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return []
    if msgs and send:
        tally = {}
        _send_all(msgs, on_gone=_prune, tally=tally)
        _log({'phones': len({m['to'] for m in msgs}), 'messages': len(msgs), 'answers': tally})
    return msgs


def student_push_now(app):
    """Run the student pass straight away (e.g. a notice was just posted), in
    the background so the page answers at once. On PostgreSQL it shares the
    scheduler's lock, so it never runs alongside the minute job (no doubles);
    if the job is running right now, the job sends it instead."""
    if not _enabled(app):
        return
    import threading
    from flask import g
    eng = g.get('tenant_engine')

    def work():
        with app.app_context():
            if eng is not None:
                g.tenant_engine = eng
            from models import db
            from sqlalchemy import text
            locked = False
            try:
                if db.session.get_bind().dialect.name == 'postgresql':
                    from app import _SCHED_LOCK_KEY
                    locked = bool(db.session.execute(text('SELECT pg_try_advisory_lock(:k)'),
                                                     {'k': _SCHED_LOCK_KEY}).scalar())
                    if not locked:
                        return
                run_student_push(app)
            except Exception:
                db.session.rollback()
            finally:
                if locked:
                    try:
                        db.session.execute(text('SELECT pg_advisory_unlock(:k)'), {'k': _SCHED_LOCK_KEY})
                        db.session.commit()
                    except Exception:
                        db.session.rollback()
                db.session.remove()

    threading.Thread(target=work, daemon=True).start()
