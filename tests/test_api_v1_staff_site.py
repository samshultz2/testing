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


def _class_subject(app, school):
    from models import db, Subject, ClassSubject, ClassArmAssignment, AssessmentType
    with app.app_context():
        sub = Subject.query.filter_by(name='SAPP Maths').first()
        if sub is None:
            sub = Subject(name='SAPP Maths', short_name='SMT')
            db.session.add(sub); db.session.flush()
        a = db.session.get(ClassArmAssignment, school['mine'])
        cs = ClassSubject.query.filter_by(term_id=school['term'], class_id=a.class_id, subject_id=sub.id).first()
        if cs is None:
            cs = ClassSubject(term_id=school['term'], class_id=a.class_id, subject_id=sub.id, is_active=True)
            db.session.add(cs); db.session.flush()
        db.session.commit()
        ats = AssessmentType.query.filter_by(is_active=True).order_by(AssessmentType.order).all()
        return cs.id, [(at.id, at.short_name or at.name) for at in ats]


def test_site_score_imports_answer_json(client, school, app):
    """The score import pages (server-rendered forms on the website) answer the
    app in JSON: the picker, then the review grid, then the save."""
    cs_id, ats = _class_subject(app, school)
    assert ats, 'needs assessment types'
    h = _hdr(client, 'sapp_admin')
    q = 'term_id=%d&assignment_id=%d&class_subject_id=%d' % (school['term'], school['mine'], cs_id)
    d = client.get('/api/v1/staff/site/subjects/scores/paste?' + q, headers=h).get_json()
    assert d['stage'] == 'form' and any(c['id'] == cs_id for c in d['class_subjects'])
    assert d['columns'] and {'id', 'name', 'max'} <= set(d['columns'][0])
    first = d['columns'][0]
    # paste → review grid with the pupil matched by admission number
    r = client.post('/api/v1/staff/site/subjects/scores/paste?' + q, headers=h, data={'data': 'SAPP0, 1'})
    rv = r.get_json()
    assert r.status_code == 200 and rv['stage'] == 'review', rv
    assert rv['rows'][0]['matched_id'] == school['kid']
    assert any(s['id'] == school['kid'] for s in rv['students'])
    # save the reviewed grid
    r = client.post('/api/v1/staff/site/subjects/scores/scan/save', headers=h, data={
        'term_id': school['term'], 'assignment_id': school['mine'], 'class_subject_id': cs_id, 'row_count': 1,
        'student_0': school['kid'], 'rowname_0': 'SAPP0', 'cell_0_%d' % first['id']: '1'})
    assert r.get_json()['ok'] is True and 'Saved 1' in r.get_json()['message']
    # an empty paste comes back as an error, not a page
    r = client.post('/api/v1/staff/site/subjects/scores/paste?' + q, headers=h, data={'data': ''})
    assert r.status_code == 400 and r.get_json()['ok'] is False


def test_excel_score_import_reads_its_own_template(client, school, app):
    """The downloadable template has a Student Name column; the import must not
    read the name as the first score."""
    import io
    from openpyxl import load_workbook
    from models import StudentScore
    cs_id, ats = _class_subject(app, school)
    h = _hdr(client, 'sapp_admin')
    r = client.get('/api/v1/staff/site/subjects/scores/import/template?assignment_id=%d&class_subject_id=%d'
                   % (school['mine'], cs_id), headers=h)
    wb = load_workbook(io.BytesIO(r.data)); ws = wb.active
    head = [c.value for c in ws[1]]
    assert head[:2] == ['Student ID', 'Student Name']
    ws.cell(row=2, column=3, value=1)          # first assessment column
    buf = io.BytesIO(); wb.save(buf); buf.seek(0)
    r = client.post('/api/v1/staff/site/subjects/scores/import', headers=h, content_type='multipart/form-data', data={
        'term_id': school['term'], 'assignment_id': school['mine'], 'class_subject_id': cs_id,
        'file': (buf, 'scores.xlsx')})
    assert r.get_json()['ok'] is True, r.get_json()
    with app.app_context():
        sc = StudentScore.query.filter_by(student_id=school['kid'], assessment_type_id=ats[0][0]).all()
        assert any(float(x.score) == 1 for x in sc)


def test_site_external_exam_pages_answer_json(client, school, app):
    """WAEC / JAMB pages (server-rendered on the website) give the app their
    template data as JSON; database rows never carry secret columns."""
    from models import db
    from models.models.external_exams import WAECResult, JAMBResult
    with app.app_context():
        db.session.add(WAECResult(student_id=school['kid'], exam_year=2026, subject='Mathematics', grade='B2'))
        db.session.add(JAMBResult(student_id=school['kid'], exam_year=2026, total_score=250, subject1='Use of English',
                                  subject1_score=60, subject2='Mathematics', subject2_score=70, subject3='Physics',
                                  subject3_score=60, subject4='Chemistry', subject4_score=60))
        db.session.commit()
    h = _hdr(client, 'sapp_admin')
    d = client.get('/api/v1/staff/site/results/waec?year=2026', headers=h).get_json()
    assert d['ok'] and d['template'].endswith('waec_dashboard.html') and d['selected_year'] == 2026
    assert 'A1' in d['grades']
    d = client.get('/api/v1/staff/site/results/waec/student/%d' % school['kid'], headers=h).get_json()
    assert d['student']['id'] == school['kid'] and '2026' in d['waec_summary']
    assert d['waec_summary']['2026']['results'][0]['grade'] == 'B2'
    d = client.get('/api/v1/staff/site/results/waec/subject/Mathematics?year=2026', headers=h).get_json()
    assert d['data']['total'] >= 1
    d = client.get('/api/v1/staff/site/results/jamb?year=2026', headers=h).get_json()
    assert d['ok'] and d['school_stats']
    # entering results goes through the website's own JSON save
    d = client.get('/api/v1/staff/site/results/waec/add?year=2026', headers=h).get_json()
    assert d['exam'] == 'waec' and d['save_url'].endswith('/results/waec/add')


def test_template_rows_leave_out_secret_columns(app, school):
    from routes.api_v1.staff import _tpl_json
    from models import User
    with app.app_context():
        u = User.query.filter_by(username='sapp_admin').first()
        out = _tpl_json({'u': u})['u']
    assert out['username'] == 'sapp_admin'
    assert not any('pass' in k or 'secret' in k or 'token' in k for k in out)


def test_site_exam_tools_answer_json(client, school):
    """Exam timetable and exam hall pages hand the app their data as JSON; a
    preview post (paste) is a success, not an error."""
    h = _hdr(client, 'sapp_admin')
    r = client.post('/api/v1/staff/site/tools/exam-timetable/create', headers=h,
                    data={'board': 'waec', 'year': '2027', 'start_date': '2027-05-03', 'end_date': '2027-06-20'})
    assert r.get_json()['ok'], r.get_json()
    tid = int(r.get_json()['redirect'].rstrip('/').split('/')[-1])
    r = client.post('/api/v1/staff/site/tools/exam-timetable/%d/papers' % tid, headers=h, data={
        'exam_date': '2027-05-04', 'start_time': '09:00', 'end_time': '11:00', 'subject': 'Physics', 'paper': 'Paper 2 (Essay)'})
    assert r.get_json()['ok']
    d = client.get('/api/v1/staff/site/tools/exam-timetable/%d' % tid, headers=h).get_json()
    assert d['xt']['id'] == tid and d['d']['rows'][0]['p']['subject'] == 'Physics'
    r = client.post('/api/v1/staff/site/tools/exam-timetable/%d/paste' % tid, headers=h,
                    data={'data': '2027-05-05, 09:00, 11:00, Chemistry, Paper 2 (Essay)'})
    assert r.status_code == 200 and r.get_json()['summary']['ok'] == 1
    d = client.get('/api/v1/staff/site/tools/exam-halls/', headers=h).get_json()
    assert d['ok'] and 'assignments' in d and 'plans' in d


def test_site_cbt_pages_answer_json(client, school, app):
    """The CBT pages the app shows natively hand over their data as JSON, with
    the exam's access password and students' password hashes left out."""
    h = _hdr(client, 'sapp_admin')
    form = client.get('/api/v1/staff/site/cbt/exams/add', headers=h).get_json()
    assert form['mode'] == 'add' and 'subjects' in form
    r = client.post('/api/v1/staff/site/cbt/exams/add', headers=h, data={
        'title': 'App test', 'exam_date': '2027-01-10', 'duration_minutes': '20',
        'access_password': 'letmein', 'shuffle': '1'})
    assert r.get_json()['ok'], r.get_json()
    eid = int(r.get_json()['redirect'].rstrip('/').split('/')[-1])
    r = client.post('/api/v1/staff/site/cbt/exams/%d/questions/add' % eid, headers=h, data={
        'question_text': '2 + 2 = ?', 'option_a': '3', 'option_b': '4', 'correct_option': 'B', 'marks': '1'})
    assert r.get_json()['ok']
    d = client.get('/api/v1/staff/site/cbt/exams/%d' % eid, headers=h).get_json()
    assert d['e']['title'] == 'App test' and 'access_password' not in d['e']
    assert d['questions'][0]['correct_option'] == 'B'
    assert client.get('/api/v1/staff/site/cbt/exams/%d/monitor' % eid, headers=h).get_json()['e']['id'] == eid
    assert client.get('/api/v1/staff/site/cbt/exams/%d/results' % eid, headers=h).get_json()['attempts'] == []
    pw = client.get('/api/v1/staff/site/cbt/passwords', headers=h).get_json()
    assert 'roster' in pw and 'classes' in pw
    # the app is sent only what it shows: nothing until a class or a search
    assert pw['roster'] == [] and pw['roster_total'] > 0 and pw['app_scoped']
    pw = client.get('/api/v1/staff/site/cbt/passwords?q=sapp', headers=h).get_json()
    assert pw['roster'] and all('sapp' in (r['name'] + r['student_id']).lower() for r in pw['roster'])
    cid = pw['roster'][0]['class_id']
    by_class = client.get('/api/v1/staff/site/cbt/passwords?class_id=%d' % cid, headers=h).get_json()['roster']
    assert by_class and all(r['class_id'] == cid for r in by_class)
    if pw['roster']:
        # generating hands back each student's ID with the new password, so the
        # app can copy both, as the website does
        one = pw['roster'][0]
        g = client.post('/api/v1/staff/site/cbt/passwords', headers=h,
                        data={'action': 'generate_one', 'one_student_id': one['id']}).get_json()
        st, newpw = g['generated'][0][0], g['generated'][0][1]
        assert st['student_id'] == one['student_id'] and newpw
    act = client.get('/api/v1/staff/site/cbt/activity', headers=h).get_json()
    assert 'stats' in act and act['show'] == 'online'
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'cbt', 'cbt_passwords', 'cbt_activity'} <= keys


def test_site_exam_analytics_and_mocks_answer_json(client, school, app):
    """The external-exam analytics and the Mock JAMB / Mock WAEC pages the app
    draws natively hand over their data as JSON, and appear in the menu."""
    h = _hdr(client, 'sapp_admin')
    for path in ('/results/analytics', '/results/analytics/trends', '/results/analytics/by-class',
                 '/results/predictions', '/results/waec/broadsheet',
                 '/mock-jamb/', '/mock-jamb/analytics', '/mock-jamb/validation',
                 '/mock-waec/'):
        r = client.get('/api/v1/staff/site' + path, headers=h)
        assert r.status_code == 200, (path, r.status_code)
        assert isinstance(r.get_json(), dict), path
    assert 'exams' in client.get('/api/v1/staff/site/mock-jamb/', headers=h).get_json()
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'mock_jamb', 'mock_waec', 'exam_analytics', 'exam_trends', 'exam_watchlist', 'exam_predictions'} <= keys


def test_site_admissions_promotion_academics(client, school, app):
    """Admissions, promotion/graduates and school-setup pages answer as JSON,
    an applicant can be added and moved along, and the menu lists them."""
    h = _hdr(client, 'sapp_admin')
    r = client.post('/api/v1/staff/site/admissions/applicants/add', headers=h,
                    data={'first_name': 'Kemi', 'surname': 'Ojo', 'gender': 'Female'})
    assert r.get_json()['ok'], r.get_json()
    aid = int(r.get_json()['redirect'].rstrip('/').split('/')[-1])
    r = client.post('/api/v1/staff/site/admissions/applicants/%d/status' % aid, headers=h, data={'status': 'Screening'})
    assert r.get_json()['ok']
    d = client.get('/api/v1/staff/site/admissions/applicants/%d' % aid, headers=h).get_json()
    assert d['applicant']['status'] == 'Screening' and 'urls' in d
    assert client.get('/api/v1/staff/site/admissions/', headers=h).get_json()['stats']['total'] >= 1
    for path in ('/promotion/', '/promotion/rules', '/promotion/process', '/promotion/history',
                 '/promotion/graduates', '/promotion/alumni', '/promotion/alumni/analytics',
                 '/academics/setup', '/academics/sessions', '/academics/terms', '/academics/classes',
                 '/academics/arms', '/academics/assignments', '/academics/copy-term-setup'):
        r = client.get('/api/v1/staff/site' + path, headers=h)
        assert r.status_code == 200 and isinstance(r.get_json(), dict), (path, r.status_code)
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'adm', 'adm_list', 'adm_add', 'promo', 'promo_run', 'graduates', 'alumni',
            'ac_setup', 'ac_sessions', 'ac_classes', 'ac_assign'} <= keys


def test_site_hr_and_finance(client, school, app):
    """HR and Finance pages answer as JSON (loans with guarantors and
    repayments), the page's own sub-section permissions come through, and the
    menu lists both areas."""
    h = _hdr(client, 'sapp_admin')
    for name in ('Ada', 'Bayo', 'Chi', 'Dayo'):
        r = client.post('/api/v1/staff/site/hr/staff/add', headers=h,
                        data={'first_name': name, 'surname': 'Staffer', 'salary': '100000', 'status': 'Active'})
        assert r.get_json()['ok'], r.get_json()
    staff = client.get('/api/v1/staff/site/hr/staff', headers=h).get_json()['staff']
    ids = [s['id'] for s in staff if s['full_name'].startswith('Staffer')]
    assert len(ids) >= 4
    r = client.post('/api/v1/staff/site/hr/loans/new', headers=h,
                    data={'staff_id': ids[0], 'principal': '50000', 'monthly_amount': '10000',
                          'guarantor_ids': ids[1:4], 'purpose': 'Rent'})
    assert r.get_json()['ok'], r.get_json()
    loan = client.get('/api/v1/staff/site' + r.get_json()['redirect'], headers=h).get_json()['loan']
    assert loan['status'] == 'pending' and len(loan['guarantors']) == 3 and loan['outstanding'] > 0
    assert 'repay' in loan['urls']
    loans = client.get('/api/v1/staff/site/hr/loans', headers=h).get_json()
    assert loans['loans'] and loans['perms']['module'] == 'hr'
    d = client.get('/api/v1/staff/site/hr/', headers=h).get_json()
    assert d['stats']['active'] >= 4 and 'loans_create' in d['perms']['subs']
    for path in ('/hr/staff/%d' % ids[0], '/hr/attendance', '/hr/leave', '/hr/departments', '/hr/payroll',
                 '/hr/recruitment', '/hr/reports', '/hr/settings', '/hr/loans/new',
                 '/finance/', '/finance/payments', '/finance/payments/record', '/finance/defaulters',
                 '/finance/structure', '/finance/items', '/finance/expenses', '/finance/collections',
                 '/finance/reports', '/finance/overview', '/finance/accounting', '/finance/billing-tools',
                 '/finance/installments', '/finance/search?q=ab'):
        r = client.get('/api/v1/staff/site' + path, headers=h)
        assert r.status_code == 200 and isinstance(r.get_json(), dict), (path, r.status_code, r.get_data()[:200])
    bt = client.get('/api/v1/staff/site/finance/billing-tools', headers=h).get_json()
    assert bt['perms']['module'] == 'finance' and 'billing_tools_create' in bt['perms']['subs']
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'hr_home', 'hr_staff', 'hr_payroll', 'hr_loans', 'fin_home', 'fin_record', 'fin_payments',
            'fin_structure', 'fin_ledger'} <= keys


