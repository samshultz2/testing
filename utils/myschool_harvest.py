"""In-app, resumable myschool.ng harvest — the server-side engine behind the
one-click "Download from myschool" button in the Mock JAMB question bank.

It walks a queue of (subject, year) cells, and on each step pulls a handful of
questions, classifies them into the app's section/topic/sub-topic taxonomy and
saves them straight into the central bank — de-duplicated by the myschool
question id (``source='myschool'``, ``source_ref=<qid>``) so re-runs never add a
question twice. Progress lives in ``SchoolSettings`` so a step is fully
resumable: the browser calls ``harvest_step`` repeatedly until it reports
``done`` or ``paused``.

Questions that depend on a figure we can't capture are skipped and counted
(the plain-text stem alone would be unanswerable); tables are folded into the
stem text and kept. Any genuine figure image found is re-hosted locally.
"""
from __future__ import annotations
from utils import timeutil

from datetime import datetime

_KEY = 'mj_myschool_harvest'


def _cap(value, n):
    """Trim a string to a column's length so a long title (e.g. a Literature set
    text or a note-derived novel name up to ~140 chars) never blows up an INSERT
    into a bounded VARCHAR and pauses the whole harvest."""
    return value[:n] if isinstance(value, str) else value


# The exam-body label stored on each question, so the bank's exam-type filter can
# tell a JAMB download from a WAEC/NECO one (the scraper's exam key -> a label).
_EXAM_BODY = {'jamb': 'JAMB', 'waec': 'WAEC', 'neco': 'NECO', 'post-utme': 'Post-UTME'}


def _exam_body(exam):
    key = (exam or 'jamb').strip().lower()
    return _EXAM_BODY.get(key, key.upper() or 'JAMB')


def get_state():
    from models import SchoolSettings
    return SchoolSettings.get(_KEY, None)


def save_state(state):
    from models import SchoolSettings
    SchoolSettings.set(_KEY, state, value_type='json')


def _blank_counters():
    return dict(added=0, duplicates=0, skipped=0, needs_image=0,
                tables=0, images=0)


def start_harvest(subjects, exam='jamb', year_min=None, year_max=None, max_pages=60,
                  kinds=('objective',)):
    """Begin (or restart) a harvest. ``subjects`` is a list of
    ``{'id': subject_id, 'name': subject_name}``. Years default to a sensible
    JAMB span when unset. ``kinds``: 'objective' and/or 'theory' (theory only
    exists for WAEC / NECO). Returns the public state."""
    from utils import myschool as ms
    exam = (exam or 'jamb').strip().lower()
    kinds = [k for k in (kinds or ()) if k in ('objective', 'theory')] or ['objective']
    if exam not in ('waec', 'neco'):
        kinds = ['objective']
    y1 = int(year_min) if year_min else 2001
    y2 = int(year_max) if year_max else timeutil.now().year - 1
    if y1 > y2:
        y1, y2 = y2, y1
    years = list(range(y1, y2 + 1))
    cells = []
    for s in subjects:
        slug = ms.subject_slug(s['name'])
        for y in years:
            for k in kinds:
                cells.append({'subject_id': s['id'], 'subject': s['name'],
                              'slug': slug, 'year': y, 'kind': k})
    state = {
        'status': 'running' if cells else 'done',
        'exam': exam, 'kinds': kinds, 'cells': cells, 'ci': 0, 'ids': None,
        'run_since': timeutil.now().isoformat(timespec='seconds'), 'run_base_s': 0, 'seen': 0,
        'max_pages': int(max_pages), 'current': None,
        'per_subject': {}, 'found': {}, 'last_error': '',
        'subjects': sorted({c['subject'] for c in cells}),
        'updated_at': timeutil.now().isoformat(timespec='seconds'),
    }
    state.update(_blank_counters())
    save_state(state)
    return _public(state)


