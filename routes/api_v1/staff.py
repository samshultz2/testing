"""Staff app: sign-in and the request identity — ``/api/v1/staff``.

A staff token stands in for the website's signed-in session, nothing more:

* Sign-in follows the website exactly — the same username/e-mail and password,
  the same lockouts, the same two-step code when it is turned on, and the same
  "deactivated" rule.
* On every request the token is turned into the same session the website
  builds at login (held in memory only, never sent back as a cookie), so every
  permission helper — module grants, view-only, branch and section scope, form
  teacher rules — answers exactly as it does on the website.
* ``gate(endpoint)`` runs the website's own before-request gates (module,
  sub-section, view-only, plan) as if the request were for that website page.
  Each app endpoint names the website page it mirrors.
* A password change anywhere, "sign out everywhere", or deactivation ends the
  token (it is bound to the password and the account's token version).
"""
import hashlib
import secrets
from datetime import timedelta
from functools import wraps

from flask import current_app, g, jsonify, request
from flask.sessions import SessionMixin
from werkzeug.exceptions import HTTPException

from routes.api_v1 import api_error, api_v1_bp, body, hash_token, _bearer, _TOUCH_EVERY

IDLE_DAYS = 90              # a staff phone unused this long must sign in again (students: no limit)

STAFF_PREFIX = 'ess_'
MFA_MAX_AGE = 600            # seconds to enter the two-step code


class _ApiSession(dict, SessionMixin):
    """The website session for one app request. Never saved as a cookie."""
    accessed = False
    new = False

    @property
    def modified(self):
        return False

    @modified.setter
    def modified(self, value):
        pass


def staff_mark(user):
    """Changes when the password changes or the account is signed out everywhere."""
    raw = 'staff|%s|%s' % (user.password_hash or '', user.token_version or 0)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]


def issue_staff_token(user, device='', platform='', app_version=''):
    from models import db, ApiToken
    raw = STAFF_PREFIX + secrets.token_urlsafe(32)
    db.session.add(ApiToken(kind='staff', user_id=user.id, token_hash=hash_token(raw),
                            pw_mark=staff_mark(user), device=(device or '')[:120],
                            platform=(platform or '')[:20], app_version=(app_version or '')[:20]))
    db.session.commit()
    return raw


def resolve_staff_token(raw):
    from models import db, ApiToken
    from utils import timeutil
    if not raw or not raw.startswith(STAFF_PREFIX) or len(raw) > 200:
        return None
    tok = ApiToken.query.filter_by(token_hash=hash_token(raw), kind='staff').first()
    if tok is None or tok.revoked_at is not None or tok.user_id is None:
        return None
    now = timeutil.now()
    if tok.last_used_at and now - tok.last_used_at > timedelta(days=IDLE_DAYS):
        return None
    user = tok.user
    if user is None or not user.is_active or tok.pw_mark != staff_mark(user):
        return None
    if not tok.last_used_at or now - tok.last_used_at > _TOUCH_EVERY:
        tok.last_used_at = now
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
    return tok


def _become(user):
    """Give this request the session the website builds at login."""
    from flask.globals import request_ctx
    from utils.branch_scope import set_session_scope
    from utils.org_scope import set_session_org
    from utils.tenant_runtime import current_tenant
    s = _ApiSession()
    request_ctx._session = s     # Flask 3.1 keeps it here; replaced for this request only
    s['logged_in'] = True
    s['user_id'] = user.id
    s['user'] = user.full_name or user.username
    s['username'] = user.username
    s['role'] = user.role
    s['tv'] = user.token_version
    t = current_tenant()
    if t is not None:
        s['t'] = t.subdomain
    set_session_scope(user)
    set_session_org(user)
    s['must_change_password'] = bool(user.must_change_password)
    _view_branch(s)
    g.pop('_effective_perms', None)


def _view_branch(s):
    """Central staff pick the branch they view in the app; it comes on each
    request as ``X-View-Branch`` (the website keeps it in the session). Anyone
    else, or a branch that isn't active, is ignored."""
    raw = (request.headers.get('X-View-Branch') or '').strip()
    if not raw.isdigit():
        return
    from utils.branch_scope import is_central, VIEW_KEY
    from models import Branch, db
    if not is_central():
        return
    b = db.session.get(Branch, int(raw))
    if b is not None and b.is_active:
        s[VIEW_KEY] = b.id


def staff_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        tok = resolve_staff_token(_bearer())
        if tok is None:
            return api_error('Please sign in again.', 401, 'auth')
        g.api_token = tok
        g.api_user = tok.user
        _become(tok.user)
        if tok.user.must_change_password and not getattr(f, '_pw_ok', False):
            return api_error('Please set a new password to continue.', 403, 'change_password')
        return f(*args, **kwargs)
    return wrapper


def password_change_ok(f):
    f._pw_ok = True
    return f


class _Rule:
    def __init__(self, endpoint):
        self.endpoint = endpoint


def _denied(view_only=False):
    if view_only:
        return api_error('You can only view this part of the school system.', 403, 'view_only')
    return api_error("You don't have access to this part of the school system.", 403, 'forbidden')


def gate(endpoint, write=None):
    """Run the website's access gates as if this were a request for the
    website page ``endpoint``. Returns None when allowed, else a JSON 403.
    ``write`` forces the method the gates see (default: this request's)."""
    from utils import access_control as ac
    from utils.entitlements import enforce_entitlements
    saved_rule, saved_method = request.url_rule, request.method
    try:
        request.url_rule = _Rule(endpoint)
        if write is not None:
            request.environ['REQUEST_METHOD'] = 'POST' if write else 'GET'
        for hook in (ac.enforce_module_access, ac.enforce_read_only, ac.enforce_write_level,
                     ac.enforce_subsection_access, enforce_entitlements):
            try:
                rv = hook()
            except HTTPException:
                return _denied()
            if rv is not None:
                return _denied(view_only=hook in (ac.enforce_read_only, ac.enforce_write_level))
        return None
    finally:
        request.url_rule = saved_rule
        request.environ['REQUEST_METHOD'] = saved_method


def allowed(endpoint, write=False):
    """True when the website would let this user open ``endpoint``."""
    return gate(endpoint, write=write) is None


def run_view(endpoint, write=None, **view_args):
    """Answer with the website's own JSON view for ``endpoint`` after its gates.
    The website pages answer in JSON for its own app shell; a page that would
    send a browser elsewhere (no access, nothing selected) becomes a 403."""
    denied = gate(endpoint, write=write)
    if denied is not None:
        return denied
    request.environ['HTTP_X_REQUESTED_WITH'] = 'fetch'      # the website's JSON mode
    try:
        rv = current_app.make_response(current_app.view_functions[endpoint](**view_args))
    except HTTPException as e:
        if e.code in (401, 403):
            return _denied()
        return api_error(e.description or 'Not found', e.code or 400)
    if 300 <= rv.status_code < 400:
        return _denied()
    if rv.mimetype != 'application/json':
        return api_error('This page is not available in the app yet.', 404, 'html')
    return rv


# App path -> (website endpoint, write?, the endpoint's id argument). Only these
# website pages are reachable from the app, each after its own website checks.
# ``<id>`` stands for a number in the path. write None = GET reads, POST writes.
PROXY = {
    # attendance (form teachers and admins)
    'attendance/context': ('attendance.api_context', False),
    'attendance/roster': ('attendance.api_roster', False),
    'attendance/mark': ('attendance.api_mark', True),
    # scores
    'scores': ('subjects.scores_entry', False),
    'scores/save': ('subjects.save_scores', True),
    # timetable
    'timetable/mine': ('timetable.my_timetable', False),
    'timetable': ('timetable.index', False),
    # students
    'students': ('main.api_students', False),
    'students/<id>': ('main.api_student_view', False, 'student_id'),
    # admin overview
    'stats': ('main.api_dashboard_stats', False),
    'finance': ('finance.dashboard', False),
    # fees
    'fees/search': ('finance.search_students', False),
    'fees/payments': ('finance.payments_list', False),
    'fees/record': ('finance.record_payment', None),       # GET: the bill; POST: record
    'fees/statement/<id>': ('finance.statement', False, 'student_id'),
    # notices and messages
    'notices': ('comms.announcements', False),
    'notices/add': ('comms.add_announcement', True),
    'messages': ('comms.messages_list', False),
    'messages/compose': ('comms.compose', None),
    'messages/students': ('comms.students_search', False),
    'messages/<id>': ('comms.message_detail', False, 'message_id'),
    'messages/<id>/send': ('comms.send_gateway', True, 'message_id'),
    'messages/<id>/recipient/<id>/sent': ('comms.mark_sent', True, ('message_id', 'rid')),
    # my account
    'me/clock': ('hr.clock', True),
}


@api_v1_bp.route('/staff/w/<path:name>', methods=['GET', 'POST'])
@staff_required
def staff_proxy(name):
    parts = name.strip('/').split('/')
    ids = [int(p) for p in parts if p.isdigit()]
    key = '/'.join('<id>' if p.isdigit() else p for p in parts)
    entry = PROXY.get(key)
    names = entry[2] if entry is not None and len(entry) > 2 else ()
    names = names if isinstance(names, tuple) else (names,)
    if entry is None or len(ids) != len(names) or entry[0] not in current_app.view_functions:
        return api_error('Not found', 404, 'not_found')
    endpoint, write = entry[0], entry[1]
    kwargs = dict(zip(names, ids))
    if write and request.method != 'POST':
        return api_error('Use POST.', 405, 'method')
    if write is False and request.method != 'GET':
        return api_error('Use GET.', 405, 'method')
    return run_view(endpoint, **kwargs)


# Website areas the app may open through /staff/site/<website path>. Each request
# then goes through the same gates and view as on the website, so a person sees
# exactly what their account allows there. Sign-in, account security, switching
# into another user and platform pages are never reachable from the app.
SITE_BLUEPRINTS = set(__import__('utils.access_control', fromlist=['BLUEPRINT_MODULE']).BLUEPRINT_MODULE) | {
    'users', 'staff_onboarding', 'alumni', 'scratchcards', 'support', 'study_groups'}
SITE_BLOCKED = {'main.set_view_branch', 'main.set_theme', 'main.api_push_subscribe',
                'main.api_push_unsubscribe', 'users.impersonate'}
# Printable website pages (plain HTML meant for the printer): sent as they are,
# for the app to print or save as PDF.
# Blueprints whose own before-request hooks (set-up only, no access checks)
# run for app requests too.
SITE_BP_HOOKS = {'generator'}
PRINT_PAGES = {'scratchcards.print_cards', 'exam_timetable.print_view', 'hr.print_payslip', 'finance.receipt',
               'sales.receipt', 'sales.product_labels'}
FILE_TYPES = ('application/pdf', 'text/csv', 'text/calendar', 'application/zip', 'image/',
              'application/vnd.openxmlformats', 'application/vnd.ms-excel')


