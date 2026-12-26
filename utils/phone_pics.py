"""Phone-sized copies of question pictures, to save students' data.

Pictures uploaded for questions are kept full size as PNG (a photographed
diagram can be several hundred KB). Phones get a copy no wider than
``WIDTH`` pixels, saved as whichever is smaller: a PNG with a small colour
palette (sharp for line diagrams) or a JPEG (for photos). Each copy is made
once and kept in ``uploads/phone_pics``; it is remade when the original
changes. Only files under ``static/uploads`` are served (no outside links),
so this never fetches anything from the internet.
"""
import hashlib
import io
import os
import re
import threading

WIDTH = 720
UPLOADS_PREFIX = '/static/uploads/'
_lock = threading.Lock()


def _root(app):
    return os.path.join(app.root_path, 'static', 'uploads')


def _cache_dir(app):
    d = app.config.get('PHONE_PICS_DIR') or os.path.join(app.root_path, 'uploads', 'phone_pics')
    os.makedirs(d, exist_ok=True)
    return d


def source_path(app, rel):
    """The original file for ``rel`` (a path under static/uploads), or None
    when it isn't a picture there."""
    rel = (rel or '').replace('\\', '/').lstrip('/')
    if not rel or '..' in rel.split('/') or not re.search(r'\.(png|jpe?g|gif|webp)$', rel, re.I):
        return None
    root = os.path.realpath(_root(app))
    path = os.path.realpath(os.path.join(root, rel))
    if not path.startswith(root + os.sep) or not os.path.isfile(path):
        return None
    return path


def _shrink(path):
    """(bytes, mimetype) of the smallest good phone copy."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 40_000_000
    with Image.open(path) as im:
        im.load()
        has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
        im = im.convert('RGBA' if has_alpha else 'RGB')
        if im.width > WIDTH:
            im = im.resize((WIDTH, max(1, round(im.height * WIDTH / im.width))), Image.LANCZOS)
        flat = im
        if has_alpha:                       # questions show on white
            flat = Image.new('RGB', im.size, (255, 255, 255))
            flat.paste(im, mask=im.split()[-1])
        out = []
        b = io.BytesIO()
        flat.quantize(colors=64, method=Image.Quantize.MEDIANCUT).save(b, 'PNG', optimize=True)
        out.append((b.getvalue(), 'image/png'))
        b = io.BytesIO()
        flat.save(b, 'JPEG', quality=72, optimize=True, progressive=True)
        out.append((b.getvalue(), 'image/jpeg'))
    with open(path, 'rb') as f:
        orig = f.read()
    best = min(out, key=lambda x: len(x[0]))
    if len(best[0]) >= len(orig):           # already small: keep the original
        ext = os.path.splitext(path)[1].lower()
        return orig, {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
                      '.webp': 'image/webp'}.get(ext, 'image/png')
    return best


def phone_copy(app, rel):
    """(file path, mimetype) of the phone copy of ``rel``, made if needed; None
    when ``rel`` isn't a picture under static/uploads."""
    src = source_path(app, rel)
    if not src:
        return None
    st = os.stat(src)
    key = hashlib.sha256(('%s|%d|%d|%d' % (rel, st.st_mtime_ns, st.st_size, WIDTH)).encode()).hexdigest()[:32]
    d = _cache_dir(app)
    for ext, mt in (('.jpg', 'image/jpeg'), ('.png', 'image/png'), ('.gif', 'image/gif'), ('.webp', 'image/webp')):
        p = os.path.join(d, key + ext)
        if os.path.isfile(p):
            return p, mt
    with _lock:
        data, mt = _shrink(src)
        ext = {'image/jpeg': '.jpg', 'image/gif': '.gif', 'image/webp': '.webp'}.get(mt, '.png')
        p = os.path.join(d, key + ext)
        tmp = p + '.part'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, p)
    return p, mt


_SRC = re.compile(r'''(src\s*=\s*["'])(?:https?://[^/"']+)?/static/uploads/([^"'?#]+\.(?:png|jpe?g|gif|webp))(?=["'?#])''', re.I)


def phone_url(url, host=''):
    """The phone-copy address for a picture under /static/uploads (absolute when
    ``host`` is given); other addresses come back unchanged."""
    if not url or not isinstance(url, str):
        return url
    m = re.match(r'^(?:https?://[^/]+)?/static/uploads/([^?#]+)$', url)
    if not m or not re.search(r'\.(png|jpe?g|gif|webp)$', m.group(1), re.I):   # e.g. an .svg: as it is
        return url
    return '%s/api/v1/pic/%s' % (host, m.group(1))


def phone_html(html, host=''):
    """Point every <img> under /static/uploads in ``html`` at its phone copy."""
    if not html or not isinstance(html, str) or 'static/uploads/' not in html:
        return html
    return _SRC.sub(lambda m: '%s%s/api/v1/pic/%s' % (m.group(1), host, m.group(2)), html)
