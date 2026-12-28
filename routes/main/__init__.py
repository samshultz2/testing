"""
Main routes for dashboard and general pages
"""
import re
from utils import timeutil
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, abort, current_app
from utils.helpers import get_active_term, get_active_session, safe_redirect
from utils.web_exports import xlsx_response, pdf_response, formula_guard
from datetime import date, timedelta
from models import (
    db, Student, ParentContact, StudentEnrollment, ClassArmAssignment, Attendance, 
    Week, ClassArm, Subject, SchoolClass
)
from utils.access_control import (
    login_required, admin_required, central_admin_required, is_admin, is_teacher,
    get_accessible_class_ids, is_sss3_form_teacher, page_can_write
)
from utils.spa import current_section_perms
from utils.audit import log_action
from utils.helpers import RELIGIONS, parse_date, FlashMessages, WAEC_SUBJECTS, STREAMS, STREAM_WAEC_SUBJECTS
from utils.search import like_term, escape_like
from sqlalchemy import extract, func, nullslast
from sqlalchemy.orm import joinedload
from urllib.parse import urlparse


def _safe_next(target, fallback):
    """Return target only if it is a same-site relative path, else fallback."""
    if target:
        parsed = urlparse(target)
        if not parsed.scheme and not parsed.netloc and target.startswith('/'):
            return target
    return fallback

main_bp = Blueprint('main', __name__)


@main_bp.before_request
def _ensure_university_schema_bound():
    """Self-heal the university-aspiration tables/columns on the bound tenant DB
    (cached per engine, so a no-op after the first request). Keeps the student
    form, aspiration APIs and bulk assign working on DBs that predate the feature."""
    try:
        from utils.university_schema import ensure_university_schema
        ensure_university_schema()
    except Exception:
        pass




# Selectable dashboard widgets: (key, label, category, default-on).
DASHBOARD_WIDGETS = [
    ('exec_summary', 'Executive summary — one-glance KPIs', 'Overview', True),
    ('insights', 'Needs attention — prioritized alerts', 'Overview', True),
    ('branches', 'Branch performance comparison', 'Overview', True),
    ('kpi', 'Student KPIs', 'Students', True),
    ('charts', 'Gender / Stream / Age charts', 'Students', True),
    ('class_religion', 'Class enrolment & Religion', 'Students', True),
    ('people', 'Birthdays, Recent students, Activity', 'Students', True),
    ('academic', 'Academic performance — pass rates & weak subjects', 'Academics', True),
    ('timetable', "Today's schedule — live periods", 'Academics', True),
    ('attendance_trend', 'Attendance trend', 'Academics', True),
    ('exams', 'WAEC / JAMB / Mock snapshots', 'Academics', True),
    ('finance', 'Finance — fees this term', 'Finance', True),
    ('finance_health', 'Finance health — collection rate & outstanding', 'Finance', True),
    ('sales', 'Sales — today & term', 'Finance', False),
    ('hr', 'Staff / HR', 'Operations', False),
    ('cbt', 'CBT activity', 'Academics', False),
    ('library', 'Library', 'Operations', False),
]
DASHBOARD_DEFAULTS = [k for k, _, _, d in DASHBOARD_WIDGETS if d]


# Each widget needs access to a module to be shown — a user only ever sees the
# cards whose module they're permitted to access, regardless of their saved
# widget preferences.
WIDGET_MODULE = {
    'kpi': 'students', 'charts': 'students', 'class_religion': 'students',
    'people': 'students', 'attendance_trend': 'attendance', 'academic': 'results',
    'timetable': 'timetable',
    'exams': 'external_exams', 'finance': 'finance', 'finance_health': 'finance',
    'sales': 'sales', 'hr': 'hr', 'cbt': 'cbt', 'library': 'library',
}
# Cross-module widgets span modules; their individual items/tiles self-filter by
# module permission, so the widget itself is available to every signed-in user.
_CROSS_MODULE_WIDGETS = {'insights', 'exec_summary'}
# Central-only widgets: shown solely to users who see across every branch.
_CENTRAL_WIDGETS = {'branches'}

# Reorderable/favouritable dashboard *blocks* — the visual sections a user can
# arrange, favourite and refresh independently. Each maps to the enabled widget
# key(s) that gate it ('crossmodule' shows if any cross-module KPI is enabled).
# The fixed chrome (hero, announcements, teacher classes, quick actions) is not
# part of this and always renders in place.
DASHBOARD_BLOCKS = [
    ('exec_summary', ('exec_summary',)),
    ('insights', ('insights',)),
    ('branches', ('branches',)),
    ('kpi', ('kpi',)),
    ('academic', ('academic',)),
    ('timetable', ('timetable',)),
    ('finance_health', ('finance_health',)),
    ('crossmodule', ('finance', 'sales', 'hr', 'cbt', 'library')),
    ('exams', ('exams',)),
    ('charts', ('charts',)),
    ('attendance_trend', ('attendance_trend',)),
    ('class_religion', ('class_religion',)),
    ('people', ('people',)),
]
DASHBOARD_BLOCK_IDS = [b for b, _ in DASHBOARD_BLOCKS]
_BLOCK_GATES = dict(DASHBOARD_BLOCKS)


def _block_permitted(block_id):
    """True if the user may see a dashboard block — i.e. any of its gating
    widgets is permitted. Guards both the render and the per-widget endpoint so
    a user can never fetch a slice for a module they can't access."""
    gates = _BLOCK_GATES.get(block_id)
    if not gates:
        return False
    perm = permitted_widgets()
    return any(g in perm for g in gates)


def _dashboard_layout():
    """The user's saved block order + favourites, sanitised to known blocks.
    Unknown/removed ids are dropped; any block missing from a saved order is
    appended in canonical order so new blocks always appear."""
    from utils.access_control import get_current_user
    order = favorites = None
    try:
        u = get_current_user()
        if u is not None:
            order = u.dashboard_order
            favorites = u.dashboard_favorites
    except Exception:
        pass
    if order is None:
        order = session.get('dashboard_order')
    if favorites is None:
        favorites = session.get('dashboard_favorites')
    order = [b for b in (order or []) if b in DASHBOARD_BLOCK_IDS]
    order += [b for b in DASHBOARD_BLOCK_IDS if b not in order]
    favorites = [b for b in (favorites or []) if b in DASHBOARD_BLOCK_IDS]
    return {'order': order, 'favorites': favorites, 'blocks': DASHBOARD_BLOCK_IDS}


def permitted_widgets():
    """Widget keys the current user is allowed to see (by module permission).
    Cross-module widgets (e.g. the Needs-Attention panel) are always permitted;
    their contents self-filter per contributing module."""
    from utils.access_control import can_access_module
    from utils.branch_scope import is_central
    perm = ({k for k in WIDGET_MODULE if can_access_module(WIDGET_MODULE[k])}
            | set(_CROSS_MODULE_WIDGETS))
    if is_central():
        perm |= set(_CENTRAL_WIDGETS)
    return perm


def enabled_widgets():
    """Widget keys enabled for the user: their preference ∩ what they may see."""
    from utils.access_control import get_current_user
    chosen = None
    try:
        user = get_current_user()
        if user and user.dashboard_widgets is not None:
            chosen = set(user.dashboard_widgets)
    except Exception:
        chosen = None
    if chosen is None:
        sp = session.get('dashboard_prefs')
        chosen = set(sp) if sp is not None else set(DASHBOARD_DEFAULTS)
    # Never show a card the user has no permission for.
    return chosen & permitted_widgets()








def _ser_student_brief(s):
    return {'id': s.id, 'student_id': s.student_id, 'full_name': s.full_name,
            'gender': s.gender, 'url': url_for('main.view_student', student_id=s.id)}




def _dashboard_urls():
    """Server-resolved link targets so the React dashboard never hardcodes paths."""
    return {
        'customize': url_for('main.dashboard_customize'),
        'save_layout': url_for('main.api_dashboard_widgets'),
        'widget_data': url_for('main.api_dashboard_widget', block_id='__BLOCK__'),
        'week_grid': url_for('attendance.week_grid'),
        'bulk_entry': url_for('subjects.bulk_entry'),
        'students_list': url_for('main.students_list'),
        'audit_log': url_for('main.audit_log'),
        'add_student': url_for('main.add_student'),
        'scores_entry': url_for('subjects.scores_entry'),
        'scan_waec': url_for('results.scan_waec'),
        'analytics_hub': url_for('results.analytics_hub'),
        'readiness': url_for('results.readiness'),
        'jamb_list': url_for('results.jamb_list'),
        'waec_list': url_for('results.waec_list'),
        'mock_index': url_for('mock_jamb.index'),
        'classes_list': url_for('academics.classes_list'),
        'weekly_summary': url_for('attendance.weekly_summary'),
        'mark_attendance': url_for('attendance.attendance_app', tab='mark'),
        'record_payment': url_for('finance.record_payment'),
        'defaulters': url_for('finance.defaulters'),
        'finance_overview': url_for('finance.dashboard'),
        'finance_collections': url_for('finance.collections'),
        'institution_analytics': url_for('subjects.institution_analytics'),
        'new_sale': url_for('sales.new_sale'),
        'send_message': url_for('comms.compose'),
        'timetable_view': url_for('timetable.index'),
        'timetable_mine': url_for('timetable.my_timetable'),
    }


def _quick_actions():
    """Permission-aware dashboard shortcuts. Each role only sees actions it can
    actually perform — a bursar gets Record Payment / Defaulters, a teacher gets
    Mark Attendance / Enter Scores — so nobody is shown a button that 403s on
    click. Write actions are suppressed for view-only users."""
    from utils.access_control import can_access_module, module_level, is_read_only
    u = _dashboard_urls()
    read_only = is_read_only()

    def can_edit(mod):
        return module_level(mod) == 'edit' and not read_only

    acts = []
    if can_edit('students'):
        acts.append(('Add Student', 'fa-user-plus', u['add_student'], 'btn-primary'))
    if can_edit('attendance'):
        acts.append(('Mark Attendance', 'fa-clipboard-check', u['mark_attendance'], 'btn-success'))
    if can_edit('results'):
        acts.append(('Enter Scores', 'fa-edit', u['scores_entry'], 'btn-info'))
    if can_edit('finance'):
        acts.append(('Record Payment', 'fa-cash-register', u['record_payment'], 'btn-primary'))
    if can_access_module('finance'):
        acts.append(('Defaulters', 'fa-user-clock', u['defaulters'], 'btn-outline'))
    if can_edit('sales'):
        acts.append(('New Sale', 'fa-cart-plus', u['new_sale'], 'btn-secondary'))
    if can_edit('communication'):
        acts.append(('Send Message', 'fa-paper-plane', u['send_message'], 'btn-secondary'))
    if can_access_module('external_exams'):
        acts.append(('Scan Result', 'fa-camera', u['scan_waec'], 'btn-secondary'))
    if can_access_module('results') or can_access_module('external_exams'):
        acts.append(('Analytics', 'fa-chart-pie', u['analytics_hub'], 'btn-outline'))
    if can_access_module('external_exams'):
        acts.append(('Readiness', 'fa-clipboard-check', u['readiness'], 'btn-outline'))
    return [{'label': l, 'icon': i, 'url': url, 'tone': t} for (l, i, url, t) in acts]


# Modules whose presence means the academic dashboard has something to show.
_ACADEMIC_MODULES = ('students', 'attendance', 'results', 'external_exams',
                     'academics', 'admissions', 'cbt', 'timetable', 'promotion', 'events')


def _home_focus():
    """Role-aware landing hint for the React dashboard. A finance-only staffer
    (e.g. a bursar with no academic modules) gets a finance-first home with a
    prominent shortcut into the Finance workspace, instead of an empty academic
    grid. `/` itself still renders for everyone (it's the common home)."""
    from utils.access_control import is_admin, can_access_module
    if is_admin():
        return None
    if can_access_module('finance') and not any(can_access_module(m) for m in _ACADEMIC_MODULES):
        return 'finance'
    return None


def _floats(d):
    """Coerce a dict of numeric values to JSON-safe floats (e.g. Decimals)."""
    return None if d is None else {k: float(v) for k, v in d.items()}


def dashboard_payload():
    """Assemble all dashboard widget data as a JSON-serialisable dict.

    Cross-module widgets are computed only when enabled (preference ∩ module
    permission), so a user never receives data for a module they can't access.
    Student/attendance helpers are branch- or teacher-scoped internally. The
    genuinely expensive metrics are memoised via ``_dash_cached`` (see below),
    which is invalidated on data changes by ``query_cache.bump('dash')``."""
    active_session = get_active_session()
    active_term = get_active_term()
    enabled_set = enabled_widgets()
    permitted_set = permitted_widgets()
    enabled = sorted(enabled_set)
    tscope = _teacher_scope()   # teacher: limit student stats to their classes

    active_enrollments, total_classes, class_stats = _dash_class_stats(active_term, tscope)
    birthdays_today, birthdays_week = _dash_birthdays(tscope)
    bd_classes = current_class_map([x.id for x in list(birthdays_today) + list(birthdays_week)])
    recent_students = _student_scope(
        Student.query.filter_by(is_active=True), tscope).order_by(
        Student.created_at.desc()).limit(5).all()
    recent_activity = _dash_recent_activity()
    announcements = _dash_announcements()
    _ann_mine = {}
    try:
        from utils.announcements import my_replies
        _ann_mine = my_replies([a.id for a in announcements if a.reply_kind], 'staff', user_id=session.get('user_id'))
    except Exception:
        db.session.rollback()
    # Which of these the viewer has already acknowledged (for needs_ack notices).
    _acked_ann_ids = set()
    _ann_ack_ids = [a.id for a in announcements if a.needs_ack]
    if _ann_ack_ids:
        from models import AnnouncementAck
        from utils.access_control import get_current_user
        _u = get_current_user()
        if _u is not None:
            _acked_ann_ids = {r[0] for r in db.session.query(AnnouncementAck.announcement_id)
                              .filter(AnnouncementAck.user_id == _u.id,
                                      AnnouncementAck.announcement_id.in_(_ann_ack_ids)).all()}
    sales = _dash_sales(active_term) if 'sales' in enabled else None

    from utils.access_control import can_access_module
    tcs = _teacher_today(active_term, tscope)
    teacher_classes = None if tcs is None else [
        {**c,
         'mark_url': url_for('attendance.attendance_app', term_id=active_term.id,
                             assignment_id=c['id'], tab='mark'),
         'week_url': url_for('attendance.attendance_app', term_id=active_term.id,
                             assignment_id=c['id'], tab='week')}
        for c in tcs]

    user = session.get('user')
    return dict(
        today=timeutil.today().isoformat(),
        user_name=(user.split()[0] if user else ''),
        active_session={'id': active_session.id, 'name': active_session.name} if active_session else None,
        active_term={'id': active_term.id, 'name': active_term.name} if active_term else None,
        enabled=enabled,
        permitted=sorted(permitted_set),
        widget_catalog=[{'key': k, 'label': label, 'group': cat,
                         'permitted': k in permitted_set, 'enabled': k in enabled_set}
                        for k, label, cat, _ in DASHBOARD_WIDGETS],
        announcements=[{**_ann_public(a, _ann_mine), 'title': a.title, 'body': a.body, 'category': a.category,
                        'is_pinned': bool(a.is_pinned), 'needs_ack': bool(a.needs_ack),
                        'acked': a.id in _acked_ann_ids,
                        'ack_url': url_for('comms.ack_announcement', ann_id=a.id),
                        'reply_url': url_for('comms.announcement_reply', ann_id=a.id),
                        'attachment': _ann_attachment(a.attachment_id)}
                       for a in announcements],
        recent_students=[_ser_student_brief(s) for s in recent_students],
        active_enrollments=active_enrollments,
        total_classes=total_classes,
        class_stats=class_stats,
        attendance_stats=_dash_attendance_stats(active_term, tscope),
        headline_kpis=_dash_headline_kpis(active_term, active_session, tscope),
        birthdays_today=[_ser_birthday(s, bd_classes) for s in birthdays_today],
        birthdays_week=[_ser_birthday(s, bd_classes) for s in birthdays_week],
        age_distribution=_dash_age_distribution(tscope),
        religion_stats=_dash_religion_stats(tscope),
        total_subjects=Subject.query.filter_by(is_active=True).count(),
        total_school_classes=SchoolClass.query.filter_by(is_active=True).count(),
        stream_dist=_dash_stream_distribution(tscope),
        jamb_snapshot=_dash_jamb_snapshot(tscope) if 'exams' in enabled else None,
        waec_snapshot=_dash_waec_snapshot(tscope) if 'exams' in enabled else None,
        mock_snapshot=_dash_mock_snapshot(tscope) if 'exams' in enabled else None,
        attendance_trend=_dash_attendance_trend(active_term, tscope) if 'attendance_trend' in enabled else [],
        recent_activity=[{'action': a.action, 'detail': a.detail, 'user': a.user,
                          'created_at': a.created_at.strftime('%d %b %H:%M') if a.created_at else ''}
                         for a in recent_activity],
        # Decision blocks (computed only when enabled + permitted).
        exec_summary=_dash_exec_summary(active_term, tscope) if 'exec_summary' in enabled else [],
        academic=_dash_academic(active_term, tscope) if 'academic' in enabled else None,
        timetable_today=_dash_timetable_today(active_term, tscope) if 'timetable' in enabled else None,
        finance_health=_dash_finance_health(active_term) if 'finance_health' in enabled else None,
        # Cross-module widgets (computed only when enabled).
        finance_stat=_floats(_dash_finance(active_term)) if 'finance' in enabled else None,
        sales_stat=({**sales, 'today': float(sales['today'])} if sales else None),
        hr_stat=_dash_hr() if 'hr' in enabled else None,
        cbt_stat=_dash_cbt() if 'cbt' in enabled else None,
        library_stat=_dash_library() if 'library' in enabled else None,
        teacher_classes=teacher_classes,
        insights=_dash_insights(active_term, tscope) if 'insights' in enabled else [],
        branch_comparison=_dash_branch_comparison(active_term) if 'branches' in enabled else None,
        layout=_dashboard_layout(),
        can_results=can_access_module('results'),
        quick_actions=_quick_actions(),
        home_focus=_home_focus(),
        urls=_dashboard_urls(),
        **_dash_student_counts(tscope)
    )


