"""Look up book metadata by ISBN across several public catalogues/aggregators
— Open Library (twice, via two differently-indexed endpoints), Google Books
(by ISBN and by full text), the Internet Archive, Crossref, and (optionally,
once a key is configured) ISBNdb — so a title missing from one source is often
still found in another. See ``_sources()`` for the exact list and order.

Every catalogue that knows the book contributes: the best one's title wins and
blanks (publisher, year, description, cover picture, pages…) are filled from
the others. ``parse_code`` makes sense of whatever was typed or scanned (dashes,
"ISBN …" labels, barcode price add-ons, look-alike letters, check digits).

Uses the stdlib-based ``utils.http`` client (proxy/timeout-safe) so a
mismatched ``requests`` can't hang the request. Never raises — every source is
individually try/excepted so one failing or timing out never blocks the rest.
For books no catalogue knows, see ``utils.book_finder`` (adds a web search).
"""
from __future__ import annotations

import re

from utils.http import get_json

_YEAR = re.compile(r'(\d{4})')


def normalise_isbn(raw):
    """Strip separators; keep digits and a trailing X. Returns '' if implausible."""
    s = re.sub(r'[^0-9Xx]', '', (raw or '')).upper()
    return s if len(s) in (10, 13) else ''


def _isbn13_to_10(isbn13):
    """The ISBN-10 equivalent of a 978-prefixed ISBN-13, or '' when there isn't
    one (979-prefixed codes have no ISBN-10)."""
    if len(isbn13) != 13 or not isbn13.startswith('978'):
        return ''
    core = isbn13[3:12]
    s = sum((10 - i) * int(d) for i, d in enumerate(core))
    check = (11 - (s % 11)) % 11
    return core + ('X' if check == 10 else str(check))


def _isbn10_to_13(isbn10):
    """The ISBN-13 (978-prefixed) equivalent of an ISBN-10."""
    if len(isbn10) != 10:
        return ''
    core = '978' + isbn10[:9]
    s = sum((1 if i % 2 == 0 else 3) * int(d) for i, d in enumerate(core))
    return core + str((10 - (s % 10)) % 10)


def _alternate_isbn(isbn):
    """The other ISBN form (10↔13) for the same book, or '' if none."""
    if len(isbn) == 13:
        return _isbn13_to_10(isbn)
    if len(isbn) == 10:
        return _isbn10_to_13(isbn)
    return ''


def isbn10_valid(s):
    """True when a 10-character ISBN's check digit is right."""
    if len(s) != 10 or not s[:9].isdigit() or not (s[9].isdigit() or s[9] == 'X'):
        return False
    total = sum((10 - i) * int(d) for i, d in enumerate(s[:9])) + (10 if s[9] == 'X' else int(s[9]))
    return total % 11 == 0


def ean13_valid(s):
    """True when a 13-digit EAN / ISBN-13 check digit is right."""
    if len(s) != 13 or not s.isdigit():
        return False
    return sum((1 if i % 2 == 0 else 3) * int(d) for i, d in enumerate(s)) % 10 == 0


# Letters a camera or a person often puts in place of digits on a barcode line.
_LOOKALIKE = str.maketrans({'O': '0', 'Q': '0', 'D': '0', 'I': '1', 'L': '1', '|': '1',
                            'S': '5', 'B': '8', 'Z': '2', 'G': '6'})
_ISBN_LABEL = re.compile(r'ISBN(?:-?1[03])?\s*[:#]?\s*([0-9OQDILSBZG|X][0-9OQDILSBZG|X\s\-–.]{8,22})', re.I)
_BAD_DIGIT = 'That ISBN’s last digit doesn’t match — check it was typed or scanned correctly.'