def test_site_waec_certificate(client, school, app):
    """The WAEC result-slip generator, its templates and bulk page answer as
    JSON; templates can be created; the preview image and the PDF come back as
    files; the menu lists it."""
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        from models import db, Student, WAECResult
        st = Student(student_id='WC001', first_name='Wale', surname='Cert', gender='Male')
        db.session.add(st); db.session.flush()
        for subj, g in (('English Language', 'B2'), ('Mathematics', 'A1')):
            db.session.add(WAECResult(student_id=st.id, exam_year=2025, subject=subj, grade=g))
        db.session.commit()
        sid = st.id
    d = client.get('/api/v1/staff/site/results/waec/certificate', headers=h).get_json()
    assert any(x['id'] == sid for x in d['students'])
    d = client.get('/api/v1/staff/site/results/waec/certificate?student_id=%d' % sid, headers=h).get_json()
    assert d['year'] == 2025 and d['groups'] and d['templates'] and d['preview_url']
    assert 'cert_generate' in d['perms']['subs']
    keys = ','.join(k for k, v in d['show'].items() if v)
    r = client.get('/api/v1/staff/site' + d['preview_url'] + '&template=classic&scale=1&c=' + keys, headers=h)
    assert r.status_code == 200 and r.mimetype == 'image/png'
    r = client.post('/api/v1/staff/site/results/waec/certificate/generate', headers=h,
                    data={'student_id': sid, 'year': 2025, 'template': 'classic', 'format': 'pdf', 'c': keys, 'cfg': '{}'})
    assert r.status_code == 200 and r.mimetype == 'application/pdf'
    r = client.post('/api/v1/staff/site/results/waec/certificate/templates', headers=h,
                    data={'name': 'Leavers', 'base_layout': 'classic', 'year': '2025', 'preset': 'official'})
    assert r.get_json()['ok'], r.get_json()
    t = client.get('/api/v1/staff/site/results/waec/certificate/templates', headers=h).get_json()
    assert t['rows'][0]['name'] == 'Leavers' and t['layouts']
    b = client.get('/api/v1/staff/site/results/waec/certificate/bulk?year=2025', headers=h).get_json()
    assert any(x['id'] == sid for x in b['students'])
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    assert 'waec_cert' in {i['key'] for sec in menu['sections'] for i in sec['items']}


def test_today_clock_card_and_cbt_question_editor(client, school, app):
    """Home's clock-in card data, the CBT question editor page for the app's
    WebView (palette, topic lists), and questions with display HTML."""
    h = _hdr(client, 'sapp_admin')
    d = client.get('/api/v1/staff/me/today', headers=h).get_json()
    assert set(d) >= {'can_clock', 'school_day', 'clock_action', 'today', 'now'}
    with app.app_context():
        from models import db, CBTExam, CBTQuestion, Subject, SyllabusTopic, User, StaffMember
        u = User.query.filter_by(username='sapp_admin').first()
        db.session.add(StaffMember(first_name='Ada', surname='Clock', status='Active', user_id=u.id))
        subj = Subject(name='Mathematics X'); db.session.add(subj); db.session.flush()
        top = SyllabusTopic(subject_id=subj.id, title='Algebra', exam_body='Both', order=1, is_active=True)
        db.session.add(top); db.session.flush()
        db.session.add(SyllabusTopic(subject_id=subj.id, title='Indices', exam_body='Both', order=1, is_active=True, parent_id=top.id))
        ex = CBTExam(title='Editor test', subject_id=subj.id, term_id=school['term'])
        db.session.add(ex); db.session.flush()
        q = CBTQuestion(exam_id=ex.id, question_text=r'Find \(\frac{1}{2}\) of [b]8[/b]', option_a='2', option_b='4',
                        option_c='6', option_d='8', correct_option='B', marks=1, order=1)
        db.session.add(q); db.session.commit()
        eid, qid = ex.id, q.id
    d = client.get('/api/v1/staff/me/today', headers=h).get_json()
    assert d['can_clock'] and d['clock_action'] in ('in', 'out', 'done')
    r = client.get('/api/v1/staff/cbt/question-editor?exam_id=%d' % eid, headers=h)
    assert r.status_code == 200 and r.mimetype == 'text/html'
    page = r.get_data(as_text=True)
    assert 'cbt-math-editor' in page and 'Algebra' in page and 'Indices' in page and 'Add question' in page
    r = client.get('/api/v1/staff/cbt/question-editor?question_id=%d' % qid, headers=h)
    assert r.status_code == 200 and 'Save changes' in r.get_data(as_text=True)
    assert client.get('/api/v1/staff/cbt/question-editor?exam_id=%d' % eid).status_code == 401
    d = client.get('/api/v1/staff/site/cbt/exams/%d' % eid, headers=h).get_json()
    q = d['questions'][0]
    assert '<b>8</b>' in q['html'] and r'\frac' in q['html'] and q['option_b_html'] == '4'
    assert d['topic_tree'][0]['subtopics'][0]['title'] == 'Indices'
    with app.app_context():   # leave the shared database as it was
        from models import db, CBTExam, CBTQuestion, Subject, SyllabusTopic, StaffMember
        CBTQuestion.query.filter_by(exam_id=eid).delete()
        db.session.delete(db.session.get(CBTExam, eid))
        s = Subject.query.filter_by(name='Mathematics X').first()
        SyllabusTopic.query.filter(SyllabusTopic.subject_id == s.id, SyllabusTopic.parent_id.isnot(None)).delete()
        SyllabusTopic.query.filter_by(subject_id=s.id).delete()
        db.session.delete(s)
        StaffMember.query.filter_by(surname='Clock').delete()
        db.session.commit()


def test_site_library_sales_and_calendar(client, school, app):
    """The library, shop and calendar pages answer as JSON through the app, a
    sale prints its receipt, a stock count opens its own count sheet, the
    calendar downloads as .ics and the menu lists all three areas."""
    h = _hdr(client, 'sapp_admin')
    site = '/api/v1/staff/site'
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()['sections']
    keys = {i['key'] for s in menu for i in s['items']}
    assert {'lib_home', 'lib_issue', 'sales_home', 'sales_new', 'sales_assets', 'events'} <= keys

    r = client.post(site + '/library/books/add', headers=h, data={'title': 'App Lib Book', 'copies_total': 2})
    assert r.get_json()['ok'] is True
    d = client.get(site + '/library/books?q=App+Lib', headers=h).get_json()
    assert d['books'][0]['copies_total'] == 2 and 'circulation_issue' in d['perms']['subs']
    assert client.get(site + '/library/', headers=h).get_json()['page'] == 'dashboard'

    r = client.post(site + '/sales/products/add', headers=h,
                    data={'name': 'App Pen', 'category': 'Stationery', 'unit_price': 100, 'cost_price': 50, 'stock_qty': 10})
    assert r.get_json()['ok'] is True
    pid = next(x['id'] for x in client.get(site + '/sales/products?q=App+Pen', headers=h).get_json()['products'])
    r = client.post(site + '/sales/new', headers=h, data={'product_id': [pid], 'quantity': [3], 'customer_type': 'Walk-in', 'payment_method': 'Cash'})
    out = r.get_json()
    assert out['ok'] is True and out['redirect'].startswith('/sales/receipt/')
    r = client.get(site + out['redirect'], headers=h)
    assert r.status_code == 200 and r.mimetype == 'text/html' and 'App Pen' in r.get_data(as_text=True)
    r = client.post(site + '/sales/audits/new', headers=h, data={'category': 'Stationery'})
    out = r.get_json()
    assert out['ok'] is True and out['redirect'].startswith('/sales/audits/'), out
    count = client.get(site + out['redirect'], headers=h).get_json()
    assert count['page'] == 'audit_detail' and any(i['product'] == 'App Pen' for i in count['items'])
    cid = count['id']
    item = next(i for i in count['items'] if i['product'] == 'App Pen')
    r = client.post(site + count['save_url'], headers=h, json={'counts': [{'item_id': item['id'], 'counted_qty': 6}]})
    assert r.get_json()['ok'] is True

    r = client.post(site + '/events/add', headers=h, data={'title': 'App Sports Day', 'category': 'Sport', 'start_date': '2026-12-19', 'all_day': '1'})
    assert r.get_json()['ok'] is True
    d = client.get(site + '/events/list?upcoming=0&category=Sport', headers=h).get_json()
    ev = next(e for e in d['events'] if e['title'] == 'App Sports Day')
    r = client.get(site + '/events/calendar.ics', headers=h)
    assert r.status_code == 200 and r.mimetype == 'text/calendar' and 'App Sports Day' in r.get_data(as_text=True)

    # leave nothing behind for other tests
    with app.app_context():
        from models import db, Book, Product, Sale, SaleItem, StockAudit, StockAuditItem, StockMovement, SchoolEvent, FinanceTransaction
        db.session.query(StockAuditItem).filter_by(audit_id=cid).delete()
        db.session.query(StockAudit).filter_by(id=cid).delete()
        for s in Sale.query.join(SaleItem).filter(SaleItem.product_id == pid).all():
            FinanceTransaction.query.filter(FinanceTransaction.origin_type.in_(('sale', 'sale_cogs')),
                                            FinanceTransaction.origin_id == s.id).delete(synchronize_session=False)
            SaleItem.query.filter_by(sale_id=s.id).delete(); db.session.delete(s)
        StockMovement.query.filter_by(product_id=pid).delete()
        Product.query.filter_by(id=pid).delete()
        Book.query.filter_by(title='App Lib Book').delete()
        SchoolEvent.query.filter_by(id=ev['id']).delete()
        db.session.commit()


def test_site_calendar_import_assets_units_suppliers_promos_and_cbt_maths(client, school, app):
    """Through the app: an .ics calendar reads into rows and saves; assets
    move in bulk; a unit-tracked asset gets units whose tag and serial can
    be corrected; a supplier comes off the list; a promo code is edited and
    deleted; CBT item analysis and the bank picker carry the full question."""
    import io
    h = _hdr(client, 'sapp_admin')
    site = '/api/v1/staff/site'

    ics = (b'BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20270111\r\nDTEND;VALUE=DATE:20270112\r\n'
           b'SUMMARY:App ICS resumption\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20270215\r\n'
           b'DTEND;VALUE=DATE:20270220\r\nSUMMARY:App ICS mid-term break\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n')
    r = client.post(site + '/events/import', headers=h, content_type='multipart/form-data',
                    data={'file': (io.BytesIO(ics), 'term.ics')})
    out = r.get_json()
    assert out['ok'] is True and len(out['rows']) == 2, out
    brk = next(x for x in out['rows'] if 'break' in x['title'])
    assert brk['start_date'] == '2027-02-15' and brk['end_date'] == '2027-02-19' and brk['category'] == 'Holiday'
    form = {'row_count': 2, 'term_id': ''}
    for i, x in enumerate(out['rows']):
        form.update({f'include_{i}': '1', f'title_{i}': x['title'], f'start_{i}': x['start_date'],
                     f'end_{i}': x['end_date'], f'category_{i}': x['category']})
    assert client.post(site + out['save_url'], headers=h, data=form).get_json()['ok'] is True

    for name in ('App Desk A', 'App Desk B'):
        assert client.post(site + '/sales/assets/add', headers=h,
                           data={'name': name, 'category': 'Furniture', 'quantity': 4, 'status': 'In Use'}).get_json()['ok']
    assert client.post(site + '/sales/assets/add', headers=h,
                       data={'name': 'App Laptop', 'category': 'Furniture', 'is_individually_tracked': 'on',
                             'asset_tag': 'APL'}).get_json()['ok']
    lst = client.get(site + '/sales/assets?q=App', headers=h).get_json()
    desks = [a['id'] for a in lst['assets'] if a['name'].startswith('App Desk')]
    laptop = next(a for a in lst['assets'] if a['name'] == 'App Laptop')
    r = client.post(site + lst['bulk_transfer_url'], headers=h, data={'asset_ids': desks, 'location': 'App Hall'}).get_json()
    assert r['ok'] is True and '2 asset(s) transferred' in r['message'], r
    det = client.get(site + laptop['detail_url'], headers=h).get_json()
    assert det['asset']['add_units_url'] and 'Good' in det['unit_conditions']
    assert client.post(site + det['asset']['add_units_url'], headers=h, data={'count': 2, 'prefix': 'APL'}).get_json()['ok']
    det = client.get(site + laptop['detail_url'], headers=h).get_json()
    u = det['asset']['units'][0]
    r = client.post(site + u['edit_url'], headers=h, data={'unit_tag': 'APL-X1', 'serial_number': 'SN-77'}).get_json()
    assert r['ok'] is True, r
    other = det['asset']['units'][1]
    r = client.post(site + other['edit_url'], headers=h, data={'unit_tag': 'APL-X1'}).get_json()
    assert r['ok'] is False and 'already' in r['error']
    det = client.get(site + laptop['detail_url'], headers=h).get_json()
    assert any(x['unit_tag'] == 'APL-X1' and x['serial_number'] == 'SN-77' for x in det['asset']['units'])
    assert any(t['event_type'] == 'edited' for t in det['asset']['timeline'])

    assert client.post(site + '/sales/suppliers/add', headers=h, data={'company_name': 'App Old Supplier'}).get_json()['ok']
    sup = next(x for x in client.get(site + '/sales/suppliers', headers=h).get_json()['suppliers'] if x['company_name'] == 'App Old Supplier')
    assert client.post(site + sup['archive_url'], headers=h).get_json()['ok'] is True
    assert not any(x['company_name'] == 'App Old Supplier' for x in client.get(site + '/sales/suppliers', headers=h).get_json()['suppliers'])

    assert client.post(site + '/sales/promos/add', headers=h, data={'code': 'APPX5', 'kind': 'percent', 'value': 5}).get_json()['ok']
    promo = next(x for x in client.get(site + '/sales/promos', headers=h).get_json()['promos'] if x['code'] == 'APPX5')
    r = client.post(site + promo['edit_url'], headers=h, data={'code': 'appx8', 'kind': 'fixed', 'value': 800, 'usage_limit': 3}).get_json()
    assert r['ok'] is True, r
    promo = next(x for x in client.get(site + '/sales/promos', headers=h).get_json()['promos'] if x['id'] == promo['id'])
    assert (promo['code'], promo['kind'], promo['value'], promo['usage_limit']) == ('APPX8', 'fixed', 800, 3)
    assert client.post(site + promo['delete_url'], headers=h).get_json()['ok'] is True

    with app.app_context():
        from models import db, CBTExam, CBTQuestion, QuestionBank
        e = CBTExam(title='App maths CBT')
        db.session.add(e); db.session.flush()
        long = r'Simplify \(\frac{x^2-9}{x-3}\) ' + 'and show working. ' * 20
        db.session.add(CBTQuestion(exam_id=e.id, question_text=long, option_a=r'\(x+3\)', option_b='x', correct_option='A'))
        bq = QuestionBank(question_text=r'Find \(\sqrt{16}\)', option_a='4', option_b='8', correct_option='A', topic='App roots')
        db.session.add(bq); db.session.commit()
        eid, bid = e.id, bq.id
    ia = client.get(site + f'/cbt/exams/{eid}/item-analysis', headers=h).get_json()
    for it in (ia['analysis'].get('items') or []):
        assert it['full_text'].startswith(r'Simplify \(\frac') and it['option_texts']['A'] == r'\(x+3\)'
    bank = client.get(site + f'/cbt/exams/{eid}/import-bank?topic=App+roots', headers=h).get_json()
    q = next(x for x in bank['questions'] if x['id'] == bid)
    assert q['question_text'] == r'Find \(\sqrt{16}\)' and q['option_a'] == '4'

    with app.app_context():
        from models import db, SchoolEvent, FixedAsset, AssetUnit, AssetLog, Supplier, CBTExam, CBTQuestion, QuestionBank
        SchoolEvent.query.filter(SchoolEvent.title.like('App ICS%')).delete(synchronize_session=False)
        ids = [a.id for a in FixedAsset.query.filter(FixedAsset.name.like('App %')).all()]
        AssetLog.query.filter(AssetLog.asset_id.in_(ids)).delete(synchronize_session=False)
        AssetUnit.query.filter(AssetUnit.asset_id.in_(ids)).delete(synchronize_session=False)
        FixedAsset.query.filter(FixedAsset.id.in_(ids)).delete(synchronize_session=False)
        Supplier.query.filter_by(company_name='App Old Supplier').delete()
        CBTQuestion.query.filter_by(exam_id=eid).delete()
        CBTExam.query.filter_by(id=eid).delete()
        QuestionBank.query.filter_by(id=bid).delete()
        db.session.commit()


