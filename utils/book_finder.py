"""Find a book from whatever the librarian or shopkeeper has: a typed or
scanned ISBN / barcode, or a photo of the cover, title page or copyright page.

Order of attempts for a code:
1. ``utils.isbn_lookup`` — every public catalogue at once, merged.
2. Claude with web search (when no catalogue knows the code): searches
   publisher sites, bookshops and library catalogues — where Nigerian school
   textbooks actually appear — and reports only a book whose page shows this
   ISBN / barcode.

For a photo, Claude reads the printed details (title, authors, publisher,
edition, ISBN…); an ISBN it reads is then looked up in the catalogues too and
the two are merged.

Answers are cached (``utils.cache``) so the same book costs nothing the
second time. Only the code or the book photo ever leaves the server — never
anything about students or staff. The AI steps switch themselves off without
ANTHROPIC_API_KEY or the ``anthropic`` package (or BOOK_AI_ENABLED=0).
"""
from __future__ import annotations

import base64
import json
import os
import re

from utils import cache
from utils import isbn_lookup as il

_HIT_TTL = 60 * 60 * 24 * 60        # a found book: two months
_MISS_TTL = 60 * 60 * 24 * 2        # nothing anywhere: try again in two days
_AI_MISS_TTL = 60 * 60 * 24 * 14    # the web search found nothing: two weeks

# Models that take the server-side refusal fallback.
_FALLBACK_MODELS = {'claude-opus-5-5', 'claude-opus-5', 'claude-fable-5-1', 'claude-fable-5-2',
                    'claude-sonnet-5-5'}

_last_error = ''

_BOOK_PROPS = {
    'found': {'type': 'boolean', 'description': 'True only if a page you read shows this exact ISBN/barcode for the book.'},
    'title': {'type': 'string'},
    'subtitle': {'type': 'string'},
    'author': {'type': 'string', 'description': 'All authors/editors, comma-separated.'},
    'publisher': {'type': 'string'},
    'edition': {'type': 'string', 'description': 'e.g. "3rd edition" or "Revised 2019"; empty if unknown.'},
    'publication_year': {'type': 'integer', 'description': '0 if unknown.'},
    'language': {'type': 'string'},
    'subject': {'type': 'string', 'description': 'School subject, e.g. Mathematics, English Language, Basic Science.'},
    'class_level': {'type': 'string', 'description': 'Class it is written for, e.g. JSS 1, SSS 2, Primary 4; empty if not a class textbook.'},
    'keywords': {'type': 'string', 'description': 'A few comma-separated search words.'},
    'description': {'type': 'string', 'description': 'One or two plain sentences about the book.'},
    'isbn13': {'type': 'string'},
    'isbn10': {'type': 'string'},
    'confidence': {'type': 'string', 'enum': ['high', 'medium', 'low']},
    'evidence_url': {'type': 'string', 'description': 'The page that shows this ISBN/barcode with the book.'},
}
_BOOK_SCHEMA = {'type': 'object', 'additionalProperties': False,
                'properties': _BOOK_PROPS, 'required': list(_BOOK_PROPS)}

_PHOTO_PROPS = {k: v for k, v in _BOOK_PROPS.items() if k not in ('found', 'evidence_url', 'confidence')}
_PHOTO_PROPS = {'readable': {'type': 'boolean', 'description': 'False when this is not a book or nothing can be read.'},
                **_PHOTO_PROPS}
_PHOTO_SCHEMA = {'type': 'object', 'additionalProperties': False,
                 'properties': _PHOTO_PROPS, 'required': list(_PHOTO_PROPS)}

_WEB_SYSTEM = (
    "You identify books for a Nigerian school's library and bookshop from an ISBN or a barcode. "
    "Search the web: publishers' sites (e.g. Learn Africa, University Press Plc, Evans, Macmillan "
    "Nigeria, Longman Nigeria, Spectrum, Rasmed, Africana First, Cambridge, Oxford), bookshops "
    "(e.g. Jumia, Konga, Roving Heights, Amazon), library catalogues and WorldCat. Try the number "
    "with and without dashes, and its ISBN-10/ISBN-13 forms. Accept a book only when a page you "
    "read shows this exact number for it; never guess from a similar title. Then call record_book "
    "once with what that page shows (found=false if no page confirmed the number). Leave a field "
    "empty rather than inventing it.")

