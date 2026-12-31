"""Students fix an unclear picture from the report box.

"The picture is unclear" makes up to two new versions of a question's picture:

- **Cleaned up** (every picture, no AI): the same picture, straightened,
  higher contrast, white background, sharper and larger. Dots are never
  removed (a decimal point or degree sign must stay). Nothing in it is
  redrawn, so what it shows can't change.
- **Redrawn** (simple diagrams in Mathematics, Further Mathematics, Physics and
  Chemistry, when the school has AI turned on): Claude reads every label and
  number in the picture, then, in a separate request, draws a clean copy as an
  SVG drawing. The server checks the copy: every label and number in it must
  be exactly the ones read from the picture, none added or dropped, and the
  drawing may hold only plain shapes and text (no scripts, links or outside
  files). If the picture can't be read for sure, nothing is redrawn.

The student sees the picture as it is and the new version(s) and picks the
clearer one; only that one replaces the question's picture, so every student
sees one picture. The original file is kept (out of sight) so staff can undo
the fix from Reported questions -> Fixed by students; the version not picked is
deleted. "Still wrong" changes nothing and files a normal report. Only the
picture and the question's own text are sent to the AI: no student data.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import xml.etree.ElementTree as ET
from collections import Counter

REDRAW_SUBJECTS = ('mathematics', 'further mathematics', 'physics', 'chemistry', 'maths')
MAX_SVG = 80_000
RASTER = ('png', 'jpg', 'jpeg', 'gif', 'webp')


# ---- files ---------------------------------------------------------------------
def _folder():
    from flask import current_app
    f = os.path.join(current_app.root_path, 'static', 'uploads', 'mock_jamb')
    os.makedirs(f, exist_ok=True)
    return f


def _url(name):
    from flask import current_app
    return '%s/uploads/mock_jamb/%s' % ((current_app.static_url_path or '/static').rstrip('/'), name)


def local_path(url):
    """The file behind a /static/... picture of ours, or None."""
    from flask import current_app
    if not url or not url.startswith('/static/'):
        return None
    root = os.path.normpath(current_app.static_folder)
    path = os.path.normpath(os.path.join(root, url[len('/static/'):].split('?')[0]))
    return path if path.startswith(root + os.sep) and os.path.isfile(path) else None


def _remove(url):
    """Delete a picture this feature made (never one it didn't)."""
    p = local_path(url)
    if p and os.path.basename(p).startswith('fix-'):
        try:
            os.remove(p)
        except OSError:
            pass


# ---- 1. clean-up ------------------------------------------------------------------
def _deskew_angle(gray):
    """The small turn (-5..5 degrees) that makes the lines of a scan level: the
    one whose rows of dark pixels are most uneven (lines lined up)."""
    from PIL import Image
    small = gray.copy()
    small.thumbnail((500, 500))
    ink = small.point(lambda v: 255 if v < 140 else 0)
    if sum(ink.histogram()[255:]) < 50:
        return 0.0

    def score(a):
        r = ink.rotate(a, resample=Image.BILINEAR, expand=False, fillcolor=0)
        w, h = r.size
        px = r.load()
        rows = [sum(1 for x in range(0, w, 2) if px[x, y] > 128) for y in range(h)]
        m = sum(rows) / len(rows)
        return sum((v - m) ** 2 for v in rows)

    base = score(0.0)
    best, best_s = 0.0, base
    for a in [x / 2 for x in range(-10, 11) if x]:
        s = score(a)
        if s > best_s:
            best, best_s = a, s
    return best if best_s > base * 1.15 and abs(best) >= 0.5 else 0.0


def clean_image(src_path, out_path):
    """Write the cleaned-up copy of a picture. Returns True when done."""
    from PIL import Image, ImageFilter, ImageOps
    im = Image.open(src_path)
    im = ImageOps.exif_transpose(im)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    im = im.convert('RGB')
    gray = im.convert('L')
    # mostly black-and-white (a diagram or a scan): keep it grey, it looks crisper
    colourful = sum(im.resize((80, 80)).convert('HSV').split()[1].histogram()[60:]) > 160
    work = im if colourful else gray
    angle = _deskew_angle(gray)
    if angle:
        work = work.rotate(angle, resample=Image.BICUBIC, expand=True,
                           fillcolor=(255, 255, 255) if work.mode == 'RGB' else 255)
    # small pictures are made bigger first, so thin lines and letters survive the clean-up
    longest, k = max(work.size), 1.0
    if longest < 900:
        k = min(2.5, 1400 / longest)
        work = work.resize((int(work.width * k), int(work.height * k)), Image.LANCZOS)
    work = work.filter(ImageFilter.MedianFilter(3))     # paper grain and specks, before they are darkened
    work = ImageOps.autocontrast(work, cutoff=1)
    # a white page: anything close to the paper colour becomes white
    lum = work.convert('L')
    hist = lum.histogram()
    total = sum(hist)
    acc, paper = 0, 255
    for v in range(255, -1, -1):
        acc += hist[v]
        if acc >= total * 0.5:
            paper = v
            break
    # Specks are not removed one by one: a decimal point or a degree sign looks
    # just like one, and losing it would change the question.
    cut = max(150, paper - 45)
    mask = lum.point(lambda v: 255 if v >= cut else 0)
    white = Image.new(work.mode, work.size, (255, 255, 255) if work.mode == 'RGB' else 255)
    work = Image.composite(white, work, mask)
    # trim the empty margin, leaving a little room
    box = ImageOps.invert(work.convert('L')).point(lambda v: 255 if v > 30 else 0).getbbox()
    if box:
        pad = 12
        work = work.crop((max(0, box[0] - pad), max(0, box[1] - pad),
                          min(work.width, box[2] + pad), min(work.height, box[3] + pad)))
    work = work.filter(ImageFilter.UnsharpMask(radius=2, percent=130, threshold=3))
    work.save(out_path, 'PNG', optimize=True)
    return True


# ---- 2. redraw (checked) -------------------------------------------------------------
_SVG_NS = 'http://www.w3.org/2000/svg'
_TAGS = {'svg', 'g', 'line', 'polyline', 'polygon', 'path', 'circle', 'ellipse', 'rect', 'text', 'tspan',
         'defs', 'marker'}
_ATTRS = {'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'width', 'height', 'viewBox', 'points',
          'd', 'fill', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin',
          'font-size', 'font-family', 'font-style', 'font-weight', 'text-anchor', 'dominant-baseline',
          'transform', 'marker-end', 'marker-start', 'marker-mid', 'markerWidth', 'markerHeight', 'refX', 'refY',
          'orient', 'id', 'dx', 'dy', 'opacity', 'fill-opacity', 'stroke-opacity', 'baseline-shift',
          'preserveAspectRatio'}
_URL_OK = re.compile(r'^url\(#[A-Za-z][\w-]*\)$')


def clean_svg(svg):
    """(safe SVG text, [the texts in it]) or (None, why). Only plain shapes and
    text survive: no scripts, styles, links, pictures or outside files."""
    svg = (svg or '').strip()
    if not svg or len(svg) > MAX_SVG:
        return None, 'empty or too big'
    if re.search(r'<!(DOCTYPE|ENTITY)|<\?xml-stylesheet', svg, re.I):
        return None, 'not a plain drawing'
    svg = re.sub(r'^<\?xml[^>]*\?>\s*', '', svg)
    try:
        root = ET.fromstring(svg)
    except ET.ParseError:
        return None, 'not a drawing'

    def local(tag):
        return tag.split('}', 1)[1] if tag.startswith('{') else tag

    if local(root.tag) != 'svg':
        return None, 'not a drawing'
    texts = []

    def build(el):
        tag = local(el.tag)
        if tag not in _TAGS:
            raise ValueError('a %s is not allowed' % tag)
        out = ET.Element(tag)
        for k, v in el.attrib.items():
            k = local(k)
            if k not in _ATTRS:
                continue                     # href, on*, style, class...: dropped
            if 'url(' in v and not _URL_OK.match(v.strip()):
                raise ValueError('outside link')
            if re.search(r'javascript:|expression\(|@import', v, re.I):
                raise ValueError('script')
            out.set(k, v)
        if tag in ('text', 'tspan'):
            if el.text and el.text.strip():
                texts.append(el.text.strip())
            out.text = el.text
        for ch in el:
            out.append(build(ch))
            out[-1].tail = ch.tail if tag in ('text', 'tspan') else None
        return out

    try:
        clean = build(root)
    except ValueError as e:
        return None, str(e)
    if not clean.get('viewBox') and not (clean.get('width') and clean.get('height')):
        return None, 'no size'
    clean.set('xmlns', _SVG_NS)
    if not clean.get('width'):
        clean.set('width', '600')
    return ET.tostring(clean, encoding='unicode'), texts


def _tokens(texts):
    """Labels and numbers as a bag, ignoring spaces, case and the minus sign's form."""
    out = Counter()
    for t in texts:
        t = str(t).replace('\u2212', '-').replace('\u00b0', '°').strip()
        if t:
            out[re.sub(r'\s+', '', t).lower()] += 1
    return out


def redraw_safe(read_labels, svg_texts):
    """'' when the drawing's labels are exactly the ones read from the picture."""
    if not read_labels:
        return 'nothing readable to check against'
    a, b = _tokens(read_labels), _tokens(svg_texts)
    if a != b:
        return 'labels differ'
    return ''


_READ = """This picture is the figure for an exam question. Read it carefully.

1. Is it a simple line diagram (geometry figure, graph, number line, circuit, ray or force diagram, apparatus, structural formula) that could be redrawn exactly with lines, shapes and text? Photos and detailed drawings are not.
2. Can you read every label, number and unit written in it with certainty?
3. List every piece of text written in the picture, each label exactly as written (e.g. "A", "5 cm", "30°", "3 Ω", "10 N", "x"). Each separate label is one item; repeat a label if it appears twice.

Reply with JSON only: {"simple": true|false, "readable": true|false, "labels": ["...", ...]}

The question it belongs to:
"""

_DRAW = """Redraw this exam question's figure as a clean SVG drawing, exactly as it is: the same shapes, lines, positions, proportions, arrows, shading and labels. Do not add, remove, correct or move anything, and add no title or extra text.

Rules:
- One <svg> with a viewBox; black lines on a white or transparent background; readable font sizes.
- Use only svg, g, line, polyline, polygon, path, circle, ellipse, rect, text, tspan, defs and marker (for arrow heads). No style, class, script, image or links.
- Every label is its own <text> element holding exactly the label as written in the picture (e.g. "5 cm", "30°", "A").

Reply with JSON only: {"svg": "<svg ...>...</svg>"}

The question it belongs to:
"""


def _call(content, max_tokens):
    import anthropic
    from utils.ai_tag_params import create
    from utils.study_work import _ai_cfg
    cfg = _ai_cfg()
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=90, max_retries=0)
    resp = create(client, cfg['model'], max_tokens, messages=[{'role': 'user', 'content': content}])
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return None
    text = ''.join(getattr(b, 'text', '') or '' for b in (resp.content or []))
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None


