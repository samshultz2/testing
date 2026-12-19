"""Which Mock JAMB bank questions need a picture they don't have.

A question needs an image when it was flagged on import (``needs_image``) or when
its stem, options or passage point at something visual — "the diagram above",
"Fig. 2", "the graph", "the circuit shown" — and neither the question nor its
passage carries an image. An admin can rule a match a false alarm
(``image_not_needed``), and it then stays out of the queue for good.

``sync()`` writes the result back onto ``needs_image`` so the exam draw (which
holds flagged questions out) and the queue always agree.
"""
import re
import time

from sqlalchemy import func, or_

# A question needs a picture when its wording POINTS AT one shown with it —
# "the diagram above", "from the graph", "Fig. 2", "the circuit shown", "as
# shown", "the parts labelled P and Q". Mentioning a kind of picture is not
# enough: "a displacement-time graph", "drawing current", "draw a labelled
# diagram", "with the aid of a diagram", "sketch the graph of y = x²" and
# "significant figures" ask about or for a picture; none is shown.
_PIC = (r"(?:diagrams?|figures?|graphs?|charts?|maps?|pictures?|images?|photo(?:graph)?s?|sketch(?:es)?|"
        r"drawings?|curves?|illustrations?)")
_FIG_POINT = re.compile(
    r"\bfig(?:ure)?s?\.?\s*\(?\d+|\bfig\.(?=\s|$)"                                      # Fig. 2, figure 3, fig.
    r"|\b(?:in|from|on|using|use|see|study|consider|examine|observe|refer\s+to|according\s+to|inspect)\s+"
    r"the\s+(?:labell?ed\s+|accompanying\s+|following\s+|given\s+)?" + _PIC + r"\b"     # from the graph
    r"|\b(?:the|this|these)\s+(?:following|given|accompanying|adjacent|above|below)\s+" + _PIC + r"\b"
    r"|\b(?:the\s+)?(?:diagrams?|figures?|graphs?|charts?|maps?|pictures?|images?|photo(?:graph)?s?|"
    r"sketch(?:es)?|drawings?|curves?|circuits?|apparatus|set-?ups?|structures?|arrangements?)"
    r"\s+(?:above|below|shown|provided|beside|that\s+follows|on\s+the\s+right|on\s+the\s+left)\b"   # circuit shown
    r"|\b(?:shown|illustrated|represented|drawn|indicated|given)\s+(?:above|below|in\s+(?:the\s+)?"
    + _PIC + r"|in\s+fig)\b"                                                           # shown in the diagram
    r"|\bas\s+shown\b"
    r"|^\s*(?:the|this)\s+" + _PIC + r"\s+(?:shows?|represents?|illustrates?|above|below)\b",   # "The diagram shows…"
    re.I | re.M)
_FIG_LABEL = re.compile(r"\blabell?ed\s+(?:[A-Z]|[IVX]{1,4}|\d)(?:\s*(?:,|and|to)\s*(?:[A-Z]|[IVX]{1,4}|\d))*\b")
NOT_FIGURE_RE = re.compile(r"\bfigures?\s+of\s+speech\b|\bsignificant\s+figures?\b|\bfigures?\s+of\s+\d", re.I)

# Kept for callers that import it: the pointer test as one regex-like object.
FIGURE_RE = _FIG_POINT

# Cheap SQL pre-filter (substring match) — find_figure then decides.
_LIKE = ('diagram', 'fig', 'graph', 'chart', 'map', 'picture', 'image', 'photo', 'sketch', 'drawing',
         'curve', 'circuit', 'shown', 'illustrated', 'labelled', 'labeled', 'above', 'below')


def find_figure(text):
    """The phrase in ``text`` that points at a picture shown with the question,
    or None."""
    if not text:
        return None
    t = NOT_FIGURE_RE.sub(' ', str(text))
    m = _FIG_POINT.search(t) or _FIG_LABEL.search(t)
    return m.group(0).strip() if m else None


def mentions_figure(*texts):
    """True when any of the texts points at a picture shown with the question."""
    return any(find_figure(t) for t in texts if t)


def _has(v):
    return bool((v or '').strip())


