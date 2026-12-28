"""
Settings, Backup, and Configuration routes
"""
from flask import (Blueprint, render_template, request, redirect, url_for, flash,
                   Response, send_file, session, jsonify, current_app)
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import shutil
import json
from models import (
    db, SchoolSettings, GradeScale, AssessmentType, TimetableSlot,
    Student, AcademicSession, Term, User
)
from utils.helpers import login_required
from utils.access_control import (central_admin_required, is_admin,
                                  can_access_module, can_manage_ocr_settings,
                                  can_manage_payment_settings)
from utils.security import rate_limited
from utils.audit import log_action

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')


@settings_bp.before_request
def _settings_admin_only():
    """The whole settings area — school config, grading scale, assessment
    weights, timetable slots, database backup/restore and user management — is
    an administrative surface. Gate every route (GET pages included) behind
    administrative surface, gated behind the 'settings' module. Admins always
    pass; a non-admin needs the module granted. The most sensitive routes (user
    accounts, branches, database backup/restore) layer a stricter central-admin
    check on top of this, so a delegated settings user still cannot reach them."""
    if not session.get('logged_in'):
        return redirect(url_for('auth.login'))
    if not (is_admin() or can_access_module('settings')):
        flash('You do not have access to that section.', 'error')
        return redirect(url_for('main.dashboard'))
    return None


# --- SPA helpers (no-reload React shell + JSON-aware action responses) -------
from utils.spa import section_responders
_wants_json, _render, _ok, _err = section_responders(
    'settings/app.html', 'settings_json', 'settings.index')


def _settings_dict():
    return {s.key: s.value for s in SchoolSettings.query.all()}


# ============================================================================
# SCHOOL SETTINGS
# ============================================================================

@settings_bp.route('/')
@login_required
def index():
    """Settings main page"""
    from utils.branch_scope import is_central
    return _render({
        'page': 'index',
        'is_central': is_central(),
        'is_admin': is_admin(),
        'urls': {
            'school': url_for('settings.school_settings'),
            'academic': url_for('settings.academic_settings'),
            'grades': url_for('settings.grades_list'),
            'traits': url_for('settings.traits_list'),
            'assessments': url_for('settings.assessments_list'),
            'timetable_slots': url_for('settings.timetable_slots'),
            'users': url_for('users.index'),
            'branches': url_for('settings.branches'),
            'backup': url_for('settings.backup_page'),
            'audit': url_for('settings.audit_log'),
            'ocr': url_for('settings.ocr_settings'),
            'notifications': url_for('settings.notification_prefs'),
            'staff_alerts': url_for('settings.staff_alerts') if is_admin() else None,
            'test_student': url_for('settings.test_student') if is_admin() else None,
            'performance': url_for('settings.performance'),
            'admissions': url_for('settings.admissions_data'),
            'exam_subjects': url_for('settings.exam_subjects'),
            'waec_numbers': url_for('settings.waec_numbers') if is_admin() else None,
            'payments': url_for('settings.payments_settings') if can_manage_payment_settings() else None,
            'error_log': url_for('main.error_log'),
            'share': url_for('main.share_app'),
            'invites': _safe_url('staff_onboarding.invites'),
            'people': _safe_url('users.index'),
        },
        'health': _settings_health(),
    })


def _safe_url(ep, **kw):
    try:
        return url_for(ep, **kw)
    except Exception:
        return None