def _after_post(rv):
    """A website form post that redirected: the flash messages it left say how
    it went; the redirect says where the website would go next."""
    from urllib.parse import urlsplit
    from flask import session
    flashes = session.pop('_flashes', None) or []
    bad = [m for c, m in flashes if c in ('danger', 'error', 'warning')]
    good = [m for c, m in flashes if c not in ('danger', 'error', 'warning')]
    loc = urlsplit(rv.headers.get('Location') or '')
    nxt = (loc.path + ('?' + loc.query if loc.query else '')) if loc.path else ''
    if bad and not good:
        return jsonify(ok=False, error=' '.join(bad), redirect=nxt), 400
    return jsonify(ok=True, message=' '.join(good) or 'Saved.', notes=bad, redirect=nxt)


# Website pages that are server-rendered forms with no JSON mode of their own
# (score imports). Through the app their template data is sent as JSON instead:
# the picker on the first visit, the review grid after an upload or paste, and
# the flashed error when the form comes back with one.
TEMPLATE_PAGES = {'subjects.import_scores', 'subjects.scoresheet_scan', 'subjects.scoresheet_paste',
                  'subjects.broadsheet_import', 'subjects.subject_sheet_import'}
_TEMPLATE_KEYS = ('terms', 'term_id', 'assignments', 'assignment_id', 'class_subjects', 'class_subject_id',
                  'assignment', 'class_subject', 'columns', 'rows', 'students', 'headers', 'name_col', 'col_map',
                  'matched_ids', 'subject_components', 'components', 'cell_flags', 'review_count',
                  'ai_prompt', 'vision_on', 'pasted')


def _tpl_json(v, depth=0):
    """Template values (models, tuples, dicts, dates) as plain JSON."""
    from models import Term, ClassArmAssignment, ClassSubject, Student, AssessmentType
    if isinstance(v, Term):
        return {'id': v.id, 'name': v.full_name}
    if isinstance(v, ClassArmAssignment):
        return {'id': v.id, 'name': v.display_name}
    if isinstance(v, ClassSubject):
        return {'id': v.id, 'name': v.subject.name if v.subject else '', 'subject_id': v.subject_id}
    if isinstance(v, Student):
        return {'id': v.id, 'name': v.full_name, 'student_id': v.student_id}
    if isinstance(v, AssessmentType):
        return {'id': v.id, 'name': v.short_name or v.name}
    if isinstance(v, dict):
        return {str(k): _tpl_json(x, depth) for k, x in v.items() if not callable(x)}
    if isinstance(v, (list, tuple, set)):
        return [_tpl_json(x, depth) for x in v]
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return v if v == v and v not in (float('inf'), float('-inf')) else None
    import datetime as _dt
    from decimal import Decimal
    if isinstance(v, (_dt.date, _dt.datetime, _dt.time)):
        return v.isoformat()
    if isinstance(v, Decimal):
        return float(v)
    if hasattr(v, '__table__'):
        return _model_json(v, depth)
    if hasattr(v, 'as_dict') and hasattr(v, 'bands'):          # a school exam's grading scheme
        return {**_tpl_json(v.as_dict(), depth), 'grades': list(v.grades)}
    if hasattr(v, 'items') and hasattr(v, 'keys'):             # Row mappings, LiveMeta…
        try:
            return {str(k): _tpl_json(v[k], depth) for k in v.keys()}
        except Exception:
            return None
    if hasattr(v, '_asdict'):                                   # SQLAlchemy rows
        # an unlabelled column (func.count(...)) has no name: keep such a row
        # as a plain list so no value is lost
        if len(v._fields) != len(tuple(v)) or len(set(v._fields)) != len(v._fields):
            return [_tpl_json(x, depth) for x in tuple(v)]
        return _tpl_json(v._asdict(), depth)
    if hasattr(v, 'items') and hasattr(v, 'pages') and hasattr(v, 'total'):   # pagination
        return {'items': _tpl_json(list(v.items), depth), 'page': v.page, 'pages': v.pages, 'total': v.total}
    if callable(v):
        return None
    return str(v)


# Column names never sent to the app, whatever the page.
_SECRET_COL = __import__('re').compile(r'pass|secret|token|hash|otp|api_?key|private|salt|credential', __import__('re').I)


def _model_json(v, depth=0):
    """A database row as {column: value} (secrets left out), plus a display
    name. Related rows are not followed beyond one level."""
    out = {}
    for c in v.__table__.columns:
        if _SECRET_COL.search(c.key):
            continue
        try:
            out[c.key] = _tpl_json(getattr(v, c.key), depth + 1) if depth < 1 else _scalar(getattr(v, c.key))
            if c.key == 'answer_text' and isinstance(out[c.key], str):
                from utils.mathtext import drop_ai_note
                out[c.key] = drop_ai_note(out[c.key])      # the old AI note is not shown
        except Exception:
            continue
    for attr in ('full_name', 'display_name', 'name', 'title'):
        try:
            val = getattr(v, attr, None)
        except Exception:
            val = None
        if isinstance(val, str):
            out.setdefault('name', val)
            out.setdefault(attr, val)
            break
    # The names of single related rows (subject, class, term…), e.g. subject_name.
    if depth < 1:
        try:
            rels = [r for r in v.__mapper__.relationships if not r.uselist]
        except Exception:
            rels = []
        for r in rels:
            if r.key + '_name' in out or _SECRET_COL.search(r.key):
                continue
            try:
                obj = getattr(v, r.key)
            except Exception:
                continue
            label = None
            for attr in ('full_name', 'display_name', 'name', 'title'):
                val = getattr(obj, attr, None) if obj is not None else None
                if isinstance(val, str):
                    label = val
                    break
            if label is not None:
                out[r.key + '_name'] = label
    return out


def _scalar(x):
    return _tpl_json(x, 9) if (x is None or isinstance(x, (bool, int, float, str))) or not hasattr(x, '__table__') else None


# More website pages whose template data the app reads as JSON (every value
# the view passed to its template; secrets in database rows are left out).
TEMPLATE_DATA = {
    # external exams (WAEC / NECO / JAMB)
    'results.waec_list', 'results.neco_list', 'results.waec_subject', 'results.neco_subject',
    'results.view_waec_student', 'results.view_neco_student', 'results.add_waec', 'results.add_neco',
    'results.edit_waec', 'results.edit_neco', 'results.jamb_list', 'results.jamb_subject',
    'results.view_jamb_student', 'results.add_jamb', 'results.edit_jamb',
    # exam timetable designer
    'exam_timetable.index', 'exam_timetable.edit', 'exam_timetable.paste',
    # exam hall allocator
    'exam_halls.index', 'exam_halls.allocate', 'exam_halls.view_plan',
    # CBT pages without a JSON mode of their own
    'cbt.exam_detail', 'cbt.edit_question', 'cbt.monitor', 'cbt.attempt_review', 'cbt.student_activity',
    'cbt.student_activity_detail', 'cbt.student_study_topics', 'cbt.passwords', 'cbt.bank', 'cbt.import_from_bank',
    'cbt.bank_import', 'cbt.syllabus', 'cbt.fill_from_jamb_bank',
    # results analytics (WAEC / NECO / JAMB, mocks, predictions)
    'results.analytics_hub', 'results.analytics_insights', 'results.analytics_by_class',
    'results.analytics_trends', 'results.at_risk_watchlist', 'results.aspiration_hub',
    'results.readiness_funnel', 'results.waec_broadsheet', 'results.waec_analytics',
    'results.neco_broadsheet', 'results.neco_analytics',
    'results.predictions_dashboard', 'results.focus_areas', 'results.student_predictions',
    'results.student_action_plan', 'results.waec_model_config',
    # timetable generator (each request names its level with gen_level)
    'generator.index', 'generator.setup_guide', 'generator.level_dashboard', 'generator.generate_page',
    'generator.results_list', 'generator.view_results', 'generator.edit_timetable', 'generator.reports_index',
    'generator.period_count_report', 'generator.teacher_assignment_summary_report',
    'generator.teacher_workload_report', 'generator.clash_report', 'generator.unassigned_report',
    'generator.teacher_timetable', 'generator.master_timetable', 'generator.teacher_assignments',
    'generator.rules_config', 'generator.generator_settings', 'generator.clash_rules_list',
    'generator.rooms_list', 'generator.streams_list', 'generator.edit_stream', 'generator.classes_config',
    'generator.edit_class_config', 'generator.subject_rules', 'generator.subjects_config',
    'generator.class_subjects_list', 'generator.class_subjects_config', 'generator.class_stream_subjects',
    'generator.teachers_list', 'generator.edit_teacher',
    # their add forms: a failed save comes back as the form with the error
    'generator.add_teacher', 'generator.add_gen_subject', 'generator.edit_gen_subject', 'generator.add_class_config',
    'generator.add_stream', 'generator.add_room', 'generator.add_clash_rule', 'generator.add_combined_rule',
    'generator.add_coschedule_rule', 'generator.add_day_separation_rule', 'generator.add_period_placement_rule',
    # Mock JAMB / Mock WAEC (staff side)
    'mock_jamb.index', 'mock_jamb.view_exam', 'mock_jamb.subject_analysis', 'mock_jamb.student_progress',
    'mock_jamb.analytics', 'mock_jamb.deep', 'mock_jamb.trends', 'mock_jamb.items', 'mock_jamb.mastery',
    'mock_jamb.student_mastery_view', 'mock_jamb.validation',
    # smaller pages: study groups, support tickets, the timetable designer,
    # certificate verification, duplicate students, moving class records and
    # the remaining settings pages
    'study_groups.index', 'study_groups.view_set', 'support.index', 'support.thread', 'timetable.designer',
    'results.waec_cert_verify', 'main.duplicate_merge', 'main.move_class_records', 'settings.exam_subjects',
    'settings.performance', 'settings.admissions_data', 'settings.waec_numbers',
    # the Mock JAMB question bank and its tools
    'mock_jamb.bank', 'mock_jamb.bank_syllabus', 'mock_jamb.bank_uncoded', 'mock_jamb.bank_analytics',
    'mock_jamb.bank_needs_images', 'mock_jamb.bank_reports', 'mock_jamb.bank_edit_question',
    'mock_jamb.novels_library', 'mock_jamb.novel_manage', 'mock_jamb.novel_chapter_edit', 'mock_jamb.admission_targets', 'mock_jamb.novel_reading_class',
    'mock_jamb.novel_chapter_new', 'mock_jamb.novel_questions_add',
    'mock_waec.index', 'mock_waec.view_exam', 'mock_waec.broadsheet', 'mock_waec.analytics',
    'mock_waec.subject_analysis', 'mock_waec.deep', 'mock_waec.trends', 'mock_waec.validation',
    'mock_waec.student_progress',
    # PDF print options (the website's preview page: paper, layout, names, switches)
    'mock_waec.broadsheet_print', 'mock_waec.broadsheet_blank', 'mock_waec.result_slips_all', 'mock_waec.result_slip',
    'mock_jamb.result_slips_all', 'mock_jamb.result_slip',
    # Grade breakdown by subject and branch, and the branch summary sheets imported into it
    'results.subject_branch_breakdown', 'results.grade_distribution_import', 'results.grade_distribution_manage',
    'results.grade_distribution_edit',
    # JSS3 (BECE) and Basic 6 (Common Entrance) exams, and the exam-levels hub
    'jss3_exams.dashboard', 'jss3_exams.analytics', 'jss3_exams.compare', 'jss3_exams.subject', 'jss3_exams.grid_entry', 'jss3_exams.import_results', 'jss3_exams.quick_entry', 'jss3_exams.student', 'jss3_exams.broadsheet', 'jss3_exams.settings',
    'basic6_exams.dashboard', 'basic6_exams.analytics', 'basic6_exams.compare', 'basic6_exams.subject', 'basic6_exams.grid_entry', 'basic6_exams.import_results', 'basic6_exams.quick_entry', 'basic6_exams.student', 'basic6_exams.broadsheet', 'basic6_exams.settings',
    'exam_levels.index',
    # WAEC / NECO / JAMB entry tools: quick entry, paste, photo scan, file import
    'results.waec_quick_entry', 'results.neco_quick_entry', 'results.paste_waec', 'results.paste_neco',
    'results.scan_waec', 'results.scan_neco', 'results.paste_jamb', 'results.scan_jamb',
    'results.import_results',
    # WAEC result certificate generator, its templates and bulk ZIP
    'results.waec_cert_generator', 'results.waec_cert_templates', 'results.waec_cert_bulk',
    # HR loans and finance pages without a JSON mode of their own
    'hr.loan_new', 'hr.deduction_amounts',
    'finance.billing_tools', 'finance.installments', 'finance.search',
    # Smaller pages: Mock JAMB study area admin, batch result scans, background
    # tasks, branch overview, dashboard widgets, error log, share the app,
    # per-term assessment settings, timetable generator teacher import
    'mock_jamb.study_admin', 'mock_jamb.study_variants_admin', 'mock_jamb.study_variants_approve', 'mock_jamb.study_variant_edit', 'mock_jamb.study_versions', 'mock_jamb.study_work_view', 'mock_jamb.study_notes_admin', 'mock_jamb.study_note_edit',
    'results.scan_batch', 'results.tasks', 'main.branch_overview', 'main.dashboard_customize', 'main.error_log',
    'main.share_app', 'settings.term_assessments', 'settings.term_assessment_edit', 'generator.import_teachers',
}
# Names skipped on most pages that one page needs after all.
_KEEP_KEYS = {'mock_jamb.novel_chapter_edit': ('ch',), 'mock_jamb.novel_chapter_new': ('ch',),
              'settings.exam_subjects': ('config',)}