def _question_text(q):
    from utils.mathtext import strip_underline
    lines = [strip_underline(q.question_text or '')]
    lines += ['%s. %s' % (L, v) for L, v in q.options if v]
    return '\n'.join(lines)[:3000]


def ask_read(q):
    from utils.study_work import _image_block
    img = _image_block(q.image_url)
    if not img:
        return None
    return _call([img, {'type': 'text', 'text': _READ + _question_text(q)}], 1200)


def ask_draw(q):
    from utils.study_work import _image_block
    img = _image_block(q.image_url)
    if not img:
        return None
    return _call([img, {'type': 'text', 'text': _DRAW + _question_text(q)}], 12000)


def can_redraw(q):
    from models import db, Subject
    s = db.session.get(Subject, q.subject_id)
    name = (s.name if s else '').strip().lower()
    return any(name == n or name.startswith(n) for n in REDRAW_SUBJECTS)


def try_redraw(q, read_fn=None, draw_fn=None):
    """(svg text, None) or (None, why)."""
    try:
        read = (read_fn or ask_read)(q)
    except Exception:
        read = None
    if not read or read.get('simple') is not True or read.get('readable') is not True:
        return None, 'not a simple diagram it could read for sure'
    labels = [str(x) for x in (read.get('labels') or []) if str(x).strip()]
    try:
        drawn = (draw_fn or ask_draw)(q)
    except Exception:
        drawn = None
    if not drawn or not drawn.get('svg'):
        return None, 'no drawing'
    svg, texts = clean_svg(drawn['svg'])
    if svg is None:
        return None, texts
    why = redraw_safe(labels, texts)
    return (svg, None) if not why else (None, why)


