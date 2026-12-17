"""Request-time tenant routing (Stage 0).

Active ONLY when ``Config.MULTI_TENANT`` is on. When off, every function here is
a no-op and the app runs exactly as a single-school install — the current
database is never touched.

When on, each request is resolved to its school from the host subdomain, and
``db.session`` is bound to that school's database engine for the request (via the
``_TenantRoutingSession.get_bind`` override in ``models``). One engine is cached
per school database.
"""
from __future__ import annotations

import threading

from flask import g, request, session, abort, current_app

from utils import tenancy

_engines = {}
_healed = set()          # URLs whose schema self-heal has actually SUCCEEDED
_lock = threading.Lock()


def _engine_for(url):
    from sqlalchemy import create_engine
    with _lock:
        eng = _engines.get(url)
        if eng is None:
            opts = (dict(current_app.config.get('SQLALCHEMY_ENGINE_OPTIONS', {}))
                    if url.startswith('postgresql') else {})
            eng = create_engine(url, **opts)
            _engines[url] = eng
        # Existing tenant DBs predate newer tables/columns (finance ledger,
        # students.graduate_status, …); self-heal them on first use so no request
        # 500s on a missing table/column. Idempotent. Crucially we only mark a URL
        # healed once the heal SUCCEEDS — so a transient failure (or a worker that
        # predated this code) retries on the next request instead of 500ing forever.
        if url not in _healed:
            try:
                from utils.finance_ledger import ensure_tables
                ensure_tables(bind=eng)
                # Seed the default permission-group templates into pre-existing
                # tenant DBs (they never run init_db). Idempotent per name.
                from sqlalchemy.orm import Session
                from utils.permission_seed import seed_permission_groups
                with Session(eng, future=True) as s:
                    seed_permission_groups(s)
                _healed.add(url)
            except Exception:
                current_app.logger.exception('Could not ensure tenant schema; will retry next request')
        return eng


def reset_engines():
    """Dispose + drop cached tenant engines (tests / config changes)."""
    with _lock:
        for eng in _engines.values():
            try:
                eng.dispose()
            except Exception:
                pass
        _engines.clear()
        _healed.clear()


def subdomain_from_host(host, base_domain=''):
    """The school slug from a request host, or None for the apex/marketing host.

    ``pioneer.posyhub.app`` -> ``pioneer`` (using base_domain). Also supports
    ``<slug>.localhost`` / ``<slug>.lvh.me`` for local dev.
    """
    if not host:
        return None
    host = host.split(':')[0].lower().rstrip('.')     # strip port + trailing dot
    base = (base_domain or '').lower()
    if base and host.endswith('.' + base):
        return host[:-(len(base) + 1)].split('.')[-1] or None
    for suffix in ('.localhost', '.lvh.me'):
        if host.endswith(suffix):
            return host[:-len(suffix)].split('.')[-1] or None
    return None


# Paths that only vulnerability scanners ask for (no page here ever lives under
# them). Answered with a bare 404 before any database work — they used to cost
# a full school lookup each (``GET /.git/HEAD`` showing as a slow query).
_PROBE_PREFIXES = ('/.git', '/.env', '/.svn', '/.hg', '/.aws', '/.ssh', '/.docker', '/.vscode', '/.idea',
                   '/.ds_store', '/wp-', '/wordpress', '/xmlrpc', '/cgi-bin', '/phpmyadmin', '/pma',
                   '/vendor/phpunit', '/actuator', '/boaform', '/owa/', '/autodiscover', '/server-status')
_PROBE_SUFFIXES = ('.php', '.asp', '.aspx', '.jsp', '.cgi', '.bak', '.sql', '.env', '.ini', '.yml', '.yaml')


def block_probes():
    """before_request (first): 404 scanner paths without touching a database."""
    p = (request.path or '').lower()
    if p.startswith('/.well-known'):
        return None
    if p.startswith(_PROBE_PREFIXES) or p.endswith(_PROBE_SUFFIXES):
        from flask import Response
        return Response('Not found', status=404, mimetype='text/plain')
    return None


