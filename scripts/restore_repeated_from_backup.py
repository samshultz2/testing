#!/usr/bin/env python3
"""Put copies of repeated questions back as they were in a database backup.

Before the fix file could tell copies of a question apart, a fix written
for one copy (its answer, explanation, or a rewritten option) was also made
on every other copy with the same wording, though their options differ.
This takes the copies that scripts/export_repeated_questions.py lists,
except the copy each fix was written for, and gives them back the options,
answer and explanation they had in the backup (the wording stays, so the
copy keeps the fingerprint its fixes are filed under). Questions added
since the backup, and copies that match it already, are left alone.
Saved answers to a question whose answer changes are marked again.

    ls -la instance/backups                                         # pick a backup from before 25 Dec
    python scripts/restore_repeated_from_backup.py --backup instance/backups/school_20261224.sql
    python scripts/restore_repeated_from_backup.py --backup ... --apply

Without --apply it only shows what it would change. Works with PostgreSQL
(.sql) and SQLite (.db) backups, encrypted or not.
"""
import argparse
import os
import sqlite3
import sys
import tempfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

TABLE = 'mock_jamb_questions'
FIELDS = ('option_a', 'option_b', 'option_c', 'option_d', 'option_e',
          'correct_option', 'explanation', 'explanation_source')