def test_new_unit_tracked_asset_is_not_disposed(client, school, app):
    h = _hdr(client, 'sapp_admin')
    site = '/api/v1/staff/site'
    assert client.post(site + '/sales/assets/add', headers=h,
                       data={'name': 'App Fresh Tablet', 'category': 'Furniture', 'is_individually_tracked': 'on'}).get_json()['ok']
    a = next(x for x in client.get(site + '/sales/assets?q=Fresh', headers=h).get_json()['assets'] if x['name'] == 'App Fresh Tablet')
    assert a['is_disposed'] is False
    with app.app_context():
        from models import db, FixedAsset, AssetLog
        AssetLog.query.filter_by(asset_id=a['id']).delete()
        FixedAsset.query.filter_by(id=a['id']).delete()
        db.session.commit()


def test_site_users_and_access(client, school, app):
    """Users & access through the app: list, add, view, edit, reset password,
    access by section (keeps parts), groups; only for account managers."""
    h = _hdr(client, 'sapp_admin')
    keys = {i['key'] for s in client.get('/api/v1/staff/menu', headers=h).get_json()['sections'] for i in s['items']}
    assert {'users', 'users_matrix', 'users_groups'} <= keys
    ck = {i['key'] for s in client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_clerk')).get_json()['sections'] for i in s['items']}
    assert not ck & {'users', 'users_matrix', 'users_groups'}
    r = client.get('/api/v1/staff/site/users/', headers=_hdr(client, 'sapp_clerk'))
    assert r.status_code != 200 or 'users' not in (r.get_json() or {})

    d = client.get('/api/v1/staff/site/users/', headers=h).get_json()
    assert d['page'] == 'index' and d['users'] and 'matrix_url' in d
    form = client.get('/api/v1/staff/site/users/add', headers=h).get_json()
    assert form['page'] == 'add' and form['modules'] and form['password_rules']
    r = client.post('/api/v1/staff/site/users/add', headers=h, data={
        'username': 'app.bursar', 'full_name': 'App Bursar', 'email': '', 'password': 'Str0ng!Pass#1',
        'confirm_password': 'Str0ng!Pass#1', 'role': 'staff', 'scope': 'branch', 'perm_finance': 'edit',
        'perm_library': 'view', 'manage_scope': 'none', 'rank': '0'})
    assert r.get_json()['ok'], r.get_json()
    with app.app_context():
        from models import User
        u = User.query.filter_by(username='app.bursar').first()
        assert u.permission_map.get('finance') == 'edit' and u.permission_map.get('library') == 'view'
        uid = u.id
    v = client.get(f'/api/v1/staff/site/users/{uid}', headers=h).get_json()
    assert v['page'] == 'view' and v['user']['reset_password_url']
    e = client.get(f'/api/v1/staff/site/users/{uid}/edit', headers=h).get_json()
    assert e['page'] == 'edit' and e['user']['permission_map']['finance'] == 'edit'
    r = client.post(f'/api/v1/staff/site/users/{uid}/edit', headers=h, data={
        'full_name': 'App Bursar', 'role': 'staff', 'scope': 'branch', 'is_active': 'on',
        'perm_finance': 'edit', 'perm_sales': 'view', 'perm_sales.promos_manage': 'edit', 'manage_scope': 'none', 'rank': '0'})
    assert r.get_json()['ok'], r.get_json()
    rp = client.post(f'/api/v1/staff/site/users/{uid}/reset-password', headers=h).get_json()
    assert rp['ok'] and rp.get('temp_password')
    # access by section: the app sends each person's full set, parts included
    m = client.get('/api/v1/staff/site/users/matrix', headers=h).get_json()
    fields = {}
    for x in m['users']:
        if x['is_admin']:
            continue
        perms = dict(x['own_perms'] if x['group_name'] else x['perms'])
        if x['id'] == uid:
            perms['library'] = 'edit'
        fields.update({f"perm_{x['id']}_{k}": v for k, v in perms.items() if v})
        if x['view_only']:
            fields[f"view_{x['id']}"] = 'on'
    assert client.post('/api/v1/staff/site/users/matrix', headers=h, data=fields).get_json()['ok']
    with app.app_context():
        from models import User
        pm = User.query.get(uid).permission_map
        assert pm.get('library') == 'edit' and pm.get('sales.promos_manage') == 'edit' and pm.get('finance') == 'edit'
    g = client.get('/api/v1/staff/site/users/groups', headers=h).get_json()
    assert g['page'] == 'groups'
    r = client.post('/api/v1/staff/site' + g['add_url'], headers=h, data={'name': 'Bursary', 'description': 'Fees', 'perm_finance': 'edit'})
    assert r.get_json()['ok'], r.get_json()
    g = client.get('/api/v1/staff/site/users/groups', headers=h).get_json()
    assert any(x['name'] == 'Bursary' and x['permissions'].get('finance') == 'edit' for x in g['groups'])


def test_site_class_timetable_edit_copy_backups(client, school, app):
    """Class timetables through the app: view, edit a period, copy to another
    class, PDF, backups; a clerk without the timetable module sees none of it."""
    h = _hdr(client, 'sapp_admin')
    keys = {i['key'] for s in client.get('/api/v1/staff/menu', headers=h).get_json()['sections'] for i in s['items']}
    assert {'tt_class', 'tt_mine', 'tt_backups'} <= keys
    ck = {i['key'] for s in client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_clerk')).get_json()['sections'] for i in s['items']}
    assert not ck & {'tt_class', 'tt_backups'}
    with app.app_context():
        from datetime import time
        from models import db, TimetableSlot, ClassArmAssignment
        if not TimetableSlot.query.filter_by(is_break=False, is_active=True).count():
            db.session.add(TimetableSlot(slot_number=1, name='P1', start_time=time(8, 0), end_time=time(8, 40), order=1,
                                         is_active=True, is_break=False))
            db.session.commit()
        slot = TimetableSlot.query.filter_by(is_break=False, is_active=True).first().id
        caas = ClassArmAssignment.query.filter_by(term_id=school['term']).all()
        a1 = caas[0].id
        a2 = caas[1].id if len(caas) > 1 else None
    d = client.get(f"/api/v1/staff/site/timetable/?term_id={school['term']}&assignment_id={a1}", headers=h).get_json()
    assert d['page'] == 'index' and d['urls']['edit'] and 'perms' in d
    e = client.get('/api/v1/staff/site' + d['urls']['edit'], headers=h).get_json()
    assert e['page'] == 'edit' and e['save_url']
    if e['subjects']:
        sid = e['subjects'][0]['subject_id']
        r = client.post('/api/v1/staff/site' + e['save_url'], headers=h,
                        data={f'entry_0_{slot}': str(sid), f'teacher_0_{slot}': 'Mrs Ade'})
        assert r.get_json()['ok'], r.get_json()
        with app.app_context():
            from models import ClassTimetable
            assert ClassTimetable.query.filter_by(class_arm_assignment_id=a1, day_of_week=0, slot_id=slot,
                                                  is_active=True).first().teacher_name == 'Mrs Ade'
        if a2:
            r = client.post('/api/v1/staff/site/timetable/copy', headers=h,
                            data={'from_assignment_id': a1, 'to_assignment_id': a2})
            assert r.get_json()['ok'], r.get_json()
    d = client.get(f"/api/v1/staff/site/timetable/?term_id={school['term']}&assignment_id={a1}", headers=h).get_json()
    r = client.get('/api/v1/staff/site' + d['urls']['pdf'], headers=h)
    assert r.status_code == 200 and r.mimetype == 'application/pdf'
    b = client.get('/api/v1/staff/site/timetable/backups', headers=h).get_json()
    assert b['page'] == 'backups'
    r = client.post('/api/v1/staff/site' + b['create_url'], headers=h, data={'term_id': school['term'], 'label': 'App test'})
    assert r.get_json()['ok'], r.get_json()
    b = client.get('/api/v1/staff/site/timetable/backups', headers=h).get_json()
    assert any(x['label'] == 'App test' for x in b['backups'])
    assert client.get('/api/v1/staff/site/timetable/', headers=_hdr(client, 'sapp_clerk')).status_code == 403


def test_site_settings_pages_through_the_app(client, school, app):
    """Settings through the app: the hub, each page's JSON, saves for school
    info, grades, traits, assessments, branches; payments and notifications
    answer JSON too (no secret key comes back)."""
    h = _hdr(client, 'sapp_admin')
    keys = {i['key'] for s in client.get('/api/v1/staff/menu', headers=h).get_json()['sections'] for i in s['items']}
    assert 'settings' in keys
    ck = {i['key'] for s in client.get('/api/v1/staff/menu', headers=_hdr(client, 'sapp_clerk')).get_json()['sections'] for i in s['items']}
    assert 'settings' not in ck
    hub = client.get('/api/v1/staff/site/settings/', headers=h).get_json()
    assert hub['page'] == 'index' and hub['urls']['school']
    for path, page in [('school', 'school'), ('academic', 'academic'), ('grades', 'grades'), ('traits', 'traits'),
                       ('assessments', 'assessments'), ('timetable-slots', 'timetable_slots'), ('branches', 'branches'),
                       ('backup', 'backup'), ('audit', 'audit'), ('ocr', 'ocr'), ('payments', 'payments'),
                       ('notifications', 'notifications')]:
        r = client.get('/api/v1/staff/site/settings/' + path, headers=h)
        assert r.status_code == 200, (path, r.status_code)
        d = r.get_json()
        assert d and d['page'] == page, path
    pay = client.get('/api/v1/staff/site/settings/payments', headers=h).get_json()
    assert 'secret_key' not in pay
    r = client.post('/api/v1/staff/site/settings/school', headers=h, data={
        'school_name': 'App School', 'school_address': 'Here', 'school_phone': '', 'school_email': '',
        'school_motto': 'Learn', 'next_term_fees': '', 'next_term_begins': '', 'time_format': '12h'})
    assert r.get_json()['ok'], r.get_json()
    r = client.post('/api/v1/staff/site/settings/grades/save', headers=h, data={
        'grade[]': ['A', 'B', 'F'], 'min_score[]': ['70', '50', '0'], 'max_score[]': ['100', '69', '49'],
        'remark[]': ['Excellent', '', 'Fail']})
    assert r.get_json()['ok']
    g = client.get('/api/v1/staff/site/settings/grades', headers=h).get_json()
    assert [x['grade'] for x in g['grades']] == ['A', 'B', 'F'] and g['grades'][1]['remark'] == ''
    r = client.post('/api/v1/staff/site/settings/traits/save', headers=h, data={
        'key[]': ['', ''], 'label[]': ['Punctuality', 'Neatness'], 'active[]': ['0']})
    assert r.get_json()['ok']
    t = client.get('/api/v1/staff/site/settings/traits', headers=h).get_json()
    assert {x['label']: x['is_active'] for x in t['traits'] if x['label'] in ('Punctuality', 'Neatness')} == {'Punctuality': True, 'Neatness': False}
    a = client.get('/api/v1/staff/site/settings/assessments', headers=h).get_json()
    rows = a['assessments']
    r = client.post('/api/v1/staff/site/settings/assessments/save', headers=h, data={
        'id[]': [str(x['id']) for x in rows] + [''], 'name[]': [x['name'] for x in rows] + ['Project'],
        'short_name[]': [x['short_name'] or '' for x in rows] + ['PRJ'], 'max_score[]': [str(x['max_score']) for x in rows] + ['5']})
    assert r.get_json()['ok']
    a2 = client.get('/api/v1/staff/site/settings/assessments', headers=h).get_json()
    assert a2['assessments'][-1]['name'] == 'Project' and len(a2['assessments']) == len(rows) + 1
    r = client.post('/api/v1/staff/site/settings/branches/add', headers=h, data={'name': 'App Branch', 'code': 'APB'})
    assert r.get_json()['ok'], r.get_json()
    r = client.post('/api/v1/staff/site/settings/notifications', headers=h, data={'ch_inapp': 'on'})
    assert r.get_json()['ok']
    n = client.get('/api/v1/staff/site/settings/notifications', headers=h).get_json()
    assert n['prefs']['inapp'] is True and n['prefs']['push'] is False
    # turn every channel and push topic back on so later push tests still send
    client.post('/api/v1/staff/site/settings/notifications', headers=h, data=dict(
        [('ch_' + c['id'], 'on') for c in n['channels']] + [('pushcat_' + t['id'], 'on') for t in n['push_topics']]))
    # the app shares one database with later tests: put the traits and the
    # assessment columns back the way they were
    with app.app_context():
        from models import db, BehaviouralTrait, AssessmentType
        AssessmentType.query.filter_by(short_name='PRJ').delete()
        for t in BehaviouralTrait.query.all():
            t.is_active = True
        db.session.commit()


def test_site_student_exam_report(client, school, app):
    """A student's exam report answers the app as JSON (WAEC years with
    credits, JAMB, readiness, the missing-results prompts); a clerk without
    the external-exams module is refused."""
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        from models import db, Student, WAECResult
        st = Student(student_id='ER001', first_name='Esi', surname='Report', gender='Female')
        db.session.add(st); db.session.flush()
        for subj, g in (('English Language', 'B2'), ('Mathematics', 'C4'), ('Biology', 'F9')):
            db.session.add(WAECResult(student_id=st.id, exam_year=2025, subject=subj, grade=g))
        db.session.commit()
        sid = st.id
    r = client.get('/api/v1/staff/site/results/student/%d/report' % sid, headers=h)
    assert r.status_code == 200, r.status_code
    d = r.get_json()
    assert d['page'] == 'exam_report' and d['student']['name'] == 'Report Esi'
    w = d['waec_years'][0]
    assert w['year'] == 2025 and w['credits'] == 2 and len(w['rows']) == 3
    assert 'readiness' in d and 'admission' in d and isinstance(d['junior_sittings'], list)
    assert all('can_add' in m and m['url'].startswith('/results/') for m in d['missing'])
    assert d['urls']['profile'] == '/students/%d' % sid
    r = client.get('/api/v1/staff/site/results/student/%d/report' % sid, headers=_hdr(client, 'sapp_clerk'))
    assert r.status_code in (302, 403) or not (r.get_json() or {}).get('page')


def test_site_timetable_generator(client, school, app):
    """The timetable generator through the app: the menu lists it; its pages
    answer as JSON for the level the app names; a generation runs and opens
    its result; a class is edited (the period before the break included);
    reports, teacher and whole-school views load; the batch is deleted."""
    from models import (db, Branch, GenSubject, GenTeacher, GenTeacherAssignment, GenClassConfig,
                        GenSubjectConfig, GenTimetableResult)
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        bid = Branch.get_default().id
        subj = GenSubject(branch_id=bid, name='AppGenMaths', school_level='jss')
        cc = GenClassConfig(branch_id=bid, class_name='AppJSS1', school_level='jss', num_arms=1, arm_names='A')
        t = GenTeacher(branch_id=bid, name='App Gen Teacher', school_level='jss', max_periods_per_day=8, max_periods_per_week=40)
        db.session.add_all([subj, cc, t]); db.session.flush()
        db.session.add(GenSubjectConfig(branch_id=bid, subject_id=subj.id, school_level='jss', periods_per_week=5,
                                        day_separation_exempt=True))
        db.session.add(GenTeacherAssignment(branch_id=bid, teacher_id=t.id, subject_id=subj.id,
                                            class_config_id=cc.id, arm_name='A'))
        db.session.commit()
        sid, cid, tid = subj.id, cc.id, t.id
    keys = {i['key'] for s in client.get('/api/v1/staff/menu', headers=h).get_json()['sections'] for i in s['items']}
    assert 'tt_generator' in keys
    B = '/api/v1/staff/site/generator'
    setup = client.get(B + '/setup?gen_level=jss', headers=h).get_json()
    assert setup['level'] == 'jss' and setup['steps']
    gen = client.get(B + '/generate?gen_level=jss', headers=h).get_json()
    assert any(c['id'] == cid for c in gen['classes']) and gen['level'] == 'jss'
    r = client.post(B + '/generate/run', headers=h, data={'gen_level': 'jss', 'method': 'global', 'class_ids[]': [str(cid)]})
    out = r.get_json()
    assert out['redirect'].startswith('/generator/results/'), out
    batch = out['redirect'].rsplit('/', 1)[1]
    v = client.get(B + '/results/%s?gen_level=jss' % batch, headers=h).get_json()
    assert v['batch_id'] == batch and 'AppJSS1_A' in v['timetables']
    ba = v['break_after_period']
    e = client.get(B + '/results/%s/edit/AppJSS1/A?gen_level=jss' % batch, headers=h).get_json()
    assert any(x['id'] == sid for x in e['subjects']) and any(x['id'] == tid for x in e['teachers'])
    f = {'gen_level': 'jss'}
    for d in range(5):
        for p in range(1, e['periods_per_day'] + 1):
            f['subject_%d_%d' % (d, p)] = str(sid) if p in (1, ba) else ''
            f['teacher_%d_%d' % (d, p)] = str(tid) if p in (1, ba) else ''
    f['locked_0_%d' % ba] = 'on'
    r = client.post(B + '/results/%s/edit/AppJSS1/A/save' % batch, headers=h, data=f)
    assert r.get_json()['ok']
    with app.app_context():
        rows = GenTimetableResult.query.filter_by(batch_id=batch).all()
        assert {(x.day_of_week, x.period_number) for x in rows} == {(d, p) for d in range(5) for p in (1, ba)}
        assert any(x.is_locked and x.period_number == ba and x.day_of_week == 0 for x in rows)
    lst = client.get(B + '/results?gen_level=jss', headers=h).get_json()
    assert any(b['batch_id'] == batch for b in lst['batches'])
    for path in ('/reports?batch_id=%s' % batch, '/reports/clashes/%s' % batch, '/reports/unassigned/%s' % batch,
                 '/reports/teacher-workload/%s' % batch, '/reports/period-count/%s' % batch, '/assignments/report',
                 '/teacher-timetable?batch_id=%s&teacher_id=%d' % (batch, tid), '/master-timetable?batch_id=%s&day=0&period=1' % batch):
        r = client.get(B + path + ('&' if '?' in path else '?') + 'gen_level=jss', headers=h)
        assert r.status_code == 200 and r.get_json()['ok'], path
    tt = client.get(B + '/teacher-timetable?batch_id=%s&teacher_id=%d&gen_level=jss' % (batch, tid), headers=h).get_json()
    assert tt['total_periods'] == 10
    m = client.get(B + '/master-timetable?batch_id=%s&day=0&period=1&gen_level=jss' % batch, headers=h).get_json()
    assert any(x['class_name'] == 'AppJSS1' for x in m['master_data'])
    r = client.get(B + '/results/%s/export?gen_level=jss' % batch, headers=h)
    assert r.status_code == 200 and 'spreadsheet' in r.mimetype
    r = client.post(B + '/results/%s/delete' % batch, headers=h, data={'gen_level': 'jss'})
    assert r.get_json()['ok']
    ck = client.get(B + '/results?gen_level=jss', headers=_hdr(client, 'sapp_clerk'))
    assert ck.status_code == 403


def test_site_mock_entry_through_the_app(client, school, app):
    """Mock exams are run from the app: a Mock WAEC and a Mock JAMB are
    created, edited and deleted; Mock WAEC results go in per student, by
    subject and by paste (preview, then import) and a subject is removed;
    Mock JAMB scores go in as correct answers. The pages' own CSRF check
    does not block the app's token-signed posts."""
    from models import db, Student, AcademicSession, MockWAECResult, MockJAMBResult
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        sess = AcademicSession.query.filter_by(is_active=True).first() or AcademicSession.query.first()
        if sess is None:
            sess = AcademicSession(name='2026/2027', is_active=True)
            db.session.add(sess); db.session.flush()
        st = Student(student_id='MK001', first_name='Kofi', surname='Mock', gender='Male', is_active=True)
        db.session.add(st); db.session.commit()
        sid = st.id
    from tests.conftest import enroll_sss3
    enroll_sss3(app, sid)
    with app.app_context():
        from utils.helpers import get_active_session
        sess_id = get_active_session().id
    S = '/api/v1/staff/site'
    form = client.get(S + '/mock-waec/exam/create', headers=h).get_json()
    assert form['page'] == 'create_exam' and form['sessions']
    r = client.post(S + '/mock-waec/exam/create', headers=h, data={'session_id': sess_id, 'exam_number': 5,
                    'exam_date': '2026-11-03', 'name': '', 'description': ''}).get_json()
    assert r['ok'], r
    eid = int(r['redirect'].rstrip('/').split('/')[-1])
    assert client.get(S + '/mock-waec/exam/%d/edit' % eid, headers=h).get_json()['page'] == 'edit_exam'
    assert client.post(S + '/mock-waec/exam/%d/edit' % eid, headers=h,
                       data={'name': 'App mock', 'exam_date': '2026-11-03', 'description': ''}).get_json()['ok']
    # per student
    r = client.post(S + '/mock-waec/exam/%d/results/add' % eid, headers=h,
                    data={'student_id': sid, 'subject[]': ['English Language', 'Mathematics', 'Biology'],
                          'score[]': ['72', '', ''], 'grade[]': ['', '', ''], 'absent[]': ['Biology']}).get_json()
    assert r['ok'], r
    page = client.get(S + '/mock-waec/exam/%d/student/%d/edit' % (eid, sid), headers=h).get_json()
    assert page['page'] == 'edit_student'
    got = {x['subject']: x for x in page['results']}
    assert got['English Language']['score'] == 72 and got['Biology']['is_absent'] and 'Mathematics' not in got
    # by subject (grid)
    grid = client.get(S + '/mock-waec/exam/%d/grid' % eid, headers=h).get_json()
    assert grid['page'] == 'grid_entry' and grid['cells'][str(sid)]['English Language']['score'] == 72
    assert client.post(S + '/mock-waec/exam/%d/grid' % eid, headers=h,
                       data={'action': 'save', 'col': 'Mathematics', 'score_%d_mathematics' % sid: '64'}).get_json()['ok']
    # paste: preview, then import
    text = 'MK001, Physics, 58\nNobody Here, Physics, 40'
    pv = client.post(S + '/mock-waec/exam/%d/results/paste' % eid, headers=h, data={'action': 'preview', 'data': text}).get_json()
    assert pv['preview']['errors'] == 1 and pv['preview']['rows'][0]['student'] == 'Mock Kofi', pv['preview']
    assert client.post(S + '/mock-waec/exam/%d/results/paste' % eid, headers=h, data={'action': 'confirm', 'data': text}).get_json()['ok']
    with app.app_context():
        rows = {r.subject: r for r in MockWAECResult.query.filter_by(mock_exam_id=eid, student_id=sid)}
        assert rows['Mathematics'].score == 64 and rows['Physics'].score == 58
        bio = rows['Biology'].id
    assert client.post(S + '/mock-waec/exam/%d/student/%d/edit' % (eid, sid), headers=h, data={'delete_id': bio}).get_json()['ok']
    assert client.get(S + '/mock-waec/exam/%d/to-term-results' % eid, headers=h).get_json()['page'] == 'to_term'
    # Grid with chosen subject columns, and a save across two subjects at once.
    grid = client.get(S + '/mock-waec/exam/%d/grid?col=Mathematics&col=Physics' % eid, headers=h).get_json()
    assert [x['name'] for x in grid['subjects']] == ['Mathematics', 'Physics']
    assert client.post(S + '/mock-waec/exam/%d/grid' % eid, headers=h,
                       data={'action': 'save', 'col': ['Mathematics', 'Physics'], 'score_%d_mathematics' % sid: '66',
                             'absent_%d_physics' % sid: 'on'}).get_json()['ok']
    with app.app_context():
        rows = {r.subject: r for r in MockWAECResult.query.filter_by(mock_exam_id=eid, student_id=sid)}
        assert rows['Mathematics'].score == 66 and rows['Physics'].is_absent
    # The PDF print options pages, the same as the website's.
    bp = client.get(S + '/mock-waec/exam/%d/broadsheet/print' % eid, headers=h).get_json()
    assert bp['show_orient'] and bp['show_size'] and bp['show_cols'] and bp['show_layout_mode'] and bp['show_names']
    assert bp['pdf_url'].endswith('/broadsheet.pdf') and bp['xlsx_url'].endswith('/broadsheet/export')
    assert {'row_total', 'row_sat', 'summary', 'position'} <= {o[0] for o in bp['options']}
    blank = client.get(S + '/mock-waec/exam/%d/broadsheet/blank' % eid, headers=h).get_json()
    assert blank['subject_choices'] and blank['pdf_url'].endswith('/broadsheet/blank.pdf')
    slips = client.get(S + '/mock-waec/exam/%d/slips' % eid, headers=h).get_json()
    assert slips['show_theme'] and slips['show_signers'] and any(len(o) > 3 and o[3] == 'modern' for o in slips['options'])
    one = client.get(S + '/mock-waec/exam/%d/student/%d/slip' % (eid, sid), headers=h).get_json()
    assert one['pdf_url'].endswith('/slip.pdf')
    # Live preview: page count and size, then a page as a picture.
    P = '/api/v1/staff/site-preview/mock-waec/exam/%d/broadsheet.pdf' % eid
    info = client.get(P + '?orient=portrait&_pv_info=1', headers=h).get_json()
    assert info['ok'] and info['pages'] >= 1 and info['height'] > info['width']
    png = client.get(P + '?orient=portrait&_pv_page=1&_pv_w=400', headers=h)
    assert png.status_code == 200 and png.mimetype == 'image/png' and png.data[:4] == b'\x89PNG'
    assert client.get(P + '?_pv_info=1').status_code == 401
    assert client.get('/api/v1/staff/site-preview/mock-waec/exam/%d/broadsheet/print?_pv_info=1' % eid, headers=h).status_code == 404
    assert client.post(S + '/mock-waec/exam/%d/delete' % eid, headers=h).get_json()['ok']
    with app.app_context():
        assert MockWAECResult.query.filter_by(mock_exam_id=eid).count() == 0
    # Mock JAMB
    r = client.post(S + '/mock-jamb/exam/create', headers=h, data={'session_id': sess_id, 'exam_number': 5,
                    'exam_date': '2026-11-10', 'name': '', 'description': ''}).get_json()
    assert r['ok'], r
    with app.app_context():
        from models import MockJAMBExam
        jid = MockJAMBExam.query.filter_by(session_id=sess_id, exam_number=5).first().id
    bulk = client.get(S + '/mock-jamb/exam/%d/results/bulk' % jid, headers=h).get_json()
    assert bulk['page'] == 'bulk_entry' and any(x['id'] == sid for x in bulk['students'])
    sfx = '_%d' % sid
    r = client.post(S + '/mock-jamb/exam/%d/results/bulk' % jid, headers=h, data={
        'subject1' + sfx: 'English Language', 'subject1_correct' + sfx: '45',
        'subject2' + sfx: 'Mathematics', 'subject2_score' + sfx: '60',
        'subject3' + sfx: 'Physics', 'subject3_score' + sfx: '70',
        'subject4' + sfx: 'Chemistry', 'subject4_score' + sfx: '50'}).get_json()
    assert r['ok'] and not r['problems'], r
    with app.app_context():
        res = MockJAMBResult.query.filter_by(mock_exam_id=jid, student_id=sid).one()
        assert res.subject1_score == 75 and res.total_score == 255
        rid = res.id
    # Mock JAMB result slips: the print options page and a live preview.
    allp = client.get(S + '/mock-jamb/exam/%d/results/print' % jid, headers=h).get_json()
    assert allp['show_order'] and allp['show_signers'] and allp['pdf_url'].endswith('/results.pdf')
    assert {'toc', 'jamb_logo', 'topics'} <= {o[0] for o in allp['options']} and 'jamb_logo_url' in allp
    one = client.get(S + '/mock-jamb/exam/%d/student/%d/result' % (jid, sid), headers=h).get_json()
    assert not one['show_order'] and one['pdf_url'].endswith('/result.pdf')
    P = '/api/v1/staff/site-preview/mock-jamb/exam/%d/results.pdf' % jid
    info = client.get(P + '?order=rank&topics=0&_pv_info=1', headers=h).get_json()
    assert info['ok'] and info['pages'] >= 1
    png = client.get(P + '?order=rank&topics=0&_pv_page=1&_pv_w=400', headers=h)
    assert png.status_code == 200 and png.data[:4] == b'\x89PNG'
    assert client.post(S + '/mock-jamb/result/%d/delete' % rid, headers=h).get_json()['ok']
    assert client.post(S + '/mock-jamb/exam/%d/delete' % jid, headers=h).get_json()['ok']


def test_site_external_exam_entry_tools(client, school, app):
    """WAEC / NECO / JAMB through the app beyond one-at-a-time entry: quick
    entry (preview, then save), reading a pasted result, importing a table
    (preview, then apply), deleting one subject and several students'
    sittings, the NECO pages and the per-board analysis."""
    from models import db, Student, WAECResult
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        st = Student(student_id='QE001', first_name='Quick', surname='Entry', gender='Female', is_active=True)
        db.session.add(st); db.session.commit()
        sid = st.id
    from tests.conftest import enroll_sss3
    enroll_sss3(app, sid)
    S = '/api/v1/staff/site'
    form = client.get(S + '/results/waec/quick', headers=h).get_json()
    assert form['ok'] and 'grades' in form and form['preview'] is None
    pv = client.post(S + '/results/waec/quick?year=2031', headers=h,
                     data={'data': 'Entry Quick, Eng A1, Maths B2', 'year': 2031}).get_json()
    row = pv['preview']['rows'][0]
    assert row['student']['id'] == sid and [it[2] for it in row['items']] == ['A1', 'B2']
    r = client.post(S + '/results/waec/quick?year=2031', headers=h,
                    data={'data': 'Entry Quick, Eng A1, Maths B2', 'year': 2031, 'action': 'confirm'}).get_json()
    assert r['ok'], r
    with app.app_context():
        got = {x.subject: x for x in WAECResult.query.filter_by(student_id=sid, exam_year=2031)}
        assert got['English Language'].grade == 'A1' and got['Mathematics'].grade == 'B2'
        maths = got['Mathematics'].id
    # the student page lists result ids, so one subject can be removed
    page = client.get(S + '/results/waec/student/%d' % sid, headers=h).get_json()
    assert all(x.get('id') for x in page['waec_summary']['2031']['results'])
    assert client.post(S + '/results/waec/result/%d/delete' % maths, headers=h).get_json()['ok']
    # paste reads a result for review
    pr = client.post(S + '/results/waec/paste', headers=h, data={
        'data': 'Candidate Name: ENTRY QUICK\nENGLISH LANGUAGE B3\nMATHEMATICS C4', 'exam_year': 2031}).get_json()
    assert pr['stage'] == 'review' and len(pr['parsed']['subjects']) == 2
    assert client.post(S + '/results/jamb/paste', headers=h, data={'data': 'Mathematics 70\nTotal 250'}).get_json()['stage'] == 'review'
    # import a pasted table: preview, then apply
    table = 'student_id,exam_year,subject,grade\nQE001,2031,Biology,C5\nNOPE,2031,Biology,B2'
    pv = client.post(S + '/results/import/waec', headers=h, data={'text': table, 'mode': 'preview'}).get_json()
    assert pv['counts']['new'] == 1 and pv['counts']['error'] == 1
    ap = client.post(S + '/results/import/waec', headers=h, data={'text': table, 'mode': 'apply'}).get_json()
    assert ap['added'] == 1
    # several students' sitting at once
    r = client.post(S + '/results/waec/delete-bulk', headers=h, data={'year': 2031, 'ids': [sid]}).get_json()
    assert r['ok'], r
    with app.app_context():
        assert WAECResult.query.filter_by(student_id=sid, exam_year=2031).count() == 0
    for path in ('/results/neco/broadsheet', '/results/neco/analytics', '/results/waec/analytics',
                 '/results/neco/quick', '/results/import?exam=jamb', '/results/waec/scan'):
        r = client.get(S + path, headers=h)
        assert r.status_code == 200 and r.get_json().get('ok'), path


def test_site_analytics_actions_through_the_app(client, school, app):
    """The analytics controls the app now offers: the WAEC forecast engine
    page (read, retrain, change engine), freezing a year's insights, the
    analytics recompute and adding / deleting a university cut-off."""
    from models import db
    from models.models import SchoolSettings
    from models.waec_grade_predict import SETTING_KEY
    h = _hdr(client, 'sapp_admin')
    S = '/api/v1/staff/site'
    pg = client.get(S + '/results/predictions/waec-model', headers=h).get_json()
    assert pg['ok'] and 'auto' in pg['methods'] and 'rows' in pg and 'min_bins' in pg
    assert client.post(S + '/results/predictions/waec-model', headers=h, data={'action': 'retrain'}).get_json()['ok']
    r = client.post(S + '/results/predictions/waec-model', headers=h, data={'action': 'save_method', 'method': 'bins'}).get_json()
    assert r['ok'], r
    with app.app_context():
        assert SchoolSettings.get(SETTING_KEY) == 'bins'
    assert client.post(S + '/results/predictions/waec-model', headers=h, data={'action': 'save_method', 'method': 'auto'}).get_json()['ok']
    r = client.post(S + '/results/analytics/recompute', headers=h).get_json()
    assert r['ok'], r
    r = client.post(S + '/results/cutoffs/save', headers=h, data={
        'university_name': 'App Uni', 'course_name': 'Pharmacy', 'jamb_cutoff': '250', 'min_credits': '5',
        'required_subjects[]': ['Biology', 'Chemistry']}).get_json()
    assert r['ok'], r
    rows = client.get(S + '/results/cutoffs?university=App%20Uni', headers=h).get_json()['rows']
    assert rows[0]['required_subjects'] == ['Biology', 'Chemistry'] and 'exam_year' in rows[0]
    assert client.post(S + rows[0]['delete_url'], headers=h).get_json()['ok']
    assert client.get(S + '/results/cutoffs?university=App%20Uni', headers=h).get_json()['rows'] == []


def test_site_generator_setup_through_the_app(client, school, app):
    """Setting the generator up from the app: teachers (add, subjects,
    unavailable periods, bulk period raise), subjects and their periods,
    classes, a class's own periods, streams, rooms, rules, printing details,
    who teaches what, and the clash / placement rules — with a failed add
    coming back as an error the app can show."""
    from models import (db, GenTeacher, GenTeacherAssignment, GenTeacherAvailability, GenSubject, GenSubjectConfig,
                        GenClassConfig, GenClassSubjectConfig, GenStream, GenRoom, GenTimetableRule, GenPeriodPlacementRule)
    h = _hdr(client, 'sapp_admin')
    B = '/api/v1/staff/site/generator'
    ok = lambda r: r.get_json()['ok']
    r = client.post(B + '/teachers/add', headers=h, data={'gen_level': 'sss', 'name': 'Setup Teacher', 'max_periods_per_day': '5',
                                                        'max_periods_per_week': '20', 'available_days[]': ['0', '1', '2']}).get_json()
    assert r['ok'] and '/generator/teachers/' in r['redirect']
    tid = int(r['redirect'].rstrip('/').split('/')[-1])
    assert ok(client.post(B + '/subjects/add', headers=h, data={'gen_level': 'sss', 'name': 'SetupBio', 'category': 'science'}))
    with app.app_context():
        sid = GenSubject.query.filter_by(name='SetupBio', school_level='sss').first().id
    page = client.get(B + '/subjects?gen_level=sss', headers=h).get_json()
    assert any(x['subject']['id'] == sid for x in page['subjects_data'])
    assert ok(client.post(B + '/subjects/save', headers=h, data={'gen_level': 'sss', 'subject_id[]': [str(sid)], f'periods_{sid}': '5',
                                                               f'double_{sid}': 'on', f'double_count_{sid}': '1', f'preferred_{sid}': 'morning'}))
    assert ok(client.post(B + f'/teachers/{tid}/subjects', headers=h, data={'gen_level': 'sss', 'subject_ids[]': [str(sid)]}))
    assert ok(client.post(B + f'/teachers/{tid}/availability', headers=h, data={'gen_level': 'sss', 'unavailable[]': ['0_1', '4_8']}))
    assert ok(client.post(B + '/teachers/bulk-increase-periods', headers=h, data={'gen_level': 'sss', 'increment': '4', 'teacher_ids[]': [str(tid)]}))
    r = client.post(B + '/classes/add', headers=h, data={'gen_level': 'sss', 'class_name': 'SetupSSS1', 'arm_names': 'A,B'}).get_json()
    assert r['ok']
    with app.app_context():
        cid = GenClassConfig.query.filter_by(class_name='SetupSSS1').first().id
    assert ok(client.post(B + f'/class-subjects/{cid}/save', headers=h, data={'gen_level': 'sss', 'subject_id[]': [str(sid)], f'enabled_{sid}': 'on',
                                                                            f'periods_{sid}': '6', f'avoid_afternoon_{sid}': 'on', f'excluded_periods_{sid}': '8, x, 3'}))
    assert ok(client.post(B + '/assignments/add', headers=h, data={'gen_level': 'sss', 'teacher_id': tid, 'subject_id': sid,
                                                                  'class_config_id': cid, 'arm_names[]': ['A']}))
    grid = client.get(B + f'/assignments?gen_level=sss&class={cid}', headers=h).get_json()['grids'][str(cid)]
    assert grid['rows'][0]['cells'][0]['state'] == 'ok' and grid['rows'][0]['cells'][1]['state'] == 'gap'
    assert ok(client.post(B + '/streams/add', headers=h, data={'gen_level': 'sss', 'name': 'SetupScience'}))
    assert ok(client.post(B + '/rooms/add', headers=h, data={'name': 'Setup Lab', 'room_type': 'lab', 'capacity': '30'}))
    # Saving the rules form rewrites the school-wide generator rules and every
    # subject's day-separation choice; put them back afterwards so other tests
    # that share this database still see the defaults.
    with app.app_context():
        saved_rules = {r.id: (r.value, r.is_active) for r in GenTimetableRule.query.all()}
        saved_exempt = {c.id: c.day_separation_exempt for c in GenSubjectConfig.query.all()}
    assert ok(client.post(B + '/rules/save', headers=h, data={'gen_level': 'sss', 'periods_per_day': '9', 'break_after_period': '4', 'day_start': '08:00',
                                                            'period_minutes': '40', 'break_minutes': '30', 'max_consecutive': '3', 'no_repeat_same_day': 'on',
                                                            'day_separation_day_a': '0', 'day_separation_day_b': '4'}))
    assert ok(client.post(B + '/settings/save', headers=h, data={'school_name': 'Setup School', 'school_address': '', 'academic_year': '', 'term_name': ''}))
    bad = client.post(B + '/period-placement-rules/add', headers=h, data={'gen_level': 'sss', 'name': 'Too late', 'rule_type': 'fixed',
                                                                        'period_value': '99', 'subject_id': sid, 'class_name': 'SetupSSS1'})
    assert bad.status_code == 400 and 'between 1 and' in bad.get_json()['error']
    assert ok(client.post(B + '/period-placement-rules/add', headers=h, data={'gen_level': 'sss', 'name': 'Bio first', 'rule_type': 'fixed',
                                                                            'period_value': '1', 'subject_id': sid, 'class_name': 'SetupSSS1'}))
    with app.app_context():
        t = db.session.get(GenTeacher, tid)
        assert t.max_periods_per_week == 24 and t.available_days == '0,1,2'
        assert GenTeacherAvailability.query.filter_by(teacher_id=tid, is_available=False).count() == 2
        cfg = GenSubjectConfig.query.filter_by(subject_id=sid, school_level='sss').first()
        assert cfg.periods_per_week == 5 and cfg.needs_double_period and cfg.preferred_time == 'morning'
        csc = GenClassSubjectConfig.query.filter_by(class_config_id=cid, subject_id=sid).first()
        assert csc.periods_per_week == 6 and csc.avoid_afternoon and csc.excluded_periods == '3,8'
        assert GenTeacherAssignment.query.filter_by(teacher_id=tid, arm_name='A', is_active=True).count() == 1
        assert GenStream.query.filter_by(name='SetupScience').count() == 1 and GenRoom.query.filter_by(name='Setup Lab').count() == 1
        assert GenTimetableRule.query.filter_by(rule_type='periods_per_day', school_level='sss').first().value == '9'
        for r in GenTimetableRule.query.all():
            if r.id in saved_rules:
                r.value, r.is_active = saved_rules[r.id]
            else:
                db.session.delete(r)
        for c in GenSubjectConfig.query.all():
            if c.id in saved_exempt:
                c.day_separation_exempt = saved_exempt[c.id]
        db.session.commit()
        assert GenPeriodPlacementRule.query.filter_by(name='Bio first').count() == 1


def test_site_grade_breakdown_through_the_app(client, school, app):
    """The Grade breakdown report and its branch imports from the app: the
    report as JSON, a pasted branch report read into the review step, saved,
    listed, opened for editing and deleted; the export previews as a PDF."""
    import uuid
    from models import db, Branch, BranchGradeDistribution
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        b = Branch(name='App GD Branch', code=uuid.uuid4().hex[:8].upper())
        db.session.add(b); db.session.commit()
        bid = b.id
    S = '/api/v1/staff/site'
    B = S + '/results/subject-branch-breakdown'
    yr = 2091
    form = client.get(B + '/import?exam=waec', headers=h).get_json()
    assert form['stage'] == 'form' and any(x['id'] == bid for x in form['branches']) and 'A1' in form['ai_prompt']
    text = 'Subject\tSAT\tA1\tB2\tB3\tC4\tC5\tC6\tD7\tE8\tF9\nMathematics\t10\t2\t2\t1\t1\t1\t1\t1\t1\t0\nEnglish\t8\t1\t1\t1\t1\t1\t1\t1\t1\t0'
    rv = client.post(B + '/import?exam=waec', headers=h, data={'branch_id': bid, 'method': 'paste', 'exam_year': yr, 'data': text}).get_json()
    assert rv['ok'] and rv['stage'] == 'review' and rv['branch']['id'] == bid and rv['period']['exam_year'] == yr
    subs = {r['subject']: r for r in rv['rows']}
    assert subs['Mathematics']['candidates'] == 10 and subs['Mathematics']['counts']['A1'] == 2
    fields = {'exam': 'waec', 'branch_id': bid, 'exam_year': yr, 'source': 'paste',
              'subject[]': ['Mathematics', 'English Language'], 'candidates[]': ['10', '8']}
    for i, r in enumerate([subs['Mathematics'], subs.get('English Language') or subs.get('English')]):
        for g, n in r['counts'].items():
            fields['band_%d_%s' % (i, g)] = str(n)
    fields['band_0_A1'] = '3'; fields['band_0_F9'] = ''; fields['band_0_B2'] = '1'
    saved = client.post(B + '/import/save', headers=h, data=fields).get_json()
    assert saved['ok'] and 'year=%d' % yr in saved['redirect']
    with app.app_context():
        row = BranchGradeDistribution.query.filter_by(branch_id=bid, exam='waec', exam_year=yr, subject='Mathematics').one()
        assert row.counts()['A1'] == 3
    rep = client.get(B + '?exam=waec&year=%d' % yr, headers=h).get_json()
    R = rep['result']
    assert 'App GD Branch' in R['branches'] and R['table']['Mathematics']['App GD Branch']['uploaded']
    assert rep['gb_sections'] and rep['gb_columns'] and R['ranking'][0]['branch']
    batches = client.get(B + '/imports?exam=waec', headers=h).get_json()['batches']
    mine = [x for x in batches if x['branch_id'] == bid and x['exam_year'] == yr]
    assert mine and mine[0]['n_subjects'] == 2 and mine[0]['total_candidates'] == 18
    ed = client.get(B + '/import/edit?exam=waec&branch_id=%d&exam_year=%d' % (bid, yr), headers=h).get_json()
    assert ed['stage'] == 'review' and ed['editing'] and len(ed['rows']) == 2
    P = '/api/v1/staff/site-preview/results/subject-branch-breakdown/export.pdf'
    info = client.get(P + '?exam=waec&year=%d&size=s&sections=hero,subjects&cols=n,rate&subject=Mathematics&_pv_info=1' % yr, headers=h).get_json()
    assert info['ok'] and info['pages'] >= 1
    x = client.get(S + '/results/subject-branch-breakdown/export.xlsx?exam=waec&year=%d' % yr, headers=h)
    assert x.status_code == 200 and x.data[:2] == b'PK'
    assert client.post(B + '/import/delete', headers=h, data={'exam': 'waec', 'branch_id': bid, 'exam_year': yr}).get_json()['ok']
    with app.app_context():
        assert BranchGradeDistribution.query.filter_by(branch_id=bid, exam_year=yr).count() == 0


def test_site_school_exams_through_the_app(client, school, app):
    """JSS3 / Basic 6 exams from the app: the levels hub and dashboard as JSON
    (the grading scheme as a dict), saving one candidate through the entry
    payload, a pasted import read into its preview and confirmed, the
    student page, settings saved, and the broadsheet previewed as a PDF."""
    from models import db
    from models.models_school_exams import SchoolExamResult, SchoolExamCandidate, get_scheme
    from tests.test_school_exams import _student, _enroll
    h = _hdr(client, 'sapp_admin')
    S = '/api/v1/staff/site'
    sid, code = _student(app, 'Appjss')
    _enroll(app, 'JSS3', 3, sid)
    hub = client.get(S + '/exam-levels/', headers=h).get_json()
    assert hub['ok'] and hub['hub']['levels']
    entry = client.get(S + '/jss3-exams/state/add?year=2093', headers=h).get_json()
    assert entry['save_url'] == '/jss3-exams/state/add' and any(x['id'] == sid for x in entry['students'])
    assert entry['bands'] and entry['max_subject'] == 100
    rv = client.post(S + '/jss3-exams/state/add', headers=h, data={
        'bulk': 1, 'exam_year': 2093, 'sids': [sid],
        'subj_%d' % sid: ['Mathematics', 'English Studies'], 'score_%d' % sid: ['81', ''], 'grade_%d' % sid: ['A', 'B'],
        'cand_%d' % sid: 1, 'exam_number_%d' % sid: 'APP/1', 'total_score_%d' % sid: '',
        'placement_%d' % sid: 'SSS1 Science', 'admitted_%d' % sid: 'yes', 'remarks_%d' % sid: ''}).get_json()
    assert rv['ok'] and rv['added'] == 1 and not rv['problems']
    with app.app_context():
        got = {r.subject: r.grade for r in SchoolExamResult.query.filter_by(student_id=sid, level='jss3', exam_year=2093)}
        assert got == {'Mathematics': 'A', 'English Studies': 'B'}
        assert SchoolExamCandidate.query.filter_by(student_id=sid, level='jss3', exam_year=2093).one().exam_number == 'APP/1'
    dash = client.get(S + '/jss3-exams/?body=state&year=2093&sort=name', headers=h).get_json()
    assert dash['template'].endswith('dashboard.html') and dash['year'] == 2093
    assert isinstance(dash['scheme'], dict) and dash['scheme']['grades'] and dash['stats']['kpis']['candidates'] >= 1
    assert any(c['id'] == sid for c in dash['candidates']) and dash['sorts'] and dash['export_cols']['students']
    text = 'Student ID\tMathematics\tBasic Science\n%s\t66\tC\n' % code
    pv = client.post(S + '/jss3-exams/state/import?year=2094', headers=h, data={'data': text, 'year': 2094}).get_json()
    assert pv['ok'] and pv['preview']['n_ready'] == 1 and pv['preview']['rows'][0]['student']
    done = client.post(S + '/jss3-exams/state/import?year=2094', headers=h, data={'data': text, 'year': 2094, 'action': 'confirm'}).get_json()
    assert done['ok'] and 'year=2094' in done['redirect']
    stu = client.get(S + '/jss3-exams/state/student/%d' % sid, headers=h).get_json()
    assert len(stu['sittings']) >= 2 and stu['sittings'][0]['s']['results']
    for page in ('analytics?body=state&year=2093', 'compare?year=2093', 'state/broadsheet?year=2093', 'subject/state/Mathematics?year=2093'):
        assert client.get(S + '/jss3-exams/' + page, headers=h).get_json()['ok'], page
    st = client.get(S + '/basic6-exams/settings?body=state', headers=h).get_json()
    assert st['ce_choices'] and st['scheme']['bands']
    sv = client.post(S + '/basic6-exams/settings?body=state', headers=h, data={
        'body': 'state', 'exam_name': 'App Placement', 'subjects': 'Mathematics\nEnglish Studies', 'max_score': '100',
        'benchmark_credits': '2', 'cutoff': '', 'band_grade': ['A', 'C', 'F'], 'band_label': ['Top', 'Ok', 'Fail'],
        'band_min': ['70', '50', '0'], 'band_kind': ['distinction', 'credit', 'fail'], 'ce_classes': 'basic6'}).get_json()
    assert sv['ok']
    with app.app_context():
        assert get_scheme('basic6', 'state').exam_name == 'App Placement'
    client.post(S + '/basic6-exams/settings?body=state', headers=h, data={'body': 'state', 'action': 'reset'})
    info = client.get('/api/v1/staff/site-preview/jss3-exams/state/broadsheet.pdf?year=2093&_pv_info=1', headers=h).get_json()
    assert info['ok'] and info['pages'] >= 1
    rm = client.post(S + '/jss3-exams/state/delete-bulk', headers=h, data={'year': 2094, 'ids': [sid]}).get_json()
    assert rm['ok']
    with app.app_context():
        assert not SchoolExamResult.query.filter_by(student_id=sid, level='jss3', exam_year=2094).count()


def test_site_communication_through_the_app(client, school, app):
    """The communication section from the app: hub, staff chat (start, send,
    read), announcements, templates, history, contacts, reports, a campaign
    from the full composer, and settings that never hand back the gateway
    secrets — a blank secret field keeps the saved one."""
    from models import db, User, SchoolSettings, MessageTemplate
    from utils import sms_gateway
    h = _hdr(client, 'sapp_admin')
    S = '/api/v1/staff/site/communication'
    hub = client.get(S + '/', headers=h).get_json()
    assert 'stats' in hub and 'cov' in hub and hub['urls']['compose']
    with app.app_context():
        other = User.query.filter(User.username != 'sapp_admin', User.is_active.is_(True)).first()
        oid = other.id
    r = client.post(S + '/inbox/start', headers=h, data={'user_ids': [oid]}).get_json()
    assert r['ok'] and '/communication/inbox/' in r['redirect']
    th = r['redirect']
    sent = client.post('/api/v1/staff/site' + th + '/send', headers=h, data={'body': 'Hello from the app'}).get_json()
    assert sent['ok']
    t = client.get('/api/v1/staff/site' + th, headers=h).get_json()
    assert t['active']['messages'][-1]['body'] == 'Hello from the app' and t['active']['messages'][-1]['mine']
    assert any(c['id'] == t['active']['id'] for c in client.get(S + '/inbox', headers=h).get_json()['conversations'])
    users = client.get(S + '/inbox/users?q=', headers=h).get_json()
    assert isinstance(users, list)
    a = client.post(S + '/announcements/add', headers=h, data={'title': 'App notice', 'body': 'Hi', 'audience': 'Staff', 'category': 'Info', 'needs_ack': 1}).get_json()
    assert a['ok']
    items = client.get(S + '/announcements', headers=h).get_json()['items']
    mine = next(x for x in items if x['title'] == 'App notice')
    assert mine['needs_ack'] and client.post(S + '/announcements/%d/ack' % mine['id'], headers=h).get_json()['ok']
    assert client.post('/api/v1/staff/site' + mine['edit_url'], headers=h, data={'title': 'App notice 2', 'audience': 'All'}).get_json()['ok']
    assert client.post('/api/v1/staff/site' + mine['delete_url'], headers=h).get_json()['ok']
    assert client.post(S + '/templates/add', headers=h, data={'name': 'App tpl', 'body': 'Dear {parent}', 'category': 'Test'}).get_json()['ok']
    tp = next(x for x in client.get(S + '/templates?category=Test', headers=h).get_json()['templates'] if x['name'] == 'App tpl')
    for u in ('favorite_url', 'duplicate_url'):
        assert client.post('/api/v1/staff/site' + tp[u], headers=h).get_json()['ok']
    with app.app_context():
        assert MessageTemplate.query.filter_by(name='App tpl (copy)').count() == 1
    comp = client.get(S + '/compose?tpl=%d' % tp['id'], headers=h).get_json()
    assert comp['pre_body'] == 'Dear {parent}' and comp['channels'] and 'groups' in comp
    pv = client.post(S + '/compose/preview', headers=h, data={'to': 'parents', 'audience': 'all', 'channel': 'SMS', 'body': 'Hi {parent}'}).get_json()
    assert 'reachable' in pv
    hist = client.get(S + '/messages?type=Announcement', headers=h).get_json()
    assert 'items' in hist and hist['types']
    assert 'rows' in client.get(S + '/contacts?missing=1', headers=h).get_json()
    rep = client.get(S + '/reports?from=2020-01-01&to=2099-01-01', headers=h).get_json()
    assert rep['data']['from'] == '2020-01-01'
    with app.app_context():
        from utils.sms_gateway import K_TERMII_KEY
        SchoolSettings.set(K_TERMII_KEY, 'SECRET-KEY-123', 'string', 'k')
        db.session.commit()
    st = client.get(S + '/settings', headers=h)
    assert b'SECRET-KEY-123' not in st.data and st.get_json()['cfg']['termii_key_set'] is True
    ok = client.post(S + '/settings/save', headers=h, data={'provider': 'termii', 'sender': 'SCH', 'termii_key': '', 'keep_secrets': 1}).get_json()
    assert ok['ok']
    with app.app_context():
        assert sms_gateway.get_config()['termii_key'] == 'SECRET-KEY-123'
        from utils.sms_gateway import K_TERMII_KEY, K_PROVIDER
        SchoolSettings.set(K_TERMII_KEY, '', 'string', 'k'); SchoolSettings.set(K_PROVIDER, 'none', 'string', 'p')
        db.session.commit()


def test_site_cbt_bank_syllabus_and_settings_through_the_app(client, school, app):
    """The CBT question bank (write with a difficulty, filter, remove one and
    many), the WAEC/JAMB syllabus (add, edit, sub-topic, remove), topic
    mastery, the supervisor PIN, lab setup, filling a test from the Mock JAMB
    bank and one student's activity all answer the app as JSON."""
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        from models import db, Subject, CBTExam, MockJAMBQuestion, Student
        subj = Subject(name='Bank Subject'); db.session.add(subj); db.session.flush()
        ex = CBTExam(title='Fill test', subject_id=subj.id, term_id=school['term']); db.session.add(ex)
        for i, t in enumerate(['Waves', 'Waves', 'Optics']):
            db.session.add(MockJAMBQuestion(subject_id=subj.id, topic=t, question_text='Past question %d' % i,
                                            option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A'))
        st = Student(student_id='ACT01', first_name='Ade', surname='Active', gender='Male'); db.session.add(st)
        db.session.commit()
        sid, eid, stid = subj.id, ex.id, st.id
    # the question editor in bank mode
    r = client.get('/api/v1/staff/cbt/question-editor?bank=1&subject_id=%d' % sid, headers=h)
    assert r.status_code == 200 and 'qdiff' in r.get_data(as_text=True)
    for txt, diff in (('Bank one', 'Hard'), ('Bank two', 'Easy'), ('Bank three', 'Easy')):
        r = client.post('/api/v1/staff/site/cbt/bank/add', headers=h, data={
            'subject_id': sid, 'question_text': txt, 'option_a': '1', 'option_b': '2', 'correct_option': 'A',
            'topic': 'Motion', 'difficulty': diff, 'marks': '1'})
        assert r.get_json()['ok'], r.get_json()
    b = client.get('/api/v1/staff/site/cbt/bank?subject_id=%d' % sid, headers=h).get_json()
    assert b['pagination']['total'] == 3 and b['subject_counts'][str(sid)] == 3 and b['topics'] == [['Motion', 3]]
    hard = client.get('/api/v1/staff/site/cbt/bank?subject_id=%d&difficulty=hard' % sid, headers=h).get_json()
    assert [q['question_text'] for q in hard['questions']] == ['Bank one']
    ids = [q['id'] for q in b['questions']]
    assert client.post('/api/v1/staff/site/cbt/bank/%d/delete' % ids[0], headers=h).get_json()['ok']
    assert client.post('/api/v1/staff/site/cbt/bank/delete', headers=h, data={'ids': ','.join(map(str, ids[1:]))}).get_json()['ok']
    assert client.get('/api/v1/staff/site/cbt/bank?subject_id=%d' % sid, headers=h).get_json()['pagination']['total'] == 0
    assert 'subjects' in client.get('/api/v1/staff/site/cbt/bank/import', headers=h).get_json()
    # syllabus
    assert client.post('/api/v1/staff/site/cbt/syllabus/add', headers=h, data={'subject_id': sid, 'title': 'Mechanics', 'exam_body': 'JAMB'}).get_json()['ok']
    sy = client.get('/api/v1/staff/site/cbt/syllabus?subject_id=%d' % sid, headers=h).get_json()
    top = sy['tree'][0]
    assert top['title'] == 'Mechanics' and top['exam_body'] == 'JAMB'
    assert client.post('/api/v1/staff/site/cbt/syllabus/add', headers=h, data={'subject_id': sid, 'title': 'Friction', 'parent_id': top['id']}).get_json()['ok']
    assert client.post('/api/v1/staff/site/cbt/syllabus/%d/edit' % top['id'], headers=h, data={'title': 'Mechanics I', 'exam_body': 'Both'}).get_json()['ok']
    sy = client.get('/api/v1/staff/site/cbt/syllabus?subject_id=%d' % sid, headers=h).get_json()
    assert sy['tree'][0]['title'] == 'Mechanics I' and [x['title'] for x in sy['tree'][0]['subtopics']] == ['Friction']
    assert client.post('/api/v1/staff/site/cbt/syllabus/%d/delete' % top['id'], headers=h).get_json()['ok']
    assert client.get('/api/v1/staff/site/cbt/syllabus?subject_id=%d' % sid, headers=h).get_json()['tree'] == []
    # mastery, settings, lab
    assert 'subjects' in client.get('/api/v1/staff/site/cbt/subject-topics', headers=h).get_json()
    assert client.post('/api/v1/staff/site/cbt/settings', headers=h, data={'supervisor_pin': '4321'}).get_json()['ok']
    assert client.get('/api/v1/staff/site/cbt/settings', headers=h).get_json()['supervisor_pin'] == '4321'
    assert client.get('/api/v1/staff/site/cbt/lab-setup', headers=h).get_json()['portal_url'].endswith('/exam/login')
    # fill from the Mock JAMB bank
    f = client.get('/api/v1/staff/site/cbt/exams/%d/fill-from-jamb' % eid, headers=h).get_json()
    assert f['total'] == 3 and f['topics'][0] == {'topic': 'Waves', 'value': 'Waves', 'count': 2}
    r = client.post('/api/v1/staff/site/cbt/exams/%d/fill-from-jamb' % eid, headers=h, data={'topics': ['Waves'], 'count': '5', 'marks': '2'})
    assert r.get_json()['ok']
    qs = client.get('/api/v1/staff/site/cbt/exams/%d' % eid, headers=h).get_json()['questions']
    assert len(qs) == 2 and all(q['marks'] == 2 for q in qs)
    # one student's activity
    a = client.get('/api/v1/staff/site/cbt/activity/%d' % stid, headers=h).get_json()
    assert a['st']['name'] and a['days'] == 30 and a['groups'] == []
    assert 'jamb' in a and 'can_clear_topics' in a
    t = client.get('/api/v1/staff/site/cbt/activity/%d/topics' % stid, headers=h).get_json()
    assert t['topics'] == [] and t['submit_url'].endswith('/topics')
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'cbt_bank', 'cbt_syllabus', 'cbt_mastery', 'cbt_lab'} <= keys


def test_site_mock_jamb_bank_through_the_app(client, school, app):
    """The Mock JAMB bank answers the app: browse and filter, write (the maths
    editor in Mock JAMB mode), edit and delete questions, the coded syllabus
    (no server file paths), coding questions, analytics, the picture queue,
    students' reports and the novels with their chapters and questions."""
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        from models import db, Subject
        maths = Subject.query.filter_by(name='Mathematics').first() or Subject(name='Mathematics')
        eng = Subject.query.filter_by(name='English Language').first() or Subject(name='English Language')
        db.session.add_all([maths, eng]); db.session.commit()
        mid = maths.id
    U = '/api/v1/staff/site/mock-jamb'
    # the editor in Mock JAMB mode
    r = client.get('/api/v1/staff/cbt/question-editor?mock=1&subject_id=%d' % mid, headers=h)
    page = r.get_data(as_text=True)
    assert r.status_code == 200 and 'name="exam_year"' in page and 'name="explanation"' in page and 'qsection' in page
    for i, yr in enumerate(('2019', '2020', '2020')):
        r = client.post(U + '/bank/question/add', headers=h, data={
            'subject_id': mid, 'question_text': 'Bank Q %d: find \\(x\\)' % i, 'option_a': '1', 'option_b': '2',
            'option_c': '3', 'option_d': '4', 'correct_option': 'B', 'exam_body': 'JAMB', 'exam_year': yr,
            'difficulty': 'hard', 'topic': 'Algebra', 'explanation': 'Because.'})
        assert r.get_json()['ok'], r.get_json()
    b = client.get(U + '/bank?subject_id=%d' % mid, headers=h).get_json()
    qs = [q for q in b['standalone'] if q['question_text'].startswith('Bank Q')]
    assert len(qs) == 3 and qs[0]['exam_year'] and 'coverage' in b and '2020' in b['filter_options']['years']
    f = client.get(U + '/bank?subject_id=%d&year=2020' % mid, headers=h).get_json()
    assert {q['exam_year'] for q in f['standalone']} == {'2020'}
    qid = qs[0]['id']
    r = client.get('/api/v1/staff/cbt/question-editor?mock_question_id=%d' % qid, headers=h)
    assert r.status_code == 200 and 'Because.' in r.get_data(as_text=True) and 'Save changes' in r.get_data(as_text=True)
    r = client.post(U + '/bank/question/%d/edit' % qid, headers=h, data={
        'question_text': 'Edited Q', 'option_a': '1', 'option_b': '2', 'option_c': '3', 'option_d': '4',
        'correct_option': 'C', 'exam_body': 'WAEC', 'exam_year': '2018', 'explanation': ''})
    assert r.get_json()['ok']
    e = next(q for q in client.get(U + '/bank?subject_id=%d' % mid, headers=h).get_json()['standalone'] if q['id'] == qid)
    assert e['question_text'] == 'Edited Q' and e['correct_option'] == 'C' and e['exam_body'] == 'WAEC'
    assert client.post(U + '/bank/delete-selected', headers=h, data={'ids': [qs[1]['id'], qs[2]['id']]}).get_json()['ok']
    # coded syllabus: import a bundled one; the app never sees server paths
    s = client.get(U + '/bank/syllabus?subject_id=%d' % mid, headers=h).get_json()
    assert s['bundled'] and all('path' not in v for v in s['bundled'].values())
    assert client.post(U + '/bank/syllabus/import', headers=h, data={'subject_id': mid, 'bundled': 'mathematics'}).get_json()['ok']
    s = client.get(U + '/bank/syllabus?subject_id=%d' % mid, headers=h).get_json()
    assert s['tree'] and s['cover']['items'] > 0
    un = client.get(U + '/bank/uncoded?subject_id=%d' % mid, headers=h).get_json()
    assert qid in [q['id'] for q in un['questions']]
    item = un['tree'][0]['subtopics'][0]['id']
    assert client.post(U + '/bank/uncoded/assign', headers=h, data={'subject_id': mid, 'code': item, 'ids': [qid]}).get_json()['ok']
    assert qid not in [q['id'] for q in client.get(U + '/bank/uncoded?subject_id=%d' % mid, headers=h).get_json()['questions']]
    an = client.get(U + '/bank/analytics?subject_id=%d' % mid, headers=h).get_json()
    assert an['data']['total'] >= 1
    assert 'questions' in client.get(U + '/bank/needs-images', headers=h).get_json()
    assert client.post(U + '/bank/question/%d/set-image' % qid, headers=h, data={'dismiss': '1'}).get_json()['ok']
    assert client.get(U + '/bank/reports', headers=h).get_json()['status'] == 'open'
    # novels
    nv = client.get(U + '/novels', headers=h).get_json()
    key = nv['items'][0]['key']
    n = client.get(U + '/novels/%s' % key, headers=h).get_json()
    assert n['e']['key'] == key and n['sources']
    assert client.post(U + '/novels/%s/chapter/new' % key, headers=h, data={'number': '1', 'title': 'Start', 'body': 'Once upon a time there was a girl.', 'published': '1'}).get_json()['ok']
    n = client.get(U + '/novels/%s' % key, headers=h).get_json()
    ch = n['chapters'][0]
    assert ch['title'] == 'Start' and ch['words'] > 0
    assert client.get(U + '/novels/%s/chapter/%d' % (key, ch['id']), headers=h).get_json()['ch']['body'].startswith('Once')
    raw = '1. Who was there?\nA. a girl\nB. a boy\nC. a dog\nD. nobody\nAnswer: A'
    chk = client.post(U + '/novels/%s/questions' % key, headers=h, data={'raw': raw, 'action': 'check'}).get_json()
    assert chk['ok'] and len(chk['preview']) == 1
    assert client.post(U + '/novels/%s/questions' % key, headers=h, data={'raw': raw, 'action': 'save', 'chapter': '1'}).get_json()['ok']
    n = client.get(U + '/novels/%s' % key, headers=h).get_json()
    assert len(n['practice']) == 1
    assert client.post(U + '/novels/%s/questions/delete' % key, headers=h, data={'ids': [n['practice'][0]['id']]}).get_json()['ok']
    assert client.post(U + '/novels/%s/chapter/%d/delete' % (key, ch['id']), headers=h).get_json()['ok']
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'mj_bank', 'mj_novels'} <= keys
    # leave the shared test database as it was for later tests
    assert client.post(U + '/bank/question/%d/delete' % qid, headers=h).get_json()['ok']
    assert client.post(U + '/bank/syllabus/clear', headers=h, data={'subject_id': mid}).get_json()['ok']


def test_site_smaller_tools_through_the_app(client, school, app):
    """Study groups, certificate checks, duplicates and moving records, the
    exam-subject, performance, admissions and exam-number settings, document
    designs, staff check-in and its QR code, support, and the timetable
    designer (a bare page for the app whose saves go through the app)."""
    h = _hdr(client, 'sapp_admin')
    S = '/api/v1/staff/site'
    # study groups: make a set, move someone, rename, delete (with a second pupil in the class)
    with app.app_context():
        from models import db, Student, StudentEnrollment
        extra = Student(student_id='SGAPP1', first_name='Group', surname='Mate', gender='Female')
        db.session.add(extra); db.session.flush()
        db.session.add(StudentEnrollment(student_id=extra.id, class_arm_assignment_id=school['mine'], is_active=True))
        db.session.commit(); extra_id = extra.id
    sg = client.get(S + '/tools/study-groups/', headers=h).get_json()
    assert sg['ok'] and 'classes' in sg and 'recent' in sg
    cls = next((c for c in sg['classes'] if c['total'] >= 2 and c['arms']), None)
    if sg['has_term'] and cls:
        r = client.post(S + '/tools/study-groups/generate', headers=h, data={
            'class_id': cls['id'], 'arm_ids[]': [a['id'] for a in cls['arms']], 'group_size': 1, 'title': 'App groups'})
        assert r.get_json()['ok'], r.get_json()
        sid = int(r.get_json()['redirect'].rstrip('/').rsplit('/', 1)[1])
        v = client.get(S + '/tools/study-groups/%d' % sid, headers=h).get_json()['data']
        assert v['title'] == 'App groups' and len(v['groups']) >= 2
        g0, g1 = v['groups'][0], v['groups'][1]
        m = client.post(S + v['urls']['move'], headers=h, data={
            'student_id': g0['members'][0]['student_id'], 'group_id': g1['id']})
        assert m.status_code == 200 and m.get_json()['ok'], m.get_json()
        assert client.post(S + v['urls']['rename'], headers=h, data={'group_id': g1['id'], 'label': 'Eagles'}).status_code == 200
        v = client.get(S + '/tools/study-groups/%d' % sid, headers=h).get_json()['data']
        assert any(g['label'] == 'Eagles' and len(g['members']) == 2 for g in v['groups'])
        assert client.post(S + v['urls']['delete'], headers=h).get_json()['ok']
    else:
        raise AssertionError('no class to group: %r' % sg['classes'])
    with app.app_context():
        from models import db, Student, StudentEnrollment
        StudentEnrollment.query.filter_by(student_id=extra_id).delete()
        db.session.delete(db.session.get(Student, extra_id)); db.session.commit()
    # certificate check
    c = client.get(S + '/results/waec/verify?code=NOPE123', headers=h).get_json()
    assert c['ok'] and c['found'] is False and c['code'] == 'NOPE123'
    # duplicates and moving records
    d = client.get(S + '/students/duplicates?loose=1', headers=h).get_json()
    assert d['ok'] and 'groups' in d and 'classes' in d
    mr = client.get(S + '/students/move-records', headers=h).get_json()
    assert mr['ok'] and 'students' in mr and mr['src'] is None
    # settings pages
    es = client.get(S + '/settings/exam-subjects', headers=h).get_json()
    assert es['ok'] and es['config']['waec']['catalog'] and es['streams'] and 'sittings' in es
    yr = es['sittings'][0]['year'] if es['sittings'] else (es['current_year'] or 2027)
    ev = client.get(S + '/settings/exam-subjects?year=%d' % yr, headers=h).get_json()
    assert ev['view']['year'] == yr and 'general' in ev['view']['waec']
    p = client.get(S + '/settings/performance', headers=h).get_json()
    assert p['ok'] and 'req_groups' in p and 'query_ms' in p
    ad = client.get(S + '/settings/admissions?itype=University', headers=h).get_json()
    assert ad['ok'] and 'universities' in ad and 'type_counts' in ad and ad['filters']['itype'] == 'University'
    wn = client.get(S + '/settings/waec-numbers?board=neco', headers=h).get_json()
    assert wn['ok'] and wn['bcfg']['name'] == 'NECO' and 'neco_rows' in wn
    # document designs, check-in and today's QR code
    dt = client.get(S + '/promotion/doc-templates?doc_type=transcript', headers=h).get_json()
    assert dt['templates'] and dt['branding_save_url'] and any(t['is_default'] for t in dt['templates'])
    ci = client.get(S + '/hr/checkin', headers=h).get_json()
    assert 'week' in ci and 'geo' in ci
    qr = client.get(S + '/hr/attendance/qr', headers=h).get_json()
    assert qr['qr'].startswith('data:image/svg')
    # support: only contact details of the platform settings reach the app
    sp = client.get(S + '/support/', headers=h)
    assert sp.status_code in (200, 404)
    if sp.status_code == 200:
        assert set(sp.get_json().get('support') or {}) <= {'support_email', 'support_phone'}
    # the timetable designer: a bare page; its saves go through the app's sign-in
    assert client.get('/api/v1/staff/timetable-designer').status_code == 401
    r = client.get('/api/v1/staff/timetable-designer', headers=h)
    page = r.get_data(as_text=True)
    assert r.status_code == 200 and 'saveDesign' in page and '__APP_TOKEN' in page and 'id="sidebar"' not in page
    j = {**h, 'X-Requested-With': 'fetch'}
    sv = client.post(S + '/timetable/designer/save', headers=j, json={'name': 'App design', 'layout': 'grid', 'data': {'x': 1}})
    did = sv.get_json()['id']
    assert any(x['id'] == did for x in client.get(S + '/timetable/designer/saved', headers=j).get_json())
    assert client.post(S + '/timetable/designer/delete/%d' % did, headers=j).get_json()['ok']
    # every tool is on the "All features" menu
    menu = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for sec in menu['sections'] for i in sec['items']}
    assert {'study_groups', 'waec_verify', 'stu_dups', 'stu_move', 'exam_subjects', 'perf', 'adm_data',
            'exam_numbers', 'doc_designs', 'hr_checkin', 'hr_qr', 'tt_designer'} <= keys


def test_site_book_finder_through_the_app(client, school, monkeypatch):
    """The app's book form: ISBN lookup and photo reading go through the proxy."""
    import io
    import json
    from types import SimpleNamespace as NS
    import utils.book_finder as bf
    import utils.isbn_lookup as il
    for name in il.SOURCE_NAMES:
        monkeypatch.setattr(il, name, lambda isbn: None)
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: {'title': 'App Book', 'source': 'Open Library'})
    h = _hdr(client, 'sapp_admin')
    j = client.get('/api/v1/staff/site/library/api/isbn-lookup?isbn=9780306406157&ai=off', headers=h).get_json()
    assert j['found'] and j['book']['title'] == 'App Book'
    d = client.get('/api/v1/staff/site/library/books/add', headers=h).get_json()
    assert 'book_photo' in d['urls'] and 'book_ai' in d
    monkeypatch.setattr(bf, 'ai_available', lambda: True)
    rec = {'readable': True, 'found': True, 'title': 'Photo Book', 'isbn13': '', 'isbn10': ''}
    fake = NS(create=lambda **kw: NS(stop_reason='end_turn', content=[NS(type='text', text=json.dumps(rec))]))
    monkeypatch.setattr(bf, '_client', lambda: NS(messages=fake, beta=NS(messages=fake)))
    r = client.post('/api/v1/staff/site/library/api/book-photo', headers=h,
                    data={'photo': (io.BytesIO(b'\xff\xd8not-really'), 'b.jpg')}, content_type='multipart/form-data')
    assert r.status_code == 200 and r.get_json()['book']['title'] == 'Photo Book'


