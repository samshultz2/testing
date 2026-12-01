"""Student portal + Mock JAMB sitting, built for a whole class on one school
router and slow phones — without loosening security:

* the student pages load a small icon subset, kept in sync with the templates;
* saves after the server-side time limit (+ grace) are refused;
* signed-in students each get their own request budget instead of the whole
  class sharing one IP's;
* a class's typos can't lock out the school IP, while one Student ID is still
  limited to 10 wrong passwords, and a correct login doesn't reset the IP's
  failure count.
"""
import datetime
import os
import re
import sys
import uuid

from tests.test_mock_jamb_sitting_save import _setup, _portal_login

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def test_icon_subset_covers_every_icon_on_student_pages():
    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    import build_portal_icons as b
    r = b.build(write=False)
    css = open(os.path.join(ROOT, 'static/vendor/fontawesome/portal/fa-portal.css'), encoding='utf-8').read()
    missing = [n for n in r['icons'] if n not in r['missing'] and '.%s:before' % n not in css]
    assert not missing, ('Icons used on student pages but not in the subset — run '
                         'python scripts/build_portal_icons.py: %s' % ', '.join(missing))
    for f in ('fa-solid.woff2', 'fa-regular.woff2', 'versions.json'):
        assert os.path.exists(os.path.join(ROOT, 'static/vendor/fontawesome/portal', f))
    assert 'cbt/portal_base.html' in r['templates'] and 'mock_jamb/portal_sit.html' in r['templates']


def test_student_pages_use_the_small_icon_set(app):
    c = app.test_client()
    html = c.get('/exam/login').get_data(as_text=True)
    assert 'fontawesome/portal/fa-portal.css' in html and 'fontawesome/css/all.min.css' not in html
    m = re.search(r'rel="preload" href="([^"]+fa-solid\.woff2[^"]*)"', html)
    assert m, 'icon font is preloaded'
    css = c.get('/static/vendor/fontawesome/portal/fa-portal.css').get_data(as_text=True)
    assert m.group(1).split('fa-solid.woff2', 1)[1] in css       # same ?v= as the CSS: one download


def _attempt(app, exid, student_id):
    from models import MockJAMBAttempt, Student
    st = Student.query.filter_by(student_id=student_id).one()
    return MockJAMBAttempt.query.filter_by(mock_exam_id=exid, student_id=st.id).one()


def test_saves_refused_after_the_time_limit(app):
    from models import db, MockJAMBAnswer
    qid, exid, student_id = _setup(app, 'Timeup ' + uuid.uuid4().hex[:5])
    c = app.test_client()
    _portal_login(c, student_id)
    page = c.get('/exam/mock-jamb/%d' % exid).get_data(as_text=True)
    tok = re.search(r'csrf-token" content="([^"]+)"', page).group(1)
    r = c.post('/exam/mock-jamb/%d/save-batch' % exid, data={'_csrf_token': tok, 'answers': '%d:B' % qid})
    assert r.get_json() == {'ok': True, 'saved': 1}
    with app.app_context():
        att = _attempt(app, exid, student_id)
        # 90-minute paper started 92 minutes ago: still inside the 2-minute grace
        att.started_at = datetime.datetime.now() - datetime.timedelta(minutes=91, seconds=30)
        db.session.commit()
    r = c.post('/exam/mock-jamb/%d/save-batch' % exid, data={'_csrf_token': tok, 'answers': '%d:C' % qid})
    assert r.status_code == 200
    with app.app_context():
        att = _attempt(app, exid, student_id)
        att.started_at = datetime.datetime.now() - datetime.timedelta(minutes=93)
        db.session.commit()
        aid = att.id
    for url, data in (('save-batch', {'answers': '%d:A' % qid}), ('save', {'question_id': qid, 'option': 'A'})):
        r = c.post('/exam/mock-jamb/%d/%s' % (exid, url), data=dict(data, _csrf_token=tok))
        assert r.status_code == 409 and r.get_json()['error'] == 'time-up', url
    with app.app_context():
        assert MockJAMBAnswer.query.filter_by(attempt_id=aid, question_id=qid).one().selected_option == 'C'
    # the submit itself still goes through (it grades what was saved in time)
    r = c.post('/exam/mock-jamb/%d/submit' % exid, data={'_csrf_token': tok})
    assert r.status_code in (302, 303)