_SKIP_KEYS = {'request', 'session', 'g', 'config', 'url_for', 'get_flashed_messages', 'csp_nonce',
              'current_user', 'self', 'ch', 'burl', 'board',
              'math_editor'}   # the website's maths-toolbar settings (~40 KB); the app has its own editor


def _page_keys(ctx):
    """The values a view passed to its template (not those every page gets
    from the context processors)."""
    shared = set()
    try:
        probe = {}
        current_app.update_template_context(probe)
        shared = set(probe)
    except Exception:
        pass
    return [k for k in ctx if k not in shared and k not in _SKIP_KEYS and not k.startswith('_')
            and not callable(ctx[k]) and not type(ctx[k]).__name__ == 'module']


def _cbt_question_html(out):
    """CBT questions as the website shows them (bold, underline, tables and
    pictures rendered, maths left for MathJax), so the app draws the same."""
    from utils.latex_wrap import cbt_html
    for q in out.get('questions') or []:
        if isinstance(q, dict):
            q['html'] = str(cbt_html(q.get('question_text') or ''))
            for L in 'abcd':
                q['option_%s_html' % L] = str(cbt_html(q.get('option_' + L) or ''))


# Pages whose JSON also gets display HTML for the app's maths view.
def _no_server_paths(out):
    """The bundled syllabus files are picked by name; where they sit on the
    server is not the app's business."""
    for b in (out.get('bundled') or {}).values():
        if isinstance(b, dict):
            b.pop('path', None)


def _support_contact_only(out):
    """The support page needs the platform's contact details, nothing else
    from the platform settings."""
    sup = out.get('support') or {}
    out['support'] = {'support_email': sup.get('support_email') or '', 'support_phone': sup.get('support_phone') or ''}


def _study_work_counts(out):
    """Each piece of study work with its class size and how many finished
    (the page keys those by tuple, which JSON can't carry), and the pages it
    opens."""
    sizes, done = out.get('sizes') or {}, out.get('done') or {}
    for w in out.get('works') or []:
        if isinstance(w, dict):
            w['class_size'] = sizes.get('(%s, %s)' % (w.get('class_id'), w.get('arm_id')), 0)
            w['finished'] = done.get(str(w.get('id')), 0)
    out.pop('sizes', None)
    out.pop('done', None)


_HTML_ADDERS = {'cbt.exam_detail': _cbt_question_html, 'cbt.attempt_review': _cbt_question_html,
                'mock_jamb.bank_syllabus': _no_server_paths, 'support.index': _support_contact_only,
                'mock_jamb.study_admin': _study_work_counts}


def _data_only_install():
    """Once per process: let a page run with its template chosen and its data
    handed over (the same signals fire) but no HTML built, while
    ``g._staff_data_only`` is set. Every other request renders as before."""
    import flask.templating as ft
    if getattr(ft._render, '_staff_data_only', False):
        return
    full = ft._render

    def _render(app, template, context):
        from flask import g as _g, has_app_context
        if not (has_app_context() and _g.get('_staff_data_only')):
            return full(app, template, context)
        app.update_template_context(context)
        ft.before_render_template.send(app, _async_wrapper=app.ensure_sync, template=template, context=context)
        ft.template_rendered.send(app, _async_wrapper=app.ensure_sync, template=template, context=context)
        return ''
    _render._staff_data_only = True
    ft._render = _render


def _template_page(endpoint, view_args):
    """Run a template-only page and answer with its data as JSON."""
    from flask import session, template_rendered, message_flashed
    seen = []
    flashed = []
    me = request._get_current_object()

    def grab(sender, template, context, **extra):
        # Signals fire for every request in the app; keep only this one's.
        if request._get_current_object() is me:
            seen.append((template.name, context))

    def note(sender, message, category, **extra):
        # A page that shows its own flashes while rendering empties the
        # session list, so keep a copy of each one as it is made.
        if request._get_current_object() is me:
            flashed.append((category, message))
    app_obj = current_app._get_current_object()
    template_rendered.connect(grab, app_obj)
    message_flashed.connect(note, app_obj)
    view = current_app.view_functions[endpoint]
    try:
        if request.method == 'GET':
            # Only the page's data is sent, so don't build its HTML (a fifth of
            # the time); if the page fails that way, it runs again in full.
            _data_only_install()
            g._staff_data_only = True
            try:
                rv = current_app.make_response(view(**view_args))
            except Exception:
                from models import db
                db.session.rollback()
                g._staff_data_only = False
                seen.clear(); flashed.clear()
                rv = current_app.make_response(view(**view_args))
            finally:
                g._staff_data_only = False
        else:
            rv = current_app.make_response(view(**view_args))
    finally:
        template_rendered.disconnect(grab, app_obj)
        message_flashed.disconnect(note, app_obj)
    if 300 <= rv.status_code < 400:
        return _after_post(rv) if request.method == 'POST' else _denied()
    if not seen:
        return rv if rv.mimetype == 'application/json' else api_error('Not available.', 404, 'html')
    name, ctx = seen[0]
    flashes = session.pop('_flashes', None) or []
    bad = list(dict.fromkeys(m for c, m in [*flashed, *flashes] if c in ('danger', 'error', 'warning')))
    if endpoint in TEMPLATE_PAGES:
        out = {k: _tpl_json(ctx[k]) for k in _TEMPLATE_KEYS if k in ctx}
    else:
        out = {k: _tpl_json(ctx[k]) for k in _page_keys(ctx)}
        for k in _KEEP_KEYS.get(endpoint, ()):
            if k in ctx:
                out[k] = _tpl_json(ctx[k])
        out['template'] = name
        # The bank sends its page of questions as `standalone`; its pager need
        # not carry the same questions a second time.
        if endpoint == 'mock_jamb.bank' and isinstance(out.get('pagination'), dict):
            out['pagination'].pop('items', None)
        from utils.spa import current_section_perms
        out.setdefault('perms', current_section_perms())
    if endpoint in TEMPLATE_PAGES and 'columns' in ctx:
        out['columns'] = [{'id': at.id, 'name': at.short_name or at.name, 'max': mx} for at, mx in ctx['columns']]
    if endpoint in _HTML_ADDERS:
        _HTML_ADDERS[endpoint](out)
    out['stage'] = 'review' if name.endswith('_review.html') else 'form'
    out['notes'] = bad
    # A form page that comes back after a post: for the score imports that
    # means it failed; elsewhere (previews) only an error message says so.
    if request.method == 'POST' and out['stage'] == 'form' and (endpoint in TEMPLATE_PAGES or bad):
        return jsonify(ok=False, error=' '.join(bad) or 'That did not work. Check and try again.', **out), 400
    return jsonify(ok=True, **out)


@api_v1_bp.route('/staff/site/<path:path>', methods=['GET', 'POST'])
@staff_required
def staff_site(path):
    """Any staff page of the website, in its JSON form (files pass through as
    downloads), after the website's own permission checks for that page."""
    from werkzeug.exceptions import MethodNotAllowed, NotFound
    adapter = current_app.url_map.bind('localhost')
    try:
        endpoint, view_args = adapter.match('/' + path.strip('/'), method=request.method)
    except MethodNotAllowed:
        return api_error('That action is not available here.', 405, 'method')
    except NotFound:
        return api_error('Not found', 404, 'not_found')
    except HTTPException:                       # e.g. a trailing-slash redirect
        try:
            endpoint, view_args = adapter.match('/' + path.strip('/') + '/', method=request.method)
        except HTTPException:
            return api_error('Not found', 404, 'not_found')
    if endpoint.split('.')[0] not in SITE_BLUEPRINTS or endpoint in SITE_BLOCKED:
        return api_error('Not found', 404, 'not_found')
    denied = gate(endpoint)
    if denied is not None:
        return denied
    request.environ['HTTP_X_REQUESTED_WITH'] = 'fetch'
    from flask import g
    g.site_endpoint = endpoint                  # the page's own permissions block
    # Run the page as its own blueprint would: the blueprint's template helpers
    # (context processors) apply, and its set-up hooks run first.
    saved_rule = request.url_rule
    request.url_rule = _Rule(endpoint)
    try:
        bp = endpoint.split('.')[0]
        if bp in SITE_BP_HOOKS:
            for hook in current_app.before_request_funcs.get(bp, ()):
                hook()
        if endpoint in TEMPLATE_PAGES or endpoint in TEMPLATE_DATA:
            return _template_page(endpoint, view_args)
        rv = current_app.make_response(current_app.view_functions[endpoint](**view_args))
    except HTTPException as e:
        if e.code in (401, 403):
            return _denied()
        return api_error(e.description or 'Not found', e.code or 400)
    finally:
        request.url_rule = saved_rule
    if 300 <= rv.status_code < 400:
        if request.method != 'POST':
            return _denied()
        return _after_post(rv)
    if rv.mimetype == 'application/json' or rv.mimetype.startswith(FILE_TYPES) \
            or 'attachment' in (rv.headers.get('Content-Disposition') or ''):
        return rv
    if endpoint in PRINT_PAGES and rv.mimetype == 'text/html':
        return rv
    return api_error('This page is not available in the app yet.', 404, 'html')


