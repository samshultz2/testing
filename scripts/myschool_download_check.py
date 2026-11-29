"""Why isn't the myschool.ng download moving? Prints the download's saved
state, the recent background jobs that run it, and whether this server can
still read a myschool.ng list page and a question. Changes nothing.

    .venv/bin/python scripts/myschool_download_check.py
    .venv/bin/python scripts/myschool_download_check.py chemistry waec 2020
"""
import functools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402

print = functools.partial(print, flush=True)


def main():
    args = sys.argv[1:]
    slug, exam, year = (args + ['chemistry', 'waec', '2020'][len(args):])[:3]
    app = create_app()
    with app.app_context():
        from models import BackgroundJob
        from utils import myschool as ms
        from utils.jobs import async_enabled
        from utils.myschool_harvest import get_state, _public, HARVEST_JOB, harvest_job_pending

        print('== Settings')
        print('ASYNC_JOBS (download runs on the server): %s' % async_enabled(app))

        print('\n== Saved download')
        st = get_state()
        if not st:
            print('No download saved.')
        else:
            pub = _public(st)
            for k in ('status', 'runner', 'kinds', 'exam', 'cells_done', 'cells_total', 'added', 'duplicates',
                      'skipped', 'last_error', 'current', 'percent', 'updated_at'):
                if k in pub:
                    print('  %-12s %s' % (k, pub[k]))
            for k in ('error', 'last_error', 'message', 'updated_at', 'run_since'):
                if st.get(k) and k not in pub:
                    print('  %-12s %s' % (k, st[k]))
        print('Job queued or running now: %s' % harvest_job_pending())

        print('\n== Last download jobs')
        jobs = (BackgroundJob.query.filter_by(kind=HARVEST_JOB)
                .order_by(BackgroundJob.id.desc()).limit(6).all())
        if not jobs:
            print('None.')
        for j in jobs:
            print('  #%s %-9s created %s started %s finished %s' % (
                j.id, j.status, j.created_at, j.started_at, j.finished_at))
            if j.message:
                print('      %s' % j.message[:300])
        other = (BackgroundJob.query.filter(BackgroundJob.status.in_(('queued', 'running')))
                 .order_by(BackgroundJob.id).limit(10).all())
        if other:
            print('\nAll queued/running jobs:')
            for j in other:
                print('  #%s %s %s created %s' % (j.id, j.kind, j.status, j.created_at))

        print('\n== Can this server read myschool.ng?')
        sess = ms._session()
        url = ms.listing_url(slug, exam, year)
        print('List page: ' + url)
        html = ms.fetch(url, sess)
        if not html:
            print('  Could NOT download it (blocked, timed out or the site is down).')
            return
        print('  Downloaded %d characters.' % len(html))
        try:
            ids = ms.list_question_ids(slug, exam, year, sess, max_pages=1)
        except Exception as e:  # noqa: BLE001
            print('  Reading the list failed: %s: %s' % (type(e).__name__, e))
            return
        ids = list(ids)
        print('  Questions found on page 1: %d' % len(ids))
        if not ids:
            print('  The page downloaded but no questions were found in it — myschool may have changed its layout.')
            print('  Start of page: ' + ' '.join(html[:600].split()))
            return
        qurl = ms.question_url(slug, exam, year, ids[0])
        print('First question: ' + qurl)
        qh = ms.fetch(qurl, sess)
        if not qh:
            print('  Could NOT download the question page.')
            return
        p = ms.parse_detail(qh)
        print('  Read OK: %s' % bool(p))
        if p:
            print('  ' + ' '.join(str(p)[:300].split()))


if __name__ == '__main__':
    main()
