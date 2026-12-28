"""Advanced notices: safe formatting and maths, pictures and files by signed
link, who it is for (classes, arms, JAMB students), posting time, seen-by and
replies — on the website, the student portal, the parent portal and the app."""
import io
import json
import uuid
from datetime import timedelta

from tests.test_api_v1_auth import _h, _login, student  # noqa: F401  (fixture)
from tests.test_comms_react import _admin, _ptoken


def _fetch():
    return {'X-Requested-With': 'fetch'}


# ------------------------------------------------------------------ text ---

def test_body_html_formats_safely_and_keeps_maths():
    from utils.announcements import body_html, plain, title_html
    html = str(body_html('## Exams\nBring **pens**, *rulers* and _ink_.\n- Maths \\( x^2 + 1 \\)\n- English\n\n'
                         '[Timetable](https://example.com/t) <script>alert(1)</script> 2 * 3 * 4'))
    assert '<h4>Exams</h4>' in html and '<b>pens</b>' in html and '<b>rulers</b>' in html and '<i>ink</i>' in html
    assert '<ul><li>Maths \\( x^2 + 1 \\)</li><li>English</li></ul>' in html
    assert '<a href="https://example.com/t" target="_blank" rel="noopener noreferrer nofollow">Timetable</a>' in html
    assert '<script>' not in html and '&lt;script&gt;' in html
    assert '2 * 3 * 4' in html                         # lone stars are not marks
    # a message pasted from WhatsApp: *bold*, _italic_, ~struck~, • lists
    wa = str(body_html('🚨 *JAMB 2027: 60 QUESTIONS* 🚨\n\n*SECTION A (25 questions)*\n'
                       '• 1 reading text (*Wounds to Wings* by Samuel Adekoya) – 10 questions\n'
                       '• Vowels – 2 questions\n\n_Note:_ ~old novel~ ~~The Lekki Headmaster~~'))
    assert '<p>🚨 <b>JAMB 2027: 60 QUESTIONS</b> 🚨</p>' in wa and '<p><b>SECTION A (25 questions)</b></p>' in wa
    assert '<li>1 reading text (<b>Wounds to Wings</b> by Samuel Adekoya) – 10 questions</li><li>Vowels – 2 questions</li>' in wa
    assert '<i>Note:</i> <s>old novel</s> <s>The Lekki Headmaster</s>' in wa
    assert plain('*Bold* _it_ ~gone~ **two** \\( a_1 \\)') == 'Bold it gone two a₁'
    # underscores in a link are not italics
    assert 'href="https://x.org/a_b_c"' in str(body_html('[see](https://x.org/a_b_c) and _this_'))
    # maths with * or _ inside is left exactly as typed
    assert '\\( a_1 * b_2 \\)' in str(body_html('Work out \\( a_1 * b_2 \\) now'))
    # javascript: links are never made
    assert 'href' not in str(body_html('[x](javascript:alert(1))'))
    # tables
    t = str(body_html('Times:\n\\begin{tabular}{|l|l|}\\hline Day & Time \\\\ \\hline Mon & 8:00 \\\\ \\hline\\end{tabular}'))
    assert '<table' in t and 'Mon' in t
    assert str(title_html('<b>Area \\( \\pi r^2 \\)')) == '&lt;b&gt;Area \\( \\pi r^2 \\)'
    # the title takes the same marks as the text, WhatsApp or web style
    t = str(title_html('🚨 *JAMB 2027:* _60_ ENGLISH ~old~ **QUESTIONS** \\( a_1 * b_2 \\) [x](https://e.org)'))
    assert t == ('🚨 <b>JAMB 2027:</b> <i>60</i> ENGLISH <s>old</s> <b>QUESTIONS</b> \\( a_1 * b_2 \\) [x](https://e.org)')
    assert plain('🚨 *JAMB 2027:* _60_ ~old~') == '🚨 JAMB 2027: 60 old'
    p = plain('**Bring** \\( x^2 + 1 \\) and [form](https://a.b/c)')
    assert p == 'Bring x² + 1 and form'


# ------------------------------------------------------ students and app ---

def _class_of(app, sid):
    from models import db, StudentEnrollment, ClassArmAssignment
    with app.app_context():
        enr = StudentEnrollment.query.filter_by(student_id=sid).first()
        caa = db.session.get(ClassArmAssignment, enr.class_arm_assignment_id)
        return caa.class_id, caa.arm_id


def _ann(app, **kw):
    from models import db, Announcement
    with app.app_context():
        a = Announcement(**{'audience': 'Students', 'category': 'Info', **kw})
        db.session.add(a)
        db.session.commit()
        return a.id