_PHOTO_PROMPT = (
    "This photo shows a book (cover, spine, title page, back cover or copyright page) in a "
    "Nigerian school library or bookshop. Read what is printed: title, subtitle, all authors/"
    "editors, publisher, edition, year, language and any ISBN (ISBN-13 and/or ISBN-10, digits "
    "only). From the title and cover, give the school subject and, for a class textbook, the "
    "class it is for (e.g. JSS 2, SSS 1, Primary 5). Only report what you can read or clearly "
    "tell from the book; leave the rest empty and publication_year 0.")


def _cfg():
    from config import Config
    from utils.waec_ocr import _anthropic_installed      # found without the slow import
    installed = _anthropic_installed()
    return {
        'enabled': bool(getattr(Config, 'BOOK_AI_ENABLED', True)),
        'auto': bool(getattr(Config, 'BOOK_AI_AUTO', True)),
        'model': os.environ.get('BOOK_AI_MODEL') or getattr(Config, 'BOOK_AI_MODEL', 'claude-opus-5-5'),
        'effort': os.environ.get('BOOK_AI_EFFORT') or getattr(Config, 'BOOK_AI_EFFORT', 'medium'),
        'key': os.environ.get('ANTHROPIC_API_KEY', ''),
        'installed': installed,
    }


def ai_available():
    c = _cfg()
    return bool(c['enabled'] and c['key'] and c['installed'])


def last_error():
    return _last_error


def _note_error(exc):
    global _last_error
    msg = str(exc) or exc.__class__.__name__
    low = msg.lower()
    if 'credit balance' in low or 'billing' in low:
        _last_error = 'The AI account has no credit left — add credit at console.anthropic.com.'
    elif 'rate' in low and 'limit' in low:
        _last_error = 'The AI service is busy — wait a moment and try again.'
    else:
        _last_error = 'The AI search failed: ' + msg[:160]


def _client():
    import anthropic
    return anthropic.Anthropic(api_key=_cfg()['key'], timeout=120.0)


def _create(client, **kw):
    """One Messages request; on the models that support it, a refused request
    is retried server-side on the fallback model."""
    model = _cfg()['model']
    if model in _FALLBACK_MODELS:
        return client.beta.messages.create(model=model, betas=['server-side-fallback-2026-07-01'],
                                           fallbacks='default', **kw)
    return client.messages.create(model=model, **kw)


def _digits(s):
    return re.sub(r'[^0-9X]', '', (s or '').upper())


def _clean(rec, parsed=None, source='Web search (AI)'):
    """The model's record in the catalogue shape, or None when it found
    nothing or names a different ISBN from the one asked about."""
    if not isinstance(rec, dict) or not (rec.get('title') or '').strip():
        return None
    if 'found' in rec and not rec.get('found'):
        return None
    isbn13, isbn10 = _digits(rec.get('isbn13')), _digits(rec.get('isbn10'))
    if parsed and parsed.get('kind') == 'isbn':
        asked = {parsed.get('isbn13'), parsed.get('isbn10'), parsed.get('code')} - {'', None}
        named = {isbn13, isbn10} - {''}
        if named and not (named & asked):
            return None                       # a different book: don't fill in the wrong one
    year = rec.get('publication_year') or None
    try:
        year = int(year) if year and 1400 < int(year) < 2100 else None
    except (TypeError, ValueError):
        year = None
    out = {
        'title': rec.get('title', '').strip()[:200], 'subtitle': (rec.get('subtitle') or '').strip()[:200],
        'author': (rec.get('author') or '').strip()[:150], 'publisher': (rec.get('publisher') or '').strip()[:120],
        'edition': (rec.get('edition') or '').strip()[:40], 'publication_year': year,
        'language': (rec.get('language') or '').strip()[:40], 'subject': (rec.get('subject') or '').strip()[:80],
        'class_level': (rec.get('class_level') or '').strip()[:40],
        'keywords': (rec.get('keywords') or '').strip()[:255],
        'description': (rec.get('description') or '').strip()[:2000],
        'cover_url': '', 'page_count': None, 'source': source, 'sources': [source], 'ai': True,
        'confidence': rec.get('confidence') or 'medium',
        'evidence_url': (rec.get('evidence_url') or '').strip()
        if str(rec.get('evidence_url') or '').startswith('http') else '',
    }
    isbn = isbn13 if il.ean13_valid(isbn13) else (il._isbn10_to_13(isbn10) if il.isbn10_valid(isbn10) else '')
    if isbn:
        out['isbn'] = isbn
    return out