def _settings_health():
    """A few at-a-glance signals for the settings home (each best-effort)."""
    from utils import timeutil as _tu
    out = {}
    now = _tu.now()
    try:
        from flask import current_app
        from utils.backup import list_backups
        bk = list_backups(current_app)
        last = max((b['modified'] for b in bk if b.get('modified')), default=None)
        from utils.backup import backup_age_days
        out['backup_days'] = backup_age_days(last)
        out['backups'] = len(bk)
    except Exception:
        pass
    try:
        from utils import payments as pay_gw
        out['payments_on'] = bool(pay_gw.is_configured())
    except Exception:
        pass
    try:
        from utils.error_tracking import recent_errors
        cutoff = (now - __import__('datetime').timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
        out['errors_24h'] = sum(1 for e in recent_errors(500) if (e.get('ts') or '') >= cutoff)
    except Exception:
        pass
    try:
        from models import Branch, StaffSignup
        out['branches'] = Branch.query.filter_by(is_active=True).count()
        out['pending_signups'] = StaffSignup.query.filter_by(status='pending').count()
    except Exception:
        pass
    try:
        out['users'] = User.query.filter_by(is_active=True).count()
    except Exception:
        pass
    return out


@settings_bp.route('/audit')
@central_admin_required
def audit_log():
    """Audit-trail viewer inside the settings app (central-admin only).

    The audit log is append-only evidence of who did what — this surfaces it in
    the React settings section with the same filters as the classic /audit page
    (free-text search, action, user, date range) and page-by-page navigation."""
    from models import AuditLog, Branch
    from datetime import datetime as _dt
    from utils.search import like_term, ilike_contains

    page = request.args.get('page', 1, type=int)
    q = (request.args.get('q') or '').strip()
    action = (request.args.get('action') or '').strip()
    user = (request.args.get('user') or '').strip()
    from_s = (request.args.get('from') or '').strip()
    to_s = (request.args.get('to') or '').strip()

    query = AuditLog.query
    if q:
        like = like_term(q)
        query = query.filter(db.or_(AuditLog.action.ilike(like, escape='\\'),
                                    AuditLog.detail.ilike(like, escape='\\'),
                                    AuditLog.user.ilike(like, escape='\\'),
                                    AuditLog.target_label.ilike(like, escape='\\')))
    if action:
        query = query.filter(AuditLog.action == action)
    if user:
        query = query.filter(ilike_contains(AuditLog.user, user))
    try:
        if from_s:
            query = query.filter(AuditLog.created_at >= _dt.strptime(from_s, '%Y-%m-%d'))
        if to_s:
            d = _dt.strptime(to_s, '%Y-%m-%d')
            query = query.filter(AuditLog.created_at < d.replace(hour=23, minute=59, second=59))
    except ValueError:
        pass

    logs = query.order_by(AuditLog.created_at.desc()).paginate(page=page, per_page=50, error_out=False)
    actions = [a[0] for a in db.session.query(AuditLog.action).distinct().order_by(AuditLog.action).all()]
    branch_names = {b.id: b.name for b in Branch.query.all()}

    def _row(l):
        return {
            'id': l.id,
            'created_at': l.created_at.strftime('%d %b %Y, %H:%M') if l.created_at else '',
            'day': l.created_at.strftime('%Y-%m-%d') if l.created_at else '',
            'day_label': l.created_at.strftime('%A, %d %B %Y') if l.created_at else '',
            'time': l.created_at.strftime('%H:%M') if l.created_at else '',
            'user': l.user or '—',
            'role': l.role or '',
            'action': l.action,
            'target_type': l.target_type or '',
            'target_label': l.target_label or '',
            'branch': branch_names.get(l.branch_id) or '',
            'detail': l.detail or '',
            'ip_address': l.ip_address or '',
            'user_agent': l.user_agent or '',
        }

    from datetime import timedelta as _tdl
    from utils.timeutil import now as _tznow
    _now = _tznow()
    _today = _now.replace(hour=0, minute=0, second=0, microsecond=0)
    _wk = AuditLog.query.filter(AuditLog.created_at >= _today - _tdl(days=6))
    stats = {
        'today': AuditLog.query.filter(AuditLog.created_at >= _today).count(),
        'week': _wk.count(),
        'people': _wk.with_entities(AuditLog.user).distinct().count(),
        'risky': _wk.filter(db.or_(AuditLog.action.ilike('%delete%'), AuditLog.action.ilike('%restore%'),
                                   AuditLog.action.ilike('%permission%'), AuditLog.action.ilike('%password%'))).count(),
        'today_iso': _today.strftime('%Y-%m-%d'),
        'week_iso': (_today - _tdl(days=6)).strftime('%Y-%m-%d'),
        'month_iso': (_today - _tdl(days=29)).strftime('%Y-%m-%d'),
    }
    return _render({
        'page': 'audit',
        'stats': stats,
        'logs': [_row(l) for l in logs.items],
        'actions': actions,
        'filters': {'q': q, 'action': action, 'user': user, 'from': from_s, 'to': to_s},
        'pagination': {
            'page': logs.page or 1, 'pages': logs.pages or 1, 'total': logs.total or 0,
            'has_prev': logs.has_prev, 'has_next': logs.has_next,
            'prev_page': (logs.page or 1) - 1, 'next_page': (logs.page or 1) + 1,
        },
        'base_url': url_for('settings.audit_log'),
        'back_url': url_for('settings.index'),
    })


@settings_bp.route('/performance', methods=['GET', 'POST'])
@central_admin_required
def performance():
    """Observability: the most-recent slow requests and slow SQL queries this
    worker has seen, plus the active thresholds. Backed by the in-process ring
    buffers in utils.perf_logging (no DB, no shell access to logs needed)."""
    from utils.perf_logging import (recent_slow_requests, recent_slow_queries,
                                     clear_perf_buffers)
    if request.method == 'POST':
        clear_perf_buffers()
        flash('Cleared the captured performance samples.', 'success')
        return redirect(url_for('settings.performance'))
    reqs, qs = recent_slow_requests(100), recent_slow_queries(100)
    return render_template(
        'settings/performance.html',
        slow_requests=reqs[:50],
        slow_queries=qs[:50],
        req_groups=_perf_groups(reqs, lambda r: f"{r.get('method', '')} {_norm_path(r.get('path', ''))}"),
        query_groups=_perf_groups(qs, lambda q: _norm_sql(q.get('sql', ''))),
        req_ms=current_app.config.get('SLOW_REQUEST_MS', 1500),
        query_ms=current_app.config.get('SLOW_QUERY_MS', 500),
    )


def _norm_path(path):
    """/students/164/edit → /students/:id/edit, so one slow page isn't split
    across every record it was opened for."""
    import re as _re
    return _re.sub(r'/\d+(?=/|$)', '/:id', path or '')


def _norm_sql(sql):
    """Literal values → ?, so the same query with different ids groups together."""
    import re as _re
    sql = _re.sub(r"'(?:[^']|'')*'", '?', sql or '')
    sql = _re.sub(r'\b\d+(\.\d+)?\b', '?', sql)
    return _re.sub(r'\(\s*\?(\s*,\s*\?)+\s*\)', '(?, …)', sql)


def _perf_groups(rows, key):
    """Group samples by a key: how often, average, worst and last seen, and the
    total time lost — sorted by total, which is what's worth fixing first."""
    groups = {}
    for r in rows:
        k = key(r)
        g = groups.setdefault(k, {'key': k, 'n': 0, 'total': 0, 'worst': 0, 'last': r.get('at'), 'sample': r})
        g['n'] += 1
        g['total'] += r.get('ms') or 0
        if (r.get('ms') or 0) > g['worst']:
            g['worst'] = r.get('ms') or 0
            g['sample'] = r
    out = sorted(groups.values(), key=lambda g: -g['total'])
    for g in out:
        g['avg'] = round(g['total'] / g['n']) if g['n'] else 0
    return out


def _resolve_named(model, text, extra=None):
    """Find a row by exact (case-insensitive) name, then an exact ``extra`` column
    (e.g. abbreviation), then a single fuzzy name match. Returns None if nothing
    matches or a fuzzy search is ambiguous."""
    from sqlalchemy import func
    text = (text or '').strip()
    if not text:
        return None
    row = model.query.filter(func.lower(model.name) == text.lower()).first()
    if row:
        return row
    if extra is not None:
        row = model.query.filter(func.lower(extra) == text.lower()).first()
        if row:
            return row
    hits = model.query.filter(model.name.ilike(f'%{text}%')).limit(2).all()
    return hits[0] if len(hits) == 1 else None


def _import_cutoffs(text, create_missing=False):
    """Bulk-load per-university course cut-offs from pasted rows. Each row is
    ``University, Course, Cut-off`` (comma, tab or pipe separated). Universities
    and courses are matched by name or abbreviation (case-insensitive); unmatched
    rows are skipped and reported. Returns a summary string."""
    from models import University, Course, UniversityCourse
    uni_by, courses = {}, {}
    for u in University.query.all():
        uni_by[u.name.strip().lower()] = u
        if u.abbreviation:
            uni_by[u.abbreviation.strip().lower()] = u
    for c in Course.query.all():
        courses[c.name.strip().lower()] = c
    added = updated = made = 0
    skipped = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        sep = '\t' if '\t' in line else ('|' if '|' in line else ',')
        parts = [p.strip() for p in line.split(sep)]
        if len(parts) < 3:
            skipped.append(str(n)); continue
        # A header row ("University, Course, Cut-off") — the first cell is literally
        # a header word and the last cell has no number. Skipped silently.
        if parts[0].lower() in ('university', 'institution', 'school') \
                and not any(ch.isdigit() for ch in parts[-1]):
            continue
        uname, cname, cval = parts[0], parts[1], parts[2]
        digits = ''.join(ch for ch in cval if ch.isdigit())
        if not digits:
            skipped.append(str(n)); continue
        cutoff = max(0, min(int(digits), 400))
        u = uni_by.get(uname.lower())
        if not u:
            skipped.append(f'{n}(uni)'); continue
        c = courses.get(cname.lower())
        if not c:
            if not create_missing:
                skipped.append(f'{n}(course)'); continue
            c = Course(name=cname, base_cutoff=cutoff, is_active=True)
            db.session.add(c); db.session.flush()
            courses[cname.lower()] = c; made += 1
        row = UniversityCourse.query.filter_by(university_id=u.id, course_id=c.id).first()
        if row:
            row.jamb_cutoff = cutoff; row.is_active = True; updated += 1
        else:
            db.session.add(UniversityCourse(university_id=u.id, course_id=c.id,
                                            jamb_cutoff=cutoff, is_active=True))
            added += 1
    db.session.commit()
    msg = f'Imported {added} new, updated {updated}'
    if made:
        msg += f', created {made} course(s)'
    if skipped:
        msg += f'. Skipped {len(skipped)} row(s): ' + ', '.join(skipped[:10])
    return msg


@settings_bp.route('/admission-formulas', methods=['GET', 'POST'])
@central_admin_required
def admission_formulas():
    """How each institution calculates its admission aggregate (JAMB, PUTME,
    O'level), and each course's aggregate cut-off. Students see their target
    from these."""
    from models import db, University, Course, AdmissionFormula, AdmissionCutoff
    from utils import admission_calc as ac
    ac.ensure_presets()
    uid = request.values.get('u', type=int)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'save':
            f, err = ac.save_formula(request.form.get('university_id') or 0, request.form)
            if err:
                flash(err, 'warning')
            else:
                uid = f.university_id
                log_action('update', f'Admission formula for {f.university.name}', target_type='admission_formula', target_id=f.id)
                flash(f'Saved the formula for {f.university.name}.', 'success')
        elif action == 'remove' and uid:
            f = AdmissionFormula.query.filter_by(university_id=uid).first()
            if f is not None:
                db.session.delete(f)
                db.session.commit()
                flash('Formula removed. Students choosing this institution see the common 50/50 method.', 'success')
            uid = None
        elif action == 'cutoff' and uid:
            try:
                agg = float(request.form.get('aggregate') or '')
                course = db.session.get(Course, request.form.get('course_id', type=int) or 0)
                scale = ac.formula_dict(ac.formula_for(db.session.get(University, uid)))['scale'] or 100
                if course is None or not (0 < agg <= scale):
                    raise ValueError
            except ValueError:
                flash('Choose a course and an aggregate between 1 and the institution’s highest aggregate.', 'warning')
            else:
                row = AdmissionCutoff.query.filter_by(university_id=uid, course_id=course.id).first()
                if row is None:
                    row = AdmissionCutoff(university_id=uid, course_id=course.id, aggregate=agg)
                    db.session.add(row)
                row.aggregate = agg
                row.session = (request.form.get('session') or '').strip()[:20] or None
                db.session.commit()
                flash(f'Cut-off for {course.name} saved.', 'success')
        elif action == 'cutoff_delete' and uid:
            row = db.session.get(AdmissionCutoff, request.form.get('id', type=int) or 0)
            if row is not None and row.university_id == uid:
                db.session.delete(row)
                db.session.commit()
                flash('Cut-off removed; the estimate is used again.', 'success')
        return redirect(url_for('settings.admission_formulas', u=uid) if uid else url_for('settings.admission_formulas'))

    formulas = [ac.formula_dict(f) for f in AdmissionFormula.query.all()]
    formulas.sort(key=lambda d: d['university'])
    have = {d['university_id'] for d in formulas}
    others = [u for u in University.query.filter_by(is_active=True).order_by(University.name).all() if u.id not in have]
    cur = edit = None
    cutoffs, courses = [], []
    if uid:
        cur = db.session.get(University, uid)
        if cur is not None:
            edit = ac.formula_dict(ac.formula_for(cur), cur)
            cutoffs = (AdmissionCutoff.query.filter_by(university_id=uid)
                       .join(Course, Course.id == AdmissionCutoff.course_id).order_by(Course.name).all())
            courses = Course.query.filter_by(is_active=True).order_by(Course.name).all()
    return render_template('settings/admission_formulas.html', formulas=formulas, others=others, cur=cur,
                           edit=edit, cutoffs=cutoffs, courses=courses, grades=ac.CREDITS, margin=ac.MARGIN_PCT,
                           rules=ac.RULES, mult_in=ac.mult_input)


@settings_bp.route('/admissions', methods=['GET', 'POST'])
@central_admin_required
def admissions_data():
    """Manage the university-aspiration reference data: universities (with their
    competitive cut-off bump), courses (department, base competitive JAMB cut-off,
    JAMB/WAEC subject requirements), and a one-click seed of the starter set."""
    from models import University, Course
    if request.method == 'POST':
        action = request.form.get('action')
        try:
            if action == 'seed':
                from utils.university_seed import seed_university_data
                res = seed_university_data()
                flash(f"Seeded {res['universities']} institutions, {res['courses']} courses, "
                      f"{res['overrides']} cut-off overrides"
                      + (f", upgraded {res['updated']} course requirement(s)." if res.get('updated') else "."),
                      'success')
            elif action == 'save_university':
                uid = request.form.get('id', type=int)
                u = db.session.get(University, uid) if uid else University()
                u.name = (request.form.get('name') or '').strip()
                u.abbreviation = (request.form.get('abbreviation') or '').strip() or None
                u.state = (request.form.get('state') or '').strip() or None
                u.ownership = (request.form.get('ownership') or '').strip() or None
                u.cutoff_bump = request.form.get('cutoff_bump', type=int) or 0
                if 'is_active' in request.form or not uid:
                    u.is_active = request.form.get('is_active') != '0'
                if not u.name:
                    flash('University name is required.', 'error')
                else:
                    if not uid:
                        db.session.add(u)
                    db.session.commit()
                    flash('University saved.', 'success')
            elif action == 'delete_university':
                u = db.session.get(University, request.form.get('id', type=int))
                n = _aspiration_use('university', u.id) if u else 0
                if u and n:
                    flash(f'{plural_s(n, "student")} chose {u.name} — switch it off instead of deleting it.', 'error')
                elif u:
                    UniversityCourseModel().query.filter_by(university_id=u.id).delete()
                    db.session.delete(u); db.session.commit(); flash('Institution deleted.', 'success')
            elif action == 'toggle_university':
                u = db.session.get(University, request.form.get('id', type=int))
                if u:
                    u.is_active = not u.is_active
                    db.session.commit()
                    flash(f'{u.name} is {"shown to students again" if u.is_active else "hidden from students’ choices"}.', 'success')
            elif action == 'save_course':
                cid = request.form.get('id', type=int)
                c = db.session.get(Course, cid) if cid else Course()
                c.name = (request.form.get('name') or '').strip()
                c.department = (request.form.get('department') or '').strip() or None
                c.base_cutoff = request.form.get('base_cutoff', type=int) or 180
                c.jamb_subjects = (request.form.get('jamb_subjects') or '').strip() or None
                c.waec_subjects = (request.form.get('waec_subjects') or '').strip() or None
                if 'is_active' in request.form or not cid:
                    c.is_active = request.form.get('is_active') != '0'
                if not c.name:
                    flash('Course name is required.', 'error')
                else:
                    if not cid:
                        db.session.add(c)
                    db.session.commit()
                    flash('Course saved.', 'success')
            elif action == 'delete_course':
                c = db.session.get(Course, request.form.get('id', type=int))
                n = _aspiration_use('course', c.id) if c else 0
                if c and n:
                    flash(f'{plural_s(n, "student")} chose {c.name} — switch it off instead of deleting it.', 'error')
                elif c:
                    UniversityCourseModel().query.filter_by(course_id=c.id).delete()
                    db.session.delete(c); db.session.commit(); flash('Course deleted.', 'success')
            elif action == 'toggle_course':
                c = db.session.get(Course, request.form.get('id', type=int))
                if c:
                    c.is_active = not c.is_active
                    db.session.commit()
                    flash(f'{c.name} is {"shown to students again" if c.is_active else "hidden from students’ choices"}.', 'success')
            elif action == 'save_override':
                from models import UniversityCourse
                uid = request.form.get('university_id', type=int)
                cid = request.form.get('course_id', type=int)
                cutoff = request.form.get('jamb_cutoff', type=int)
                # Add form passes typed names (too many institutions for a dropdown);
                # resolve them to ids by exact name/abbr, else a single fuzzy match.
                if not uid:
                    u = _resolve_named(University, request.form.get('university') or '',
                                       extra=University.abbreviation)
                    uid = u.id if u else None
                if not cid:
                    c = _resolve_named(Course, request.form.get('course') or '')
                    cid = c.id if c else None
                if not (uid and cid and cutoff):
                    flash('Enter a matching university, a course and a cut-off (0–400).', 'error')
                else:
                    row = UniversityCourse.query.filter_by(university_id=uid, course_id=cid).first()
                    if not row:
                        row = UniversityCourse(university_id=uid, course_id=cid)
                        db.session.add(row)
                    row.jamb_cutoff = max(0, min(cutoff, 400))
                    row.is_active = True
                    db.session.commit()
                    flash('Course cut-off saved.', 'success')
            elif action == 'delete_override':
                from models import UniversityCourse
                row = db.session.get(UniversityCourse, request.form.get('id', type=int))
                if row:
                    db.session.delete(row); db.session.commit(); flash('Cut-off removed.', 'success')
            elif action == 'import_overrides':
                flash(_import_cutoffs(request.form.get('import_text') or '',
                                     request.form.get('create_missing') == '1'), 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Could not save: {e}', 'error')
        # Back to the same tab / page / search the change was made from.
        ref = request.referrer or ''
        if ref.startswith(request.host_url.rstrip('/') + url_for('settings.admissions_data')):
            return redirect(ref)
        return redirect(url_for('settings.admissions_data'))

    from models import UniversityCourse
    from sqlalchemy import or_, not_
    PER = 25

    # ---- Institutions: grouped by type (from the name), searchable, paged ----
    def _type_filter(query, itype):
        poly = University.name.ilike('%polytechnic%')
        uni = University.name.ilike('%universit%')
        coll = or_(University.name.ilike('%college%'), University.name.ilike('%school of%'),
                   University.name.ilike('%institute%'), University.name.ilike('%monotechnic%'))
        if itype == 'University':
            return query.filter(uni, not_(poly))
        if itype == 'Polytechnic':
            return query.filter(poly)
        if itype == 'College':
            return query.filter(coll, not_(poly), not_(uni))
        if itype == 'Other':
            return query.filter(not_(poly), not_(uni), not_(coll))
        return query

    q = (request.args.get('q') or '').strip()
    itype = request.args.get('itype') or ''
    ownership = request.args.get('ownership') or ''
    upage = max(1, request.args.get('page', 1, type=int))

    uq = University.query
    if q:
        like = f'%{q}%'
        uq = uq.filter(or_(University.name.ilike(like), University.abbreviation.ilike(like),
                           University.state.ilike(like)))
    if ownership:
        uq = uq.filter(University.ownership == ownership)
    uq = _type_filter(uq, itype)
    uni_total = uq.count()
    universities = uq.order_by(University.name).limit(PER).offset((upage - 1) * PER).all()

    type_counts = {'All': University.query.count(),
                   'University': _type_filter(University.query, 'University').count(),
                   'Polytechnic': _type_filter(University.query, 'Polytechnic').count(),
                   'College': _type_filter(University.query, 'College').count(),
                   'Other': _type_filter(University.query, 'Other').count()}

    # ---- Courses: searchable, paged ----
    cq_text = (request.args.get('cq') or '').strip()
    cpage = max(1, request.args.get('cpage', 1, type=int))
    cq = Course.query
    if cq_text:
        cq = cq.filter(or_(Course.name.ilike(f'%{cq_text}%'), Course.department.ilike(f'%{cq_text}%')))
    course_total = cq.count()
    courses = cq.order_by(Course.name).limit(PER).offset((cpage - 1) * PER).all()

    # ---- Cut-off overrides: paged ----
    opage = max(1, request.args.get('opage', 1, type=int))
    oq = (UniversityCourse.query.join(University, UniversityCourse.university_id == University.id)
          .join(Course, UniversityCourse.course_id == Course.id))
    override_total = oq.count()
    overrides = oq.order_by(University.name, Course.name).limit(PER).offset((opage - 1) * PER).all()

    # Course names (169) power a datalist for the cut-off add form; universities
    # are matched from a typed name/abbr server-side (too many for a datalist).
    course_names = [c.name for c in Course.query.order_by(Course.name).all()]

    def _pages(total):
        return (total + PER - 1) // PER

    uni_use, course_use, picks = _aspiration_overview()
    return render_template('settings/admissions.html',
                           uni_use=uni_use, course_use=course_use, picks=picks,
                           students_aiming=_students_aiming(),
                           universities=universities, courses=courses, overrides=overrides,
                           course_names=course_names, type_counts=type_counts,
                           per_page=PER, active_tab=request.args.get('tab', ''),
                           filters={'q': q, 'itype': itype, 'ownership': ownership, 'cq': cq_text},
                           uni_total=uni_total, upage=upage, uni_pages=_pages(uni_total),
                           course_total=course_total, cpage=cpage, course_pages=_pages(course_total),
                           override_total=override_total, opage=opage, override_pages=_pages(override_total))


def UniversityCourseModel():
    from models import UniversityCourse
    return UniversityCourse


def plural_s(n, word):
    return f'{n} {word}{"" if n == 1 else "s"}'


_ASP_COLS = {'university': ('target_university_id', 'target2_university_id', 'admitted_university_id'),
             'course': ('target_course_id', 'target2_course_id', 'admitted_course_id')}


def _aspiration_use(kind, obj_id):
    """How many students point at this institution/course (1st or 2nd choice, or
    where they were admitted) — the reason not to delete it."""
    cols = [getattr(Student, c) for c in _ASP_COLS[kind]]
    return Student.query.filter(db.or_(*[c == obj_id for c in cols])).count()


def _students_aiming():
    return Student.query.filter(Student.is_active == True, Student.target_course_id != None).count()  # noqa: E711,E712


def _aspiration_overview():
    """Students per institution / course (any choice), and the most chosen
    institution+course pairs with the cut-off a student would see and whether
    it's a real figure or the base+bump estimate."""
    from models import University, Course
    from models.models_university import effective_cutoff
    from collections import Counter
    uni_use, course_use, pairs = Counter(), Counter(), Counter()
    rows = (db.session.query(Student.target_university_id, Student.target_course_id,
                             Student.target2_university_id, Student.target2_course_id,
                             Student.admitted_university_id, Student.admitted_course_id)
            .filter(db.or_(Student.target_university_id != None, Student.target_course_id != None,  # noqa: E711
                           Student.target2_university_id != None, Student.admitted_university_id != None)).all())
    for u1, c1, u2, c2, ua, ca in rows:
        for u in {u1, u2, ua} - {None}:
            uni_use[u] += 1
        for c in {c1, c2, ca} - {None}:
            course_use[c] += 1
        for u, c in ((u1, c1), (u2, c2)):
            if u and c:
                pairs[(u, c)] += 1
    UC = UniversityCourseModel()
    picks = []
    for (uid, cid), n in pairs.most_common(12):
        u, c = db.session.get(University, uid), db.session.get(Course, cid)
        if not (u and c):
            continue
        real = UC.query.filter_by(university_id=uid, course_id=cid, is_active=True).first()
        picks.append({'u': u, 'c': c, 'n': n, 'cutoff': effective_cutoff(u, c),
                      'real': bool(real and real.jamb_cutoff)})
    return dict(uni_use), dict(course_use), picks


@settings_bp.route('/ocr', methods=['GET', 'POST'])
@login_required
def ocr_settings():
    """Optional Claude-vision OCR for WAEC/JAMB scans — manage the API key, the
    on/off toggle, and the model. The key is stored encrypted at rest (when
    FIELD_ENCRYPTION_KEY is set) and never sent back to the browser in full."""
    if not can_manage_ocr_settings():
        return _err('Only an admin can change OCR settings.', url_for('settings.index'))

    if request.method == 'POST':
        try:
            enabled = (request.form.get('enabled') or '').strip().lower() in ('1', 'true', 'on', 'yes')
            model = (request.form.get('model') or 'claude-haiku-4-5').strip()
            SchoolSettings.set('ocr_vision_enabled', enabled, 'bool', 'Use Claude vision for WAEC/JAMB scans')
            SchoolSettings.set('ocr_vision_model', model, 'string', 'Claude model for vision OCR')
            from utils.ocr_engine import ENGINES
            engine = (request.form.get('engine') or 'auto').strip().lower()
            if engine in ENGINES:
                SchoolSettings.set('ocr_engine', engine, 'string',
                                   'Score-sheet OCR engine (auto/claude/tesseract)')
                # Choosing Claude as the engine implies turning Claude vision on,
                # so the picker is authoritative (no separate checkbox trap).
                if engine == 'claude':
                    SchoolSettings.set('ocr_vision_enabled', True, 'bool',
                                       'Use Claude vision for WAEC/JAMB scans')
            if (request.form.get('clear_key') or '').strip().lower() in ('1', 'true', 'on', 'yes'):
                SchoolSettings.set('ocr_vision_api_key', '', 'string', 'Anthropic API key (encrypted)')
            else:
                new_key = (request.form.get('api_key') or '').strip()
                if new_key:                          # only overwrite when a real key is supplied
                    from utils.crypto import encrypt
                    SchoolSettings.set('ocr_vision_api_key', encrypt(new_key), 'string',
                                       'Anthropic API key (encrypted)')
        except Exception as e:
            return _err(f'Error: {str(e)}', url_for('settings.ocr_settings'))
        return _ok('OCR settings saved.', url_for('settings.ocr_settings'))

    from utils.waec_ocr import _vision_config, vision_available
    from utils.ocr_engine import selected_engine, status_rows
    cfg = _vision_config()
    return _render({
        'page': 'ocr',
        'enabled': cfg['enabled'],
        'model': cfg['model'],
        'has_key': cfg['has_key'],
        'key_masked': cfg['key_masked'],
        'key_source': cfg['key_source'],          # 'settings' | 'env' | None
        'anthropic_installed': cfg['installed'],
        'active': vision_available(),
        'models': [m['id'] for m in _OCR_MODELS],
        'model_info': _OCR_MODELS,
        'engine': selected_engine(),
        'engine_status': status_rows(),
        'last_error': _last_vision_error(),
        'test_url': url_for('settings.ocr_test'),
        'submit_url': url_for('settings.ocr_settings'),
        'back_url': url_for('settings.index'),
    })


# Models offered for result-sheet reading. Cost per 100 sheets is a rough
# estimate: ~1,800 input tokens (one photo + instructions) and ~800 output
# tokens a sheet, at Anthropic's list prices (USD per million tokens). The 5.5
# models also think before answering; that is billed as output and comes on top.
_OCR_MODELS = [
    {'id': 'claude-haiku-5-5', 'name': 'Haiku 5.5', 'note': 'Newest and cheapest', 'in': 0.10, 'out': 0.50, 'thinks': True},
    {'id': 'claude-haiku-4-5', 'name': 'Haiku 4.5', 'note': 'Fast, reads clear slips well', 'in': 1.00, 'out': 5.00, 'thinks': False},
    {'id': 'claude-sonnet-5-5', 'name': 'Sonnet 5.5', 'note': 'Better with messy handwriting', 'in': 2.00, 'out': 10.00, 'thinks': True},
    {'id': 'claude-sonnet-4-6', 'name': 'Sonnet 4.6', 'note': 'Better with messy handwriting', 'in': 3.00, 'out': 15.00, 'thinks': False},
    {'id': 'claude-opus-5-5', 'name': 'Opus 5.5', 'note': 'Most careful; rarely needed for OCR', 'in': 4.00, 'out': 20.00, 'thinks': True},
    {'id': 'claude-opus-4-8', 'name': 'Opus 4.8', 'note': 'Most careful; rarely needed for OCR', 'in': 5.00, 'out': 25.00, 'thinks': False},
]
for _m in _OCR_MODELS:
    _m['per_100'] = round(100 * (1800 * _m['in'] + 800 * _m['out']) / 1_000_000, 2)


def _last_vision_error():
    try:
        from utils.waec_ocr import last_vision_error
        return last_vision_error()
    except Exception:
        return None


@settings_bp.route('/ocr/test', methods=['POST'])
@login_required
def ocr_test():
    """Check the saved (or just-typed) key against Anthropic without reading an
    image: looking a model up is free, and proves the key works and can use
    that model."""
    if not can_manage_ocr_settings():
        return _err('Only an admin can change OCR settings.', url_for('settings.index'))
    from utils.waec_ocr import _vision_config
    cfg = _vision_config()
    key = (request.form.get('api_key') or '').strip() or cfg['key']
    model = (request.form.get('model') or cfg['model']).strip()
    if not key:
        return _err('Add an API key first.', url_for('settings.ocr_settings'))
    try:
        import anthropic
    except Exception:
        return _err('The anthropic library isn’t installed on the server (pip install anthropic).',
                    url_for('settings.ocr_settings'))
    try:
        client = anthropic.Anthropic(api_key=key, timeout=15.0, max_retries=1)
        client.models.retrieve(model)
    except anthropic.AuthenticationError:
        return _err('Anthropic rejected this key. Copy it again from console.anthropic.com → API Keys.',
                    url_for('settings.ocr_settings'))
    except anthropic.PermissionDeniedError:
        return _err('This key isn’t allowed to use that model.', url_for('settings.ocr_settings'))
    except anthropic.NotFoundError:
        return _err(f'{model} isn’t available to this key — pick another model.', url_for('settings.ocr_settings'))
    except anthropic.APIConnectionError:
        return _err('The server couldn’t reach Anthropic. Check its internet connection.',
                    url_for('settings.ocr_settings'))
    except anthropic.APIStatusError as e:
        return _err(f'Anthropic answered with an error ({e.status_code}). Try again shortly.',
                    url_for('settings.ocr_settings'))
    except Exception as e:
        return _err(f'Couldn’t check the key: {e}', url_for('settings.ocr_settings'))
    return _ok(f'The key works and can use {model}. Note: this check is free and doesn’t test your credit balance.',
               url_for('settings.ocr_settings'))


# ---------------------------------------------------------------------------
# External-exam (WAEC / JAMB) subjects — per-school catalogue, General
# (all-stream) subjects, and per-stream compulsories.
# ---------------------------------------------------------------------------

@settings_bp.route('/exam-subjects', methods=['GET', 'POST'])
@login_required
def exam_subjects():
    from utils.exam_subject_config import (get_config, save_config, set_sitting, sitting,
                                           sitting_changes, current_exam_year)
    from utils.helpers import STREAMS
    if not is_admin():
        return _err('Only an admin can change exam subjects.', url_for('settings.index'))
    year = request.values.get('year', type=int)

    if request.method == 'POST':
        action = request.form.get('action') or 'save'
        back = url_for('settings.exam_subjects', year=year) if year else url_for('settings.exam_subjects')
        try:
            if action == 'save_year' and year:
                # Subjects new this session join the school's list first (unticked
                # in the usual set), so they can be ticked for this session.
                cfg_now = get_config()
                grow = {}
                for exam in ('waec', 'jamb'):
                    new = [x.strip() for x in request.form.getlist(f'{exam}_new[]') if x.strip()]
                    have = {c.lower() for c in cfg_now[exam]['catalog']}
                    add = [x for x in new if x.lower() not in have]
                    if add:
                        grow[exam] = {'catalog': cfg_now[exam]['catalog'] + add,
                                      'general': cfg_now[exam]['general'], 'streams': cfg_now[exam]['streams']}
                if grow:
                    save_config(grow)
                for exam in ('waec', 'jamb'):
                    general = [x.strip() for x in request.form.getlist(f'{exam}_general[]') if x.strip()]
                    streams = {st: [x.strip() for x in request.form.getlist(f'{exam}_stream_{st}[]') if x.strip()]
                               for st in STREAMS}
                    base = get_config()[exam]
                    same = (general == base['general'] and all(streams[st] == base['streams'].get(st, []) for st in STREAMS))
                    set_sitting(exam, year, None if same else general, streams)
                log_action('exam_subjects.save_year', f'Subjects for the {year} sitting')
                return _ok(f'Subjects for the {year} sitting saved.', back)
            if action == 'clear_year' and year:
                for exam in ('waec', 'jamb'):
                    set_sitting(exam, year, None, {})
                log_action('exam_subjects.clear_year', f'{year} sitting uses the usual subjects')
                return _ok(f'The {year} sitting now uses the usual subjects.', back)
            if action == 'apply_year' and year:
                n = _apply_sitting_to_students(year)
                log_action('exam_subjects.apply_year', f'{n} students updated for the {year} sitting')
                return _ok(f'Updated {n} student{"s" if n != 1 else ""}’ subject lists for the {year} sitting.', back)
            cfg = {}
            for exam in ('waec', 'jamb'):
                catalog = [s_.strip() for s_ in request.form.getlist(f'{exam}_subject[]') if s_.strip()]
                general = [s_.strip() for s_ in request.form.getlist(f'{exam}_general[]') if s_.strip()]
                streams = {}
                for st in STREAMS:
                    streams[st] = [s_.strip() for s_ in
                                   request.form.getlist(f'{exam}_stream_{st}[]') if s_.strip()]
                cfg[exam] = {'catalog': catalog, 'general': general, 'streams': streams}
            save_config(cfg)
            log_action('exam_subjects.save', 'Updated WAEC/JAMB subject configuration')
        except Exception as e:
            return _err(f'Error: {str(e)}', back)
        return _ok('External-exam subjects saved.', back)

    from utils.helpers import exam_year_choices
    cy = current_exam_year()
    cfg = get_config()
    choices = dict(exam_year_choices())
    if cy:
        choices.setdefault(cy + 1, f'{cy}/{cy + 1}')
    sittings = []
    for y in sorted(choices, reverse=True):
        ch = {e: sitting_changes(e, y) for e in ('waec', 'jamb')}
        custom = any(str(y) in cfg[e].get('years', {}) for e in ('waec', 'jamb'))
        sittings.append({'year': y, 'label': choices[y], 'custom': custom, 'changes': ch,
                         'who': 'SSS3 now' if y == cy else 'SSS2 now' if cy and y == cy + 1 else None})
    view = None
    if year:
        view = {'year': year, 'label': choices.get(year, str(year)),
                'waec': sitting('waec', year), 'jamb': sitting('jamb', year),
                'changes': {e: sitting_changes(e, year) for e in ('waec', 'jamb')},
                'students': _sitting_students(year), 'stale': _sitting_stale(year)}
    return render_template('settings/exam_subjects.html',
                           config=cfg, streams=STREAMS, sittings=sittings, view=view,
                           current_year=cy, back_url=url_for('settings.index'))


def _sitting_students(year):
    """Students who sit WAEC/JAMB in ``year``: SSS3 now for this session's
    sitting, SSS2 now for next session's. [] for past sittings."""
    from utils.exam_subject_config import current_exam_year, student_exam_year
    import re as _re
    from models import StudentEnrollment, ClassArmAssignment, SchoolClass
    from utils.helpers import get_active_term
    cy, t = current_exam_year(), get_active_term()
    if not (cy and t) or year not in (cy, cy + 1):
        return []
    want = ('sss3', 'ss3', 'seniorsecondary3') if year == cy else ('sss2', 'ss2', 'seniorsecondary2')
    ids = [c.id for c in SchoolClass.query.all() if _re.sub(r'[^a-z0-9]', '', (c.name or '').lower()) in want]
    if not ids:
        return []
    q = (Student.query.join(StudentEnrollment, StudentEnrollment.student_id == Student.id)
         .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
         .filter(ClassArmAssignment.term_id == t.id, ClassArmAssignment.class_id.in_(ids),
                 StudentEnrollment.is_active == True, Student.is_active == True)  # noqa: E712
         .distinct())
    return q.all()


def _sitting_stale(year):
    """How many of this sitting's students still carry a subject the sitting
    swapped out (or lack one it swapped in), per exam."""
    from utils.exam_subject_config import sitting_changes
    out = {}
    studs = _sitting_students(year)
    for exam, attr in (('waec', 'waec_subject_list'), ('jamb', 'jamb_subject_list')):
        ch = {c['stream']: c for c in sitting_changes(exam, year)}
        n = 0
        for st in studs:
            c = ch.get(st.stream)
            have = getattr(st, attr) or []
            if c and have and (any(x in have for x in c['removed']) or any(x not in have for x in c['added'])):
                n += 1
        out[exam] = n
    return out


def _apply_sitting_to_students(year):
    """Swap the sitting's removed subjects for its added ones on each of its
    students' saved lists (other subjects they chose are left alone)."""
    from utils.exam_subject_config import sitting_changes
    changed = set()
    for exam, field, attr in (('waec', 'waec_subjects', 'waec_subject_list'),
                              ('jamb', 'jamb_subjects', 'jamb_subject_list')):
        ch = {c['stream']: c for c in sitting_changes(exam, year)}
        for st in _sitting_students(year):
            c = ch.get(st.stream)
            have = list(getattr(st, attr) or [])
            if not (c and have):
                continue
            new = [x for x in have if x not in c['removed']] + [x for x in c['added'] if x not in have]
            if new != have:
                setattr(st, field, ', '.join(new))
                changed.add(st.id)
    db.session.commit()
    return len(changed)


# ---------------------------------------------------------------------------
# WAEC candidate numbers: centre number (per branch / school) + 001, 002 … in
# surname order. See utils.waec_numbers.
# ---------------------------------------------------------------------------

@settings_bp.route('/waec-numbers', methods=['GET', 'POST'])
@login_required
def waec_numbers():
    """WAEC / NECO candidate numbers (?board=waec|neco)."""
    from models import Branch
    from utils import waec_numbers as wn
    from utils.exam_subject_config import current_exam_year
    if not is_admin():
        return _err('Only an admin can manage exam numbers.', url_for('settings.index'))
    board = 'neco' if request.values.get('board') == 'neco' else 'waec'
    cfg = wn.BOARDS[board]
    year = current_exam_year()
    mode = 'renumber' if request.values.get('mode') == 'renumber' else 'fill'
    back = url_for('settings.waec_numbers', board=board, mode=mode)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'centres':
            school, err = wn.clean_centre(request.form.get('school_centre'), board)
            if err:
                return _err(err, back)
            wn.set_school_centre(school, board)
            for b in Branch.query.all():
                key = f'centre_{b.id}'
                if key in request.form:
                    c, err = wn.clean_centre(request.form.get(key), board)
                    if err:
                        return _err(f'{b.name}: {err}', back)
                    setattr(b, cfg['branch_attr'], c)
            db.session.commit()
            log_action(f'{board}.centres', f'Updated {cfg["name"]} centre numbers')
            return _ok(f'{cfg["name"]} centre numbers saved.', back)
        if action == 'save_neco':
            # NECO issues its own numbers (with check letters), so they're
            # recorded and checked here, never generated.
            studs = {st.id: st for st in (_sitting_students(year) if year else [])}
            seen, bad, n = {}, [], 0
            for sid, st in studs.items():
                raw = request.form.get(f'neco_{sid}')
                if raw is None:
                    continue
                num = wn.clean_neco_number(raw)
                if not num:
                    if st.neco_reg_number:
                        st.neco_reg_number = None
                        n += 1
                    continue
                ok, _problem, _parts = wn.check_neco_number(num)
                if not ok:
                    bad.append(f'{st.surname} {st.first_name}')
                    continue
                if num in seen:
                    bad.append(f'{st.surname} {st.first_name} (same number as {seen[num]})')
                    continue
                seen[num] = f'{st.surname} {st.first_name}'
                if num != (st.neco_reg_number or ''):
                    st.neco_reg_number = num
                    n += 1
            if bad:
                db.session.rollback()
                return _err('Nothing saved — fix these numbers first: ' + '; '.join(bad[:6])
                            + ('…' if len(bad) > 6 else ''), back)
            db.session.commit()
            log_action('neco.numbers', f'{n} NECO registration numbers recorded')
            return _ok(f'Saved {n} NECO number{"s" if n != 1 else ""}.', back)
        if action == 'generate' and board == 'neco':
            return _err('NECO issues its own numbers — record them on this page instead.', back)
        if action == 'generate':
            p = wn.plan(_sitting_students(year) if year else [], mode, board)
            n = wn.apply(p, board)
            log_action(f'{board}.numbers', f'{n} {cfg["name"]} candidate numbers set ({mode})')
            return _ok(f'Saved {n} {cfg["name"]} number{"s" if n != 1 else ""}.', back)
        return _err('Unknown action.', back)

    branches = Branch.query.filter_by(is_active=True).order_by(Branch.is_default.desc(), Branch.name).all()
    students = _sitting_students(year) if year else []
    p = wn.plan(students, mode, board) if board == 'waec' else {'centres': [], 'missing': [], 'counts': {'keep': 0, 'new': 0, 'change': 0}}
    neco_rows = None
    if board == 'neco':
        by_id = {b.id: b for b in Branch.query.all()}
        default = Branch.get_default() if by_id else None
        neco_rows, seen = [], {}
        for st in sorted(students, key=lambda x: ((x.surname or '').lower(), (x.first_name or '').lower())):
            br = by_id.get(st.branch_id) or default
            centre = wn.centre_for(br, 'neco') if br else wn.school_centre('neco')
            cur = st.neco_reg_number or ''
            ok, problem, _ = wn.check_neco_number(cur, year=year) if cur else (True, None, None)
            if cur:
                seen.setdefault(cur, []).append(st.id)
            neco_rows.append({'student': st, 'current': cur, 'centre': centre, 'ok': ok, 'problem': problem})
        for r in neco_rows:
            if r['current'] and len(seen.get(r['current'], [])) > 1:
                r['ok'], r['problem'] = False, 'Same number as another candidate.'
    return render_template('settings/waec_numbers.html', plan=p, mode=mode, branches=branches,
                           board=board, bcfg=cfg, branch_attr=cfg['branch_attr'], neco_rows=neco_rows,
                           school_centre=wn.school_centre(board) or '', year=year, total=len(students),
                           back_url=url_for('settings.index'))


# ---------------------------------------------------------------------------
# Branches (multi-branch support)
# ---------------------------------------------------------------------------

@settings_bp.route('/branches')
@central_admin_required
def branches():
    from models import Branch
    rows = Branch.query.order_by(Branch.is_default.desc(), Branch.name).all()
    from sqlalchemy import func as _f
    from models import ClassArmAssignment as _CAA
    from utils.helpers import get_active_term as _gat
    stu = dict(db.session.query(Student.branch_id, _f.count(Student.id)).filter(Student.is_active == True)
               .group_by(Student.branch_id).all())
    usr = dict(db.session.query(User.branch_id, _f.count(User.id)).filter(User.is_active == True)
               .group_by(User.branch_id).all())
    _t = _gat()
    cls = dict(db.session.query(_CAA.branch_id, _f.count(_CAA.id)).filter(_CAA.term_id == (_t.id if _t else -1))
               .group_by(_CAA.branch_id).all())
    return _render({
        'page': 'branches',
        'add_url': url_for('settings.add_branch'),
        'back_url': url_for('settings.index'),
        'branches': [{
            'id': b.id, 'name': b.name, 'code': b.code, 'phone': b.phone,
            'address': b.address, 'is_active': b.is_active, 'is_default': b.is_default,
            'waec_centre': b.waec_centre or '', 'neco_centre': b.neco_centre or '',
            'students': stu.get(b.id, 0), 'staff': usr.get(b.id, 0), 'classes': cls.get(b.id, 0),
            'edit_url': url_for('settings.edit_branch', branch_id=b.id),
        } for b in rows],
        'unassigned': {'students': stu.get(None, 0), 'staff': usr.get(None, 0)},
        'waec_numbers_url': url_for('settings.waec_numbers'),
    })


def _clean_branch_code(raw):
    """Uppercase + validate a branch code (also used as its student-id prefix
    when set — see Student.student_id_format). Same shape as the school-wide
    prefix: 1-10 letters/digits, or blank. Returns (code_or_None, error_or_None)."""
    import re as _re
    code = (raw or '').strip().upper()
    if code and not _re.fullmatch(r'[A-Z0-9]{1,10}', code):
        return None, 'Branch code must be 1–10 letters/digits (e.g. JEM).'
    return code or None, None


@settings_bp.route('/branches/add', methods=['POST'])
@central_admin_required
def add_branch():
    from models import db, Branch
    name = (request.form.get('name') or '').strip()
    if not name:
        return _err('Branch name is required.', url_for('settings.branches'))
    if Branch.query.filter_by(name=name).first():
        return _err('A branch with that name already exists.', url_for('settings.branches'))
    code, code_err = _clean_branch_code(request.form.get('code'))
    if code_err:
        return _err(code_err, url_for('settings.branches'))
    if code and Branch.query.filter_by(code=code).first():
        return _err(f'Branch code "{code}" is already used by another branch.',
                    url_for('settings.branches'))
    # Soft plan cap: block only the create when over the branch limit. Payments
    # and existing branches are never affected.
    from utils.entitlements import creation_cap_check
    _cap = creation_cap_check('branches')
    if _cap and _cap['over']:
        return _err(f"You've reached your {_cap['tier_label']} plan limit of "
                    f"{_cap['cap']} branches. Existing branches and payments are "
                    f"unaffected — upgrade your subscription to add more.",
                    url_for('settings.branches'))
    first = Branch.query.count() == 0
    from utils.waec_numbers import clean_centre
    centre, centre_err = clean_centre(request.form.get('waec_centre'))
    neco, neco_err = clean_centre(request.form.get('neco_centre'), 'neco')
    if centre_err or neco_err:
        return _err(centre_err or neco_err, url_for('settings.branches'))
    db.session.add(Branch(
        name=name,
        code=code,
        waec_centre=centre,
        neco_centre=neco,
        address=(request.form.get('address') or '').strip() or None,
        phone=(request.form.get('phone') or '').strip() or None,
        is_default=first))   # the very first branch is the default
    db.session.commit()
    from utils.audit import log_action
    log_action('branch.create', target_type='branch', target_label=name)
    return _ok(f'Branch "{name}" added.', url_for('settings.branches'))


@settings_bp.route('/branches/<int:branch_id>/edit', methods=['POST'])
@central_admin_required
def edit_branch(branch_id):
    from models import db, Branch
    b = db.get_or_404(Branch, branch_id)
    code, code_err = _clean_branch_code(request.form.get('code'))
    if code_err:
        return _err(code_err, url_for('settings.branches'))
    if code and Branch.query.filter(Branch.code == code, Branch.id != branch_id).first():
        return _err(f'Branch code "{code}" is already used by another branch.',
                    url_for('settings.branches'))
    from utils.waec_numbers import clean_centre
    for fld, board in (('waec_centre', 'waec'), ('neco_centre', 'neco')):
        if fld in request.form:
            centre, centre_err = clean_centre(request.form.get(fld), board)
            if centre_err:
                return _err(centre_err, url_for('settings.branches'))
            setattr(b, fld, centre)
    b.name = (request.form.get('name') or b.name).strip()
    b.code = code
    b.address = (request.form.get('address') or '').strip() or None
    b.phone = (request.form.get('phone') or '').strip() or None
    b.is_active = request.form.get('is_active') == 'on'
    if request.form.get('make_default') == 'on' and not b.is_default:
        Branch.query.update({Branch.is_default: False})
        b.is_default = True
        b.is_active = True
    db.session.commit()
    from utils.audit import log_action
    log_action('branch.update', target=b)
    return _ok('Branch updated.', url_for('settings.branches'))


@settings_bp.route('/payments', methods=['GET', 'POST'])
@login_required
def payments_settings():
    """This school's OWN Paystack keys, for collecting fees online (parents paying
    tuition/books). Separate from the platform subscription — money goes straight
    to this school's Paystack account. The secret key is stored encrypted."""
    if not can_manage_payment_settings():
        return _err('Only an admin can change payment settings.', url_for('settings.index'))
    from utils import payments as pay_gw
    from utils import payment_gateways as gw
    from config import Config
    if request.method == 'POST':
        if request.form.get('action') == 'clear':
            pay_gw.clear_keys()
            log_action('payment_keys_cleared', target_type='settings')
            return _ok('Payment keys removed — online fee payment is now off.',
                       url_for('settings.payments_settings'))
        provider = (request.form.get('provider') or 'paystack').strip().lower()
        if provider not in gw.PROVIDERS:
            provider = 'paystack'
        pub = (request.form.get('public_key') or '').strip()
        sec = (request.form.get('secret_key') or '').strip()
        extra = (request.form.get('extra') or '').strip()
        if provider == 'paystack':
            if pub and not pub.startswith('pk_'):
                return _err('Paystack public key should start with "pk_".', url_for('settings.payments_settings'))
            if sec and not sec.startswith('sk_'):
                return _err('Paystack secret key should start with "sk_".', url_for('settings.payments_settings'))
        pay_gw.save_keys(provider, pub, sec, extra or None)
        log_action('payment_keys_updated', detail=provider, target_type='settings')  # never logs the key itself
        msg = ('Payment settings saved — online fee collection is on.'
               if pay_gw.is_configured()
               else 'Saved. Add the remaining credentials to start collecting.')
        return _ok(msg, url_for('settings.payments_settings'))

    base = Config.TENANT_BASE_DOMAIN
    from utils.tenant_runtime import current_tenant
    t = current_tenant()
    host = f'{t.subdomain}.{base}' if (t and base) else request.host
    if _wants_json():   # the staff app (never sends the secret key back)
        return _render({
            'page': 'payments', 'provider': pay_gw.active_provider(),
            'providers': [{'id': p, 'name': gw.PROVIDER_LABELS[p]} for p in gw.PROVIDERS],
            'configured': pay_gw.is_configured(), 'public_key': pay_gw.public_key(),
            'has_extra': bool(pay_gw.provider_keys().get('extra')),
            'webhook_url': f'https://{host}/parent/pay/webhook', 'online': _online_payment_stats(),
            'finance_url': _safe_url('finance.dashboard'),
            'submit_url': url_for('settings.payments_settings'), 'back_url': url_for('settings.index'),
        })
    return render_template('settings/payments.html',
                           provider=pay_gw.active_provider(),
                           providers=[{'id': p, 'name': gw.PROVIDER_LABELS[p]} for p in gw.PROVIDERS],
                           configured=pay_gw.is_configured(),
                           public_key=pay_gw.public_key(),
                           has_extra=bool(pay_gw.provider_keys().get('extra')),
                           webhook_url=f'https://{host}/parent/pay/webhook',
                           online=_online_payment_stats(),
                           finance_url=_safe_url('finance.dashboard'),
                           back_url=url_for('settings.index'))


def _online_payment_stats():
    """How much has come in online lately — proof the setup actually works."""
    try:
        from datetime import timedelta as _td
        from sqlalchemy import func as _f
        from models import FeePayment
        from utils.timeutil import now as _tznow
        since = (_tznow() - _td(days=30)).date()
        q = FeePayment.query.filter(FeePayment.method == 'Online')
        n, total = q.filter(FeePayment.payment_date >= since).with_entities(_f.count(FeePayment.id), _f.coalesce(_f.sum(FeePayment.amount), 0)).first()
        last = q.order_by(FeePayment.payment_date.desc()).with_entities(FeePayment.payment_date).first()
        return {'count': n or 0, 'total': float(total or 0), 'last': last[0].strftime('%d %b %Y') if last and last[0] else None}
    except Exception:
        return {'count': 0, 'total': 0, 'last': None}


@settings_bp.route('/school', methods=['GET', 'POST'])
@login_required
def school_settings():
    """School information settings"""
    if request.method == 'POST':
        try:
            # Update school settings
            SchoolSettings.set('school_name', request.form.get('school_name', ''), 'string', 'Name of the school')
            SchoolSettings.set('school_address', request.form.get('school_address', ''), 'string', 'School address')
            SchoolSettings.set('school_phone', request.form.get('school_phone', ''), 'string', 'School phone number')
            SchoolSettings.set('school_email', request.form.get('school_email', ''), 'string', 'School email')
            SchoolSettings.set('school_motto', request.form.get('school_motto', ''), 'string', 'School motto')
            SchoolSettings.set('next_term_fees', request.form.get('next_term_fees', ''), 'string', 'Next term fees (shown on report cards)')
            SchoolSettings.set('next_term_begins', request.form.get('next_term_begins', ''), 'string', 'Next term resumption date (shown on report cards)')
            tz = (request.form.get('timezone') or '').strip()
            if tz:
                SchoolSettings.set('timezone', tz, 'string', 'Site-wide timezone')
                from utils.timeutil import clear_cache
                clear_cache()
            tf = (request.form.get('time_format') or '').strip()
            if tf in ('12h', '24h'):
                SchoolSettings.set('time_format', tf, 'string',
                                   'Clock display format for period/school-day times (12h or 24h)')
                from utils.timeutil import clear_time_format_cache
                clear_time_format_cache()
        except Exception as e:
            return _err(f'Error: {str(e)}', url_for('settings.school_settings'))
        return _ok('School settings updated!', url_for('settings.school_settings'))

    from utils.timeutil import all_timezones, get_timezone, get_time_format
    from utils.school import logo_url
    return _render({
        'page': 'school',
        'settings': _settings_dict(),
        'timezones': all_timezones(),
        'current_tz': get_timezone(),
        'current_time_format': get_time_format(),
        'logo_url': logo_url(),
        'next_term': _next_term_hint(),
        'submit_url': url_for('settings.school_settings'),
        'logo_upload_url': url_for('settings.upload_school_logo'),
        'logo_remove_url': url_for('settings.remove_school_logo'),
        'back_url': url_for('settings.index'),
    })


def _next_term_hint():
    """The term after the active one (if it has a start date), so the report-card
    'Next term begins' line can be filled in one tap instead of retyped."""
    try:
        from utils.helpers import get_active_term
        t = get_active_term()
        if not t or not t.end_date:
            return None
        nxt = (Term.query.filter(Term.start_date != None, Term.start_date > t.end_date)  # noqa: E711
               .order_by(Term.start_date).first())
        if not nxt:
            return None
        sess = getattr(nxt, 'session', None) or getattr(nxt, 'academic_session', None)
        return {'name': f"{nxt.name}{' ' + sess.name if sess else ''}",
                'begins': f"{nxt.start_date.day} {nxt.start_date.strftime('%B %Y')}"}
    except Exception:
        return None


# --- School logo: one school-wide image, resized once, reused everywhere ------
_LOGO_EXTS = {'.png', '.jpg', '.jpeg', '.webp'}
_LOGO_MAX_H = 240          # px — plenty for letterhead-size printing, small on disk


def _logo_fs_path():
    from utils.school import logo_rel
    return os.path.join(current_app.root_path, 'static', logo_rel())


@settings_bp.route('/school/logo', methods=['POST'])
@login_required
def upload_school_logo():
    """Accept a PNG/JPG/WEBP, flatten + resize it, and store it as the school logo."""
    file = request.files.get('school_logo') or request.files.get('file')
    if not file or not file.filename:
        return _err('Choose an image file to upload.', url_for('settings.school_settings'))
    ext = os.path.splitext(secure_filename(file.filename))[1].lower()
    if ext not in _LOGO_EXTS:
        return _err('Logo must be a PNG, JPG or WEBP image.', url_for('settings.school_settings'))
    try:
        from PIL import Image
        from utils.uploads import open_image
        im = open_image(file)                     # Pillow decode + decompression-bomb cap
        # Flatten any transparency onto white so the logo prints cleanly on paper.
        if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
            im = im.convert('RGBA')
            bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg.convert('RGB')
        else:
            im = im.convert('RGB')
        if im.height > _LOGO_MAX_H:
            w = max(1, int(im.width * (_LOGO_MAX_H / im.height)))
            im = im.resize((w, _LOGO_MAX_H), Image.LANCZOS)
        path = _logo_fs_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path, 'PNG')
    except Exception as e:
        return _err(f'Could not process that image: {e}', url_for('settings.school_settings'))
    from utils.school import logo_rel
    url = url_for('static', filename=logo_rel()) + ('?v=%d' % int(os.path.getmtime(path)))
    SchoolSettings.set('school_logo_url', url, 'string', 'Uploaded school logo (shell + printouts)')
    from utils.audit import log_action
    log_action('settings.logo.upload')
    return _ok('School logo updated.', url_for('settings.school_settings'))


@settings_bp.route('/school/logo/remove', methods=['POST'])
@login_required
def remove_school_logo():
    """Remove the uploaded logo; shell and printouts fall back to the app brand."""
    try:
        path = _logo_fs_path()
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
    s = SchoolSettings.query.filter_by(key='school_logo_url').first()
    if s:
        db.session.delete(s)
        db.session.commit()
    from models.models.settings import forget_settings
    forget_settings()
    from utils.audit import log_action
    log_action('settings.logo.remove')
    return _ok('School logo removed.', url_for('settings.school_settings'))


@settings_bp.route('/academic', methods=['GET', 'POST'])
@login_required
def academic_settings():
    """Academic and timetable settings"""
    if request.method == 'POST':
        try:
            SchoolSettings.set('school_day_start', request.form.get('school_day_start', '08:20'), 'string')
            SchoolSettings.set('school_day_end', request.form.get('school_day_end', '14:10'), 'string')
            SchoolSettings.set('period_duration', request.form.get('period_duration', '40'), 'int')
            SchoolSettings.set('break_duration', request.form.get('break_duration', '30'), 'int')
            SchoolSettings.set('periods_per_day', request.form.get('periods_per_day', '8'), 'int')
            SchoolSettings.set('promotion_threshold', request.form.get('promotion_threshold', '50'), 'float')
            SchoolSettings.set('pass_mark', request.form.get('pass_mark', '50'), 'int')
            # Student-ID format: a prefix (letters/digits only) + a minimum digit
            # width. Blank prefix keeps the default 'STU'. Only new ids are affected.
            import re as _re
            sid_prefix = (request.form.get('student_id_prefix') or '').strip().upper()
            if sid_prefix and not _re.fullmatch(r'[A-Z0-9]{1,10}', sid_prefix):
                return _err('Student ID prefix must be 1–10 letters/digits.',
                            url_for('settings.academic_settings'))
            SchoolSettings.set('student_id_prefix', sid_prefix or 'STU', 'string',
                               'Prefix for auto-generated student IDs')
            sid_digits = request.form.get('student_id_digits', type=int) or 5
            SchoolSettings.set('student_id_digits', max(3, min(sid_digits, 12)), 'int',
                               'Minimum digit width for auto-generated student IDs')
            sid_include_session = (request.form.get('student_id_include_session') or '').strip().lower() in ('1', 'true', 'on', 'yes')
            SchoolSettings.set('student_id_include_session', sid_include_session, 'bool',
                               "Insert the active session's short code (e.g. 2025/2026 -> 2526) into new student IDs")
            uses_arms = (request.form.get('uses_class_arms') or '').strip().lower() in ('1', 'true', 'on', 'yes')
            SchoolSettings.set('uses_class_arms', uses_arms, 'bool', 'School streams classes into arms')
            if not uses_arms:
                from models import ClassArm
                ClassArm.default()                        # provision the hidden default arm
        except Exception as e:
            return _err(f'Error: {str(e)}', url_for('settings.academic_settings'))
        return _ok('Academic settings updated!', url_for('settings.academic_settings'))

    active_session = AcademicSession.query.filter_by(is_active=True).first()
    return _render({
        'page': 'academic',
        'settings': _settings_dict(),
        'submit_url': url_for('settings.academic_settings'),
        'back_url': url_for('settings.index'),
        'active_session_name': active_session.name if active_session else None,
        **_academic_context(),
    })


def _academic_context():
    """Facts that help decide the academic settings: which branch codes
    override the ID prefix, the newest ID issued, whether arms are actually in
    use (before switching them off), and where the knock-on pages live."""
    out = {'branches': [], 'latest_id': None, 'arms_in_use': 0, 'slots': 0, 'urls': {}}
    try:
        from models import Branch
        out['branches'] = [{'name': b.name, 'code': (b.code or '').strip().upper()}
                           for b in Branch.query.filter_by(is_active=True).order_by(Branch.name).all()]
    except Exception:
        pass
    try:
        last = Student.query.filter(Student.student_id != None).order_by(Student.id.desc()).first()  # noqa: E711
        out['latest_id'] = last.student_id if last else None
    except Exception:
        pass
    try:
        from models import ClassArmAssignment, ClassArm
        from utils.helpers import get_active_term
        t = get_active_term()
        if t:
            out['arms_in_use'] = (db.session.query(ClassArmAssignment.arm_id)
                                  .join(ClassArm, ClassArm.id == ClassArmAssignment.arm_id)
                                  .filter(ClassArmAssignment.term_id == t.id, ClassArm.is_default == False)  # noqa: E712
                                  .distinct().count())
    except Exception:
        pass
    try:
        from models import TimetableSlot
        out['slots'] = TimetableSlot.query.count()
    except Exception:
        pass
    out['urls'] = {'slots': _safe_url('settings.timetable_slots'), 'promotion': _safe_url('promotion.index'),
                   'branches': url_for('settings.branches') if is_admin() else None,
                   'arms': _safe_url('academics.arms_list')}
    return out


# ============================================================================
# GRADE SCALE
# ============================================================================

@settings_bp.route('/grades')
@login_required
def grades_list():
    """List grade scale"""
    grades = GradeScale.query.order_by(GradeScale.order).all()
    return _render({
        'page': 'grades',
        'save_url': url_for('settings.save_grades'),
        'back_url': url_for('settings.index'),
        'grades': [{'grade': g.grade, 'min_score': g.min_score,
                    'max_score': g.max_score, 'remark': g.remark} for g in grades],
        'pass_mark': SchoolSettings.get('pass_mark', 50),
        **_score_spread(),
    })


def _score_spread():
    """Subject totals (CA + exam) for the active term — or the latest term that
    has scores — bucketed to 0.1, so the grade-scale editor can show how many
    results land in each band as the bands are edited."""
    try:
        from sqlalchemy import func as _f
        from models import StudentScore, ClassSubject
        from utils.helpers import get_active_term

        def totals(term_id):
            return (db.session.query(_f.sum(StudentScore.score))
                    .join(ClassSubject, ClassSubject.id == StudentScore.class_subject_id)
                    .filter(ClassSubject.term_id == term_id)
                    .group_by(StudentScore.student_id, StudentScore.class_subject_id).all())
        t = get_active_term()
        rows = totals(t.id) if t else []
        if not rows:
            last = (db.session.query(ClassSubject.term_id)
                    .join(StudentScore, StudentScore.class_subject_id == ClassSubject.id)
                    .order_by(ClassSubject.term_id.desc()).first())
            if last:
                t = db.session.get(Term, last[0])
                rows = totals(t.id)
        spread = {}
        for (v,) in rows:
            if v is None:
                continue
            k = round(float(v), 1)
            spread[k] = spread.get(k, 0) + 1
        label = None
        if t and rows:
            sess = getattr(t, 'session', None)
            label = f"{t.name}{' ' + sess.name if sess else ''}"
        return {'spread': [[k, n] for k, n in sorted(spread.items())], 'spread_term': label}
    except Exception:
        return {'spread': [], 'spread_term': None}


@settings_bp.route('/grades/save', methods=['POST'])
@login_required
def save_grades():
    """Save grade scale"""
    try:
        # Get form data
        grades = request.form.getlist('grade[]')
        min_scores = request.form.getlist('min_score[]')
        max_scores = request.form.getlist('max_score[]')
        remarks = request.form.getlist('remark[]')

        # Delete existing grades
        GradeScale.query.delete()

        # Add new grades
        for i, grade in enumerate(grades):
            if grade.strip():
                db.session.add(GradeScale(
                    grade=grade.strip(),
                    min_score=int(min_scores[i]) if min_scores[i] else 0,
                    max_score=int(max_scores[i]) if max_scores[i] else 100,
                    remark=remarks[i].strip() if i < len(remarks) else '',
                    order=i + 1
                ))

        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('settings.grades_list'))
    return _ok('Grade scale saved!', url_for('settings.grades_list'))