def test_app_notices_follow_class_jamb_and_posting_time(app, client, student):  # noqa: F811
    from utils import timeutil
    cid, aid = _class_of(app, student['id'])
    tag = uuid.uuid4().hex[:5]
    mine = _ann(app, title='Mine ' + tag, body='**Bold** \\( x^2 \\)', targets=json.dumps(['c%d' % cid]))
    arm = _ann(app, title='Arm ' + tag, targets=json.dumps(['c%da%d' % (cid, aid)]))
    other = _ann(app, title='Other ' + tag, targets=json.dumps(['c%d' % (cid + 9999)]))
    jamb = _ann(app, title='Jamb ' + tag, jamb_only=True)
    later = _ann(app, title='Later ' + tag, post_at=timeutil.now() + timedelta(hours=3))
    tok = _login(client, student).get_json()['token']
    ns = client.get('/api/v1/notices', headers=_h(tok)).get_json()['notices']
    got = {n['id']: n for n in ns}
    assert mine in got and arm in got
    assert other not in got and jamb not in got and later not in got
    n = got[mine]
    assert n['title'] == 'Mine ' + tag and n['body'] == 'Bold x²'        # older apps: plain text
    assert '<b>Bold</b>' in n['html'] and '\\( x^2 \\)' in n['html'] and n['seen'] is False
    # a student who writes JAMB sees the JAMB notice
    from models import db, Student
    with app.app_context():
        db.session.get(Student, student['id']).jamb_subjects = 'English, Mathematics, Physics, Chemistry'
        db.session.commit()
    ids = [n['id'] for n in client.get('/api/v1/notices', headers=_h(tok)).get_json()['notices']]
    assert jamb in ids
    # seen: only notices that are for the student count
    r = client.post('/api/v1/notices/seen', headers=_h(tok), json={'ids': [mine, other]}).get_json()
    assert r['marked'] == 1
    ns = client.get('/api/v1/notices', headers=_h(tok)).get_json()['notices']
    assert next(x for x in ns if x['id'] == mine)['seen'] is True


def test_students_only_read_and_seen_report(app, client, student):  # noqa: F811
    """Students (and parents) only read notices: no reply buttons, no reply
    route. Staff see who has opened a notice and staff answers."""
    nid = _ann(app, title='Trip ' + uuid.uuid4().hex[:5], audience='All', reply_kind='attend')
    tok = _login(client, student).get_json()['token']
    n = next(x for x in client.get('/api/v1/notices', headers=_h(tok)).get_json()['notices'] if x['id'] == nid)
    assert n['reply_options'] == [] and n['reply_kind'] == ''
    assert client.post('/api/v1/notices/%d/reply' % nid, headers=_h(tok), json={'answer': 'attend'}).status_code in (404, 405)
    admin = _admin(app)
    rep = admin.get('/communication/announcements/%d/report' % nid).get_json()
    assert rep['ok'] and rep['total'] >= 1 and rep['seen'] == 0
    assert any(x['id'] == student['id'] for x in rep['not_seen'])
    client.post('/api/v1/notices/seen', headers=_h(tok), json={'ids': [nid]})
    rep = admin.get('/communication/announcements/%d/report' % nid).get_json()
    assert rep['seen'] == 1 and not any(x['id'] == student['id'] for x in rep['not_seen'])
    d = admin.get('/communication/announcements', headers={'Accept': 'application/json', **_fetch()}).get_json()
    row = next(x for x in d['items'] if x['id'] == nid)
    assert row['seen_count'] == 1 and [o['value'] for o in row['reply_options']] == ['attend', 'maybe', 'no']


# --------------------------------------------------------- staff website ---

def _png(color=(200, 30, 30), size=(2400, 1800)):
    from PIL import Image
    buf = io.BytesIO()
    Image.new('RGB', size, color).save(buf, 'PNG')
    buf.seek(0)
    return buf