# Live preview for the app's print-options screen: the PDF the app would
# download, built by the same page and checks as /staff/site/<path>, sent back
# one page at a time as a picture (phones can't show a PDF inside a screen).
# The last few PDFs are kept for a short while so paging through one doesn't
# build it again. Options travel in the query string as they do for the file;
# the preview's own settings are _pv_* so no page ever sees them.
_PREVIEW_CACHE = {}
_PREVIEW_KEEP, _PREVIEW_TTL = 6, 180


def _preview_pdf(path):
    import time
    keep = [(k, v) for k, v in request.args.items(multi=True) if not k.startswith('_pv_')]
    key = (getattr(g, 'api_user', None) and g.api_user.id, path, tuple(keep))
    now = time.time()
    hit = _PREVIEW_CACHE.get(key)
    if hit and now - hit[0] < _PREVIEW_TTL:
        return hit[1], None
    rv = staff_site(path)
    if isinstance(rv, tuple):
        rv = current_app.make_response(rv)
    if rv.status_code != 200 or rv.mimetype != 'application/pdf':
        return None, rv
    rv.direct_passthrough = False
    data = rv.get_data()
    for k in [k for k, v in _PREVIEW_CACHE.items() if now - v[0] >= _PREVIEW_TTL]:
        _PREVIEW_CACHE.pop(k, None)
    while len(_PREVIEW_CACHE) >= _PREVIEW_KEEP:
        _PREVIEW_CACHE.pop(min(_PREVIEW_CACHE, key=lambda k: _PREVIEW_CACHE[k][0]))
    _PREVIEW_CACHE[key] = (now, data)
    return data, None


@api_v1_bp.route('/staff/site-preview/<path:path>')
@staff_required
def staff_site_preview(path):
    """?_pv_info=1 → {pages}; otherwise page ?_pv_page (from 1) as a PNG
    about ?_pv_w pixels wide."""
    import fitz
    from flask import Response
    data, err = _preview_pdf(path)
    if data is None:
        if err is not None and err.status_code >= 400 and err.mimetype == 'application/json':
            return err                          # e.g. not allowed, or too many PDFs at once
        return api_error('No preview for this file.', 404, 'preview')
    with fitz.open(stream=data, filetype='pdf') as doc:
        n = doc.page_count
        if request.args.get('_pv_info'):
            r0 = doc[0].rect
            return jsonify(ok=True, pages=n, width=r0.width, height=r0.height)
        i = min(max(request.args.get('_pv_page', 1, type=int), 1), n) - 1
        w = min(max(request.args.get('_pv_w', 900, type=int), 200), 1600)
        page = doc[i]
        zoom = w / page.rect.width
        png = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).tobytes('png')
    return Response(png, mimetype='image/png', headers={'Cache-Control': 'private, max-age=120', 'X-Pages': str(n)})


