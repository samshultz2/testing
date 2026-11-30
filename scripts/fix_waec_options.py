"""Repair older WAEC / NECO questions downloaded from myschool.ng before five
options (A–E) were understood.

    .venv/bin/python scripts/fix_waec_options.py                 # how many
    .venv/bin/python scripts/fix_waec_options.py --theory        # 1) objective questions saved as theory
    .venv/bin/python scripts/fix_waec_options.py --option-e      # 2) add the missing option E
    .venv/bin/python scripts/fix_waec_options.py --option-e --years 1988-2000
    .venv/bin/python scripts/fix_waec_options.py --option-e --exam JAMB --years 1978-1999 --limit 50

1) Questions such as English cloze items ("choose the best option from letters
   A – E") that were saved as theory are re-read and saved again as objective
   questions, grouped under their passage. Only questions whose wording looks
   objective are checked; add --all to check every downloaded theory question.
2) Objective questions whose myschool page has an option E get it added.
   WAEC and NECO by default; --exam JAMB (or NECO, WAEC, Post-UTME) for one exam.
   Resumable: stop it (Ctrl+C) and run it again to carry on (--restart to begin
   again). Add --limit N to try a few first.
"""
import functools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402

print = functools.partial(print, flush=True)


def _arg(args, name, cast=str):
    return cast(args[args.index(name) + 1]) if name in args else None


def main():
    args = sys.argv[1:]
    limit = _arg(args, '--limit', int)
    years = _arg(args, '--years')
    exam = (_arg(args, '--exam') or '').upper()
    names = {'WAEC': 'WAEC', 'NECO': 'NECO', 'JAMB': 'JAMB', 'POST-UTME': 'Post-UTME'}
    bodies = (names[exam],) if exam in names else ('WAEC', 'NECO')
    y1 = y2 = None
    if years:
        a, _, b = years.partition('-')
        y1, y2 = int(a), int(b or a)
    app = create_app()
    with app.app_context():
        from utils.mock_jamb_schema import ensure_mock_jamb_schema
        ensure_mock_jamb_schema()                 # the option E column, if not migrated yet
        from models import MockJAMBQuestion as Q
        from utils import myschool_harvest as mh
        theory = Q.query.filter(Q.question_type == 'theory', Q.source == 'myschool', Q.mock_exam_id.is_(None)).all()
        suspect = [q for q in theory if mh._LOOKS_OBJECTIVE.search(q.question_text or '')]
        no_e = Q.query.filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'), Q.source == 'myschool',
                              Q.mock_exam_id.is_(None), Q.option_e.is_(None),
                              Q.exam_body.in_(bodies)).count()
        if '--theory' not in args and '--option-e' not in args:
            print('%d downloaded theory question(s) look like objective ones (%d theory in all).' % (len(suspect), len(theory)))
            print('%d %s objective question(s) could be missing an option E.' % (no_e, ' / '.join(bodies)))
            print('Run with --theory and/or --option-e to fix them (see the top of this file).')
            return
        if '--theory' in args:
            print('Re-reading %d theory question(s)…' % (len(theory) if '--all' in args else len(suspect)))
            r = mh.fix_mislabelled_theory(limit=limit, every='--all' in args, report=print)
            print('Checked %(checked)d: %(converted)d saved as objective, %(still_theory)d really theory, '
                  '%(not_read)d could not be read.' % r)
        if '--option-e' in args:
            r = mh.add_option_e(year_from=y1, year_to=y2, limit=limit, restart='--restart' in args, report=print,
                                bodies=bodies)
            print('Checked %(checked)d of %(total)d: option E added to %(added_e)d, %(not_read)d could not be read.' % r)


if __name__ == '__main__':
    main()