# ============================================================================
# BEHAVIOURAL TRAITS
# ============================================================================

def _slugify(text):
    import re
    s = re.sub(r'[^a-z0-9]+', '_', (text or '').lower()).strip('_')
    return s or 'trait'


@settings_bp.route('/traits')
@login_required
def traits_list():
    from models import BehaviouralTrait
    traits = BehaviouralTrait.query.order_by(BehaviouralTrait.order, BehaviouralTrait.id).all()
    return _render({
        'page': 'traits',
        'save_url': url_for('settings.save_traits'),
        'back_url': url_for('settings.index'),
        'traits': [{'key': t.key, 'label': t.label, 'is_active': t.is_active} for t in traits],
        'defaults': [{'key': k, 'label': l} for k, l in _default_traits()],
        'rating_labels': _rating_labels(),
        'rate_url': _safe_url('subjects.affective'),
        **_trait_usage(),
    })


def _default_traits():
    from utils.report_card import AFFECTIVE_TRAITS
    return AFFECTIVE_TRAITS


def _rating_labels():
    from utils.report_card import RATING_LABELS
    return [[k, v] for k, v in sorted(RATING_LABELS.items(), reverse=True)]


def _trait_usage():
    """How each trait was rated this term (count + average), so the editor can
    show which traits teachers actually use before one is hidden or renamed."""
    try:
        from models import TermSummary
        from utils.helpers import get_active_term
        t = get_active_term()
        if not t:
            return {'usage': {}, 'rated': 0, 'usage_term': None}
        usage, rated = {}, 0
        for ts in TermSummary.query.filter_by(term_id=t.id).filter(TermSummary.affective != None).all():  # noqa: E711
            m = ts.affective_map
            if m:
                rated += 1
            for k, v in m.items():
                try:
                    v = int(v)
                except (TypeError, ValueError):
                    continue
                u = usage.setdefault(k, {'n': 0, 'sum': 0})
                u['n'] += 1
                u['sum'] += v
        out = {k: {'n': u['n'], 'avg': round(u['sum'] / u['n'], 1)} for k, u in usage.items() if u['n']}
        sess = getattr(t, 'session', None)
        return {'usage': out, 'rated': rated, 'usage_term': f"{t.name}{' ' + sess.name if sess else ''}"}
    except Exception:
        return {'usage': {}, 'rated': 0, 'usage_term': None}


