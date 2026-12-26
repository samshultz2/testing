#!/usr/bin/env python3
"""Export bank questions that still have no "why the answer is correct"
(objective) or no model answer (theory), one subject at a time, so the
answers can be checked and written and put back with scripts/fix_questions.py.

Only question content goes in the file: question, options, key, any
explanation or model answer it already has (and who wrote it), exam, year,
topic and passage. No student data. Questions with a picture are left out
(they are done by hand), unless --with-pictures.

    python scripts/export_unexplained_questions.py                         # list subjects and counts
    python scripts/export_unexplained_questions.py --subject chemistry      # the first 300 of chemistry
    python scripts/export_unexplained_questions.py --subject chemistry --part 2
    python scripts/export_unexplained_questions.py --subject chemistry --include-ai   # AI-written ones too
    python scripts/export_unexplained_questions.py --subject "physics, government, economics"   # several at once
    python scripts/export_unexplained_questions.py --all                    # every subject in one file
    python scripts/export_unexplained_questions.py --all --skip "english, maths"   # every subject but these
    python scripts/export_unexplained_questions.py --all --needs-pictures   # questions waiting for a picture

The file is written to static/uq-<random>.json.gz so it can be downloaded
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

PART_SIZE = 300


def _empty(col):
    from models import db
    return col.is_(None) | (db.func.trim(col) == '')


def _no_picture(Q):
    return (_empty(Q.image_url) & ((Q.needs_image.is_(None)) | (Q.needs_image == False))  # noqa: E712
            & ((Q.image_required.is_(None)) | (Q.image_required == False)))  # noqa: E712


def waiting_for_picture(subject_ids):
    """Bank questions on the Needs images list that have no picture yet (with
    or without an explanation), by subject, oldest first."""
    from models import MockJAMBQuestion as Q
    ids = list(subject_ids) if isinstance(subject_ids, (list, tuple, set)) else [subject_ids]
    return (Q.query.filter(Q.subject_id.in_(ids or [-1]), Q.mock_exam_id.is_(None), _empty(Q.image_url),
                           (Q.needs_image.is_(True)) | (Q.image_required.is_(True)),
                           (Q.image_not_needed.is_(None)) | (Q.image_not_needed == False))  # noqa: E712
            .order_by(Q.subject_id, Q.id))


def wanted(subject_ids, include_ai=False, pictures=False):
    """Bank questions of the subject with no explanation (objective) or no
    model answer (theory); with ``include_ai`` also those whose explanation or
    model answer the AI wrote. By subject, oldest first, so the parts stay stable."""
    from models import MockJAMBQuestion as Q
    theory = Q.question_type == 'theory'
    no_why = _empty(Q.explanation) | (Q.explanation_source == 'ai') if include_ai else _empty(Q.explanation)
    no_model = _empty(Q.answer_text) | (Q.answer_source == 'ai') if include_ai else _empty(Q.answer_text)
    ids = list(subject_ids) if isinstance(subject_ids, (list, tuple, set)) else [subject_ids]
    q = Q.query.filter(Q.subject_id.in_(ids or [-1]), Q.mock_exam_id.is_(None),
                       (theory & no_model) | (~theory & no_why))
    if not pictures:
        q = q.filter(_no_picture(Q))
    return q.order_by(Q.subject_id, Q.id)


def counts(subject_id):
    """{missing, ai}: how many have nothing yet, and how many only the AI's words."""
    plain = wanted(subject_id).count()
    return {'missing': plain, 'ai': wanted(subject_id, include_ai=True).count() - plain}


def _row(q):
    from scripts.export_reported_questions import _row as base
    r = base(q, [])
    r.pop('reports', None)
    r['model'] = (q.answer_text or '')[:3000] if (q.question_type or '') == 'theory' else ''
    r['model_by'] = q.answer_source or ''
    return r


def _subjects(name):
    from models import Subject
    from scripts.export_reported_questions import _kind
    from utils.jamb_blueprint import norm_subject
    want = {name.lower(), norm_subject(name)}
    return [s for s in Subject.query.all() if {_kind(s), (s.name or '').lower(), norm_subject(s.name)} & want]