def parse_code(raw):
    """Make sense of whatever was typed or scanned: an ISBN with or without
    dashes, "ISBN 978-978-…" copied from a page, the number under a barcode
    (with its 2- or 5-digit price add-on), an old 9-digit SBN, a shop EAN or
    a UPC. Look-alike letters are read as digits (O→0, I→1, S→5…).

    Returns {'code', 'kind', 'isbn', 'isbn13', 'isbn10', 'valid', 'message'}:
    kind is 'isbn', 'ean' (a product barcode that isn't a book number), 'upc'
    or '' (nothing usable); ``isbn`` is the ISBN-13 when there is one."""
    text = (raw or '').strip()
    out = {'code': '', 'kind': '', 'isbn': '', 'isbn13': '', 'isbn10': '', 'valid': False, 'message': ''}
    if not text:
        out['message'] = 'Enter or scan an ISBN or barcode.'
        return out
    m = _ISBN_LABEL.search(text)
    chunk = re.sub(r'[\s\-–.:]', '', m.group(1) if m else text).upper()
    body = chunk[:-1] if (len(chunk) == 10 and chunk.endswith('X')) else chunk
    letters = [c for c in body if not c.isdigit()]
    if chunk and len(letters) <= max(2, len(chunk) // 3) and all(c in 'OQDILSBZG|' for c in letters):
        # mostly digits, and every letter looks like one: read them as digits
        if len(chunk) == 10 and chunk.endswith('X'):
            chunk = chunk[:-1].translate(_LOOKALIKE) + 'X'
        else:
            chunk = chunk.translate(_LOOKALIKE)
    code = re.sub(r'[^0-9X]', '', chunk)
    if 'X' in code[:-1]:
        code = code.replace('X', '')
    if len(code) in (15, 18) and code[:3] in ('978', '979'):   # barcode + price add-on
        code = code[:13]
    if len(code) == 9 and code.isdigit():                     # old Standard Book Number
        code = '0' + code
    out['code'] = code
    if len(code) == 13 and code.isdigit():
        ok = ean13_valid(code)
        if code[:3] in ('978', '979'):
            out.update(kind='isbn', isbn=code, isbn13=code, isbn10=_isbn13_to_10(code) if ok else '', valid=ok)
            if not ok:
                out['message'] = _BAD_DIGIT
        else:
            out.update(kind='ean', valid=ok)
            if not ok:
                out['message'] = 'That barcode’s last digit doesn’t match — scan it again.'
        return out
    if len(code) == 10:
        ok = isbn10_valid(code)
        isbn13 = _isbn10_to_13(code) if ok else ''
        out.update(kind='isbn', isbn=isbn13 or code, isbn10=code, isbn13=isbn13, valid=ok)
        if not ok:
            out['message'] = _BAD_DIGIT
        return out
    if len(code) == 12 and code.isdigit():
        out.update(kind='upc', valid=ean13_valid('0' + code))
        return out
    if len(code) == 8 and code.isdigit():
        out.update(kind='ean', valid=sum((3 if i % 2 == 0 else 1) * int(d) for i, d in enumerate(code)) % 10 == 0)
        return out
    out['message'] = 'An ISBN has 10 or 13 digits — check the number.'
    return out


def _year(*values):
    for v in values:
        if v:
            m = _YEAR.search(str(v))
            if m:
                return int(m.group(1))
    return None


def _https(url):
    url = (url or '').strip()
    return ('https://' + url[7:]) if url.startswith('http://') else url


def _from_openlibrary(isbn):
    url = (f'https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}'
           '&format=json&jscmd=data')
    res = get_json(url, timeout=8)
    if not res.ok:
        return None
    data = res.json() or {}
    rec = data.get(f'ISBN:{isbn}')
    if not rec:
        return None
    authors = ', '.join(a.get('name', '') for a in (rec.get('authors') or []) if a.get('name'))
    publishers = ', '.join(p.get('name', '') for p in (rec.get('publishers') or []) if p.get('name'))
    subjects = ', '.join(s.get('name', '') for s in (rec.get('subjects') or []) if s.get('name'))
    cover = rec.get('cover') or {}
    return {
        'title': rec.get('title') or '', 'subtitle': rec.get('subtitle') or '',
        'author': authors, 'publisher': publishers,
        'publication_year': _year(rec.get('publish_date')),
        'subject': (subjects.split(',')[0].strip() if subjects else ''),
        'keywords': subjects, 'description': '', 'language': '',
        'cover_url': _https(cover.get('large') or cover.get('medium') or ''),
        'page_count': rec.get('number_of_pages') or None,
        'source': 'Open Library',
    }


_GOOGLE_LANGS = {'en': 'English', 'fr': 'French', 'ha': 'Hausa', 'yo': 'Yoruba', 'ig': 'Igbo'}


def _google_url(query):
    from urllib.parse import quote
    from config import Config
    key = (getattr(Config, 'GOOGLE_BOOKS_API_KEY', '') or '').strip()
    return ('https://www.googleapis.com/books/v1/volumes?q=' + quote(query)
            + '&maxResults=5&printType=books' + ('&key=' + quote(key) if key else ''))


def _google_book(vi, source='Google Books'):
    cats = vi.get('categories') or []
    links = vi.get('imageLinks') or {}
    cover = links.get('thumbnail') or links.get('smallThumbnail') or ''
    return {
        'title': vi.get('title') or '', 'subtitle': vi.get('subtitle') or '',
        'author': ', '.join(vi.get('authors') or []), 'publisher': vi.get('publisher') or '',
        'publication_year': _year(vi.get('publishedDate')),
        'subject': (cats[0] if cats else ''), 'keywords': ', '.join(cats),
        'description': (vi.get('description') or '')[:2000],
        'language': _GOOGLE_LANGS.get(vi.get('language'), vi.get('language') or ''),
        'cover_url': _https(cover.replace('&edge=curl', '')),
        'page_count': vi.get('pageCount') or None,
        'source': source,
    }


def _from_google(isbn):
    res = get_json(_google_url('isbn:' + isbn), timeout=8)
    if not res.ok:
        return None
    items = (res.json() or {}).get('items') or []
    if not items:
        return None
    return _google_book(items[0].get('volumeInfo') or {})


def _from_google_text(isbn):
    """Google's full-text index: finds books whose ISBN is printed in the
    record but not indexed under ``isbn:``. Only a volume that actually lists
    this ISBN counts, so a loose text match can't fill in the wrong book."""
    res = get_json(_google_url(isbn), timeout=8)
    if not res.ok:
        return None
    wanted = {isbn, _alternate_isbn(isbn)} - {''}
    for it in (res.json() or {}).get('items') or []:
        vi = it.get('volumeInfo') or {}
        ids = {re.sub(r'[^0-9X]', '', (x.get('identifier') or '').upper())
               for x in vi.get('industryIdentifiers') or []}
        if ids & wanted and vi.get('title'):
            return _google_book(vi, 'Google Books (text search)')
    return None


def _from_openlibrary_search(isbn):
    """Open Library's search index — a separately-built index from the bibkeys
    API above, so it sometimes has an edition the other one doesn't."""
    url = (f'https://openlibrary.org/search.json?isbn={isbn}&limit=1&'
           'fields=title,subtitle,author_name,publisher,first_publish_year,subject,language,'
           'cover_i,number_of_pages_median')
    res = get_json(url, timeout=8)
    if not res.ok:
        return None
    docs = (res.json() or {}).get('docs') or []
    if not docs or not docs[0].get('title'):
        return None
    d = docs[0]
    subjects = d.get('subject') or []
    return {
        'title': d.get('title') or '', 'subtitle': d.get('subtitle') or '',
        'author': ', '.join(d.get('author_name') or []),
        'publisher': ', '.join((d.get('publisher') or [])[:2]),
        'publication_year': d.get('first_publish_year'),
        'subject': (subjects[0] if subjects else ''), 'keywords': ', '.join(subjects[:10]),
        'description': '', 'language': ', '.join(d.get('language') or []),
        'cover_url': (f"https://covers.openlibrary.org/b/id/{d['cover_i']}-L.jpg" if d.get('cover_i') else ''),
        'page_count': d.get('number_of_pages_median') or None,
        'source': 'Open Library (search index)',
    }


def _from_archive_org(isbn):
    """The Internet Archive's own catalogue (distinct from Open Library, which
    it also runs) — includes many library collections it has scanned or taken
    donations from, including African university and school libraries."""
    url = ('https://archive.org/advancedsearch.php?q=isbn%3A' + isbn
          + '&fl%5B%5D=title&fl%5B%5D=creator&fl%5B%5D=publisher&fl%5B%5D=date'
            '&fl%5B%5D=subject&fl%5B%5D=language&rows=1&page=1&output=json')
    res = get_json(url, timeout=8)
    if not res.ok:
        return None
    docs = ((res.json() or {}).get('response') or {}).get('docs') or []
    if not docs or not docs[0].get('title'):
        return None
    d = docs[0]
    creator = d.get('creator')
    author = ', '.join(creator) if isinstance(creator, list) else (creator or '')
    subject = d.get('subject')
    subjects = subject if isinstance(subject, list) else ([subject] if subject else [])
    publisher = d.get('publisher')
    return {
        'title': d.get('title') or '', 'subtitle': '',
        'author': author, 'publisher': (publisher[0] if isinstance(publisher, list) else publisher) or '',
        'publication_year': _year(d.get('date')),
        'subject': (subjects[0] if subjects else ''), 'keywords': ', '.join(subjects[:10]),
        'description': '', 'language': ', '.join(d.get('language') or []) if isinstance(d.get('language'), list) else (d.get('language') or ''),
        'source': 'Internet Archive',
    }


def _from_crossref(isbn):
    """Crossref indexes some publishers' book/monograph metadata (deposited
    alongside their journal articles) under a work's registered ISBNs."""
    url = f'https://api.crossref.org/works?filter=isbn:{isbn}&rows=1'
    res = get_json(url, timeout=8)
    if not res.ok:
        return None
    items = ((res.json() or {}).get('message') or {}).get('items') or []
    if not items:
        return None
    it = items[0]
    titles = it.get('title') or []
    if not titles:
        return None
    authors = ', '.join(
        ' '.join(filter(None, [a.get('given'), a.get('family')])) for a in (it.get('author') or []))
    pub_date = it.get('published-print') or it.get('published-online') or it.get('published') or {}
    parts = (pub_date.get('date-parts') or [[]])[0]
    year = parts[0] if parts else None
    subjects = it.get('subject') or []
    return {
        'title': titles[0], 'subtitle': '',
        'author': authors, 'publisher': it.get('publisher') or '',
        'publication_year': year,
        'subject': (subjects[0] if subjects else ''), 'keywords': ', '.join(subjects[:10]),
        'description': '', 'language': it.get('language') or '',
        'source': 'Crossref',
    }


def _from_isbndb(isbn):
    """Optional: ISBNdb (isbndb.com) has far broader small-press/regional
    publisher coverage than the free sources above — which is where most
    Nigerian textbook publishers actually turn up. It needs a paid API key;
    configure ISBNDB_API_KEY (Config / env) to turn this source on, otherwise
    it's silently skipped."""
    from config import Config
    key = (Config.ISBNDB_API_KEY or '').strip()
    if not key:
        return None
    res = get_json(f'https://api2.isbndb.com/book/{isbn}', headers={'Authorization': key}, timeout=8)
    if not res.ok:
        return None
    book = (res.json() or {}).get('book') or {}
    title = book.get('title') or ''
    if not title:
        return None
    title_long = book.get('title_long') or ''
    subjects = book.get('subjects') or []
    return {
        'title': title, 'subtitle': (title_long[len(title):].lstrip(' :-') if title_long.startswith(title) else ''),
        'author': ', '.join(book.get('authors') or []), 'publisher': book.get('publisher') or '',
        'publication_year': _year(book.get('date_published')),
        'subject': (subjects[0] if subjects else ''), 'keywords': ', '.join(subjects),
        'description': (book.get('synopsis') or book.get('overview') or '')[:2000],
        'language': book.get('language') or '',
        'edition': book.get('edition') or '',
        'cover_url': _https(book.get('image') or ''),
        'page_count': book.get('pages') or None,
        'source': 'ISBNdb',
    }


def _sources():
    """Tried together; when several have the book the earliest here leads.
    Free, keyless sources first, then the ones that need registration/an
    optional key — see _from_isbndb's docstring for the one meant to fill in
    Nigerian-publisher gaps once a key is configured.

    Referenced by name here (rather than a module-level tuple built once at
    import time) so tests can monkeypatch e.g. ``isbn_lookup._from_google``
    and have ``lookup_isbn`` pick up the replacement."""
    return (_from_openlibrary, _from_google, _from_openlibrary_search,
            _from_archive_org, _from_crossref, _from_isbndb, _from_google_text)


# Every source, by function name (tests stub them all).
SOURCE_NAMES = ('_from_openlibrary', '_from_google', '_from_openlibrary_search', '_from_archive_org',
                '_from_crossref', '_from_isbndb', '_from_google_text')

_MERGE_FIELDS = ('subtitle', 'author', 'publisher', 'publication_year', 'subject', 'description',
                 'language', 'edition', 'cover_url', 'page_count')


def merge_results(hits):
    """One record from several catalogues' answers, best first: the title and
    anything the best one has come from it; blanks are filled from the next
    ones; keywords are pooled. ``sources`` names every catalogue that had it."""
    hits = [h for h in hits if h and h.get('title')]
    if not hits:
        return None
    out = dict(hits[0])
    for h in hits[1:]:
        for f in _MERGE_FIELDS:
            if not out.get(f) and h.get(f):
                out[f] = h[f]
    seen, kws = set(), []
    for h in hits:
        for k in (h.get('keywords') or '').split(','):
            k = k.strip()
            if k and k.lower() not in seen and len(', '.join(kws + [k])) <= 255:
                seen.add(k.lower())
                kws.append(k)
    out['keywords'] = ', '.join(kws)
    out['sources'] = list(dict.fromkeys(h.get('source') for h in hits if h.get('source')))
    for f in ('edition', 'cover_url', 'subtitle', 'description', 'language'):
        out.setdefault(f, '')
    out.setdefault('page_count', None)
    return out


def _safe_fetch(fetch, form):
    try:
        return fetch(form)
    except Exception:
        return None


def lookup_isbn(raw_isbn):
    """Normalised book metadata for an ISBN, or None. Best-effort across every
    catalogue in ``_sources()`` — each is wrapped so one source erroring or
    timing out never blocks the rest.

    Tries both the given ISBN and its 10↔13 counterpart, since a title is
    often catalogued under only one of the two forms. Every (source, ISBN
    form) combination runs concurrently rather than one after another:
    sequentially, a book genuinely absent from every catalogue (common for
    locally-published Nigerian titles) could block the request for the sum of
    every source's timeout. The highest-priority hit (earliest source, then
    the original ISBN form) leads; the others fill in what it lacks."""
    isbn = normalise_isbn(raw_isbn)
    if not isbn:
        return None
    forms = [isbn]
    alt = _alternate_isbn(isbn)
    if alt:
        forms.append(alt)
    sources = _sources()
    combos = [(si, fi, fetch, form) for si, fetch in enumerate(sources) for fi, form in enumerate(forms)]

    from concurrent.futures import ThreadPoolExecutor, as_completed
    hits = []
    with ThreadPoolExecutor(max_workers=len(combos)) as ex:
        futures = {ex.submit(_safe_fetch, fetch, form): (si, fi) for si, fi, fetch, form in combos}
        for fut in as_completed(futures):
            found = fut.result()
            if found and found.get('title'):
                hits.append((futures[fut], found))
    hits.sort(key=lambda h: h[0])
    best = merge_results([h for _, h in hits])
    if best:
        best['isbn'] = isbn
    return best