def start_novel_harvest(subject_id, subject_name, slug, novel, title):
    """Begin downloading every question myschool lists for one novel
    (``…/classroom/<slug>?novel=<novel>``) into the bank, tagged as novel
    questions on ``title``. Same engine, progress and Stop/Resume as a subject
    download; returns the public state."""
    cell = {'subject_id': subject_id, 'subject': subject_name, 'slug': slug,
            'novel': novel, 'title': title, 'year': None, 'kind': 'objective'}
    state = {
        'status': 'running', 'exam': 'jamb', 'kinds': ['objective'], 'cells': [cell], 'ci': 0,
        'ids': None, 'run_since': timeutil.now().isoformat(timespec='seconds'), 'run_base_s': 0,
        'seen': 0, 'max_pages': 120, 'current': None, 'per_subject': {}, 'found': {},
        'last_error': '', 'subjects': [subject_name], 'novel': title,
        'updated_at': timeutil.now().isoformat(timespec='seconds'),
    }
    state.update(_blank_counters())
    save_state(state)
    return _public(state)


def _deg(text):
    from utils.mock_figures import fix_degrees
    return fix_degrees(text)


def _rehost_image(url):
    """Re-host a genuine question figure locally as PNG; returns its static URL, or
    None. Handles both a hosted URL (``/storage/classroom/…`` NuxtImg) and an inline
    ``data:image/…;base64`` figure embedded straight in the page. Best-effort and
    never fatal."""
    try:
        import os
        import secrets
        from io import BytesIO
        from PIL import Image
        from flask import current_app
        if url.startswith('data:'):
            import base64
            b64 = url.split(',', 1)[1] if ',' in url else ''
            content = base64.b64decode(b64)
        else:
            import requests
            r = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
            if r.status_code != 200:
                return None
            content = r.content
        if not content or len(content) > 8 * 1024 * 1024:
            return None
        im = Image.open(BytesIO(content)).convert('RGB')
        im.thumbnail((1400, 1400))
        name = secrets.token_hex(8) + '.png'
        folder = os.path.join(current_app.root_path, 'static', 'uploads', 'mock_jamb')
        os.makedirs(folder, exist_ok=True)
        im.save(os.path.join(folder, name), 'PNG')
        # build the static URL directly (works in a request, a background job or a
        # test) — same result as url_for('static', …), no request context needed.
        static_path = (current_app.static_url_path or '/static').rstrip('/')
        return f'{static_path}/uploads/mock_jamb/{name}'
    except Exception:
        return None


def _valid_section(subject_name, section):
    try:
        from utils.jamb_blueprint import sections_for
        keys = {s['section'] for s in sections_for(subject_name)}
        return section if section in keys else None
    except Exception:
        return None


def _get_or_create_passage(subject_id, kind, body):
    """Find (or create) the shared bank passage for a comprehension/cloze stimulus,
    de-duplicated by its text so every question that quotes the same passage links
    to one ``MockJAMBPassage`` (mock_exam_id NULL = bank)."""
    from models import db, MockJAMBPassage
    from sqlalchemy import func
    p = MockJAMBPassage.query.filter_by(
        subject_id=subject_id, mock_exam_id=None, body=body).first()
    if p:
        return p
    base = (db.session.query(func.coalesce(func.max(MockJAMBPassage.order), 0))
            .filter(MockJAMBPassage.mock_exam_id.is_(None),
                    MockJAMBPassage.subject_id == subject_id).scalar())
    p = MockJAMBPassage(mock_exam_id=None, subject_id=subject_id,
                        section=kind, kind=kind, body=body, order=base + 1)
    db.session.add(p)
    db.session.flush()
    return p