# The app's "All features" menu: website areas the app has screens for, each
# shown only when the website would let this person open it. New areas are
# added here as the app gains them.
MENU = [
    ('Students', [
        ('stu_list', 'All students', 'Search, filter, message, ID cards and export', 'people', 'main.students_list', '/students'),
        ('stu_add', 'Add a student', 'Details, class, parents and exam subjects', 'person-add', 'main.add_student', '/students/add'),
        ('stu_import', 'Add students from a list', 'Paste rows from a spreadsheet or an AI reading of a register', 'clipboard', 'main.import_students', '/students?tool=paste'),
        ('stu_trash', 'Deleted students', 'Restore or delete for good', 'archive', 'main.students_trash', '/students/trash'),
        ('stu_dups', 'Possible duplicates', 'Same pupil entered twice? Merge the records', 'git-merge', 'main.duplicate_merge', '/students/duplicates'),
        ('stu_move', 'Move class records', "Move a class's scores and attendance to another student", 'swap-horizontal', 'main.move_class_records', '/students/move-records'),
        ('study_groups', 'Study groups', 'Balanced groups from each student\'s average', 'people-circle', 'study_groups.index', '/tools/study-groups/'),
    ]),
    ('Attendance', [
        ('att_mark', 'Mark daily', "Take a day's register, morning and afternoon", 'checkmark-done-circle', 'attendance.api_mark', '/attendance/mark'),
        ('att_week', 'Week grid', 'Mark or fix a whole week', 'grid', 'attendance.api_week_mark', '/attendance/week'),
        ('att_daily', 'Daily summary', 'Who was present on a day', 'today', 'attendance.api_report_daily', '/attendance/daily'),
        ('att_weekly', 'Weekly report', 'A week at a glance, printable register', 'calendar', 'attendance.api_report_weekly', '/attendance/weekly'),
        ('att_termly', 'Termly report', 'Term totals per student', 'calendar-number', 'attendance.api_report_termly', '/attendance/termly'),
        ('att_analytics', 'Attendance analytics', 'Trends, weekdays, classes and students', 'analytics', 'attendance.api_analytics', '/attendance/app?tab=analytics'),
        ('att_interventions', 'Interventions', 'Follow up students who keep missing school', 'medkit', 'attendance.api_interventions', '/attendance/app?tab=interventions'),
        ('att_student', 'Student attendance record', "One student's record across terms", 'person-circle', 'attendance.api_student_search', '/attendance/app?tab=student'),
        ('att_alerts', 'Attendance alerts', 'Students below a threshold', 'notifications', 'attendance.api_report_alerts', '/attendance/alerts'),
        ('att_followup', 'Follow-up and calls', 'Who is below the line and whether parents were called', 'call', 'attendance.followup', '/attendance/follow-up'),
    ]),
    ('Term results', [
        ('workflow', 'Results workflow', 'Scores to report cards, step by step', 'git-network', 'subjects.workflow', '/subjects/workflow'),
        ('scores', 'Enter scores', 'One subject at a time', 'create', 'subjects.scores_entry', '/subjects/scores'),
        ('score_imports', 'Import scores', 'Excel, photo, pasted table or broadsheet', 'cloud-upload', 'subjects.scoresheet_scan', '/subjects/scores/scan?hub=1'),
        ('bulk_entry', 'Bulk score entry', 'Every subject for a class in one grid', 'apps', 'subjects.bulk_entry', '/subjects/bulk-entry'),
        ('broadsheet', 'Broadsheet', 'Class results, positions and exports', 'grid', 'subjects.broadsheet', '/subjects/broadsheet'),
        ('comments', 'Report comments', 'Form teacher and principal comments', 'chatbox-ellipses', 'subjects.comments', '/subjects/comments'),
        ('affective', 'Behaviour ratings', 'Affective and psychomotor traits', 'happy', 'subjects.affective', '/subjects/affective'),
        ('print_all', 'Print report cards', 'Every report card in a class as one PDF', 'print', 'subjects.print_all_report_cards', '/subjects/report-cards/print-all'),
    ]),
    ('Exams', [
        ('waec', 'WAEC results', 'Grades, credits, subjects and each candidate', 'ribbon', 'results.waec_list', '/results/waec'),
        ('neco', 'NECO results', 'Grades, credits, subjects and each candidate', 'ribbon-outline', 'results.neco_list', '/results/neco'),
        ('jamb', 'JAMB results', 'Scores, bands, subjects and rankings', 'school', 'results.jamb_list', '/results/jamb'),
        ('jss3_exams', 'JSS3 exams (BECE)', 'State and NECO BECE: entry, analytics, broadsheet', 'school-outline', 'jss3_exams.dashboard', '/jss3-exams/'),
        ('basic6_exams', 'Basic 6 exams', 'Common Entrance: entry, analytics, broadsheet', 'happy-outline', 'basic6_exams.dashboard', '/basic6-exams/'),
        ('exam_levels', 'Exam levels', 'Every external exam from Basic 6 to SSS3 at a glance', 'layers', 'exam_levels.index', '/exam-levels/'),
        ('waec_cert', 'WAEC result slips', 'Branded result slip or certificate as PDF or image', 'id-card', 'results.waec_cert_generator', '/results/waec/certificate'),
        ('waec_verify', 'Check a certificate', 'Confirm a result slip this school issued', 'shield-checkmark', 'results.waec_cert_verify', '/results/waec/verify'),
        ('exam_numbers', 'Exam numbers', 'WAEC candidate numbers and NECO numbers', 'keypad', 'settings.waec_numbers', '/settings/waec-numbers'),
        ('exam_subjects', 'Exam subjects', 'What each stream registers for WAEC and JAMB', 'list', 'settings.exam_subjects', '/settings/exam-subjects'),
        ('exam_entry', 'Enter exam results', 'WAEC, NECO or JAMB, one student at a time', 'add-circle', 'results.add_waec', '/results/waec/add'),
        ('exam_scan_batch', 'Scan results in a batch', 'Up to 20 WAEC or JAMB slips, each matched to its student', 'scan', 'results.scan_batch', '/results/scan/batch'),
        ('exam_halls', 'Exam halls', 'Seat candidates across halls, classes mixed', 'business', 'exam_halls.index', '/tools/exam-halls/'),
        ('exam_tt', 'Exam timetable', 'WAEC / NECO papers, halls, invigilators and clashes', 'calendar', 'exam_timetable.index', '/tools/exam-timetable/'),
        ('mock_jamb', 'Mock JAMB', 'Mocks, rankings, subjects, trends and each student', 'flask', 'mock_jamb.index', '/mock-jamb/'),
        ('mock_waec', 'Mock WAEC', 'Credits, broadsheet, subjects, trends and each student', 'clipboard', 'mock_waec.index', '/mock-waec/'),
        ('cbt', 'Online tests (CBT)', 'Set tests, add questions, watch live, mark', 'desktop', 'cbt.dashboard', '/cbt/'),
        ('cbt_passwords', 'Student passwords', 'Exam portal and app sign-in passwords', 'key', 'cbt.passwords', '/cbt/passwords'),
        ('cbt_activity', 'Student activity', 'Who is online on the portal and app', 'pulse', 'cbt.student_activity', '/cbt/activity'),
        ('mj_bank', 'Mock JAMB question bank', 'Past and practice questions every mock draws from', 'library', 'mock_jamb.bank', '/mock-jamb/bank'),
        ('mj_novels', 'Recommended novels', 'JAMB novels: chapters, summaries, practice questions', 'book', 'mock_jamb.novels_library', '/mock-jamb/novels'),
        ('mj_study', 'Mock JAMB study area', 'Set study work, follow who finished, topic notes', 'book-outline', 'mock_jamb.study_admin', '/mock-jamb/study'),
        ('cbt_bank', 'Question bank', 'Saved questions by subject, topic and difficulty', 'library', 'cbt.bank', '/cbt/bank'),
        ('cbt_syllabus', 'Syllabus topics', 'WAEC and JAMB topics for writing questions', 'git-branch', 'cbt.syllabus', '/cbt/syllabus'),
        ('cbt_mastery', 'Topic mastery', 'How students do on each topic in CBT tests', 'analytics', 'cbt.subject_topics', '/cbt/subject-topics'),
        ('cbt_lab', 'Exam lab setup', 'Ready the lab computers; supervisor PIN', 'desktop', 'cbt.lab_setup', '/cbt/lab-setup'),
    ]),
    ('Results analysis', [
        ('exam_analytics', 'Exam analytics', 'WAEC, NECO and JAMB: charts, trends, classes, scorecard', 'analytics', 'results.analytics_hub', '/results/analytics'),
        ('exam_trends', 'Exam trends', 'Year on year, any two years compared', 'trending-up', 'results.analytics_trends', '/results/analytics/trends'),
        ('grade_breakdown', 'Grade breakdown', 'By subject and branch: WAEC, JAMB and the mocks', 'pie-chart', 'results.subject_branch_breakdown', '/results/subject-branch-breakdown'),
        ('exam_watchlist', 'Watchlist & readiness', 'SSS3 candidates off track for admission', 'eye', 'results.at_risk_watchlist', '/results/analytics/watchlist'),
        ('exam_predictions', 'Predictions', 'Projected JAMB and WAEC for every candidate', 'sparkles', 'results.predictions_dashboard', '/results/predictions'),
        ('analytics', 'Class analytics', 'Hardest subjects, students who need help', 'bar-chart', 'subjects.analytics_dashboard', '/subjects/analytics'),
        ('institution', 'Institution analytics', 'Whole school, sections, classes and teachers', 'business', 'subjects.institution_analytics', '/subjects/analytics/institution'),
        ('explore', 'Results Explorer', 'Compare arms and classes with filters', 'funnel', 'subjects.broadsheet_explore', '/subjects/broadsheet/explore'),
        ('combine', 'Subject Combination', 'Who qualifies across a set of subjects', 'layers', 'subjects.broadsheet_combine', '/subjects/broadsheet/combine'),
    ]),
    ('Subjects', [
        ('subjects', 'Subjects', 'The subjects your school offers', 'book', 'subjects.subjects_list', '/subjects/'),
        ('class_subjects', 'Class subjects', 'Who takes and teaches what', 'school', 'subjects.class_subjects_list', '/subjects/class-subjects'),
    ]),
    ('Result checker', [
        ('scratchcards', 'Scratch cards', 'PINs parents use to check results', 'ticket', 'scratchcards.index', '/scratch-cards/'),
        ('scratch_logs', 'Result check log', 'Every attempt on the result checker', 'list', 'scratchcards.logs', '/scratch-cards/logs'),
    ]),
    ('Admissions', [
        ('adm', 'Admissions overview', 'Pipeline, what needs doing, sources', 'person-add', 'admissions.dashboard', '/admissions/'),
        ('adm_list', 'Applicants', 'Every application, by stage, session and class', 'people-circle', 'admissions.applicants', '/admissions/applicants'),
        ('adm_add', 'New applicant', 'Record a new application', 'add-circle', 'admissions.add_applicant', '/admissions/applicants/add'),
    ]),
    ('Promotion & graduates', [
        ('promo', 'Promotion', 'Rules, history and the next class for each student', 'arrow-up-circle', 'promotion.index', '/promotion/'),
        ('promo_run', 'Promote a class', 'Third-term averages, decisions and enrolment', 'git-branch', 'promotion.process_promotion', '/promotion/process'),
        ('graduates', 'Graduates', 'Leavers, certificates and documents', 'medal', 'promotion.graduates_list', '/promotion/graduates'),
        ('alumni', 'Alumni', 'Where former students are now', 'globe', 'promotion.alumni_directory', '/promotion/alumni'),
        ('doc_designs', 'Document designs', 'How transcripts, testimonials and letters look', 'color-palette', 'promotion.doc_templates', '/promotion/doc-templates'),
        ('adm_data', 'Admissions data', 'Universities, courses and cut-off marks for predictions', 'school', 'settings.admissions_data', '/settings/admissions'),
    ]),
    ('School setup', [
        ('ac_setup', 'Term setup checklist', 'What each term needs before teaching starts', 'list-circle', 'academics.term_setup', '/academics/setup'),
        ('ac_sessions', 'Sessions & terms', 'Dates, weeks, holidays and the active term', 'calendar', 'academics.sessions_list', '/academics/sessions'),
        ('ac_classes', 'Classes & arms', 'Class levels, arms and sections', 'grid', 'academics.classes_list', '/academics/classes'),
        ('ac_assign', 'Class setup', 'Open classes for a term, form teachers, students', 'people', 'academics.assignments_list', '/academics/assignments'),
    ]),
    ('Staff & HR', [
        ('hr_home', 'HR overview', 'Staff numbers, today\'s attendance, leave and birthdays', 'briefcase', 'hr.dashboard', '/hr/'),
        ('hr_checkin', 'My check-in', 'Clock in and this week at a glance', 'finger-print', 'hr.checkin', '/hr/checkin'),
        ('hr_qr', "Today's check-in code", 'The QR code staff scan to check in', 'qr-code', 'hr.checkin_qr', '/hr/attendance/qr'),
        ('hr_staff', 'Staff directory', 'Every staff member\'s file, documents and history', 'people-circle', 'hr.staff_list', '/hr/staff'),
        ('hr_att', 'Staff attendance', 'Mark staff in, lateness and the check-in QR code', 'finger-print', 'hr.attendance', '/hr/attendance'),
        ('hr_leave', 'Leave', 'Requests, approvals and leave balances', 'airplane', 'hr.leave_list', '/hr/leave'),
        ('hr_payroll', 'Payroll', 'Monthly salary runs and payslips', 'cash', 'hr.payroll_list', '/hr/payroll'),
        ('hr_loans', 'Staff loans', 'Loans, guarantors and repayments', 'wallet', 'hr.loans_list', '/hr/loans'),
        ('hr_recruit', 'Recruitment', 'Vacancies, applicants and interviews', 'person-add', 'hr.recruitment', '/hr/recruitment'),
        ('hr_more', 'Departments, reports & settings', 'Departments, HR reports, deductions and leave days', 'settings', 'hr.reports', '/hr/reports'),
    ]),
    ('Finance', [
        ('fin_home', 'Finance overview', 'Collected, owed, by class and by method', 'stats-chart', 'finance.dashboard', '/finance/'),
        ('fin_record', 'Record a payment', 'One student, split by fee item, or a whole class', 'add-circle', 'finance.record_payment', '/finance/payments/record'),
        ('fin_payments', 'Payments & receipts', 'Every payment with filters, receipts and edits', 'receipt', 'finance.payments_list', '/finance/payments'),
        ('fin_owing', 'Who owes', 'Balances by class and parent reminders', 'alert-circle', 'finance.defaulters', '/finance/defaulters'),
        ('fin_structure', 'Fee structure', 'Fee items and what each class pays', 'layers', 'finance.structure', '/finance/structure'),
        ('fin_expenses', 'Expenses', 'What the school spends, by category', 'cart', 'finance.expenses_list', '/finance/expenses'),
        ('fin_reports', 'Reports & collections', 'Term reports and money in by date', 'bar-chart', 'finance.reports', '/finance/reports'),
        ('fin_ledger', 'Ledger & accounts', 'All money in and out, financial statements', 'book', 'finance.overview', '/finance/overview'),
    ]),
    ('Library', [
        ('lib_home', 'Library overview', 'Books out, overdue, holds and popular titles', 'library', 'library.dashboard', '/library/'),
        ('lib_issue', 'Issue a book', 'Lend a book to a student or staff member', 'arrow-forward-circle', 'library.issue', '/library/issue'),
        ('lib_books', 'Books', 'The catalogue: add, edit, copies, ISBN look-up', 'book', 'library.books', '/library/books'),
        ('lib_loans', 'Loans & returns', 'Return, renew, lost or damaged, overdue', 'swap-horizontal', 'library.loans', '/library/loans'),
        ('lib_more', 'Borrowers, holds & reading lists', 'Who has what, reservations, class lists, reports', 'people', 'library.borrowers', '/library/borrowers'),
    ]),
    ('Shop & assets', [
        ('sales_home', 'Sales overview', 'Takings, profit, low stock and best sellers', 'storefront', 'sales.dashboard', '/sales/'),
        ('sales_new', 'New sale', 'Ring up a sale and print the receipt', 'cart', 'sales.new_sale', '/sales/new'),
        ('sales_products', 'Products & stock', 'Prices, restock, adjust, labels', 'cube', 'sales.products', '/sales/products'),
        ('sales_history', 'Sales history & analytics', 'Every sale with filters, charts by product and cashier', 'receipt', 'sales.history', '/sales/history'),
        ('sales_buying', 'Suppliers & purchase orders', 'Order stock, approve, receive goods, pay suppliers', 'document-text', 'sales.purchases', '/sales/purchases'),
        ('sales_counts', 'Stock counts', 'Count the shelves and sign off differences', 'clipboard', 'sales.audits', '/sales/audits'),
        ('sales_batches', 'Stock batches', 'Batch numbers, serials and expiry dates', 'layers', 'sales.batches', '/sales/batches'),
        ('sales_assets', 'Fixed assets', 'Register, loans, repairs and physical audits', 'desktop', 'sales.assets', '/sales/assets'),
        ('sales_asset_stats', 'Asset analytics', 'Value, where things are, changes since last term', 'analytics', 'sales.assets_analytics', '/sales/assets/analytics'),
    ]),
    ('Timetable', [
        ('tt_class', 'Class timetables', "Each class's week, periods per subject, PDFs, edit and copy", 'grid', 'timetable.index', '/timetable/'),
        ('tt_mine', 'My timetable', 'What you teach now, next and this week', 'person', 'timetable.my_timetable', '/timetable/mine'),
        ('tt_backups', 'Timetable backups', 'Take a copy, restore or delete', 'archive', 'timetable.backups', '/timetable/backups'),
        ('tt_generator', 'Timetable generator', 'Generate, review, publish; teacher and whole-school views', 'flash', 'generator.index', '/generator/'),
        ('tt_designer', 'Timetable designer', 'Design any one-off timetable and print it', 'construct', 'timetable.designer', '/timetable/designer'),
    ]),
    ('Communication', [
        ('comms', 'Communication', 'Messages, delivery and coverage at a glance', 'chatbubbles', 'comms.dashboard', '/communication/'),
        ('comms_inbox', 'Staff inbox', 'Chat with colleagues, one to one or in groups', 'mail', 'comms.inbox', '/communication/inbox'),
        ('comms_compose', 'New message', 'SMS, WhatsApp, email or in-app to parents or staff', 'create', 'comms.compose', '/communication/compose'),
        ('comms_ann', 'Announcements', 'Post, pin and edit notices; see who acknowledged', 'megaphone', 'comms.announcements', '/communication/announcements'),
        ('comms_history', 'Message history', 'Every campaign and announcement, filtered', 'time', 'comms.messages_list', '/communication/messages'),
        ('comms_templates', 'Message templates', 'Reusable messages with placeholders', 'document-text', 'comms.templates_list', '/communication/templates'),
        ('comms_contacts', 'Parent contacts', 'Phone numbers by class; who has none', 'call', 'comms.contacts', '/communication/contacts'),
        ('comms_reports', 'Messaging reports', 'Delivery and usage over any dates', 'stats-chart', 'comms.reports', '/communication/reports'),
        ('comms_settings', 'Messaging settings', 'SMS gateway, test message and automations', 'settings', 'comms.settings', '/communication/settings'),
    ]),
    ('Calendar', [
        ('events', 'School calendar', 'Events, holidays and exams by month', 'calendar', 'events.calendar', '/events/'),
        ('events_list', 'Events list', 'Everything coming up, by category', 'list', 'events.agenda', '/events/list'),
    ]),
    ('Users & access', [
        ('users', 'Users', 'Accounts, roles, passwords and two-step sign-in', 'people-circle', 'users.index', '/users/'),
        ('users_matrix', 'Access by section', 'Who can open and change each section', 'grid', 'users.matrix', '/users/matrix'),
        ('users_groups', 'Permission groups', 'Ready-made access for a team', 'layers', 'users.groups', '/users/groups'),
    ]),
    ('Settings', [
        ('settings', 'Settings', 'School info, academic rules, grades, assessments, periods, backups and more', 'settings', 'settings.index', '/settings/'),
        ('term_assess', 'Assessments by term', 'A term with its own maximum marks', 'options', 'settings.term_assessments', '/settings/assessments/terms'),
        ('branches', 'Branch overview', 'Every branch side by side; choose which the app shows', 'git-branch', 'main.branch_overview', '/branch-overview'),
        ('dash_widgets', 'Dashboard blocks', 'What your website dashboard shows', 'apps', 'main.dashboard_customize', '/dashboard/customize'),
        ('tasks', 'Background tasks', 'Long imports and batch jobs, and how far they got', 'hourglass', 'results.tasks', '/results/tasks'),
        ('share', "Share the school's links", 'QR code and sign-in pages for staff, parents, students', 'share-social', 'main.share_app', '/share'),
        ('error_log', 'Error log', 'What went wrong lately, repeats grouped', 'bug', 'main.error_log', '/error-log'),
        ('perf', 'Performance', 'Slow pages and database queries', 'speedometer', 'settings.performance', '/settings/performance'),
        ('support', 'Help & support', 'Ask the EduSyncra team; your tickets', 'help-buoy', 'support.index', '/support/'),
    ]),
    ('Reports', [
        ('summary', 'School summary', 'Students, attendance, fees and staff at a glance', 'pie-chart', 'reports.summary_report', '/reports/summary'),
        ('reports', 'Data & exports', 'Export students and classes, import students', 'download', 'reports.index', '/reports/'),
    ]),
]