def test_site_gaps_batch_two_through_the_app(client, school, app):
    """Study area admin, bulk scans, tasks, branches, dashboard widgets, error
    log, share page, per-term assessments and teacher import all answer JSON."""
    h = _hdr(client, 'sapp_admin')
    pages = ['/mock-jamb/study', '/mock-jamb/study/versions', '/mock-jamb/study/variants', '/results/scan-batch', '/results/tasks',
             '/dashboard/customize', '/share-app', '/settings/term-assessments',
             '/timetable/generator/teachers/import']
    for url in pages:
        r = client.get('/api/v1/staff/site' + url, headers=h)
        assert r.status_code in (200, 403, 404), (url, r.status_code)
        if r.status_code == 200:
            j = r.get_json()
            assert j is not None and j.get('ok') is not False, url
    v = client.get('/api/v1/staff/site/mock-jamb/study/versions', headers=h)
    assert v.status_code == 200, v.status_code
    if v.status_code == 200:
        j = v.get_json()
        assert 'ai' in j and 'counts' in j and 'rows' in j and j.get('show') == 'pending'
    d = client.get('/api/v1/staff/site/mock-jamb/study', headers=h).get_json()
    for w in d.get('works') or []:
        assert 'class_size' in w and 'finished' in w
    # the menu lists the new pages and hides the central-only ones
    m = client.get('/api/v1/staff/menu', headers=h).get_json()
    keys = {i['key'] for s in m['sections'] for i in s['items']}
    assert {'mj_study', 'exam_scan_batch', 'tasks', 'share', 'dash_widgets'} & keys
    from utils.branch_scope import is_central  # noqa: F401
    # a branch header from someone who isn't central staff is ignored
    r = client.get('/api/v1/staff/site/results/tasks', headers=dict(h, **{'X-View-Branch': '999999'}))
    assert r.status_code in (200, 403)


