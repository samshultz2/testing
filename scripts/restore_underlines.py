"""Put back the underlined word / letters on English questions imported from
myschool.ng before underlines were kept (vowel, consonant and "word underlined"
questions showed with nothing underlined). Needs internet access to myschool.ng.

    .venv/bin/python scripts/restore_underlines.py              # how many need it
    .venv/bin/python scripts/restore_underlines.py --apply      # fix them all
    .venv/bin/python scripts/restore_underlines.py --apply --limit 50
    .venv/bin/python scripts/restore_underlines.py --apply --restart   # from the beginning

It saves its place, so you can stop it (Ctrl+C) and run it again to carry on.
"""
import functools
import os
import sys

print = functools.partial(print, flush=True)   # progress shows in a log file as it happens

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402


def main():
    args = sys.argv[1:]
    limit = None
    if '--limit' in args:
        limit = int(args[args.index('--limit') + 1])
    app = create_app()
    with app.app_context():
        from models import SchoolSettings
        from utils.myschool_underline import candidates, restore, _CURSOR
        restart = '--restart' in args
        since = 0 if restart else int(SchoolSettings.get(_CURSOR, 0) or 0)
        n = candidates(since).count()
        print('%d English question(s) mention an underline and have none yet.' % n)
        if '--apply' not in args:
            print('Dry run. Re-run with --apply to fetch them from myschool.ng and fix them.')
            return
        r = restore(limit=limit, restart=restart, report=print)
        print('\nChecked %(checked)d: %(fixed)d fixed, %(no_underline)d had nothing new to add, '
              '%(changed_text)d skipped (edited here), %(not_found)d could not be read. %(left)d left.' % r)


if __name__ == '__main__':
    main()
