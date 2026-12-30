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
