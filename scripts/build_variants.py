"""Find number templates for every calculation subject (no AI needed).

    .venv/bin/python scripts/build_variants.py           # report only
    .venv/bin/python scripts/build_variants.py --apply   # save them

The same as "Find questions that can get new numbers" on the staff page
Mock JAMB > Study area > New numbers, for all subjects at once.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    apply = '--apply' in sys.argv
    from app import app
    with app.app_context():
        from utils import question_variants as qv, study
        for s in sorted(study.subjects_for_staff(), key=lambda s: s.name.lower()):
            if not qv.calc_subject(s.name):
                continue
            res = qv.build_subject(s, apply=apply)
            print('%-28s checked %4d  new numbers %4d  kept (yours) %d' % (s.name, res['checked'], res['made'],
                                                                            res['kept_staff']))
            for why, n in sorted(res['reasons'].items(), key=lambda kv: -kv[1])[:5]:
                print('    left alone: %-55s %d' % (why, n))
        if not apply:
            print('\nNothing saved. Run again with --apply to save.')


if __name__ == '__main__':
    main()
