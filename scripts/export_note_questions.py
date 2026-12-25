#!/usr/bin/env python3
"""Export the past questions behind each ready-made notes topic, to check the
notes cover them.

Only question content goes in the file (question, options, answer,
explanation, exam, year, topic and which Learn-in-steps step it is in): no
students, staff or answers anyone gave.

    python scripts/export_note_questions.py                      # first active school
    python scripts/export_note_questions.py --subdomain pioneer
    python scripts/export_note_questions.py --subjects chemistry,physics

Writes note_questions.json.gz in the current folder and prints its path.
"""
import argparse
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def export(subjects=None):
    from models import Subject
    from utils import ready_notes, topic_notes as tn, topic_steps as ts
    out = {}
    for sub in Subject.query.order_by(Subject.id).all():
        m = ready_notes.module_for_subject(sub)
        if m is None:
            continue
        kind = m.__name__.rsplit('.', 1)[-1]
        if subjects and kind not in subjects:
            continue
        topics = {}
        for topic in ready_notes._targets(sub.id, sub.name, m.topics(), m):
            qs = tn.topic_questions(sub.id, topic)
            if not qs:
                continue
            note = tn.note_for(sub.id, topic, published_only=True)
            parsed = ts.parse(note.body) if note is not None else None
            smap = ts.step_map(sub.id, topic, parsed, [q for q in qs if q.correct_option]) if parsed else {}
            titles = {s['key']: s['title'] for s in (parsed or {}).get('steps', [])}
            rows = []
            for q in qs:
                rows.append({'id': q.id, 'q': q.question_text or '',
                             'opts': {k: v for k, v in dict(q.options).items() if v},
                             'ans': (q.correct_option or '').upper(), 'why': (q.explanation or '')[:1500],
                             'exam': q.exam_body or '', 'year': q.exam_year or '',
                             'step': titles.get(smap.get(q.id) or '', '')})
            topics[topic] = rows
        if topics:
            out.setdefault(kind, {}).update(topics)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export the questions behind the ready-made notes.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--subjects', help='Comma list: biology,chemistry,physics (default: all).')
    ap.add_argument('--out', default='note_questions.json.gz')
    args = ap.parse_args(argv)
    subjects = {s.strip().lower() for s in args.subjects.split(',')} if args.subjects else None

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
        data = export(subjects)
    with gzip.open(args.out, 'wt', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    n = sum(len(v) for t in data.values() for v in t.values())
    print('%d questions in %d topics → %s' % (n, sum(len(t) for t in data.values()), os.path.abspath(args.out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
