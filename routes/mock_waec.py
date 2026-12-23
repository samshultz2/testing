"""
Mock WAEC Examination Routes

Full management of internal Mock WAEC exams (multiple per session), mirroring the
real WAEC section but marked out of 100 with auto-derived A1-F9 grades. Includes
single-student entry, a paste-and-preview bulk importer, per-student progression,
school analytics, Excel export, and live feeding of the analytics inference engine.
"""
import re
from datetime import datetime

from flask import (Blueprint, request, redirect, url_for, flash, render_template,
                   abort, send_file)
from openpyxl import Workbook

from sqlalchemy.orm import contains_eager
from models import db, Student, AcademicSession, SchoolSettings
from models.mock_waec import (MockWAECExam, MockWAECResult, MockWAECAnalytics,
                              waec_grade_from_score, PASS_GRADES)
from utils.helpers import (login_required, get_active_session, get_sss3_students,
                           WAEC_SUBJECTS, WAEC_GRADES, WAEC_DEFAULT_SUBJECTS,
                           STREAM_WAEC_SUBJECTS, student_subject_map)
from utils.security import rate_limited
from utils.branch_scope import require_branch_access, branch_for_new, scope_query
from utils.csrf import csrf_protect
from utils.web_exports import xlsx_response, formula_guard
from utils.analytics_engine import recompute_student_safe
from utils.subject_match import canonical_subject
from utils.spa import section_responders

# JSON for the staff app on the entry pages (the website keeps its templates).
_wants_json, _render, _, _ = section_responders('mock_waec/index.html', 'mock_waec_json', 'mock_waec.index')

mock_waec_bp = Blueprint('mock_waec', __name__, url_prefix='/mock-waec')

# =============================================================================
# DASHBOARD
# =============================================================================

@mock_waec_bp.route('/')
@login_required
def index():
    """Mock WAEC dashboard: exams for the selected session + cohort comparison."""
    active_session = get_active_session()
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()

    session_id = request.args.get('session_id', type=int)
    if not session_id and active_session:
        session_id = active_session.id

    # A derived SSS3-arm teacher sees the exams for entry, but only their arm's
    # counts and none of the cohort comparison.
    from utils.access_control import has_sss3_exam_access, exam_student_scope
    derived = has_sss3_exam_access()
    scope = exam_student_scope()

    exams, comparison, arm_counts = [], [], {}
    if session_id:
        exams = scope_query(MockWAECExam.query.filter_by(session_id=session_id),
                            MockWAECExam).order_by(MockWAECExam.exam_number).all()
        if scope is None:
            comparison = MockWAECAnalytics.compare_mock_exams(session_id)
        else:
            for e in exams:
                arm_counts[e.id] = len({r.student_id for r in e.results
                                        if r.student_id in scope})

    return render_template('mock_waec/index.html',
        sessions=sessions, selected_session_id=session_id,
        exams=exams, comparison=comparison,
        derived_exam=derived, arm_counts=arm_counts, released_ids=_released_ids())


# =============================================================================
# EXAM MANAGEMENT
# =============================================================================

def _parse_end_date(raw, start):
    """Optional last-paper date: None when blank, unreadable or the same day as
    the start (a one-day exam), False when it falls before the start."""
    raw = (raw or '').strip()
    if not raw:
        return None
    try:
        end = datetime.strptime(raw, '%Y-%m-%d').date()
    except ValueError:
        return None
    if start and end < start:
        return False
    return None if start and end == start else end