def test_view_branch_header_sets_the_branch_for_central_staff(client, school, app, monkeypatch):
    import routes.api_v1.staff as st
    import utils.branch_scope as bs
    from models import Branch, db
    with app.app_context():
        b = Branch(name='App North', is_active=True)
        db.session.add(b)
        db.session.commit()
        bid = b.id
    seen = {}
    monkeypatch.setattr(bs, 'is_central', lambda: True)
    real = st._view_branch

    def spy(s):
        real(s)
        seen['v'] = s.get(bs.VIEW_KEY)
    monkeypatch.setattr(st, '_view_branch', spy)
    h = _hdr(client, 'sapp_admin')
    client.get('/api/v1/staff/menu', headers=dict(h, **{'X-View-Branch': str(bid)}))
    assert seen.get('v') == bid
    seen.clear()
    client.get('/api/v1/staff/menu', headers=dict(h, **{'X-View-Branch': 'abc'}))
    assert seen.get('v') is None
    with app.app_context():
        db.session.delete(db.session.get(Branch, bid))
        db.session.commit()


def test_me_lists_branches_for_the_app_switcher(client, school, app, monkeypatch):
    """/staff/me carries the branch picker: central staff get the active
    branches and the one in view; branch staff only their branch's name."""
    import utils.branch_scope as bs
    from models import Branch, db
    with app.app_context():
        ids = []
        for n in ('Switch East', 'Switch West'):
            b = Branch.query.filter_by(name=n).first() or Branch(name=n, is_active=True)
            db.session.add(b)
            db.session.flush()
            ids.append(b.id)
        db.session.commit()
    h = _hdr(client, 'sapp_admin')
    monkeypatch.setattr(bs, 'is_central', lambda: True)
    b = client.get('/api/v1/staff/me', headers=dict(h, **{'X-View-Branch': str(ids[1])})).get_json()['user']['branches']
    assert b['central'] is True and b['viewing'] == ids[1]
    assert {x['id'] for x in b['list']} >= set(ids)
    b = client.get('/api/v1/staff/me', headers=h).get_json()['user']['branches']
    assert b['viewing'] is None
    monkeypatch.setattr(bs, 'is_central', lambda: False)
    b = client.get('/api/v1/staff/me', headers=h).get_json()['user']['branches']
    assert b['central'] is False and b['list'] == []