@settings_bp.route('/traits/save', methods=['POST'])
@login_required
def save_traits():
    from models import BehaviouralTrait
    keys = request.form.getlist('key[]')
    labels = request.form.getlist('label[]')
    active_set = set(request.form.getlist('active[]'))   # values are row indices
    seen = set()
    try:
        for i, label in enumerate(labels):
            label = label.strip()
            if not label:
                continue
            key = (keys[i].strip() if i < len(keys) and keys[i].strip() else _slugify(label))
            # avoid colliding with a different existing trait's key
            base, n = key, 1
            while key in seen:
                n += 1; key = f'{base}_{n}'
            is_active = str(i) in active_set
            trait = BehaviouralTrait.query.filter_by(key=key).first()
            if trait:
                trait.label, trait.order, trait.is_active = label, i, is_active
            else:
                db.session.add(BehaviouralTrait(key=key, label=label, order=i, is_active=is_active))
            seen.add(key)
        # Traits dropped from the form are deactivated (keys kept so ratings survive).
        for t in BehaviouralTrait.query.all():
            if t.key not in seen:
                t.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('settings.traits_list'))
    return _ok('Behavioural traits saved!', url_for('settings.traits_list'))


# ============================================================================
# ASSESSMENT TYPES
# ============================================================================

@settings_bp.route('/assessments')
@login_required
def assessments_list():
    """List assessment types"""
    assessments = AssessmentType.query.filter_by(is_active=True).order_by(AssessmentType.order).all()
    total_max = sum(a.max_score for a in assessments)
    return _render({
        'page': 'assessments',
        'total_max': total_max,
        'save_url': url_for('settings.save_assessments'),
        'back_url': url_for('settings.index'),
        'assessments': [{'id': a.id, 'name': a.name, 'short_name': a.short_name,
                         'max_score': a.max_score, 'kind': _assessment_kind(a)} for a in assessments],
        **_assessment_context(),
    })