@mock_waec_bp.route('/exam/create', methods=['GET', 'POST'])
@login_required
@csrf_protect
def create_exam():
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    if request.method == 'POST':
        try:
            session_id = request.form.get('session_id', type=int)
            exam_number = request.form.get('exam_number', type=int)
            exam_date = request.form.get('exam_date')
            name = (request.form.get('name') or '').strip()
            description = (request.form.get('description') or '').strip()

            if not session_id or not exam_number or not exam_date:
                flash('Please fill all required fields.', 'error')
                return redirect(url_for('mock_waec.create_exam'))

            new_branch_id = branch_for_new(request.form.get('branch_id', type=int))
            if MockWAECExam.query.filter_by(session_id=session_id, exam_number=exam_number,
                                            branch_id=new_branch_id).first():
                flash(f'Mock WAEC #{exam_number} already exists for this session.', 'error')
                return redirect(url_for('mock_waec.create_exam'))

            try:
                exam_date = datetime.strptime(exam_date, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'error')
                return redirect(url_for('mock_waec.create_exam'))

            end_date = _parse_end_date(request.form.get('end_date'), exam_date)
            if end_date is False:
                flash('The last paper can\'t be before the first paper.', 'error')
                return redirect(url_for('mock_waec.create_exam'))

            session_obj = db.session.get(AcademicSession, session_id)
            if not name:
                ordinals = {1: 'First', 2: 'Second', 3: 'Third', 4: 'Fourth'}
                name = f"{ordinals.get(exam_number, str(exam_number))} Mock WAEC {session_obj.name}"

            exam = MockWAECExam(name=name, exam_number=exam_number, session_id=session_id,
                                exam_date=exam_date, end_date=end_date,
                                description=description, branch_id=new_branch_id)
            db.session.add(exam)
            db.session.commit()
            flash(f'{exam.display_name} created.', 'success')
            return redirect(url_for('mock_waec.view_exam', exam_id=exam.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating exam: {e}', 'error')

    existing = {str(s.id): [e.exam_number for e in MockWAECExam.query.filter_by(session_id=s.id).all()]
                for s in sessions}
    if _wants_json():
        act = get_active_session()
        return _render({'page': 'create_exam', 'existing_exams': existing,
                        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
                        'active_session_id': act.id if act else None,
                        'submit_url': url_for('mock_waec.create_exam')})
    return render_template('mock_waec/create_exam.html',
        sessions=sessions, existing_exams=existing, exam=None)


@mock_waec_bp.route('/exam/<int:exam_id>/edit', methods=['GET', 'POST'])
@login_required
@csrf_protect
def edit_exam(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    if request.method == 'POST':
        exam.name = (request.form.get('name') or exam.name).strip()
        d = request.form.get('exam_date')
        if d:
            try:
                exam.exam_date = datetime.strptime(d, '%Y-%m-%d').date()
            except ValueError:
                pass
        end_date = _parse_end_date(request.form.get('end_date'), exam.exam_date)
        if end_date is False:
            flash('The last paper can\'t be before the first paper.', 'error')
            return redirect(url_for('mock_waec.edit_exam', exam_id=exam.id))
        exam.end_date = end_date
        exam.description = (request.form.get('description') or '').strip()
        exam.is_completed = bool(request.form.get('is_completed'))
        if request.form.get('release_field'):        # forms that show the switch (older app copies don't send it)
            from utils.mock_waec_release import set_released
            set_released(exam.id, bool(request.form.get('results_released')))
        db.session.commit()
        flash('Mock WAEC exam updated.', 'success')
        return redirect(url_for('mock_waec.view_exam', exam_id=exam.id))
    if _wants_json():
        return _render({'page': 'edit_exam', 'exam': {
            'id': exam.id, 'name': exam.name or '', 'description': exam.description or '',
            'exam_date': exam.exam_date.strftime('%Y-%m-%d') if exam.exam_date else '',
            'end_date': exam.end_date.strftime('%Y-%m-%d') if exam.end_date else '',
            'is_completed': bool(exam.is_completed), 'display_name': exam.display_name,
            'results_released': _released(exam.id),
            'session_name': exam.session.name if exam.session else ''},
            'submit_url': url_for('mock_waec.edit_exam', exam_id=exam.id),
            'delete_url': url_for('mock_waec.delete_exam', exam_id=exam.id)})
    return render_template('mock_waec/create_exam.html', exam=exam, results_released=_released(exam.id),
        sessions=AcademicSession.query.order_by(AcademicSession.name.desc()).all(),
        existing_exams={})


def _released_ids():
    from utils.mock_waec_release import released_ids
    return released_ids()


def _released(exam_id):
    from utils.mock_waec_release import is_released
    return is_released(exam_id)


@mock_waec_bp.route('/exam/<int:exam_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_exam(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    session_id = exam.session_id
    affected = [sid for (sid,) in db.session.query(MockWAECResult.student_id)
                .filter_by(mock_exam_id=exam_id).distinct().all()]
    db.session.delete(exam)
    db.session.commit()
    for sid in affected:
        recompute_student_safe(sid)
    flash('Mock WAEC exam and its results deleted.', 'success')
    return redirect(url_for('mock_waec.index', session_id=session_id))


@mock_waec_bp.route('/exam/<int:exam_id>')
@login_required
def view_exam(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    stats = MockWAECAnalytics.get_exam_statistics(exam_id)

    # Per-student rows (subject grades collapsed) for the results table.
    # contains_eager reuses the join to hydrate .student instead of a lazy
    # load per row (identity-map dedup means it's "only" one query per
    # distinct student otherwise, but that's still N extra queries for an
    # N-student cohort).
    rows = {}
    result_rows = (MockWAECResult.query.filter_by(mock_exam_id=exam_id)
                   .join(Student).options(contains_eager(MockWAECResult.student)).all())
    for r in result_rows:
        rows.setdefault(r.student_id, {'student': r.student, 'results': []})
        rows[r.student_id]['results'].append(r)
    students = []
    for sid, info in rows.items():
        summary = MockWAECAnalytics._summarise(info['results'])
        students.append({'student': info['student'],
                         'results': sorted(info['results'], key=lambda x: x.subject),
                         **summary})
    students.sort(key=lambda s: (s['credits'], s['average_score'] or 0), reverse=True)
    from utils.exam_results_doc import WAEC_COLS
    return render_template('mock_waec/view_exam.html', exam=exam, stats=stats, students=students,
                           waec_export_cols=WAEC_COLS)


# =============================================================================
# BROADSHEET — the full score+grade matrix, printable, with the summary block
# =============================================================================

@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet')
@login_required
def broadsheet(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.mock_broadsheet_extras import enrich, change_text
    bs = enrich(MockWAECAnalytics.get_broadsheet(exam_id))
    return render_template('mock_waec/broadsheet.html', exam=exam, bs=bs,
                           grade_classes=_GRADE_CLASS, change_text=change_text)


@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet/print')
@login_required
def broadsheet_print(exam_id):
    """A4/A3/A2 print layout of the full broadsheet — bold, full-bleed, nothing
    hidden. With many subjects the columns are split across page-groups
    (``cols`` per group, 0 = all on one wide page) so the text stays large and
    readable; each group repeats the S/N + Name columns and paginates
    vertically across pages."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    return render_template('mock_waec/pdf_preview.html', exam=exam,
        title='Broadsheet (PDF)', show_cols=True, show_orient=True, show_size=True, show_names=True,
        show_layout_mode=True, options=_OPTS_BROADSHEET,
        pdf_url=url_for('mock_waec.broadsheet_pdf_view', exam_id=exam_id),
        xlsx_url=url_for('mock_waec.broadsheet_export', exam_id=exam_id),
        back_url=url_for('mock_waec.broadsheet', exam_id=exam_id))


@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet.pdf')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def broadsheet_pdf_view(exam_id):
    """Server-side broadsheet PDF — school header, optional COMPETENCE RESULT
    banner, no admission numbers. Previews inline; ?download=1 to save."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    bs = MockWAECAnalytics.get_broadsheet(exam_id)
    if not bs or not bs['rows']:
        flash('No results recorded yet.', 'warning')
        return redirect(url_for('mock_waec.broadsheet', exam_id=exam_id))
    from utils.mock_broadsheet_extras import enrich
    enrich(bs)
    from utils.mock_waec_pdf import broadsheet_pdf
    per = request.args.get('cols', default=8, type=int)
    size = request.args.get('size', 'A4').upper()
    school = _school_profile()
    school['branch_name'] = _branch_name(exam.branch_id)
    buf = broadsheet_pdf(bs, exam, school,
                         opts=_pdf_opts(), per=(per if per and per > 0 else 0),
                         orient=request.args.get('orient', 'landscape'),
                         size=(size if size in _PAPER_SIZES_OK else 'A4'),
                         separate_cols=request.args.get('mode') == 'separate')
    name = f"broadsheet_{exam.exam_number}_{exam.session.name.replace('/', '-')}.pdf"
    return send_file(buf, mimetype='application/pdf',
                     as_attachment=request.args.get('download') == '1', download_name=name)


@mock_waec_bp.route('/exam/<int:exam_id>/to-term-results', methods=['GET', 'POST'])
@login_required
@csrf_protect
def to_term_results(exam_id):
    """Copy this mock's scores (out of 100) into the term results as CBT +
    Theory — scaled to each subject's CBT + Theory total (70 with a mid-term /
    practical, 80 without) and split in whole numbers. Preview first; nothing is
    written until the user confirms."""
    from models import Term
    from utils.helpers import get_active_term
    from utils.access_control import is_admin, module_level
    from utils import mock_to_term as m2t
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    can_results = is_admin() or module_level('results') == 'edit'
    # Third term is WAEC time: SSS3 has no internal results then (they're
    # hidden from third-term results / analytics), so only 1st and 2nd term.
    terms = [t for t in Term.query.filter_by(session_id=exam.session_id).order_by(Term.term_number).all()
             if t.term_number != 3]
    active = get_active_term()
    default = active.id if active and any(t.id == active.id for t in terms) else (terms[-1].id if terms else None)
    term_id = request.values.get('term_id', type=int) or default
    term = next((t for t in terms if t.id == term_id), None)
    if term_id and not term and request.method == 'POST':
        flash('Mock scores can only go into first or second term results — third term is WAEC time.', 'error')
        return redirect(url_for('mock_waec.to_term_results', exam_id=exam_id))
    if term_id and not term:
        term = next((t for t in terms if t.id == default), None)
    if request.method == 'POST':
        if not can_results:
            flash('You need permission to edit term results to do this.', 'error')
            return redirect(url_for('mock_waec.to_term_results', exam_id=exam_id, term_id=term_id))
        if not term:
            abort(400)
        replace = request.form.get('replace') == '1'
        res = m2t.apply(m2t.plan(exam, term.id), term.id, replace=replace)
        if res['locked']:
            flash(f'{term.name} results are published — an admin must unpublish them first.', 'error')
        else:
            msg = f'{res["saved"]} CBT / Theory score{"s" if res["saved"] != 1 else ""} recorded in {term.name} results'
            msg += f' across {res["classes"]} class{"es" if res["classes"] != 1 else ""}.'
            if res['skipped']:
                msg += f' {res["skipped"]} already had a score and were left as they were.'
            if res['blocked']:
                msg += f' {res["blocked"]} existing score(s) need a teacher who may edit results.'
            flash(msg, 'success')
            from utils.audit import log_action
            log_action('mock_waec.to_term_results',
                       detail=f'{exam.display_name} → {term.name}: {res["saved"]} saved, replace={replace}')
        return redirect(url_for('mock_waec.to_term_results', exam_id=exam_id, term_id=term.id))
    p = m2t.plan(exam, term.id) if term else {'rows': [], 'by_subject': {}, 'counts': {}}
    if _wants_json():
        rows = [{'student': r['student'].full_name if r['student'] else '', 'student_id': r['student'].id if r['student'] else None,
                 'class': r['assignment'].display_name if r.get('assignment') else '', 'subject': r['subject'],
                 'mock': r['mock'], 'status': r['status'], 'target': r.get('target'),
                 'columns': [{'label': c['label'], 'max': c['max'], 'new': c['new'], 'old': c['old']} for c in r.get('columns') or []]}
                for r in p.get('rows') or []]
        return _render({'page': 'to_term', 'exam': {'id': exam.id, 'display_name': exam.display_name},
                        'terms': [{'id': x.id, 'name': x.name} for x in terms], 'term_id': term.id if term else None,
                        'rows': rows, 'counts': dict(p.get('counts') or {}), 'can_results': can_results,
                        'submit_url': url_for('mock_waec.to_term_results', exam_id=exam.id)})
    return render_template('mock_waec/to_term.html', exam=exam, terms=terms, term=term,
                           plan=p, can_results=can_results)


@mock_waec_bp.route('/viewer')
@login_required
def pdf_viewer():
    """Full-screen PDF viewer for Mock WAEC PDFs and the blank application
    form — renders in the page, so
    phones view it instead of downloading it (Android Chrome won't show a
    PDF opened in a tab). Only this module's own PDF links are accepted."""
    from urllib.parse import urlsplit
    src = request.args.get('src', '')
    parts = urlsplit(src)
    allowed = ((parts.path.startswith(('/mock-waec/', '/mock-jamb/')) and parts.path.endswith('.pdf'))
               or parts.path == '/admissions/applicants/blank-form.pdf'
               or re.fullmatch(r'/admissions/applicants/\d+/export', parts.path))
    if parts.scheme or parts.netloc or not allowed or '..' in parts.path:
        abort(400)
    title = (request.args.get('title') or 'Document')[:120]
    sep = '&' if parts.query else '?'
    return render_template('mock_waec/pdf_viewer.html', src=src, title=title,
                           download=src + sep + 'download=1',
                           back=(request.referrer if (request.referrer or '').startswith(request.host_url)
                                 else url_for('mock_waec.index')))


@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet/blank')
@login_required
def broadsheet_blank(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    # Offer a subject picker: the full ordered catalogue, with the subjects the
    # cohort actually offers (saved WAEC subjects) pre-checked. Only checked
    # subjects go on the printed sheet.
    students = get_sss3_students()
    smap = student_subject_map(students)
    offered = set().union(*[set(smap.get(s.id, {}).get('waec') or []) for s in students]) if students else set()
    saved = offered or set(WAEC_DEFAULT_SUBJECTS)
    candidates = MockWAECAnalytics._ordered_subjects(saved | set(WAEC_DEFAULT_SUBJECTS))
    subject_choices = [{'name': s, 'checked': s in saved} for s in candidates]
    return render_template('mock_waec/pdf_preview.html', exam=exam, show_cols=True,
        show_orient=True, show_size=True, show_names=True,
        title='Blank recording sheet (PDF)', options=_OPTS_BLANK,
        subject_choices=subject_choices,
        pdf_url=url_for('mock_waec.broadsheet_blank_pdf', exam_id=exam_id),
        back_url=url_for('mock_waec.view_exam', exam_id=exam_id))


def _arm_by_student(students):
    """{student_id: current class arm label} for the active term -- best-effort,
    same shape as routes/contributions.py's arm lookup. Returns {} rather than
    raising when the SSS3/term setup can't be resolved."""
    arm_by_student = {}
    try:
        from utils.helpers import get_sss3_class, get_active_term
        from models import ClassArmAssignment, StudentEnrollment
        sss3 = get_sss3_class()
        active_term = get_active_term()
        if sss3 and active_term and students:
            assignment_ids = [a.id for a in scope_query(
                ClassArmAssignment.query.filter_by(class_id=sss3.id, term_id=active_term.id),
                ClassArmAssignment).all()]
            if assignment_ids:
                enrollments = (StudentEnrollment.query
                    .filter(StudentEnrollment.student_id.in_([s.id for s in students]),
                            StudentEnrollment.class_arm_assignment_id.in_(assignment_ids),
                            StudentEnrollment.is_active == True)
                    .all())
                for en in enrollments:
                    arm_by_student[en.student_id] = en.class_arm_assignment.arm_label
    except Exception:
        pass
    return arm_by_student


@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet/blank.pdf')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def broadsheet_blank_pdf(exam_id):
    """Empty broadsheet to fill in by hand: every SSS3 student already listed,
    with the subjects they offer as columns (others shaded out)."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    students = get_sss3_students()
    smap = student_subject_map(students)
    offered = {s.id: set(smap.get(s.id, {}).get('waec') or []) for s in students}
    union = set().union(*offered.values()) if offered else set()
    subjects = MockWAECAnalytics._ordered_subjects(union or set(WAEC_DEFAULT_SUBJECTS))
    # Optional subject filter from the preview page — keep only the checked
    # subjects (preserving the canonical order). Absent param = include all.
    picked = request.args.get('subjects')
    if picked is not None:
        wanted = {s.strip() for s in picked.split(',') if s.strip()}
        subjects = [s for s in subjects if s in wanted]
        if not subjects:
            subjects = MockWAECAnalytics._ordered_subjects(union or set(WAEC_DEFAULT_SUBJECTS))
    from utils.mock_waec_pdf import blank_broadsheet_pdf
    per = request.args.get('cols', default=0, type=int)
    size = request.args.get('size', 'A4').upper()
    school = _school_profile()
    school['branch_name'] = _branch_name(exam.branch_id)
    buf = blank_broadsheet_pdf(students, offered, subjects, exam, school,
                               opts=_pdf_opts(), per=(per if per and per > 0 else 0),
                               orient=request.args.get('orient', 'landscape'),
                               size=(size if size in _PAPER_SIZES_OK else 'A4'),
                               arm_by_student=_arm_by_student(students))
    name = f"recording_sheet_{exam.exam_number}_{exam.session.name.replace('/', '-')}.pdf"
    return send_file(buf, mimetype='application/pdf',
                     as_attachment=request.args.get('download') == '1', download_name=name)


@mock_waec_bp.route('/exam/<int:exam_id>/broadsheet/export')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def broadsheet_export(exam_id):
    """Wide broadsheet workbook: a column per subject (score + grade), with the
    per-subject offered/passed/failed/average rows beneath, just like the sheet."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from openpyxl.styles import PatternFill, Font, Alignment
    from utils.mock_broadsheet_extras import enrich, change_text, is_borderline
    bs = enrich(MockWAECAnalytics.get_broadsheet(exam_id))
    subjects = bs['subjects']
    o = _pdf_opts()                      # same switches as the PDF preview (all on by default)
    prev = bs.get('prev_exam')
    show_change = o['change'] and prev is not None

    head = ['S/N', 'Student'] + (['Arm'] if o['arm_col'] else []) + subjects
    tail = []
    if o['credits']:
        tail.append(('Credits', lambda r: r['credits']))
    if o['total']:
        tail.append(('Total', lambda r: r['total_score'] if r.get('subjects_sat') else ''))
    if o['average']:
        tail.append(('Avg %', lambda r: r['average_score'] if r['average_score'] is not None else ''))
    if show_change:
        short = prev.display_name.replace(' Mock WAEC', ' Mock')
        tail.append((f'Credits ± {short}', lambda r: change_text(r['prev']['d_credits']) if r.get('prev') else 'new'))
        tail.append((f'Avg % ± {short}', lambda r: change_text(r['prev']['d_average'])
                     if r.get('prev') and r['prev']['d_average'] is not None else ''))
    if o['position']:
        tail.append(('Position', lambda r: r.get('position') or ''))
    if o['subjects_sat']:
        tail.append(('Subjects sat', lambda r: r.get('subjects_sat', '')))
    if o['remark']:
        tail.append(('Remark', lambda r: r.get('remark', '')))
    if o['readiness']:
        tail.append(('Readiness', lambda r: r['readiness']['label'] if r.get('readiness') else ''))

    wb = Workbook()
    ws = wb.active
    ws.title = 'Broadsheet'
    ws.append(head + [t[0] for t in tail])
    for c in ws[1]:
        c.font = Font(bold=True)
    first_subj = 3 + (1 if o['arm_col'] else 0)            # 1-based column of the first subject
    fill = PatternFill('solid', fgColor='FCE3B8')
    for i, row in enumerate(bs['rows'], 1):
        line = [i, formula_guard(row['student'].full_name)] + ([row.get('arm') or ''] if o['arm_col'] else [])
        for subj in subjects:
            r = row['cells'].get(subj)
            if r is not None and r.is_absent:
                line.append('ABS')
            else:
                line.append(f'{r.score} {r.grade}' if r and r.score is not None else '')
        line += [fn(row) for _, fn in tail]
        ws.append(line)
        if o['borderline']:
            for j, subj in enumerate(subjects):
                if is_borderline(row['cells'].get(subj)):
                    ws.cell(row=ws.max_row, column=first_subj + j).fill = fill

    if o['summary']:
        ws.append([])
        ss = bs['subject_summary']
        pad = [''] * (1 if o['arm_col'] else 0)

        def _summary_row(label, fn):
            ws.append([''] + [label] + pad + [fn(ss[s]) for s in subjects] + [''] * len(tail))
            ws.cell(row=ws.max_row, column=2).font = Font(bold=True)
        if o['teacher_row']:
            _summary_row('Subject teacher', lambda d: d.get('teacher') or '')
        for key, label, fn in (
                ('row_offered', 'No. offered', lambda d: d['offered']),
                ('row_sat', 'No. sat', lambda d: d.get('sat', d['offered'])),
                ('absent_row', 'No. absent', lambda d: d.get('absent', 0)),
                ('row_passed', 'No. passed', lambda d: d['passed']),
                ('row_failed', 'No. failed', lambda d: d['failed']),
                ('row_total', 'Total score', lambda d: d['total_score'] if d.get('sat') else ''),
                ('row_avg', 'Average score %', lambda d: d['avg_score'] if d['avg_score'] is not None else ''),
                ('row_avg_grade', 'Average grade', lambda d: d['avg_grade'])):
            if o[key]:
                _summary_row(label, fn)
        if o['grade_counts']:
            for g in bs['grade_order']:
                _summary_row(f'No. with {g}', (lambda gg: lambda d: d['distribution'].get(gg, 0))(g))

    notes = ['ABS = absent']
    if o['summary']:
        notes.append('averages and grades are out of those who sat (absent students left out)')
    if o['borderline'] and bs.get('borderline_total'):
        notes.insert(0, 'Shaded score = 45–49, a few marks short of a credit')
    if show_change:
        notes.append(f'± = change since {prev.display_name}')
    ws.append([])
    ws.append(['', ' · '.join(notes)])
    ws.cell(row=ws.max_row, column=2).font = Font(italic=True, color='666666')
    ws.column_dimensions['B'].width = 30
    for j in range(len(subjects)):
        ws.cell(row=1, column=first_subj + j).alignment = Alignment(text_rotation=90, horizontal='center')

    return xlsx_response(wb, f'mock_waec_broadsheet_{exam.exam_number}_'
                             f'{exam.session.name.replace("/", "-")}.xlsx')


# Grade -> CSS badge tone, shared by the broadsheet and grid templates.
_GRADE_CLASS = {
    'A1': 'a1', 'B2': 'b', 'B3': 'b', 'C4': 'c', 'C5': 'c', 'C6': 'c',
    'D7': 'd', 'E8': 'e', 'F9': 'f',
}


@mock_waec_bp.route('/exam/<int:exam_id>/analytics')
@login_required
def analytics(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    data = MockWAECAnalytics.get_analytics(exam_id)
    return render_template('mock_waec/analytics.html', exam=exam, a=data,
                           grade_classes=_GRADE_CLASS)


@mock_waec_bp.route('/exam/<int:exam_id>/subject/<subject>')
@login_required
def subject_analysis(exam_id, subject):
    """Full analysis of one subject within a Mock WAEC exam: grade distribution
    (A1…F9 counts + %), score stats, credit/distinction/pass/fail and the
    candidate list (with score) grouped by grade."""
    from utils.analytics_service import AcademicAnalytics
    from models.mock_waec import DISTINCTION_GRADES
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    results = MockWAECResult.query.filter_by(mock_exam_id=exam_id, subject=subject).all()
    data = None
    if results:
        counts = {g: 0 for g in WAEC_GRADES}
        scores, by_grade = [], {g: [] for g in WAEC_GRADES}
        sids = list({r.student_id for r in results})
        studs = {s.id: s for s in Student.query.filter(Student.id.in_(sids or [-1])).all()}
        for r in results:
            g = r.grade if r.grade in counts else 'F9'
            counts[g] += 1
            if r.score is not None:
                scores.append(r.score)
            st = studs.get(r.student_id)
            by_grade[g].append({'name': f'{st.surname} {st.first_name}' if st else '—',
                                'admission_no': st.student_id if st else '',
                                'student_id': r.student_id, 'score': r.score})
        for g in by_grade:
            by_grade[g].sort(key=lambda x: (x['score'] is None, -(x['score'] or 0)))
        total = len(results)
        credit = sum(counts[g] for g in PASS_GRADES)
        distinction = sum(counts[g] for g in DISTINCTION_GRADES)
        fail = counts['E8'] + counts['F9']
        avg_pts = round(sum(AcademicAnalytics.GRADE_AVERAGE_POINTS.get(r.grade, 0)
                            for r in results) / total, 2)
        data = {
            'subject': subject, 'total': total, 'counts': counts,
            'distribution': [{'grade': g, 'count': counts[g],
                              'pct': round(counts[g] / total * 100, 1)} for g in WAEC_GRADES],
            'a1_count': counts['A1'],
            'credit_count': credit, 'credit_rate': round(credit / total * 100, 1),
            'distinction_count': distinction, 'distinction_rate': round(distinction / total * 100, 1),
            'pass_rate': round(credit / total * 100, 1),
            'fail_count': fail, 'fail_rate': round(fail / total * 100, 1),
            'average_points': avg_pts, 'max_points': 9,
            'avg_score': round(sum(scores) / len(scores), 1) if scores else None,
            'max_score': max(scores) if scores else None,
            'min_score': min(scores) if scores else None,
            'by_grade': by_grade,
        }
    return render_template('mock_waec/subject_analysis.html', exam=exam, subject=subject,
                           data=data, grades=WAEC_GRADES, grade_classes=_GRADE_CLASS)


@mock_waec_bp.route('/exam/<int:exam_id>/deep')
@login_required
def deep(exam_id):
    """Decision-grade deep analytics for one Mock WAEC exam — per subject, per
    teacher, per class arm, with evidence-based recommendations."""
    from utils.mock_deep_analytics import deep_analytics
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    data = deep_analytics('waec', exam_id)
    return render_template('mock_waec/deep_analytics.html', exam=exam, d=data,
                           grade_classes=_GRADE_CLASS,
                           compose_base=url_for('comms.compose'))


@mock_waec_bp.route('/trends')
@login_required
def trends():
    """Longitudinal deep analytics across many Mock WAEC exams — one session, or
    all sessions (year-over-year progress)."""
    from utils.mock_deep_analytics import deep_trends
    scope = request.args.get('scope')
    session_id = request.args.get('session_id', type=int)
    active = get_active_session()
    if scope != 'all' and not session_id and active:
        session_id = active.id
    if scope == 'all':
        session_id = None
    data = deep_trends('waec', session_id=session_id)
    for p in data.get('periods', []):
        p['deep_url'] = url_for('mock_waec.deep', exam_id=p['exam_id'])
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    return render_template('mock_waec/deep_trends.html', d=data,
                           student_moves=_student_moves(data.get('periods') or []),
                           scope='all' if session_id is None else 'session',
                           selected_session_id=session_id or '',
                           sessions=sessions,
                           compose_base=url_for('comms.compose'))


def _student_moves(periods, limit=8):
    """Students who sat both the first and the latest mock in the trend window,
    ranked by the change in credits — the climbers and the slippers."""
    if len(periods) < 2:
        return {'climbing': [], 'slipping': [], 'first': None, 'last': None}
    from models.mock_waec import PASS_GRADES
    from utils.access_control import exam_student_scope
    scope = exam_student_scope()             # own-arm only for SSS3 teachers
    first, last = periods[0], periods[-1]

    def credits(exam_id):
        out = {}
        rows = (MockWAECResult.query.filter_by(mock_exam_id=exam_id)
                .join(Student).filter(Student.is_active == True).all())   # noqa: E712
        for r in rows:
            out.setdefault(r.student_id, [0, r.student])
            if not r.is_absent and r.grade in PASS_GRADES:
                out[r.student_id][0] += 1
        return out
    a, b = credits(first['exam_id']), credits(last['exam_id'])
    moves = []
    for sid, (now, st) in b.items():
        if sid not in a or (scope is not None and sid not in scope):
            continue
        moves.append({'name': st.full_name, 'before': a[sid][0], 'now': now, 'delta': now - a[sid][0],
                      'url': url_for('mock_waec.student_progress', student_id=sid)})
    return {'climbing': sorted([m for m in moves if m['delta'] > 0], key=lambda m: (-m['delta'], m['name']))[:limit],
            'slipping': sorted([m for m in moves if m['delta'] < 0], key=lambda m: (m['delta'], m['name']))[:limit],
            'first': first['label'], 'last': last['label'], 'compared': len(moves)}


@mock_waec_bp.route('/trends/export')
@login_required
def trends_export():
    """Export the Mock WAEC progress trends. ``format`` = pdf | excel | image."""
    from utils.mock_deep_analytics import deep_trends
    from utils.mock_deep_report import trends_pdf, trends_xlsx, trends_png, trends_filename
    from utils.web_exports import pdf_response, xlsx_response, png_response
    scope = request.args.get('scope')
    session_id = request.args.get('session_id', type=int)
    if scope != 'all' and not session_id:
        active = get_active_session()
        session_id = active.id if active else None
    if scope == 'all':
        session_id = None
    data = deep_trends('waec', session_id=session_id)
    if not data or data['meta'].get('insufficient'):
        flash('Need at least two mocks with results to chart progress.', 'warning')
        return redirect(url_for('mock_waec.trends', scope=scope or '', session_id=session_id or ''))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(trends_xlsx(data), trends_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(trends_png(data), trends_filename(meta, 'png'), inline=False)
    return pdf_response(trends_pdf(data), trends_filename(meta, 'pdf'), inline=False)


@mock_waec_bp.route('/exam/<int:exam_id>/deep/export')
@login_required
def deep_export(exam_id):
    """Export the Mock WAEC deep analytics. ``format`` = pdf | excel | image."""
    from utils.mock_deep_analytics import deep_analytics
    from utils.mock_deep_report import deep_pdf, deep_xlsx, deep_png, deep_filename
    from utils.web_exports import pdf_response, xlsx_response, png_response
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    data = deep_analytics('waec', exam_id)
    if not data or data['meta'].get('empty'):
        flash('No results yet — enter scores to unlock deep analytics.', 'warning')
        return redirect(url_for('mock_waec.deep', exam_id=exam_id))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(deep_xlsx(data), deep_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(deep_png(data), deep_filename(meta, 'png'), inline=False)
    return pdf_response(deep_pdf(data), deep_filename(meta, 'pdf'), inline=False)


@mock_waec_bp.route('/exam/<int:exam_id>/validation')
@login_required
def validation(exam_id):
    """How well this Mock WAEC predicted actual WAEC grades (per subject)."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.mock_validation import waec_validation
    from models import WAECResult
    year = request.args.get('year', type=int)
    data = waec_validation(mock_exam_id=exam.id, year=year)
    years = sorted({y for (y,) in db.session.query(WAECResult.exam_year).distinct().all()}, reverse=True)
    return render_template('mock_waec/validation.html', exam=exam, v=data,
                           years=years, selected_year=year or '')


@mock_waec_bp.route('/exam/<int:exam_id>/validation/export')
@login_required
def validation_export(exam_id):
    """Export the Mock→actual WAEC validation. ``format`` = pdf | excel."""
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.mock_validation import waec_validation
    from utils.mock_validation_report import validation_pdf, validation_xlsx
    from utils.web_exports import pdf_response, xlsx_response
    year = request.args.get('year', type=int)
    data = waec_validation(mock_exam_id=exam.id, year=year)
    if not data or data['meta'].get('insufficient'):
        flash('Not enough matched subject grades to validate this mock yet.', 'warning')
        return redirect(url_for('mock_waec.validation', exam_id=exam.id))
    stem = 'waec_mock_validation'
    if (request.args.get('format') or 'pdf').lower() in ('excel', 'xlsx'):
        return xlsx_response(validation_xlsx(data), f'{stem}.xlsx')
    return pdf_response(validation_pdf(data), f'{stem}.pdf', inline=False)


# =============================================================================
# GRID ENTRY — fast spreadsheet-style entry across the whole cohort
# =============================================================================

@mock_waec_bp.route('/exam/<int:exam_id>/grid', methods=['GET', 'POST'])
@login_required
@csrf_protect
def grid_entry(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    students = get_sss3_students()

    # Column subjects: the ones chosen (checkbox form), else the exam's existing
    # subjects merged with the sensible defaults.
    existing = [s for (s,) in db.session.query(MockWAECResult.subject)
                .filter_by(mock_exam_id=exam_id).distinct().all()]
    chosen = [c for c in request.values.getlist('col') if c in WAEC_SUBJECTS]
    if chosen:
        subjects = MockWAECAnalytics._ordered_subjects(set(chosen))
    else:
        subjects = MockWAECAnalytics._ordered_subjects(set(existing) | set(WAEC_DEFAULT_SUBJECTS))

    if request.method == 'POST' and request.form.get('action') == 'save':
        cols = [c for c in request.form.getlist('col') if c in WAEC_SUBJECTS] or subjects
        # One bulk fetch of this exam's existing results instead of a lookup
        # query per (student, subject) cell — a full-cohort grid save can be
        # 100+ students x several subjects.
        existing_map = {(r.student_id, r.subject): r for r in
                        MockWAECResult.query.filter_by(mock_exam_id=exam_id).all()}
        touched, saved = set(), 0
        for s in students:
            for subj in cols:
                key = f'{s.id}_{_slug(subj)}'
                if request.form.get(f'absent_{key}') == 'on':
                    # Absence wins over any score left in the box -- a student
                    # can't be both absent and scored for the same paper.
                    row = _upsert_result(s.id, exam_id, subj, None, None, existing=existing_map)
                    row.is_absent = True
                    touched.add(s.id)
                    saved += 1
                    continue
                raw = (request.form.get(f'score_{key}') or '').strip()
                if raw == '':
                    continue                       # blank = leave untouched
                try:
                    score = max(0, min(100, int(round(float(raw)))))
                except (TypeError, ValueError):
                    continue
                row = _upsert_result(s.id, exam_id, subj, score, None, existing=existing_map)
                row.is_absent = False
                touched.add(s.id)
                saved += 1
        db.session.commit()
        for sid in touched:
            recompute_student_safe(sid)
        if saved:
            from utils import automations
            if automations.is_enabled('mock_results_entered'):
                try:
                    from utils.notify import notify_branch_admins
                    notify_branch_admins(
                        'Mock exam results entered',
                        body=f'{exam.display_name} — {saved} score(s) for {len(touched)} student(s)',
                        url=url_for('mock_waec.grid_entry', exam_id=exam_id),
                        branch_id=exam.branch_id, category='success')
                except Exception:
                    pass
        flash(f'Saved {saved} score(s) for {len(touched)} student(s).', 'success')
        return redirect(url_for('mock_waec.grid_entry', exam_id=exam_id, col=cols))

    # Prefill from existing results.
    existing_results = MockWAECResult.query.filter_by(mock_exam_id=exam_id).all()
    score_map = {(r.student_id, r.subject): r.score for r in existing_results}
    absent_map = {(r.student_id, r.subject): r.is_absent for r in existing_results}
    if _wants_json():
        cells = {}
        for (sid, subj), sc in score_map.items():
            cells.setdefault(str(sid), {})[subj] = {'score': sc, 'absent': bool(absent_map.get((sid, subj)))}
        return _render({'page': 'grid_entry', 'exam': {'id': exam.id, 'display_name': exam.display_name},
                        'students': [{'id': s.id, 'name': s.full_name, 'student_id': s.student_id or '',
                                      'stream': s.stream or ''} for s in students],
                        'subjects': [{'name': x, 'slug': _slug(x)} for x in subjects],
                        'all_subjects': list(WAEC_SUBJECTS), 'cells': cells,
                        'submit_url': url_for('mock_waec.grid_entry', exam_id=exam.id)})
    return render_template('mock_waec/grid_entry.html',
        exam=exam, students=students, subjects=subjects, all_subjects=WAEC_SUBJECTS,
        score_map=score_map, absent_map=absent_map, slug=_slug)


def _slug(subject):
    """Form-field-safe key for a subject name."""
    return re.sub(r'[^a-z0-9]+', '-', (subject or '').lower()).strip('-')


# =============================================================================
# RESULT ENTRY — single student
# =============================================================================

@mock_waec_bp.route('/exam/<int:exam_id>/results/add', methods=['GET', 'POST'])
@login_required
@csrf_protect
def add_result(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    # Don't offer students who already have a result entered for this mock.
    entered = {sid for (sid,) in db.session.query(MockWAECResult.student_id)
               .filter_by(mock_exam_id=exam_id).distinct()}
    students = [s for s in get_sss3_students() if s.id not in entered]

    if request.method == 'POST':
        student_id = request.form.get('student_id', type=int)
        if not student_id:
            flash('Please select a student.', 'error')
            return redirect(url_for('mock_waec.add_result', exam_id=exam_id))
        from utils.access_control import assert_exam_student
        assert_exam_student(student_id)          # own-arm only for SSS3 teachers
        subjects = request.form.getlist('subject[]')
        scores = request.form.getlist('score[]')
        grades = request.form.getlist('grade[]')
        absent = {(a or '').strip() for a in request.form.getlist('absent[]')}
        saved = 0
        for i, subject in enumerate(subjects):
            subject = (subject or '').strip()
            if subject and subject in absent:
                # Absent wins over any score left in the box, as on the grid.
                _upsert_result(student_id, exam_id, subject, None, None).is_absent = True
                saved += 1
                continue
            raw = scores[i] if i < len(scores) else ''
            if not subject or raw in (None, ''):
                continue
            try:
                score = max(0, min(100, int(raw)))
            except (TypeError, ValueError):
                continue
            # Honour an edited grade only if it's a valid WAEC grade; else derive.
            supplied = (grades[i].strip().upper() if i < len(grades) else '')
            grade = supplied if supplied in WAEC_GRADES else None
            _upsert_result(student_id, exam_id, subject, score, grade).is_absent = False
            saved += 1
        if not saved:
            flash('Enter at least one score (or mark a subject absent) before saving.', 'warning')
            return redirect(url_for('mock_waec.add_result', exam_id=exam_id, student=student_id))
        db.session.commit()
        recompute_student_safe(student_id)
        name = next((st.full_name for st in students if st.id == student_id), 'the student')
        flash(f'{saved} subject result{"s" if saved != 1 else ""} saved for {name}.', 'success')
        # "Save & next": straight on to the next student still without results.
        if request.form.get('next') == '1':
            rest = [st for st in students if st.id != student_id]
            if rest:
                return redirect(url_for('mock_waec.add_result', exam_id=exam_id, student=rest[0].id))
            flash('Every SSS3 student now has results for this mock.', 'success')
        # SSS3 arm teachers can't open the cohort exam view — send them to the
        # student's own progress page instead.
        from utils.access_control import has_sss3_exam_access
        if has_sss3_exam_access():
            return redirect(url_for('mock_waec.student_progress', student_id=student_id))
        return redirect(url_for('mock_waec.view_exam', exam_id=exam_id))

    from utils.exam_subject_config import get_config, stream_waec_map
    _wcfg = get_config()['waec']
    all_sss3 = get_sss3_students()
    done = [{'id': st.id, 'name': st.full_name, 'sid': st.student_id or '',
             'edit_url': url_for('mock_waec.edit_student_results', exam_id=exam_id, student_id=st.id)}
            for st in all_sss3 if st.id in entered]
    pick = request.args.get('student', type=int)
    if _wants_json():
        return _render({'page': 'add_result', 'exam': {'id': exam.id, 'display_name': exam.display_name},
                        'students': [{'id': st.id, 'name': st.full_name, 'student_id': st.student_id or '',
                                      'stream': st.stream or ''} for st in students],
                        'subjects': list(_wcfg['catalog'] or WAEC_SUBJECTS), 'grades': list(WAEC_GRADES),
                        'default_subjects': list(_wcfg['general'] or WAEC_DEFAULT_SUBJECTS),
                        'stream_defaults': stream_waec_map(),
                        'subject_map': {str(k): v for k, v in student_subject_map(students).items()},
                        'done': done, 'preselect': pick if any(st.id == pick for st in students) else None,
                        'submit_url': url_for('mock_waec.add_result', exam_id=exam.id)})
    return render_template('mock_waec/add_result.html',
        exam=exam, students=students, subjects=_wcfg['catalog'] or WAEC_SUBJECTS, grades=WAEC_GRADES,
        default_subjects=_wcfg['general'] or WAEC_DEFAULT_SUBJECTS, stream_defaults=stream_waec_map(),
        subject_map=student_subject_map(students), done=done,
        preselect=pick if any(st.id == pick for st in students) else None,
        student_rows=[{'id': st.id, 'name': st.full_name, 'sid': st.student_id or '', 'stream': st.stream or ''}
                      for st in students])


# =============================================================================
# RESULT ENTRY — paste & preview bulk importer
# =============================================================================

def _name_tokens(text):
    """Normalised alphabetic tokens of a name (uppercase, punctuation dropped)."""
    return [t for t in re.sub(r'[^A-Za-z ]+', ' ', (text or '').upper()).split() if t]


def _build_student_index():
    """Index the SSS3 cohort for flexible matching: by admission number, by exact
    normalised full name, and by (surname, first-name) token sets so a pasted name
    can match even when middle names are missing, shortened, or reordered."""
    by_admission, by_fullname, token_rows = {}, {}, []
    for s in get_sss3_students():
        if s.student_id:
            by_admission[s.student_id.strip().upper()] = s
        full = _name_tokens(s.full_name)
        by_fullname.setdefault(' '.join(full), s)
        # Required anchors: surname + first name (middle names are optional).
        anchors = set(_name_tokens(s.surname)) | set(_name_tokens(s.first_name))
        token_rows.append((s, anchors, set(full)))
    return by_admission, by_fullname, token_rows


def _token_covered(needle, haystack):
    """True if *needle* matches any token in *haystack* exactly or as a >=3-char
    prefix (so 'Tobi' matches 'Tobiloba' and vice-versa)."""
    for tok in haystack:
        if tok == needle or (len(needle) >= 3 and len(tok) >= 3
                             and (tok.startswith(needle) or needle.startswith(tok))):
            return True
    return False


def _resolve_student(index, ident):
    """Resolve a pasted identifier to a student. Returns ``(student, message)``;
    *student* is ``None`` when there is no confident single match."""
    by_admission, by_fullname, token_rows = index
    key = ident.strip().upper()
    if key in by_admission:                       # admission number is exact & unambiguous
        return by_admission[key], ''

    toks = _name_tokens(ident)
    norm = ' '.join(toks)
    if norm in by_fullname:
        return by_fullname[norm], ''
    if not toks:
        return None, f'No SSS3 student matches "{ident}"'

    # Anchor match: every required (surname + first name) token of a candidate is
    # present in the pasted name; pasted middle names are ignored.
    in_set = set(toks)
    candidates = [s for s, anchors, _full in token_rows
                  if anchors and all(_token_covered(a, in_set) for a in anchors)]
    if len(candidates) == 1:
        return candidates[0], 'Matched by name (middle name ignored)' if norm != ' '.join(
            _name_tokens(candidates[0].full_name)) else ''
    if len(candidates) > 1:
        names = ', '.join(c.full_name for c in candidates[:3])
        return None, f'"{ident}" matches {len(candidates)} students ({names}…) — use admission no'
    return None, f'No SSS3 student matches "{ident}"'


def _parse_paste(text):
    """Parse pasted CSV lines into preview rows.

    Each line: ``student, subject, score[, grade]`` where *student* is an
    admission number or name (middle names optional), and *subject* may be an
    abbreviation (Eng, Maths, CRS…). Grade is optional (auto-derived from score).
    Returns ``(rows, ok_count)`` — every row carries a status so the preview can
    show exactly what will (and won't) be imported.
    """
    index = _build_student_index()
    rows, ok = [], 0
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(',')]
        row = {'lineno': lineno, 'raw': line, 'status': 'error', 'message': '',
               'student': None, 'student_id': None, 'student_name': parts[0] if parts else '',
               'subject': '', 'score': None, 'grade': None}
        if len(parts) < 3:
            row['message'] = 'Need at least: student, subject, score'
            rows.append(row)
            continue

        ident, subject_raw, score_raw = parts[0], parts[1], parts[2]
        grade_raw = parts[3] if len(parts) >= 4 else ''

        # Resolve student (admission no, exact name, or anchor/middle-name match).
        student, msg = _resolve_student(index, ident)
        if not student:
            row['message'] = msg
            rows.append(row)
            continue
        row['student'] = student
        row['student_id'] = student.id
        row['student_name'] = student.full_name
        if msg:
            row['message'] = msg

        # Canonicalise subject (handles abbreviations); keep raw if unrecognised.
        canon = canonical_subject(subject_raw)
        row['subject'] = canon or subject_raw.strip().title()
        if not canon:
            row['message'] = f'Unrecognised subject "{subject_raw}" (will still be saved)'

        # Score.
        try:
            score = int(round(float(score_raw)))
        except (TypeError, ValueError):
            row['message'] = f'Invalid score "{score_raw}"'
            rows.append(row)
            continue
        if not 0 <= score <= 100:
            row['message'] = f'Score {score} out of range (0-100)'
            rows.append(row)
            continue
        row['score'] = score

        # Grade: honour a valid supplied grade, else derive.
        grade = grade_raw.upper() if grade_raw else ''
        row['grade'] = grade if grade in WAEC_GRADES else waec_grade_from_score(score)

        row['status'] = 'warning' if row['message'] else 'ok'
        ok += 1
        rows.append(row)
    return rows, ok


@mock_waec_bp.route('/exam/<int:exam_id>/results/paste', methods=['GET', 'POST'])
@login_required
@csrf_protect
def paste_entry(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    text = request.form.get('data', '')
    action = request.form.get('action')

    if request.method == 'POST' and action == 'confirm':
        rows, _ = _parse_paste(text)          # re-parse: never trust a serialized blob
        # Same bulk-fetch-then-lookup as grid entry: a pasted import can be
        # hundreds of rows.
        existing_map = {(r.student_id, r.subject): r for r in
                        MockWAECResult.query.filter_by(mock_exam_id=exam_id).all()}
        touched, saved = set(), 0
        for row in rows:
            if row['status'] in ('ok', 'warning') and row['student_id']:
                _upsert_result(row['student_id'], exam_id, row['subject'],
                               row['score'], row['grade'], existing=existing_map)
                touched.add(row['student_id'])
                saved += 1
        db.session.commit()
        for sid in touched:
            recompute_student_safe(sid)
        flash(f'Imported {saved} result(s) for {len(touched)} student(s).', 'success')
        return redirect(url_for('mock_waec.view_exam', exam_id=exam_id))

    preview = None
    if request.method == 'POST' and action == 'preview':
        rows, ok = _parse_paste(text)
        preview = {'rows': rows, 'ok': ok, 'errors': sum(1 for r in rows if r['status'] == 'error')}

    if _wants_json():
        if preview:   # rows carry the Student model; the app only needs its name
            preview = {**preview, 'rows': [{**r, 'student': r['student'].full_name if r.get('student') else None}
                                           for r in preview['rows']]}
        return _render({'page': 'paste_entry', 'exam': {'id': exam.id, 'display_name': exam.display_name},
                        'text': text, 'preview': preview,
                        'submit_url': url_for('mock_waec.paste_entry', exam_id=exam.id)})
    return render_template('mock_waec/paste_entry.html', exam=exam, text=text, preview=preview)


def _upsert_result(student_id, exam_id, subject, score, grade=None, existing=None):
    """Insert or update one subject result (no commit).

    ``existing`` is an optional {(student_id, subject): row} map — pass one
    (pre-fetched with a single bulk query) when saving many rows in a loop
    (grid entry, paste import) to skip the per-call lookup query; omit it for
    a one-off single-student save."""
    key = (student_id, subject)
    if existing is not None:
        row = existing.get(key)
    else:
        row = MockWAECResult.query.filter_by(
            student_id=student_id, mock_exam_id=exam_id, subject=subject).first()
    if row is None:
        row = MockWAECResult(student_id=student_id, mock_exam_id=exam_id, subject=subject)
        db.session.add(row)
        if existing is not None:
            existing[key] = row
    row.apply_score(score, grade)
    return row


@mock_waec_bp.route('/result/<int:result_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_result(result_id):
    result = db.get_or_404(MockWAECResult, result_id)
    exam = db.session.get(MockWAECExam, result.mock_exam_id)
    require_branch_access(exam.branch_id)
    exam_id, student_id = result.mock_exam_id, result.student_id
    db.session.delete(result)
    db.session.commit()
    recompute_student_safe(student_id)
    flash('Result deleted.', 'success')
    return redirect(url_for('mock_waec.view_exam', exam_id=exam_id))


# =============================================================================
# PER-STUDENT CRUD — edit / add / delete a single student's subject results
# =============================================================================

@mock_waec_bp.route('/exam/<int:exam_id>/student/<int:student_id>/edit',
                    methods=['GET', 'POST'])
@login_required
@csrf_protect
def edit_student_results(exam_id, student_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    student = db.get_or_404(Student, student_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)          # own-arm only for SSS3 teachers

    def _clean_score(raw):
        return max(0, min(100, int(round(float(raw)))))

    if request.method == 'POST':
        if request.form.get('delete_id'):                       # delete one subject
            rid = request.form.get('delete_id', type=int)
            row = MockWAECResult.query.filter_by(
                id=rid, mock_exam_id=exam_id, student_id=student_id).first()
            if row:
                subj = row.subject
                db.session.delete(row)
                db.session.commit()
                recompute_student_safe(student_id)
                flash(f'{subj} removed.', 'success')
        elif request.form.get('add'):                           # add a subject
            subject = (request.form.get('subject') or '').strip()
            raw = (request.form.get('score') or '').strip()
            grade_in = (request.form.get('grade') or '').strip().upper()
            if subject and request.form.get('absent') == 'on':
                _upsert_result(student_id, exam_id, subject, None, None).is_absent = True
                db.session.commit()
                recompute_student_safe(student_id)
                flash(f'{subject} marked absent.', 'success')
            elif not subject or raw == '':
                flash('Pick a subject and enter a score, or tick Absent.', 'error')
            else:
                try:
                    grade = grade_in if grade_in in WAEC_GRADES else None
                    _upsert_result(student_id, exam_id, subject, _clean_score(raw), grade).is_absent = False
                    db.session.commit()
                    recompute_student_safe(student_id)
                    flash(f'{subject} saved.', 'success')
                except (TypeError, ValueError):
                    flash('Invalid score — use a number 0–100.', 'error')
        else:                                                    # save all edits
            changed = 0
            for row in MockWAECResult.query.filter_by(
                    mock_exam_id=exam_id, student_id=student_id).all():
                if request.form.get(f'absent_{row.id}') == 'on':
                    if not row.is_absent:
                        row.apply_score(None, None)
                        row.grade = None
                        row.is_absent = True
                        changed += 1
                    continue
                raw = (request.form.get(f'score_{row.id}') or '').strip()
                if raw == '':
                    continue                     # still absent / unchanged until a score is entered
                try:
                    score = _clean_score(raw)
                except (TypeError, ValueError):
                    continue
                grade_in = (request.form.get(f'grade_{row.id}') or '').strip().upper()
                row.apply_score(score, grade_in if grade_in in WAEC_GRADES else None)
                row.is_absent = False
                changed += 1
            db.session.commit()
            recompute_student_safe(student_id)
            flash(f'Updated {changed} subject(s).', 'success')
        return redirect(url_for('mock_waec.edit_student_results',
                                exam_id=exam_id, student_id=student_id))

    results = (MockWAECResult.query
               .filter_by(mock_exam_id=exam_id, student_id=student_id)
               .order_by(MockWAECResult.subject).all())
    have = {r.subject for r in results}
    available = [s for s in WAEC_SUBJECTS if s not in have]
    summary = MockWAECAnalytics._summarise(results) if results else None
    if _wants_json():
        return _render({'page': 'edit_student', 'exam': {'id': exam.id, 'display_name': exam.display_name},
                        'student': {'id': student.id, 'name': student.full_name, 'student_id': student.student_id or ''},
                        'results': [{'id': r.id, 'subject': r.subject, 'score': r.score, 'grade': r.grade,
                                     'is_absent': bool(r.is_absent)} for r in results],
                        'available': available, 'grades': list(WAEC_GRADES), 'summary': summary,
                        'submit_url': url_for('mock_waec.edit_student_results', exam_id=exam.id, student_id=student.id)})
    return render_template('mock_waec/edit_student.html', exam=exam, student=student,
        results=results, available=available, grades=WAEC_GRADES, summary=summary)


# =============================================================================
# PRINTABLE RESULT SLIPS — one student, or every student
# =============================================================================

def _school_profile():
    """School identity for printed results (incl. logo), from Settings → School."""
    from utils.school import school_profile
    return school_profile()


def _slips_for(exam_id, student_id=None):
    """List of {student, summary} slips — one student or the whole exam (A–Z)."""
    if student_id is not None:
        student = db.get_or_404(Student, student_id)
        return _with_class([{'student': student,
                             'summary': MockWAECAnalytics.get_student_exam_summary(student_id, exam_id)}])
    by_student = {}
    result_rows = (MockWAECResult.query.filter_by(mock_exam_id=exam_id)
                   .join(Student).options(contains_eager(MockWAECResult.student)).all())
    for r in result_rows:
        by_student.setdefault(r.student_id, {'student': r.student, 'results': []})
        by_student[r.student_id]['results'].append(r)
    slips = []
    for info in by_student.values():
        summary = MockWAECAnalytics._summarise(info['results'])
        summary['results'] = sorted(info['results'], key=lambda x: x.subject)
        slips.append({'student': info['student'], 'summary': summary})
    slips.sort(key=lambda s: (s['student'].surname or '', s['student'].first_name or ''))
    return _with_class(slips)


def _with_class(slips):
    """Add a 'klass' label ("SSS3 Gold") to each slip, best-effort."""
    try:
        from utils.helpers import get_sss3_class
        cls = get_sss3_class()
        arms = _arm_by_student([s['student'] for s in slips])
        for s in slips:
            st = s['student']
            s['klass'] = ' '.join(p for p in ((cls.name if cls else ''), arms.get(st.id, '')) if p)
    except Exception:
        pass
    return slips


# Optional blocks for the printed PDFs — each included unless ?<flag>=0.
_PDF_FLAGS = ('title', 'address', 'contact', 'motto', 'summary', 'signatures', 'grades',
             'sig_principal', 'sig_hod_sci', 'sig_hod_arts', 'credits', 'total', 'average',
             'exam_date', 'arm_col', 'position', 'subjects_sat', 'remark',
             'watermark_name', 'watermark_logo', 'branch_name',
             'page_numbers', 'printed_on',
             'logo', 'score', 'grade', 'ribbon_exam', 'ribbon_statement',
             # Mock-readiness extras (broadsheet)
             'change', 'readiness', 'borderline', 'absent_row', 'grade_counts', 'teacher_row',
             # Broadsheet summary rows, each switchable
             'row_offered', 'row_sat', 'row_passed', 'row_failed', 'row_total', 'row_avg', 'row_avg_grade',
             # Modern result-slip theme (utils.mock_slip_modern.MODERN_OPTIONS)
             'm_stripe', 'm_label', 'm_exam', 'm_session', 'm_date', 'm_class', 'm_gender',
             'm_subjects', 'm_credits', 'm_average', 'm_change', 'm_sn', 'm_core', 'm_stamp', 'm_footer',
             'm_stream', 'm_distinctions', 'm_five', 'm_missing',
             # Profile result-slip theme (utils.mock_slip_profile.PROFILE_OPTIONS)
             'p_pill', 'p_session', 'p_photo', 'p_exam', 'p_class', 'p_stream', 'p_gender', 'p_ring',
             'p_subjects', 'p_credits', 'p_distinctions', 'p_avgtile', 'p_change', 'p_five',
             'p_missing', 'p_core', 'p_stamp', 'p_footer',
             # Transcript result-slip theme (utils.mock_slip_transcript.TRANSCRIPT_OPTIONS)
             't_label', 't_exam', 't_date', 't_progress', 't_class', 't_stream', 't_gender', 't_first',
             't_change', 't_core', 't_subjects', 't_credits', 't_distinctions', 't_average', 't_five',
             't_missing', 't_stamp', 't_footer',
             # Whole-class slips: linked contents page first
             'toc')


# Off unless asked for (?flag=1) — the Mock-readiness extras on the broadsheet.
_PDF_FLAGS_OFF = ('change', 'readiness', 'borderline', 'absent_row', 'grade_counts', 'teacher_row', 'toc')


def _pdf_opts():
    from utils.name_display import name_opts
    out = {f: request.args.get(f, '0' if f in _PDF_FLAGS_OFF else '1') not in ('0', '')
           for f in _PDF_FLAGS}
    out['name_fmt'] = name_opts(request.args)   # chosen name parts (None = default)
    return out


_PAPER_SIZES_OK = ('A4', 'A3', 'A2', 'A1', 'A0')


def _branch_name(branch_id):
    """The branch's display name, or None — best-effort, mirrors
    ``_arm_by_student``'s "never raise on a missing/unscoped lookup" shape."""
    if not branch_id:
        return None
    try:
        from models import Branch
        b = db.session.get(Branch, branch_id)
        return b.name if b else None
    except Exception:
        return None


def _slip_theme():
    """Result-slip look: 'classic' (default), 'modern', 'profile' or 'transcript'."""
    t = request.args.get('theme')
    return t if t in ('modern', 'profile', 'transcript') else 'classic'


def _signers():
    """Which signature line(s) the result slip should carry."""
    v = request.args.get('signers', 'both')
    return v if v in ('both', 'principal', 'teacher', 'none') else 'both'


# Detail checkboxes shown on each preview page (param, label) — all on by default.
_OPTS_BROADSHEET = [('title', '“COMPETENCE RESULT” heading'), ('address', 'School address'),
                    ('contact', 'Phone / email'), ('motto', 'School motto'), ('exam_date', 'Exam date'),
                    ('branch_name', 'Branch name (header + watermark)'),
                    ('summary', 'Subject summary rows'), ('grades', 'Grade key'),
                    ('arm_col', 'Class arm column'), ('credits', 'Credits column'),
                    ('total', 'Total score column'), ('average', 'Average column'), ('position', 'Position column'),
                    ('subjects_sat', 'Subjects sat column'), ('remark', 'Remark column'),
                    ('change', 'Change since last mock column', False),
                    ('readiness', 'Readiness status column', False),
                    ('borderline', 'Shade borderline scores (45–49)', False),
                    ('teacher_row', 'Subject teacher row', False),
                    ('row_offered', 'No. offered row'), ('row_sat', 'No. sat row'),
                    ('absent_row', 'No. absent row', False),
                    ('row_passed', 'No. passed row'), ('row_failed', 'No. failed row'),
                    ('row_total', 'Total score row'), ('row_avg', 'Average score % row'),
                    ('row_avg_grade', 'Average grade row'),
                    ('grade_counts', 'Number at each grade (A1–F9) rows', False),
                    ('sig_principal', 'Principal signature'), ('sig_hod_sci', 'HOD (Sciences) signature'),
                    ('sig_hod_arts', 'HOD (Arts/Humanities) signature'),
                    ('watermark_name', 'Watermark — school name'),
                    ('watermark_logo', 'Watermark — school logo'),
                    ('page_numbers', 'Page numbers'), ('printed_on', 'Printed-on footer')]
_OPTS_BLANK = [('title', '“COMPETENCE RESULT” heading'), ('address', 'School address'),
               ('contact', 'Phone / email'), ('motto', 'School motto'), ('exam_date', 'Exam date'),
               ('branch_name', 'Branch name (header + watermark)'),
               ('summary', 'Blank summary rows'), ('grades', 'Grade key'),
               ('arm_col', 'Class arm column'),
               ('sig_principal', 'Principal signature'), ('sig_hod_sci', 'HOD (Sciences) signature'),
               ('sig_hod_arts', 'HOD (Arts/Humanities) signature'),
               ('watermark_name', 'Watermark — school name'),
               ('watermark_logo', 'Watermark — school logo'),
               ('page_numbers', 'Page numbers'), ('printed_on', 'Printed-on footer')]
_OPTS_SLIP = [('title', '“COMPETENCE RESULT” heading'), ('logo', 'School logo'),
              ('address', 'School address'), ('contact', 'Phone / email'), ('motto', 'School motto'),
              ('ribbon_exam', 'Banner — exam name'), ('ribbon_statement', 'Banner — “Statement of Result”'),
              ('score', 'Score column'), ('grade', 'Grade column'), ('remark', 'Remark column'),
              ('summary', 'Summary box')]


def _slip_options():
    """Export-screen switches for both slip themes: (param, label, on, theme)."""
    from utils.mock_slip_modern import MODERN_OPTIONS
    from utils.mock_slip_profile import PROFILE_OPTIONS
    from utils.mock_slip_transcript import TRANSCRIPT_OPTIONS
    return ([(p, l, True, 'classic') for p, l in _OPTS_SLIP]
            + [(p, l, True, 'modern') for p, l in MODERN_OPTIONS]
            + [(p, l, True, 'profile') for p, l in PROFILE_OPTIONS]
            + [(p, l, True, 'transcript') for p, l in TRANSCRIPT_OPTIONS])


@mock_waec_bp.route('/exam/<int:exam_id>/student/<int:student_id>/slip')
@login_required
def result_slip(exam_id, student_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)          # own-arm only for SSS3 teachers
    student = db.get_or_404(Student, student_id)
    return render_template('mock_waec/pdf_preview.html', exam=exam, show_cols=False,
        show_signers=True, show_theme=True, title=f'Result — {student.full_name}', options=_slip_options(),
        pdf_url=url_for('mock_waec.result_slip_pdf', exam_id=exam_id, student_id=student_id),
        back_url=url_for('mock_waec.view_exam', exam_id=exam_id))


@mock_waec_bp.route('/exam/<int:exam_id>/slips')
@login_required
def result_slips_all(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    return render_template('mock_waec/pdf_preview.html', exam=exam, show_cols=False,
        show_signers=True, show_theme=True, title='Results (PDF)',
        options=[('toc', 'Contents page (names link to their page)', False)] + _slip_options(),
        pdf_url=url_for('mock_waec.result_slips_pdf_view', exam_id=exam_id),
        back_url=url_for('mock_waec.view_exam', exam_id=exam_id))


@mock_waec_bp.route('/exam/<int:exam_id>/student/<int:student_id>/slip.pdf')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def result_slip_pdf(exam_id, student_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)          # own-arm only for SSS3 teachers
    from utils.mock_waec_pdf import result_slips_pdf
    bw = request.args.get('bw') in ('1', 'true', 'yes')
    buf = result_slips_pdf(_slips_for(exam_id, student_id), exam,
                           _school_profile(), opts=_pdf_opts(), signers=_signers(), bw=bw,
                           theme=_slip_theme())
    student = db.session.get(Student, student_id)
    name = f"result_{(student.full_name if student else student_id)}.pdf".replace(' ', '_')
    return send_file(buf, mimetype='application/pdf',
                     as_attachment=request.args.get('download') == '1', download_name=name)


@mock_waec_bp.route('/exam/<int:exam_id>/slips.pdf')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def result_slips_pdf_view(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.mock_waec_pdf import result_slips_pdf
    bw = request.args.get('bw') in ('1', 'true', 'yes')
    buf = result_slips_pdf(_slips_for(exam_id), exam, _school_profile(),
                           opts=_pdf_opts(), signers=_signers(), bw=bw, theme=_slip_theme())
    name = f"results_{exam.exam_number}_{exam.session.name.replace('/', '-')}.pdf"
    return send_file(buf, mimetype='application/pdf',
                     as_attachment=request.args.get('download') == '1', download_name=name)


# =============================================================================
# STUDENT PROGRESSION
# =============================================================================

@mock_waec_bp.route('/student/<int:student_id>')
@login_required
def student_progress(student_id):
    student = db.get_or_404(Student, student_id)
    require_branch_access(student.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)          # own-arm only for SSS3 teachers
    progress = MockWAECAnalytics.get_student_progress(student_id)
    prediction = MockWAECAnalytics._predict_from_progress(progress)
    outlook = MockWAECAnalytics.subject_outlook(student_id)
    return render_template('mock_waec/student_progress.html',
        student=student, progress=progress, prediction=prediction,
        **_student_progress_view(student, progress, outlook))


def _student_progress_view(student, progress, outlook):
    """The extra pieces the student progress page shows: a subject × mock
    grid with the latest change and the projected WAEC grade, the latest
    sitting's focus list (missing core, borderline 45–49, fails), the chart
    series and the class label."""
    from models.mock_waec import CORE_SUBJECTS, PASS_GRADES
    sittings = (progress or {}).get('progress') or []
    if not sittings:
        return {'matrix': [], 'sittings': [], 'focus': {}, 'chart': None, 'klass': ''}
    exam_ids = [p['exam_id'] for p in sittings]
    rows = MockWAECResult.query.filter(MockWAECResult.student_id == student.id,
                                       MockWAECResult.mock_exam_id.in_(exam_ids)).all()
    cell = {(r.mock_exam_id, r.subject): r for r in rows}
    subjects = sorted({r.subject for r in rows},
                      key=lambda s: (0 if s in CORE_SUBJECTS else 1,
                                     CORE_SUBJECTS.index(s) if s in CORE_SUBJECTS else 0, s))
    proj = {p['subject']: p for p in ((outlook or {}).get('subject_predictions') or [])}
    matrix = []
    for subj in subjects:
        cells, scores = [], []
        for eid in exam_ids:
            r = cell.get((eid, subj))
            if r is None:
                cells.append(None)
                continue
            ab = bool(getattr(r, 'is_absent', False))
            cells.append({'score': None if ab else r.score, 'grade': None if ab else r.grade, 'absent': ab})
            if not ab and r.score is not None:
                scores.append(r.score)
        last, prev = cells[-1], (cells[-2] if len(cells) > 1 else None)
        change = None
        if last and prev and last['score'] is not None and prev['score'] is not None:
            change = round(last['score'] - prev['score'], 1)
            change = int(change) if change == int(change) else change
        pr = proj.get(subj)
        matrix.append({'subject': subj, 'core': subj in CORE_SUBJECTS, 'cells': cells, 'change': change,
                       'projected': pr['predicted_grade'] if pr else None,
                       'projected_score': pr['predicted_score'] if pr else None})
    latest_id = exam_ids[-1]
    latest = [r for r in rows if r.mock_exam_id == latest_id]
    credited = {r.subject for r in latest if r.grade in PASS_GRADES and not getattr(r, 'is_absent', False)}
    focus = {
        'missing_core': [s for s in CORE_SUBJECTS if s not in credited],
        'borderline': sorted((r.subject, r.score) for r in latest
                             if not getattr(r, 'is_absent', False) and r.score is not None and 45 <= r.score < 50),
        'failing': sorted(r.subject for r in latest if not getattr(r, 'is_absent', False) and r.grade in ('E8', 'F9')),
        'absent': sorted(r.subject for r in latest if getattr(r, 'is_absent', False)),
    }
    out_sittings = []
    for i, p in enumerate(sittings):
        prev = sittings[i - 1] if i else None
        out_sittings.append({**p,
            'd_credits': (p['credits'] - prev['credits']) if prev else None,
            'd_average': (round(p['average_score'] - prev['average_score'], 1)
                          if prev and p['average_score'] is not None and prev['average_score'] is not None else None),
            'slip_url': url_for('mock_waec.result_slip', exam_id=p['exam_id'], student_id=student.id),
            'edit_url': url_for('mock_waec.edit_student_results', exam_id=p['exam_id'], student_id=student.id),
            'exam_url': url_for('mock_waec.view_exam', exam_id=p['exam_id'])})
    multi = len({q['session_name'] for q in sittings}) > 1
    labels = [('M%s' % p['exam_number']) + (' · ' + p['session_name'][-4:] if multi and p['session_name'] else '')
              for p in sittings]
    chart = {'labels': labels,
             'credits': [p['credits'] for p in sittings],
             'average': [p['average_score'] for p in sittings]}
    klass = (_with_class([{'student': student, 'summary': None}])[0].get('klass') or '')
    return {'matrix': matrix, 'sittings': out_sittings, 'focus': focus, 'chart': chart, 'klass': klass,
            'exam_heads': [{'label': lbl, 'title': p['exam'] + (' · ' + p['session_name'] if p['session_name'] else '')}
                           for lbl, p in zip(labels, sittings)]}


# =============================================================================
# EXPORT
# =============================================================================

def _branded_export(exam, fmt):
    """The mock's results as the WAEC-style branded document (Students List or
    Subject Analysis) in PDF, image or Word — same design as the WAEC export."""
    from collections import defaultdict
    from utils import exam_results_doc as ERD
    etype = 'subjects' if request.args.get('type') == 'subjects' else 'students'
    spec = ERD.WAEC_COLS[etype]
    cols = ERD.picked(request.args.get('cols'), spec)
    results = (MockWAECResult.query.filter_by(mock_exam_id=exam.id)
               .join(Student).options(contains_eager(MockWAECResult.student)).all())
    results = [r for r in results if not r.is_absent and r.grade]
    session = exam.session.name if exam.session else ''
    ctx = ERD.export_ctx('MOCK WAEC RESULTS', ('%s %s' % (exam.display_name, session)).strip())
    if etype == 'subjects':
        by, scores = defaultdict(list), defaultdict(list)
        for r in results:
            by[r.subject].append(r.grade)
            if r.score is not None:
                scores[r.subject].append(r.score)
        prev = (MockWAECExam.query.filter(MockWAECExam.id != exam.id, MockWAECExam.branch_id == exam.branch_id,
                                          MockWAECExam.exam_date < exam.exam_date)
                .order_by(MockWAECExam.exam_date.desc()).first()) if exam.exam_date else None
        prev_rates = {}
        if prev:
            pg = defaultdict(list)
            for r in MockWAECResult.query.filter_by(mock_exam_id=prev.id).all():
                if not r.is_absent and r.grade:
                    pg[r.subject].append(r.grade)
            prev_rates = {k: round(sum(1 for g in v if ERD.WAEC_SCALE.kind(g) in ('d', 'c')) / len(v) * 100, 1)
                          for k, v in pg.items() if v}
        ctx['candidates'] = len({r.student_id for r in results})
        doc = ERD.subjects_doc(ctx, by, cols, ERD.WAEC_SCALE, prev_rates,
                               ('Mock %d' % prev.exam_number) if prev else None,
                               mean_pct={k: round(sum(v) / len(v), 1) for k, v in scores.items() if v})
    else:
        legacy = {'a1': 'g:A1', 'b2': 'g:B2', 'b3': 'g:B3'}
        cols = {legacy.get(c, c) for c in cols}
        per = defaultdict(list)
        for r in results:
            per[r.student].append(r)
        cands = []
        for st, rs in per.items():
            sc = [r.score for r in rs if r.score is not None]
            cands.append({'name': st.full_name, 'student_id': st.student_id, 'gender': st.gender or '',
                          'results': [(r.subject, r.grade) for r in rs],
                          'avg_pct': round(sum(sc) / len(sc), 1) if sc else None})
        doc = ERD.students_doc(ctx, cands, cols, ERD.WAEC_SCALE)
    stem = 'mock_waec_%s_%s' % (exam.exam_number, 'subject_analysis' if etype == 'subjects' else 'results')
    return ERD.file_response(doc, fmt, stem)


@mock_waec_bp.route('/exam/<int:exam_id>/export')
@login_required
def export_results(exam_id):
    exam = db.get_or_404(MockWAECExam, exam_id)
    require_branch_access(exam.branch_id)
    fmt = request.args.get('format', 'excel')
    if fmt in ('pdf', 'image', 'word'):
        return _branded_export(exam, fmt)
    wb = Workbook()
    ws = wb.active
    ws.title = 'Mock WAEC'
    ws.append(['Student', 'Subject', 'Score', 'Grade'])
    results = (MockWAECResult.query.filter_by(mock_exam_id=exam_id)
               .join(Student).options(contains_eager(MockWAECResult.student))
               .order_by(Student.surname, MockWAECResult.subject).all())
    for r in results:
        ws.append([formula_guard(r.student.full_name), r.subject, r.score, r.grade])
    return xlsx_response(wb, f'mock_waec_{exam.exam_number}_{exam.session.name.replace("/", "-")}.xlsx')
