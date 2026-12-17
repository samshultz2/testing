import base64, io
from config import Config
from models import db, Student, StudentPhoto
from tests.conftest import login_token


def _png_data_url():
    from PIL import Image
    im = Image.new('RGB', (300, 380), (40, 120, 90))
    buf = io.BytesIO(); im.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def _csrf(c):
    with c.session_transaction() as sess:
        sess['_csrf_token'] = 'a' * 64
    return 'a' * 64


def _admin(app):
    c = app.test_client()
    tok = login_token(c)
    c.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': tok})
    return c


def test_photo_upload_store_serve_and_on_id_card(app):
    with app.app_context():
        s = Student(student_id='PIC001', first_name='Ada', surname='Okoro',
                    gender='Female', is_active=True)
        db.session.add(s); db.session.commit()
        sid = s.id
    c = _admin(app)
    tok = _csrf(c)
    r = c.post(f'/students/{sid}/edit',
               data={'_csrf_token': tok, 'form_complete': '1', 'first_name': 'Ada', 'surname': 'Okoro',
                     'gender': 'Female', 'photo': _png_data_url()},
               headers={'X-Requested-With': 'fetch'})
    assert r.status_code == 200, r.status_code
    with app.app_context():
        row = StudentPhoto.query.filter_by(student_id=sid).first()
        assert row is not None and row.data and row.mime == 'image/jpeg'
    rp = c.get(f'/students/{sid}/photo')
    assert rp.status_code == 200 and rp.data[:3] == b'\xff\xd8\xff'
    import fitz
    rc = c.get(f'/students/{sid}/id-card')
    assert rc.status_code == 200 and rc.data[:4] == b'%PDF'
    d = fitz.open(stream=rc.data, filetype='pdf')
    assert d.page_count == 1
    assert d[0].get_images()
    d.close()
    r2 = c.post(f'/students/{sid}/edit',
                data={'_csrf_token': tok, 'form_complete': '1', 'first_name': 'Ada', 'surname': 'Okoro',
                      'gender': 'Female', 'photo': ''},
                headers={'X-Requested-With': 'fetch'})
    assert r2.status_code == 200
    with app.app_context():
        assert StudentPhoto.query.filter_by(student_id=sid).first() is None


def test_oversize_photo_is_compressed_not_rejected(app):
    """A raw upload above the old fixed 8MB cap must be automatically
    downscaled/compressed rather than rejected outright — same fix as
    applicants (see test_applicant_fields_photo.py), applied to the shared
    utils/student_photo._process() pipeline and MAX_FORM_MEMORY_SIZE."""
    import os
    from PIL import Image
    with app.app_context():
        s = Student(student_id='PICBIG', first_name='Big', surname='Photo',
                    gender='Female', is_active=True)
        db.session.add(s); db.session.commit()
        sid = s.id

    w, h = 1500, 2000
    raw_pixels = os.urandom(w * h * 3)   # random noise resists PNG compression
    im = Image.frombytes('RGB', (w, h), raw_pixels)
    buf = io.BytesIO(); im.save(buf, 'PNG')
    big_png = buf.getvalue()
    assert len(big_png) > 8 * 1024 * 1024   # genuinely bigger than the old cap
    data_url = 'data:image/png;base64,' + base64.b64encode(big_png).decode()

    c = _admin(app)
    tok = _csrf(c)
    r = c.post(f'/students/{sid}/edit',
               data={'_csrf_token': tok, 'form_complete': '1', 'first_name': 'Big', 'surname': 'Photo',
                     'gender': 'Female', 'photo': data_url},
               headers={'X-Requested-With': 'fetch'})
    assert r.status_code == 200, r.status_code
    with app.app_context():
        row = StudentPhoto.query.filter_by(student_id=sid).first()
        assert row is not None and row.data
        assert row.width == 480 and row.height == 600
        assert row.bytes < 8 * 1024 * 1024


def _jpeg_like_data_url(colour):
    from PIL import Image
    im = Image.new('RGB', (300, 380), colour)
    buf = io.BytesIO(); im.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def test_changing_an_existing_photo_shows_the_new_one(app):
    """Replacing a photo a student already has: the new picture is stored and
    the browser is not left showing the old one from its cache (same photo
    address, so the reply must be revalidated and its tag must change)."""
    with app.app_context():
        s = Student(student_id='PICCHG', first_name='Chi', surname='Eze', gender='Male', is_active=True)
        db.session.add(s); db.session.commit()
        sid = s.id
    c = _admin(app)
    tok = _csrf(c)

    def upload(colour):
        r = c.post(f'/students/{sid}/edit',
                   data={'_csrf_token': tok, 'form_complete': '1', 'first_name': 'Chi', 'surname': 'Eze',
                         'gender': 'Male', 'photo': _jpeg_like_data_url(colour)},
                   headers={'X-Requested-With': 'fetch'})
        assert r.status_code == 200 and r.get_json().get('ok'), r.get_data(as_text=True)[:300]
        return c.get(f'/students/{sid}/photo')

    first = upload((200, 30, 30))
    assert first.status_code == 200
    url1 = c.get(f'/api/students/{sid}').get_json()['student']['photo_url']
    assert url1.startswith(f'/students/{sid}/photo?v=')
    cc = first.headers.get('Cache-Control', '')
    assert 'no-cache' in cc and 'max-age=3600' not in cc       # always checked with the server
    second = upload((30, 30, 200))
    assert second.status_code == 200 and second.data != first.data
    # the profile, list and edit form point at a NEW address for the new photo
    url2 = c.get(f'/api/students/{sid}').get_json()['student']['photo_url']
    assert url2 != url1 and c.get(url2).data == second.data
    lst = c.get('/api/students?search=PICCHG').get_json()
    rows = lst.get('students') or lst.get('items') or []
    assert any(r.get('photo_url') == url2 for r in rows), str(lst)[:300]
    assert second.headers['ETag'] != first.headers['ETag']
    # the browser's copy of the OLD photo is not accepted as still current
    again = c.get(f'/students/{sid}/photo', headers={'If-None-Match': first.headers['ETag']})
    assert again.status_code == 200 and again.data == second.data
    # …while an unchanged photo is answered cheaply
    same = c.get(f'/students/{sid}/photo', headers={'If-None-Match': second.headers['ETag']})
    assert same.status_code == 304
