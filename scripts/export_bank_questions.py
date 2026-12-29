#!/usr/bin/env python3
"""Export every bank question of some subjects, in full, so the wording and
the maths (LaTeX, tables, formulas) can be checked and tidied, and put back
with scripts/fix_questions.py.

Only question content goes in the file: question, options, key, explanation,
model answer, exam, year, topic, type and passage. No student data. Nothing
is cut short (a tidied text replaces the old one whole).

    python scripts/export_bank_questions.py --subject maths
    python scripts/export_bank_questions.py --subject "physics, chemistry"
    python scripts/export_bank_questions.py --all --skip "maths, physics, chemistry"
    python scripts/export_bank_questions.py --subject biology --part 2      # big subjects come in parts
    python scripts/export_bank_questions.py --subject english --exam "WAEC, JAMB" --objective

The file is written to static/bq-<random>.json.gz so it can be downloaded
from the site; delete it once it has been downloaded.
"""
import argparse
import gzip
import json
import os
import secrets
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PART_SIZE = 6000


def _row(q, subject):
    p = q.passage
    return {'id': q.id, 'subject': subject, 'q': q.question_text or '',
            'opts': {k: v for k, v in dict(q.options).items() if v},
            'ans': (q.correct_option or '').upper(),
            'why': q.explanation or '', 'why_by': q.explanation_source or '',
            'model': q.answer_text or '', 'model_by': q.answer_source or '',
            'exam': q.exam_body or '', 'year': q.exam_year or '', 'topic': q.topic or '',
            'type': q.question_type or 'objective', 'section': q.section or '',
            'picture': bool(q.image_url), 'picture_url': q.image_url or '', 'needs_picture': bool(q.needs_image or q.image_required),
            'passage': ({'title': p.title or '', 'body': p.body or ''} if p is not None else None)}


def export(subject, part=1, size=PART_SIZE, skip=None, exams=None, objective=False):
    """(rows of this part, how many there are in all). ``subject``: one name,
    several separated by commas, or None for every subject. ``exams``: exam
    bodies to keep (e.g. ['WAEC', 'JAMB'], any case); ``objective``: leave out
    theory questions."""
    from models import Subject, MockJAMBQuestion as Q
    from scripts.export_unexplained_questions import _named
    found = Subject.query.all() if subject is None else _named(subject)
    if skip:
        out = {s.id for s in _named(skip)}
        found = [s for s in found if s.id not in out]
    subs = {s.id: s.name for s in found}
    q = Q.query.filter(Q.subject_id.in_(list(subs) or [-1]), Q.mock_exam_id.is_(None))
    if exams:
        from sqlalchemy import func
        want = {e.strip().upper() for e in exams if e.strip()}
        if want & {'WAEC', 'JAMB'}:
            want.add('BOTH')                       # questions set for both exams
        q = q.filter(func.upper(func.trim(Q.exam_body)).in_(sorted(want)))
    if objective:
        from sqlalchemy import or_
        q = q.filter(or_(Q.question_type.is_(None), Q.question_type == '', Q.question_type == 'objective'))
    q = q.order_by(Q.subject_id, Q.id)
    rows = [_row(x, subs[x.subject_id]) for x in q.offset((part - 1) * size).limit(size).all()]
    return rows, q.count()


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export bank questions in full, for tidying.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--subject', nargs='+', help='e.g. maths, or "physics, chemistry".')
    ap.add_argument('--all', action='store_true', help='Every subject.')
    ap.add_argument('--skip', nargs='+', help='Subjects to leave out, e.g. --skip "maths, physics".')
    ap.add_argument('--part', type=int, default=1, help='Which part to export (1, 2, 3...).')
    ap.add_argument('--size', type=int, default=PART_SIZE, help='Questions per part (default %d).' % PART_SIZE)
    ap.add_argument('--exam', nargs='+', help='Only these exam bodies, e.g. --exam "WAEC, JAMB".')
    ap.add_argument('--objective', action='store_true', help='Only objective (multiple-choice) questions.')
    ap.add_argument('--out', help='File to write (default: static/bq-<random>.json.gz).')
    args = ap.parse_args(argv)
    if not args.subject and not args.all:
        ap.error('name --subject or --all')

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
        subject = None if args.all else ' '.join(args.subject)
        size = max(1, args.size)
        data, total = export(subject, part=max(1, args.part), size=size,
                             skip=' '.join(args.skip) if args.skip else None,
                             exams=' '.join(args.exam).replace(',', ' ').split() if args.exam else None,
                             objective=args.objective)
    if not data:
        print('Nothing to export (part %d).' % args.part)
        return 0
    out = args.out or os.path.join(ROOT, 'static', 'bq-%s.json.gz' % secrets.token_hex(8))
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    from collections import Counter
    each = ', '.join('%s %d' % kv for kv in sorted(Counter(r['subject'] for r in data).items()))
    print('%d questions (part %d of %d, %d in all) → %s' % (len(data), args.part, -(-total // size), total, os.path.abspath(out)))
    print('In this part: %s' % each)
    print('By exam: %s' % ', '.join('%s %d' % kv for kv in sorted(Counter(r['exam'] or '?' for r in data).items())))
    if not args.out:
        print('Download link: https://<your site>/static/%s  (delete the file afterwards)' % os.path.basename(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
