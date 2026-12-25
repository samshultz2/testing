#!/usr/bin/env python3
"""Export the past questions behind each ready-made notes topic, to check the
notes cover them.

Only question content goes in the file (question, options, answer,
explanation, exam, year, topic and which Learn-in-steps step it is in): no
students, staff or answers anyone gave.

    python scripts/export_note_questions.py                      # first active school
    python scripts/export_note_questions.py --subdomain pioneer
    python scripts/export_note_questions.py --subjects chemistry,physics
    python scripts/export_note_questions.py --subjects government,economics,history,commerce,crs,literature

Subjects without ready-made notes yet (History, Commerce, CRS, Literature,
...) are exported too: every question, by its topic in the bank.

Writes note_questions.json.gz in the current folder and prints its path.
"""
import argparse
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _row(q, step=''):
    return {'id': q.id, 'q': q.question_text or '',
            'opts': {k: v for k, v in dict(q.options).items() if v},
            'ans': (q.correct_option or '').upper(), 'why': (q.explanation or '')[:1500],
            'exam': q.exam_body or '', 'year': q.exam_year or '', 'step': step}


def _by_bank_topic(sub):
    """{topic: rows} for a subject with no notes yet: every objective question
    it has (set-text questions included), under the topic students see."""
    from models import MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    from utils.study import usable
    maps, coded = label_maps({sub.id})
    topics = {}
    rows = usable(sub.id).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))
    for q in rows.order_by(Q.exam_year.desc(), Q.id.desc()).all():
        t, _s = label(sub.id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
        if not t or t == NOT_CODED:
            t = (q.topic or '').strip() or 'No topic'
        if (q.section or '') == 'novel':
            t = 'Set text: ' + t
        topics.setdefault(t, []).append(_row(q))
    return topics


def export(subjects=None):
    from models import Subject
    from utils import ready_notes, topic_notes as tn, topic_steps as ts
    from utils.jamb_blueprint import norm_subject
    wanted = {norm_subject(s) for s in subjects} | set(subjects) if subjects else None
    out = {}
    for sub in Subject.query.order_by(Subject.id).all():
        m = ready_notes.module_for_subject(sub)
        kind = m.__name__.rsplit('.', 1)[-1] if m is not None else norm_subject(sub.name)
        if wanted and kind not in wanted:
            continue
        if m is None:
            if not wanted:
                continue          # by default only subjects with notes
            topics = _by_bank_topic(sub)
            if topics:
                out.setdefault(kind, {}).update(topics)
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
                rows.append(_row(q, titles.get(smap.get(q.id) or '', '')))
            topics[topic] = rows
        if topics:
            out.setdefault(kind, {}).update(topics)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='Export the questions behind the ready-made notes.')
    ap.add_argument('--subdomain', help='The school to read (default: the first active one).')
    ap.add_argument('--subjects', help='Comma list, e.g. government,economics,history,commerce,crs,literature (default: all subjects with notes).')
    ap.add_argument('--out', default='note_questions.json.gz')
    args = ap.parse_args(argv)
    subjects = {s.strip().lower() for s in args.subjects.split(',') if s.strip()} if args.subjects else None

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
