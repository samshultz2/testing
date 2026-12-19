"""The background needs-image scan must not disturb the page that started it.

It used to run under a copy of the page's request context; pushing that copy
re-matched the URL on the *same* request object, so a page served through the
staff app's /staff/site proxy lost its blueprint's template helpers mid-render
("'qlabel' is undefined" on the Mock JAMB bank)."""
import threading

from utils import mock_figures


class _Rule:
    endpoint = 'mock_jamb.bank'


def test_sync_soon_thread_leaves_request_alone(app, monkeypatch):
    ran = threading.Event()
    seen = {}

    def fake_sync(force=False, every=600):
        from flask import has_app_context, has_request_context
        seen['app'] = has_app_context()
        seen['request'] = has_request_context()
        ran.set()

    monkeypatch.setenv('POSYHUB_TESTING', '0')
    monkeypatch.setattr(mock_figures, 'sync', fake_sync)
    monkeypatch.setattr(mock_figures, '_last', {})
    monkeypatch.setattr(mock_figures, '_running', {})
    with app.test_request_context('/api/v1/staff/site/mock-jamb/bank'):
        from flask import request
        rule = _Rule()
        request.url_rule = rule
        mock_figures.sync_soon()
        assert ran.wait(5), 'the background scan did not run'
        assert request.url_rule is rule
        assert request.blueprint == 'mock_jamb'
    assert seen == {'app': True, 'request': False}