def _process_one(cell, qid, state, session, html=None):
    from models import db, MockJAMBQuestion
    from sqlalchemy import func
    from utils import myschool as ms

    sid = cell['subject_id']
    # de-dup by the stable myschool question id
    if MockJAMBQuestion.query.filter_by(
            subject_id=sid, source='myschool', source_ref=str(qid)).first():
        state['duplicates'] += 1
        return
    kind = cell.get('kind') or 'objective'
    if html is None:
        url = (ms.novel_question_url(cell['slug'], cell['novel'], qid) if cell.get('novel')
               else ms.question_url(cell['slug'], state['exam'], cell['year'], qid, kind))
        html = ms.fetch(url, session)
    if not html:
        state['skipped'] += 1
        return
    if kind == 'theory':
        _save_theory(cell, qid, state, html)
        return
    p = ms.parse_detail(html)
    if not p:
        # no options at all: a theory question listed with the objectives — keep it
        # when this download includes theory. A page that shows option letters is
        # an objective question we couldn't read: never file it as theory.
        if 'theory' in (state.get('kinds') or []) and not ms.has_option_letters(html):
            _save_theory(cell, qid, state, html)
        else:
            state['skipped'] += 1
        return

    # English (and any passage subject): myschool's own instruction block is a more
    # reliable signal than keyword classification, so trust it — group passage
    # questions under a shared passage, and tag novel questions with the real book.
    # ``set_text`` is the recommended text named in the listing badge for THIS
    # question (English: the novel; Literature: the prose/drama/poetry text).
    set_text = (cell.get('texts') or {}).get(str(qid))
    passage = None
    year = cell['year']
    if cell.get('novel'):
        # from one novel's own list: a novel question on that book, whatever the
        # page's note says; its year is the one myschool files it under
        sec, top, sub = 'novel', cell['title'], None
        year = ms.question_exam_year(html, cell['slug'])[1]
    elif p.get('is_novel'):
        sec = 'novel'
        top = (p.get('novel_title') or set_text
               or ms.novel_for_year(cell['year']) or 'Recommended Novel')
        sub = None
    elif p.get('passage_text'):
        sec = ms.passage_kind(p['passage_text'], p['stem'])   # 'comprehension' | 'cloze'
        top, sub = None, None
        passage = _get_or_create_passage(sid, sec, p['passage_text'])
        sec = passage.section or sec          # every question of one passage in one section
    else:
        sec, top, sub = ms.classify(cell['subject'], p['stem'] + ' ' + ' '.join(p['options']),
                                    year=cell['year'], novel_title=set_text)
        # Tag with the recommended text named in the listing badge. For Literature the
        # badge is page-level and groups a text's questions, so any Literature question
        # carrying it (prose/drama/poetry OR a literary-appreciation question about the
        # text) is tagged with that title — mirroring how English novel questions carry
        # the book title. For English the badge is the novel, so it only applies to
        # genre questions (never to comprehension/cloze/oral).
        if set_text and (sec in ('prose', 'drama', 'poetry')
                         or ms.norm_subject(cell['subject']) == 'literature in english'):
            top = set_text
    # Literature's paper has no novel/comprehension/cloze section (those are English).
    # myschool's own note occasionally flags a Literature recommended-text question as a
    # "novel", or wraps an unseen extract as a passage — remap those to a real Literature
    # section (its novels are prose; any extract is appreciation) so the draw can serve
    # them, instead of _valid_section dropping the question to section=None (never shown).
    if ms.norm_subject(cell['subject']) == 'literature in english' and \
            sec in ('novel', 'comprehension', 'cloze'):
        if sec == 'novel' and not top:
            top = set_text or p.get('novel_title')
        sec = 'prose' if sec == 'novel' else 'appreciation'
    if not cell.get('novel'):
        sec = _valid_section(cell['subject'], sec)
    image_url = _rehost_image(p['image_url']) if p.get('image_url') else None
    if image_url:
        state['images'] += 1
    # A figure-dependent question with no image we could fetch is saved but held
    # out of exams (needs_image) until an admin supplies the diagram.
    needs_image = bool(p['figure_dependent']) and not image_url

    base = (db.session.query(func.coalesce(func.max(MockJAMBQuestion.order), 0))
            .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                    MockJAMBQuestion.subject_id == sid).scalar())
    db.session.add(MockJAMBQuestion(
        mock_exam_id=None, subject_id=sid, section=_cap(sec, 40),
        exam_body=_exam_body(state.get('exam')),
        passage_id=(passage.id if passage else None),
        question_text=p['stem'],
        option_a=_cap(_deg(p['options'][0]), 400), option_b=_cap(_deg(p['options'][1]), 400),
        option_c=_cap(_deg(p['options'][2]), 400), option_d=_cap(_deg(p['options'][3]), 400),
        option_e=(_cap(_deg(p['options'][4]), 400) if len(p['options']) > 4 else None),
        correct_option=_cap(p['correct'], 1),
        marks=1, topic=_cap(top, 100), subtopic=_cap(sub, 120),
        exam_year=(_cap(str(year), 8) if year else None),
        source='myschool', source_ref=_cap(str(qid), 40), image_url=_cap(image_url, 300),
        needs_image=needs_image, order=base + 1))
    db.session.commit()
    state['added'] += 1
    state['per_subject'][cell['subject']] = state['per_subject'].get(cell['subject'], 0) + 1
    if needs_image:
        state['needs_image'] = state.get('needs_image', 0) + 1
    if p['has_table']:
        state['tables'] += 1


