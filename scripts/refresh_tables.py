"""Re-read the myschool.ng questions that contain a table, so the blank cells
of "copy and complete the table" questions keep their columns (the given
values used to slide left into the wrong columns).

    .venv/bin/python scripts/refresh_tables.py              # how many
    .venv/bin/python scripts/refresh_tables.py --apply      # fix them
    .venv/bin/python scripts/refresh_tables.py --apply --limit 20
    .venv/bin/python scripts/refresh_tables.py --apply --restart

It saves its place; stop it (Ctrl+C) and run it again to carry on.
Note: it replaces each question's text with myschool's — re-do any hand edits.
"""
import functools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402

print = functools.partial(print, flush=True)


def main():
    args = sys.argv[1:]
    limit = int(args[args.index('--limit') + 1]) if '--limit' in args else None
    app = create_app()
    with app.app_context():
        from sqlalchemy import or_
        from models import SchoolSettings, MockJAMBQuestion as Q
        from utils.myschool_harvest import refresh_tables, _TABLE_CURSOR
        restart = '--restart' in args
        since = 0 if restart else int(SchoolSettings.get(_TABLE_CURSOR, 0) or 0)
        n = Q.query.filter(Q.source == 'myschool', Q.mock_exam_id.is_(None), Q.id > since,
                           or_(Q.question_text.like('%[table:%'), Q.answer_text.like('%[table:%'))).count()
        print('%d downloaded question(s) with a table to re-read.' % n)
        if '--apply' not in args:
            print('Dry run. Re-run with --apply to fetch them from myschool.ng and fix them.')
            return
        r = refresh_tables(limit=limit, restart=restart, report=print)
        print('\nChecked %(checked)d: %(updated)d fixed, %(unchanged)d already right, '
              '%(not_read)d could not be read.' % r)


if __name__ == '__main__':
    main()