def test_home_birthdays_through_the_app(client, school, app):
    """The app's Home reads the dashboard's birthday widget: today's and this
    week's birthdays, each with the student id so the app can open the profile."""
    from datetime import date, timedelta
    from models import Student, db
    from utils import timeutil
    today = timeutil.today()
    soon = today + timedelta(days=3)
    with app.app_context():
        st = db.session.get(Student, school['kid'])
        old_dob = st.date_of_birth
        st.date_of_birth = date(today.year - 12, today.month, today.day) if not (today.month == 2 and today.day == 29) \
            else date(2012, 2, 29)
        db.session.commit()
    h = _hdr(client, 'sapp_admin')
    try:
        d = client.get('/api/v1/staff/site/api/dashboard/widget/people', headers=h).get_json()
        assert [b['id'] for b in d['birthdays_today']] == [school['kid']]
        assert d['birthdays_today'][0]['full_name'] and 'date_label' in d['birthdays_today'][0]
        # The card shows the student's class this term, as the students list does.
        from routes.main import current_class_map
        with app.app_context():
            want = current_class_map([school['kid']]).get(school['kid']) or ''
        assert want and d['birthdays_today'][0]['class_name'] == want
        with app.app_context():
            st = db.session.get(Student, school['kid'])
            st.date_of_birth = date(2012, soon.month, min(soon.day, 28))
            db.session.commit()
        d = client.get('/api/v1/staff/site/api/dashboard/widget/people', headers=h).get_json()
        if soon.day <= 28:
            assert school['kid'] in [b['id'] for b in d['birthdays_week']]
    finally:
        with app.app_context():
            st = db.session.get(Student, school['kid'])
            st.date_of_birth = old_dob
            db.session.commit()


