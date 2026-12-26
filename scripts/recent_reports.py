"""Show the latest question reports and where each one went (open, fixed or
dismissed), and reopen one if it was closed by mistake.

    .venv/bin/python scripts/recent_reports.py                 # last 15, every school
    .venv/bin/python scripts/recent_reports.py --subject government --limit 30
    .venv/bin/python scripts/recent_reports.py --subdomain myschool --reopen 123
                                                           # put report 123 back on the open list

Only question details are printed, never who sent a report ("test" marks the
test student's own reports).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def show(limit, subject):
    from models import db, QuestionReport, MockJAMBQuestion as Q, Subject, Student
    from utils.test_student import everywhere
    q = (db.session.query(QuestionReport, Q, Subject.name)
         .join(Q, Q.id == QuestionReport.question_id)
         .outerjoin(Subject, Subject.id == Q.subject_id))
    if subject:
        q = q.filter(Subject.name.ilike('%%%s%%' % subject))
    rows = q.order_by(QuestionReport.created_at.desc()).limit(limit).all()
    tests = {i for (i,) in db.session.execute(everywhere(
        db.select(Student.id).where(Student.is_test.is_(True))))}
    if not rows:
        print('  no reports')
    for r, question, name in rows:
        text = ' '.join((question.question_text or '').split())[:60]
        print('  report %-6d %s  %-12s q%-6d %-9s%s%s  %s' % (
            r.id, r.created_at.strftime('%Y-%m-%d %H:%M') if r.created_at else '?', (name or '?')[:12], question.id,
            r.status, (' closed ' + r.resolved_at.strftime('%Y-%m-%d %H:%M')) if r.resolved_at else '',
            ' test' if r.student_id in tests else '', text))


def reopen(rid):
    from models import db, QuestionReport
    r = db.session.get(QuestionReport, rid)
    if r is None:
        return False
    r.status, r.resolved_at, r.resolved_by = 'open', None, None
    db.session.commit()
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description='Latest question reports, and reopening one.')
    ap.add_argument('--subdomain', help='Only this school.')
    ap.add_argument('--subject', help='Only this subject (part of its name).')
    ap.add_argument('--limit', type=int, default=15)
    ap.add_argument('--reopen', type=int, metavar='REPORT_ID', help='Put this report back on the open list.')
    args = ap.parse_args(argv)
    if args.reopen and not args.subdomain:
        ap.error('--reopen needs --subdomain (report numbers belong to one school)')
    from utils import tenancy, tenant_admin
    tenancy.init_control_plane()
    if args.subdomain:
        t = tenancy.get_tenant(args.subdomain)
        targets = [t] if t and t.status == 'active' and t.database_url else []
    else:
        targets = tenant_admin.active_tenants()
    for t in targets:
        app = tenant_admin.tenant_app(t.database_url)
        with app.app_context():
            if args.reopen:
                if reopen(args.reopen):
                    print('%s: report %d is open again' % (t.subdomain, args.reopen))
            else:
                print(t.subdomain)
                show(max(1, args.limit), args.subject)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
