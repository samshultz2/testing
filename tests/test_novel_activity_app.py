"""The staff app's student activity screen gets how far the student is in the novel."""
import time
from tests.test_english_revision import eng  # noqa: F401
from tests.test_novel_library import novel  # noqa: F401
from tests.test_api_v1_staff_site import _hdr
from tests.test_api_v1_staff import school  # noqa: F401
from utils import novel_reading


def test_staff_app_gets_the_novel_progress(app, client, school, eng):
    now = int(time.time() * 1000)
    with app.app_context():
        novel_reading.merge(eng['stid'], eng['novel_id'], {'chapters': {'3': {'pct': 0.4, 'at': now}},
                                                           'last': {'chapter': 3, 'pct': 0.4, 'at': now}})
    a = client.get('/api/v1/staff/site/cbt/activity/%d' % eng['stid'], headers=_hdr(client, 'sapp_admin')).get_json()
    assert a['novel']['place']['chapter'] == 3 and isinstance(a['novel']['place']['at'], str)


def test_novel_card_counts_what_the_student_read_in_the_app(app, client, school, eng):  # noqa: F811
    """Read in the student app (chapter 1 finished, half of chapter 2, 12 minutes
    today): every line of the activity card follows, on the website and in the staff app."""
    from tests.test_api_v1_study_more import _tok
    from utils import timeutil
    tok = _tok(app, client, eng['stid'])
    now = int(time.time() * 1000)
    today = timeutil.today().isoformat()
    r = client.post('/api/v1/study/novel/reading', headers={'Authorization': 'Bearer ' + tok}, json={
        'chapters': {'1': {'pct': 1, 'done': True, 'at': now}, '2': {'pct': 0.5, 'at': now}},
        'last': {'chapter': 2, 'pct': 0.5, 'at': now}, 'add_seconds': {today: 12 * 60}})
    assert r.status_code == 200, r.get_data(as_text=True)
    a = client.get('/api/v1/staff/site/cbt/activity/%d' % eng['stid'], headers=_hdr(client, 'sapp_admin')).get_json()['novel']
    assert a['total'] == 7 and a['finished'] == 1 and a['started']
    assert a['overall'] == round(150 / 7)                                   # 100% + 50% over 7 chapters
    assert a['place']['chapter'] == 2 and a['place']['pct'] == 50
    assert a['today_minutes'] == 12 and a['minutes_week'] == 12
    assert [c['pct'] for c in a['chapters'][:3]] == [100, 50, 0] and a['chapters'][0]['done']
    assert a['week'] and a['week'][0]['number'] == 1 and a['week'][0]['read']   # this week's plan sees chapter 1 read
    # a second phone sync adds time, it doesn't replace it
    client.post('/api/v1/study/novel/reading', headers={'Authorization': 'Bearer ' + tok}, json={'add_seconds': {today: 3 * 60}})
    a = client.get('/api/v1/staff/site/cbt/activity/%d' % eng['stid'], headers=_hdr(client, 'sapp_admin')).get_json()['novel']
    assert a['today_minutes'] == 15