def _assessment_kind(at):
    from utils.assessments import is_midterm, is_theory, is_cbt
    return 'mid' if is_midterm(at) else 'theory' if is_theory(at) else 'cbt' if is_cbt(at) else 'ca'


def _assessment_context():
    """What the marks already entered say about each assessment: how many this
    term and the spread of values (so lowering a max shows how many marks
    would sit above it); whether the active term has its own maximums; how
    many subjects adjust Midterm/Theory for the practical rule."""
    out = {'marks': {}, 'marks_term': None, 'term_custom': None, 'subject_overrides': 0,
           'term_settings_url': url_for('settings.term_assessments')}
    try:
        from sqlalchemy import func as _f
        from models import StudentScore, ClassSubject, SubjectAssessmentOverride
        from utils.helpers import get_active_term
        from utils.assessments import term_maxes
        t = get_active_term()
        if t:
            rows = (db.session.query(StudentScore.assessment_type_id, StudentScore.score, _f.count(StudentScore.id))
                    .join(ClassSubject, ClassSubject.id == StudentScore.class_subject_id)
                    .filter(ClassSubject.term_id == t.id)
                    .group_by(StudentScore.assessment_type_id, StudentScore.score).all())
            marks = {}
            for at_id, val, n in rows:
                marks.setdefault(str(at_id), []).append([float(val), n])
            out['marks'] = marks
            sess = getattr(t, 'session', None)
            out['marks_term'] = f"{t.name}{' ' + sess.name if sess else ''}"
            tm = term_maxes(t.id)
            if tm:
                out['term_custom'] = {'name': out['marks_term'], 'maxes': {str(k): v for k, v in tm.items()},
                                      'url': url_for('settings.term_assessment_edit', term_id=t.id)}
        out['subject_overrides'] = (db.session.query(SubjectAssessmentOverride.subject_id)
                                    .filter(SubjectAssessmentOverride.is_active == True)  # noqa: E712
                                    .distinct().count())
    except Exception:
        pass
    return out