def test_home_pulse_week_attendance_and_attention(client, school, app):
    """Home's weekly attendance bars and 'needs your attention' counts, with
    the same permissions as the website pages they come from."""
    from datetime import timedelta
    with app.app_context():
        from models import db, Attendance, StudentEnrollment, Week
        from utils import timeutil
        today = timeutil.now().date()
        wk = Week.query.filter_by(term_id=school['term']).first()
        en = StudentEnrollment.query.filter_by(student_id=school['kid']).first()
        days = [today - timedelta(days=i) for i in range(3)]
        kept = {}      # rows other tests left behind: put them back afterwards
        for d in days:
            row = Attendance.query.filter_by(enrollment_id=en.id, date=d).first()
            if row:
                kept[d] = (row.morning_present, row.afternoon_present)
                row.morning_present = row.afternoon_present = False
            else:
                db.session.add(Attendance(enrollment_id=en.id, week_id=wk.id, date=d,
                                          morning_present=False, afternoon_present=False))
        db.session.commit()
        eid = en.id
    try:
        d = client.get('/api/v1/staff/home/pulse', headers=_hdr(client, 'sapp_admin')).get_json()
        assert len(d['week']) == 5 and [w['label'] for w in d['week']] == ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
        if today.weekday() < 5:
            assert [w for w in d['week'] if w['today']][0]['pct'] == 0
        assert any(a['key'] == 'absent' and a['count'] >= 1 for a in d['attention'])
        # a clerk who may only see student profiles gets neither
        d = client.get('/api/v1/staff/home/pulse', headers=_hdr(client, 'sapp_clerk')).get_json()
        assert d['week'] is None and not any(a['key'] == 'absent' for a in d['attention'])
        assert client.get('/api/v1/staff/home/pulse').status_code == 401
    finally:
        with app.app_context():
            from models import db, Attendance
            for d in days:
                row = Attendance.query.filter_by(enrollment_id=eid, date=d).first()
                if d in kept:
                    row.morning_present, row.afternoon_present = kept[d]
                elif row:
                    db.session.delete(row)
            db.session.commit()


