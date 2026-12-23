"""Offline English dictionary (Princeton WordNet 3.0) for word meanings when no
AI is available, e.g. before the school has AI credits. Nothing leaves the
server.

The repository keeps the compressed file data/dictionary/wordnet_en.json.gz
(built by scripts/build_dictionary.py). The first lookup unpacks it once into
a small SQLite file in the instance folder, so each lookup reads one row and
the web workers don't hold the whole dictionary in memory.

WordNet can't tell which sense the novel means, so a meaning from here shows
the most common senses and is marked as a dictionary meaning; the AI (once
there are credits) or a teacher replaces it with the meaning in context."""
from __future__ import annotations

import gzip
import json
import os
import re
import sqlite3
import threading

_SRC = os.path.join(os.path.dirname(__file__), '..', 'data', 'dictionary', 'wordnet_en.json.gz')
_lock = threading.Lock()
_path = None
_POS = {'n': 'noun', 'v': 'verb', 'adj': 'adjective', 'adv': 'adverb'}

# WordNet's endings for regular forms (its "morphy" rules), per part of speech
_RULES = {
    'n': [('ses', 's'), ('xes', 'x'), ('zes', 'z'), ('ches', 'ch'), ('shes', 'sh'), ('men', 'man'), ('ies', 'y'), ('s', '')],
    'v': [('ies', 'y'), ('es', 'e'), ('es', ''), ('ed', 'e'), ('ed', ''), ('ing', 'e'), ('ing', ''), ('s', '')],
    'adj': [('est', ''), ('est', 'e'), ('er', ''), ('er', 'e'), ('iest', 'y'), ('ier', 'y')],
}


def _db_path():
    """The unpacked SQLite file, made on first use (None if the data is missing)."""
    global _path
    if _path and os.path.exists(_path):
        return _path
    with _lock:
        if _path and os.path.exists(_path):
            return _path
        if not os.path.exists(_SRC):
            return None
        try:
            from flask import current_app
            base = os.path.join(current_app.instance_path, 'cache')
        except Exception:
            base = os.path.join(os.path.dirname(_SRC), '..', '..', 'instance', 'cache')
        os.makedirs(base, exist_ok=True)
        stamp = int(os.path.getmtime(_SRC))
        dest = os.path.join(base, 'wordnet_en_%d.sqlite' % stamp)
        if not os.path.exists(dest):
            tmp = dest + '.%d.tmp' % os.getpid()
            with gzip.open(_SRC, 'rt', encoding='utf-8') as f:
                data = json.load(f)
            con = sqlite3.connect(tmp)
            con.execute('CREATE TABLE w (word TEXT PRIMARY KEY, senses TEXT) WITHOUT ROWID')
            con.execute('CREATE TABLE f (form TEXT PRIMARY KEY, base TEXT, pos TEXT) WITHOUT ROWID')
            con.executemany('INSERT INTO w VALUES (?, ?)',
                            ((k, json.dumps(v, separators=(',', ':'))) for k, v in data['words'].items()))
            con.executemany('INSERT OR IGNORE INTO f VALUES (?, ?, ?)', ((k, v[0], v[1]) for k, v in data['forms'].items()))
            con.commit()
            con.close()
            del data
            os.replace(tmp, dest)
        _path = dest
        return dest


def _get(con, word):
    r = con.execute('SELECT senses FROM w WHERE word = ?', (word,)).fetchone()
    return json.loads(r[0]) if r else None


def _candidates(w):
    """(base word, preferred part of speech) to try, best first."""
    yield w, None
    for pos, rules in _RULES.items():
        for end, add in rules:
            if w.endswith(end) and len(w) > len(end) + 1:
                stem = w[:-len(end)] + add
                yield stem, pos
                # stopped -> stop, bigger -> big
                if add == '' and len(stem) > 2 and stem[-1] == stem[-2] and stem[-1] not in 'aeiouls':
                    yield stem[:-1], pos


def lookup(word):
    """{'word': base form, 'senses': [(part of speech, definition)]} or None."""
    w = (word or '').strip().lower().replace('\u2019', "'")
    w = re.sub(r"'s$", '', w)
    if not re.match(r'^[a-z][a-z-]{0,29}$', w):
        return None
    p = _db_path()
    if not p:
        return None
    con = sqlite3.connect('file:%s?mode=ro' % p, uri=True)
    try:
        r = con.execute('SELECT base, pos FROM f WHERE form = ?', (w,)).fetchone()
        tries = ([(r[0], r[1])] if r else []) + list(_candidates(w))
        for base, pos in tries:
            senses = _get(con, base)
            if senses:
                if pos:          # "groaned": the verb senses first
                    senses = sorted(senses, key=lambda s: s[0] != pos)
                return {'word': base, 'senses': [(s[0], s[1]) for s in senses]}
    finally:
        con.close()
    return None


def meaning(word):
    """A short dictionary meaning for a student ("verb: ... · noun: ..."), or ''."""
    hit = lookup(word)
    if not hit:
        return ''
    parts, seen = [], set()
    for pos, gloss in hit['senses']:
        if pos in seen and len(parts) >= 1:
            continue                       # the commonest sense of each part of speech
        seen.add(pos)
        g = gloss[:1].upper() + gloss[1:]
        parts.append('%s: %s' % (_POS.get(pos, pos), g))
        if len(parts) == 2:
            break
    text = ' · '.join(parts)
    if hit['word'] != (word or '').strip().lower():
        text = '(%s) %s' % (hit['word'], text)
    return text[:400]