def _teacher_today(active_term, tscope):
    """For a teacher, their classes in the active term with per-class quick
    actions (mark attendance, mark a week). None for admins / non-teachers."""
    if tscope is None or not active_term:
        return None
    aidset = set(tscope[0])
    if not aidset:
        return []
    rows = []
    for a in (ClassArmAssignment.query
              .filter(ClassArmAssignment.id.in_(aidset),
                      ClassArmAssignment.term_id == active_term.id).all()):
        rows.append({
            'id': a.id,
            'name': a.display_name,
            'count': StudentEnrollment.query.filter_by(
                class_arm_assignment_id=a.id, is_active=True).count(),
        })
    rows.sort(key=lambda r: r['name'])
    return rows






def _dash_finance(active_term):
    """Fees collected/expenses/net for the active term (branch-scoped)."""
    if not active_term:
        return None
    try:
        from utils.branch_scope import scope_query
        from models import FeePayment
        from models.models_finance import Expense
        payments = scope_query(
            FeePayment.query.filter_by(term_id=active_term.id), FeePayment).all()
        collected = sum(p.amount for p in payments)
        today = timeutil.today()
        collected_today = sum(p.amount for p in payments
                              if getattr(p, 'payment_date', None) == today)
        expenses = sum(e.amount for e in scope_query(
            Expense.query.filter_by(term_id=active_term.id), Expense).all())
        return {'collected': collected, 'collected_today': collected_today,
                'expenses': expenses, 'net': collected - expenses}
    except Exception:
        return None


def _dash_academic(active_term, tscope=None):
    """Internal academic-performance snapshot for the active term — the grades
    quality an educator actually steers on: pass/distinction rates, completion,
    average by section, the subjects failing most students, the at-risk count and
    the top evidence-based recommendations. Powered by the cached org-analytics
    engine and scoped to the caller's classes (admins see the whole school)."""
    if not active_term:
        return None
    try:
        from utils.access_control import is_admin
        from utils.branch_scope import filter_classes_for_user
        from utils.results_analytics_org import org_analytics
        if is_admin():
            allowed_ids = None
        else:
            asgs = filter_classes_for_user(
                ClassArmAssignment.query.filter_by(term_id=active_term.id).all())
            allowed_ids = {a.id for a in asgs}
            if not allowed_ids:
                return None
        data = org_analytics(active_term.id, 'school', None, allowed_ids)
        s = (data or {}).get('summary') or {}
        if not s or not s.get('assessed'):
            return None
        return {
            'summary': {k: s.get(k) for k in (
                'class_average', 'pass_rate', 'fail_rate', 'distinction_rate',
                'completion', 'assessed', 'students', 'subjects_count', 'pass_mark',
                'distinction_mark', 'top_student')},
            'scope_label': data.get('scope_label') or 'Whole school',
            'unit_kind': data.get('unit_kind') or 'Section',
            'sections': [{'label': u['label'], 'average': u['average'],
                          'pass_rate': u['pass_rate'], 'students': u['students']}
                         for u in (data.get('units') or [])[:8]],
            'weak_subjects': [{'name': x['name'], 'average': x['average'],
                               'pass_rate': x['pass_rate'], 'entries': x.get('entries', 0)}
                              for x in (data.get('subjects') or [])[:6]],
            'intervention_count': len(data.get('intervention') or []),
            'recommendations': [{'tone': r.get('tone'), 'title': r.get('title'),
                                 'text': r.get('text')}
                                for r in (data.get('recommendations') or [])[:3]],
            # Cross-term view: subjects that are challenging over the whole
            # session, not just this term. Whole-school only (teacher scope maps
            # to term-specific assignment ids that don't carry across terms), and
            # cached since it fans out across every term of the session.
            'chronic_subjects': (
                _dash_cached(f'chronic:t{active_term.id}', 600,
                             lambda: _dash_chronic_subjects(active_term))
                if allowed_ids is None else []),
        }
    except Exception:
        return None


def _dash_chronic_subjects(active_term):
    """Subjects that are *historically* challenging — below a healthy pass rate
    averaged across the session's terms, not just a single bad term. Surfacing
    these lets leadership steer academic health (e.g. a perennially weak
    Mathematics or Physics) before external exams, rather than reacting to one
    term's dip. Whole-school scope; org_analytics is cached per term so the
    fan-out is cheap after the first load."""
    try:
        from models import db, Term
        from utils.results_analytics_org import org_analytics
        term = db.session.get(Term, active_term.id)
        if not term or not term.session_id:
            return []
        terms = Term.query.filter_by(session_id=term.session_id).order_by(Term.term_number).all()
        agg = {}   # subject name -> per-term pass rates (only terms with entries)
        for t in terms:
            data = org_analytics(t.id, 'school', None, None)
            for s in (data or {}).get('subjects') or []:
                if not s.get('entries'):
                    continue
                agg.setdefault(s['name'], []).append(round(s.get('pass_rate') or 0, 1))
        out = []
        for name, rates in agg.items():
            if len(rates) < 2:            # need history to call it "historical"
                continue
            mean = round(sum(rates) / len(rates), 1)
            if mean < 60:                 # persistently sub-60% pass rate
                out.append({'name': name, 'mean_pass': mean,
                            'terms': len(rates), 'spark': rates})
        out.sort(key=lambda x: x['mean_pass'])
        return out[:5]
    except Exception:
        return []


def _dash_finance_health(active_term):
    """Fee-collection health for the active term — the bursar/MBA view: expected
    vs collected, collection rate, outstanding and the defaulter count, plus a
    collection trend. Reuses the same maths as the Defaulters and Collections
    pages, branch-scoped, so it agrees with those reports."""
    if not active_term:
        return None
    try:
        from utils.finance import defaulters_summary, collection_trend
        fin = _dash_finance(active_term) or {}
        collected = float(fin.get('collected') or 0)
        expenses = float(fin.get('expenses') or 0)
        deff = defaulters_summary(active_term.id) or {'count': 0, 'balance': 0.0}
        outstanding = float(deff.get('balance') or 0)
        expected = collected + outstanding
        rate = round(collected / expected * 100, 1) if expected > 0 else None
        trend = [{'label': t['label'], 'amount': float(t['amount'])}
                 for t in (collection_trend(active_term.id, weeks=12) or [])]
        return {
            'expected': round(expected, 2), 'collected': round(collected, 2),
            'outstanding': round(outstanding, 2), 'collection_rate': rate,
            'defaulter_count': int(deff.get('count') or 0),
            'expenses': round(expenses, 2), 'net': round(collected - expenses, 2),
            'collected_today': float(fin.get('collected_today') or 0),
            'trend': trend,
        }
    except Exception:
        return None


def _rate_tone(v):
    """Traffic-light tone for a 0-100 rate KPI (green ≥75, amber ≥50, red below)."""
    if v is None:
        return 'blue'
    return 'green' if v >= 75 else 'amber' if v >= 50 else 'red'


def _short_money(v):
    """Compact naira for a KPI tile (mirrors the React nairaShort filter)."""
    v = float(v or 0)
    a = abs(v)
    sign = '-' if v < 0 else ''
    if a >= 1e6:
        return f"{sign}₦{a / 1e6:.2f}M"
    if a >= 1e3:
        return f"{sign}₦{a / 1e3:.1f}k"
    return f"{sign}₦{round(a):,}"


def _dash_exec_summary(active_term, tscope=None):
    """A one-glance executive KPI strip spanning students, attendance, academics,
    finance and exams. Every tile self-filters by module permission, so a user
    only ever sees the headline numbers for modules they may access — a teacher
    never sees fee collection, a bursar never sees the pass rate."""
    from utils.access_control import can_access_module
    tiles = []

    def add(module, **t):
        t['module'] = module
        tiles.append(t)

    if can_access_module('students'):
        counts = _dash_student_counts(tscope)
        delta = ({'dir': 'up', 'text': f"+{counts['new_students_month']} this month"}
                 if counts['new_students_month'] else None)
        add('students', key='students', icon='fa-users', label='Students',
            value=counts['total_students'], tone='blue',
            sub=f"{counts['male_students']}M · {counts['female_students']}F", delta=delta)

    if can_access_module('attendance') and active_term:
        ast = _dash_attendance_stats(active_term, tscope) or {}
        today = ast.get('today_percentage')
        term = ast.get('term_average')
        delta = None
        if today and term:
            diff = round(today - term, 1)
            delta = {'dir': 'up' if diff > 0 else 'down' if diff < 0 else 'flat',
                     'text': f"{'+' if diff > 0 else ''}{diff} pp vs term"}
        add('attendance', key='attendance', icon='fa-user-check', label='Attendance today',
            value=(f"{today}%" if today is not None else '—'), tone=_rate_tone(today),
            sub=(f"term avg {term}%" if term else 'today'), delta=delta)

    if can_access_module('results') and active_term:
        acad = _dash_academic(active_term, tscope)
        if acad and acad.get('summary'):
            s = acad['summary']
            add('results', key='pass_rate', icon='fa-graduation-cap', label='Pass rate',
                value=f"{s['pass_rate']}%", tone=_rate_tone(s['pass_rate']),
                sub=f"avg {s['class_average']} · {s['distinction_rate']}% distinction")

    if can_access_module('finance') and active_term:
        fh = _dash_finance_health(active_term)
        if fh and fh.get('collection_rate') is not None:
            add('finance', key='collection', icon='fa-coins', label='Fee collection',
                value=f"{fh['collection_rate']}%", tone=_rate_tone(fh['collection_rate']),
                sub=f"{_short_money(fh['collected'])} of {_short_money(fh['expected'])}")
        elif fh:
            add('finance', key='collection', icon='fa-coins', label='Fees collected',
                value=_short_money(fh['collected']), tone='green', sub='this term')

    if can_access_module('external_exams'):
        snap = _dash_jamb_snapshot(tscope)
        if snap:
            add('external_exams', key='jamb', icon='fa-file-contract', label='JAMB mean',
                value=snap.get('mean'), tone='purple',
                sub=f"≥200: {snap.get('above_200_pct', 0)}% ({snap.get('count', 0)})")

    if can_access_module('hr'):
        hr = _dash_hr()
        if hr:
            # Once staff have started marking attendance today, lead with it —
            # who's absent is more actionable than a static headcount. Absences
            # show as a red trend chip; a fully-present day shows green.
            att = hr.get('att') or {}
            if att.get('marked'):
                absent = att.get('absent', 0)
                sub = f"{att.get('present', 0)} present · {att.get('late', 0)} late today"
                delta = ({'dir': 'down', 'text': f"{absent} absent today"} if absent
                         else {'dir': 'up', 'text': 'all present today'})
            else:
                sub, delta = f"{hr['teaching']} teaching", None
            add('hr', key='staff', icon='fa-id-badge', label='Staff',
                value=hr['total'], tone='teal', sub=sub, delta=delta)

    return tiles


def _dash_sales(active_term):
    """Sales totals today and (active term window) — branch-scoped."""
    try:
        from utils.branch_scope import scope_query
        from models import Sale
        today = timeutil.today()
        rows = scope_query(Sale.query, Sale).all()
        today_total = sum(s.total for s in rows if getattr(s, 'created_at', None)
                          and s.created_at.date() == today)
        return {'today': today_total, 'count_today': sum(
            1 for s in rows if getattr(s, 'created_at', None) and s.created_at.date() == today)}
    except Exception:
        return None


def _dash_hr():
    """Active staff headcount + today's attendance snapshot (present/late/absent),
    scoped to the staff the viewer can see. `att['marked']` is how many of them
    have a record today, so the widget can tell "nobody's clocked in yet" apart
    from "everyone present"."""
    try:
        from utils.branch_scope import scope_query
        from models import StaffMember
        try:
            from utils.hr_schema import ensure_hr_schema
            ensure_hr_schema()   # StaffAttendance query below selects clock_out
        except Exception:
            pass
        rows = scope_query(StaffMember.query.filter_by(is_active=True), StaffMember).all()
        total = len(rows)
        teaching = sum(1 for s in rows if (getattr(s, 'staff_type', '') or '').lower().startswith('teach'))
        att = {'present': 0, 'late': 0, 'absent': 0, 'marked': 0}
        try:
            from models.models_hr import StaffAttendance
            ids = {s.id for s in rows}
            if ids:
                todays = StaffAttendance.query.filter(
                    StaffAttendance.date == timeutil.today(),
                    StaffAttendance.staff_id.in_(ids)).all()
                att['marked'] = len(todays)
                att['present'] = sum(1 for a in todays if a.status == 'Present')
                att['late'] = sum(1 for a in todays if a.status == 'Late')
                att['absent'] = sum(1 for a in todays if a.status == 'Absent')
        except Exception:
            pass
        return {'total': total, 'teaching': teaching, 'att': att}
    except Exception:
        return None


def _dash_timetable_today(active_term, tscope):
    """A glance at today's live schedule: which period is in session now, how
    many classes are in it, what's next, and the day's period ladder. Branch-
    and teacher-scoped (a teacher sees their own lessons). Returns None when the
    timetable is empty so the block simply doesn't render."""
    try:
        from models.models.timetable import TimetableSlot, ClassTimetable
        from models import ClassArmAssignment, local_now
        from utils.branch_scope import scope_query
        from collections import Counter
        dow = timeutil.today().weekday()          # Mon=0 .. Sun=6
        slots = TimetableSlot.query.filter_by(is_active=True).order_by(
            TimetableSlot.start_time).all()
        if not slots:
            return None
        q = (ClassTimetable.query
             .join(ClassArmAssignment,
                   ClassTimetable.class_arm_assignment_id == ClassArmAssignment.id)
             .filter(ClassTimetable.is_active.is_(True),
                     ClassTimetable.day_of_week == dow))
        if active_term:
            q = q.filter(ClassArmAssignment.term_id == active_term.id)
        q = scope_query(q, ClassArmAssignment)
        if tscope is not None:
            aidset = set(tscope[0])
            entries = (q.filter(ClassTimetable.class_arm_assignment_id.in_(aidset)).all()
                       if aidset else [])
        else:
            entries = q.all()
        # Lessons per slot (breaks have no subject, so they don't count as classes).
        per_slot = Counter(e.slot_id for e in entries if e.subject_id)
        now_t = local_now().time()
        ladder, current_id, next_id = [], None, None
        for s in slots:
            state = 'past'
            if s.start_time <= now_t < s.end_time:
                state, current_id = 'now', s.id
            elif now_t < s.start_time:
                state = 'upcoming'
                if next_id is None:
                    next_id = s.id
            ladder.append({'id': s.id, 'name': s.name or f'Period {s.slot_number}',
                           'start': s.start_time.strftime('%H:%M'),
                           'end': s.end_time.strftime('%H:%M'),
                           'is_break': bool(s.is_break),
                           'classes': per_slot.get(s.id, 0), 'state': state})
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        by_id = {l['id']: l for l in ladder}
        return {
            'day': days[dow] if 0 <= dow < 7 else '',
            'in_session': per_slot.get(current_id, 0) if current_id else 0,
            'current_slot': by_id.get(current_id),
            'next_slot': by_id.get(next_id),
            'total_today': int(sum(per_slot.values())),
            'slots': ladder,
            'has_data': bool(entries),
        }
    except Exception:
        return None


