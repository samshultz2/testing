"""A new web worker gets ready before it takes requests (utils/warmup.py)."""
import pytest


def test_warmup_loads_templates_and_the_school(app):
    from utils import warmup
    app.config['BANK_CACHE'] = True
    try:
        out = warmup.run(app, budget=20)
    finally:
        app.config.pop('BANK_CACHE', None)
    assert out['templates'] > 100 and out['schools'] == 1
    assert out['seconds'] < 25


def test_warmup_never_fails_the_worker(app, monkeypatch):
    from utils import warmup
    def boom(*a, **k):
        raise RuntimeError('database down')
    monkeypatch.setattr(warmup, '_school', boom)
    out = warmup.run(app, budget=5)          # logs and carries on
    assert out['schools'] == 0


def test_gunicorn_hook_is_there_and_can_be_turned_off(monkeypatch):
    import runpy
    conf = runpy.run_path('gunicorn.conf.py')
    hook = conf['post_worker_init']
    monkeypatch.setenv('WARMUP', '0')
    class W:                                  # nothing is touched when it's off
        wsgi = None
    assert hook(W()) is None
