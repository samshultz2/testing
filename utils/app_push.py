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


def _post(batch, timeout=10, tally=None, accepted=None):
    """Send one batch (<=100); returns the tokens Expo says are gone. When
    ``tally`` is a dict, counts each answer ('ok' or Expo's error code). When
    ``accepted`` is a list, each accepted message's ticket is added to it as
    {'id', 'to', 'tok', 'keys'} so its receipt (Google's answer) can be read."""
    import requests
    gone = []
    wire = [{k: v for k, v in m.items() if not k.startswith('_')} for m in batch]
    try:
        r = requests.post(EXPO_URL, data=json.dumps(wire), timeout=timeout,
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
            if accepted is not None and tk.get('status') == 'ok' and tk.get('id'):
                accepted.append({'id': tk['id'], 'to': msg['to'], 'tok': msg.get('_tok'), 'keys': msg.get('_keys') or []})
    except Exception as e:
        if tally is not None:
            k = 'could not reach Expo (%s)' % e.__class__.__name__
            tally[k] = tally.get(k, 0) + len(batch)
    return gone


def _send_all(msgs, on_gone=None, tally=None, accepted=None):
    gone = []
    for i in range(0, len(msgs), 100):
        gone += _post(msgs[i:i + 100], tally=tally, accepted=accepted)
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


def student_messages(token, items, tok_id=None):
    """Expo messages for these new items (at most two, then "N more")."""
    show = items if len(items) <= 3 else items[:2] + [
        {'title': '%d more updates from school' % (len(items) - 2), 'body': 'Tap to see them all.',
         'screen': 'Updates', 'params': {}, '_keys': [x.get('key') for x in items[2:]]}]
    out = []
    for x in show:
        params = x.get('params') or {}
        out.append({'to': token, 'title': (x.get('title') or '')[:150], 'body': (x.get('body') or '')[:400],
                    'sound': None, 'channelId': 'school', 'priority': 'high',
                    'data': {'screen': str(x.get('screen') or 'Home')[:40],
                             'params': {k: v for k, v in params.items() if isinstance(v, (int, str))}},
                    '_tok': tok_id, '_keys': x.get('_keys') or ([x['key']] if x.get('key') else [])})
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
    try:
        check_receipts()
    except Exception:
        pass
    import json as _json
    from datetime import timedelta
    from flask import g, has_request_context
    from models import db, local_now
    from models.analytics_models import AnalyticsCache
    from models.models_api import ApiToken
    try:
        from utils.test_student import everywhere
        toks = everywhere(ApiToken.query.filter(ApiToken.kind == 'student', ApiToken.revoked_at.is_(None),
                                                ApiToken.push_token.isnot(None))).all()   # the test student's phone too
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
        prev_student, prev_ok = g.get('api_student'), g.get('test_student_ok')
        try:
            for t in toks:
                g.test_student_ok = t.student_id          # each phone's student sees its own rows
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
                        msgs.extend(student_messages(t.push_token, fresh, t.id))
                        row.cache_value = _json.dumps((seen + [x['key'] for x in fresh])[-300:])
                row.expires_at = local_now() + timedelta(days=SEEN_DAYS)
        finally:
            g.api_student, g.test_student_ok = prev_student, prev_ok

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
        tally, accepted = {}, []
        _send_all(msgs, on_gone=_prune, tally=tally, accepted=accepted)
        _log({'phones': len({m['to'] for m in msgs}), 'messages': len(msgs), 'answers': tally})
        _keep_pending(accepted)
    return msgs


# ---- receipts: Google's answer ---------------------------------------------------
# Expo's first answer ("ok") only means Expo took the message. Whether Google's
# Firebase took it for the phone comes a few seconds later as a receipt; a wrong
# Firebase key or app shows up only there (InvalidCredentials, MismatchSenderId).
# Accepted tickets wait in "apppush-pending"; each minute their receipts are read,
# the log gets Google's answers, and the news a phone really got is remembered in
# "apppush-ok-<sign-in id>" so the app can show anything else itself.

RECEIPTS_URL = 'https://exp.host/--/api/v2/push/getReceipts'
PENDING_KEY = 'apppush-pending'
OK_PREFIX = 'apppush-ok-'

EXPLAIN = {
    'ok': 'Delivered to Google for the phone — it should show now.',
    'InvalidCredentials': "Google refused it: the Firebase key on expo.dev isn't right for this app. Upload the "
                          "service account key (FCM V1) under the student app's credentials for Android, "
                          "package com.edusyncra.app.",
    'MismatchSenderId': "Google refused it: the Firebase project on expo.dev doesn't match the one built into "
                        "the app (google-services.json). Use the key from the same Firebase project.",
    'DeviceNotRegistered': 'This phone no longer accepts pushes (app removed, data cleared or signed out). Open the '
                           'app again and it signs up afresh.',
    'MessageTooBig': 'The message was too big.',
    'MessageRateExceeded': 'Too many messages to this phone at once; it slows down for a while.',
    'ExpoError': 'Expo had a problem on its side; it usually clears by itself.',
    'pending': "Expo took it; Google's answer isn't back yet. Wait a minute and see if it arrived.",
}


def _cache_rw(key, default):
    import json as _json
    from models import db
    from models.analytics_models import AnalyticsCache
    row = AnalyticsCache.query.filter_by(cache_key=key).first()
    if row is None:
        row = AnalyticsCache(cache_key=key, cache_value=_json.dumps(default))
        db.session.add(row)
    try:
        val = _json.loads(row.cache_value)
    except ValueError:
        val = default
    return row, val


def _keep_pending(accepted):
    import json as _json
    from datetime import timedelta
    from models import db, local_now
    if not accepted:
        return
    try:
        row, rows = _cache_rw(PENDING_KEY, [])
        now = local_now().strftime('%Y-%m-%d %H:%M:%S')
        rows = (rows or []) + [dict(a, to=None, at=now) for a in accepted]     # no push addresses kept
        row.cache_value = _json.dumps(rows[-2000:])
        row.expires_at = local_now() + timedelta(days=2)
        db.session.commit()
    except Exception:
        db.session.rollback()


def get_receipts(ids, timeout=10):
    """{ticket id: receipt} for the receipts Expo has ready."""
    import requests
    out = {}
    for i in range(0, len(ids), 300):
        r = requests.post(RECEIPTS_URL, data=json.dumps({'ids': ids[i:i + 300]}), timeout=timeout,
                          headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
        out.update((r.json() or {}).get('data') or {})
    return out


def confirmed(api_token_id):
    """Keys of news this sign-in's phone is known to have been sent (Google said ok)."""
    import json as _json
    from models.analytics_models import AnalyticsCache
    try:
        row = AnalyticsCache.query.filter_by(cache_key=OK_PREFIX + str(api_token_id)).first()
        return _json.loads(row.cache_value) if row else []
    except Exception:
        return []


def check_receipts(min_age_seconds=15, give_up_minutes=60):
    """Read the receipts of accepted student pushes; returns the tally."""
    import json as _json
    from datetime import datetime, timedelta
    from models import db, local_now
    from models.models_api import ApiToken
    row, rows = _cache_rw(PENDING_KEY, [])
    if not rows:
        db.session.rollback()
        return {}
    now = local_now()

    def age(x):
        try:
            return (now - datetime.strptime(x.get('at'), '%Y-%m-%d %H:%M:%S')).total_seconds()
        except (TypeError, ValueError):
            return 10 ** 9
    ready = [x for x in rows if age(x) >= min_age_seconds]
    if not ready:
        db.session.rollback()
        return {}
    try:
        got = get_receipts([x['id'] for x in ready])
    except Exception as e:
        _log({'receipts': {'could not reach Expo for receipts (%s)' % e.__class__.__name__: len(ready)}})
        return {}
    tally, keep, oks, gone_toks = {}, [], {}, set()
    for x in rows:
        rc = got.get(x['id'])
        if rc is None:
            if age(x) < give_up_minutes * 60:
                keep.append(x)
            else:
                tally['no answer from Google'] = tally.get('no answer from Google', 0) + 1
            continue
        if rc.get('status') == 'ok':
            tally['ok'] = tally.get('ok', 0) + 1
            if x.get('tok'):
                oks.setdefault(x['tok'], []).extend(x.get('keys') or [])
        else:
            code = (rc.get('details') or {}).get('error') or 'error'
            tally[code] = tally.get(code, 0) + 1
            if code == 'DeviceNotRegistered' and x.get('tok'):
                gone_toks.add(x['tok'])
    row.cache_value = _json.dumps(keep)
    for tok, keys in oks.items():
        r2, have = _cache_rw(OK_PREFIX + str(tok), [])
        have = list(have or [])
        r2.cache_value = _json.dumps((have + [k for k in keys if k not in set(have)])[-300:])
        r2.expires_at = now + timedelta(days=SEEN_DAYS)
    if gone_toks:
        ApiToken.query.filter(ApiToken.id.in_(list(gone_toks))).update({ApiToken.push_token: None},
                                                                        synchronize_session=False)
    db.session.commit()
    if tally:
        _log({'receipts': tally})
    return tally


def _explain(code, staff=False, fallback=''):
    msg = EXPLAIN.get(code, fallback or code)
    if staff and code == 'InvalidCredentials':
        msg = msg.replace("the student app's credentials", "the staff app's credentials (project Edusyncra Staff)") \
                 .replace('com.edusyncra.app', 'com.edusyncra.staff')
    return msg


def test_push(api_token, wait_seconds=8, staff=False):
    """Send one test push to this sign-in's phone now and wait briefly for
    Google's answer. Returns {'step', 'code', 'message'}; no push address."""
    import time
    import requests
    if not _enabled():
        return {'step': 'server', 'code': 'off', 'message': 'Push sending is switched off on the school server '
                '(APP_PUSH_ENABLED).'}
    if not valid_token(api_token.push_token):
        return {'step': 'phone', 'code': 'not_registered', 'message': "This phone hasn't signed up for pushes. "
                'Allow notifications for the app, then try again. If it still fails, this copy of the app may be '
                'too old for push — install the latest app from the school website.'}
    msg = {'to': api_token.push_token, 'title': 'Test from your school ✅', 'body': 'Notifications reach this phone.',
           'sound': 'default', 'channelId': 'default' if staff else 'school', 'priority': 'high',
           'data': {'url': '/'} if staff else {'screen': 'Home'}}
    try:
        r = requests.post(EXPO_URL, data=json.dumps([msg]), timeout=10,
                          headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
        body = r.json() or {}
    except Exception as e:
        return {'step': 'server', 'code': 'unreachable', 'message': 'The school server could not reach Expo (%s). '
                'Check that it can make HTTPS calls to exp.host.' % e.__class__.__name__}
    tk = ((body.get('data') or [None])[0]) or {}
    if tk.get('status') != 'ok':
        code = (tk.get('details') or {}).get('error') or ((body.get('errors') or [{}])[0].get('code')) or 'error'
        if code == 'DeviceNotRegistered':
            _prune([api_token.push_token])
        return {'step': 'expo', 'code': code, 'message': _explain(code, staff, tk.get('message') or 'Expo refused it.')}
    waited = 0.0
    while waited <= wait_seconds:
        time.sleep(2)
        waited += 2
        try:
            rc = get_receipts([tk['id']]).get(tk['id'])
        except Exception:
            rc = None
        if rc:
            code = 'ok' if rc.get('status') == 'ok' else ((rc.get('details') or {}).get('error') or 'error')
            if code == 'DeviceNotRegistered':
                _prune([api_token.push_token])
            return {'step': 'google', 'code': code, 'message': _explain(code, staff, rc.get('message') or code)}
    return {'step': 'google', 'code': 'pending', 'message': EXPLAIN['pending']}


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