def _dash_timetable_slot(active_term, tscope, slot_id):
    """Per-period drill-down for the day glance: for one slot on today's weekday,
    the subject and teacher each class arm has. Branch/teacher-scoped exactly like
    _dash_timetable_today. Returns None on a bad slot / error."""
    try:
        from models.models.timetable import TimetableSlot, ClassTimetable
        from models import ClassArmAssignment, Subject
        from utils.branch_scope import scope_query
        slot = TimetableSlot.query.filter_by(id=slot_id, is_active=True).first()
        if not slot:
            return None
        dow = timeutil.today().weekday()
        q = (ClassTimetable.query
             .join(ClassArmAssignment,
                   ClassTimetable.class_arm_assignment_id == ClassArmAssignment.id)
             .filter(ClassTimetable.is_active.is_(True),
                     ClassTimetable.day_of_week == dow,
                     ClassTimetable.slot_id == slot_id,
                     ClassTimetable.subject_id.isnot(None)))
        if active_term:
            q = q.filter(ClassArmAssignment.term_id == active_term.id)
        q = scope_query(q, ClassArmAssignment)
        if tscope is not None:
            aidset = set(tscope[0])
            entries = (q.filter(ClassTimetable.class_arm_assignment_id.in_(aidset)).all()
                       if aidset else [])
        else:
            entries = q.all()
        subj_ids = {e.subject_id for e in entries if e.subject_id}
        subjects = {s.id: s.name for s in
                    Subject.query.filter(Subject.id.in_(subj_ids or [-1])).all()}
        aa_ids = {e.class_arm_assignment_id for e in entries}
        arms = {a.id: a.display_name for a in
                ClassArmAssignment.query.filter(ClassArmAssignment.id.in_(aa_ids or [-1])).all()}
        rows = [{
            'class_arm': arms.get(e.class_arm_assignment_id, '—'),
            'subject': subjects.get(e.subject_id, '—'),
            'teacher': (e.teacher_name or '').strip() or 'Unassigned',
            'room': (e.room or '').strip(),
        } for e in entries]
        rows.sort(key=lambda r: r['class_arm'])
        return {
            'slot': {'id': slot.id, 'name': slot.name or f'Period {slot.slot_number}',
                     'start': slot.start_time.strftime('%H:%M'),
                     'end': slot.end_time.strftime('%H:%M')},
            'rows': rows,
        }
    except Exception:
        return None


def _dash_cbt():
    """CBT exam + attempt counts (branch-scoped on the attempt's student)."""
    try:
        from models import CBTExam
        from models.models_cbt import CBTAttempt
        published = CBTExam.query.filter_by(is_published=True).count()
        attempts = CBTAttempt.query.count()
        return {'published': published, 'attempts': attempts}
    except Exception:
        return None


def _dash_library():
    """Library books + active/overdue loans."""
    try:
        from models import Book, BookLoan
        books = Book.query.count()
        active = BookLoan.query.filter_by(returned_at=None).count() if hasattr(BookLoan, 'returned_at') else 0
        return {'books': books, 'on_loan': active}
    except Exception:
        return None


def _dash_cached(key, ttl, fn):
    """Memoize an expensive dashboard metric. The key is namespaced by branch
    context (so a branch view never reads another branch's numbers) AND by a
    per-tenant version token that ``query_cache.bump('dash')`` advances on data
    changes — so a write invalidates these numbers immediately instead of waiting
    out the TTL. Prefers Redis when available (fast, shared across workers, and
    self-expiring so the versioned keys don't accumulate); falls back to the
    AnalyticsCache DB table (also shared across workers) when there's no Redis.
    Any cache failure degrades to computing directly."""
    from utils import query_cache, cache as _cache
    scope = session.get('view_branch_id') or session.get('branch_id') or 'all'
    name = f'{key}:b{scope}'
    # Redis path: query_cache.cached adds the tenant namespace + version + TTL.
    # (AnalyticsCache is per-tenant DB, but Redis is shared by every school, so
    #  the tenant namespace is essential there to avoid cross-tenant collisions.)
    if _cache.enabled():
        return query_cache.cached('dash', name, ttl, fn)
    # DB fallback — embed the version so a bump invalidates here too.
    from models import AnalyticsCache
    ck = f'dash:{name}:v{query_cache.version("dash")}'
    try:
        hit = AnalyticsCache.get(ck)
        if hit is not None:
            return hit
    except Exception:
        pass
    val = fn()
    try:
        AnalyticsCache.set(ck, val, ttl)
    except Exception:
        try:
            db.session.rollback()
        except Exception:
            pass
    return val


_SEVERITY_RANK = {'high': 0, 'medium': 1, 'low': 2}


def _dash_insights(active_term, tscope):
    """The Needs-Attention panel: a prioritized, permission-scoped list of items
    that call for action, each deep-linking to the module that resolves it.
    Every source is best-effort — a failing or absent module simply drops its
    item instead of breaking the panel. Student-based signals respect teacher
    scope; the expensive fee scan is cached briefly."""
    from utils.access_control import can_access_module
    items = []

    def add(key, severity, icon, title, detail, url, action=None):
        # `action` is an optional secondary CTA rendered as a button beside the
        # row's deep-link (e.g. "Send reminder" on the fee-defaulters item), so
        # an admin can act on the problem without first navigating away.
        items.append({'key': key, 'severity': severity, 'icon': icon,
                      'title': title, 'detail': detail, 'url': url,
                      'action': action})

    # Attendance — open interventions needing follow-up.
    if can_access_module('attendance'):
        try:
            from models.models_attendance_intervention import AttendanceIntervention
            from utils.branch_scope import scope_query
            q = scope_query(
                AttendanceIntervention.query
                .join(Student, AttendanceIntervention.student_id == Student.id)
                .filter(AttendanceIntervention.status.in_(['Open', 'In progress', 'Escalated'])),
                Student)
            if tscope is not None:
                sids = set(tscope[1])
                n = q.filter(AttendanceIntervention.student_id.in_(sids)).count() if sids else 0
            else:
                n = q.count()
            if n:
                add('interventions', 'high', 'fa-triangle-exclamation',
                    f'{n} attendance intervention{"s" if n != 1 else ""} open',
                    'Students flagged for low attendance need follow-up.',
                    url_for('attendance.attendance_app', tab='interventions'))
        except Exception:
            pass

    # Finance — outstanding fees (defaulters). Cached: the scan touches every
    # active enrolment, so recomputing it on every dashboard load would be waste.
    if can_access_module('finance') and active_term and tscope is None:
        try:
            from utils.finance import defaulters_summary
            summ = _dash_cached(f'defaulters:t{active_term.id}', 300,
                                lambda: defaulters_summary(active_term.id))
        except Exception:
            summ = None
        try:
            if summ and summ.get('count'):
                bal = summ.get('balance') or 0
                # Offer a one-click bulk reminder when the user can send comms —
                # the composer opens pre-scoped to fee defaulters (Fee Reminder
                # template auto-selected), turning "see the problem" into "act".
                action = None
                if can_access_module('communication'):
                    action = {'label': 'Send reminder', 'icon': 'fa-paper-plane',
                              'url': url_for('comms.compose', audience='defaulters')}
                add('defaulters', 'high', 'fa-coins',
                    f'{summ["count"]} student{"s" if summ["count"] != 1 else ""} owe fees',
                    f'₦{bal:,.0f} outstanding this term.',
                    url_for('finance.defaulters', term_id=active_term.id),
                    action=action)
        except Exception:
            pass

    # Library — overdue loans.
    if can_access_module('library'):
        try:
            from utils.library_notify import _overdue_total
            n = _overdue_total(timeutil.today())
            if n:
                add('library_overdue', 'medium', 'fa-book',
                    f'{n} library book{"s" if n != 1 else ""} overdue',
                    'Borrowed past the due date — send reminders or follow up.',
                    url_for('library.loans') + '?status=Overdue')
        except Exception:
            pass

    # Sales & Inventory — products at/below their reorder level.
    if can_access_module('sales'):
        try:
            from models import Product
            from utils.branch_scope import scope_query
            prods = scope_query(Product.query.filter_by(is_active=True), Product).all()
            low = [p for p in prods if p.low_stock]
            out = [p for p in prods if p.out_of_stock]
            if low:
                n_out = len(out)
                add('low_stock', 'medium' if not n_out else 'high', 'fa-boxes-stacked',
                    f'{len(low)} product{"s" if len(low) != 1 else ""} low on stock',
                    (f'{n_out} out of stock. ' if n_out else '') + 'Reorder before they run out.',
                    url_for('sales.products') + '?stock=low')
            # Products expiring within 30 days (or already expired) with stock.
            today = timeutil.today()
            horizon = today + timedelta(days=30)
            exp = [p for p in prods if getattr(p, 'expiry_date', None)
                   and (p.stock_qty or 0) > 0 and p.expiry_date <= horizon]
            if exp:
                gone = sum(1 for p in exp if p.expiry_date < today)
                add('expiring', 'medium', 'fa-hourglass-end',
                    f'{len(exp)} product{"s" if len(exp) != 1 else ""} expiring soon',
                    (f'{gone} already expired. ' if gone else '') + 'Review and dispose or discount.',
                    url_for('sales.reports') + '?kind=expiry')
        except Exception:
            pass

    # Admissions — applicants awaiting a decision.
    if can_access_module('admissions'):
        try:
            from models.models_admissions import Applicant
            from utils.branch_scope import scope_query
            n = scope_query(Applicant.query.filter(
                Applicant.status.in_(['Applied', 'Screening'])), Applicant).count()
            if n:
                add('admissions', 'medium', 'fa-user-plus',
                    f'{n} admission{"s" if n != 1 else ""} awaiting decision',
                    'Applicants in screening need review.',
                    url_for('admissions.applicants') + '?status=Screening')
        except Exception:
            pass

    # HR — leave approvals pending + leave starting this week.
    if can_access_module('hr'):
        try:
            from models.models_hr import LeaveRecord, StaffMember
            from utils.branch_scope import scope_query
            pending = scope_query(LeaveRecord.query.join(
                StaffMember, LeaveRecord.staff_id == StaffMember.id)
                .filter(LeaveRecord.status == 'Pending'), StaffMember).count()
            if pending:
                add('leave_pending', 'medium', 'fa-plane-departure',
                    f'{pending} leave request{"s" if pending != 1 else ""} pending',
                    'Staff leave awaiting your approval.',
                    url_for('hr.leave_list'))
            soon = timeutil.today() + timedelta(days=7)
            upcoming = scope_query(LeaveRecord.query.join(
                StaffMember, LeaveRecord.staff_id == StaffMember.id)
                .filter(LeaveRecord.status == 'Approved',
                        LeaveRecord.start_date >= timeutil.today(),
                        LeaveRecord.start_date <= soon), StaffMember).count()
            if upcoming:
                add('leave_upcoming', 'low', 'fa-calendar-day',
                    f'{upcoming} staff on leave within a week',
                    'Plan cover for upcoming approved leave.',
                    url_for('hr.leave_list'))
        except Exception:
            pass

    # Students — incomplete profiles (no DOB or no parent contact on file).
    # Scoped exactly like the students list page itself (see _students_query),
    # not the wider dashboard tscope (which includes a teacher's *subject*
    # classes) — so the count here and what the link below shows can never
    # disagree, and a teacher never sees a number for students they can't
    # actually open.
    if can_access_module('students'):
        try:
            from utils.branch_scope import scope_query
            from utils.org_scope import scope_students
            from utils.access_control import teacher_form_student_ids
            base = scope_query(Student.query.filter_by(is_active=True), Student)
            base = base.filter(db.or_(Student.is_graduated.is_(False), Student.is_graduated.is_(None)))
            base = scope_students(base)
            tids = teacher_form_student_ids()
            if tids is not None:
                base = base.filter(Student.id.in_(tids or [-1]))
            with_contact = db.session.query(ParentContact.student_id).distinct().subquery()
            n = base.filter(db.or_(
                Student.date_of_birth.is_(None),
                ~Student.id.in_(db.session.query(with_contact.c.student_id)))).count()
            if n:
                add('incomplete', 'low', 'fa-user-pen',
                    f'{n} student profile{"s" if n != 1 else ""} incomplete',
                    'Missing date of birth or a parent contact.',
                    url_for('main.students_list') + '?incomplete=1')
        except Exception:
            pass

    items.sort(key=lambda it: _SEVERITY_RANK.get(it['severity'], 3))
    return items