def needs_image(q):
    """Does this bank question (with its passage) still need a picture?

    Judged from the wording (see ``find_figure``) — including questions an
    earlier, looser check flagged on download — unless staff marked it as
    needing a picture (or its picture failed to download): that holds."""
    if _has(q.image_url):
        return local_missing(q.image_url)          # a picture whose file is gone
    if getattr(q, 'image_not_needed', False):
        return False
    p = q.passage
    if p is not None and _has(p.image_url):
        return local_missing(p.image_url)
    if getattr(q, 'image_required', False):
        return True
    if q.needs_image and (getattr(q, 'source', None) or '') != 'myschool':
        return True                                # flagged by hand or by a failed picture: keep it
    return mentions_figure(q.question_text, q.option_a, q.option_b, q.option_c, q.option_d,
                           getattr(q, 'option_e', None), p.body if p is not None else None)


def _candidates():
    from models import MockJAMBQuestion as Q, MockJAMBPassage as P
    cols = (Q.question_text, Q.option_a, Q.option_b, Q.option_c, Q.option_d, P.body)
    likes = [func.lower(c).like('%' + w + '%') for w in _LIKE for c in cols]
    return (Q.query.outerjoin(P, Q.passage_id == P.id)
            .filter(Q.mock_exam_id.is_(None),
                    or_(Q.needs_image.is_(True), Q.image_url.ilike('/static/%'),
                        P.image_url.ilike('/static/%'), *likes)))


_last = {}
_SCAN_KEY = 'mock_figures_scanned_to_id'      # highest question id the scan has looked at
_FULL_KEY = 'mock_figures_full_scan_on'       # date of the last whole-bank scan


def _scan_rows(since=None):
    """The candidates, loading only what ``needs_image`` reads (one query, passage
    joined in), optionally limited to new questions plus those flagged now."""
    from sqlalchemy.orm import load_only, contains_eager
    from models import MockJAMBQuestion as Q, MockJAMBPassage as P
    q = _candidates()
    if since is not None:
        q = q.filter(or_(Q.id > since, Q.needs_image.is_(True)))
    return (q.options(load_only(Q.id, Q.image_url, Q.image_not_needed, Q.needs_image, Q.passage_id,
                                Q.question_text, Q.option_a, Q.option_b, Q.option_c, Q.option_d),
                      contains_eager(Q.passage).load_only(P.id, P.image_url, P.body))
             .all())


def sync(force=False, every=60, full=None):
    """Set ``needs_image`` on every bank question that needs a picture and clear it
    on those that no longer do. Returns the number of questions newly flagged.
    Throttled to once a minute per database unless ``force``.

    Reading the whole bank takes seconds once it is large, so by default only
    questions added since the last scan (and those flagged now, to clear them)
    are read; the whole bank is re-read once a day, or when ``full`` is True."""
    import os
    from models import db, MockJAMBQuestion as Q, SchoolSettings, local_now
    key = str(db.engine.url)
    now = time.monotonic()
    if not force and now - _last.get(key, -1e9) < every:
        return None
    _last[key] = now
    today = local_now().date().isoformat()
    since = None
    if full is None:
        full = os.environ.get('POSYHUB_TESTING') == '1' or SchoolSettings.get(_FULL_KEY) != today
    if not full:
        try:
            since = int(SchoolSettings.get(_SCAN_KEY, 0) or 0)
        except (TypeError, ValueError):
            since = None
    top = db.session.query(func.max(Q.id)).scalar() or 0
    on, off = [], []
    for q in _scan_rows(since):
        want = needs_image(q)
        if want and not q.needs_image:
            on.append(q.id)
        elif q.needs_image and not want:
            off.append(q.id)
    for ids, val in ((on, True), (off, False)):
        for i in range(0, len(ids), 400):
            Q.query.filter(Q.id.in_(ids[i:i + 400])).update(
                {Q.needs_image: val}, synchronize_session=False)
    try:
        SchoolSettings.set(_SCAN_KEY, top, 'int')
        if full:
            SchoolSettings.set(_FULL_KEY, today, 'string')
        db.session.commit()
    except Exception:
        db.session.rollback()
    try:
        # The '185 o' / lost-exponent clean-ups only need to look at questions
        # added since the last run (re-reading the whole bank every time cost
        # seconds on a big bank). ``repair`` still sweeps everything.
        since_fix = int(SchoolSettings.get(_FIX_KEY, 0) or 0)
        if top > since_fix:
            fix_all_degrees(after_id=since_fix)
            fix_all_powers(after_id=since_fix)
            SchoolSettings.set(_FIX_KEY, top, 'int')
            db.session.commit()
    except Exception:
        db.session.rollback()
    return len(on)


