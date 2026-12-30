"""App problem reports: phones send errors (no personal data), staff see them
on CBT → App problems, the same error is counted once, and fixed ones come back
if they happen again."""
from models import db, AppErrorReport
from utils import app_errors
from tests.conftest import auth_csrf


def _rep(**kw):
    d = {'app': 'student', 'message': 'TypeError: undefined is not an object (evaluating \'x.items\')',
         'stack': 'TypeError: boom\n    at render (index.bundle:12:345)', 'screen': 'Progress',
         'app_version': '1.4.0', 'platform': 'android', 'os_version': '29', 'device': 'Tecno Spark 8'}
    d.update(kw)
    return d


def test_reports_are_scrubbed_grouped_and_listed(app, auth_client):
    c = app.test_client()
    app_errors._hits.clear()
    r = c.post('/api/v1/app-errors', json={'reports': [
        _rep(),
        _rep(device='Samsung Galaxy A10'),                                  # same problem, another phone
        _rep(app='staff', fatal=True, screen='Students<script>',
             message='Failed for ada.obi@example.com on 08031234567 with Bearer abcdef1234567890xyz',
             stack='at https://school.test/api/v1/x?token=SECRET123 line 9'),
    ]})
    assert r.status_code == 200 and r.get_json()['saved'] == 3
    with app.app_context():
        rows = AppErrorReport.query.order_by(AppErrorReport.id).all()
        assert len(rows) == 2
        a, b = rows
        assert a.count == 2 and a.phones == 'Tecno Spark 8, Samsung Galaxy A10' and a.kind == 'error'
        assert b.app == 'staff' and b.kind == 'crash' and b.screen == 'Studentsscript'
        for text in (b.message, b.stack):
            assert 'example.com' not in text and '08031234567' not in text
            assert 'abcdef1234567890xyz' not in text and 'SECRET123' not in text
    page = auth_client.get('/cbt/app-problems')
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert 'Tecno Spark 8, Samsung Galaxy A10' in html and 'Crash' in html and '[email]' in html
    assert html.count('class="rs-btn sm ghost ap-copy"') == 2 and 'PHONE:' in html and 'TRACE:' in html   # one Copy per problem
    assert 'Staff app' in auth_client.get('/cbt/app-problems?app=staff').get_data(as_text=True)
    # mark fixed → leaves the open list; the same error again → back
    with app.app_context():
        rid = AppErrorReport.query.filter_by(app='student').first().id
    auth_client.post('/cbt/app-problems', data={'id': rid, 'action': 'fixed', '_csrf_token': auth_csrf(auth_client)})
    with app.app_context():
        assert db.session.get(AppErrorReport, rid).resolved_at is not None
        assert rid not in [x.id for x in app_errors.recent('open')]
    c.post('/api/v1/app-errors', json=_rep())
    with app.app_context():
        row = db.session.get(AppErrorReport, rid)
        assert row.resolved_at is None and row.count == 3
    auth_client.post('/cbt/app-problems', data={'action': 'fix_all', '_csrf_token': auth_csrf(auth_client)})
    with app.app_context():
        assert app_errors.recent('open') == []


def test_report_endpoint_limits(app):
    c = app.test_client()
    app_errors._hits.clear()
    assert c.post('/api/v1/app-errors', data='x' * 20000, content_type='application/json').status_code == 413
    assert c.post('/api/v1/app-errors', data='nonsense', content_type='application/json').get_json()['saved'] == 0
    for _ in range(app_errors.PER_HOUR - 1):          # + the one above = the hourly limit
        c.post('/api/v1/app-errors', json={})
    assert c.post('/api/v1/app-errors', json=_rep(message='late')).status_code == 429
    app_errors._hits.clear()


def test_problem_page_is_admin_only(app, client):
    assert client.get('/cbt/app-problems').status_code in (302, 403)