def route_tenant():
    """before_request: resolve host -> tenant -> engine and bind it for this
    request. No-op when MULTI_TENANT is off."""
    if not current_app.config.get('MULTI_TENANT') or request.endpoint == 'static':
        return None
    g.tenant = None
    if (request.path or '').startswith('/app-updates/'):
        return None            # app updates are the same for every school
    cfg = current_app.config
    sub = subdomain_from_host(request.host, cfg.get('TENANT_BASE_DOMAIN', ''))
    if not sub:
        # Bare apex host: serve the configured owner school there (so the
        # pre-existing school keeps edusyncra.site), else it's the marketing site.
        sub = cfg.get('APEX_TENANT') or None
        if not sub:
            return None
    elif sub in cfg.get('RESERVED_SUBDOMAINS', set()):
        return None            # platform host (marketing / registration) — no school
    t = tenancy.get_tenant_cached(sub)
    if t is None or t.status != 'active' or not t.database_url:
        abort(404)             # unknown or not-yet-active school
    g.tenant = t
    g.tenant_engine = _engine_for(t.database_url)
    # Bind the session cookie to this tenant: a cookie minted for another school
    # is not honoured here (defence-in-depth beyond the browser's host scoping).
    if session.get('logged_in') and session.get('t') and session.get('t') != sub:
        session.clear()
    return None


def current_tenant():
    """The Tenant for this request, or None (apex host / single-school mode)."""
    return getattr(g, 'tenant', None)


# Endpoints still reachable while a school is locked out for non-payment: the
# billing pages themselves, logout, static assets, and the support-impersonation
# token exchange (so a platform operator can open a read-only support session on a
# school precisely when it is behind on payment).
_BILLING_ALLOWED = {'billing.index', 'billing.start_payment', 'billing.autorenew_toggle',
                    'billing.callback', 'billing.webhook', 'auth.logout', 'auth.login',
                    'static', 'impersonation.establish', 'impersonation.stop'}


def enforce_billing():
    """before_request: if this school's trial/subscription has lapsed, lock it to
    the billing page until it pays. The owner school is exempt. No-op in
    single-school mode or on the marketing host."""
    if not current_app.config.get('MULTI_TENANT'):
        return None
    t = current_tenant()
    if t is None:
        return None
    # A read-only support (impersonation) session may view a school even while it
    # is locked out for non-payment — that is often exactly when support is needed.
    # The session is read-only, so nothing can be changed during the lockout.
    if session.get('impersonator'):
        return None
    from utils import billing
    if not billing.is_locked_out(t):
        return None
    ep = request.endpoint or ''
    if ep in _BILLING_ALLOWED:
        return None
    from flask import redirect, url_for
    if request.headers.get('X-Requested-With') == 'fetch' or request.is_json:
        abort(402)                 # Payment Required
    return redirect(url_for('billing.index'))


def bind_session_to_current_tenant():
    """Stamp the resolved tenant into the session at login, so the cookie is
    only valid on that school's subdomain. No-op in single-school mode."""
    t = current_tenant()
    if t is not None:
        session['t'] = t.subdomain


def tenant_upload_folder(app=None, tenant=None):
    """Per-school upload directory (``<UPLOAD_FOLDER>/<subdomain>``) when a tenant
    is in scope, else the base folder.

    NB: this app currently processes uploads in memory (OCR / imports read the
    file and discard it; photos are stored inline) — nothing persistent is
    written here — so cross-tenant file isolation is already satisfied. This
    helper exists so any *future* persistent upload is namespaced per school by
    construction. Use it instead of reading ``UPLOAD_FOLDER`` directly."""
    import os
    from flask import current_app
    app = app or current_app
    base = app.config.get('UPLOAD_FOLDER')
    t = tenant if tenant is not None else current_tenant()
    if t is not None and base:
        path = os.path.join(base, t.subdomain)
        os.makedirs(path, exist_ok=True)
        return path
    return base