_FIX_KEY = 'mock_bank_fixed_to_id'


def sync_soon(every=600):
    """``sync`` off the request path: the full-bank scan takes seconds on a big
    bank, so page views start it in a background thread (at most every
    ``every`` seconds per database) instead of making a teacher wait for it.
    Edits, imports and the needs-images page still call ``sync(force=True)``."""
    import os
    import threading
    from flask import current_app, g, has_request_context
    from models import db
    if os.environ.get('POSYHUB_TESTING') == '1' or not has_request_context():
        return sync(every=every)
    key = str(db.engine.url)
    now = time.monotonic()
    if now - _last.get(key, -1e9) < every or _running.get(key):
        return None
    _running[key] = True
    # The thread gets its own app context carrying only this school's database
    # (and tenant, for its upload folder). It must NOT share the page's request:
    # pushing a copied request context re-matches the URL on that same request
    # object, which changes request.url_rule under the page while it renders
    # (the app's /staff/site proxy then lost the page's template helpers).
    app = current_app._get_current_object()
    tenant = g.__dict__.get('tenant')
    engine = g.__dict__.get('tenant_engine')

    def run():
        with app.app_context():
            if tenant is not None:
                g.tenant = tenant
            if engine is not None:
                g.tenant_engine = engine
            try:
                sync(force=True)
            except Exception:
                try:
                    db.session.rollback()
                except Exception:
                    pass
            finally:
                _running.pop(key, None)
                try:
                    db.session.remove()
                except Exception:
                    pass

    threading.Thread(target=run, name='mock-figures-sync', daemon=True).start()
    return None


_running = {}


def reason(q):
    """A short phrase explaining why the question is in the queue."""
    if _has(q.image_url) and local_missing(q.image_url):
        return 'Picture file is missing'
    if q.passage is not None and _has(q.passage.image_url) and local_missing(q.passage.image_url):
        return 'Passage picture file is missing'
    if getattr(q, 'image_required', False):
        return 'Marked as needing a picture'
    texts = [q.question_text, q.option_a, q.option_b, q.option_c, q.option_d,
             q.passage.body if q.passage is not None else None]
    for t in texts:
        w = find_figure(t)
        if w:
            return 'Mentions “%s”%s' % (w if len(w) < 30 else w[:28] + '…',
                                         ' in its passage' if t is texts[-1] and t else '')
    return 'Flagged on import'


# ---------------------------------------------------------------------------
# Broken pictures: a figure whose file is gone, or one still pointing at another
# website (myschool.ng and most sites block their images from showing on other
# domains, so the picture shows as a broken icon).

_DEG_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*[oº˚]\s*$")


def fix_degrees(text):
    """'185 o' → '185°' — myschool renders the degree sign as a superscript 'o',
    which is lost when the text is copied."""
    if not text:
        return text
    m = _DEG_RE.match(text)
    return (m.group(1) + '°') if m else text


def is_external(url):
    return bool(url) and url.strip().lower().startswith(('http://', 'https://', '//'))


def local_missing(url):
    """True for a /static/… picture whose file is not on this server."""
    import os
    from flask import current_app
    if not url or is_external(url) or url.startswith('data:'):
        return False
    static_url = (current_app.static_url_path or '/static').rstrip('/') + '/'
    if not url.startswith(static_url):
        return False
    rel = url[len(static_url):].split('?', 1)[0]
    path = os.path.normpath(os.path.join(current_app.static_folder, rel))
    if not path.startswith(os.path.normpath(current_app.static_folder)):
        return False
    return not os.path.isfile(path)


def save_copy(url):
    """Download a picture from another site (or a data: URI) and keep a copy on
    this server. Returns the local URL, or None when it can't be fetched."""
    from utils.myschool_harvest import _rehost_image
    if url and url.startswith('//'):
        url = 'https:' + url
    return _rehost_image(url) if url else None


def external_count():
    from models import MockJAMBQuestion as Q, MockJAMBPassage as P
    q = Q.query.filter(or_(Q.image_url.ilike('http://%'), Q.image_url.ilike('https://%'),
                           Q.image_url.ilike('//%'))).count()
    p = P.query.filter(or_(P.image_url.ilike('http://%'), P.image_url.ilike('https://%'),
                           P.image_url.ilike('//%'))).count()
    return q + p


