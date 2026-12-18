"""Book finder: code parsing, merging catalogues, and the AI fallback (with a
fake Anthropic client — no network)."""
import io
import json
from types import SimpleNamespace as NS

import pytest

import utils.book_finder as bf
import utils.isbn_lookup as il
from config import Config
from tests.conftest import login_token


# ── parse_code ────────────────────────────────────────────────────────────────
@pytest.mark.parametrize('raw,kind,isbn,valid', [
    ('978-978-153-523-9', 'isbn', '9789781535239', True),
    ('ISBN: 0-306-40615-2', 'isbn', '9780306406157', True),
    ('9780306406157 51299', 'isbn', '9780306406157', True),       # price add-on
    ('978O3O64O6157', 'isbn', '9780306406157', True),             # O for 0
    ('9780306406158', 'isbn', '9780306406158', False),            # bad check digit
    ('5901234123457', 'ean', '', True),
    ('036000291452', 'upc', '', True),
])
def test_parse_code(raw, kind, isbn, valid):
    p = il.parse_code(raw)
    assert p['kind'] == kind and p['isbn'] == isbn and p['valid'] is valid
    if not valid:
        assert p['message']


def test_parse_code_rejects_free_text():
    p = il.parse_code('new general mathematics')
    assert not p['code'] or not p['valid']


# ── merging ──────────────────────────────────────────────────────────────────
def test_merge_fills_blanks_from_later_sources():
    a = {'title': 'New General Mathematics', 'author': '', 'publisher': 'Pearson',
         'source': 'Open Library', 'keywords': 'maths'}
    b = {'title': 'NGM', 'author': 'M.F. Macrae', 'publisher': 'Other', 'page_count': 240,
         'cover_url': 'https://x/c.jpg', 'source': 'Google Books', 'keywords': 'algebra'}
    m = il.merge_results([a, b])
    assert m['title'] == 'New General Mathematics' and m['publisher'] == 'Pearson'   # first leads
    assert m['author'] == 'M.F. Macrae' and m['page_count'] == 240
    assert m['cover_url'] == 'https://x/c.jpg'
    assert m['sources'] == ['Open Library', 'Google Books']
    assert 'maths' in m['keywords'] and 'algebra' in m['keywords']


def test_lookup_merges_every_source(monkeypatch):
    for name in il.SOURCE_NAMES:
        monkeypatch.setattr(il, name, lambda isbn: None)
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: {'title': 'Book', 'source': 'Open Library'})
    monkeypatch.setattr(il, '_from_isbndb', lambda isbn: {'title': 'Book', 'author': 'Ade', 'source': 'ISBNdb'})
    r = il.lookup_isbn('9780306406157')
    assert r['author'] == 'Ade' and r['sources'] == ['Open Library', 'ISBNdb']


def test_google_text_only_accepts_the_same_isbn(monkeypatch):
    other = {'items': [{'volumeInfo': {'title': 'Wrong', 'industryIdentifiers': [
        {'type': 'ISBN_13', 'identifier': '9781111111111'}]}}]}
    right = {'items': [{'volumeInfo': {'title': 'Right', 'industryIdentifiers': [
        {'type': 'ISBN_10', 'identifier': '0306406152'}]}}]}
    monkeypatch.setattr(il, 'get_json', lambda url, *a, **k: NS(ok=True, json=lambda: other))
    assert il._from_google_text('9780306406157') is None
    monkeypatch.setattr(il, 'get_json', lambda url, *a, **k: NS(ok=True, json=lambda: right))
    assert il._from_google_text('9780306406157')['title'] == 'Right'


# ── the AI ───────────────────────────────────────────────────────────────────
class FakeMessages:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def create(self, **kw):
        self.calls.append(kw)
        return self.replies.pop(0)


class FakeClient:
    def __init__(self, replies):
        self.messages = FakeMessages(replies)
        self.beta = NS(messages=self.messages)


def _tool(rec):
    return NS(stop_reason='tool_use', content=[NS(type='tool_use', name='record_book', input=rec, id='t1')])