def _can_mark_any():
    """Same rule the attendance page uses to show its marking tabs."""
    from routes.attendance import can_mark_attendance
    return can_mark_attendance()


@api_v1_bp.route('/staff/menu')
@staff_required
def staff_menu():
    """Every area of the website this person may open that the app has a
    screen for, grouped as on the website."""
    from utils.access_control import is_admin, can_enter_results
    # Score entry also needs a subject to teach here (as on the website).
    skip = set() if (is_admin() or can_enter_results()) else {'scores', 'score_imports'}
    try:   # portal passwords: central or branch admins only (as on the website)
        from utils.branch_scope import is_central
        if not (is_admin() or is_central()):
            skip.add('cbt_passwords')
    except Exception:
        skip.add('cbt_passwords')
    # Marking needs a class this person may mark (form teacher or attendance editor).
    if not _can_mark_any():
        skip |= {'att_mark', 'att_week'}
    # Adding students needs the students 'create' grant (POST through the gates).
    if not allowed('main.add_student', write=True):
        skip |= {'stu_add', 'stu_import'}
    if not allowed('admissions.add_applicant', write=True):
        skip.add('adm_add')
    if not allowed('finance.record_payment', write=True):
        skip.add('fin_record')
    if not allowed('library.issue', write=True):
        skip.add('lib_issue')
    if not allowed('sales.new_sale', write=True):
        skip.add('sales_new')
    # Users & access: for people who may manage accounts (as on the website).
    from utils.access_control import can_manage_users
    if not can_manage_users():
        skip |= {'users', 'users_matrix', 'users_groups'}
    # Support tickets go to the platform team: only on a hosted school.
    from utils.tenant_runtime import current_tenant
    if current_tenant() is None:
        skip.add('support')
    # Branch overview for central staff; the error log for central admins.
    from utils.branch_scope import is_central
    from utils.access_control import is_admin
    if not is_central():
        skip.add('branches')
    if not (is_central() and is_admin()):
        skip.add('error_log')
    # The check-in QR display: the same people the website offers it to.
    try:
        from routes.hr import _can_show_qr
        if not _can_show_qr():
            skip.add('hr_qr')
    except Exception:
        skip.add('hr_qr')
    sections = []
    for title, items in MENU:
        shown = [{'key': k, 'title': t, 'sub': sub, 'icon': ic, 'url': url}
                 for k, t, sub, ic, ep, url in items if k not in skip and allowed(ep)]
        if shown:
            sections.append({'title': title, 'items': shown})
    return jsonify(sections=sections)


@api_v1_bp.route('/staff/students/<int:student_id>/photo')
@staff_required
def staff_student_photo(student_id):
    """A student's photo for someone allowed to open that student's page."""
    denied = gate('main.view_student', write=False)
    if denied is not None:
        return denied
    try:   # the website's own photo route: same branch / class scope, ETag, no-cache
        resp = current_app.make_response(
            current_app.view_functions['main.student_photo'](student_id=student_id))
    except HTTPException as e:
        return api_error('No photo', e.code or 404, 'no_photo')
    if 300 <= resp.status_code < 400 and resp.status_code != 304:
        return _denied()
    return resp


# --------------------------------------------------------------------------- sign-in

def _mfa_serializer():
    from itsdangerous import URLSafeTimedSerializer
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='staff-app-mfa')


def _tenant_code():
    from utils.tenant_runtime import current_tenant
    t = current_tenant()
    return t.subdomain if t is not None else ''


def user_payload(user):
    from utils.access_control import effective_perms, is_admin, get_teacher_profile
    perms = effective_perms()
    t = get_teacher_profile()
    return {
        'id': user.id, 'username': user.username, 'name': user.full_name or user.username,
        'email': user.email or '', 'phone': user.phone or '', 'role': user.role,
        'role_label': {'super_admin': 'Super admin', 'admin': 'Admin', 'teacher': 'Teacher',
                       'staff': 'Staff', 'readonly': 'Read only'}.get(user.role, (user.role or '').title()),
        'is_admin': is_admin(), 'is_teacher': t is not None,
        'must_change_password': bool(user.must_change_password),
        'modules': sorted({k.split('.', 1)[0] for k in perms}),
        'branches': branches_payload(),
    }


def branches_payload():
    """The branch picker for the app's header: central staff get every
    active branch and the one in view (None = all branches); branch staff get
    only their own branch's name. Empty when the school has one branch."""
    try:
        from flask import session
        from models import Branch, db
        from utils.branch_scope import is_central, BRANCH_KEY, VIEW_KEY
        rows = Branch.query.filter_by(is_active=True).order_by(Branch.name).all()
        if len(rows) < 2:
            return {'central': False, 'list': [], 'viewing': None, 'own': None}
        if is_central():
            viewing = session.get(VIEW_KEY)
            return {'central': True, 'list': [{'id': b.id, 'name': b.name, 'code': b.code or ''} for b in rows],
                    'viewing': viewing if any(b.id == viewing for b in rows) else None, 'own': None}
        own = db.session.get(Branch, session.get(BRANCH_KEY)) if session.get(BRANCH_KEY) else None
        return {'central': False, 'list': [], 'viewing': None, 'own': own.name if own else None}
    except Exception:
        return {'central': False, 'list': [], 'viewing': None, 'own': None}


def _signed_in(user, device, platform, app_version):
    from models import db
    from utils import timeutil
    from utils.audit import log_action
    from routes.api_v1.auth import school_payload
    raw = issue_staff_token(user, device, platform, app_version)
    _become(user)
    user.last_login = timeutil.now()
    db.session.commit()
    log_action('auth.login', detail='%s (staff app)' % user.username)
    return jsonify(token=raw, user=user_payload(user), school=school_payload(), features=features())


@api_v1_bp.route('/staff/login', methods=['POST'])
def staff_login():
    from models import User
    from sqlalchemy import func
    from config import Config
    from routes.auth import _login_locked, _record_login_failure, _clear_login_failures, _alert_lockout
    from utils.audit import log_action
    from utils.security import MAX_PASSWORD_LEN
    d = body()
    username = str(d.get('username') or '').strip()
    password = str(d.get('password') or '')
    if not username or not password:
        return api_error('Enter your username and password.', 400, 'missing')
    if _login_locked(username):
        log_action('auth.login_locked', detail=username)
        _alert_lockout(username)
        return api_error('Too many failed attempts. Try again in %d minutes.'
                         % Config.LOGIN_LOCKOUT_MINUTES, 429, 'locked')
    if len(password) > MAX_PASSWORD_LEN:
        _record_login_failure(username)
        return api_error('Wrong username or password.', 401, 'bad_login')
    user = User.query.filter_by(username=username).first()
    if not user and '@' in username:
        user = User.query.filter(func.lower(User.email) == username.lower()).first()
    if user is None or not user.check_password(password):
        _record_login_failure(username)
        return api_error('Wrong username or password.', 401, 'bad_login')
    if not user.is_active:
        return api_error('Your account has been deactivated. Contact the administrator.', 403, 'inactive')
    _clear_login_failures(username)
    device, platform, ver = d.get('device', ''), d.get('platform', ''), d.get('app_version', '')
    if user.mfa_enabled and user.mfa_secret:
        ticket = _mfa_serializer().dumps({'u': user.id, 't': _tenant_code(), 'v': user.token_version})
        return jsonify(mfa_required=True, ticket=ticket,
                       name=user.full_name or user.username)
    return _signed_in(user, device, platform, ver)


