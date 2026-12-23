"""Where a student is in the novel (``NovelReading``) and their reading aids:
the last place read, how far through each chapter (paragraph number and
fraction of the chapter), finished chapters, bookmarks, the words they saved
with their meanings, minutes read each day (for the daily goal and the
streak) and the goal itself. The website and the student app both send what
they have; ``merge`` keeps the newer entry, so reading on one carries on the
other. Private to the student (their teachers see a summary).

Also here: word meanings (looked up once by AI from the word and its sentence
in the novel, never student data, and shared by every student) and the
characters list built from the chapter summaries' "Characters" sections."""
from __future__ import annotations

import json
import re
import threading
import time
from datetime import timedelta

MAX_CHAPTERS = 500
MAX_BOOKMARKS = 100
MAX_WORDS = 1000
DONE_AT = 0.97          # this far through a chapter counts as finished
DEFAULT_GOAL = 10       # minutes a day
GOALS = (5, 10, 15, 20, 30)
STREAK_SECONDS = 60     # a day counts towards the streak after a minute of reading
DEFINE_DAILY_LIMIT = 80


def _now_ms():
    return int(time.time() * 1000)


def _today():
    from utils import timeutil
    return timeutil.today()


def _int(v, lo, hi, default=0):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return default


def _at(v):
    return _int(v, 0, _now_ms() + 86400000)          # no far-future clocks


def _spot(v):
    """A clean chapter entry, or None if it isn't one."""
    if not isinstance(v, dict):
        return None
    try:
        pct = max(0.0, min(1.0, float(v.get('pct') or 0)))
    except (TypeError, ValueError):
        return None
    if v.get('at') not in (None, '') and not str(v.get('at')).lstrip('-').isdigit():
        return None
    out = {'para': _int(v.get('para'), 0, 100000), 'pct': round(pct, 4), 'at': _at(v.get('at'))}
    if v.get('done') or pct >= DONE_AT:
        out['done'] = True
    return out


def _text(v, n):
    return ' '.join(str(v or '').split())[:n]


def _bookmark(v):
    if not isinstance(v, dict) or not str(v.get('chapter', '')).isdigit():
        return None
    bid = re.sub(r'[^A-Za-z0-9_-]', '', str(v.get('id') or ''))[:40]
    if not bid:
        return None
    return {'id': bid, 'chapter': int(v['chapter']), 'para': _int(v.get('para'), 0, 100000),
            'text': _text(v.get('text'), 140), 'at': _at(v.get('at'))}


def _word(v):
    if not isinstance(v, dict):
        return None
    w = _text(v.get('word'), 40)
    if not re.match(r"^[A-Za-z][A-Za-z'\u2019-]{0,39}$", w):
        return None
    return {'word': w, 'meaning': _text(v.get('meaning'), 400), 'chapter': _int(v.get('chapter'), 0, 10000),
            'at': _at(v.get('at'))}


def _clean(d):
    d = d if isinstance(d, dict) else {}
    chapters = {}
    for k, v in list((d.get('chapters') or {}).items())[:MAX_CHAPTERS]:
        if str(k).isdigit():
            s = _spot(v)
            if s:
                chapters[str(int(k))] = s
    last = None
    if isinstance(d.get('last'), dict) and str(d['last'].get('chapter', '')).isdigit():
        s = _spot(d['last'])
        if s:
            last = dict(s, chapter=int(d['last']['chapter']))
            last.pop('done', None)
    bookmarks = [b for b in (_bookmark(x) for x in (d.get('bookmarks') or [])[:MAX_BOOKMARKS * 2]) if b]
    words = [w for w in (_word(x) for x in (d.get('words') or [])[:MAX_WORDS * 2]) if w]
    gone = lambda k: {str(x)[:40]: _at(t) for x, t in list((d.get(k) or {}).items())[:2000]} if isinstance(d.get(k), dict) else {}
    days = {}
    for k, v in list((d.get('days') or {}).items())[-400:] if isinstance(d.get('days'), dict) else []:
        if re.match(r'^\d{4}-\d{2}-\d{2}$', str(k)):
            days[str(k)] = _int(v, 0, 86400)
    goal = _int(d.get('goal'), 1, 120, DEFAULT_GOAL) if d.get('goal') not in (None, '') else DEFAULT_GOAL
    return {'chapters': chapters, 'last': last, 'bookmarks': bookmarks, 'bookmarks_gone': gone('bookmarks_gone'),
            'words': words, 'words_gone': gone('words_gone'), 'days': days, 'goal': goal,
            'goal_at': _at(d.get('goal_at'))}