def test_each_signed_in_student_has_their_own_request_budget(app):
    """All requests come from one IP (a school router). The per-minute cap applies
    per signed-in student, not to the whole class; anonymous traffic is still
    capped per IP."""
    from utils import security
    _q1, _e1, s1 = _setup(app, 'Budget A ' + uuid.uuid4().hex[:5])
    _q2, _e2, s2 = _setup(app, 'Budget B ' + uuid.uuid4().hex[:5])
    a, b = app.test_client(), app.test_client()
    _portal_login(a, s1)
    _portal_login(b, s2)
    old = (app.config.get('TESTING'), app.config.get('GLOBAL_RATE_PER_MIN'))
    security._global_hits.clear()
    app.config.update(TESTING=False, GLOBAL_RATE_PER_MIN=6)
    try:
        codes = [cl.get('/exam/mock-jamb/').status_code for _ in range(6) for cl in (a, b)]
        assert 429 not in codes                       # 12 requests from one IP, 6 per student
        assert a.get('/exam/mock-jamb/').status_code == 429      # the 7th for one student
        anon = app.test_client()
        anon_codes = [anon.get('/exam/login').status_code for _ in range(7)]
        assert anon_codes[-1] == 429                  # signed-out traffic: per IP
    finally:
        app.config.update(TESTING=old[0], GLOBAL_RATE_PER_MIN=old[1])
        security._global_hits.clear()


def test_class_typos_dont_lock_out_the_school_ip(app):
    from models import db, Student
    from utils.security import login_limiter
    tag = uuid.uuid4().hex[:5]
    with app.app_context():
        ids = []
        for i in range(4):
            st = Student(first_name='T', surname='Typo', student_id='TY%s%d' % (tag, i), gender='Male', is_active=True)
            st.set_portal_password('right-pin')
            db.session.add(st)
            ids.append(st.student_id)
        db.session.commit()
    c = app.test_client()

    def login(sid, pw):
        lp = c.get('/exam/login').get_data(as_text=True)
        tok = re.search(r'name="_csrf_token"[^>]*value="([0-9a-f]+)"', lp).group(1)
        return c.post('/exam/login', data={'student_id': sid, 'password': pw, '_csrf_token': tok})

    try:
        # 24 typos from one IP spread over 3 students (8 each: under the per-ID limit)
        for sid in ids[:3]:
            for _ in range(8):
                assert 'Invalid student ID or password' in login(sid, 'wrong').get_data(as_text=True)
        r = login(ids[3], 'right-pin')                  # was blocked at 15 per IP before
        assert r.status_code in (302, 303) and '/exam/login' not in r.headers['Location']
        c.get('/exam/logout')
        # one Student ID is still limited to 10 wrong passwords
        for _ in range(2):
            login(ids[0], 'wrong')
        r = login(ids[0], 'right-pin')
        assert 'Too many attempts' in r.get_data(as_text=True)
        # a correct login no longer wipes the IP's failure count
        with app.test_request_context():
            assert login_limiter.is_rate_limited('cbt_login:127.0.0.1', max_attempts=20, window_minutes=15)
    finally:
        with app.test_request_context():
            login_limiter.clear_attempts('cbt_login:127.0.0.1')
            for sid in ids:
                login_limiter.clear_attempts('cbt_login_acct:%s' % sid.lower())