@api_v1_bp.route('/staff/login/verify', methods=['POST'])
def staff_login_verify():
    from itsdangerous import BadSignature, SignatureExpired
    from models import db, User
    from config import Config
    from routes.auth import login_limiter
    from utils import totp
    from utils.security import MAX_PASSWORD_LEN
    d = body()
    try:
        info = _mfa_serializer().loads(str(d.get('ticket') or ''), max_age=MFA_MAX_AGE)
    except SignatureExpired:
        return api_error('That took too long. Please sign in again.', 401, 'mfa_expired')
    except BadSignature:
        return api_error('Please sign in again.', 401, 'auth')
    if info.get('t') != _tenant_code():
        return api_error('Please sign in again.', 401, 'auth')
    user = db.session.get(User, info.get('u'))
    if (user is None or not user.is_active or not user.mfa_enabled or not user.mfa_secret
            or user.token_version != info.get('v')):
        return api_error('Please sign in again.', 401, 'auth')
    rkey = f'mfa_verify:{user.id}'
    if login_limiter.is_rate_limited(rkey, Config.LOGIN_ACCT_MAX_ATTEMPTS, Config.LOGIN_LOCKOUT_MINUTES):
        return api_error('Too many attempts. Try again in %d minutes.' % Config.LOGIN_LOCKOUT_MINUTES,
                         429, 'locked')
    code = str(d.get('code') or '').strip().replace(' ', '')
    if len(code) > MAX_PASSWORD_LEN:
        code = ''
    ok = totp.verify(user.mfa_secret, code)
    if not ok and user.consume_backup_code(code):
        db.session.commit()
        ok = True
    if not ok:
        login_limiter.record_attempt(rkey)
        return api_error("That code isn't right. Try again.", 401, 'bad_code')
    login_limiter.clear_attempts(rkey)
    return _signed_in(user, d.get('device', ''), d.get('platform', ''), d.get('app_version', ''))


@api_v1_bp.route('/staff/me')
@staff_required
@password_change_ok
def staff_me():
    from routes.api_v1.auth import school_payload
    return jsonify(user=user_payload(g.api_user), school=school_payload(), features=features())


@api_v1_bp.route('/staff/logout', methods=['POST'])
@staff_required
@password_change_ok
def staff_logout():
    from models import db
    from utils import timeutil
    g.api_token.revoked_at = timeutil.now()
    g.api_token.push_token = None
    db.session.commit()
    return jsonify(ok=True)


@api_v1_bp.route('/staff/push', methods=['POST'])
@staff_required
@password_change_ok
def staff_push():
    """This phone's Expo push token ({token}); an empty token turns pushes off.
    The token belongs to this sign-in: another account signed in on the same
    phone takes it over, and signing out ends it."""
    from models import db
    from models.models_api import ApiToken
    from utils.app_push import valid_token
    tok = str(body().get('token') or '').strip()
    if tok and not valid_token(tok):
        return api_error("That isn't a phone push token.", 400, 'bad_token')
    if tok:
        ApiToken.query.filter(ApiToken.push_token == tok, ApiToken.id != g.api_token.id).update(
            {ApiToken.push_token: None}, synchronize_session=False)
    g.api_token.push_token = tok or None
    db.session.commit()
    return jsonify(ok=True, push=bool(tok))


@api_v1_bp.route('/staff/push/test', methods=['POST'])
@staff_required
@password_change_ok
def staff_push_test():
    """Send one test push to this phone and say, in plain words, how far it got."""
    from utils.app_push import test_push
    return jsonify(ok=True, **test_push(g.api_token, staff=True))


@api_v1_bp.route('/staff/password', methods=['POST'])
@staff_required
@password_change_ok
def staff_password():
    """Change the password (also how a "must change password" account gets in).
    Other phones and browsers are signed out; this phone stays signed in."""
    from models import db
    from routes.auth import login_limiter
    from utils.audit import log_action
    from utils.security import is_password_strong
    d = body()
    user = g.api_user
    ckey = f'pwchange:{user.id}:' + (request.remote_addr or 'unknown')
    if login_limiter.is_rate_limited(ckey, max_attempts=8, window_minutes=15):
        return api_error('Too many attempts. Please wait a few minutes and try again.', 429, 'locked')
    if not user.check_password(str(d.get('current_password') or '')):
        login_limiter.record_attempt(ckey)
        log_action('auth.change_password_failed', detail=f'user={user.id}')
        return api_error('Your current password is wrong.', 400, 'bad_password')
    new = str(d.get('new_password') or '')
    ok, msg = is_password_strong(new)
    if not ok:
        return api_error(msg, 400, 'weak')
    user.set_password(new)
    user.must_change_password = False
    login_limiter.clear_attempts(ckey)
    g.api_token.pw_mark = staff_mark(user)
    db.session.commit()
    log_action('auth.change_password', detail='staff app')
    return jsonify(ok=True, user=user_payload(user))


# --------------------------------------------------------------------------- what to show

# App area -> (website page whose access decides it, write?).
FEATURES = {
    'attendance': ('attendance.api_mark', True),
    'scores': ('subjects.save_scores', True),
    'timetable': ('timetable.my_timetable', False),
    'students': ('main.api_students', False),
    'fees': ('finance.payments_list', False),
    'record_payment': ('finance.record_payment', True),
    'notices': ('comms.announcements', False),
    'post_notice': ('comms.add_announcement', True),
    'add_student': ('main.add_student', True),
    'messages': ('comms.compose', True),
    'results': ('subjects.workflow', False),
}


def features():
    """Which app areas this person may use (same answer as the website)."""
    from utils.access_control import is_admin, can_mark_attendance, can_enter_results
    out = {}
    for key, (ep, write) in FEATURES.items():
        out[key] = ep in current_app.view_functions and allowed(ep, write=write)
    out['attendance'] = out['attendance'] and can_mark_attendance()
    out['scores'] = out['scores'] and bool(can_enter_results() or is_admin())
    out['dashboard'] = is_admin()
    out['self_service'] = True
    # The library desk that lends and takes back books, offline too.
    out['library_desk'] = allowed('library.issue', write=True) or allowed('library.return_loan', write=True)
    return out


# --------------------------------------------------------------------------- my account

def _plain(v):
    import datetime as _dt
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, _dt.datetime):
        return v.strftime('%Y-%m-%d %H:%M')
    if isinstance(v, (_dt.date, _dt.time)):
        return v.isoformat()[:5] if isinstance(v, _dt.time) else v.isoformat()
    return v


@api_v1_bp.route('/staff/timetable-designer')
@staff_required
def staff_timetable_designer():
    """The website's timetable designer (special one-off timetables: Saturday
    classes, holiday lessons, any custom grid) as a page for the app's WebView,
    without the site's menus. Its saves go through the app's signed-in route."""
    from flask import g as _g
    denied = gate('timetable.designer')
    if denied is not None:
        return denied
    _g.designer_base = 'timetable/_app_designer_base.html'
    return current_app.view_functions['timetable.designer']()


@api_v1_bp.route('/staff/cbt/question-editor')
@staff_required
def staff_cbt_question_editor():
    """The website's CBT question editor (symbol palette, visual formulas,
    MathJax student view, topic / sub-topic lists, figure) as a page for the
    app's WebView. Saving goes back to the app, which posts it through the
    website's own add / edit question view, so the same checks apply."""
    from flask import render_template
    from models import CBTQuestion, CBTAttempt
    from routes.cbt import _exam_403, _subject_topic_tree
    from utils.cbt_symbols import editor_config
    qid = request.args.get('question_id', type=int)
    q = None
    if request.args.get('bank'):
        # A question for the school's CBT question bank (no exam): the same
        # editor, with the subject's topics and a difficulty.
        from types import SimpleNamespace
        from models import db, Subject
        denied = gate('cbt.bank_add', write=True)
        if denied is not None:
            return denied
        sid = request.args.get('subject_id', type=int)
        subj = db.session.get(Subject, sid) if sid else None
        e = SimpleNamespace(subject=subj, subject_id=subj.id if subj else None)
        return render_template('cbt/app_question_form.html', e=e, q=None, sat=0, bank=True,
                               math_editor=editor_config(subj.name if subj else ''),
                               topic_tree=_subject_topic_tree(subj.id) if subj else [])
    if request.args.get('mock') or request.args.get('mock_question_id'):
        # A Mock JAMB bank question: the same editor plus the paper section,
        # exam body, year, difficulty and the explanation students see.
        from types import SimpleNamespace
        from models import db, Subject, MockJAMBQuestion
        from routes.mock_jamb import _mj_topic_tree
        from utils.jamb_blueprint import sections_for
        mq = None
        if request.args.get('mock_question_id'):
            denied = gate('mock_jamb.bank_edit_question', write=True)
            if denied is not None:
                return denied
            mq = db.get_or_404(MockJAMBQuestion, request.args.get('mock_question_id', type=int))
            if mq.mock_exam_id is not None:
                return _denied()
            sid = mq.subject_id
        else:
            denied = gate('mock_jamb.bank_add_question', write=True)
            if denied is not None:
                return denied
            sid = request.args.get('subject_id', type=int)
        subj = db.session.get(Subject, sid) if sid else None
        a = request.args
        mock = {'sections': sections_for(subj.name) if subj else [],
                'passage': bool(mq.passage_id) if mq else bool(a.get('passage_id')),
                'section': mq.section if mq else (a.get('section') or ''),
                'exam_body': (mq.exam_body if mq else a.get('exam_body')) or 'JAMB',
                'exam_year': mq.exam_year if mq else (a.get('exam_year') or ''),
                'difficulty': (mq.difficulty if mq else a.get('difficulty')) or '',
                'explanation': mq.explanation if mq else '',
                'five': bool(mq and mq.option_e),
                # theory (written paper): no options, a model answer instead. A new
                # question can be either; a passage's questions are objective.
                'theory': bool(mq and mq.question_type == 'theory'),
                # a saved question can change type too (one saved as theory that is
                # really objective), unless it belongs to a passage
                'can_switch': not (mq.passage_id if mq else a.get('passage_id')),
                'answer_text': __import__('utils.mathtext', fromlist=['x']).drop_ai_note(mq.answer_text or '') if mq else ''}
        e = SimpleNamespace(subject=subj, subject_id=sid)
        return render_template('cbt/app_question_form.html', e=e, q=mq, sat=0, bank=True, mock=mock,
                               math_editor=editor_config(subj.name if subj else ''),
                               topic_tree=_mj_topic_tree(sid) if sid else [])
    if qid:
        denied = gate('cbt.edit_question', write=True)
        if denied is not None:
            return denied
        q = CBTQuestion.query.get_or_404(qid)
        exam_id = q.exam_id
    else:
        denied = gate('cbt.add_question', write=True)
        if denied is not None:
            return denied
        exam_id = request.args.get('exam_id', type=int)
    try:
        e = _exam_403(exam_id)
    except HTTPException as ex:
        return api_error('Exam not found.' if ex.code == 404 else "You can't change this exam.", ex.code or 404)
    sat = e.attempts.filter(CBTAttempt.status != 'In progress').count() if q else 0
    return render_template('cbt/app_question_form.html', e=e, q=q, sat=sat,
                           math_editor=editor_config(e.subject.name if e.subject else ''),
                           topic_tree=_subject_topic_tree(e.subject_id))