def repair(limit=40, budget_s=40):
    """Copy pictures hosted on other websites onto this server, and fix '185 o'
    degree options. A picture that can't be downloaded is removed and its
    question goes to the needs-images queue (bank) so someone uploads it.
    Works in batches; returns {saved, failed, left, degrees}."""
    from models import db, MockJAMBQuestion as Q, MockJAMBPassage as P
    ext = or_(Q.image_url.ilike('http://%'), Q.image_url.ilike('https://%'), Q.image_url.ilike('//%'))
    start = time.monotonic()
    saved = failed = 0
    rows = Q.query.filter(ext).order_by(Q.id).limit(limit).all()
    pext = or_(P.image_url.ilike('http://%'), P.image_url.ilike('https://%'), P.image_url.ilike('//%'))
    prow = P.query.filter(pext).order_by(P.id).limit(max(0, limit - len(rows))).all()
    for obj in rows + prow:
        if time.monotonic() - start > budget_s:
            break
        new = save_copy(obj.image_url)
        if new:
            obj.image_url = new
            saved += 1
        else:
            obj.image_url = None
            if isinstance(obj, Q):
                obj.needs_image = True
                obj.image_not_needed = False
            else:
                for q in obj.questions:
                    q.needs_image = True
                    q.image_not_needed = False
            failed += 1
        db.session.commit()
    degrees = fix_all_degrees() + fix_all_powers()
    return {'saved': saved, 'failed': failed, 'left': external_count(), 'degrees': degrees}


def fix_all_degrees(after_id=0):
    """Turn '185 o' options into '185°' across all Mock JAMB questions (or only
    those with an id above ``after_id``)."""
    from models import db, MockJAMBQuestion as Q
    degrees = 0
    pats = [f'%{d}{sp}{o}' for d in '0123456789' for sp in ('', ' ') for o in ('o', 'º', '˚')]
    ends = [c.like(pat) for c in (Q.option_a, Q.option_b, Q.option_c, Q.option_d) for pat in pats]
    for q in Q.query.filter(Q.id > after_id, or_(*ends)).limit(5000).all():
        changed = False
        for col in ('option_a', 'option_b', 'option_c', 'option_d'):
            v = getattr(q, col)
            nv = fix_degrees(v)
            if nv != v:
                setattr(q, col, nv)
                changed = True
        degrees += 1 if changed else 0
    if degrees:
        db.session.commit()
    return degrees


# ---------------------------------------------------------------------------
# Where a question came from on myschool.ng — so whoever adds a missing picture
# can open the original page and save the diagram from there.

_MS_URL = re.compile(r'myschool\.ng/classroom/([a-z0-9-]+)/(\d+)', re.I)
_EXAM_TYPE = {'JAMB': 'jamb', 'WAEC': 'waec', 'NECO': 'neco', 'Post-UTME': 'post-utme'}


def myschool_qid(url):
    """The myschool question number in a question link, or None."""
    m = _MS_URL.search(url or '')
    return m.group(2) if m else None


def source_link(q):
    """(url, exact) — the question's own page on myschool.ng when we know its
    number (downloaded in the app, or pasted with its link), otherwise a web
    search for its wording on myschool.ng (exact=False)."""
    from urllib.parse import quote, urlencode
    from utils import myschool as ms
    ref = (q.source_ref or '').strip()
    if (q.source or '') == 'myschool' and ref.isdigit():
        slug = ms.subject_slug(q.subject.name if q.subject is not None else '')
        params = {}
        if _EXAM_TYPE.get(q.exam_body or ''):
            params['exam_type'] = _EXAM_TYPE[q.exam_body]
        if (q.exam_year or '').isdigit():
            params['exam_year'] = q.exam_year
        return f"{ms.BASE}/{slug}/{ref}" + ('?' + urlencode(params) if params else ''), True
    text = re.sub(r'<[^>]+>|\$[^$]*\$|\\\(.*?\\\)', ' ', q.question_text or '')
    words = re.findall(r"[A-Za-z0-9'’]+", text)[:10]
    if not words:
        return None, False
    return 'https://www.google.com/search?q=' + quote('site:myschool.ng "%s"' % ' '.join(words)), False