BOOK = {'found': True, 'title': 'Comprehensive Biology for SSS', 'subtitle': '', 'author': 'Ade Bello',
        'publisher': 'Tonad', 'edition': '3rd', 'publication_year': 2019, 'language': 'English',
        'subject': 'Biology', 'class_level': 'SSS 2', 'keywords': 'biology', 'description': '',
        'isbn13': '9780306406157', 'isbn10': '', 'confidence': 'high',
        'evidence_url': 'https://shop.example/bio'}


@pytest.fixture
def ai_on(monkeypatch):
    monkeypatch.setattr(bf, 'ai_available', lambda: True)
    monkeypatch.setattr(bf, '_cfg', lambda: {'enabled': True, 'auto': True, 'model': 'claude-opus-5-5',
                                             'effort': 'medium', 'key': 'x', 'installed': True})
    for name in il.SOURCE_NAMES:
        monkeypatch.setattr(il, name, lambda isbn: None)
    for code in ('9780306406157', '9780306406158'):
        bf.cache.delete(bf._key(code))
    yield
    for code in ('9780306406157', '9780306406158'):
        bf.cache.delete(bf._key(code))


def _use(monkeypatch, replies):
    fc = FakeClient(replies)
    monkeypatch.setattr(bf, '_client', lambda: fc)
    return fc


def test_web_lookup_records_the_book(ai_on, monkeypatch):
    pause = NS(stop_reason='pause_turn', content=[NS(type='server_tool_use', name='web_search')])
    fc = _use(monkeypatch, [pause, _tool(BOOK)])
    r = bf.find('9780306406157')
    assert r['found'] and r['ai_used']
    b = r['book']
    assert b['title'] == 'Comprehensive Biology for SSS' and b['ai'] and b['class_level'] == 'SSS 2'
    assert b['isbn'] == '9780306406157' and b['evidence_url'] == 'https://shop.example/bio'
    # only the code went to the AI; the fallback and web search are on
    sent = json.dumps(fc.messages.calls[0]['messages'][0])
    assert '9780306406157' in sent
    assert fc.messages.calls[0]['fallbacks'] == 'default'
    assert any(t.get('type', '').startswith('web_search') for t in fc.messages.calls[0]['tools'])
    assert len(fc.messages.calls) == 2                 # resumed after pause_turn


def test_web_lookup_rejects_a_different_isbn(ai_on, monkeypatch):
    _use(monkeypatch, [_tool({**BOOK, 'isbn13': '9781111111116'})])
    assert bf.find('9780306406157')['found'] is False


def test_refusal_and_errors_never_break_the_form(ai_on, monkeypatch):
    _use(monkeypatch, [NS(stop_reason='refusal', content=[])])
    assert bf.find('9780306406157')['found'] is False

    def boom():
        raise RuntimeError('Your credit balance is too low')
    monkeypatch.setattr(bf, '_client', boom)
    r = bf.find('9780306406157', ai='force')
    assert r['found'] is False and 'credit' in r['error']


def test_ai_skipped_when_a_catalogue_has_it(ai_on, monkeypatch):
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: {'title': 'Known', 'source': 'Open Library'})
    fc = _use(monkeypatch, [])
    r = bf.find('9780306406157')
    assert r['found'] and not r['ai_used'] and fc.messages.calls == []


def test_force_fills_blanks_but_catalogue_leads(ai_on, monkeypatch):
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: {'title': 'Known title', 'source': 'Open Library'})
    _use(monkeypatch, [_tool(BOOK)])
    b = bf.find('9780306406157', ai='force')['book']
    assert b['title'] == 'Known title' and b['author'] == 'Ade Bello' and b['ai']


def test_budget_stops_ai(ai_on, monkeypatch):
    fc = _use(monkeypatch, [_tool(BOOK)])
    r = bf.find('9780306406157', budget=lambda: False)
    assert not r['found'] and 'AI book searches' in r['error'] and fc.messages.calls == []