def _rehost_answer_images(text):
    """Copy each picture in a theory answer onto this server (myschool blocks
    hot-linking); a picture that can't be copied is dropped."""
    import re
    if not text or '[img:' not in text:
        return text

    def one(m):
        url = m.group(1)
        if url.startswith('/static/'):
            return m.group(0)
        local = _rehost_image(url)
        return '[img: %s]' % local if local and local.startswith('/static/') else ''
    return re.sub(r'\[img:\s*([^\]\s]+)\s*\]', one, text)


def _save_theory(cell, qid, state, html):
    """Store one WAEC / NECO theory question (no options; model answer kept).
    It is tagged with its exam and type, so a JAMB mock never draws it."""
    from models import db, MockJAMBQuestion
    from sqlalchemy import func
    from utils import myschool as ms
    if ms.parse_detail(html) or ms.has_option_letters(html):   # an objective page, not theory
        state['skipped'] += 1
        return
    p = ms.parse_theory(html)
    if not p or not p.get('stem'):
        state['skipped'] += 1
        return
    sid = cell['subject_id']
    try:
        _sec, top, sub = ms.classify(cell['subject'], p['stem'], year=cell['year'])
    except Exception:
        top, sub = None, None
    image_url = _rehost_image(p['image_url']) if p.get('image_url') else None
    if image_url:
        state['images'] += 1
    needs_image = bool(p.get('figure_dependent')) and not image_url
    base = (db.session.query(func.coalesce(func.max(MockJAMBQuestion.order), 0))
            .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                    MockJAMBQuestion.subject_id == sid).scalar())
    q = MockJAMBQuestion(
        mock_exam_id=None, subject_id=sid, section=None, question_type='theory',
        exam_body=_exam_body(state.get('exam')),
        question_text=p['stem'], answer_text=_rehost_answer_images(p.get('answer')) or None,
        marks=1, topic=_cap(top, 100), subtopic=_cap(sub, 120),
        exam_year=_cap(str(cell['year']), 8),
        source='myschool', source_ref=_cap(str(qid), 40), image_url=_cap(image_url, 300),
        needs_image=needs_image, order=base + 1)
    db.session.add(q)
    db.session.commit()
    if not q.answer_text:                 # no answer came with it: the AI writes one
        try:
            from utils.theory_answer import follow_up
            follow_up([q])
        except Exception:
            pass
    state['added'] += 1
    state['theory'] = state.get('theory', 0) + 1
    state['per_subject'][cell['subject']] = state['per_subject'].get(cell['subject'], 0) + 1


