"""Check phone push for the staff and student apps.

    .venv/bin/python scripts/push_check.py                 # how many phones can get pushes
    .venv/bin/python scripts/push_check.py --staff USERNAME   # send one test to that staff member
    .venv/bin/python scripts/push_check.py --student ADM_NO   # send one test to that student

It prints what Expo answers for each phone ("ok", or the reason, such as
InvalidCredentials when the Firebase key isn't uploaded on expo.dev). Push
addresses are shortened in the output; nothing else about anyone is printed.
In a multi-school setup, pass --school SUBDOMAIN.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('RUN_INPROCESS_JOBS', '0')


def short(t):
    return (t[:22] + '…') if t else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--staff')
    ap.add_argument('--student')
    ap.add_argument('--school')
    a = ap.parse_args()
    from app import create_app
    app = create_app()
    with app.app_context():
        if app.config.get('MULTI_TENANT'):
            if not a.school:
                print('Multi-school setup: add --school SUBDOMAIN'); return
            from flask import g
            from utils import tenancy
            from utils.tenant_runtime import _engine_for
            t = next((x for x in tenancy.list_tenants() if x.subdomain == a.school), None)
            if t is None:
                print('No school called', a.school); return
            g.tenant_engine = _engine_for(t.database_url)
        run(app, a)


def run(app, a):
    import requests
    from models import Student, User
    from models.models_api import ApiToken
    from utils.app_push import EXPO_URL, _enabled, valid_token
    print('Push sending switched on:', 'yes' if _enabled(app) else 'NO (APP_PUSH_ENABLED is off)')
    live = ApiToken.query.filter(ApiToken.revoked_at.is_(None), ApiToken.push_token.isnot(None))
    print('Staff phones that can get pushes:  ', live.filter(ApiToken.kind == 'staff').count())
    print('Student phones that can get pushes:', live.filter(ApiToken.kind == 'student').count())
    from utils.app_push import recent_log
    log = recent_log()
    if log:
        print('Last student pushes sent (newest last):')
        for e in log[-10:]:
            if 'receipts' in e:
                ans = ', '.join('%s x%s' % (k, v) for k, v in e['receipts'].items())
                print("  %s  Google's answer: %s" % (e.get('at'), ans))
                continue
            ans = ', '.join('%s x%s' % (k, v) for k, v in (e.get('answers') or {}).items()) or 'no answer recorded'
            print('  %s  %s message(s) to %s phone(s)  Expo took them: %s' % (e.get('at'), e.get('messages'), e.get('phones'), ans))
        print("  (Expo 'ok' only means Expo took it; Google's answer decides delivery. InvalidCredentials = the"
              " Firebase key on expo.dev is wrong for the app; MismatchSenderId = a key from another Firebase"
              " project; DeviceNotRegistered = app removed or signed out)")
    else:
        print('Last student pushes sent: none yet. Post a notice for Students, wait a minute, run this again.')
    if a.staff:
        u = User.query.filter_by(username=a.staff).first()
        if u is None:
            print('No staff account', a.staff); return
        rows = live.filter(ApiToken.kind == 'staff', ApiToken.user_id == u.id).all()
        channel = 'default'
    elif a.student:
        st = Student.query.filter_by(student_id=a.student).first()
        if st is None:
            print('No student with ID', a.student); return
        rows = live.filter(ApiToken.kind == 'student', ApiToken.student_id == st.id).all()
        channel = 'school'
    else:
        print('Add --staff USERNAME or --student ADM_NO to send a test.'); return
    toks = [r.push_token for r in rows if valid_token(r.push_token)]
    if not toks:
        print('That account has no phone registered for pushes. Open the app on the phone, allow '
              'notifications, wait a few seconds, then run this again.')
        return
    msgs = [{'to': t, 'title': 'Test from your school', 'body': 'Push notifications are working.',
             'channelId': channel, 'priority': 'high', 'data': {}} for t in toks]
    try:
        r = requests.post(EXPO_URL, data=json.dumps(msgs), timeout=20,
                          headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
    except Exception as e:
        print('Could not reach Expo from this server:', e.__class__.__name__); return
    print('Expo answered HTTP', r.status_code)
    try:
        data = r.json()
    except ValueError:
        print(r.text[:300]); return
    ids = {}
    for t, tk in zip(toks, data.get('data') or []):
        if tk.get('status') == 'ok':
            print(' ', short(t), 'Expo took it; asking Google…')
            ids[tk.get('id')] = t
        else:
            print(' ', short(t), 'error:', (tk.get('details') or {}).get('error') or '', '-', tk.get('message', '')[:200])
    if data.get('errors'):
        print('Errors:', json.dumps(data['errors'])[:400])
    if ids:
        import time
        from utils.app_push import get_receipts, EXPLAIN
        got = {}
        for _ in range(6):
            time.sleep(3)
            try:
                got = get_receipts(list(ids))
            except Exception as e:
                print('Could not read receipts:', e.__class__.__name__); return
            if len(got) == len(ids):
                break
        for tid, t in ids.items():
            rc = got.get(tid)
            if rc is None:
                print(' ', short(t), "Google's answer isn't back yet — run again in a minute.")
            else:
                code = 'ok' if rc.get('status') == 'ok' else ((rc.get('details') or {}).get('error') or 'error')
                print(' ', short(t), code + ':', EXPLAIN.get(code, rc.get('message') or ''))


if __name__ == '__main__':
    main()