def _unescape(v):
    if v == '\\N':
        return None
    out, i = [], 0
    while i < len(v):
        c = v[i]
        if c == '\\' and i + 1 < len(v):
            n = v[i + 1]
            out.append({'t': '\t', 'n': '\n', 'r': '\r', '\\': '\\', 'b': '\b', 'f': '\f', 'v': '\v'}.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return ''.join(out)


def rows_from_sql(text):
    """{id: {field: value}} from the COPY block of the questions table in a
    plain pg_dump."""
    out, cols, inside = {}, None, False
    for line in text.splitlines():
        if not inside:
            s = line.strip()
            if s.startswith('COPY ') and s.endswith('FROM stdin;'):
                name = s[5:].split(' (', 1)[0].split('.')[-1].strip('"')
                if name == TABLE:
                    cols = [c.strip().strip('"') for c in s.split('(', 1)[1].rsplit(')', 1)[0].split(',')]
                    inside = True
            continue
        if line == '\\.':
            break
        vals = [_unescape(v) for v in line.split('\t')]
        r = dict(zip(cols, vals))
        out[int(r['id'])] = dict({f: r[f] for f in FIELDS if f in r}, text=r.get('question_text'))
    return out


def rows_from_sqlite(path):
    con = sqlite3.connect(path)
    try:
        have = [r[1] for r in con.execute('PRAGMA table_info(%s)' % TABLE)]
        cols = ['id', 'question_text'] + [f for f in FIELDS if f in have]
        return {r[0]: dict(zip(cols[2:], r[2:]), text=r[1])
                for r in con.execute('SELECT %s FROM %s' % (', '.join(cols), TABLE))}
    finally:
        con.close()


def read_backup(path):
    from utils.backup import _read_decrypted
    raw = _read_decrypted(path)
    if raw[:16].startswith(b'SQLite format 3'):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as fh:
            fh.write(raw)
        try:
            return rows_from_sqlite(fh.name)
        finally:
            os.remove(fh.name)
    return rows_from_sql(raw.decode('utf-8', 'replace'))


def _same_question(a, b):
    """The backup's wording and today's are one question (tidied wording counts)."""
    from difflib import SequenceMatcher
    a, b = (' '.join((x or '').lower().split()) for x in (a, b))
    return a == b or SequenceMatcher(None, a, b).ratio() >= 0.6


def restore(old, write=False, log=print, touched_only=True, only=None):
    """Give the damaged copies their backed-up values. ``old``: {id: {field: value}}.
    ``only``: a set of wording fingerprints to limit the walk to.
    Returns {subject name: copies changed}."""
    from models import db, Subject, MockJAMBQuestion as Q
    from scripts import export_repeated_questions as rp
    from scripts import fix_questions as fq
    meant = {}
    for fx in fq.load():
        if fx.get('ofp'):
            meant.setdefault(fx['fp'], set()).add(fx['ofp'])
    names = {s.id: s.name for s in Subject.query.all()}
    done, rekey = Counter(), []
    plan, same, other = [], 0, 0
    for group in rp.groups(touched_only and only is None):
        if only is not None and group and fq.fingerprint(group[0].question_text) not in only:
            continue
        for q in group:
            if fq.row_option_print(rp._opts(q)) in meant.get(fq.fingerprint(q.question_text), ()):
                continue                    # the copy the fixes were written for
            was = old.get(q.id)
            if not was:
                continue                    # added since the backup
            if was.get('text') is not None and not _same_question(was['text'], q.question_text):
                other += 1                  # not this question in the backup: leave it
                continue
            same += 1
            diff = {f: was.get(f) for f in FIELDS if f in was and (getattr(q, f) or None) != (was.get(f) or None)}
            if diff:
                plan.append((q, diff))
    if other > (same + other) // 10:
        # most ids hold other questions: the backup is of another school's database
        log('The backup does not match this school: %d of %d questions have other wording there. '
            'Nothing was changed.' % (other, same + other))
        return None
    for q, diff in plan:
        done[names.get(q.subject_id, '')] += 1
        for f, v in diff.items():
            if f != 'explanation_source':
                log('  #%d %s: %s  ->  %s' % (q.id, f.replace('_', ' '), fq._short(getattr(q, f)), fq._short(v)))
        if write:
            for f, v in diff.items():
                setattr(q, f, v)
            if 'correct_option' in diff:
                q.ai_answer_check = q.ai_answer = q.ai_checked_at = None
                rekey.append(q)
    if other:
        log('  %d cop%s left alone: the wording in the backup is different' % (other, 'y' if other == 1 else 'ies'))
    if write and done:
        db.session.commit()
        from utils import mock_running
        for q in rekey:
            try:
                mock_running.remark(q)
            except Exception as e:  # noqa: BLE001
                db.session.rollback()
                log('  #%d could not re-mark saved answers: %s' % (q.id, e))
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description='Put damaged copies of repeated questions back from a backup.')
    ap.add_argument('--backup', required=True, help='A backup from before the fixes, e.g. instance/backups/school_20261224.sql')
    ap.add_argument('--subdomain', help='The school (default: the first active one).')
    ap.add_argument('--apply', action='store_true', help='Make the changes (default: only show them).')
    ap.add_argument('--quiet', action='store_true', help='Print totals only.')
    ap.add_argument('--dropped', action='store_true',
                    help='The wordings listed in data/repeated_restore.json: those whose bad fixes were '
                         'later taken out of the fix file, so the first restore never reached them.')
    args = ap.parse_args(argv)
    from utils import tenancy, tenant_admin      # loads the settings (and the backup key) first
    tenancy.init_control_plane()
    old = read_backup(args.backup)
    if not old:
        print('No questions found in %s.' % args.backup)
        return 1
    if args.subdomain:
        t = tenancy.get_tenant(args.subdomain)
        targets = [t] if t and t.status == 'active' and t.database_url else []
    else:
        targets = tenant_admin.active_tenants()[:1]
    if not targets:
        print('No active school found.')
        return 1
    app = tenant_admin.tenant_app(targets[0].database_url)
    with app.app_context():
        only = None
        if args.dropped:
            import json, os
            with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                   'data', 'repeated_restore.json')) as f:
                only = set(json.load(f))
        done = restore(old, write=args.apply, log=(lambda *_: None) if args.quiet else print, only=only)
    if done is None:
        return 1
    print('%d questions in the backup; %d cop%s %s: %s' % (
        len(old), sum(done.values()), 'y' if sum(done.values()) == 1 else 'ies',
        'put back' if args.apply else 'to put back', ', '.join('%s %d' % kv for kv in sorted(done.items())) or 'none'))
    if not args.apply:
        print('\nNothing was changed yet. Run again with --apply to put them back.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