def harvest_step(max_questions=6):
    """Advance the harvest by up to ``max_questions`` questions. Returns the
    public state. Safe to call repeatedly from the browser chunker."""
    from utils import myschool as ms
    state = get_state()
    if not state or state.get('status') != 'running':
        return _public(state)
    if not state.get('run_since'):           # a download started before the clock existed
        state['run_since'] = timeutil.now().isoformat(timespec='seconds')
    session = ms._session()
    processed = 0
    try:
        while processed < max_questions:
            if state['ci'] >= len(state['cells']):
                state['status'] = 'done'
                break
            cell = state['cells'][state['ci']]
            if state.get('ids') is None:
                state['current'] = {'subject': cell['subject'], 'year': cell['year']}
                # English & Literature: the listing badge names the year's set text
                # (English: the novel; Literature: the prose/drama/poetry text, which
                # varies by page) — capture it per question so the right title tags
                # each question.
                kind = cell.get('kind') or 'objective'
                if cell.get('novel'):
                    state['current'] = {'subject': cell['title'], 'year': ''}
                    state['ids'] = ms.list_novel_ids(cell['slug'], cell['novel'], session,
                                                     max_pages=state.get('max_pages', 120), delay=0.3)
                elif kind == 'objective' and ms.norm_subject(cell['subject']) in ('english language', 'literature in english'):
                    state['ids'], cell['texts'] = ms.list_ids_and_texts(
                        cell['slug'], state['exam'], cell['year'], session,
                        max_pages=state.get('max_pages', 60), delay=0.3)
                else:
                    # the subject's own list first; while myschool's list for it is
                    # empty, a stand-in subject's (Digital Technologies → Computer
                    # Studies), still saved under this subject
                    for slug in ms.listing_slugs(cell['slug']):
                        state['ids'] = ms.list_question_ids(
                            slug, state['exam'], cell['year'], session,
                            max_pages=state.get('max_pages', 60), delay=0.3, kind=kind)
                        if state['ids']:
                            if slug != cell['slug']:
                                cell['from_slug'] = slug
                            cell['slug'] = slug
                            break
                found = state.setdefault('found', {})
                found[cell['subject']] = found.get(cell['subject'], 0) + len(state['ids'])
                state['cell_total'] = len(state['ids'])       # for a bar that moves per question
            if not state['ids']:
                state['ci'] += 1
                state['ids'] = None
                state['cell_total'] = 0
                state['seen'] = state.get('seen', 0)
                continue
            qid = state['ids'].pop(0)
            _process_one(cell, qid, state, session)
            processed += 1
            state['seen'] = state.get('seen', 0) + 1
        state['last_error'] = ''
    except Exception as exc:                     # network hiccup → pausable
        from models import db
        db.session.rollback()
        state['status'] = 'paused'
        state['last_error'] = f'{type(exc).__name__}: {exc}'[:200]
    state['updated_at'] = timeutil.now().isoformat(timespec='seconds')
    save_state(state)
    return _public(state)


def pause_harvest():
    state = get_state()
    if state and state.get('status') == 'running':
        state['status'] = 'paused'
        state['run_base_s'] = _elapsed(state)
        state['run_since'] = None
        save_state(state)
    return _public(state)


def resume_harvest():
    state = get_state()
    if state and state.get('status') == 'paused':
        state['status'] = 'running'
        state['last_error'] = ''
        state['run_since'] = timeutil.now().isoformat(timespec='seconds')
        save_state(state)
    return _public(state)


def _elapsed(state):
    """Seconds spent downloading so far (pauses don't count)."""
    import datetime as _dt
    base = float(state.get('run_base_s') or 0)
    since = state.get('run_since')
    if since and state.get('status') == 'running':
        try:
            base += max(0.0, (timeutil.now() - _dt.datetime.fromisoformat(since)).total_seconds())
        except Exception:
            pass
    return base


def _public(state):
    """Trim the internal state to what the UI needs (drops the big id/cell lists)."""
    if not state:
        return {'status': 'none'}
    total = len(state.get('cells') or [])
    done_cells = min(state.get('ci', 0), total)
    # subjects that turned up no questions at all — usually not offered under the
    # chosen exam on myschool (only surfaced once we've looked at them).
    found = state.get('found', {})
    empty = []
    if state.get('status') == 'done':
        empty = [s for s in state.get('subjects', []) if found.get(s, 0) == 0]
    # Progress moves per QUESTION: finished subject-years plus the share of the
    # current one done (its question count is known once its list is read).
    frac = 0.0
    if state.get('status') == 'done':
        frac_done = 1.0
    else:
        ct = int(state.get('cell_total') or 0)
        left = len(state.get('ids') or [])
        if ct and done_cells < total:
            frac = (ct - left) / ct
        frac_done = ((done_cells + frac) / total) if total else 0.0
    cell_done = (int(state.get('cell_total') or 0) - len(state.get('ids') or [])) if state.get('ids') is not None else 0
    eta = None
    el = _elapsed(state)
    if state.get('status') == 'running' and 0.02 <= frac_done < 1 and el > 20:
        eta = int(el * (1 - frac_done) / frac_done)
    return {
        'status': state.get('status', 'none'),
        'runner': state.get('runner') or 'browser',
        'exam': state.get('exam'),
        'cells_total': total, 'cells_done': done_cells,
        'percent': round(100 * frac_done, 1),
        'cell_done': cell_done, 'cell_total': int(state.get('cell_total') or 0),
        'seen': state.get('seen', 0), 'elapsed_s': int(el), 'eta_s': eta,
        'added': state.get('added', 0), 'duplicates': state.get('duplicates', 0),
        'skipped': state.get('skipped', 0),
        'needs_image': state.get('needs_image', 0),
        'tables': state.get('tables', 0), 'images': state.get('images', 0),
        'theory': state.get('theory', 0), 'kinds': state.get('kinds') or ['objective'],
        'current': state.get('current'), 'per_subject': state.get('per_subject', {}),
        'empty_subjects': empty, 'novel': state.get('novel'),
        'last_error': state.get('last_error', ''), 'updated_at': state.get('updated_at'),
    }