@settings_bp.route('/assessments/save', methods=['POST'])
@login_required
def save_assessments():
    """Save assessment types"""
    try:
        names = request.form.getlist('name[]')
        short_names = request.form.getlist('short_name[]')
        max_scores = request.form.getlist('max_score[]')
        ids = request.form.getlist('id[]')

        # Deactivate all existing
        AssessmentType.query.update({AssessmentType.is_active: False})

        # Add/update assessment types
        for i, name in enumerate(names):
            if name.strip():
                # Same row by id first, so a rename keeps the marks already
                # entered against it; then by name (older clients send no id).
                existing = None
                if i < len(ids) and str(ids[i]).isdigit():
                    existing = db.session.get(AssessmentType, int(ids[i]))
                if existing is None:
                    existing = AssessmentType.query.filter_by(name=name.strip()).first()
                if existing:
                    existing.name = name.strip()
                    existing.short_name = short_names[i].strip() if i < len(short_names) else ''
                    existing.max_score = int(max_scores[i]) if i < len(max_scores) and max_scores[i] else 10
                    existing.order = i + 1
                    existing.is_active = True
                else:
                    db.session.add(AssessmentType(
                        name=name.strip(),
                        short_name=short_names[i].strip() if i < len(short_names) else '',
                        max_score=int(max_scores[i]) if i < len(max_scores) and max_scores[i] else 10,
                        order=i + 1,
                        is_active=True
                    ))

        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('settings.assessments_list'))
    return _ok('Assessment types saved!', url_for('settings.assessments_list'))


# ============================================================================
# PER-TERM ASSESSMENT SETTINGS
# ============================================================================
@settings_bp.route('/assessments/terms')
@login_required
def term_assessments():
    """List terms and whether each has its own (peculiar) assessment settings."""
    from utils.assessments import term_maxes
    from models import AcademicSession
    terms = Term.query.order_by(Term.id.desc()).all()
    types = AssessmentType.query.filter_by(is_active=True).order_by(AssessmentType.order).all()
    default = [{'name': at.short_name or at.name, 'max': at.max_score or 0} for at in types]
    sessions = {}
    for t in terms:
        tset = term_maxes(t.id)
        parts = ([{'name': at.short_name or at.name, 'max': tset.get(at.id, at.max_score) or 0} for at in types]
                 if tset else default)
        sessions.setdefault(t.session_id, []).append(
            {'term': t, 'custom': bool(tset), 'parts': parts, 'total': sum(x['max'] for x in parts)})
    groups = []
    for sid, rows in sessions.items():
        sess = db.session.get(AcademicSession, sid)
        rows.sort(key=lambda r: r['term'].term_number or 0)
        groups.append({'session': sess, 'rows': rows})
    groups.sort(key=lambda g: (g['session'].name if g['session'] else ''), reverse=True)
    return render_template('settings/term_assessments.html', groups=groups, default=default,
                           default_total=sum(x['max'] for x in default),
                           rows=[r for g in groups for r in g['rows']])