@api_v1_bp.route('/staff/me/today')
@staff_required
def staff_my_today():
    """What the Home screen needs to put clock-in first: whether today is a
    school day (a weekday inside the active term that is not a holiday or a
    break), my clock status, and the resumption time."""
    from models import StaffMember, StaffAttendance, Holiday
    from utils.access_control import self_scope_level
    from utils.helpers import get_active_term
    from utils.hr import get_settings
    from utils.hr_schema import ensure_hr_schema
    from utils import timeutil
    ensure_hr_schema()
    staff = StaffMember.query.filter_by(user_id=g.api_user.id).first()
    lvl = self_scope_level('hr.self_attendance') if staff else None
    now = timeutil.now()
    day = now.date()
    out = {'can_clock': bool(staff) and lvl == 'edit', 'school_day': False, 'reason': None,
           'date': day.isoformat(), 'now': now.strftime('%H:%M'), 'late_time': None,
           'clock_action': None, 'today': None}
    if not out['can_clock']:
        return jsonify(out)
    term = get_active_term()
    hol = Holiday.query.filter_by(term_id=term.id, date=day).first() if term else None
    if day.weekday() >= 5:
        out['reason'] = 'Weekend'
    elif hol:
        out['reason'] = hol.reason or hol.holiday_type or 'Holiday'
    elif term and ((term.start_date and day < term.start_date) or (term.end_date and day > term.end_date)):
        out['reason'] = 'Holidays (no term in session)'
    else:
        out['school_day'] = True
    out['late_time'] = get_settings().get('late_time') or None
    rec = StaffAttendance.query.filter_by(staff_id=staff.id, date=day).first()
    if rec:
        out['today'] = {'status': rec.status, 'clock_in': rec.clock_in, 'clock_out': rec.clock_out,
                        'minutes_late': rec.minutes_late or 0}
    out['clock_action'] = 'in' if not rec or not rec.clock_in else ('out' if not rec.clock_out else 'done')
    return jsonify(out)


@api_v1_bp.route('/staff/home/pulse')
@staff_required
def staff_home_pulse():
    """Extra figures for the Home screen: attendance for each school day this
    week (and last week's average, for the trend), and counts of things that
    need someone's attention. Each part appears only when this person may open
    the website page it comes from, over the students they may see."""
    from sqlalchemy import func
    from models import db, Attendance, StudentEnrollment, Student
    from routes.main import _viewer_student_scope
    from utils import timeutil
    today = timeutil.now().date()
    out = {'week': None, 'last_week': None, 'attention': []}
    can_att = allowed('attendance.api_analytics')
    if can_att:
        ids = _viewer_student_scope(Student.current_query()).with_entities(Student.id).subquery()

        def rows(d0, d1):
            return (db.session.query(Attendance.date, func.count(Attendance.id),
                                     func.sum(db.case((Attendance.morning_present.is_(True), 1), else_=0)
                                              + db.case((Attendance.afternoon_present.is_(True), 1), else_=0)))
                    .join(StudentEnrollment, StudentEnrollment.id == Attendance.enrollment_id)
                    .filter(StudentEnrollment.student_id.in_(db.select(ids)),
                            Attendance.date >= d0, Attendance.date <= d1)
                    .group_by(Attendance.date).all())

        mon = today - timedelta(days=today.weekday())
        got = {d: (n, p or 0) for d, n, p in rows(mon - timedelta(days=7), mon + timedelta(days=4))}
        week = []
        for i in range(5):
            d = mon + timedelta(days=i)
            n, p = got.get(d, (0, 0))
            week.append({'date': d.isoformat(), 'label': d.strftime('%a'), 'today': d == today,
                         'pct': round(p * 50.0 / n, 1) if n else None})
        out['week'] = week
        last = [got[d] for d in got if d < mon]
        n, p = sum(x[0] for x in last), sum(x[1] for x in last)
        out['last_week'] = round(p * 50.0 / n, 1) if n else None

        # Students absent (both sessions) on each of the last three days a register was taken.
        days = [d for (d,) in db.session.query(Attendance.date).filter(
            Attendance.date <= today, Attendance.date >= today - timedelta(days=21))
            .distinct().order_by(Attendance.date.desc()).limit(3).all()]
        if len(days) == 3:
            absent = (db.session.query(StudentEnrollment.student_id)
                      .join(Attendance, Attendance.enrollment_id == StudentEnrollment.id)
                      .filter(StudentEnrollment.student_id.in_(db.select(ids)), Attendance.date.in_(days),
                              Attendance.morning_present.is_(False), Attendance.afternoon_present.is_(False))
                      .group_by(StudentEnrollment.student_id)
                      .having(func.count(func.distinct(Attendance.date)) == 3).count())
            if absent:
                out['attention'].append({'key': 'absent', 'count': absent, 'title': 'Absent 3 days running',
                                         'sub': 'Follow up with parents', 'screen': 'AttInterventions'})
    if allowed('mock_jamb.bank_reports'):
        from models import QuestionReport
        n = (db.session.query(func.count(func.distinct(QuestionReport.question_id)))
             .filter(QuestionReport.status == 'open').scalar() or 0)
        if n:
            out['attention'].append({'key': 'reports', 'count': n, 'title': 'Reported questions',
                                     'sub': 'Mock JAMB question bank', 'screen': 'MockReports'})
    for fn in (_pulse_scores, _pulse_staff_clock, _pulse_library, _pulse_applicants):
        try:
            item = fn(today)
        except Exception:
            db.session.rollback()
            item = None
        if item:
            out['attention'].append(item)
    return jsonify(out)


def _pulse_scores(today):
    """My subjects with no scores yet, from four weeks before the term ends."""
    if not allowed('subjects.scores_entry', True):
        return None
    from models import (db, Teacher, TeacherSubjectAssignment as TSA, ClassArmAssignment, ClassSubject,
                        StudentScore, StudentEnrollment)
    from utils.helpers import get_active_term
    term = get_active_term()
    if term is None:
        return None
    if term.end_date:
        if today < term.end_date - timedelta(days=28):
            return None
    elif not term.start_date or today < term.start_date + timedelta(days=42):
        return None
    t = Teacher.query.filter_by(user_id=g.api_user.id).first()
    if t is None:
        return None
    rows = (TSA.query.join(ClassArmAssignment, ClassArmAssignment.id == TSA.class_arm_assignment_id)
            .filter(TSA.teacher_id == t.id, TSA.is_active.is_(True), ClassArmAssignment.term_id == term.id).all())
    missing = 0
    for a in rows[:40]:
        caa = a.class_arm_assignment
        cs = ClassSubject.query.filter_by(term_id=term.id, class_id=caa.class_id, subject_id=a.subject_id,
                                          is_active=True).first()
        if cs is None:
            continue
        sids = db.select(StudentEnrollment.student_id).where(
            StudentEnrollment.class_arm_assignment_id == caa.id, StudentEnrollment.is_active.is_(True))
        if not db.session.query(StudentScore.id).filter(StudentScore.class_subject_id == cs.id,
                                                        StudentScore.student_id.in_(sids)).first():
            missing += 1
    if not missing:
        return None
    return {'key': 'scores', 'count': missing, 'title': 'Scores not entered',
            'sub': f'{missing} of your classes · {term.name}', 'screen': 'Scores'}


def _pulse_staff_clock(today):
    """Staff with no attendance mark yet today (school days, from 9am)."""
    if today.weekday() >= 5 or not allowed('hr.attendance'):
        return None
    from utils import timeutil
    if timeutil.now().hour < 9:
        return None
    from models.models_hr import StaffMember, StaffAttendance
    from models import db
    from utils.branch_scope import scope_query
    staff = scope_query(StaffMember.query.filter_by(is_active=True, status='Active'), StaffMember)
    total = staff.count()
    if not total:
        return None
    marked = db.select(StaffAttendance.staff_id).where(StaffAttendance.date == today)
    n = staff.filter(StaffMember.id.notin_(marked)).count()
    if not n or n == total:      # nobody marked at all: the register just isn't used today
        return None
    return {'key': 'staff_clock', 'count': n, 'title': 'Staff not clocked in',
            'sub': f'{total - n} of {total} in so far today', 'screen': 'HrAttendance'}


def _pulse_library(today):
    if not allowed('library.dashboard'):
        return None
    from models.models_library import BookLoan
    from routes.library import _scope_loans
    n = _scope_loans(BookLoan.query).filter(BookLoan.status == 'Borrowed', BookLoan.due_date < today).count()
    if not n:
        return None
    return {'key': 'library', 'count': n, 'title': 'Library books overdue',
            'sub': 'Remind the borrowers', 'screen': 'LibLoans', 'params': {'url': '/library/loans?status=Overdue'}}


def _pulse_applicants(today):
    if not allowed('admissions.applicants'):
        return None
    from models.models_admissions import Applicant
    from utils.branch_scope import scope_query
    n = scope_query(Applicant.query, Applicant).filter(Applicant.status.in_(['Applied', 'Screening'])).count()
    if not n:
        return None
    return {'key': 'applicants', 'count': n, 'title': 'Applicants waiting',
            'sub': 'Applied or in screening', 'screen': 'AdmApplicants'}


@api_v1_bp.route('/staff/me/hr')
@staff_required
def staff_my_hr():
    """My own attendance, payslips and deductions — the same blocks as the
    website's My account page, each shown only with its self-service grant."""
    from utils.hr import hr_self_service
    data = hr_self_service(g.api_user, request.args.get('year', type=int),
                           request.args.get('month', type=int), request.args.get('page', 1, type=int))
    return jsonify(hr=_plain(data) if data else None)