# ---- the flow ---------------------------------------------------------------------
def tried_before(question_id):
    """The question's last picture fix, or None. Each question's picture is
    fixed once only, whoever asks; after that it can only be reported."""
    from models import QuestionPictureFix
    return QuestionPictureFix.query.filter_by(question_id=question_id).order_by(QuestionPictureFix.id.desc()).first()


MESSAGES = {
    'none': 'This question has no picture of its own. Send a report instead.',
    'svg': 'This picture is already a clean drawing. If it still looks wrong, send a report.',
    'external': 'This picture can\'t be fixed here. Send a report and your teachers will fix it.',
    'tried': 'This picture has been through the fixer already. Send a report and your teachers will fix it.',
    'failed': 'Could not make a clearer picture. Send a report and your teachers will fix it.',
    'already': 'This picture was fixed already. Open the question again to see it.',
}


def propose(student, q, read_fn=None, draw_fn=None):
    from models import db, QuestionPictureFix
    from utils.study_work import ai_on
    url = q.image_url or ''
    if not url:
        return {'status': 'none'}
    prev = tried_before(q.id)
    if prev is not None:
        if prev.status == 'applied' and prev.chosen_url == url:
            return {'status': 'already'}
        if prev.status == 'proposed' and prev.student_id == student.id and prev.before_url == url:
            # the same student closed the box before picking: show the same versions again
            choices = [{'key': k, 'url': u, 'label': lab} for k, u, lab in
                       (('clean', prev.clean_url, 'Cleaned up'), ('redraw', prev.redraw_url, 'Redrawn')) if u]
            return {'status': 'preview', 'fix_id': prev.id, 'before': url, 'choices': choices}
        return {'status': 'tried'}
    ext = url.split('?')[0].rsplit('.', 1)[-1].lower()
    if ext == 'svg':
        return {'status': 'svg'}
    path = local_path(url)
    if not path or ext not in RASTER:
        return {'status': 'external'}
    row = QuestionPictureFix(question_id=q.id, student_id=student.id, before_url=url, status='failed')
    db.session.add(row)
    folder = _folder()
    try:
        name = 'fix-%s.png' % secrets.token_hex(8)
        clean_image(path, os.path.join(folder, name))
        row.clean_url = _url(name)
    except Exception:
        row.note = 'clean-up failed'
    if can_redraw(q) and ai_on():
        svg, why = try_redraw(q, read_fn, draw_fn)
        if svg:
            name = 'fix-%s.svg' % secrets.token_hex(8)
            with open(os.path.join(folder, name), 'w', encoding='utf-8') as fh:
                fh.write(svg)
            row.redraw_url = _url(name)
        else:
            row.note = ((row.note + '; ') if row.note else '') + 'redraw: ' + str(why)[:120]
    choices = [{'key': k, 'url': u, 'label': lab} for k, u, lab in
               (('clean', row.clean_url, 'Cleaned up'), ('redraw', row.redraw_url, 'Redrawn')) if u]
    if not choices:
        db.session.commit()
        return {'status': 'failed'}
    row.status = 'proposed'
    db.session.commit()
    return {'status': 'preview', 'fix_id': row.id, 'before': url, 'choices': choices}