_THEORY_CURSOR = 'mock_theory_refreshed_to_id'


def refresh_theory(limit=None, restart=False, delay=0.6, report=print, fetch=None):
    """Re-read downloaded theory questions from their myschool.ng page with the
    current parser — tables as real tables, model answers, and no advert banner
    taken as the figure — and save the result. Resumes where the last run
    stopped unless ``restart``. Returns counts."""
    import time
    from models import db, SchoolSettings, MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.mock_figures import source_link
    since = 0 if restart else int(SchoolSettings.get(_THEORY_CURSOR, 0) or 0)
    rows = (Q.query.filter(Q.question_type == 'theory', Q.source == 'myschool',
                           Q.source_ref.isnot(None), Q.mock_exam_id.is_(None), Q.id > since)
            .order_by(Q.id).all())
    out = {'checked': 0, 'updated': 0, 'not_read': 0, 'pictures_removed': 0, 'total': len(rows)}
    session = ms._session()
    get = fetch or (lambda url: ms.fetch(url, session))
    for i, q in enumerate(rows, 1):
        if limit and out['checked'] >= limit:
            break
        url, exact = source_link(q)
        html = get(url) if (url and exact) else None
        p = ms.parse_theory(html) if html else None
        out['checked'] += 1
        if not p or not p.get('stem'):
            out['not_read'] += 1
        else:
            q.question_text = p['stem']
            if p.get('answer'):
                q.answer_text = _rehost_answer_images(p['answer'])
            elif q.answer_text and ms._ANSWER_JUNK.search(q.answer_text):
                q.answer_text = None        # an earlier download saved myschool's button text
            new_img = _rehost_image(p['image_url']) if p.get('image_url') else None
            if q.image_url and not new_img:
                out['pictures_removed'] += 1
            q.image_url = _cap(new_img, 300)
            q.needs_image = bool(p.get('figure_dependent')) and not new_img
            out['updated'] += 1
        SchoolSettings.set(_THEORY_CURSOR, q.id, 'int')
        db.session.commit()
        if i % 25 == 0:
            report('  %d of %d checked, %d updated' % (i, len(rows), out['updated']))
        if delay and fetch is None:
            time.sleep(delay)
    return out



# ---- repairs for older WAEC papers (five options, A–E) ----------------------
_LOOKS_OBJECTIVE = __import__('re').compile(
    r"\boptions?\b|\bletters?\s+A\s*[-–]\s*[DE]\b|\bchoose\b|\bgap\b|\bblank\b|\bunderlined\b|"
    r"nearest in meaning|opposite in meaning|\bfills?\b|\bcompletes?\b", __import__('re').I)


def _repair_state(exam_key):
    return {'exam': exam_key, 'kinds': ['objective'], 'added': 0, 'duplicates': 0, 'skipped': 0,
            'needs_image': 0, 'images': 0, 'tables': 0, 'theory': 0, 'per_subject': {}, 'found': {},
            'seen': 0, 'last_error': ''}


