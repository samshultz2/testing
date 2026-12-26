#!/usr/bin/env python3
"""Export questions that are in the bank more than once with the same wording
but different options (or the same options and a different answer), so each
copy's answer and explanation can be checked on its own.

The fix file (data/question_fixes.json) finds a question by its wording, so a
fix written before it learnt to tell copies apart ("ofp") was given to every
copy, including copies whose options, and so whose answer, are different.
This lists those copies, side by side. By default only wordings the fix file
has touched; --all for every repeated wording.

Only question content goes in the file: no student data.

    python scripts/export_repeated_questions.py               # counts, and part 1
    python scripts/export_repeated_questions.py --part 2
    python scripts/export_repeated_questions.py --all

The file is written to static/rp-<random>.json.gz so it can be downloaded
from the site; delete it once it has been downloaded.
"""
import argparse
import gzip
import json
import os
import secrets
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PART_SIZE = 300


def dropped_prints():
    """Wordings whose bad fixes were taken out of the fix file (data/repeated_restore.json)."""
    with open(os.path.join(ROOT, 'data', 'repeated_restore.json')) as f:
        return set(json.load(f))


def groups(touched_only=True, only=None):
    """[[question, ...], ...]: copies of one wording that differ in options or
    answer, oldest first; with ``touched_only`` just wordings the fix file names;
    with ``only`` (a set of fingerprints) just those wordings."""
    from models import MockJAMBQuestion as Q
    from scripts import fix_questions as fq
    touched = only if only is not None else ({fx['fp'] for fx in fq.load()} if touched_only else None)
    by = {}
    query = Q.query.filter(Q.mock_exam_id.is_(None), Q.question_type != 'theory').order_by(Q.id)
    for q in query.all():
        if not (q.question_text or '').strip():
            continue
        fp = fq.fingerprint(q.question_text)
        if touched is not None and fp not in touched:
            continue
        by.setdefault(fp, []).append(q)
    out = []
    for qs in by.values():
        if len(qs) < 2:
            continue
        shapes = {(fq.row_option_print(_opts(q)), (q.correct_option or '').upper()) for q in qs}
        if len(shapes) > 1:
            out.append(qs)
    return sorted(out, key=lambda g: (g[0].subject_id, g[0].id))


def _opts(q):
    from scripts.fix_questions import OPTION_FIELDS
    return {f: getattr(q, f) for f in OPTION_FIELDS}


def export(part=1, size=PART_SIZE, touched_only=True, only=None):
    """(rows of this part, how many questions in all). Whole groups stay in one part."""
    from models import Subject
    from scripts.export_reported_questions import _row
    from scripts.fix_questions import row_option_print
    names = {s.id: s.name for s in Subject.query.all()}
    found = groups(touched_only, only)
    parts, cur = [], []
    for g in found:
        if cur and len(cur) + len(g) > size:
            parts.append(cur)
            cur = []
        cur = cur + g
    if cur:
        parts.append(cur)
    total = sum(len(g) for g in found)
    if part > len(parts):
        return [], total, len(parts)
    group_of = {q.id: n for n, g in enumerate(found, 1) for q in g}
    from scripts.fix_questions import load, fingerprint
    meant = {}          # wording -> the options its tagged fixes were written for
    for fx in load():
        if fx.get('ofp'):
            meant.setdefault(fx['fp'], set()).add(fx['ofp'])
    rows = []
    for q in parts[part - 1]:
        r = _row(q, [])
        r.pop('reports', None)
        if q.passage is not None:       # whole, so a gap far down a long passage can be read
            r['passage'] = {'title': q.passage.title or '', 'body': q.passage.body or ''}
        ofp = row_option_print(_opts(q))
        r.update(subject=names.get(q.subject_id, ''), group=group_of[q.id], ofp=ofp,
                 fixed_for=ofp in meant.get(fingerprint(q.question_text), ()))   # the copy the fixes were written for
        rows.append(r)
    return rows, total, len(parts)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export repeated questions whose copies differ.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--part', type=int, default=1, help='Which part to export (1, 2, 3...).')
    ap.add_argument('--size', type=int, default=PART_SIZE, help='About this many questions per part.')
    ap.add_argument('--all', action='store_true', help='Every repeated wording, not just those the fix file touched.')
    ap.add_argument('--dropped', action='store_true', help='Only the wordings in data/repeated_restore.json.')
    ap.add_argument('--out', help='File to write (default: static/rp-<random>.json.gz).')
    args = ap.parse_args(argv)

    from utils import tenancy, tenant_admin
    tenancy.init_control_plane()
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
        data, total, parts = export(max(1, args.part), max(2, args.size), touched_only=not args.all,
                                     only=dropped_prints() if args.dropped else None)
    if not data:
        print('No repeated questions with different copies%s.' % ('' if total == 0 else ' in part %d' % args.part))
        return 0
    out = args.out or os.path.join(ROOT, 'static', 'rp-%s.json.gz' % secrets.token_hex(8))
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    each = ', '.join('%s %d' % kv for kv in sorted(Counter(r['subject'] for r in data).items()))
    print('%d questions in %d groups (part %d of %d, %d in all) → %s' % (
        len(data), len({r['group'] for r in data}), args.part, parts, total, os.path.abspath(out)))
    print('In this part: %s' % each)
    if not args.out:
        print('Download link: https://<your site>/static/%s  (delete the file afterwards)' % os.path.basename(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
