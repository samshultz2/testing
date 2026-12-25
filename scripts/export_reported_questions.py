#!/usr/bin/env python3
"""Export the questions students (or the AI answer check) reported, one subject
at a time, to be checked and corrected.

Only question content goes in the file: question, options, key, "why the
answer is correct", exam, year, topic, whether it has a picture or passage,
and each report's reason and note. No student names, ids or answers.

    python scripts/export_reported_questions.py                       # list subjects with open reports
    python scripts/export_reported_questions.py --subject chemistry    # export that subject
    python scripts/export_reported_questions.py --subject chemistry --subdomain pioneer

The file is written to static/rq-<random>.json.gz so it can be downloaded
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


def _row(q, reports):
    p = q.passage
    return {'id': q.id, 'q': q.question_text or '',
            'opts': {k: v for k, v in dict(q.options).items() if v},
            'ans': (q.correct_option or '').upper(), 'why': (q.explanation or '')[:2000],
            'why_by': q.explanation_source or '', 'ai': q.ai_answer or '',
            'exam': q.exam_body or '', 'year': q.exam_year or '', 'topic': q.topic or '',
            'type': q.question_type or 'objective', 'section': q.section or '',
            'picture': bool(q.image_url), 'needs_picture': bool(q.needs_image),
            'passage': ({'title': p.title or '', 'body': (p.body or '')[:3000]} if p is not None else None),
            'reports': [{'reason': r.reason, 'note': (r.note or '')[:300], 'by': 'student' if r.student_id else 'ai'}
                        for r in reports]}


def open_reports():
    """{subject_id: {question_id: [reports]}} for the open reports."""
    from models import QuestionReport, MockJAMBQuestion as Q
    out = {}
    rows = (QuestionReport.query.join(Q, Q.id == QuestionReport.question_id)
            .filter(QuestionReport.status == 'open').order_by(QuestionReport.id).all())
    for r in rows:
        out.setdefault(r.question.subject_id, {}).setdefault(r.question_id, []).append(r)
    return out


def _kind(sub):
    from utils import ready_notes
    from utils.jamb_blueprint import norm_subject
    m = ready_notes.module_for_subject(sub)
    return m.__name__.rsplit('.', 1)[-1] if m is not None else norm_subject(sub.name)


def _has_picture(q):
    return bool(q.image_url or q.needs_image or q.image_required)


def export(subject, pictures=False):
    """Questions with a picture are left out (they are checked by hand on the
    Reported questions page) unless ``pictures``."""
    from models import db, Subject, MockJAMBQuestion as Q
    from utils.jamb_blueprint import norm_subject
    want = {subject.lower(), norm_subject(subject)}
    rows = []
    for sid, by_q in open_reports().items():
        sub = db.session.get(Subject, sid)
        if sub is None or not ({_kind(sub), (sub.name or '').lower(), norm_subject(sub.name)} & want):
            continue
        for qid, reps in by_q.items():
            q = db.session.get(Q, qid)
            if pictures or not _has_picture(q):
                rows.append(dict(_row(q, reps), subject=sub.name))
    return rows


def summary():
    from models import db, Subject
    out = []
    for sid, by_q in open_reports().items():
        sub = db.session.get(Subject, sid)
        out.append((sub.name if sub else '?', _kind(sub) if sub else '?', len(by_q)))
    return sorted(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export reported questions for one subject.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--subject', nargs='+', help='e.g. chemistry, physics, government (omit to list the subjects).')
    ap.add_argument('--with-pictures', action='store_true',
                    help='Include questions with a picture (left out by default: they are done by hand).')
    ap.add_argument('--out', help='File to write (default: static/rq-<random>.json.gz).')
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
        if not args.subject:
            rows = summary()
            if not rows:
                print('No open reports.')
            for name, kind, n in rows:
                arg = '"%s"' % kind if ' ' in kind else kind
                print('%-40s --subject %-22s %d question%s' % (name, arg, n, '' if n == 1 else 's'))
            return 0
        args.subject = ' '.join(args.subject) if args.subject else None
        data = export(args.subject, pictures=args.with_pictures)
    if not data:
        print('No open reports for %s.' % args.subject)
        return 0
    out = args.out or os.path.join(ROOT, 'static', 'rq-%s.json.gz' % secrets.token_hex(8))
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    print('%d reported questions → %s' % (len(data), os.path.abspath(out)))
    if not args.out:
        print('Download link: https://<your site>/static/%s  (delete the file afterwards)' % os.path.basename(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