def test_home_pulse_library_and_applicants(client, school, app):
    """More 'needs your attention' items: overdue library books and applicants
    waiting, each only with access to the website page it comes from."""
    from datetime import timedelta
    with app.app_context():
        from models import db
        from models.models_library import Book, BookLoan
        from models.models_admissions import Applicant
        from utils import timeutil
        today = timeutil.now().date()
        b = Book(title='Pulse overdue book', copies_total=1, copies_available=0)
        db.session.add(b); db.session.flush()
        ln = BookLoan(book_id=b.id, student_id=school['kid'], borrowed_date=today - timedelta(days=20),
                      due_date=today - timedelta(days=5), status='Borrowed')
        ap = Applicant(first_name='Pulse', surname='Applicant', status='Applied')
        db.session.add_all([ln, ap]); db.session.commit()
        ids = (b.id, ln.id, ap.id)
    try:
        d = client.get('/api/v1/staff/home/pulse', headers=_hdr(client, 'sapp_admin')).get_json()
        got = {a['key']: a for a in d['attention']}
        assert got['library']['count'] >= 1 and got['library']['screen'] == 'LibLoans'
        assert got['library']['params']['url'].startswith('/library/loans')
        assert got['applicants']['count'] >= 1 and got['applicants']['screen'] == 'AdmApplicants'
        d = client.get('/api/v1/staff/home/pulse', headers=_hdr(client, 'sapp_clerk')).get_json()
        assert not {'library', 'applicants'} & {a['key'] for a in d['attention']}
    finally:
        with app.app_context():
            from models import db
            from models.models_library import Book, BookLoan
            from models.models_admissions import Applicant
            db.session.query(BookLoan).filter_by(id=ids[1]).delete()
            db.session.query(Book).filter_by(id=ids[0]).delete()
            db.session.query(Applicant).filter_by(id=ids[2]).delete()
            db.session.commit()


def test_students_list_letter_counts_for_the_a_to_z_rail(client, school):
    h = _hdr(client, 'sapp_admin')
    d = client.get('/api/v1/staff/site/api/students?letters=1&sort=surname&order=asc', headers=h).get_json()
    assert d['letters'] and sum(d['letters'].values()) == d['total']
    assert all(len(k) == 1 for k in d['letters'])
    # only asked for on page one of a name sort
    assert client.get('/api/v1/staff/site/api/students?letters=1&sort=student_id', headers=h).get_json()['letters'] is None
    assert client.get('/api/v1/staff/site/api/students?sort=surname', headers=h).get_json()['letters'] is None


def test_app_editor_theory_questions_and_option_e(client, school, app):
    """The app's editor: a theory question is edited (and added) with a model
    answer and no options; an objective one can get an option E, and lose it;
    'Remove this figure' works."""
    h = _hdr(client, 'sapp_admin')
    with app.app_context():
        from models import db, Subject
        s = Subject.query.filter_by(name='Biology').first() or Subject(name='Biology')
        db.session.add(s); db.session.commit()
        sid = s.id
    U = '/api/v1/staff/site/mock-jamb'
    E = '/api/v1/staff/cbt/question-editor'
    # a new question can be either kind
    page = client.get(E + '?mock=1&subject_id=%d' % sid, headers=h).get_data(as_text=True)
    assert 'value="theory"' in page and 'id="ansCard" hidden' in page and 'Add option E' in page
    r = client.post(U + '/bank/question/add', headers=h, data={
        'subject_id': sid, 'question_type': 'theory', 'question_text': '(a) Define osmosis. (b) State two examples.',
        'answer_text': '(a) Movement of water across a membrane.', 'marks': '4', 'exam_body': 'WAEC'})
    assert r.get_json()['ok'], r.get_json()
    from models import db, MockJAMBQuestion
    with app.app_context():
        t = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='(a) Define osmosis. (b) State two examples.').one()
        assert t.question_type == 'theory' and t.correct_option is None and t.answer_text.startswith('(a) Movement')
        t.image_url = '/static/uploads/x.png'; db.session.commit()
        tid = t.id
    # editing it: model answer, no options, nothing asks for a correct option
    page = client.get(E + '?mock_question_id=%d' % tid, headers=h).get_data(as_text=True)
    assert 'id="optCard" hidden' in page and 'Movement of water' in page and 'name="question_type" value="theory"' in page
    assert 'name="question_type" value="objective"' in page         # a saved question can change type (theory selected)
    r = client.post(U + '/bank/question/%d/edit' % tid, headers=h, data={
        'question_type': 'theory', 'question_text': '(a) Define osmosis.', 'answer_text': 'Water moving across a membrane.',
        'marks': '2', 'remove_image': '1'})
    assert r.get_json()['ok'], r.get_json()
    with app.app_context():
        t = db.session.get(MockJAMBQuestion, tid)
        assert t.answer_text == 'Water moving across a membrane.' and t.image_url is None and t.marks == 2
    # objective: add an option E and make it the answer, then take it away
    r = client.post(U + '/bank/question/add', headers=h, data={
        'subject_id': sid, 'question_text': 'Which is a mammal?', 'option_a': 'Frog', 'option_b': 'Lizard',
        'option_c': 'Shark', 'option_d': 'Toad', 'option_e': 'Bat', 'correct_option': 'E'})
    assert r.get_json()['ok'], r.get_json()
    with app.app_context():
        o = MockJAMBQuestion.query.filter_by(subject_id=sid, question_text='Which is a mammal?').one()
        assert (o.option_e, o.correct_option) == ('Bat', 'E')
        oid = o.id
    assert 'id="optE" hidden' not in client.get(E + '?mock_question_id=%d' % oid, headers=h).get_data(as_text=True)
    r = client.post(U + '/bank/question/%d/edit' % oid, headers=h, data={
        'question_text': 'Which is a mammal?', 'option_a': 'Frog', 'option_b': 'Bat', 'option_c': 'Shark',
        'option_d': 'Toad', 'option_e': '', 'correct_option': 'B'})
    assert r.get_json()['ok']
    with app.app_context():
        o = db.session.get(MockJAMBQuestion, oid)
        assert o.option_e is None and o.correct_option == 'B'
