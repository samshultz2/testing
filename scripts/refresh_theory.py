"""Re-read the WAEC / NECO theory questions already downloaded from myschool.ng
with the current reader: tables show as real tables, the model answer is kept,
and myschool's advert banners are no longer saved as the question's picture.

    .venv/bin/python scripts/refresh_theory.py              # how many
    .venv/bin/python scripts/refresh_theory.py --apply      # fix them
    .venv/bin/python scripts/refresh_theory.py --apply --limit 20
    .venv/bin/python scripts/refresh_theory.py --apply --restart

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
        from models import SchoolSettings, MockJAMBQuestion as Q
        from utils.myschool_harvest import refresh_theory, _THEORY_CURSOR
        restart = '--restart' in args
        since = 0 if restart else int(SchoolSettings.get(_THEORY_CURSOR, 0) or 0)
        n = Q.query.filter(Q.question_type == 'theory', Q.source == 'myschool',
                           Q.mock_exam_id.is_(None), Q.id > since).count()
        print('%d downloaded theory question(s) to re-read.' % n)
        if '--apply' not in args:
            print('Dry run. Re-run with --apply to fetch them from myschool.ng and fix them.')
            return
        r = refresh_theory(limit=limit, restart=restart, report=print)
        print('\nChecked %(checked)d: %(updated)d updated, %(pictures_removed)d wrong pictures removed, '
              '%(not_read)d could not be read.' % r)


if __name__ == '__main__':
    main()
