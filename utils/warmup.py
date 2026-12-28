"""Get a new web worker ready before it takes requests.

Gunicorn replaces each worker after about a thousand requests. A fresh worker
starts empty, and the first person it served used to wait while it loaded
page templates, connected to the school's database and worked out the
question-bank figures (which English questions are on an older novel, ...).
``run(app)`` does that work first, from gunicorn's ``post_worker_init``, while
the other workers keep serving.

It only fills the same stores pages fill anyway, under their usual rules (the
bank figures are checked against the bank on every use and kept at most ten
minutes), so nothing shown is older than without it. Nothing about a student
or a staff member is read or kept. It stops after ``BUDGET_S`` seconds and
never fails the worker: any error is logged and the worker starts as before.
"""
import random
import time

BUDGET_S = 8.0


def _templates(app, until):
    """Load every page template (from the compiled copies kept on disk)."""
    n = 0
    env = app.jinja_env
    # the pages the apps and staff open most first, then the rest
    hot = ('mock_jamb/', 'cbt/', 'dashboard', 'students/', 'attendance/', 'results/')
    names = sorted(env.list_templates(), key=lambda t: (not t.startswith(hot), t))
    for name in names:
        if time.monotonic() > until:
            break
        if not name.endswith(('.html', '.txt', '.xml')):
            continue
        try:
            env.get_template(name)
            n += 1
        except Exception:
            pass
    return n


def _school(app):
    """One school's database: a connection and the question-bank figures."""
    from models import db
    from utils.study import _old_novel_ids
    db.session.execute(db.text('SELECT 1'))
    _old_novel_ids(None)                 # fills utils.bank_cache for this school
    db.session.rollback()


def _schools(app, until):
    from flask import g
    done = 0
    if not app.config.get('MULTI_TENANT'):
        with app.test_request_context('/'):
            _school(app)
        return 1
    from utils import tenancy
    from utils.tenant_runtime import _engine_for
    tenants = [t for t in tenancy.list_tenants() if t.status == 'active' and t.database_url]
    random.shuffle(tenants)              # with many schools, workers share the warming out
    for t in tenants:
        if time.monotonic() > until:
            break
        try:
            eng = _engine_for(t.database_url)
            with app.test_request_context('/'):
                g.tenant_engine = eng
                _school(app)
            # Hand the connection back: with many schools, every worker keeping
            # one open to each could use up the database's connections. The
            # figures worked out stay in memory; a request reconnects at once.
            eng.dispose()
            done += 1
        except Exception:
            app.logger.warning('warm-up skipped a school', exc_info=True)
    return done


def run(app, budget=BUDGET_S):
    """Warm this worker up; returns what it did (for the log)."""
    t0 = time.monotonic()
    until = t0 + budget
    out = {'templates': 0, 'schools': 0}
    try:
        out['templates'] = _templates(app, t0 + budget / 2)
    except Exception:
        app.logger.warning('warm-up: templates', exc_info=True)
    try:
        out['schools'] = _schools(app, until)
    except Exception:
        app.logger.warning('warm-up: schools', exc_info=True)
    out['seconds'] = round(time.monotonic() - t0, 2)
    return out