def web_lookup(parsed):
    """Ask Claude to find the book on the web. ``parsed`` is ``parse_code``'s
    result. Returns a book dict (``ai`` True) or None."""
    global _last_error
    _last_error = ''
    if not ai_available() or not parsed.get('code'):
        return None
    code = parsed['code']
    if parsed.get('kind') == 'isbn':
        forms = ', '.join(x for x in {parsed.get('isbn13'), parsed.get('isbn10')} if x) or code
        ask = f'Find the book with ISBN {code} (forms: {forms}).'
    else:
        ask = (f'Find the book or school item sold under barcode {code}. It is not an ISBN, so look for '
               'bookshop or publisher listings that show this barcode.')
    tools = [
        {'type': 'web_search_20260318', 'name': 'web_search', 'max_uses': 6},
        {'name': 'record_book', 'description': 'Record the book you identified (or found=false). Call it once, at the end.',
         'input_schema': _BOOK_SCHEMA, 'strict': True},
    ]
    messages = [{'role': 'user', 'content': ask}]
    try:
        client = _client()
        for _ in range(5):
            resp = _create(client, max_tokens=16000, system=_WEB_SYSTEM, tools=tools, messages=messages,
                           output_config={'effort': _cfg()['effort']})
            if resp.stop_reason == 'refusal':
                return None
            call = next((b for b in resp.content if getattr(b, 'type', '') == 'tool_use'
                         and getattr(b, 'name', '') == 'record_book'), None)
            if call is not None:
                return _clean(call.input if isinstance(call.input, dict) else {}, parsed)
            messages.append({'role': 'assistant', 'content': resp.content})
            if resp.stop_reason != 'pause_turn':     # finished without recording: ask once more
                messages.append({'role': 'user', 'content': 'Call record_book now with what you found '
                                 '(found=false if no page confirmed the number).'})
        return None
    except Exception as exc:          # never break the book form over the AI
        _note_error(exc)
        return None


def shrink_photo(image_bytes, max_side=1568):
    """A phone photo resized to what the model reads (long side 1568px) as a
    JPEG — smaller upload, fewer tokens. Returns (bytes, media_type); the
    original when it can't be decoded."""
    try:
        from io import BytesIO
        from PIL import Image, ImageOps
        im = Image.open(BytesIO(image_bytes))
        im = ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((max_side, max_side))
        out = BytesIO()
        im.save(out, 'JPEG', quality=85)
        return out.getvalue(), 'image/jpeg'
    except Exception:
        return image_bytes, 'image/jpeg'


def read_photo(image_bytes, media_type='image/jpeg'):
    """Read a book photo. Returns a book dict (``ai`` True) or None."""
    global _last_error
    _last_error = ''
    if not ai_available() or not image_bytes:
        return None
    if media_type not in ('image/jpeg', 'image/png', 'image/gif', 'image/webp'):
        media_type = 'image/jpeg'
    try:
        client = _client()
        resp = _create(client, max_tokens=4000, output_config={
            'effort': 'low', 'format': {'type': 'json_schema', 'schema': _PHOTO_SCHEMA}},
            messages=[{'role': 'user', 'content': [
                {'type': 'image', 'source': {'type': 'base64', 'media_type': media_type,
                                             'data': base64.standard_b64encode(image_bytes).decode('ascii')}},
                {'type': 'text', 'text': _PHOTO_PROMPT}]}])
        if resp.stop_reason == 'refusal':
            return None
        text = next((b.text for b in resp.content if getattr(b, 'type', '') == 'text'), '')
        rec = json.loads(text or '{}')
        if not rec.get('readable', True):
            _last_error = 'No book details could be read from that photo — try the cover or the copyright page, in good light.'
            return None
        return _clean(rec, None, 'Photo (AI)')
    except Exception as exc:
        _note_error(exc)
        return None