def _row(student_id, novel_id, create=False):
    from models import db, NovelReading
    r = NovelReading.query.filter_by(student_id=student_id, novel_id=novel_id).first()
    if r is None and create:
        r = NovelReading(student_id=student_id, novel_id=novel_id, data='{}')
        db.session.add(r)
    return r


def _load(student_id, novel_id):
    try:
        r = _row(student_id, novel_id)
        return _clean(json.loads(r.data)) if r is not None else _clean({})
    except ValueError:
        return _clean({})
    except Exception:           # table not created yet on this database: the pages still work
        from models import db
        db.session.rollback()
        return _clean({})


def stats(d):
    """Today's minutes, the goal, the streak (days in a row with a minute or
    more of reading, counting today or, before reading today, yesterday) and
    the last seven days."""
    today = _today()
    days = d.get('days') or {}
    sec = lambda dt: days.get(dt.isoformat(), 0)
    streak, day = 0, today
    if sec(day) < STREAK_SECONDS:
        day -= timedelta(days=1)
    while sec(day) >= STREAK_SECONDS:
        streak += 1
        day -= timedelta(days=1)
    week = [{'date': (today - timedelta(days=i)).isoformat(), 'day': (today - timedelta(days=i)).strftime('%a'),
             'minutes': sec(today - timedelta(days=i)) // 60} for i in range(6, -1, -1)]
    return {'today_minutes': sec(today) // 60, 'goal': d.get('goal') or DEFAULT_GOAL, 'streak': streak,
            'goal_met': sec(today) >= (d.get('goal') or DEFAULT_GOAL) * 60, 'week': week,
            'week_minutes': sum(x['minutes'] for x in week)}


def public(d):
    """What the website and app get: the record without tombstones, plus stats."""
    out = {k: v for k, v in d.items() if k not in ('bookmarks_gone', 'words_gone', 'goal_at')}
    out['bookmarks'] = sorted(d['bookmarks'], key=lambda b: (b['chapter'], b['para']))
    out['words'] = sorted(d['words'], key=lambda w: -w['at'])
    out['days'] = {k: v for k, v in sorted(d['days'].items())[-14:]}
    out['stats'] = stats(d)
    return out


def get(student_id, novel_id):
    return public(_load(student_id, novel_id))


def merge(student_id, novel_id, incoming):
    """Fold what a device sent into what is saved and return the result.
    Chapters, last place: the newer entry wins (a finished chapter stays
    finished). Bookmarks and words: added unless removed later (removals are
    remembered). ``add_seconds`` {date: seconds}: reading time to add (sent
    once by each device). ``goal``: newer wins."""
    from models import db
    incoming = incoming if isinstance(incoming, dict) else {}
    have = _load(student_id, novel_id)
    new = _clean(incoming)
    for k, v in new['chapters'].items():
        old = have['chapters'].get(k)
        if old is None or v['at'] >= old['at']:
            done = bool(v.get('done') or (old or {}).get('done'))
            have['chapters'][k] = dict(v, done=True) if done else {x: y for x, y in v.items() if x != 'done'}
        elif v.get('done') and not old.get('done'):
            old['done'] = True
    if new['last'] and (have['last'] is None or new['last']['at'] >= have['last']['at']):
        have['last'] = new['last']
    if len(have['chapters']) > MAX_CHAPTERS:
        have['chapters'] = dict(sorted(have['chapters'].items(), key=lambda kv: -kv[1]['at'])[:MAX_CHAPTERS])

    # bookmarks and words: union, minus anything removed after it was added
    for key, gone_key, ident, cap in (('bookmarks', 'bookmarks_gone', 'id', MAX_BOOKMARKS),
                                      ('words', 'words_gone', 'word', MAX_WORDS)):
        gone = dict(have[gone_key])
        for x, t in new[gone_key].items():
            gone[x] = max(gone.get(x, 0), t)
        items = {}
        for it in have[key] + new[key]:
            k = it[ident].lower() if ident == 'word' else it[ident]
            if gone.get(k, -1) >= it['at']:
                continue
            if k not in items or it['at'] >= items[k]['at']:
                items[k] = it
        have[key] = sorted(items.values(), key=lambda i: -i['at'])[:cap]
        have[gone_key] = dict(sorted(gone.items(), key=lambda kv: -kv[1])[:2000])

    for k, v in (incoming.get('add_seconds') or {}).items() if isinstance(incoming.get('add_seconds'), dict) else []:
        if re.match(r'^\d{4}-\d{2}-\d{2}$', str(k)):
            have['days'][str(k)] = min(86400, have['days'].get(str(k), 0) + _int(v, 0, 3600))
    have['days'] = dict(sorted(have['days'].items())[-400:])
    if 'goal' in incoming and str(incoming.get('goal')).isdigit() and new['goal_at'] >= have['goal_at']:
        have['goal'], have['goal_at'] = _int(incoming['goal'], 1, 120, DEFAULT_GOAL), new['goal_at'] or _now_ms()

    r = _row(student_id, novel_id, create=True)
    r.data = json.dumps(have, separators=(',', ':'))
    db.session.commit()
    return public(have)


# ---- word meanings -------------------------------------------------------------
_lock = threading.Lock()
_counts = {}


def _allowed(student_id):
    today = _today()
    with _lock:
        for old in [k for k in _counts if k[1] != today]:
            _counts.pop(old, None)
        k = (student_id, today)
        if _counts.get(k, 0) >= DEFINE_DAILY_LIMIT:
            return False
        _counts[k] = _counts.get(k, 0) + 1
        return True


def clean_word(w):
    w = _text(w, 40).strip(".,;:!?\"“”()[]").replace('\u2019', "'")
    w = re.sub(r"'s$", '', w)
    return w if re.match(r"^[A-Za-z][A-Za-z'-]{0,39}$", w) else ''


def _ask_ai(word, sentence, title):
    """One short meaning from Claude: only the word, its sentence and the
    book's title are sent."""
    import anthropic
    from utils.answer_ai import config
    ok, cfg = config()
    if not ok:
        raise RuntimeError(cfg)
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=40, max_retries=1)
    prompt = (f'A Nigerian secondary school student preparing for JAMB is reading the novel "{title}" and '
              f'asks what the word "{word}" means in this sentence:\n\n"{sentence}"\n\n'
              'Reply with the meaning in this sentence only, in simple English a 16-year-old understands: '
              'at most 25 words, no quotation marks, no preamble. If it is a name or a local word, say so briefly.')
    kw = {}
    from utils.ai_tag_params import thinks
    max_tokens = 120
    if thinks(cfg['model']):
        max_tokens += 2000
        kw['extra_body'] = {'output_config': {'effort': 'low'}}
    resp = client.messages.create(model=cfg['model'], max_tokens=max_tokens,
                                  messages=[{'role': 'user', 'content': prompt}], **kw)
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return ''
    return _text(''.join(getattr(b, 'text', '') or '' for b in (resp.content or [])), 400).strip('"')


def define(student_id, novel_id, title, word, sentence):
    """(meaning, error). Cached per novel and word, so each word is looked up once."""
    from models import db, NovelWordMeaning as M
    w = clean_word(word)
    if not w:
        return None, 'Select a single word.'
    key = w.lower()
    try:
        hit = M.query.filter_by(novel_id=novel_id, word=key).first()
    except Exception:
        db.session.rollback()
        hit = None
    if hit is not None:
        return hit.meaning, None
    if not _allowed(student_id):
        return None, 'You have looked up a lot of words today. Try again tomorrow.'
    try:
        meaning = _ask_ai(w, _text(sentence, 400), title.split(' — ')[0])
    except Exception:
        return None, 'Meanings are not available right now. Try again later.'
    if not meaning:
        return None, 'No meaning found for that word.'
    try:
        db.session.add(M(novel_id=novel_id, word=key, meaning=meaning))
        db.session.commit()
    except Exception:
        db.session.rollback()
    return meaning, None


def save_word(student_id, novel_id, word, meaning, chapter):
    w = clean_word(word)
    if not w or not _text(meaning, 400):
        return None
    return merge(student_id, novel_id, {'words': [{'word': w, 'meaning': meaning, 'chapter': chapter, 'at': _now_ms()}]})


# ---- characters, from the summaries ---------------------------------------------
_CHAR_HEAD = re.compile(r'<h3 class="nr-h">([^<]*charact[^<]*)</h3>', re.I)
_LI = re.compile(r'<li>(.*?)</li>', re.S)
_TAG = re.compile(r'<[^>]+>')


def characters(chapters):
    """[{name, about, chapters}] from each summary's "Characters ..." list
    ("Name: what they are like"), in order of first appearance; later
    chapters add to what is known."""
    from utils.novels import summary_html
    import html as _h
    found, order = {}, []
    for ch in chapters:
        summ = (ch.summary or '').strip()
        if not summ:
            continue
        h = str(summary_html(summ))
        for m in _CHAR_HEAD.finditer(h):
            rest = h[m.end():]
            nxt = rest.find('<h3')
            block = rest[:nxt] if nxt >= 0 else rest
            for li in _LI.findall(block):
                text = _h.unescape(_TAG.sub('', li)).strip()
                m2 = re.match(r'^(.{1,60}?)\s*(?::|\s[\u2014\u2013-]\s)\s*(.+)$', text, re.S)
                if not m2:
                    continue
                name, about = m2.group(1), m2.group(2)
                name, about = ' '.join(name.split())[:80], ' '.join(about.split())[:300]
                about = about[:1].upper() + about[1:]
                if not name or len(name) > 60:
                    continue
                k = re.sub(r'\s*\(.*?\)', '', name).lower()
                if k not in found:
                    found[k] = {'name': name, 'about': about, 'chapters': [ch.number]}
                    order.append(k)
                else:
                    c = found[k]
                    if ch.number not in c['chapters']:
                        c['chapters'].append(ch.number)
                    if about and about not in c['about'] and len(c['about']) < 400:
                        c['more'] = (c.get('more') or []) + [{'chapter': ch.number, 'about': about}]
    return [found[k] for k in order]


# ---- teachers: how each student is reading ---------------------------------------
def class_summary(novel_id, students, total_chapters):
    """For each student: chapters finished, minutes this week, streak, last
    read, words saved. ``students``: [(id, name, class_name)]."""
    from models import NovelReading
    rows = {}
    try:
        ids = [s[0] for s in students]
        for i in range(0, len(ids), 500):
            for r in NovelReading.query.filter(NovelReading.novel_id == novel_id,
                                               NovelReading.student_id.in_(ids[i:i + 500])).all():
                rows[r.student_id] = r
    except Exception:
        rows = {}
    out = []
    for sid, name, cls in students:
        r = rows.get(sid)
        try:
            d = _clean(json.loads(r.data)) if r is not None else _clean({})
        except ValueError:
            d = _clean({})
        st = stats(d)
        last = d['last']
        out.append({'id': sid, 'name': name, 'class_name': cls,
                    'finished': sum(1 for c in d['chapters'].values() if c.get('done')),
                    'total': total_chapters, 'week_minutes': st['week_minutes'], 'streak': st['streak'],
                    'last_read': (time.strftime('%Y-%m-%d', time.localtime(last['at'] / 1000)) if last and last['at'] else ''),
                    'last_chapter': last['chapter'] if last else None, 'words': len(d['words']),
                    'started': bool(d['chapters'])})
    return out
