"""Results worked out from the whole question bank, kept between requests.

A few study pages scan the bank for things that only change when the bank
(or the school's novel settings) changes, e.g. which English questions are
on an older novel. Working that out on every page made the study screens
slow, so the answer is kept here:

* per school (each school has its own database), per worker process;
* checked against a cheap fingerprint of the bank on every use, so new or
  deleted questions are picked up at once;
* and never kept longer than ``TTL`` seconds, which covers edits to a
  question's wording, which the fingerprint can't see.

Nothing about a student is kept here: only bank-wide results.
Off under TESTING (tests change questions in place) unless BANK_CACHE is set.
"""
import threading
import time

TTL = 600              # seconds
MAX_ITEMS = 500

_store = {}
_lock = threading.Lock()


def _on():
    try:
        from flask import current_app
        cfg = current_app.config
        if 'BANK_CACHE' in cfg:
            return bool(cfg['BANK_CACHE'])
        return not cfg.get('TESTING')
    except Exception:
        return False


def school_key():
    """Which school's database this request uses."""
    from models import db
    try:
        return str(db.session.get_bind().url)
    except Exception:
        return None


def subject_fingerprint(subject_id):
    """(count, newest id) of a subject's questions: changes when one is added or deleted."""
    from sqlalchemy import func
    from models import db, MockJAMBQuestion as Q
    from utils.study import _req_memo
    return _req_memo('bank_fp', subject_id, lambda: tuple(
        db.session.query(func.count(Q.id), func.max(Q.id)).filter(Q.subject_id == subject_id).one()))


def get(name, key, fingerprint, compute):
    """``compute()``, or the copy kept for this school, name and key while the
    fingerprint is unchanged and it is under ``TTL`` old."""
    if not _on():
        return compute()
    school = school_key()
    if school is None:
        return compute()
    k = (school, name, key)
    now = time.monotonic()
    with _lock:
        hit = _store.get(k)
    if hit and hit[0] == fingerprint and now - hit[1] < TTL:
        return hit[2]
    value = compute()
    with _lock:
        if len(_store) >= MAX_ITEMS:
            for old in sorted(_store, key=lambda x: _store[x][1])[:MAX_ITEMS // 5]:
                _store.pop(old, None)
        _store[k] = (fingerprint, now, value)
    return value


def clear():
    with _lock:
        _store.clear()


def _watch():
    """Forget everything kept when this process saves a change to a question."""
    from sqlalchemy import event
    from sqlalchemy.orm import Session
    from models import MockJAMBQuestion

    @event.listens_for(Session, 'after_flush')
    def _changed(session, _ctx):
        for obj in list(session.new) + list(session.dirty) + list(session.deleted):
            if isinstance(obj, MockJAMBQuestion):
                clear()
                return


try:
    _watch()
except Exception:            # models not importable (tooling): nothing to watch
    pass