def accept(student, fix_id, choice):
    from models import db, QuestionPictureFix, MockJAMBQuestion, local_now
    row = db.session.get(QuestionPictureFix, fix_id)
    if row is None or row.student_id != student.id or row.status != 'proposed':
        return False
    url = {'clean': row.clean_url, 'redraw': row.redraw_url}.get(choice)
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if not url or q is None or q.image_url != row.before_url:
        row.status = 'stale'
        db.session.commit()
        return False
    q.image_url = url
    row.chosen, row.chosen_url = choice, url
    row.status, row.applied_at = 'applied', local_now()
    _remove(row.redraw_url if choice == 'clean' else row.clean_url)      # the one not picked
    db.session.commit()
    return True


def reject(student, fix_id, note=''):
    from models import db, QuestionPictureFix, MockJAMBQuestion
    from utils.study_work import report
    row = db.session.get(QuestionPictureFix, fix_id)
    if row is None or row.student_id != student.id or row.status != 'proposed':
        return False
    row.status = 'rejected'
    _remove(row.clean_url)
    _remove(row.redraw_url)
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if q is not None:
        report(student, q, 'unclear_picture', ('Tried "Fix the picture"; still unclear. ' + (note or '')).strip()[:500])
    db.session.commit()
    return True


def undo(fix_id, user_id=None):
    from models import db, QuestionPictureFix, MockJAMBQuestion, local_now
    row = db.session.get(QuestionPictureFix, fix_id)
    if row is None or row.status != 'applied':
        return False
    q = db.session.get(MockJAMBQuestion, row.question_id)
    if q is None or q.image_url != row.chosen_url:
        return False
    q.image_url = row.before_url
    row.status, row.undone_at, row.undone_by = 'undone', local_now(), user_id
    db.session.commit()
    return True


def respond(student, q, action, fix_id=None, choice=None, note='', read_fn=None, draw_fn=None):
    if action == 'propose':
        r = propose(student, q, read_fn, draw_fn)
        r['message'] = MESSAGES.get(r['status'], '')
        return r
    try:
        fix_id = int(fix_id)
    except (TypeError, ValueError):
        return {'status': 'none', 'message': 'Fix not found.'}
    if action == 'accept':
        if accept(student, fix_id, choice):
            return {'status': 'applied', 'message': 'Thanks, the clearer picture is now on this question for everyone.'}
        return {'status': 'stale', 'message': 'The question changed while you were looking. Open it again.'}
    if reject(student, fix_id, note):
        return {'status': 'reported', 'message': 'Thanks, your teachers will check this picture.'}
    return {'status': 'none', 'message': 'Fix not found.'}
