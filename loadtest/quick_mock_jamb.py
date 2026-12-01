"""Quick, dependency-light Mock JAMB check (no locust): up to 100 students from
loadtest/students.csv (seed with loadtest/seed_mock_jamb.py) sign in within ~10s
from ONE IP (like a class on the school Wi-Fi), open the mock, save answers in
batches and submit. Prints p50/p95/max per step and any errors.

    HOST=http://127.0.0.1:5000 python loadtest/quick_mock_jamb.py <exam_id> [save_rounds]

Staging / throwaway data only — it submits every listed student's paper.
"""
import csv, re, random, time, threading, statistics, sys, gzip
import requests
from collections import defaultdict
import os
B = os.environ.get('HOST', 'http://127.0.0.1:5000').rstrip('/')
EXAM = int(sys.argv[1]) if len(sys.argv) > 1 else 1
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 12
rows = list(csv.DictReader(open('/home/user/testing/loadtest/students.csv')))[:100]
lat = defaultdict(list); errs = defaultdict(list); sizes = {}
lock = threading.Lock()
def rec(name, t0, r=None, ok=True, why=''):
    with lock:
        lat[name].append(time.time() - t0)
        if not ok: errs[name].append(why)
def student(row, delay):
    time.sleep(delay)
    s = requests.Session(); s.headers['Accept-Encoding'] = 'gzip'
    try:
        t = time.time(); r = s.get(B + '/exam/login'); rec('GET login', t, ok=r.ok, why=r.status_code)
        tok = re.search(r'name="_csrf_token" value="([^"]+)"', r.text).group(1)
        t = time.time(); r = s.post(B + '/exam/login', data={'_csrf_token': tok, 'student_id': row['student_id'], 'password': row['password']})
        rec('POST login (+portal home)', t, ok=r.ok and '/exam/login' not in r.url, why=(r.status_code, r.url))
        t = time.time(); r = s.get(B + '/exam/mock-jamb/'); rec('GET mock list', t, ok=r.ok, why=r.status_code)
        t = time.time(); r = s.get(B + '/exam/mock-jamb/%d' % EXAM); rec('GET exam page', t, ok=r.ok and 'mjs-q' in r.text, why=(r.status_code, r.url))
        with lock: sizes.setdefault('exam page raw', len(r.content)); sizes.setdefault('exam page gzip', len(gzip.compress(r.content)))
        csrf = re.search(r'name="csrf-token" content="([^"]+)"', r.text).group(1)
        qids = re.findall(r'data-qid="(\d+)"', r.text); random.shuffle(qids)
        per = max(1, len(qids) // ROUNDS)
        for k in range(ROUNDS):
            chunk = qids[k * per:(k + 1) * per]
            ans = ','.join('%s:%s' % (q, random.choice('ABCD')) for q in chunk)
            time.sleep(random.uniform(0.3, 1.5))
            t = time.time(); r = s.post(B + '/exam/mock-jamb/%d/save-batch' % EXAM, data={'_csrf_token': csrf, 'answers': ans},
                                       headers={'X-Requested-With': 'fetch'})
            rec('POST save-batch', t, ok=r.ok and r.json().get('ok'), why=r.status_code)
        t = time.time(); r = s.post(B + '/exam/mock-jamb/%d/submit' % EXAM, data={'_csrf_token': csrf}); rec('POST submit (+result page)', t, ok=r.ok, why=(r.status_code, r.url))
    except Exception as e:
        rec('exception', time.time(), ok=False, why=repr(e)[:120])
T0 = time.time()
th = [threading.Thread(target=student, args=(row, random.uniform(0, 10))) for row in rows]
[x.start() for x in th]; [x.join() for x in th]
print('100 students, total %.1fs' % (time.time() - T0))
print('%-28s %6s %7s %7s %7s %5s' % ('step', 'n', 'p50', 'p95', 'max', 'err'))
for k, v in lat.items():
    v = sorted(v)
    print('%-28s %6d %6.0fms %6.0fms %6.0fms %5d' % (k, len(v), 1000 * statistics.median(v), 1000 * v[int(len(v) * .95) - 1], 1000 * v[-1], len(errs[k])))
for k, e in errs.items():
    if e: print('ERR', k, e[:3])
print(sizes)