@settings_bp.route('/assessments/terms/<int:term_id>')
@login_required
def term_assessment_edit(term_id):
    from utils.assessments import term_maxes
    term = db.get_or_404(Term, term_id)
    types = AssessmentType.query.filter_by(is_active=True).order_by(AssessmentType.order).all()
    tset = term_maxes(term_id)
    custom = bool(tset)
    items = [{'at': at, 'max': tset.get(at.id, at.max_score), 'is_default': at.id not in tset}
             for at in types]
    others = [t for t in Term.query.order_by(Term.id.desc()).all() if t.id != term_id]
    return render_template('settings/term_assessment_edit.html',
                           term=term, items=items, custom=custom, others=others,
                           total=sum(i['max'] for i in items))


@settings_bp.route('/assessments/terms/<int:term_id>/save', methods=['POST'])
@login_required
def term_assessment_save(term_id):
    from utils.assessments import save_term_settings
    db.get_or_404(Term, term_id)
    if request.form.get('clear'):
        save_term_settings(term_id, {})           # revert to the normal defaults
        log_action('settings.term_assessment_clear', detail=str(term_id))
        flash('This term now uses the normal assessment settings.', 'success')
        return redirect(url_for('settings.term_assessments'))
    maxes = {}
    for at_id, val in zip(request.form.getlist('at_id[]'), request.form.getlist('max_score[]')):
        if str(at_id).isdigit():
            try:
                maxes[int(at_id)] = max(0, int(val or 0))
            except (TypeError, ValueError):
                maxes[int(at_id)] = 0
    save_term_settings(term_id, maxes)
    log_action('settings.term_assessment_save', detail=str(term_id))
    flash('Assessment settings saved for this term.', 'success')
    return redirect(url_for('settings.term_assessment_edit', term_id=term_id))


@settings_bp.route('/assessments/terms/<int:term_id>/copy', methods=['POST'])
@login_required
def term_assessment_copy(term_id):
    from utils.assessments import copy_term_settings
    db.get_or_404(Term, term_id)
    src = request.form.get('from_term_id', type=int)
    n = copy_term_settings(src, term_id) if src else 0
    log_action('settings.term_assessment_copy', detail=f'{src}->{term_id}')
    flash(f'Copied {n} assessment setting(s) from the selected term.' if n
          else 'That term has no custom settings to copy.', 'success' if n else 'warning')
    return redirect(url_for('settings.term_assessment_edit', term_id=term_id))


# ============================================================================
# TIMETABLE SLOTS
# ============================================================================

@settings_bp.route('/timetable-slots')
@login_required
def timetable_slots():
    """Manage timetable slots/periods"""
    slots = TimetableSlot.query.filter_by(is_active=True).order_by(TimetableSlot.order).all()
    lessons = {}
    try:
        from sqlalchemy import func as _f
        from models import ClassTimetable
        lessons = dict(db.session.query(ClassTimetable.slot_id, _f.count(ClassTimetable.id))
                       .group_by(ClassTimetable.slot_id).all())
    except Exception:
        pass
    return _render({
        'page': 'timetable_slots',
        'settings': _settings_dict(),
        'save_url': url_for('settings.save_timetable_slots'),
        'generate_url': url_for('settings.generate_timetable_slots'),
        'back_url': url_for('settings.index'),
        'slots': [{'id': s.id, 'name': s.name,
                   'start_time': s.start_time.strftime('%H:%M') if s.start_time else '',
                   'end_time': s.end_time.strftime('%H:%M') if s.end_time else '',
                   'is_break': s.is_break,
                   'after_period': s.after_period,
                   'lessons': lessons.get(s.id, 0)} for s in slots],
        'lessons_total': sum(lessons.values()),
        'urls': {'academic': url_for('settings.academic_settings'), 'timetable': _safe_url('timetable.index')},
    })


@settings_bp.route('/timetable-slots/generate', methods=['POST'])
@login_required
def generate_timetable_slots():
    """Auto-generate timetable slots based on settings"""
    try:
        from datetime import timedelta, datetime as dt

        # Get settings
        start_time_str = SchoolSettings.get('school_day_start', '08:20')
        period_duration = SchoolSettings.get('period_duration', 40)
        break_duration = SchoolSettings.get('break_duration', 30)
        periods_per_day = SchoolSettings.get('periods_per_day', 8)

        # Parse start time
        start_hour, start_min = map(int, start_time_str.split(':'))
        current_time = dt(2000, 1, 1, start_hour, start_min)

        # Re-use the existing rows (periods by number, breaks in order) instead
        # of deleting them: class timetables point at slot ids, so a fresh set
        # of rows would leave every placed lesson attached to nothing.
        from models import ClassTimetable
        old = TimetableSlot.query.order_by(TimetableSlot.order, TimetableSlot.id).all()
        old_periods = sorted([x for x in old if not x.is_break], key=lambda x: (x.slot_number or 0, x.id))
        old_breaks = [x for x in old if x.is_break]
        used = set()

        def put(pool, **kw):
            row = pool.pop(0) if pool else None
            if row is None:
                row = TimetableSlot(**kw)
                db.session.add(row)
            else:
                for k, v in kw.items():
                    setattr(row, k, v)
            row.is_active = True
            used.add(id(row))
            return row

        slot_number = 1
        order = 1

        for i in range(periods_per_day):
            end_time = current_time + timedelta(minutes=period_duration)
            put(old_periods, slot_number=slot_number, name=f'Period {slot_number}',
                start_time=current_time.time(), end_time=end_time.time(), is_break=False,
                duration_minutes=period_duration, order=order, after_period=None)
            current_time = end_time
            slot_number += 1
            order += 1

            # Breaks after the 4th and 6th periods.
            if (i == 3 or i == 5) and i < periods_per_day - 1:
                break_end = current_time + timedelta(minutes=break_duration)
                put(old_breaks, slot_number=0, name='Short Break' if i == 3 else 'Long Break',
                    start_time=current_time.time(), end_time=break_end.time(), is_break=True,
                    duration_minutes=break_duration, order=order,
                    after_period=i + 1)   # declare the rule explicitly, not just its clock time
                current_time = break_end
                order += 1

        # Rows no longer needed: delete if nothing is timetabled in them,
        # otherwise just switch them off so those lessons aren't lost.
        for x in old_periods + old_breaks:
            if ClassTimetable.query.filter_by(slot_id=x.id).first():
                x.is_active = False
            else:
                db.session.delete(x)

        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('settings.timetable_slots'))
    n_breaks = sum(1 for i in (3, 5) if i < periods_per_day - 1)
    return _ok(f'{periods_per_day} periods and {n_breaks} break{"s" if n_breaks != 1 else ""} set from the school-day settings.',
               url_for('settings.timetable_slots'))


@settings_bp.route('/timetable-slots/save', methods=['POST'])
@login_required
def save_timetable_slots():
    """Save timetable slots"""
    try:
        from datetime import time

        slot_ids = request.form.getlist('slot_id[]')
        names = request.form.getlist('name[]')
        start_times = request.form.getlist('start_time[]')
        end_times = request.form.getlist('end_time[]')
        is_breaks = request.form.getlist('is_break[]')
        after_periods = request.form.getlist('after_period[]')

        for i, slot_id in enumerate(slot_ids):
            if slot_id:
                slot = db.session.get(TimetableSlot, int(slot_id))
                if slot:
                    slot.name = names[i] if i < len(names) else slot.name

                    if i < len(start_times) and start_times[i]:
                        h, m = map(int, start_times[i].split(':'))
                        slot.start_time = time(h, m)

                    if i < len(end_times) and end_times[i]:
                        h, m = map(int, end_times[i].split(':'))
                        slot.end_time = time(h, m)

                    slot.is_break = str(i) in is_breaks
                    slot.order = i + 1
                    # Keep the stored length in step with the times just saved.
                    if slot.start_time and slot.end_time:
                        mins = (slot.end_time.hour * 60 + slot.end_time.minute) - \
                               (slot.start_time.hour * 60 + slot.start_time.minute)
                        if mins > 0:
                            slot.duration_minutes = mins

                    # after_period only means anything for a break — "this
                    # break belongs immediately after teaching period N" — so
                    # a non-break row (or a blank value) clears it.
                    raw = after_periods[i] if i < len(after_periods) else ''
                    slot.after_period = int(raw) if slot.is_break and str(raw).strip() != '' else None

        db.session.commit()
        # Apply the (possibly just-declared) after_period rule immediately —
        # the whole point of this field is a one-edit fix, not a silent value
        # that only takes effect on someone else's next page load.
        from utils.timetable_slots import repair_slot_schedule
        repair_slot_schedule()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('settings.timetable_slots'))
    return _ok('Timetable slots updated!', url_for('settings.timetable_slots'))


# ============================================================================
# DATABASE BACKUP & RESTORE
# ============================================================================

@settings_bp.route('/backup')
@central_admin_required
def backup_page():
    """Backup and restore page. Central-admin only: the backup subsystem operates
    on the entire multi-branch database, and this page lists backup filenames and
    whole-DB record counts."""
    # Get database info
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'school.db')
    db_size = 0
    if os.path.exists(db_path):
        db_size = os.path.getsize(db_path)

    # Get record counts
    counts = {
        'students': Student.query.count(),
        'sessions': AcademicSession.query.count(),
        'terms': Term.query.count(),
        'users': User.query.count()
    }

    from flask import current_app
    from utils.backup import list_backups, backup_age_days as _backup_age_days
    backups = list_backups(current_app)
    return _render({
        'page': 'backup',
        'db_size': db_size,
        'counts': counts,
        'download_url': url_for('settings.download_backup'),
        'export_json_url': url_for('settings.export_json'),
        'create_url': url_for('settings.create_backup'),
        'restore_url': url_for('settings.restore_backup'),
        'back_url': url_for('settings.index'),
        'last_backup_days': (_backup_age_days(max(b['modified'] for b in backups))
                             if backups and all(b.get('modified') for b in backups) else None),
        'backups': [{
            'name': b['name'],
            'modified': b['modified'].strftime('%d %b %Y %H:%M') if b.get('modified') else '',
            'size': b['size'],
            'download_url': url_for('settings.download_backup_file', name=b['name']),
        } for b in backups],
    })


@settings_bp.route('/backup/create', methods=['POST'])
@central_admin_required
def create_backup():
    from flask import current_app
    from utils.backup import make_backup
    path = make_backup(current_app)
    if path:
        return _ok('Backup created.', url_for('settings.backup_page'))
    return _err('Could not create backup.', url_for('settings.backup_page'))


@settings_bp.route('/backup/file/<path:name>')
@central_admin_required
@rate_limited('db_export', max_requests=12, window_minutes=10)
def download_backup_file(name):
    import os as _os
    from flask import current_app
    safe = _os.path.basename(name)
    if not (safe.startswith('school_') and safe.endswith(('.db', '.sql'))):
        flash('Invalid backup file.', 'error')
        return redirect(url_for('settings.backup_page'))
    path = _os.path.join(current_app.config['BASE_DIR'], 'instance', 'backups', safe)
    if not _os.path.exists(path):
        flash('Backup not found.', 'error')
        return redirect(url_for('settings.backup_page'))
    mimetype = 'application/sql' if safe.endswith('.sql') else 'application/x-sqlite3'
    log_action('data.backup_download', detail=safe)
    return send_file(path, as_attachment=True, download_name=safe, mimetype=mimetype)


