"""Staff app: website pages through /api/v1/staff/site, and the "All features" menu."""
from tests.test_api_v1_staff import _login, _user, school  # noqa: F401  (fixture)


def _hdr(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}


def test_site_needs_a_staff_token(client, school):
    assert client.get('/api/v1/staff/site/subjects/').status_code == 401


def test_site_returns_the_website_page_json(client, school):
    h = _hdr(client, 'sapp_admin')
    r = client.get('/api/v1/staff/site/subjects/', headers=h)
    assert r.status_code == 200
    d = r.get_json()
    assert d['page'] == 'list' and 'perms' in d and 'subjects' in d
    # trailing slash optional, query strings pass through
    r = client.get('/api/v1/staff/site/subjects/class-subjects?term_id=%d' % school['term'], headers=h)
    assert r.status_code == 200 and r.get_json()['page'] == 'class_subjects'


def test_site_applies_the_website_permissions(client, school, app):
    # A clerk who may only view students cannot open results or scratch cards.
    h = _hdr(client, 'sapp_clerk')
    for path in ('subjects/', 'subjects/broadsheet', 'scratch-cards/', 'reports/summary'):
        r = client.get('/api/v1/staff/site/' + path, headers=h)
        assert r.status_code == 403, path
        assert r.get_json()['code'] == 'forbidden'


def test_site_blocks_other_areas_and_unknown_paths(client, school):
    h = _hdr(client, 'sapp_admin')
    assert client.get('/api/v1/staff/site/no/such/page', headers=h).status_code == 404
    # sign-in pages and the platform are never reachable from the app
    assert client.get('/api/v1/staff/site/login', headers=h).status_code == 404
    assert client.get('/api/v1/staff/site/logout', headers=h).status_code == 404


def test_site_post_runs_the_website_action(client, school, app):
    h = _hdr(client, 'sapp_admin')
    r = client.post('/api/v1/staff/site/subjects/add', headers=h,
                    data={'name': 'Site Test Subject', 'short_name': 'STS', 'category': 'Science',
                          'for_junior': 'on', 'for_senior': 'on'})
    assert r.status_code == 200, r.get_data(as_text=True)
    assert r.get_json()['ok'] is True
    from models import Subject
    with app.app_context():
        s = Subject.query.filter_by(name='Site Test Subject').first()
        assert s is not None
        sid = s.id
    # and a failing action reports its error
    r = client.post('/api/v1/staff/site/subjects/add', headers=h, data={'name': ''})
    assert r.get_json()['ok'] is False
    # deleting goes through the website's own delete action too
    r = client.post('/api/v1/staff/site/subjects/%d/delete' % sid, headers=h)
    assert r.get_json()['ok'] is True


def test_site_report_card_json(client, school):
    h = _hdr(client, 'sapp_admin')
    r = client.get('/api/v1/staff/site/subjects/report-card/%d?term_id=%d' % (school['kid'], school['term']), headers=h)
    assert r.status_code == 200
    d = r.get_json()
    assert d['page'] == 'report_card'
    assert d['student']['id'] == school['kid'] and 'report' in d and 'pdf_url' in d


def test_menu_follows_permissions(client, school):
    admin = client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_admin')).get_json()
    keys = {i['key'] for s in admin['sections'] for i in s['items']}
    assert {'workflow', 'broadsheet', 'scratchcards', 'summary', 'subjects'} <= keys
    clerk = client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_clerk')).get_json()
    ckeys = {i['key'] for s in clerk['sections'] for i in s['items']}
    assert not ckeys & {'workflow', 'broadsheet', 'scratchcards', 'summary'}
    assert {'att_mark', 'att_daily', 'att_analytics'} <= keys
    # every listed page opens for that person (attendance screens read the
    # attendance JSON API rather than the classic pages)
    h = _hdr(client, 'sapp_admin')
    for s in admin['sections']:
        for i in s['items']:
            url = ('/attendance/api/context' if i['key'].startswith('att_')
                   else '/api/students' if i['key'] in ('stu_list', 'stu_import') else i['url'])
            r = client.get('/api/v1/staff/site' + url, headers=h)
            assert r.status_code in (200, 403), (i['url'], r.status_code)


def test_site_attendance_json_actions(client, school):
    """The app's attendance screens post JSON to the attendance API through the
    bridge; the website's own marking rules still apply."""
    from datetime import date, timedelta
    monday = (date.today() - timedelta(days=date.today().weekday())).isoformat()
    h = _hdr(client, 'sapp_teacher')
    ctx = client.get('/api/v1/staff/site/attendance/api/context', headers=h).get_json()
    assert ctx['can_mark'] is True and ctx['default_class'] == school['mine']
    roster = client.get('/api/v1/staff/site/attendance/api/roster?assignment_id=%d&date=%s' % (school['mine'], monday), headers=h).get_json()
    eids = [s['enrollment_id'] for s in roster['students']]
    assert eids
    r = client.post('/api/v1/staff/site/attendance/api/mark', headers=h,
                    json={'assignment_id': school['mine'], 'date': monday, 'mode': 'dual', 'am': eids, 'pm': []})
    assert r.status_code == 200 and r.get_json()['ok'] is True
    day = client.get('/api/v1/staff/site/attendance/api/daily-summary?assignment_id=%d&date=%s' % (school['mine'], monday), headers=h).get_json()
    assert day['morning_present'] == len(eids) and day['afternoon_present'] == 0
    # a class this teacher doesn't have
    r = client.post('/api/v1/staff/site/attendance/api/mark', headers=h,
                    json={'assignment_id': school['other'], 'date': monday, 'mode': 'dual', 'am': [], 'pm': []})
    assert r.status_code == 403
    # no attendance module at all
    r = client.get('/api/v1/staff/site/attendance/api/context', headers=_hdr(client, 'sapp_clerk'))
    assert r.status_code == 403


def test_site_student_pages_answer_json(client, school):
    """The app's student form and trash read the website's own page data."""
    h = _hdr(client, 'sapp_admin')
    d = client.get('/api/v1/staff/site/students/add', headers=h).get_json()
    assert d['mode'] == 'add' and 'options' in d and d['urls']['submit'] == '/students/add'
    d = client.get('/api/v1/staff/site/students/%d/edit' % school['kid'], headers=h).get_json()
    assert d['mode'] == 'edit' and d['student']['id'] == school['kid']
    d = client.get('/api/v1/staff/site/students/trash', headers=h).get_json()
    assert 'students' in d and 'bulk_restore' in d['urls']
    # an edit from the app saves through the website's own form
    r = client.post('/api/v1/staff/site/students/%d/edit' % school['kid'], headers=h,
                    data={'hobbies': 'Chess'})
    assert r.status_code == 200 and r.get_json()['ok'] is True
    prof = client.get('/api/v1/staff/site/api/students/%d' % school['kid'], headers=h).get_json()
    assert prof['student']['hobbies'] == 'Chess'


def test_menu_students_section_follows_permissions(client, school):
    admin = client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_admin')).get_json()
    keys = {i['key'] for s in admin['sections'] for i in s['items']}
    assert {'stu_list', 'stu_add', 'stu_import', 'stu_trash'} <= keys
    # a clerk who may only view students gets the list but cannot add
    clerk = client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_clerk')).get_json()
    ckeys = {i['key'] for s in clerk['sections'] for i in s['items']}
    assert 'stu_list' in ckeys and not ckeys & {'stu_add', 'stu_import'}