def _named(subject):
    found, seen = [], set()
    for name in (n.strip() for n in subject.split(',')):
        for s in _subjects(name) if name else []:
            if s.id not in seen:
                seen.add(s.id)
                found.append(s)
    return found


def export(subject, part=1, include_ai=False, pictures=False, size=PART_SIZE, skip=None, needs_pictures=False):
    """(rows of this part, how many there are in all). ``subject``: one name,
    several separated by commas, or None for every subject. ``skip``: subjects
    to leave out, named the same way."""
    from models import Subject
    if subject is None:
        found = Subject.query.all()
    else:
        found = _named(subject)
    if skip:
        out = {s.id for s in _named(skip)}
        found = [s for s in found if s.id not in out]
    subs = {s.id: s.name for s in found}
    q = waiting_for_picture(list(subs)) if needs_pictures else wanted(list(subs), include_ai=include_ai,
                                                                      pictures=pictures)
    rows = [dict(_row(x), subject=subs[x.subject_id])
            for x in q.offset((part - 1) * size).limit(size).all()]
    return rows, q.count()


def summary():
    from models import Subject, MockJAMBQuestion as Q
    from scripts.export_reported_questions import _kind
    out = []
    ids = {sid for (sid,) in Q.query.with_entities(Q.subject_id).filter(Q.mock_exam_id.is_(None)).distinct()}
    for s in Subject.query.filter(Subject.id.in_(ids or [-1])).all():
        c = counts(s.id)
        if c['missing'] or c['ai']:
            out.append((s.name, _kind(s), c['missing'], c['ai']))
    return sorted(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export questions with no explanation or model answer.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--subject', nargs='+', help='e.g. chemistry, government (omit to list the subjects).')
    ap.add_argument('--all', action='store_true', help='Every subject, in one file.')
    ap.add_argument('--skip', nargs='+', help='Subjects to leave out, e.g. --skip "english, maths".')
    ap.add_argument('--part', type=int, default=1, help='Which part to export (1, 2, 3...).')
    ap.add_argument('--size', type=int, default=PART_SIZE, help='Questions per part (default %d).' % PART_SIZE)
    ap.add_argument('--include-ai', action='store_true', help='Also questions whose explanation the AI wrote.')
    ap.add_argument('--with-pictures', action='store_true', help='Include questions with a picture.')
    ap.add_argument('--needs-pictures', action='store_true',
                    help='Instead: questions on the Needs images list with no picture yet, to draw.')
    ap.add_argument('--out', help='File to write (default: static/uq-<random>.json.gz).')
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
        if args.needs_pictures and not args.subject:
            args.all = True
        if not args.subject and not args.all:
            rows = summary()
            if not rows:
                print('Every question has an explanation or model answer.')
            print('%-36s %-26s %8s %8s' % ('Subject', '', 'missing', 'AI only'))
            for name, kind, n, ai in rows:
                arg = '"%s"' % kind if ' ' in kind else kind
                print('%-36s --subject %-16s %8d %8d' % (name[:36], arg, n, ai))
            return 0
        subject = None if args.all else ' '.join(args.subject)
        size = max(1, args.size)
        data, total = export(subject, part=max(1, args.part), include_ai=args.include_ai,
                             pictures=args.with_pictures, size=size,
                             skip=' '.join(args.skip) if args.skip else None,
                             needs_pictures=args.needs_pictures)
        subject = subject or 'any subject'
    if not data:
        print('Nothing to export for %s (part %d).' % (subject, args.part))
        return 0
    out = args.out or os.path.join(ROOT, 'static', 'uq-%s.json.gz' % secrets.token_hex(8))
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    parts = -(-total // size)
    from collections import Counter
    each = ', '.join('%s %d' % kv for kv in sorted(Counter(r['subject'] for r in data).items()))
    print('%d questions (part %d of %d, %d in all) → %s' % (len(data), args.part, parts, total, os.path.abspath(out)))
    print('In this part: %s' % each)
    if not args.out:
        print('Download link: https://<your site>/static/%s  (delete the file afterwards)' % os.path.basename(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