@settings_bp.route('/backup/download')
@central_admin_required
@rate_limited('db_export', max_requests=12, window_minutes=10)
def download_backup():
    """Download database backup"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'school.db')

        if not os.path.exists(db_path):
            flash('Database file not found!', 'error')
            return redirect(url_for('settings.backup_page'))

        # Create backup filename with timestamp
        timestamp = timeutil.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'school_backup_{timestamp}.db'

        log_action('data.backup_download', detail=backup_filename)
        return send_file(
            db_path,
            as_attachment=True,
            download_name=backup_filename,
            mimetype='application/x-sqlite3'
        )
    except Exception as e:
        flash(f'Error creating backup: {str(e)}', 'error')
        return redirect(url_for('settings.backup_page'))


@settings_bp.route('/backup/export-json')
@central_admin_required
@rate_limited('db_export', max_requests=12, window_minutes=10)
def export_json():
    """Export all data to JSON"""
    log_action('data.export_json', detail='full data export')   # log the authorized attempt
    try:
        from models import (
            Student, ParentContact, AcademicSession, SchoolSettings, GradeScale, AssessmentType
        )

        data = {
            'export_date': timeutil.now().isoformat(),
            'school_settings': [{
                'key': s.key, 'value': s.value, 'value_type': s.value_type
            } for s in SchoolSettings.query.all()],
            'grade_scales': [{
                'grade': g.grade, 'min_score': g.min_score, 'max_score': g.max_score,
                'remark': g.remark, 'order': g.order
            } for g in GradeScale.query.all()],
            'assessment_types': [{
                'name': a.name, 'short_name': a.short_name, 'max_score': a.max_score, 'order': a.order
            } for a in AssessmentType.query.filter_by(is_active=True).all()],
            'students': [{
                'student_id': s.student_id, 'first_name': s.first_name, 'middle_name': s.middle_name,
                'surname': s.surname, 'gender': s.gender,
                'date_of_birth': s.date_of_birth.isoformat() if s.date_of_birth else None,
                'religion': s.religion, 'home_address': s.home_address, 'hobbies': s.hobbies,
                'is_active': s.is_active
            } for s in Student.query.all()],
            'parent_contacts': [{
                'student_id': p.student.student_id, 'phone_number': p.phone_number,
                'relationship': p.relationship, 'name': p.name, 'is_primary': p.is_primary
            } for p in ParentContact.query.all()],
            'academic_sessions': [{
                'name': s.name,
                'start_date': s.start_date.isoformat() if s.start_date else None,
                'end_date': s.end_date.isoformat() if s.end_date else None,
                'is_active': s.is_active
            } for s in AcademicSession.query.all()],
        }

        # Create JSON response
        json_str = json.dumps(data, indent=2)
        timestamp = timeutil.now().strftime('%Y%m%d_%H%M%S')

        return Response(
            json_str,
            mimetype='application/json',
            headers={'Content-Disposition': f'attachment; filename=school_export_{timestamp}.json'}
        )
    except Exception as e:
        flash(f'Error exporting data: {str(e)}', 'error')
        return redirect(url_for('settings.backup_page'))


@settings_bp.route('/backup/restore', methods=['POST'])
@central_admin_required
def restore_backup():
    """Restore database from an uploaded backup (SQLite .db or Postgres .sql)."""
    import tempfile
    from flask import current_app
    from utils.backup import restore_database

    if 'file' not in request.files:
        flash('No file selected.', 'error')
        return redirect(url_for('settings.backup_page'))

    file = request.files['file']
    if not file.filename:
        flash('No file selected.', 'error')
        return redirect(url_for('settings.backup_page'))

    if not file.filename.lower().endswith(('.db', '.sql')):
        flash('Please upload a .db (SQLite) or .sql (PostgreSQL) backup file.', 'error')
        return redirect(url_for('settings.backup_page'))

    # Wholesale live-DB replacement is destructive and admin-equivalent — require
    # an explicit typed confirmation in addition to the central-admin gate.
    if (request.form.get('confirm') or '').strip().upper() != 'RESTORE':
        flash('Type RESTORE to confirm the database replacement.', 'error')
        return redirect(url_for('settings.backup_page'))

    # Stage the upload to a temp file, then let the backend-aware helper apply it.
    suffix = '.sql' if file.filename.lower().endswith('.sql') else '.db'
    fd, tmp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    try:
        file.save(tmp_path)
        # Defence-in-depth: validate the content, not just the extension, before
        # handing it to psql / overwriting the SQLite file.
        with open(tmp_path, 'rb') as fh:
            head = fh.read(512)
        if suffix == '.db' and not head.startswith(b'SQLite format 3\x00'):
            flash('That .db file is not a valid SQLite database.', 'error')
            return redirect(url_for('settings.backup_page'))
        if suffix == '.sql':
            try:
                text_head = head.decode('utf-8', 'ignore')
            except Exception:
                text_head = ''
            if not any(m in text_head for m in ('--', 'SET ', 'CREATE', 'INSERT', 'COPY', 'PGDMP')):
                flash('That .sql file does not look like a PostgreSQL dump.', 'error')
                return redirect(url_for('settings.backup_page'))
        ok, message = restore_database(current_app, tmp_path, file.filename)
        # Audit this high-impact action regardless of outcome.
        try:
            from utils.audit import log_action
            log_action('settings.restore_database',
                       detail=('ok' if ok else 'failed') + f': {file.filename}',
                       target_type='database', target_label=file.filename)
        except Exception:
            pass
        flash(message, 'success' if ok else 'error')
    except Exception as e:
        flash(f'Error restoring backup: {str(e)}', 'error')
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    return redirect(url_for('settings.backup_page'))


# ============================================================================
# USER MANAGEMENT
# ============================================================================

@settings_bp.route('/users')
@central_admin_required
def users_list():
    """Users live in the Users section (directory, permissions, groups); this
    old Settings copy now just takes you there."""
    return redirect(url_for('users.index'))


@settings_bp.route('/users/add', methods=['GET', 'POST'])
@central_admin_required
def add_user():
    """Add new user"""
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip().lower()
            email = request.form.get('email', '').strip().lower()
            full_name = request.form.get('full_name', '').strip()
            password = request.form.get('password', '')
            from routes.users import _safe_role
            role = _safe_role(request.form.get('role', 'teacher'))

            if not username or not password:
                return _err('Username and password are required.', url_for('settings.add_user'))

            # Check for duplicates
            if User.query.filter_by(username=username).first():
                return _err('Username already exists.', url_for('settings.add_user'))

            user = User(
                username=username,
                email=email or None,
                full_name=full_name or None,
                role=role
            )
            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            log_action('user.create', target_type='user', target_label=username)
            return _ok(f'User {username} created!', url_for('users.view_user', user_id=user.id))
        except Exception as e:
            db.session.rollback()
            return _err(f'Error: {str(e)}', url_for('settings.add_user'))

    return redirect(url_for('users.add_user'))


@settings_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@central_admin_required
def edit_user(user_id):
    """Edit user"""
    user = db.get_or_404(User, user_id)

    if request.method == 'POST':
        try:
            from routes.users import _safe_role
            from flask import session as _sess
            user.email = request.form.get('email', '').strip().lower() or None
            user.full_name = request.form.get('full_name', '').strip() or None
            user.role = _safe_role(request.form.get('role'), existing=user.role)
            active = request.form.get('is_active') == 'on'
            if not active and user.id == _sess.get('user_id'):
                return _err('You can’t switch off your own account.', url_for('users.edit_user', user_id=user_id))
            user.is_active = active

            # Update password if provided
            new_password = request.form.get('password', '').strip()
            if new_password:
                user.set_password(new_password)

            db.session.commit()
            log_action('user.update', target_type='user', target_label=user.username)
            return _ok('User updated!', url_for('users.view_user', user_id=user.id))
        except Exception as e:
            db.session.rollback()
            return _err(f'Error: {str(e)}', url_for('users.edit_user', user_id=user_id))

    return redirect(url_for('users.edit_user', user_id=user.id))


@settings_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@central_admin_required
def delete_user(user_id):
    """Delete user"""
    user = db.get_or_404(User, user_id)
    from flask import session as _sess
    if user.id == _sess.get('user_id'):
        return _err('You can’t delete your own account.', url_for('users.index'))

    # Prevent deleting last admin
    if user.role == 'admin':
        admin_count = User.query.filter_by(role='admin', is_active=True).count()
        if admin_count <= 1:
            return _err('Cannot delete the last admin user!', url_for('users.index'))

    try:
        db.session.delete(user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return _err(f'Error: {str(e)}', url_for('users.index'))
    log_action('user.delete', target_type='user', target_label=user.username)
    return _ok('User deleted!', url_for('users.index'))


@settings_bp.route('/notifications', methods=['GET', 'POST'])
@login_required
def notification_prefs():
    """Per-user notification-channel preferences (opt-out). Enforcement is gated
    by the NOTIFY_PREFS flag; today the in-app bell honours it."""
    from utils.notify_prefs import (CHANNELS, CHANNEL_LABELS, get_prefs, set_pref,
                                    flag_enabled, PUSH_TOPICS, PUSH_TOPIC_LABELS,
                                    set_push_topic, get_push_topics)
    uid = session.get('user_id')
    if request.method == 'POST':
        if uid:
            for ch in CHANNELS:
                set_pref(uid, ch, request.form.get('ch_' + ch) == 'on')
            # Per-category push toggles (only meaningful while the push channel is on).
            for topic in PUSH_TOPICS:
                set_push_topic(uid, topic, request.form.get('pushcat_' + topic) == 'on')
            flash('Notification preferences saved.', 'success')
        else:
            flash('Sign in with a staff account to set notification preferences.', 'warning')
        return redirect(url_for('settings.notification_prefs'))
    if _wants_json():   # the staff app
        return _render({
            'page': 'notifications', 'has_user': bool(uid), 'flag_on': flag_enabled(),
            'channels': [{'id': ch, 'label': CHANNEL_LABELS.get(ch, ch)} for ch in CHANNELS],
            'prefs': get_prefs(uid) if uid else {},
            'push_topics': [{'id': t, 'label': PUSH_TOPIC_LABELS.get(t, t)} for t in PUSH_TOPICS],
            'push_topic_prefs': get_push_topics(uid) if uid else {},
            'ready': _channel_readiness(uid),
            'submit_url': url_for('settings.notification_prefs'), 'back_url': url_for('settings.index'),
        })
    return render_template('settings/notifications.html',
                           prefs=get_prefs(uid) if uid else {}, channels=CHANNELS,
                           labels=CHANNEL_LABELS, has_user=bool(uid), flag_on=flag_enabled(),
                           push_topics=PUSH_TOPICS, push_topic_labels=PUSH_TOPIC_LABELS,
                           push_topic_prefs=get_push_topics(uid) if uid else {},
                           ready=_channel_readiness(uid), account_url=_safe_url('auth.account'))


@settings_bp.route('/staff-alerts', methods=['GET', 'POST'])
@central_admin_required
def staff_alerts():
    """School-wide staff alerts: which kinds are on, their times, how many
    minutes before a lesson, the score deadline and quiet hours."""
    from utils import staff_alerts as sa
    if request.method == 'POST':
        sa.save_settings(request.form)
        log_action('settings.staff_alerts', target_type='settings', target_label='staff alerts')
        return _ok('Staff alerts saved.', url_for('settings.staff_alerts'))
    view = sa.settings_view()
    if _wants_json():   # the staff app
        return _render(dict(view, page='staff_alerts', submit_url=url_for('settings.staff_alerts'),
                            back_url=url_for('settings.index')))
    return render_template('settings/staff_alerts.html', v=view)


def _channel_readiness(uid):
    """Per channel: is the server set up to send on it, and does this user
    have the address it needs — so a ticked box that can never fire is visible."""
    out = {'inapp': {'server': True, 'target': True, 'to': 'The bell at the top of every page'}}
    user = db.session.get(User, uid) if uid else None
    try:
        from utils import mailer
        out['email'] = {'server': mailer.is_configured(), 'target': bool(user and user.email),
                        'to': (user.email if user and user.email else None)}
    except Exception:
        out['email'] = {'server': False, 'target': False, 'to': None}
    try:
        from utils import sms_gateway
        out['sms'] = {'server': sms_gateway.is_configured(), 'target': bool(user and user.phone),
                      'to': (user.phone if user and user.phone else None)}
    except Exception:
        out['sms'] = {'server': False, 'target': False, 'to': None}
    try:
        from utils import webpush
        from models import PushSubscription
        n = PushSubscription.query.filter_by(user_id=uid).count() if uid else 0
        out['push'] = {'server': webpush.is_configured(), 'target': n > 0, 'devices': n,
                       'to': f'{n} device{"s" if n != 1 else ""}' if n else None}
    except Exception:
        out['push'] = {'server': False, 'target': False, 'devices': 0, 'to': None}
    return out


# ============================================================================
# TEST STUDENT — an admin's own student account for trying the student app
# ============================================================================

@settings_bp.route('/test-student', methods=['GET', 'POST'])
def test_student():
    """One student account the admins use to try the student app and student
    pages. It studies every subject and never appears in the school's data
    (utils.test_student)."""
    from utils import test_student as ts
    if not is_admin():
        return _err('Only admins can manage the test student.', url_for('settings.index'), 403)
    here = url_for('settings.test_student')
    if request.method == 'POST':
        action = request.form.get('action') or 'save'
        try:
            if action == 'fresh':
                ts.start_fresh()
                log_action('test_student.fresh', target_type='student', target_label='test student')
                return _ok('Started fresh: the test student has no answers, streaks or papers now.', here)
            if action == 'clear_topics':
                n = ts.clear_topics(request.form.getlist('topic'))
                log_action('test_student.clear_topics', target_type='student', target_label='test student')
                return _ok('Removed %d answer%s from those topics: they no longer come back for review or count as '
                           'seen. Streaks, badges and other topics stay.' % (n, '' if n == 1 else 's'), here)
            if action == 'remove':
                ts.remove()
                log_action('test_student.remove', target_type='student', target_label='test student')
                return _ok('Test student removed. It can no longer sign in.', here)
            had = ts.current() is not None
            ts.save(request.form.get('first_name'), request.form.get('surname'), request.form.get('gender'),
                    request.form.get('login_id'), request.form.get('password') or '',
                    request.form.get('class_key') or '', request.form.get('middle_name'),
                    request.form.getlist('jamb_subjects[]') if 'jamb_subjects_sent' in request.form else None,
                    {k: request.form.get(k) for k in ts.CHOICE_FIELDS} if 'choices_sent' in request.form else None)
            log_action('test_student.save', target_type='student', target_label='test student')
            return _ok('Test student saved.' if had else 'Test student made — sign in to the student app with its Student ID and password.', here)
        except ts.TestStudentError as e:
            return _err(str(e), here)
    view = ts.summary()
    if _wants_json():   # the staff app
        return _render(dict(view, page='test_student', submit_url=here, back_url=url_for('settings.index')))
    return render_template('settings/test_student.html', v=view)