def test_misses_are_cached(ai_on, monkeypatch):
    monkeypatch.setattr(bf, '_testing', lambda: False)
    bf.cache.delete(bf._key('9780306406157'))
    fc = _use(monkeypatch, [NS(stop_reason='end_turn', content=[NS(type='text', text='nothing')]),
                            NS(stop_reason='end_turn', content=[NS(type='text', text='nothing')])] * 3)
    bf.find('9780306406157')
    n = len(fc.messages.calls)
    bf.find('9780306406157')                       # second time: no new AI call
    assert len(fc.messages.calls) == n
    bf.cache.delete(bf._key('9780306406157'))


def test_bad_check_digit_is_still_searched(ai_on, monkeypatch):
    seen = []
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: seen.append(isbn) or None)
    monkeypatch.setattr(bf, 'ai_available', lambda: False)
    r = bf.find('9780306406158')
    assert r['warning'] and seen


def test_photo_reads_then_looks_up(ai_on, monkeypatch):
    rec = {**BOOK, 'readable': True}
    _use(monkeypatch, [NS(stop_reason='end_turn', content=[NS(type='text', text=json.dumps(rec))])])
    monkeypatch.setattr(il, '_from_openlibrary', lambda isbn: {'title': 'Catalogue title', 'source': 'Open Library'})
    r = bf.find_from_photo(b'img', 'image/jpeg')
    assert r['found'] and r['book']['title'] == 'Catalogue title' and r['book']['author'] == 'Ade Bello'


def test_shrink_photo_makes_a_small_jpeg():
    from PIL import Image
    buf = io.BytesIO()
    Image.new('RGB', (4000, 3000), 'white').save(buf, 'PNG')
    data, mt = bf.shrink_photo(buf.getvalue())
    im = Image.open(io.BytesIO(data))
    assert mt == 'image/jpeg' and max(im.size) == 1568


# ── endpoints ────────────────────────────────────────────────────────────────
def _admin(app):
    c = app.test_client()
    c.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': login_token(c)})
    return c


def test_library_lookup_endpoint_uses_ai(app, ai_on, monkeypatch):
    _use(monkeypatch, [_tool(BOOK)])
    j = _admin(app).get('/library/api/isbn-lookup?isbn=9780306406157&ai=force').get_json()
    assert j['found'] and j['ai_used'] and j['book']['class_level'] == 'SSS 2'


def test_library_lookup_endpoint_ai_off(app, ai_on, monkeypatch):
    fc = _use(monkeypatch, [])
    j = _admin(app).get('/library/api/isbn-lookup?isbn=9780306406157&ai=off').get_json()
    assert j['found'] is False and fc.messages.calls == []


def test_library_lookup_rejects_free_text(app):
    r = _admin(app).get('/library/api/isbn-lookup?isbn=hello')
    assert r.status_code == 400


def test_photo_endpoints(app, ai_on, monkeypatch):
    rec = {**BOOK, 'readable': True}
    reply = NS(stop_reason='end_turn', content=[NS(type='text', text=json.dumps(rec))])
    _use(monkeypatch, [reply, reply])
    c = _admin(app)
    from tests.conftest import page_token
    tok = page_token(c)
    from PIL import Image
    buf = io.BytesIO(); Image.new('RGB', (50, 50)).save(buf, 'JPEG')
    j = c.post('/library/api/book-photo', data={'photo': (io.BytesIO(buf.getvalue()), 'b.jpg'),
               '_csrf_token': tok}, content_type='multipart/form-data',
               headers={'X-Requested-With': 'fetch'}).get_json()
    assert j['found'] and j['book']['title'] == 'Comprehensive Biology for SSS'
    j = c.post('/sales/api/book-photo', data={'file': (io.BytesIO(buf.getvalue()), 'b.jpg'),
               '_csrf_token': tok}, content_type='multipart/form-data',
               headers={'X-Requested-With': 'fetch'}).get_json()
    assert j['found'] and j['product']['name'].startswith('Comprehensive Biology')
    r = c.post('/library/api/book-photo', data={'_csrf_token': tok}, headers={'X-Requested-With': 'fetch'})
    assert r.status_code == 400