# "y = kx 2" → "y = kx²": an exponent that lost its superscript when copied. Only
# a lone digit 2–4 right after a variable-like token (one or two lower-case
# letters that aren't an English word, or a closing bracket) inside something
# that reads like maths (has = + − × ÷ or brackets) is raised, so ordinary text
# such as "Paper 2", "in 2 days" or "x = 2" is left alone.
_POW_SKIP = {'is', 'in', 'at', 'of', 'to', 'by', 'be', 'as', 'an', 'or', 'if', 'on', 'it', 'we',
             'no', 'so', 'up', 'do', 'go', 'me', 'my', 'he', 'am', 'us', 'pm',
             'kg', 'ms', 'and', 'the'}
_POW_RE = re.compile(r'((?<![A-Za-z])\d*[a-z]{1,2}|\))\s([2-4])(?![0-9.,/:%])(?=\s*(?:[=+\-−×÷*/)<>≤≥,;]|$))')
_POW_CHARS = str.maketrans('234', '²³⁴')
_MATHY = re.compile(r'[=+−×÷<>≤≥()]|\s-\s')


# "kx2", "x2 + 3x", "(x + 1)2", "12 cm2" → raised. Skipped when the text uses
# subscripts (a letter followed by 0 or 1 — "x1", "y1" — means x2 is x₂ too), and
# chemical formulas are safe because a lowercase letter right after another
# letter ("Cl2") or a capital ("H2O", "CO2") is never touched.
_POW_TIGHT = re.compile(r'((?<![A-Za-z])\d*[a-z]{1,2}|\))([2-4])(?![0-9.,/:%])')
_SUBSCRIPTED = re.compile(r'(?<![A-Za-z])[a-z][01](?![0-9])')


def _tight(text):
    if _SUBSCRIPTED.search(text):
        return text

    def sub(m):
        tok = m.group(1)
        if tok.lstrip('0123456789').lower() in _POW_SKIP:
            return m.group(0)
        return tok + m.group(2).translate(_POW_CHARS)
    return _POW_TIGHT.sub(sub, text)


def fix_powers(text):
    if not text or not _MATHY.search(text):
        return text
    text = _tight(text)

    def sub(m):
        tok = m.group(1)
        if tok.lstrip('0123456789').lower() in _POW_SKIP:
            return m.group(0)
        return tok + m.group(2).translate(_POW_CHARS)
    return _POW_RE.sub(sub, text)


def fix_all_powers(limit=20000, after_id=0):
    """Raise lost exponents in Mock JAMB questions and options (only those with
    an id above ``after_id``). Returns the number of questions changed."""
    from models import db, MockJAMBQuestion as Q
    cols = ('question_text', 'option_a', 'option_b', 'option_c', 'option_d')
    pats = ([f'% {d}' for d in '234'] + [f'% {d} %' for d in '234']
            + [f'%{c}{d}%' for c in 'abcdefghijklmnopqrstuvwxyz)' for d in '234'])
    cond = or_(*[getattr(Q, c).like(p) for c in cols for p in pats])
    n = 0
    for q in Q.query.filter(Q.id > after_id, cond).limit(limit).all():
        changed = False
        for c in cols:
            v = getattr(q, c)
            nv = fix_powers(v)
            if nv != v:
                setattr(q, c, nv)
                changed = True
        n += 1 if changed else 0
    if n:
        db.session.commit()
    return n


def save_svg(markup):
    """Save an inline <svg> diagram as a file on this server (scripts and event
    handlers stripped). Returns its URL, or None."""
    import os
    import secrets
    from flask import current_app
    if not markup or '<svg' not in markup[:400].lower():
        return None
    svg = re.sub(r'(?is)<script.*?</script>|<foreignObject.*?</foreignObject>', '', markup)
    svg = re.sub(r'(?i)\son[a-z]+\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', svg)
    svg = re.sub(r'(?i)(href\s*=\s*["\'])\s*javascript:[^"\']*', r'\1#', svg)
    if 'xmlns=' not in svg[:400]:
        svg = svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    if len(svg) > 2_000_000:
        return None
    folder = os.path.join(current_app.root_path, 'static', 'uploads', 'mock_jamb')
    os.makedirs(folder, exist_ok=True)
    name = secrets.token_hex(8) + '.svg'
    with open(os.path.join(folder, name), 'w', encoding='utf-8') as fh:
        fh.write(svg)
    return (current_app.static_url_path or '/static').rstrip('/') + '/uploads/mock_jamb/' + name


def save_png_bytes(content):
    """Save PNG/JPEG bytes (e.g. a screenshot of a diagram) on this server."""
    import base64
    return save_copy('data:image/png;base64,' + base64.b64encode(content).decode()) if content else None