def fix_mislabelled_theory(limit=None, every=False, delay=0.6, report=print, fetch=None):
    """Downloaded "theory" questions that are really objective (old WAEC papers
    had options A–E, which an earlier reader couldn't handle — cloze questions
    such as "choose the best option from letters A – E" ended up as theory).
    Each is re-read from its myschool page and, when the page has options, saved
    again as an objective question (with its passage) in place of the theory
    copy. Only questions whose wording looks objective are checked unless
    ``every``. Returns counts."""
    import time
    from models import db, MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.mock_figures import source_link
    rows = (Q.query.filter(Q.question_type == 'theory', Q.source == 'myschool', Q.source_ref.isnot(None),
                           Q.mock_exam_id.is_(None)).order_by(Q.id).all())
    if not every:
        rows = [q for q in rows if _LOOKS_OBJECTIVE.search(q.question_text or '')]
    out = {'checked': 0, 'converted': 0, 'still_theory': 0, 'not_read': 0, 'total': len(rows)}
    session = ms._session()
    get = fetch or (lambda url: ms.fetch(url, session))
    for i, q in enumerate(rows, 1):
        if limit and out['checked'] >= limit:
            break
        out['checked'] += 1
        url, exact = source_link(q)
        html = get(url) if (url and exact) else None
        if not html:
            out['not_read'] += 1
        elif not ms.parse_detail(html):
            out['still_theory'] += 1
        else:
            subject = q.subject
            cell = {'subject_id': q.subject_id, 'subject': subject.name if subject else '',
                    'slug': ms.subject_slug(subject.name if subject else ''),
                    'year': int(q.exam_year) if (q.exam_year or '').isdigit() else q.exam_year,
                    'kind': 'objective'}
            qid, exam_key = q.source_ref, (q.exam_body or 'waec').lower()
            db.session.delete(q)
            db.session.commit()
            st = _repair_state(exam_key)
            _process_one(cell, qid, st, session, html=html)
            out['converted'] += 1 if st['added'] else 0
        if i % 25 == 0:
            report('  %d of %d checked, %d made objective' % (i, len(rows), out['converted']))
        if delay and fetch is None:
            time.sleep(delay)
    return out


_OPTION_E_CURSOR = 'mock_option_e_checked_to_id'


def add_option_e(year_from=None, year_to=None, limit=None, restart=False, delay=0.6, report=print, fetch=None,
                 bodies=('WAEC', 'NECO')):
    """Older WAEC / NECO objective questions downloaded before five options
    (A–E) were read: re-read each page and add option E where it has one.
    Resumes where it stopped unless ``restart``. Returns counts."""
    import time
    from models import db, SchoolSettings, MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.mock_figures import source_link
    tag = '' if tuple(bodies) == ('WAEC', 'NECO') else ':' + ''.join(b[0] for b in bodies)
    cursor = (_OPTION_E_CURSOR + tag) if not (year_from or year_to) else '%s%s:%s-%s' % (
        _OPTION_E_CURSOR, tag, year_from or '', year_to or '')      # each exam + year range keeps its own place
    cursor = cursor[:50]
    since = 0 if restart else int(SchoolSettings.get(cursor, 0) or 0)
    q = Q.query.filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'), Q.source == 'myschool',
                       Q.source_ref.isnot(None), Q.mock_exam_id.is_(None), Q.option_e.is_(None),
                       Q.exam_body.in_(tuple(bodies)), Q.id > since)
    rows = [r for r in q.order_by(Q.id).all()
            if not (year_from or year_to) or ((r.exam_year or '').isdigit()
                                              and (not year_from or int(r.exam_year) >= year_from)
                                              and (not year_to or int(r.exam_year) <= year_to))]
    out = {'checked': 0, 'added_e': 0, 'not_read': 0, 'total': len(rows)}
    session = ms._session()
    get = fetch or (lambda url: ms.fetch(url, session))
    for i, r in enumerate(rows, 1):
        if limit and out['checked'] >= limit:
            break
        out['checked'] += 1
        url, exact = source_link(r)
        html = get(url) if (url and exact) else None
        p = ms.parse_detail(html) if html else None
        if not p:
            out['not_read'] += 1
        elif len(p['options']) > 4:
            r.option_e = _cap(_deg(p['options'][4]), 400)
            r.correct_option = _cap(p['correct'], 1)
            out['added_e'] += 1
        SchoolSettings.set(cursor[:50], r.id, 'int')
        db.session.commit()
        if i % 25 == 0:
            report('  %d of %d checked, option E added to %d' % (i, len(rows), out['added_e']))
        if delay and fetch is None:
            time.sleep(delay)
    return out


# ---- running the download on the server (background jobs worker) ----------
HARVEST_JOB = 'bank_harvest'
_JOB_BUDGET_S = 50          # one job works this long, then queues the next