def test_staff_post_with_pictures_files_classes_and_schedule(app, client, student):  # noqa: F811
    from models import db, Announcement, CommAttachment
    admin = _admin(app)
    tok = _ptoken(admin)
    up = admin.post('/communication/attachments', headers=_fetch(),
                    data={'file': (_png(), 'photo.png'), 'kind': 'picture', '_csrf_token': tok},
                    content_type='multipart/form-data').get_json()
    assert up['ok'] and up['attachment']['view_url'].startswith('/communication/f/')
    with app.app_context():
        att = db.session.get(CommAttachment, up['attachment']['id'])
        assert att.size < 600 * 1024 and att.content_type in ('image/jpeg', 'image/png')
    bad = admin.post('/communication/attachments', headers=_fetch(),
                     data={'file': (io.BytesIO(b'not a picture'), 'x.txt'), 'kind': 'picture', '_csrf_token': tok},
                     content_type='multipart/form-data')
    assert bad.status_code == 400
    doc = admin.post('/communication/attachments', headers=_fetch(),
                     data={'file': (io.BytesIO(b'%PDF-1.4 test'), 'list.pdf'), '_csrf_token': tok},
                     content_type='multipart/form-data').get_json()
    cid, _ = _class_of(app, student['id'])
    title = 'Gallery ' + uuid.uuid4().hex[:5]
    r = admin.post('/communication/announcements/add', headers=_fetch(), data={
        'title': title, 'body': 'Look \\( a^2 \\)', 'audience': 'Students', 'category': 'Event',
        'picture_ids': str(up['attachment']['id']), 'file_ids': str(doc['attachment']['id']),
        'targets': 'c%d,bad,c%d' % (cid, cid), '_csrf_token': tok}).get_json()
    assert r['ok']
    with app.app_context():
        a = Announcement.query.filter_by(title=title).one()
        assert json.loads(a.targets) == ['c%d' % cid] and a.notified_at
    stok = _login(client, student).get_json()['token']
    n = next(x for x in client.get('/api/v1/notices', headers=_h(stok)).get_json()['notices'] if x['title'] == title)
    assert len(n['pictures']) == 1 and n['files'][0]['name'] == 'list.pdf'
    # the signed link opens without a sign-in; a changed one does not
    pic = app.test_client().get(n['pictures'][0]['url'])
    assert pic.status_code == 200 and pic.mimetype.startswith('image/')
    assert app.test_client().get(n['pictures'][0]['url'][:-3] + 'abc').status_code == 404
    f = app.test_client().get(n['files'][0]['url'])
    assert f.status_code == 200 and 'attachment' in f.headers.get('Content-Disposition', '')

    # scheduled: saved, hidden, then notified by the minute job
    later = 'Later ' + uuid.uuid4().hex[:5]
    from utils import timeutil
    when = (timeutil.now() + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M')
    r = admin.post('/communication/announcements/add', headers=_fetch(), data={
        'title': later, 'audience': 'All', 'post_at': when, '_csrf_token': tok}).get_json()
    assert r['ok'] and 'posts on' in r['message']
    assert later not in [x['title'] for x in client.get('/api/v1/notices', headers=_h(stok)).get_json()['notices']]
    from utils.announcements import run_due
    with app.app_context():
        a = Announcement.query.filter_by(title=later).one()
        assert a.notified_at is None and not a.is_active
        a.post_at = timeutil.now() - timedelta(minutes=1)
        db.session.commit()
        assert run_due() >= 1
        assert Announcement.query.filter_by(title=later).one().notified_at is not None
    assert later in [x['title'] for x in client.get('/api/v1/notices', headers=_h(stok)).get_json()['notices']]


def test_preview_and_staff_reply(app):
    admin = _admin(app)
    tok = _ptoken(admin)
    p = admin.post('/communication/announcements/preview', headers=_fetch(),
                   data={'title': 'Area \\( \\pi r^2 \\)', 'body': '- one\n- two', '_csrf_token': tok}).get_json()
    assert p['ok'] and '<ul><li>one</li><li>two</li></ul>' in p['html'] and p['title_plain'] == 'Area π r²'
    nid = _ann(app, title='Meeting ' + uuid.uuid4().hex[:5], audience='Staff', reply_kind='yesno')
    r = admin.post('/communication/announcements/%d/reply' % nid, headers=_fetch(),
                   data={'answer': 'yes', '_csrf_token': tok}).get_json()
    assert r['ok']
    rep = admin.get('/communication/announcements/%d/report' % nid).get_json()
    assert rep['total'] == 0 and rep['answers'][0]['who'] == 'staff' and rep['answers'][0]['answer'] == 'Yes'


# ------------------------------------------------------- student portal ---

def test_student_portal_notices_page(app, student):  # noqa: F811
    nid = _ann(app, title='Portal ' + uuid.uuid4().hex[:5], body='Hello **there**', reply_kind='yesno')
    c = app.test_client()
    with c.session_transaction() as s:
        s['cbt_student_id'] = student['id']
    home = c.get('/exam/').get_data(as_text=True)
    assert 'School notices' in home and 'new' in home
    html = c.get('/exam/notices').get_data(as_text=True)
    assert 'Hello <b>there</b>' in html and 'mathjax-setup.js' in html
    from models import AnnouncementSeen
    with app.app_context():
        assert AnnouncementSeen.query.filter_by(announcement_id=nid, student_id=student['id']).first()
    assert 'name="answer"' not in html                 # read only
    assert c.post('/exam/notices/%d/reply' % nid, data={'answer': 'no'}).status_code in (400, 404, 405)