def _testing():
    try:
        from flask import current_app
        return bool(current_app.config.get('TESTING'))
    except Exception:
        return False


def _key(code):
    return 'bookfind:v1:' + code


def find(raw, *, ai='auto', budget=None):
    """Everything known about a typed or scanned code.

    ``ai``: 'auto' (web search only when no catalogue has it, if enabled),
    'force' (search the web even if a catalogue had it — to fill blanks), or
    'off'. ``budget`` (optional) is called just before a web search and
    returns False to skip it (a per-user AI allowance). Returns {'parsed',
    'book' (dict or None), 'found', 'ai_used', 'ai_available', 'error',
    'warning'}."""
    parsed = il.parse_code(raw)
    res = {'parsed': parsed, 'book': None, 'found': False, 'ai_used': False,
           'ai_available': ai_available(), 'error': '', 'warning': ''}
    if not parsed['code'] or (parsed['kind'] == '' and not parsed['valid']):
        res['error'] = parsed['message'] or 'Enter an ISBN or barcode.'
        return res
    if parsed['kind'] == 'isbn' and not parsed['valid']:
        # Some local publishers print ISBNs with a wrong check digit, so a bad
        # one is still searched — with a warning in case it was mistyped.
        res['warning'] = parsed['message']
    code = parsed['isbn'] or parsed['code']
    if _testing():                  # each test stubs the catalogues afresh
        cache.delete(_key(code))
    cached = cache.get_json(_key(code)) or {}
    book = cached.get('book')
    if not cached and parsed['kind'] == 'isbn':
        book = il.lookup_isbn(parsed['isbn'])
        cache.set_json(_key(code), {'book': book, 'ai_tried': False}, ttl=_HIT_TTL if book else _MISS_TTL)
        cached = {'book': book, 'ai_tried': False}
    want_ai = ai == 'force' or (ai == 'auto' and _cfg()['auto'] and not book)
    if want_ai and ai_available() and (ai == 'force' or not cached.get('ai_tried')):
        if budget is not None and not budget():
            res['error'] = 'You have used your AI book searches for now — try again later.'
            want_ai = False
    if want_ai and ai_available() and (ai == 'force' or not cached.get('ai_tried')):
        found = web_lookup(parsed)
        res['ai_used'] = True
        if found:
            book = il.merge_results([book, found]) if book else found
            if book is not found:
                book['ai'] = True
                for k in ('evidence_url', 'confidence', 'class_level'):
                    if found.get(k) and not book.get(k):
                        book[k] = found[k]
        cache.set_json(_key(code), {'book': book, 'ai_tried': True},
                       ttl=_HIT_TTL if book else _AI_MISS_TTL)
        if not found and last_error():
            res['error'] = last_error()
    if book:
        book = dict(book)
        if parsed['kind'] == 'isbn':
            book['isbn'] = parsed['isbn']
        else:
            book.setdefault('barcode', parsed['code'])
    res['book'] = book
    res['found'] = bool(book)
    return res


def find_from_photo(image_bytes, media_type='image/jpeg'):
    """Read a photo, then look up any ISBN it shows in the catalogues and merge.
    Returns the same shape as ``find``."""
    res = {'parsed': None, 'book': None, 'found': False, 'ai_used': True,
           'ai_available': ai_available(), 'error': ''}
    if not ai_available():
        res['error'] = 'Reading book photos needs the AI service, which isn’t set up for this school.'
        res['ai_used'] = False
        return res
    read = read_photo(image_bytes, media_type)
    if not read:
        res['error'] = last_error() or 'No book details could be read from that photo.'
        return res
    book = read
    if read.get('isbn'):
        parsed = il.parse_code(read['isbn'])
        res['parsed'] = parsed
        if parsed['valid']:
            cat = il.lookup_isbn(parsed['isbn'])
            if cat:
                merged = il.merge_results([cat, read])     # the catalogue leads; the photo fills gaps
                merged['class_level'] = read.get('class_level', '')
                merged['ai'] = True
                book = merged
            book['isbn'] = parsed['isbn']
    res['book'] = book
    res['found'] = True
    return res