def test_time_limit_uses_the_same_clock_as_the_start_time(app, monkeypatch):
    """started_at is written with the server clock; the school-timezone clock can
    be hours ahead of a UTC server (Lagos is +1). A 2-hour paper must not end
    early because of that."""
    from models import db, MockJAMBAttempt
    from utils import timeutil
    from utils.mock_jamb_sitting import attempt_expired, auto_submit_expired
    _qid, exid, student_id = _setup(app, 'Clock ' + uuid.uuid4().hex[:5])
    monkeypatch.setattr(timeutil, 'now', lambda: datetime.datetime.now() + datetime.timedelta(hours=14))
    with app.app_context():
        from models import Student, MockJAMBExam
        st = Student.query.filter_by(student_id=student_id).one()
        att = MockJAMBAttempt(mock_exam_id=exid, student_id=st.id, duration_minutes=120,
                              started_at=datetime.datetime.now() - datetime.timedelta(minutes=65))
        db.session.add(att); db.session.commit()
        assert attempt_expired(att) is False
        assert auto_submit_expired(exam=db.session.get(MockJAMBExam, exid)) == 0
        att.started_at = datetime.datetime.now() - datetime.timedelta(minutes=123)
        db.session.commit()
        assert attempt_expired(att) is True


def test_link_prefetch_only_covers_read_only_pages(app):
    """Pages start loading when a student touches a link — but never sign-out,
    starting a test or opening a mock (opening a mock starts its timer)."""
    import json
    _q, exid, student_id = _setup(app, 'Prefetch ' + uuid.uuid4().hex[:5])
    c = app.test_client()
    _portal_login(c, student_id)
    html = c.get('/exam/').get_data(as_text=True)
    m = re.search(r'<script type="speculationrules" nonce="[^"]+">(.*?)</script>', html, re.S)
    assert m, 'rules present, with the page nonce (CSP)'
    pats = [w['href_matches'] for w in json.loads(m.group(1))['prefetch'][0]['where']['or']]

    def matches(path):
        for p in pats:
            rx = '^' + re.sub(r':\w+\(([^)]*)\)', r'(\1)', p) + '$'
            if re.match(rx, path):
                return True
        return False

    for ok in ('/exam/', '/exam/mock-jamb/study', '/exam/mock-jamb/study/12', '/exam/mock-jamb/study/cards',
               '/exam/mock-jamb/7/done', '/exam/3/result'):
        assert matches(ok), ok
    for never in ('/exam/logout', '/exam/mock-jamb/7', '/exam/3/start', '/exam/3/take',
                  '/exam/mock-jamb/study/12/go', '/exam/mock-jamb/study/paper/start'):
        assert not matches(never), never
    assert 'speculationrules' not in app.test_client().get('/exam/login').get_data(as_text=True)


def test_prefetched_page_is_not_logged_as_a_visit(app):
    from models import StudentPresence, Student
    _q, exid, student_id = _setup(app, 'Presence ' + uuid.uuid4().hex[:5])
    c = app.test_client()
    _portal_login(c, student_id)
    c.get('/exam/mock-jamb/study')
    with app.app_context():
        sid = Student.query.filter_by(student_id=student_id).one().id
        before = StudentPresence.query.filter_by(student_id=sid).one().activity
    r = c.get('/exam/mock-jamb/study/progress', headers={'Sec-Purpose': 'prefetch'})
    assert r.status_code == 200
    with app.app_context():
        assert StudentPresence.query.filter_by(student_id=sid).one().activity == before


def test_class_test_page_and_fingerprint_are_light(app):
    base = open(os.path.join(ROOT, 'templates/cbt/portal_base.html'), encoding='utf-8').read()
    assert "sessionStorage.getItem(FP_KEY)===FP_ID" in base           # once per sign-in
    take = open(os.path.join(ROOT, 'templates/cbt/portal_take.html'), encoding='utf-8').read()
    assert 'fontawesome/portal/fa-portal.css' in take and 'fontawesome/css/all.min.css' not in take
    # the paper is captured before inputs are locked (locked inputs aren't posted)
    i = take.index('function doSubmit(){')
    body = take[i:take.index('}', take.index('sendPaper(body);', i))]
    assert body.index('paperBody()') < body.index('lockInputs()')
    assert 'form.submit()' not in take                                 # never a bare navigation