def _dash_branch_comparison(active_term):
    """Per-branch scorecard for central users with more than one branch — the
    answer to "which branch is performing best?". Compares active students,
    term attendance %, and term fees collected. None for single-branch/branch-
    scoped users. Cached (cross-branch, so keyed globally + term)."""
    from utils.branch_scope import is_central
    if not is_central():
        return None
    from models import Branch
    branches = Branch.query.filter_by(is_active=True).order_by(Branch.name).all()
    if len(branches) < 2:
        return None   # nothing to compare

    def compute():
        from sqlalchemy import func, case
        from models import FeePayment
        ids = [b.id for b in branches]
        # Active, non-graduate students per branch.
        stu = dict(db.session.query(Student.branch_id, func.count(Student.id))
                   .filter(Student.is_active == True,
                           db.or_(Student.is_graduated.is_(False), Student.is_graduated.is_(None)),
                           Student.branch_id.in_(ids))
                   .group_by(Student.branch_id).all())
        fees = {}
        att = {}
        if active_term:
            fees = dict(db.session.query(FeePayment.branch_id, func.sum(FeePayment.amount))
                        .filter(FeePayment.term_id == active_term.id,
                                FeePayment.branch_id.in_(ids))
                        .group_by(FeePayment.branch_id).all())
            # Term attendance % per branch: present marks / (records * 2).
            weeks = [w.id for w in Week.query.filter_by(term_id=active_term.id).all()]
            if weeks:
                rows = (db.session.query(
                            ClassArmAssignment.branch_id,
                            func.count(Attendance.id),
                            func.sum(case((Attendance.morning_present, 1), else_=0)),
                            func.sum(case((Attendance.afternoon_present, 1), else_=0)))
                        .join(StudentEnrollment, Attendance.enrollment_id == StudentEnrollment.id)
                        .join(ClassArmAssignment,
                              StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                        .filter(Attendance.week_id.in_(weeks),
                                ClassArmAssignment.branch_id.in_(ids))
                        .group_by(ClassArmAssignment.branch_id).all())
                for bid, cnt, am, pm in rows:
                    total = (cnt or 0) * 2
                    att[bid] = round(((am or 0) + (pm or 0)) / total * 100, 1) if total else 0.0
        out = []
        for b in branches:
            out.append({'id': b.id, 'name': b.name,
                        'students': int(stu.get(b.id, 0)),
                        'attendance': float(att.get(b.id, 0.0)),
                        'fees': float(fees.get(b.id, 0.0) or 0.0)})
        return out

    tkey = active_term.id if active_term else 'none'
    return _dash_cached(f'branchcmp:t{tkey}', 300, compute)


def _dash_widget_slice(block_id):
    """Compute just one block's data — the payload subset the given block reads —
    for true per-widget refresh. Reuses the exact helpers dashboard_payload uses,
    so a refreshed block matches a full reload. Assumes the caller already
    permission-checked the block."""
    active_term = get_active_term()
    tscope = _teacher_scope()
    enabled = enabled_widgets()
    if block_id == 'insights':
        return {'insights': _dash_insights(active_term, tscope)}
    if block_id == 'branches':
        return {'branch_comparison': _dash_branch_comparison(active_term)}
    if block_id == 'kpi':
        active_enrollments, _tc, _cs = _dash_class_stats(active_term, tscope)
        out = _dash_student_counts(tscope)
        out['active_enrollments'] = active_enrollments
        out['attendance_stats'] = _dash_attendance_stats(active_term, tscope)
        return out
    if block_id == 'crossmodule':
        sales = _dash_sales(active_term) if 'sales' in enabled else None
        return {
            'finance_stat': _floats(_dash_finance(active_term)) if 'finance' in enabled else None,
            'sales_stat': ({**sales, 'today': float(sales['today'])} if sales else None),
            'hr_stat': _dash_hr() if 'hr' in enabled else None,
            'cbt_stat': _dash_cbt() if 'cbt' in enabled else None,
            'library_stat': _dash_library() if 'library' in enabled else None,
        }
    if block_id == 'exec_summary':
        return {'exec_summary': _dash_exec_summary(active_term, tscope)}
    if block_id == 'academic':
        return {'academic': _dash_academic(active_term, tscope)}
    if block_id == 'timetable':
        return {'timetable_today': _dash_timetable_today(active_term, tscope)}
    if block_id == 'finance_health':
        return {'finance_health': _dash_finance_health(active_term)}
    if block_id == 'exams':
        return {'jamb_snapshot': _dash_jamb_snapshot(tscope),
                'waec_snapshot': _dash_waec_snapshot(tscope),
                'mock_snapshot': _dash_mock_snapshot(tscope)}
    if block_id == 'charts':
        counts = _dash_student_counts(tscope)
        return {'male_students': counts['male_students'],
                'female_students': counts['female_students'],
                'stream_dist': _dash_stream_distribution(tscope),
                'age_distribution': _dash_age_distribution(tscope)}
    if block_id == 'attendance_trend':
        return {'attendance_trend': _dash_attendance_trend(active_term, tscope),
                'jamb_snapshot': _dash_jamb_snapshot(tscope)}
    if block_id == 'class_religion':
        _ae, _tc, class_stats = _dash_class_stats(active_term, tscope)
        return {'class_stats': class_stats,
                'religion_stats': _dash_religion_stats(tscope),
                'total_students': _dash_student_counts(tscope)['total_students']}
    if block_id == 'people':
        bt, bw = _dash_birthdays(tscope)
        bcls = current_class_map([x.id for x in list(bt) + list(bw)])
        recent_students = _student_scope(
            Student.query.filter_by(is_active=True), tscope).order_by(
            Student.created_at.desc()).limit(5).all()
        return {
            'birthdays_today': [_ser_birthday(s, bcls) for s in bt],
            'birthdays_week': [_ser_birthday(s, bcls) for s in bw],
            'recent_students': [_ser_student_brief(s) for s in recent_students],
            'recent_activity': [{'action': a.action, 'detail': a.detail, 'user': a.user,
                                 'created_at': a.created_at.strftime('%d %b %H:%M') if a.created_at else ''}
                                for a in _dash_recent_activity()],
        }
    return {}


def _teacher_scope():
    """For a teacher (non-admin), the class assignments + student ids they may
    see on their dashboard; None for admins/non-teachers (full branch view)."""
    from utils.access_control import is_admin, is_teacher, get_accessible_class_ids
    if is_admin() or not is_teacher():
        return None
    aids = get_accessible_class_ids()
    if not aids:
        return ([], [])
    sids = [r[0] for r in db.session.query(StudentEnrollment.student_id)
            .filter(StudentEnrollment.class_arm_assignment_id.in_(aids),
                    StudentEnrollment.is_active == True).distinct().all()]
    return (aids, sids)


def _dash_student_counts(tscope=None):
    """Active-student headcounts (branch-scoped, or teacher's classes only)."""
    from utils.branch_scope import scope_query
    def sq(query):
        if tscope is not None:
            # restrict to the teacher's own students ([-1] => match nothing)
            return query.filter(Student.id.in_(tscope[1] or [-1]))
        return scope_query(query, Student)
    # Current (non-graduate) students only; graduates are counted separately.
    current = Student.query.filter_by(is_active=True).filter(
        db.or_(Student.is_graduated.is_(False), Student.is_graduated.is_(None)))
    from datetime import datetime as _dt
    month_ago = _dt.now() - timedelta(days=30)
    return {
        'total_students': sq(current).count(),
        'male_students': sq(current.filter(Student.gender == 'Male')).count(),
        'female_students': sq(current.filter(Student.gender == 'Female')).count(),
        'graduates_count': sq(Student.query.filter_by(is_active=True, is_graduated=True)).count(),
        # New admissions in the last 30 days — the "growing?" signal on the
        # Students KPI (a trend, not an isolated headcount).
        'new_students_month': sq(current.filter(Student.created_at >= month_ago)).count(),
    }


def _dash_headline_kpis(active_term, active_session, tscope):
    """Sparkline series + trend deltas for the four headline KPI cards
    (Students / Enrolled / Attendance / Graduates).

    Everything is best-effort and branch/teacher-scoped like the rest of the
    payload: any failure yields an empty series and no delta, so the card still
    renders its number. Series run oldest→newest; deltas compare the last two
    points (percentage change, except attendance which uses points)."""
    from datetime import datetime as _dt, time as _time
    from models import Term, AcademicSession, Student, StudentEnrollment, ClassArmAssignment
    from utils.branch_scope import scope_query, viewing_branch_id

    def _sq_students(query):
        if tscope is not None:
            return query.filter(Student.id.in_(tscope[1] or [-1]))
        return scope_query(query, Student)

    def _pct_delta(cur, prev):
        if prev is None or prev == 0 or cur is None:
            return None
        pct = round((cur - prev) / prev * 100)
        return {'pct': abs(pct), 'dir': 'up' if pct > 0 else ('down' if pct < 0 else 'flat')}

    def _pt_delta(cur, prev):        # percentage-point difference (attendance)
        if prev is None or cur is None:
            return None
        d = round(cur - prev)
        return {'pct': abs(d), 'dir': 'up' if d > 0 else ('down' if d < 0 else 'flat')}

    out = {
        'students':   {'series': [], 'delta': None, 'delta_label': 'vs last term'},
        'enrolled':   {'series': [], 'delta': None, 'delta_label': 'vs last term'},
        'attendance': {'series': [], 'delta': None, 'delta_label': 'vs last week'},
        'graduates':  {'series': [], 'delta': None, 'delta_label': 'vs last session'},
    }

    # Recent terms up to and including the active one (chronological, last 6).
    terms = []
    try:
        terms = (Term.query.join(AcademicSession, Term.session_id == AcademicSession.id)
                 .order_by(AcademicSession.start_date, AcademicSession.id, Term.term_number).all())
        if active_term is not None:
            ids = [t.id for t in terms]
            if active_term.id in ids:
                terms = terms[:ids.index(active_term.id) + 1]
        terms = terms[-6:]
    except Exception:
        db.session.rollback()

    def _eod(d):
        return _dt.combine(d, _time.max)

    # Students: cumulative active (non-graduate) registrations by each term's end.
    try:
        base = Student.query.filter_by(is_active=True).filter(
            db.or_(Student.is_graduated.is_(False), Student.is_graduated.is_(None)))
        series = [_sq_students(base.filter(Student.created_at <= _eod(t.end_date or t.start_date))).count()
                  for t in terms if (t.end_date or t.start_date)]
        if series:
            out['students']['series'] = series
            out['students']['delta'] = _pct_delta(series[-1], series[-2]) if len(series) >= 2 else None
    except Exception:
        db.session.rollback()

    # Enrolled: active enrolments booked into each term.
    try:
        series = []
        for t in terms:
            q = (db.session.query(StudentEnrollment.id)
                 .join(ClassArmAssignment,
                       StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                 .filter(ClassArmAssignment.term_id == t.id))
            if tscope is not None:
                q = q.filter(ClassArmAssignment.id.in_(tscope[0] or [-1]))
            else:
                bid = viewing_branch_id()
                if bid is not None:
                    q = q.filter(ClassArmAssignment.branch_id == bid)
            series.append(q.count())
        if any(series):
            out['enrolled']['series'] = series
            out['enrolled']['delta'] = _pct_delta(series[-1], series[-2]) if len(series) >= 2 else None
    except Exception:
        db.session.rollback()

    # Attendance: weekly average % across the active term (reuses the trend).
    try:
        pcts = [p['pct'] for p in _dash_attendance_trend(active_term, tscope)]
        if pcts:
            out['attendance']['series'] = pcts
            out['attendance']['delta'] = _pt_delta(pcts[-1], pcts[-2]) if len(pcts) >= 2 else None
    except Exception:
        db.session.rollback()

    # Graduates: cumulative graduates by each recent session's end date.
    try:
        sessions = (AcademicSession.query
                    .order_by(AcademicSession.start_date, AcademicSession.id).all())
        if active_session is not None:
            sids = [s.id for s in sessions]
            if active_session.id in sids:
                sessions = sessions[:sids.index(active_session.id) + 1]
        sessions = sessions[-6:]
        gbase = Student.query.filter_by(is_active=True, is_graduated=True)
        series = []
        for s in sessions:
            cutoff = s.end_date or s.start_date
            if cutoff is None:
                continue
            series.append(_sq_students(
                gbase.filter(Student.graduation_date <= cutoff)).count())
        if any(series):
            out['graduates']['series'] = series
            out['graduates']['delta'] = _pct_delta(series[-1], series[-2]) if len(series) >= 2 else None
    except Exception:
        db.session.rollback()

    return out


def _dash_class_stats(active_term, tscope=None):
    """Per-class enrolment breakdown for the active term (teacher: own classes)."""
    from utils.branch_scope import scope_query
    if not active_term:
        return 0, 0, []
    assignments = scope_query(
        ClassArmAssignment.query.filter_by(term_id=active_term.id),
        ClassArmAssignment).all()
    if tscope is not None:
        aidset = set(tscope[0])
        assignments = [a for a in assignments if a.id in aidset]
    active_enrollments = StudentEnrollment.query.filter(
        StudentEnrollment.class_arm_assignment_id.in_([a.id for a in assignments] or [-1]),
        StudentEnrollment.is_active == True).count()
    class_stats = []
    for assignment in assignments:
        enrollment_count = StudentEnrollment.query.filter_by(
            class_arm_assignment_id=assignment.id, is_active=True).count()
        male_count = StudentEnrollment.query.join(Student).filter(
            StudentEnrollment.class_arm_assignment_id == assignment.id,
            StudentEnrollment.is_active == True,
            Student.gender == 'Male').count()
        class_stats.append({
            'name': assignment.display_name,
            'total': enrollment_count,
            'male': male_count,
            'female': enrollment_count - male_count,
        })
    class_stats.sort(key=lambda x: x['name'])
    return active_enrollments, len(assignments), class_stats


def _dash_attendance_stats(active_term, tscope=None):
    """Today + term attendance percentages (branch-scoped, or teacher's classes)."""
    from utils.branch_scope import viewing_branch_id
    stats = {'today_present': 0, 'today_absent': 0, 'today_percentage': 0,
             'week_average': 0, 'term_average': 0}
    if not active_term:
        return stats
    today = timeutil.today()
    branch_enr = None
    if tscope is not None:
        # Restrict to enrolments in the teacher's own class assignments.
        branch_enr = (db.session.query(StudentEnrollment.id)
                      .filter(StudentEnrollment.class_arm_assignment_id.in_(
                          tscope[0] or [-1])))
    else:
        bid = viewing_branch_id()
        if bid is not None:
            branch_enr = (db.session.query(StudentEnrollment.id)
                          .join(ClassArmAssignment,
                                StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                          .filter(ClassArmAssignment.branch_id == bid))

    current_week = Week.query.filter(
        Week.term_id == active_term.id,
        Week.start_date <= today,
        Week.end_date >= today).first()
    if current_week:
        q = Attendance.query.filter_by(week_id=current_week.id, date=today)
        if branch_enr is not None:
            q = q.filter(Attendance.enrollment_id.in_(branch_enr))
        today_records = q.all()
        stats['today_present'] = sum(
            1 for a in today_records if a.morning_present or a.afternoon_present)
        stats['today_absent'] = sum(
            1 for a in today_records if not a.morning_present and not a.afternoon_present)
        total_today = len(today_records)
        if total_today > 0:
            present_marks = sum(
                (1 if a.morning_present else 0) + (1 if a.afternoon_present else 0)
                for a in today_records)
            stats['today_percentage'] = round((present_marks / (total_today * 2)) * 100, 1)

    term_weeks = Week.query.filter_by(term_id=active_term.id).all()
    if term_weeks:
        tq = Attendance.query.filter(Attendance.week_id.in_([w.id for w in term_weeks]))
        if branch_enr is not None:
            tq = tq.filter(Attendance.enrollment_id.in_(branch_enr))
        term_records = tq.all()
        if term_records:
            total_marks = sum(
                (1 if a.morning_present else 0) + (1 if a.afternoon_present else 0)
                for a in term_records)
            stats['term_average'] = round((total_marks / (len(term_records) * 2)) * 100, 1)
    return stats


def _student_scope(query, tscope):
    """Restrict a Student-based query to the teacher's own students; otherwise
    apply the normal branch scope. Used by every student-centric dashboard
    widget so a form teacher only sees their classes' students. Graduated
    students are excluded so the dashboard analytics are about current students."""
    from utils.branch_scope import scope_query
    query = query.filter(db.or_(Student.is_graduated.is_(False),
                                Student.is_graduated.is_(None)))
    if tscope is not None:
        return query.filter(Student.id.in_(tscope[1] or [-1]))
    return scope_query(query, Student)


def _viewer_student_scope(query):
    """Scope a Student query to what the CURRENT user may see: branch always,
    and a form teacher additionally to their own students. Use for any
    student list/search/export/stats so a teacher never sees other classes."""
    from utils.branch_scope import scope_query
    from utils.access_control import teacher_form_student_ids
    q = scope_query(query, Student)
    tids = teacher_form_student_ids()
    if tids is not None:
        q = q.filter(Student.id.in_(tids or [-1]))
    return q


def _ser_birthday(s, classes=None):
    """A birthday row for the dashboard (website widget and staff app).
    ``classes`` is {student id: current class name} for the whole list."""
    from utils.student_photo import photo_src
    return {'id': s.id, 'full_name': s.full_name, 'age': s.age, 'gender': s.gender,
            'class_name': (classes or {}).get(s.id) or '',
            'photo_url': photo_src(s) or '',
            'date_label': s.date_of_birth.strftime('%d %b') if s.date_of_birth else ''}


def _dash_birthdays(tscope=None):
    """Students whose birthday is today, and within the next 6 days."""
    def sq(query):
        return _student_scope(query, tscope)
    today = timeutil.today()
    birthdays_today = sq(Student.query.filter(
        Student.is_active == True,
        Student.date_of_birth != None,
        extract('month', Student.date_of_birth) == today.month,
        extract('day', Student.date_of_birth) == today.day)).all()
    birthdays_week = []
    for i in range(1, 7):
        check_date = today + timedelta(days=i)
        students = sq(Student.query.filter(
            Student.is_active == True,
            Student.date_of_birth != None,
            extract('month', Student.date_of_birth) == check_date.month,
            extract('day', Student.date_of_birth) == check_date.day)).all()
        for s in students:
            s.birthday_date = check_date
        birthdays_week.extend(students)
    return birthdays_today, birthdays_week


def _dash_age_distribution(tscope=None):
    """Active students bucketed by age band."""
    dist = {'0-10': 0, '11-13': 0, '14-16': 0, '17-19': 0, '20+': 0}
    students = _student_scope(Student.query.filter(
        Student.is_active == True, Student.date_of_birth != None), tscope).all()
    for student in students:
        age = student.age
        if age <= 10:
            dist['0-10'] += 1
        elif age <= 13:
            dist['11-13'] += 1
        elif age <= 16:
            dist['14-16'] += 1
        elif age <= 19:
            dist['17-19'] += 1
        else:
            dist['20+'] += 1
    return dist


def _dash_religion_stats(tscope=None):
    """Active-student counts grouped by religion."""
    rows = _student_scope(db.session.query(
        Student.religion, func.count(Student.id)).filter(
        Student.is_active == True, Student.religion != None),
        tscope).group_by(Student.religion).all()
    return {r[0]: r[1] for r in rows if r[0]}


def _dash_stream_distribution(tscope=None):
    """Active-student counts grouped by stream (None -> 'Unset')."""
    rows = _student_scope(db.session.query(
        Student.stream, func.count(Student.id)).filter(
        Student.is_active == True), tscope).group_by(Student.stream).all()
    return {(s or 'Unset'): c for s, c in rows}


def _dash_jamb_snapshot(tscope=None):
    """Latest-year JAMB summary (branch- or teacher-scoped), or None.

    ``is_current``: whether that year is the active session's own exam year
    (via ``session_exam_year``) — False means these are the last real results
    on file, shown because the new session's own exams haven't happened /
    been entered yet, not because anything is broken."""
    from utils.branch_scope import scope_by_student
    from utils.helpers import session_exam_year
    from models import JAMBResult
    jy = db.session.query(JAMBResult.exam_year).order_by(JAMBResult.exam_year.desc()).first()
    if not jy:
        return None
    q = JAMBResult.query.filter_by(exam_year=jy[0]).options(joinedload(JAMBResult.student))
    if tscope is not None:
        q = q.filter(JAMBResult.student_id.in_(tscope[1] or [-1]))
    else:
        q = scope_by_student(q, JAMBResult)
    rows = q.order_by(JAMBResult.total_score.desc()).all()
    scores = [r.total_score for r in rows]
    if not scores:
        return None
    top = rows[:5]
    current_year = session_exam_year(get_active_session())
    return {
        'year': jy[0], 'count': len(scores),
        'is_current': current_year is None or jy[0] >= current_year,
        'mean': round(sum(scores) / len(scores), 1),
        'max': max(scores),
        'above_200': sum(1 for s in scores if s >= 200),
        'above_200_pct': round(sum(1 for s in scores if s >= 200) / len(scores) * 100),
        'distribution': {
            '0-149': sum(1 for s in scores if s < 150),
            '150-199': sum(1 for s in scores if 150 <= s < 200),
            '200-249': sum(1 for s in scores if 200 <= s < 250),
            '250-299': sum(1 for s in scores if 250 <= s < 300),
            '300+': sum(1 for s in scores if s >= 300),
        },
        'top': [{'name': r.student.full_name, 'score': r.total_score} for r in top],
    }


def _dash_waec_snapshot(tscope=None):
    """Latest-year WAEC summary (branch- or teacher-scoped), or None. See
    ``_dash_jamb_snapshot`` for what ``is_current`` means."""
    from utils.branch_scope import scope_by_student
    from utils.helpers import session_exam_year
    from models import WAECResult
    wy = db.session.query(WAECResult.exam_year).order_by(WAECResult.exam_year.desc()).first()
    if not wy:
        return None
    q = WAECResult.query.filter_by(exam_year=wy[0])
    if tscope is not None:
        q = q.filter(WAECResult.student_id.in_(tscope[1] or [-1]))
    else:
        q = scope_by_student(q, WAECResult)
    rows = q.all()
    if not rows:
        return None
    credit = {'A1', 'B2', 'B3', 'C4', 'C5', 'C6'}
    passes = sum(1 for r in rows if r.grade in credit)
    current_year = session_exam_year(get_active_session())
    return {
        'year': wy[0], 'entries': len(rows),
        'is_current': current_year is None or wy[0] >= current_year,
        'students': len({r.student_id for r in rows}),
        'pass_rate': round(passes / len(rows) * 100, 1),
    }


def _dash_mock_snapshot(tscope=None):
    """Latest Mock JAMB exam average (branch- or teacher-scoped), or None.
    ``is_current``: whether that mock sitting belongs to the active session."""
    from utils.branch_scope import viewing_branch_id
    from models.mock_jamb import MockJAMBExam, MockJAMBResult
    last_mock = MockJAMBExam.query.order_by(MockJAMBExam.exam_date.desc()).first()
    if not last_mock:
        return None
    res_q = last_mock.results
    if tscope is not None:
        res_q = res_q.filter(MockJAMBResult.student_id.in_(tscope[1] or [-1]))
    else:
        bid = viewing_branch_id()
        if bid is not None:
            res_q = res_q.join(Student, MockJAMBResult.student_id == Student.id) \
                         .filter(Student.branch_id == bid)
    ms = [r.total_score for r in res_q.all()]
    if not ms:
        return None
    active_session = get_active_session()
    return {'name': last_mock.display_name, 'count': len(ms),
            'is_current': active_session is None or last_mock.session_id == active_session.id,
            'mean': round(sum(ms) / len(ms), 1), 'max': max(ms)}


def _dash_attendance_trend(active_term, tscope=None):
    """Average attendance % for the last 8 weeks that have actually started
    in the active term — branch-scoped, or restricted to the teacher's own
    class assignments.

    generate_weeks() bulk-creates every week of a term up front (the whole
    calendar), so "last 8 by start_date" can silently mean the last 8 weeks
    of the TERM rather than of the CALENDAR SO FAR — all-future, all-empty
    weeks — once the term has more weeks left than have happened. Excluding
    weeks that haven't started yet keeps this showing actual recent data."""
    from utils.branch_scope import viewing_branch_id
    from utils import timeutil
    if not active_term:
        return []
    branch_enr = None
    if tscope is not None:
        branch_enr = (db.session.query(StudentEnrollment.id)
                      .filter(StudentEnrollment.class_arm_assignment_id.in_(tscope[0] or [-1])))
    else:
        bid = viewing_branch_id()
        if bid is not None:
            branch_enr = (db.session.query(StudentEnrollment.id)
                          .join(ClassArmAssignment,
                                StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                          .filter(ClassArmAssignment.branch_id == bid))
    weeks = (Week.query.filter_by(term_id=active_term.id)
             .filter(Week.start_date <= timeutil.today())
             .order_by(Week.start_date).all()[-8:])
    trend = []
    for w in weeks:
        wq = Attendance.query.filter_by(week_id=w.id)
        if branch_enr is not None:
            wq = wq.filter(Attendance.enrollment_id.in_(branch_enr))
        recs = wq.all()
        if recs:
            marks = sum((1 if a.morning_present else 0) + (1 if a.afternoon_present else 0)
                        for a in recs)
            pct = round(marks / (len(recs) * 2) * 100, 1)
        else:
            pct = 0
        trend.append({'label': getattr(w, 'week_number', None) or w.start_date.strftime('%d %b'),
                      'pct': pct})
    return trend


def _dash_recent_activity():
    """Recent audit entries (central admins only — spans the whole system)."""
    from utils.branch_scope import is_central
    from models import AuditLog
    if is_admin() and is_central():
        return AuditLog.query.order_by(AuditLog.created_at.desc()).limit(6).all()
    return []


def _ann_attachment(att_id):
    """Attachment metadata (name + download url) for a dashboard announcement."""
    if not att_id:
        return None
    from models import CommAttachment
    att = db.session.get(CommAttachment, att_id)
    if not att:
        return None
    return {'name': att.original_name, 'size': att.human_size,
            'url': url_for('comms.download_attachment', att_id=att.id)}


def _ann_public(a, mine):
    """Drawn text, pictures, files and reply buttons for a dashboard notice."""
    try:
        from utils.announcements import public
        return public(a, mine=mine, replies=True)
    except Exception:
        return {}


def _dash_announcements():
    """Up to 5 active announcements for the dashboard banner."""
    try:
        from models import Announcement
        rows = Announcement.query.order_by(
            Announcement.is_pinned.desc(), Announcement.created_at.desc()).limit(15).all()
        return [a for a in rows if a.is_active][:5]
    except Exception:
        return []


# ============================================================================
# STUDENT ROUTES
# ============================================================================

# Students list "Profile" filter: key → label, grouped for the dropdown. Each key
# maps to a condition in _apply_profile_filter().
PROFILE_FILTERS = {
    'incomplete': 'Incomplete profile (no birth date or parent contact)',
    'no_dob': 'No date of birth',
    'no_contact': 'No parent / guardian phone',
    'no_email': 'No parent email',
    'no_photo': 'No passport photo',
    'no_address': 'No home address',
    'has_nin': 'Has NIN',
    'no_nin': 'No NIN',
    'no_class': 'Not in a class this term',
    'in_class': 'In a class this term',
    'no_portal': 'No portal password (can\'t sign in)',
    'has_portal': 'Portal password set',
    'no_jamb_reg': 'No JAMB registration number',
    'no_waec_reg': 'No WAEC exam number',
    'no_neco_reg': 'No NECO exam number',
    'no_waec_subjects': 'No WAEC subjects chosen',
    'no_jamb_subjects': 'No JAMB subjects chosen',
    'no_health': 'No blood group or genotype',
    # Medical — offered only to staff allowed to see medical details.
    'has_medical': 'Any medical condition or allergy',
    'has_condition': 'Has an existing condition',
    'has_allergy': 'Has an allergy',
    'on_medication': 'On regular medication',
    'has_disability': 'Has a disability',
    'genotype_ss': 'Genotype SS / SC (sickle cell)',
    'cond_asthma': 'Asthma',
    'cond_epilepsy': 'Epilepsy',
    'cond_diabetes': 'Diabetes',
    'cond_heart': 'Heart condition',
}
MEDICAL_PROFILE_KEYS = ('has_medical', 'has_condition', 'has_allergy', 'on_medication', 'has_disability',
                        'genotype_ss', 'cond_asthma', 'cond_epilepsy', 'cond_diabetes', 'cond_heart')
_COND_TERMS = {'cond_asthma': ('asthma',), 'cond_epilepsy': ('epilep', 'seizure'),
               'cond_diabetes': ('diabet',), 'cond_heart': ('heart', 'cardiac')}
PROFILE_GROUPS = [
    ('Profile completeness', ['incomplete', 'no_dob', 'no_contact', 'no_email', 'no_photo', 'no_address']),
    ('NIN', ['has_nin', 'no_nin']),
    ('Class this term', ['no_class', 'in_class']),
    ('Portal access', ['no_portal', 'has_portal']),
    ('Exam details', ['no_jamb_reg', 'no_waec_reg', 'no_neco_reg', 'no_waec_subjects', 'no_jamb_subjects']),
    ('Health', ['no_health']),
    ('Medical', list(MEDICAL_PROFILE_KEYS)),
]


def _blank(col):
    return db.or_(col.is_(None), db.func.trim(col) == '')


def _apply_profile_filter(query, key, active_term):
    from models import StudentPhoto
    if key == 'incomplete':
        # Same rule as the dashboard's "incomplete profiles" insight — missing
        # date of birth or no parent contact on file — so the count and the
        # list it links to can never disagree.
        with_contact = db.session.query(ParentContact.student_id).distinct()
        return query.filter(db.or_(Student.date_of_birth.is_(None), ~Student.id.in_(with_contact)))
    if key == 'no_dob':
        return query.filter(Student.date_of_birth.is_(None))
    if key == 'no_contact':
        has = db.session.query(ParentContact.student_id).filter(~_blank(ParentContact.phone_number))
        return query.filter(~Student.id.in_(has))
    if key == 'no_email':
        has = db.session.query(ParentContact.student_id).filter(~_blank(ParentContact.email))
        return query.filter(~Student.id.in_(has))
    if key == 'no_photo':
        has = db.session.query(StudentPhoto.student_id)
        return query.filter(_blank(Student.photo_url), ~Student.id.in_(has))
    if key == 'no_address':
        return query.filter(Student.home_address.is_(None))
    if key == 'has_nin':
        return query.filter(~_blank(Student.nin))
    if key == 'no_nin':
        return query.filter(_blank(Student.nin))
    if key in ('no_class', 'in_class'):
        placed = (db.session.query(StudentEnrollment.student_id)
                  .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                  .filter(StudentEnrollment.is_active == True,  # noqa: E712
                          ClassArmAssignment.term_id == (active_term.id if active_term else -1)))
        return query.filter(Student.id.in_(placed) if key == 'in_class' else ~Student.id.in_(placed))
    if key == 'no_portal':
        return query.filter(_blank(Student.portal_password_hash))
    if key == 'has_portal':
        return query.filter(~_blank(Student.portal_password_hash))
    col = {'no_jamb_reg': Student.jamb_reg_number, 'no_waec_reg': Student.waec_reg_number,
           'no_neco_reg': Student.neco_reg_number, 'no_waec_subjects': Student.waec_subjects,
           'no_jamb_subjects': Student.jamb_subjects}.get(key)
    if col is not None:
        return query.filter(_blank(col))
    if key == 'no_health':
        return query.filter(db.or_(_blank(Student.blood_group), _blank(Student.genotype)))
    if key in MEDICAL_PROFILE_KEYS:
        if not _can_medical():
            return query.filter(db.false())
        _none = ('none', 'nil', 'n/a', 'na', 'no', '-')

        def _filled(col):
            return db.and_(~_blank(col), ~db.func.lower(db.func.trim(col)).in_(_none))
        if key == 'has_medical':
            return query.filter(db.or_(_filled(Student.medical_conditions), _filled(Student.allergies),
                                       _filled(Student.medications), _filled(Student.disabilities),
                                       db.func.upper(db.func.trim(Student.genotype)).in_(('SS', 'SC'))))
        col = {'has_condition': Student.medical_conditions, 'has_allergy': Student.allergies,
               'on_medication': Student.medications, 'has_disability': Student.disabilities}.get(key)
        if col is not None:
            return query.filter(_filled(col))
        if key == 'genotype_ss':
            return query.filter(db.func.upper(db.func.trim(Student.genotype)).in_(('SS', 'SC')))
        terms = _COND_TERMS.get(key, ())
        return query.filter(db.or_(*[db.func.lower(Student.medical_conditions).like('%' + t + '%')
                                     for t in terms]))
    return query


def _students_query():
    """Active-student query with branch/section/teacher scope plus the standard
    list filters (search/gender/religion/stream/subject/class/arm) and sort —
    all read from request.args. Shared by the list page and the JSON API so
    scoping and filtering can never drift between them."""
    from utils.branch_scope import scope_query
    from utils.org_scope import scope_students
    search = request.args.get('search', '')
    gender = request.args.get('gender', '')
    religion = request.args.get('religion', '')
    stream = request.args.get('stream', '')
    subject = request.args.get('subject', '')
    house = request.args.get('house', '')
    boarding = request.args.get('boarding', '')
    # ?profile=<key> (see PROFILE_FILTERS); the older ?incomplete=1 still works.
    profile = request.args.get('profile', '') or ('incomplete' if request.args.get('incomplete') == '1' else '')
    class_id = request.args.get('class_id', '', type=int) or None
    arm_id = request.args.get('arm_id', '', type=int) or None
    sort_by = request.args.get('sort', 'surname')
    order = request.args.get('order', 'asc')

    # Branch + section/stream scope first. Graduated students are kept out of the
    # main list and its analytics — they live in the Graduates section instead.
    query = scope_query(Student.query.filter_by(is_active=True), Student)
    query = query.filter(db.or_(Student.is_graduated.is_(False),
                                Student.is_graduated.is_(None)))
    query = scope_students(query)
    active_term = get_active_term()

    # Teachers see only the students they are FORM teacher of — not every class
    # they merely teach a subject in. Other non-admin roles rely on the
    # branch/section/stream scope above.
    if is_teacher():
        from utils.access_control import teacher_form_student_ids
        form_ids = teacher_form_student_ids()   # set of their form-class student ids
        if form_ids:
            query = query.filter(Student.id.in_(form_ids))
        else:
            query = query.filter(Student.id == -1)   # not a form teacher of anyone

    if search:
        search_term = like_term(search)
        # Broaden search beyond name/ID: a registrar routinely looks a student up
        # by a parent's phone/name/email or by NIN / JAMB registration. Parent
        # contacts live in a child table, matched via a subquery so the OR stays a
        # single scoped query (home address stays out — it's encrypted at rest).
        parent_q = (db.session.query(ParentContact.student_id)
                    .filter(db.or_(
                        ParentContact.name.ilike(search_term, escape='\\'),
                        ParentContact.phone_number.ilike(search_term, escape='\\'),
                        ParentContact.email.ilike(search_term, escape='\\'))))
        query = query.filter(db.or_(
            Student.first_name.ilike(search_term, escape='\\'), Student.surname.ilike(search_term, escape='\\'),
            Student.middle_name.ilike(search_term, escape='\\'), Student.student_id.ilike(search_term, escape='\\'),
            Student.nin.ilike(search_term, escape='\\'),
            Student.jamb_reg_number.ilike(search_term, escape='\\'),
            Student.jamb_profile_code.ilike(search_term, escape='\\'),
            Student.id.in_(parent_q)))
    if gender:
        query = query.filter(Student.gender == gender)
    if religion:
        query = query.filter(Student.religion == religion)
    if stream:
        query = query.filter(Student.stream == stream)
    if house:
        query = query.filter(Student.house == house)
    if boarding:
        query = query.filter(Student.boarding_status == boarding)
    if profile in PROFILE_FILTERS:
        query = _apply_profile_filter(query, profile, active_term)

    # WAEC-subject filter (SSS3 only), via a subquery so it composes with the joins.
    if subject:
        sss3_q = (db.session.query(StudentEnrollment.student_id)
                  .join(ClassArmAssignment,
                        StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                  .join(SchoolClass, ClassArmAssignment.class_id == SchoolClass.id)
                  .filter(StudentEnrollment.is_active == True, SchoolClass.name == 'SSS3'))
        if active_term:
            sss3_q = sss3_q.filter(ClassArmAssignment.term_id == active_term.id)
        # Match the subject as a whole CSV token. Escape any LIKE wildcards in the
        # user-supplied subject so `%`/`_` can't turn these into match-everything
        # patterns; the surrounding `, ` / `%` separators stay real wildcards.
        _subj = escape_like(subject)
        query = query.filter(
            Student.id.in_(sss3_q),
            db.or_(Student.waec_subjects == subject,
                   Student.waec_subjects.ilike(f'{_subj}, %', escape='\\'),
                   Student.waec_subjects.ilike(f'%, {_subj}, %', escape='\\'),
                   Student.waec_subjects.ilike(f'%, {_subj}', escape='\\')))

    # Class/arm filter (any user), via a subquery so it composes cleanly.
    if class_id or arm_id:
        enr_q = (db.session.query(StudentEnrollment.student_id)
                 .join(ClassArmAssignment,
                       StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                 .filter(StudentEnrollment.is_active == True))
        if active_term:
            enr_q = enr_q.filter(ClassArmAssignment.term_id == active_term.id)
        if class_id:
            enr_q = enr_q.filter(ClassArmAssignment.class_id == class_id)
        if arm_id:
            enr_q = enr_q.filter(ClassArmAssignment.arm_id == arm_id)
        query = query.filter(Student.id.in_(enr_q))

    # Whitelisted sort columns. `age` isn't a DB column (it's a derived
    # property), so map it onto date_of_birth with the direction inverted:
    # oldest student == earliest birth date.
    sort_map = {
        'surname': Student.surname, 'first_name': Student.first_name,
        'student_id': Student.student_id, 'created_at': Student.created_at,
    }
    if sort_by == 'age':
        col = Student.date_of_birth
        # 'desc' means oldest-first -> earliest DOB first -> ascending DOB.
        ordering = col.asc() if order == 'desc' else col.desc()
        return query.order_by(nullslast(ordering), Student.surname.asc())
    sort_column = sort_map.get(sort_by, Student.surname)
    return query.order_by(sort_column.desc() if order == 'desc' else sort_column.asc())


def current_class_map(student_ids, term=None):
    """{student_id: class-arm display name} for the term (default: active).

    A student moved between arms during a term has more than one enrollment
    for it, so pick deliberately: their ACTIVE enrollment (the same rule the
    class / arm filters use), newest first; only a student with no active
    enrollment falls back to their most recent one."""
    term = term or get_active_term()
    out = {}
    ids = list(student_ids or [])
    if not term or not ids:
        return out
    rows = (StudentEnrollment.query.join(ClassArmAssignment).filter(
        StudentEnrollment.student_id.in_(ids),
        ClassArmAssignment.term_id == term.id
    ).options(
        joinedload(StudentEnrollment.class_arm_assignment).joinedload(ClassArmAssignment.school_class),
        joinedload(StudentEnrollment.class_arm_assignment).joinedload(ClassArmAssignment.arm),
    ).order_by(StudentEnrollment.is_active.desc(), StudentEnrollment.enrolled_at.desc(),
               StudentEnrollment.id.desc()).all())
    for e in rows:
        out.setdefault(e.student_id, e.class_arm_assignment.display_name)
    return out


def _page_class_map(items):
    """{student_id: current class display name} for one page of students."""
    return current_class_map([s.id for s in items])




def _students_payload():
    """The students list as a JSON-serialisable dict — shared by the page
    (embedded for instant render) and /api/students (filter/page changes)."""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int) or 20, 100)
    offset = request.args.get('offset', type=int)
    if offset is not None and offset >= 0:
        # rows from a position (the app's A-Z jump fetches just the stretch it needs)
        from types import SimpleNamespace
        q = _students_query()
        total = q.order_by(None).count()
        items = q.offset(offset).limit(per_page).all()
        pg = SimpleNamespace(items=items, total=total, page=0, pages=max(1, -(-total // per_page)),
                             has_next=offset + len(items) < total, has_prev=offset > 0)
    else:
        pg = _students_query().paginate(page=page, per_page=per_page, error_out=False)
    class_map = _page_class_map(pg.items)
    # Batch the passport-photo lookup for this page (one query, not an N+1 of
    # has_photo() per row) so the list can show avatars.
    photo_ids = set()
    try:
        from models import StudentPhoto
        pids = [s.id for s in pg.items]
        if pids:
            photo_ids = __import__('utils.student_photo', fromlist=['x']).versions(pids)
    except Exception:
        # Roll back so a failed lookup can't leave the (Postgres) transaction
        # aborted for the rest of the request — the list just shows no avatars.
        db.session.rollback()
        photo_ids = set()
    # Edit/delete follow the user's WRITE permission on the students module. A
    # form teacher with write access can manage their own class's students (the
    # routes enforce form-class scope); a view-only user gets a read-only list.
    can_manage = page_can_write()
    # Computed once here (not just inline in the returned dict below) so
    # can_add can use its OWN 'create' grant instead of can_manage (which is
    # whatever subsection THIS route itself belongs to, 'roster' -- unrelated
    # to whether the user may add a student). Form teachers may add students
    # too: the add route auto-enrols a teacher's new student into their own
    # form class, so it lands in their (scoped) list.
    perms = current_section_perms()
    can_add = perms['subs'].get('create', {}).get('write', False)
    can_edit_student = perms['subs'].get('edit', {}).get('write', False)
    can_medical = _can_medical()
    med_map = {}
    if can_medical:
        from utils.medical import medical_map
        med_map = medical_map(pg.items)
    students = [{
        'medical': med_map.get(s.id) or None,
        'id': s.id,
        'student_id': s.student_id,
        'name': s.full_name,
        'first_name': s.first_name,
        'surname': s.surname,
        'gender': s.gender,
        'religion': s.religion,
        'stream': s.stream,
        'age': s.age,
        'is_graduated': bool(s.is_graduated),
        'current_class': class_map.get(s.id),
        'photo_url': __import__('utils.student_photo', fromlist=['x']).src(s.id, photo_ids[s.id]) if s.id in photo_ids else '',
        'url': url_for('main.view_student', student_id=s.id),
        'edit_url': url_for('main.edit_student', student_id=s.id),
        'delete_url': url_for('main.delete_student', student_id=s.id),
        'graduate_url': url_for('promotion.unmark_graduate', student_id=s.id) if s.is_graduated
                        else url_for('promotion.mark_graduate', student_id=s.id),
    } for s in pg.items]
    classes = SchoolClass.query.filter_by(is_active=True).order_by(SchoolClass.level).all()
    arms = ClassArm.query.filter_by(is_active=True, is_default=False).order_by(ClassArm.name).all()
    # Distinct pastoral houses in use (branch-scoped), so the House filter only
    # offers values that actually exist — empty for schools that don't use houses.
    from utils.branch_scope import scope_query as _scope_q
    houses = sorted({h for (h,) in _scope_q(
        db.session.query(Student.house).filter(Student.house.isnot(None),
                                               Student.house != ''), Student).distinct().all() if h})
    # At-a-glance summary over the *filtered* set (not just this page) for the
    # list's side rail. Best-effort — a count failure must never break the list.
    # NB: drop the list's ORDER BY before aggregating — Postgres rejects
    # `SELECT DISTINCT stream ... ORDER BY surname` (order columns must be in the
    # select list), which SQLite tolerates.
    try:
        from sqlalchemy import case
        base = _students_query().order_by(None)
        # One aggregate query instead of three separate COUNTs — same numbers,
        # one DB round-trip. COUNT(DISTINCT ...) already skips NULLs on its
        # own; the CASE also maps '' to NULL so an empty stream isn't counted
        # as a distinct value, matching the previous filtered-count behaviour.
        male, female, streams = base.with_entities(
            func.sum(case((Student.gender == 'Male', 1), else_=0)),
            func.sum(case((Student.gender == 'Female', 1), else_=0)),
            func.count(func.distinct(
                case((Student.stream.isnot(None) & (Student.stream != ''), Student.stream)))),
        ).one()
        summary = {'total': pg.total, 'male': int(male or 0), 'female': int(female or 0),
                   'streams': int(streams or 0)}
    except Exception:
        # Clear any aborted transaction so the rest of the payload still builds.
        db.session.rollback()
        summary = {'total': pg.total, 'male': 0, 'female': 0, 'streams': 0}
    # The app's A-Z rail: how many students start with each letter of the
    # sorted name (only asked for on the first page of a name sort).
    letters = None
    sort_col = {'surname': Student.surname, 'first_name': Student.first_name}.get(request.args.get('sort', 'surname'))
    if request.args.get('letters') == '1' and sort_col is not None and pg.page == 1:
        try:
            first = func.upper(func.substr(func.trim(sort_col), 1, 1))
            letters = {(k or '#'): int(n) for k, n in _students_query().order_by(None)
                       .with_entities(first, func.count(Student.id)).group_by(first).all()}
        except Exception:
            db.session.rollback()
            letters = None
    return {
        'students': students,
        'summary': summary,
        'letters': letters,
        'page': pg.page, 'pages': pg.pages or 1, 'total': pg.total,
        'per_page': per_page, 'has_next': pg.has_next, 'has_prev': pg.has_prev,
        'applied': {
            'search': request.args.get('search', ''), 'gender': request.args.get('gender', ''),
            'religion': request.args.get('religion', ''), 'stream': request.args.get('stream', ''),
            'subject': request.args.get('subject', ''),
            'house': request.args.get('house', ''), 'boarding': request.args.get('boarding', ''),
            'profile': request.args.get('profile', '') or ('incomplete' if request.args.get('incomplete') == '1' else ''),
            'class_id': request.args.get('class_id', '', type=int) or None,
            'arm_id': request.args.get('arm_id', '', type=int) or None,
            'sort': request.args.get('sort', 'surname'), 'order': request.args.get('order', 'asc'),
        },
        'filters': {
            'classes': [{'id': c.id, 'name': c.name} for c in classes],
            'arms': [{'id': a.id, 'name': a.name} for a in arms],
            'religions': list(RELIGIONS),
            'streams': list(STREAMS),
            'subjects': list(WAEC_SUBJECTS),
            'houses': houses,
            'profile': [{'group': g, 'options': [{'value': k, 'label': PROFILE_FILTERS[k]} for k in keys]}
                        for g, keys in PROFILE_GROUPS if g != 'Medical' or _can_medical()],
        },
        # Generic per-sub-section {level, write} block (utils.spa) so the React
        # app can gate each button (Add/Edit/Delete/Trash/Restore/Purge) on its
        # OWN specific grant via canWrite(d, sub) -- can_manage/can_add above
        # stay as a coarser fallback other parts of this payload still use.
        'perms': perms,
        'can_medical': can_medical,
        'can_manage': can_manage,
        'can_add': can_add,
        'can_admin': is_admin(),   # admin-only bulk tools (add subject / delete)
        # Mass-assign gender/stream: admins and teachers (teachers are scoped to
        # their own form students server-side).
        'can_bulk': is_admin() or is_teacher(),
        # The SSS3-only WAEC subject filter/tools: admins + SSS3 form teachers.
        'can_sss3': is_admin() or is_sss3_form_teacher(),
        'add_url': url_for('main.add_student'),
        'import_url': url_for('main.import_students'),
        'update_import_url': url_for('main.update_import_students') if can_edit_student else None,
        # Feeds ImportModal (paste-to-CREATE), so this follows 'create', not edit.
        'enrolment': _student_form_options(with_enrolment=True)['enrolment'] if can_add else None,
        'export_url': url_for('main.export_students_data'),
        'trash_url': url_for('main.students_trash'),
        'waec_by_stream_url': url_for('main.apply_stream_waec'),
        'bulk_delete_url': url_for('main.bulk_delete_students'),
        'bulk_stream_url': url_for('main.bulk_set_stream'),
        'bulk_gender_url': url_for('main.bulk_set_gender'),
        'bulk_subject_url': url_for('main.bulk_add_subject'),
        'bulk_house_url': url_for('main.bulk_set_house'),
        'bulk_boarding_url': url_for('main.bulk_set_boarding'),
        'bulk_religion_url': url_for('main.bulk_set_religion'),
        'bulk_message_url': url_for('main.bulk_message_students'),
        'bulk_id_cards_url': url_for('main.bulk_id_cards'),
        'bulk_aspiration_url': url_for('main.bulk_set_aspiration'),
        'import_photos_url': url_for('main.import_photos') if can_add else None,
        # Universities/courses for the bulk-aspiration dropdowns are NOT
        # embedded here: it's the full national catalogue (1000+ / 600+ rows)
        # and this payload is refetched on every filter/page/sort change, so
        # inlining it would resend hundreds of KB the list itself never uses.
        # The frontend fetches it once, lazily, from aspiration_lists_url,
        # only if/when the bulk-assign controls actually become visible.
        'aspiration_lists_url': url_for('main.api_aspiration_lists'),
    }


def _aspiration_lists():
    """University/course lists for the bulk-assign dropdowns (best-effort)."""
    try:
        from models import University, Course
        return {
            'universities': [u.as_dict() for u in
                             University.query.filter_by(is_active=True).order_by(University.name).all()],
            'courses': [c.as_dict() for c in
                        Course.query.filter_by(is_active=True).order_by(Course.name).all()],
        }
    except Exception:
        return {'universities': [], 'courses': []}




def _wants_json():
    """The React forms POST via fetch with this header; reply JSON to them and
    keep the classic flash+redirect behaviour for plain form submits."""
    return request.headers.get('X-Requested-With') == 'fetch' or request.is_json


RELATIONSHIPS = ['Father', 'Mother', 'Guardian', 'Sibling', 'Other']


def _student_form_options(with_enrolment=False, exam_year=None):
    """Shared option lists for the add/edit forms; the enrolment block (add
    only) is class-scoped to the current user with their form class default."""
    from utils.exam_subject_config import (get_config, stream_waec_map, stream_jamb_map,
                                           offered, current_exam_year)
    from utils.helpers import exam_year_choices
    _cfg = get_config()
    cy = current_exam_year()
    year = exam_year or cy
    labels = dict(exam_year_choices())
    # Only the subjects ticked for a sitting on Settings → Exam Subjects are
    # offered. SSS3 students sit this session's exam, SSS2 students next
    # session's, so the add form gets both and switches with the class chosen.
    by_year = {}
    for y in sorted({y for y in (year, cy, (cy + 1) if cy else None) if y}):
        by_year[str(y)] = {
            'label': labels.get(y, f'{y - 1}/{y}'),
            'waec': offered('waec', y) or WAEC_SUBJECTS, 'jamb': offered('jamb', y) or WAEC_SUBJECTS,
            'stream_waec': stream_waec_map(y), 'stream_jamb': stream_jamb_map(y)}
    cur = by_year.get(str(year)) if year else None
    opts = {
        'religions': RELIGIONS, 'streams': STREAMS,
        'waec_subjects': cur['waec'] if cur else (_cfg['waec']['catalog'] or WAEC_SUBJECTS),
        'jamb_subjects': cur['jamb'] if cur else (_cfg['jamb']['catalog'] or WAEC_SUBJECTS),
        'stream_waec': stream_waec_map(exam_year), 'stream_jamb': stream_jamb_map(exam_year),
        'exam_year': str(year) if year else '', 'subjects_by_year': by_year,
        'relationships': RELATIONSHIPS, 'genders': ['Male', 'Female'],
        'apply_stream_url': url_for('main.apply_stream_subjects'),
        'exam_subjects_settings_url': url_for('settings.exam_subjects'),
    }
    # University-aspiration reference lists for the searchable dropdowns + the
    # course-requirements auto-fill endpoint. Best-effort (empty on a DB where the
    # tables aren't ready yet) so the form always renders.
    try:
        from models import University, Course
        opts['universities'] = [u.as_dict() for u in
                                University.query.filter_by(is_active=True).order_by(University.name).all()]
        opts['courses'] = [c.as_dict() for c in
                           Course.query.filter_by(is_active=True).order_by(Course.name).all()]
        opts['admission_statuses'] = list(_ADMISSION_STATUSES)
        opts['scholarship_statuses'] = ['Prospective', 'Applied', 'Awarded', 'Declined']
        opts['aspiration_urls'] = {'requirements': url_for('main.api_course_requirements')}
    except Exception:
        opts['universities'] = []
        opts['courses'] = []
        opts['aspiration_urls'] = {}
    if with_enrolment:
        from utils.access_control import get_teacher_profile, filter_classes_for_user
        from utils.exam_subject_config import is_sss2_class
        active_term = get_active_term()
        enrol = None
        if active_term:
            caas = ClassArmAssignment.query.filter_by(term_id=active_term.id).all()
            class_options = filter_classes_for_user(caas)
            default_id = None
            teacher = get_teacher_profile()
            if teacher and not is_admin():
                form_ids = teacher.form_class_ids or set()
                default_id = next((c.id for c in class_options if c.id in form_ids), None)
            from models import Branch
            bnames = {b.id: b.name for b in Branch.query.all()}
            enrol = {
                'term_label': active_term.full_name,
                'has_classes': bool(class_options),
                'default_id': default_id,
                'classes': [{'id': c.id, 'label': c.display_name,
                             'class': c.school_class.name if c.school_class else '',
                             'level': (c.school_class.level if c.school_class else 0) or 0,
                             'arm': c.arm_label,
                             'exam_year': (str(cy + 1) if cy and c.school_class and
                                           is_sss2_class(c.school_class.name) else (str(cy) if cy else '')),
                             'branch': bnames.get(c.branch_id, '')}
                            for c in class_options],
            }
        opts['enrolment'] = enrol
    return opts


def _blank_contact():
    return {'name': '', 'phone_number': '', 'email': '', 'relationship': 'Father'}




# =============================================================================
# PASTE IMPORT  —  create many students from copy-pasted text
# =============================================================================



def _sp_has_photo(student):
    """True if the student has a stored passport photo (best-effort)."""
    try:
        from utils.student_photo import has_photo
        return has_photo(student)
    except Exception:
        return False


def _student_or_redirect(student_id):
    """Load a student the current user may view, or return (None, response).
    Branch-scoped + a form teacher is limited to their own students."""
    student = db.get_or_404(Student, student_id)
    from utils.branch_scope import can_access_branch
    from utils.access_control import teacher_form_student_ids
    if not can_access_branch(student.branch_id):
        return None, ('branch', 'That student belongs to another branch.')
    tids = teacher_form_student_ids()
    if tids is not None and student.id not in tids:
        return None, ('teacher', 'You can only view your own students.')
    return student, None


def _fmt_date(d):
    return d.strftime('%d %b %Y') if d else None


def _student_admission_block(student):
    """Application details that have no field of their own on the student
    record (previous school, origin, languages, entrance score…), shown on the
    profile so nothing typed at admission is lost. None when not admitted
    through Admissions or nothing extra was recorded."""
    try:
        a = student.admissions.order_by(None).first()
    except Exception:
        return None
    if a is None:
        return None
    rows = [(k, v) for k, v in (
        ('Previous school', a.previous_school), ('Country', a.country),
        ('State of origin', a.state_of_origin), ('L.G.A. of origin', a.lga),
        ('Languages at home', a.languages_spoken), ("Father's occupation", a.father_occupation),
        ('Entrance score', a.entrance_score), ('How they heard about us', a.source),
        ('Applied', _fmt_date(a.applied_date)), ('Admitted', _fmt_date(a.decision_date)),
        ('Admission notes', a.notes)) if v not in (None, '')]
    if not rows:
        return None
    try:
        url = url_for('admissions.applicant_detail', applicant_id=a.id)
    except Exception:
        url = None
    return {'application_no': a.application_no, 'url': url, 'rows': rows}


def _student_attendance_summary(sid):
    """Compact attendance snapshot for the profile page. Headline figures
    (donut, badge, present/late/absent day counts) are the CURRENT/latest
    term — what someone glancing at a student's profile actually wants to
    know ("how are they doing right now") — not a lifetime average that
    could be hiding a fine current term behind a rough one from a year ago.
    The cross-term 'overall' is still included, as secondary context.
    Returns None when the student has no attendance data or the attendance
    module can't be reached (never breaks the profile)."""
    try:
        from utils.attendance_profile import build_student_profile
        prof = build_student_profile(sid)
    except Exception:
        return None
    if not prof or not prof.get('terms'):
        return None
    overall = prof.get('overall') or {}
    latest = (prof.get('terms') or [None])[0] or {}
    thresh = prof.get('threshold')
    latest_pct = latest.get('percentage')
    return {
        # Current/latest term — the headline the card leads with.
        'percentage': latest_pct if latest_pct is not None else 0,
        'present_days': latest.get('full_days', 0),
        'late_days': latest.get('late_days', 0),
        'absent_days': latest.get('absent_days', 0),
        'term_name': latest.get('term'),
        'session_name': latest.get('session'),
        'warning': bool(thresh is not None and latest_pct is not None and latest_pct < thresh),
        'threshold': thresh,
        # Cross-term — secondary context (a "since we started tracking" line).
        'overall_percentage': overall.get('percentage', 0),
        'overall_present_days': overall.get('full_days', 0),
        'overall_late_days': overall.get('late_days', 0),
        'overall_absent_days': overall.get('absent_days', 0),
        'terms': overall.get('terms', 0),
        'url': url_for('attendance.attendance_app', tab='student', student_id=sid),
    }


def _student_comms_history(sid, limit=8):
    """Recent messages addressed to this student's parents (per-recipient), so
    the profile shows what the school has communicated. Read-only; returns an
    empty history if the comms module isn't present. Body is trimmed to a
    snippet — the full campaign lives in Communication."""
    try:
        from models.models_comms import Message, MessageRecipient
    except Exception:
        return {'count': 0, 'items': []}
    try:
        q = (db.session.query(MessageRecipient, Message)
             .join(Message, MessageRecipient.message_id == Message.id)
             .filter(MessageRecipient.student_id == sid)
             .order_by(MessageRecipient.created_at.desc()))
        total = q.count()
        rows = q.limit(limit).all()
    except Exception:
        return {'count': 0, 'items': []}
    items = []
    for rec, msg in rows:
        body = (rec.body or msg.body or '').strip()
        items.append({
            'title': msg.title or (msg.audience_label or 'Message'),
            'channel': msg.channel, 'status': rec.status,
            'snippet': (body[:120] + '…') if len(body) > 120 else body,
            'date': _fmt_date(rec.created_at.date() if rec.created_at else None),
            'sent': bool(rec.sent_at), 'read': bool(rec.read_at),
        })
    return {'count': total, 'items': items}


def _student_audit_history(sid, limit=50):
    """Recent audit-log entries targeting this student (edits, welfare, comms),
    newest first — the profile's searchable change history. Read-only; the
    append-only log already records who/when and (for edits) previous → new."""
    from models import AuditLog
    try:
        rows = (AuditLog.query
                .filter(AuditLog.target_type == 'student', AuditLog.target_id == sid)
                .order_by(AuditLog.created_at.desc())
                .limit(limit).all())
    except Exception:
        return []
    out = []
    for r in rows:
        out.append({
            'action': r.action,
            'user': r.user or 'unknown', 'role': r.role or '',
            'detail': r.detail or '',
            'when': r.created_at.strftime('%d %b %Y %H:%M') if r.created_at else '',
        })
    return out


def _sibling_suggestions(student):
    try:
        from utils.sibling_contacts import suggestions
        out = suggestions(student)
    except Exception:
        db.session.rollback()
        return []
    for r in out:
        r['url'] = url_for('main.view_student', student_id=r['id'])
        r['copy_url'] = url_for('main.copy_sibling_contacts', student_id=student.id, other_id=r['id'])
        r['not_url'] = url_for('main.not_siblings', student_id=student.id, other_id=r['id'])
    return out


def _view_admission_target(student):
    """The admission aggregate for each choice on the profile (current,
    target, gap), with each institution's own formula; None without a choice."""
    if not (student.target_university_id and student.target_course_id) and \
            not (student.target2_university_id and student.target2_course_id):
        return None
    try:
        from utils import admission_calc
        from utils.helpers import get_active_session
        sess = get_active_session()
        out = admission_calc.student_view(student, {}, sess.id if sess else None)
        out['report_url'] = url_for('results.student_report', student_id=student.id) + '#aspiration'
        return out
    except Exception:
        current_app.logger.exception('student profile: admission aggregate failed')
        return None


def _student_view_payload(student):
    """Everything the student detail page shows, JSON-serialisable."""
    # Latest term first and, within a term, the class they're in NOW (a student
    # moved between arms keeps an inactive enrolment for the arm they left).
    enrollments = student.enrollments.join(ClassArmAssignment).order_by(
        ClassArmAssignment.term_id.desc(), StudentEnrollment.is_active.desc(),
        StudentEnrollment.id.desc()).all()
    waec_results = student.waec_results.all()
    jamb_results = student.jamb_results.order_by(None).all() if hasattr(student.jamb_results, 'order_by') else student.jamb_results.all()
    latest_jamb = student.jamb_results.first()
    contacts = student.parent_contacts.all()
    discipline = sorted(student.discipline_records.all(), key=lambda r: (r.date or date.min), reverse=True)
    clinic = sorted(student.clinic_visits.all(), key=lambda v: (v.date or date.min), reverse=True)
    # Edit/welfare controls follow write permission (the route already enforces
    # branch + form-class scope), so a form teacher can manage their own student.
    can_manage = page_can_write()
    sid = student.id
    return {
        'student': {
            'id': sid, 'student_id': student.student_id, 'full_name': student.full_name,
            'first_name': student.first_name, 'gender': student.gender,
            'photo_url': __import__('utils.student_photo', fromlist=['x']).photo_src(student),
            'date_of_birth': _fmt_date(student.date_of_birth), 'age': student.age,
            'religion': student.religion, 'home_address': student.home_address,
            'hobbies': student.hobbies, 'stream': student.stream,
            'house': student.house, 'boarding_status': student.boarding_status,
            'waec_subjects': student.waec_subject_list or [],
            'jamb_subjects': student.jamb_subject_list or [],
            'jamb_target': student.jamb_target,
            'target_university': student.target_university_name,
            'target_course': student.target_course_name,
            'target_department': student.target_department,
            'target2_university': student.target2_university_name,
            'target2_course': student.target2_course_name,
            'career_goal': student.career_goal,
            'admission_status': student.admission_status,
            'admitted_university': (student.admitted_university.name if student.admitted_university else None),
            'admitted_course': (student.admitted_course.name if student.admitted_course else None),
            'is_graduated': bool(student.is_graduated),
            'graduated_on': (student.graduation_date.strftime('%d %b %Y') if student.graduation_date else ''),
        },
        'aspiration': _view_aspiration(student),
        'admission_target': _view_admission_target(student),
        'scholarships': [sc.as_dict() for sc in student.scholarships.all()],
        'identity': ({'nin': student.nin, 'jamb_reg_number': student.jamb_reg_number,
                      'jamb_profile_code': student.jamb_profile_code,
                      'waec_reg_number': student.waec_reg_number,
                      'serial_number': student.serial_number,
                      'waec_epin': student.waec_epin,
                      'neco_reg_number': student.neco_reg_number,
                      'neco_epin': student.neco_epin}
                     if student.has_identity else None),
        'medical': ({'blood_group': student.blood_group, 'genotype': student.genotype,
                     'allergies': student.allergies, 'medical_conditions': student.medical_conditions,
                     'disabilities': student.disabilities, 'medications': student.medications,
                     'medical_notes': student.medical_notes, 'emergency_medical': student.emergency_medical}
                    if student.has_medical and _can_medical() else None),
        'contacts': [{'name': c.name, 'is_primary': bool(c.is_primary),
                      'phone_number': c.phone_number, 'relationship': c.relationship} for c in contacts],
        # No contacts yet: offer a same-surname pupil's (likely a sibling's).
        'sibling_contacts': (_sibling_suggestions(student) if not contacts else []),
        'enrollments': [{'term': e.class_arm_assignment.term.name,
                         'session': (e.class_arm_assignment.term.session.name
                                     if e.class_arm_assignment.term.session else ''),
                         'active': bool(e.is_active),
                         'class': e.class_arm_assignment.school_class.name,
                         'arm': ('' if e.class_arm_assignment.arm.is_default
                                 else e.class_arm_assignment.arm.name)} for e in enrollments],
        'waec': {'count': len(waec_results),
                 'add_url': url_for('results.add_waec') + f'?student_id={sid}',
                 'view_url': url_for('results.view_waec_student', student_id=sid)},
        # NECO: shown when the candidate has NECO results / a NECO number, or the
        # school records NECO at all (not every school sits it).
        'neco': _student_neco_card(student),
        'jamb': {'latest': ({'year': latest_jamb.exam_year, 'score': latest_jamb.total_score}
                            if latest_jamb else None),
                 'add_url': url_for('results.add_jamb') + f'?student_id={sid}'},
        'discipline': [{'id': r.id, 'date': _fmt_date(r.date), 'category': r.category,
                        'severity': r.severity, 'description': r.description,
                        'action_taken': r.action_taken, 'reported_by': r.reported_by,
                        'delete_url': url_for('welfare.delete_discipline', record_id=r.id)} for r in discipline],
        'clinic': [{'id': v.id, 'date': _fmt_date(v.date), 'complaint': v.complaint,
                    'treatment': v.treatment, 'parent_notified': bool(v.parent_notified),
                    'attended_by': v.attended_by,
                    'delete_url': url_for('welfare.delete_clinic', visit_id=v.id)} for v in clinic],
        'attendance': _student_attendance_summary(sid),
        'admission': _student_admission_block(student),
        'communications': _student_comms_history(sid),
        # Change history is only shown to users who can manage the student, since
        # it can carry previous values of edited fields.
        'history': _student_audit_history(sid) if can_manage else None,
        'today': timeutil.today().isoformat(),
        'can_manage': can_manage,
        # Per-action grants (edit/delete/welfare) so Edit/Delete show only for a
        # user actually holding THAT specific permission, not just whatever the
        # 'roster' (view) subsection this page itself belongs to happens to be.
        'perms': current_section_perms(),
        'urls': {
            'list': url_for('main.students_list'),
            'self': url_for('main.view_student', student_id=sid),
            'edit': url_for('main.edit_student', student_id=sid),
            'graduate': url_for('promotion.unmark_graduate', student_id=sid) if student.is_graduated
                        else url_for('promotion.mark_graduate', student_id=sid),
            'exam_report': url_for('results.student_report', student_id=sid),
            'predictions': url_for('results.student_predictions', student_id=sid),
            'report_card': url_for('subjects.student_report_card', student_id=sid),
            'id_card': url_for('main.student_id_card', student_id=sid),
            'discipline_add': url_for('welfare.add_discipline', student_id=sid),
            'clinic_add': url_for('welfare.add_clinic', student_id=sid),
        },
        'discipline_categories': ['Lateness', 'Truancy', 'Uniform', 'Fighting', 'Rudeness',
                                  'Bullying', 'Property damage', 'Exam misconduct', 'Other'],
    }











def _student_neco_card(student):
    """NECO card on the student profile — always shown, like WAEC and JAMB."""
    count = student.neco_results.count()
    return {'count': count,
            'add_url': url_for('results.add_neco') + f'?student_id={student.id}',
            'view_url': url_for('results.view_neco_student', student_id=student.id)}

# Optional pastoral / identity / medical fields, shared by add + edit so the two
# code paths can never drift. Plain-text fields are stripped; identity numbers
# stay searchable; medical free-text lands in encrypted columns.
_OPTIONAL_STUDENT_FIELDS = (
    'house', 'boarding_status', 'nin', 'jamb_reg_number', 'jamb_profile_code',
    'waec_reg_number', 'serial_number', 'waec_epin', 'neco_reg_number', 'neco_epin',
    'blood_group', 'genotype', 'allergies', 'medical_conditions', 'disabilities',
    'medications', 'medical_notes', 'emergency_medical',
)


MEDICAL_FIELDS = ('blood_group', 'genotype', 'allergies', 'medical_conditions', 'disabilities',
                  'medications', 'medical_notes', 'emergency_medical')


def _can_medical():
    from utils.access_control import can_view_medical
    return can_view_medical()


def _apply_optional_student_fields(student, form, has=None):
    """Copy the optional identity/medical/pastoral fields from a form onto a
    student. ``has(key)`` decides whether a given field is present in this POST
    (so a partial edit never blanks fields it didn't submit); default: always."""
    from utils.security import strip_tags
    if has is None:
        has = lambda k: True   # noqa: E731
    medical_ok = _can_medical()
    for f in _OPTIONAL_STUDENT_FIELDS:
        # Staff without the medical permission never see these fields, so a
        # save from them must leave whatever is recorded untouched.
        if f in MEDICAL_FIELDS and not medical_ok:
            continue
        if has(f):
            val = (form.get(f) or '').strip()
            setattr(student, f, strip_tags(val) or None)


def _view_aspiration(student):
    """The chosen-course eligibility verdict + gap for the student profile.
    Best-effort — returns None if it can't be computed."""
    if not getattr(student, 'target_course_id', None):
        return None
    try:
        from utils.aspiration import course_eligibility, ELIGIBILITY_LABELS
        e = course_eligibility(student)
        e['status_label'] = ELIGIBILITY_LABELS.get(e.get('status'), e.get('status'))
        return e
    except Exception:
        return None


def _apply_aspiration_fields(student, form, has=None):
    """Copy the university-aspiration fields (target university/course/department)
    onto a student. ``has(key)`` gates presence so a partial edit never blanks
    what it didn't submit. FK ids are coerced to int-or-None."""
    from utils.security import strip_tags
    if has is None:
        has = lambda k: True   # noqa: E731
    if has('target_university_id'):
        student.target_university_id = form.get('target_university_id', type=int) or None
    if has('target_course_id'):
        student.target_course_id = form.get('target_course_id', type=int) or None
    if has('target_department'):
        student.target_department = strip_tags((form.get('target_department') or '').strip()) or None
    if has('target2_university_id'):
        student.target2_university_id = form.get('target2_university_id', type=int) or None
    if has('target2_course_id'):
        student.target2_course_id = form.get('target2_course_id', type=int) or None
    if has('career_goal'):
        student.career_goal = strip_tags((form.get('career_goal') or '').strip()) or None
    if has('admission_status'):
        val = (form.get('admission_status') or '').strip()
        student.admission_status = val if val in _ADMISSION_STATUSES else None
    if has('admitted_university_id'):
        student.admitted_university_id = form.get('admitted_university_id', type=int) or None
    if has('admitted_course_id'):
        student.admitted_course_id = form.get('admitted_course_id', type=int) or None


_ADMISSION_STATUSES = ('Applied', 'Offered', 'Admitted', 'Declined', 'Deferred')


def _apply_scholarships(student, form):
    """Replace a student's scholarships from repeatable form fields
    (scholarship_name[], scholarship_provider[], scholarship_amount[],
    scholarship_status[]). Only touched when the section is submitted."""
    if 'scholarship_name[]' not in form:
        return
    from models import StudentScholarship
    from utils.security import strip_tags
    names = form.getlist('scholarship_name[]')
    providers = form.getlist('scholarship_provider[]')
    amounts = form.getlist('scholarship_amount[]')
    statuses = form.getlist('scholarship_status[]')
    student.scholarships.delete()
    for i, nm in enumerate(names):
        nm = strip_tags((nm or '').strip())
        if not nm:
            continue
        try:
            amt = float(amounts[i]) if i < len(amounts) and str(amounts[i]).strip() else None
        except (TypeError, ValueError):
            amt = None
        db.session.add(StudentScholarship(
            student_id=student.id, name=nm,
            provider=strip_tags((providers[i] if i < len(providers) else '').strip()) or None,
            amount=amt,
            status=(statuses[i].strip() if i < len(statuses) and statuses[i].strip() else None)))


def _manageable_student_ids(ids):
    """Restrict a list of student ids to those the current user may bulk-edit:
    branch-scoped, and a teacher only their own form-class students. Prevents a
    crafted id list from touching another branch's (or class's) students."""
    from utils.branch_scope import scope_query
    from utils.access_control import teacher_form_student_ids
    allowed = {s.id for s in scope_query(
        Student.query.filter(Student.id.in_(ids)), Student).all()}
    tids = teacher_form_student_ids()
    if tids is not None:
        allowed &= tids
    return [i for i in ids if i in allowed]


def _update_roster(class_id, arm_id=None):
    """The active students the caller may bulk-edit within one class (and
    optionally one arm) for the active term — the search scope for paste
    *update* mode, so matching never has to scan every student in the school.
    Empty when the class/arm has no current-term enrolments, the caller has
    no manageable students there, or there's no active term at all."""
    active_term = get_active_term()
    if not active_term:
        return []
    from utils.branch_scope import scope_query
    from utils.access_control import teacher_form_student_ids
    q = (scope_query(Student.query, Student)
         .filter(Student.is_active == True)
         .join(StudentEnrollment, StudentEnrollment.student_id == Student.id)
         .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
         .filter(StudentEnrollment.is_active == True,
                 ClassArmAssignment.term_id == active_term.id,
                 ClassArmAssignment.class_id == class_id))
    if arm_id:
        q = q.filter(ClassArmAssignment.arm_id == arm_id)
    students = q.all()
    tids = teacher_form_student_ids()
    if tids is not None:
        students = [s for s in students if s.id in tids]
    return students










def _int_ids(raw_ids):
    """Coerce a list of form values to a clean list of ints (drops bad values)."""
    out = []
    for i in raw_ids:
        try:
            out.append(int(i))
        except (TypeError, ValueError):
            continue
    return out






def _trash_payload():
    """Soft-deleted students the current user may act on — branch- and
    teacher-scoped (a form teacher only sees their own students' trash)."""
    from utils.branch_scope import scope_query
    from utils.access_control import teacher_form_student_ids, page_can_write
    q = scope_query(Student.query.filter_by(is_active=False), Student)
    tids = teacher_form_student_ids()
    if tids is not None:
        q = q.filter(Student.id.in_(tids or [-1]))
    students = q.order_by(Student.surname, Student.first_name).all()
    ids = [s.id for s in students] or [-1]
    # Last class each student was in (latest term they were enrolled in).
    last_class = {}
    try:
        from models import Term
        rows = (db.session.query(StudentEnrollment.student_id, ClassArmAssignment, Term)
                .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                .join(Term, ClassArmAssignment.term_id == Term.id)
                .filter(StudentEnrollment.student_id.in_(ids))
                .all())
        rows.sort(key=lambda r: (r[2].start_date or date.min, r[2].id))
        for sid, caa, term in rows:      # later terms overwrite earlier ones
            last_class[sid] = (caa.display_name, (term.session.name if term.session else ''))
    except Exception:
        db.session.rollback()
    # Who deleted each one (newest delete entry in the audit log, when recorded).
    deleted_by = {}
    try:
        from models import AuditLog
        for a in (AuditLog.query.filter(AuditLog.action == 'delete_student', AuditLog.target_type == 'student',
                                        AuditLog.target_id.in_(ids))
                  .order_by(AuditLog.created_at.asc()).all()):
            deleted_by[a.target_id] = (a.user or '', a.created_at)
    except Exception:
        db.session.rollback()
    photo_ids = set()
    try:
        from models import StudentPhoto
        photo_ids = __import__('utils.student_photo', fromlist=['x']).versions(ids)
    except Exception:
        db.session.rollback()

    def _when(s):
        by = deleted_by.get(s.id)
        dt = (by[1] if by and by[1] else None) or s.updated_at
        return dt.strftime('%Y-%m-%d') if dt else ''

    return {
        'students': [{
            'id': s.id, 'full_name': s.full_name, 'student_id': s.student_id,
            'surname': s.surname or '', 'first_name': s.first_name or '',
            'gender': s.gender, 'stream': s.stream,
            'is_graduated': bool(s.is_graduated),
            'last_class': (last_class.get(s.id) or ('', ''))[0],
            'last_session': (last_class.get(s.id) or ('', ''))[1],
            'deleted_on': _when(s),
            'deleted_by': (deleted_by.get(s.id) or ('', None))[0],
            'photo_url': __import__('utils.student_photo', fromlist=['x']).src(s.id, photo_ids[s.id]) if s.id in photo_ids else '',
            'view_url': url_for('main.view_student', student_id=s.id),
            'restore_url': url_for('main.restore_student', student_id=s.id),
            'purge_url': url_for('main.purge_student', student_id=s.id),
        } for s in students],
        'today': timeutil.today().isoformat(),
        'can_manage': page_can_write(),
        # Trash-view access (students.trash) is separate from restore/purge
        # (students.restore / students.purge) -- canWrite(d,'restore'|'purge')
        # drives each button individually; can_manage above stays as-is for
        # callers that haven't moved to the per-action checks yet.
        'perms': current_section_perms(),
        'urls': {
            'list': url_for('main.students_list'),
            'bulk_restore': url_for('main.bulk_restore_students'),
            'bulk_purge': url_for('main.bulk_purge_students'),
        },
    }






def _bulk_no_selection():
    if _wants_json():
        return jsonify({'ok': False, 'error': 'No students selected.'}), 400
    flash('No students selected.', 'error')
    return redirect(url_for('main.students_trash'))


def _trash_scope(query):
    """Limit a soft-deleted-student query to the user's branch + form-teacher
    scope, so bulk restore/purge can never touch out-of-scope records."""
    from utils.branch_scope import scope_query
    from utils.access_control import teacher_form_student_ids
    query = scope_query(query, Student)
    tids = teacher_form_student_ids()
    if tids is not None:
        query = query.filter(Student.id.in_(tids or [-1]))
    return query
























# ============================================================================
# API ENDPOINTS FOR AJAX
# ============================================================================





# ============================================================================
# STUDENT EXPORT FUNCTIONALITY
# ============================================================================



def export_students_excel(student_data, fields, font_size=None, title=None):
    """Export students to Excel format with selected fields — a responsive,
    proportionally-weighted column layout (like the Word/PDF/image exports)
    instead of a fixed per-field width, so a handful of selected fields still
    spread across the full sheet instead of leaving it mostly blank. 16pt by
    default (or the user-picked export font size); row heights auto-adjust to
    fit wrapped text."""
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
    from io import BytesIO
    from flask import Response
    from utils.student_export import clamp_font_size

    FONT_SIZE = clamp_font_size(font_size, 16)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students"
    
    # Styles
    header_font = Font(bold=True, size=FONT_SIZE, color='FFFFFF')
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    data_font = Font(size=FONT_SIZE)
    border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    left_align = Alignment(horizontal='left', vertical='top', wrap_text=True)

    # Proportional weight per field, same idea as the Word/PDF exports: wide
    # free-text fields get much more room, short codes/labels get little, and
    # everything else is roughly even — then it's all scaled to fill a fixed
    # total-width budget so however many fields are selected, the sheet uses
    # its full width instead of leaving fixed-width columns with blank space
    # trailing off to the right.
    WRAP_FIELDS = {'home address', 'hobbies'}
    NARROW_FIELDS = {'gender', 'age'}

    def _weight(field_name):
        k = field_name.lower()
        if k in WRAP_FIELDS:
            return 3.0
        if k in NARROW_FIELDS:
            return 0.6
        return 1.4

    SN_WIDTH = 6
    TOTAL_WIDTH = 190   # character-width units to spread across all data columns
    weights = [_weight(f) for f in fields]
    total_weight = sum(weights) or 1
    col_widths = {f: max(9, round(TOTAL_WIDTH * w / total_weight)) for f, w in zip(fields, weights)}
    
    # Title row
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(fields) + 1)
    title_cell = ws['A1']
    title_cell.value = (title or '').strip() or 'STUDENTS LIST'
    title_cell.font = Font(bold=True, size=FONT_SIZE + 2)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = max(32, (FONT_SIZE + 2) * 2)
    
    # Empty row
    ws.row_dimensions[2].height = 10
    
    # Header row (row 3)
    header_row = 3
    ws.cell(row=header_row, column=1, value='S/N')
    ws.cell(row=header_row, column=1).font = header_font
    ws.cell(row=header_row, column=1).fill = header_fill
    ws.cell(row=header_row, column=1).border = border
    ws.cell(row=header_row, column=1).alignment = center_align
    ws.column_dimensions['A'].width = SN_WIDTH
    
    for col, field in enumerate(fields, 2):
        cell = ws.cell(row=header_row, column=col, value=field)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
        cell.alignment = center_align
        
        # Set column width
        col_letter = get_column_letter(col)
        ws.column_dimensions[col_letter].width = col_widths[field]
    
    ws.row_dimensions[header_row].height = max(30, FONT_SIZE * 1.9)
    
    # Data rows
    for idx, student in enumerate(student_data, 1):
        row = idx + 3
        
        # S/N column
        sn_cell = ws.cell(row=row, column=1, value=idx)
        sn_cell.border = border
        sn_cell.alignment = Alignment(horizontal='center', vertical='top')
        sn_cell.font = data_font
        
        # Track max lines needed for this row
        max_lines = 1
        
        for col, field in enumerate(fields, 2):
            value = formula_guard(str(student.get(field, '') or ''))
            cell = ws.cell(row=row, column=col, value=value)
            cell.border = border
            cell.alignment = left_align
            cell.font = data_font
            
            # Estimate lines needed based on column width and text length. At
            # 16pt roughly 0.8 characters fit per width-unit (vs ~1.2 at the
            # old 10pt) — fewer, wider characters per line; scaled for
            # whatever font size was actually picked (bigger font, fewer
            # characters fit per width-unit).
            col_width = col_widths[field]
            chars_per_line = int(col_width * 0.8 * 16 / FONT_SIZE)
            if chars_per_line > 0 and len(value) > 0:
                lines_needed = max(1, -(-len(value) // chars_per_line))  # Ceiling division
                # Also count actual newlines in the text
                lines_needed = max(lines_needed, value.count('\n') + 1)
                max_lines = max(max_lines, lines_needed)

        # Set row height based on content (22 points per line at 16pt, scaled
        # to the picked font size; minimum 26)
        row_height = max(26, max_lines * 22 * FONT_SIZE / 16)
        ws.row_dimensions[row].height = row_height
    
    # Footer row
    footer_row = len(student_data) + 4
    ws.cell(row=footer_row, column=1, value=f'Total: {len(student_data)} students')
    ws.cell(row=footer_row, column=1).font = Font(bold=True, size=FONT_SIZE)
    
    return xlsx_response(wb, 'students_export.xlsx')


def export_students_word(student_data, fields, font_size=None, title=None):
    """Branded, A4-landscape students Word export (shared builder)."""
    from utils.school import school_profile
    from utils.student_export import students_word
    headers = ['S/N'] + list(fields)
    rows = [[str(i)] + [('' if s.get(f) is None else str(s.get(f, ''))) for f in fields]
            for i, s in enumerate(student_data, 1)]
    return students_word(rows, headers, school_profile(), total=len(student_data),
                         filename='students_export.docx', font_size=font_size, title=title)


def export_students_pdf(student_data, fields, font_size=None, title=None):
    """Branded, A4-fitting students PDF (masthead + navy table + footer), paginated."""
    from io import BytesIO
    from utils.school import school_profile
    from utils.student_export import students_pdf
    headers = ['S/N'] + list(fields)
    rows = [[str(i)] + [('' if s.get(f) is None else str(s.get(f, ''))) for f in fields]
            for i, s in enumerate(student_data, 1)]
    data = students_pdf(rows, headers, school_profile(), total=len(student_data), font_size=font_size, title=title)
    return pdf_response(BytesIO(data), 'students_export.pdf', inline=False)


def export_students_image(student_data, fields, font_size=None, title=None):
    """Branded, A4-page students image. One A4 page per image; the client loops
    over pages using the X-Total-Pages header so a long list downloads as several
    images."""
    from flask import Response, request
    from utils.school import school_profile
    from utils.student_export import students_image_pages
    headers = ['S/N'] + list(fields)
    rows = [[str(i)] + [('' if s.get(f) is None else str(s.get(f, ''))) for f in fields]
            for i, s in enumerate(student_data, 1)]
    pages = students_image_pages(rows, headers, school_profile(), total=len(student_data), font_size=font_size, title=title)
    page = request.args.get('page', type=int) or 1
    page = max(1, min(page, len(pages)))
    suffix = '' if len(pages) == 1 else ('_p%d' % page)
    return Response(pages[page - 1], mimetype='image/png', headers={
        'Content-Disposition': 'attachment; filename="students_export%s.png"' % suffix,
        'X-Total-Pages': str(len(pages)), 'Access-Control-Expose-Headers': 'X-Total-Pages'})


def wrap_text(draw, text, max_width, font):
    """Wrap text to fit within max_width, returns list of lines"""
    if not text:
        return ['']
    
    text = str(text).strip()
    if not text:
        return ['']
    
    # Check if text already fits on one line
    bbox = draw.textbbox((0, 0), text, font=font)
    if bbox[2] - bbox[0] <= max_width:
        return [text]
    
    # Split into words
    words = text.split()
    if not words:
        return ['']
    
    lines = []
    current_line = []
    
    for word in words:
        # Check if adding this word exceeds the width
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            # If current line has words, save it
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                # Word is too long, need to break it
                lines.append(break_long_word(draw, word, max_width, font))
                current_line = []
    
    # Don't forget the last line
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines if lines else ['']


def break_long_word(draw, word, max_width, font):
    """Break a long word that doesn't fit, adding ellipsis if needed"""
    for i in range(len(word), 0, -1):
        truncated = word[:i]
        bbox = draw.textbbox((0, 0), truncated, font=font)
        if bbox[2] - bbox[0] <= max_width:
            if i < len(word):
                # Try to fit with ellipsis
                with_ellipsis = word[:max(1, i-2)] + '..'
                bbox2 = draw.textbbox((0, 0), with_ellipsis, font=font)
                if bbox2[2] - bbox2[0] <= max_width:
                    return with_ellipsis
            return truncated
    return word[:1] if word else ''

# Auto-export every module-level name (incl. the underscore helpers) so the
# route submodules below can `from routes.main import *` and see them.
__all__ = [_n for _n in dir() if not _n.startswith('__')]

# Importing the submodules registers their routes on main_bp.
from . import branches, dashboard, students, misc  # noqa: E402,F401