def harvest_job_pending():
    """Is a server download job queued or running right now?"""
    from models import BackgroundJob
    try:
        return BackgroundJob.query.filter(BackgroundJob.kind == HARVEST_JOB,
                                          BackgroundJob.status.in_(('queued', 'running'))).first() is not None
    except Exception:
        return False


def queue_harvest_job():
    """Hand the download to the background worker (one job at a time)."""
    from utils import jobs
    state = get_state()
    if not state or state.get('status') != 'running':
        return _public(state)
    state['runner'] = 'server'
    save_state(state)
    if not harvest_job_pending():
        jobs.enqueue(HARVEST_JOB, {})
    return _public(get_state())


def ensure_harvest_job():
    """Self-heal: a server download marked running with no job behind it (the
    worker restarted mid-run) gets a new job. Called when the page checks status."""
    state = get_state()
    if state and state.get('status') == 'running' and state.get('runner') == 'server' \
            and not harvest_job_pending():
        from utils import jobs
        jobs.enqueue(HARVEST_JOB, {})
        return True
    return False


def run_harvest_job(job, budget_s=_JOB_BUDGET_S):
    """One background slice: download for ``budget_s`` seconds, then queue the
    next slice while the download is still running (Stop pauses it)."""
    import time
    from models import db
    from utils import jobs
    start = time.monotonic()
    pub = _public(get_state())
    while pub.get('status') == 'running' and time.monotonic() - start < budget_s:
        pub = harvest_step(max_questions=6)
    job.progress, job.total = pub.get('cells_done', 0), pub.get('cells_total', 0)
    job.message = '%s added · %s/%s subject-years' % (pub.get('added', 0), pub.get('cells_done', 0),
                                                      pub.get('cells_total', 0))
    db.session.commit()
    if pub.get('status') == 'running':
        jobs.enqueue(HARVEST_JOB, {}, branch_id=job.branch_id)
    return {'status': pub.get('status'), 'added': pub.get('added', 0)}


_TABLE_CURSOR = 'mock_tables_refreshed_to_id'


def refresh_tables(limit=None, restart=False, delay=0.6, report=print, fetch=None):
    """Re-read myschool questions that contain a table (question or answer) so
    blank cells keep their columns ("copy and complete the table": the given
    values had slid left into the wrong columns). Objective questions get their
    question text replaced; theory questions their text and model answer.
    Resumable; returns counts."""
    import time
    from sqlalchemy import or_
    from models import db, SchoolSettings, MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.mock_figures import source_link
    since = 0 if restart else int(SchoolSettings.get(_TABLE_CURSOR, 0) or 0)
    rows = (Q.query.filter(Q.source == 'myschool', Q.source_ref.isnot(None), Q.mock_exam_id.is_(None),
                           Q.id > since,
                           or_(Q.question_text.like('%[table:%'), Q.answer_text.like('%[table:%')))
            .order_by(Q.id).all())
    out = {'checked': 0, 'updated': 0, 'unchanged': 0, 'not_read': 0, 'total': len(rows)}
    session = ms._session()
    get = fetch or (lambda url: ms.fetch(url, session))
    for i, q in enumerate(rows, 1):
        if limit and out['checked'] >= limit:
            break
        url, exact = source_link(q)
        html = get(url) if (url and exact) else None
        out['checked'] += 1
        new_text, new_ans = None, None
        if html:
            if q.question_type == 'theory':
                p = ms.parse_theory(html)
                if p and p.get('stem'):
                    new_text = p['stem']
                    new_ans = _rehost_answer_images(p.get('answer')) or None
            else:
                p = ms.parse_detail(html)
                if p and p.get('stem'):
                    new_text = p['stem']
        if not new_text:
            out['not_read'] += 1
        elif new_text == q.question_text and (new_ans is None or new_ans == q.answer_text):
            out['unchanged'] += 1
        else:
            q.question_text = new_text
            if new_ans:
                q.answer_text = new_ans
            out['updated'] += 1
        SchoolSettings.set(_TABLE_CURSOR, q.id, 'int')
        db.session.commit()
        if i % 25 == 0:
            report('  %d of %d checked, %d updated' % (i, len(rows), out['updated']))
        if delay and fetch is None:
            time.sleep(delay)
    return out
