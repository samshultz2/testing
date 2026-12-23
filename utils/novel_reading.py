"""Where a student is in the novel (``NovelReading``): the last place read,
how far through each chapter (paragraph number and fraction of the chapter)
and which chapters are finished. The website and the student app both send
what they have; ``merge`` keeps the newer entry for each chapter, so reading
on one carries on the other. Private to the student."""
from __future__ import annotations

import json
import time

MAX_CHAPTERS = 500
DONE_AT = 0.97          # this far through a chapter counts as finished


def _now_ms():
    return int(time.time() * 1000)


def _spot(v):
    """A clean chapter entry, or None if it isn't one."""
    if not isinstance(v, dict):
        return None
    try:
        para = max(0, min(100000, int(v.get('para') or 0)))
        pct = max(0.0, min(1.0, float(v.get('pct') or 0)))
        at = int(v.get('at') or 0)
    except (TypeError, ValueError):
        return None
    at = max(0, min(at, _now_ms() + 86400000))           # no far-future clocks
    out = {'para': para, 'pct': round(pct, 4), 'at': at}
    if v.get('done') or pct >= DONE_AT:
        out['done'] = True
    return out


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
    return {'chapters': chapters, 'last': last}


def _row(student_id, novel_id, create=False):
    from models import db, NovelReading
    r = NovelReading.query.filter_by(student_id=student_id, novel_id=novel_id).first()
    if r is None and create:
        r = NovelReading(student_id=student_id, novel_id=novel_id, data='{}')
        db.session.add(r)
    return r


def get(student_id, novel_id):
    try:
        r = _row(student_id, novel_id)
        return _clean(json.loads(r.data)) if r is not None else _clean({})
    except ValueError:
        return _clean({})
    except Exception:           # table not created yet on this database: the pages still work
        from models import db
        db.session.rollback()
        return _clean({})


def merge(student_id, novel_id, incoming):
    """Fold what a device sent into what is saved: per chapter the newer entry
    wins (a finished chapter stays finished), and the newer last place wins.
    Returns the result."""
    from models import db
    have = get(student_id, novel_id)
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
        keep = sorted(have['chapters'].items(), key=lambda kv: -kv[1]['at'])[:MAX_CHAPTERS]
        have['chapters'] = dict(keep)
    r = _row(student_id, novel_id, create=True)
    r.data = json.dumps(have, separators=(',', ':'))
    db.session.commit()
    return have
