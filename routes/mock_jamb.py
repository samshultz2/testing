"""
Mock JAMB Examination Routes
Full management of mock JAMB exams with analytics and insights
"""
from flask import (Blueprint, request, redirect, url_for, flash, jsonify, Response, abort,
                   render_template, current_app, make_response, session)
from sqlalchemy.exc import IntegrityError
from markupsafe import Markup
from utils.helpers import get_active_term, get_active_session
from utils.exam_results_doc import SCORE_COLS
from datetime import datetime, timedelta
from io import BytesIO
import logging
import os
import re
import secrets
from sqlalchemy import func
from sqlalchemy.orm import contains_eager
from utils.web_exports import xlsx_response, formula_guard

from models import (db, Student, AcademicSession, StudentEnrollment, ClassArmAssignment,
                    SchoolClass, Subject, MockJAMBPassage, MockJAMBQuestion)
from models.mock_jamb import MockJAMBExam, MockJAMBResult, MockJAMBAnalytics
from utils.helpers import login_required, WAEC_SUBJECTS, get_sss3_students, student_subject_map
from utils.branch_scope import require_branch_access, branch_for_new, scope_query
from utils.csrf import csrf_protect
from utils.access_control import is_admin  # noqa: E402
from utils.security import rate_limited
from utils.jamb_config import (
    convert_correct_to_100, question_count_map, COMPULSORY_SUBJECT,
    MAX_TOTAL_SCORE,
)
from utils.search import like_term

mock_jamb_bp = Blueprint('mock_jamb', __name__, url_prefix='/mock-jamb')

# Student-facing online sitting shares the CBT student portal login (student ID +
# portal password) but delivers the JAMB 4-subjects-in-one sitting.
mock_jamb_portal_bp = Blueprint('mock_jamb_portal', __name__, url_prefix='/exam/mock-jamb')

from utils import student_presence as _presence   # noqa: E402
_presence.install(mock_jamb_portal_bp)            # who's online + what they're doing


@mock_jamb_bp.before_request
@mock_jamb_portal_bp.before_request
def _ensure_schema():
    """Self-heal the tenant DB's Mock JAMB columns (once per engine), so a DB that
    is behind on Alembic migrations doesn't 500 on pages that load a mock exam."""
    try:
        from utils.mock_jamb_schema import ensure_mock_jamb_schema
        ensure_mock_jamb_schema()
    except Exception:
        pass


def _read_subject_scores(form, suffix=''):
    """
    Read the four subject rows from a submitted form and return a normalised
    list of ``{'name', 'score'}`` dicts.

    Each row may supply either ``subjectN_correct`` (raw number of correct
    answers, which is converted to a score over 100) or, for backwards
    compatibility, an already-computed ``subjectN_score``.
    """
    def safe_int(val):
        try:
            return int(val) if val not in (None, '') else None
        except (TypeError, ValueError):
            return None

    rows = []
    for n in range(1, 5):
        name = (form.get(f'subject{n}{suffix}') or '').strip() or None
        correct = form.get(f'subject{n}_correct{suffix}')
        if correct not in (None, ''):
            score = convert_correct_to_100(name, correct)
        else:
            score = safe_int(form.get(f'subject{n}_score{suffix}'))
        if name is None:
            score = None
        rows.append({'name': name, 'score': score})
    return rows


# =============================================================================
# DASHBOARD & OVERVIEW
# =============================================================================

from utils.spa import section_responders
def _mj_enrich(payload):
    """Tab links present on every Mock JAMB screen (module tabs, plus the
    current exam's tabs when the screen is about one exam)."""
    if not isinstance(payload, dict) or payload.get('derived'):
        return
    nav = {'index': url_for('mock_jamb.index'), 'analytics': url_for('mock_jamb.analytics'),
           'trends': url_for('mock_jamb.trends'), 'validation': url_for('mock_jamb.validation'),
           'predictions': url_for('results.predictions_dashboard'), 'bank': url_for('mock_jamb.bank'),
           'create': url_for('mock_jamb.create_exam')}
    ex = payload.get('exam')
    eid = ex.get('id') if isinstance(ex, dict) else None
    if eid:
        nav['exam'] = {'id': eid, 'name': ex.get('display_name') or ex.get('name') or 'Exam',
                       'view': url_for('mock_jamb.view_exam', exam_id=eid),
                       'deep': url_for('mock_jamb.deep', exam_id=eid),
                       'add': url_for('mock_jamb.add_result', exam_id=eid),
                       'bulk': url_for('mock_jamb.bulk_entry', exam_id=eid),
                       'questions': url_for('mock_jamb.questions', exam_id=eid),
                       'items': url_for('mock_jamb.items', exam_id=eid),
                       'offline': url_for('mock_jamb.offline_sitting', exam_id=eid)}
    payload.setdefault('mjnav', nav)


_wants_json, _render, _ok, _err = section_responders(
    'mock_jamb/app.html', 'mj_json', 'mock_jamb.index', enrich=_mj_enrich)


@mock_jamb_bp.route('/')
@login_required
def index():
    """Mock JAMB main dashboard"""
    active_session = get_active_session()
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    
    session_id = request.args.get('session_id', type=int)
    if not session_id and active_session:
        session_id = active_session.id
    
    exams = []
    comparison_data = None
    
    if session_id:
        exams = scope_query(MockJAMBExam.query.filter_by(session_id=session_id),
                            MockJAMBExam).order_by(MockJAMBExam.exam_number).all()
        comparison_data = MockJAMBAnalytics.compare_mock_exams(session_id)
    
    # A derived SSS3-arm teacher sees only their own arm's figures on each exam.
    from utils.access_control import exam_student_scope
    _scope = exam_student_scope()

    def exam_row(e):
        rows = [r for r in e.results if _scope is None or r.student_id in _scope]
        scored = [r.total_score for r in rows if r.total_score is not None]
        above_200 = sum(1 for v in scored if v >= 200)
        return {
            'id': e.id, 'display_name': e.display_name, 'is_completed': bool(e.is_completed),
            'exam_number': e.exam_number,
            'exam_date': e.exam_date.strftime('%d %B %Y') if e.exam_date else '',
            'student_count': len(rows),
            'average_score': round(sum(scored) / len(scored), 1) if scored else None,
            'above_200': above_200,
            'view_url': url_for('mock_jamb.view_exam', exam_id=e.id),
            'add_url': url_for('mock_jamb.add_result', exam_id=e.id),
            'bulk_url': url_for('mock_jamb.bulk_entry', exam_id=e.id),
            'deep_url': url_for('mock_jamb.deep', exam_id=e.id),
        }
    _rows = [exam_row(e) for e in exams]
    avg_scores = [r['average_score'] for r in _rows if r['average_score'] is not None]
    return _render({
        'page': 'index', 'selected_session_id': session_id or '', 'derived': bool(_scope is not None),
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'exams': _rows,
        'stats': {'count': len(exams), 'total_results': sum(r['student_count'] for r in _rows),
                  'avg_score': round(sum(avg_scores) / len(avg_scores), 1) if avg_scores else None,
                  'remaining': 4 - len(exams)},
        # No cohort comparison for a derived (arm-only) teacher.
        'comparison': [] if _scope is not None else
                      [{'label': c['exam'].display_name, 'average': round(c['average'], 1),
                        'above_250': round((c.get('above_250_pct') or 0) * c['student_count'] / 100)}
                       for c in (comparison_data or [])],
        'urls': {'create': url_for('mock_jamb.create_exam'), 'analytics': url_for('mock_jamb.analytics'),
                 'predictions': url_for('results.predictions_dashboard'), 'validation': url_for('mock_jamb.validation'),
                 'trends': url_for('mock_jamb.trends'), 'bank': url_for('mock_jamb.bank'),
                 'self': url_for('mock_jamb.index')},
    })


# =============================================================================
# EXAM MANAGEMENT
# =============================================================================

@mock_jamb_bp.route('/exam/create', methods=['GET', 'POST'])
@login_required
@csrf_protect
def create_exam():
    """Create a new mock JAMB exam"""
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    
    if request.method == 'POST':
        try:
            session_id = request.form.get('session_id', type=int)
            exam_number = request.form.get('exam_number', type=int)
            exam_date = request.form.get('exam_date')
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            
            # Validate
            if not session_id or not exam_number or not exam_date:
                return _err('Please fill all required fields.', url_for('mock_jamb.create_exam'))

            # The new exam belongs to the creator's branch; uniqueness of the
            # exam number is per (session, branch).
            new_branch_id = branch_for_new(request.form.get('branch_id', type=int))
            existing = MockJAMBExam.query.filter_by(
                session_id=session_id, exam_number=exam_number, branch_id=new_branch_id).first()
            if existing:
                return _err(f'Mock exam #{exam_number} already exists for this session.', url_for('mock_jamb.create_exam'))

            # Parse date
            try:
                exam_date = datetime.strptime(exam_date, '%Y-%m-%d').date()
            except ValueError:
                return _err('Invalid date format.', url_for('mock_jamb.create_exam'))
            
            # Create exam
            session_obj = db.session.get(AcademicSession, session_id)
            if not name:
                ordinals = {1: 'First', 2: 'Second', 3: 'Third', 4: 'Fourth'}
                name = f"{ordinals.get(exam_number, str(exam_number))} Mock JAMB {session_obj.name}"
            
            exam = MockJAMBExam(
                name=name,
                exam_number=exam_number,
                session_id=session_id,
                exam_date=exam_date,
                description=description,
                branch_id=new_branch_id
            )
            # A new mock starts with the recommended novel for the UTME it prepares
            # for (session 2025/2026 -> UTME 2026); change it on the Blueprint.
            import re
            from utils.myschool import current_novel
            yrs = re.findall(r'(?:19|20)\d{2}', (session_obj.name if session_obj else '') or '')
            utme = int(yrs[-1]) if yrs else (exam_date.year + (1 if exam_date.month >= 9 else 0))
            # The novel staff picked for the study page wins (a new text may not
            # be in the built-in list of JAMB's books yet).
            from utils import study as _study
            exam.novel_title = (_study.setting(_study.SETTING_NOVEL, '') or '').strip() or current_novel(utme)
            
            db.session.add(exam)
            db.session.commit()
            return _ok(f'{exam.display_name} created successfully!',
                       url_for('mock_jamb.index', session_id=session_id))

        except Exception as e:
            db.session.rollback()
            return _err(f'Error creating exam: {str(e)}', url_for('mock_jamb.create_exam'))

    # Get existing exam numbers for each session
    existing_exams = {}
    for sess in sessions:
        existing_exams[str(sess.id)] = [e.exam_number for e in MockJAMBExam.query.filter_by(session_id=sess.id).all()]

    return _render({
        'page': 'create_exam', 'existing_exams': existing_exams,
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'submit_url': url_for('mock_jamb.create_exam'),
        'urls': {'index': url_for('mock_jamb.index')},
    })


@mock_jamb_bp.route('/exam/<int:exam_id>/subject/<subject>')
@login_required
def subject_analysis(exam_id, subject):
    """Full per-subject analysis within a Mock JAMB exam — score-band
    distribution, average, ≥50/≥70 rates and the ranked candidate list."""
    from utils.analytics_service import AcademicAnalytics
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    pairs = []
    for r in MockJAMBResult.query.filter_by(mock_exam_id=exam_id).all():
        for i in (1, 2, 3, 4):
            if getattr(r, f'subject{i}') == subject and getattr(r, f'subject{i}_score') is not None:
                pairs.append((r.student_id, getattr(r, f'subject{i}_score')))
    data = AcademicAnalytics._score_subject_payload(subject, pairs)
    return render_template('results/score_subject.html', subject=subject, data=data,
                           years=[], selected_year=None, exam_label='Mock JAMB',
                           back_url=url_for('mock_jamb.view_exam', exam_id=exam_id),
                           search_endpoint=None)


@mock_jamb_bp.route('/exam/<int:exam_id>')
@login_required
def view_exam(exam_id):
    """View a specific mock exam with detailed statistics"""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)   # no cross-branch exam data
    # finalise any timed-out-but-unsubmitted sittings so their scores show here
    from utils.mock_jamb_sitting import auto_submit_expired
    auto_submit_expired(exam=exam)
    statistics = MockJAMBAnalytics.get_exam_statistics(exam_id)
    
    # Get sort and filter parameters
    sort_by = request.args.get('sort', 'score')
    sort_order = request.args.get('order', 'desc')
    min_score = request.args.get('min_score', type=int)
    max_score = request.args.get('max_score', type=int)
    search = request.args.get('search', '').strip()
    
    # Build query for results — contains_eager reuses this join to hydrate
    # .student instead of a lazy load per row (every MockJAMBResult row is
    # already a distinct student here, so it's a 1:1 extra query otherwise).
    query = (MockJAMBResult.query.filter_by(mock_exam_id=exam_id)
             .join(Student).options(contains_eager(MockJAMBResult.student)))
    
    # Apply search filter
    if search:
        search_term = like_term(search)
        query = query.filter(
            db.or_(
                Student.first_name.ilike(search_term, escape='\\'),
                Student.surname.ilike(search_term, escape='\\'),
                Student.middle_name.ilike(search_term, escape='\\'),
                Student.student_id.ilike(search_term, escape='\\')
            )
        )
    
    if min_score:
        query = query.filter(MockJAMBResult.total_score >= min_score)
    if max_score:
        query = query.filter(MockJAMBResult.total_score <= max_score)
    
    if sort_by == 'score':
        if sort_order == 'desc':
            query = query.order_by(MockJAMBResult.total_score.desc())
        else:
            query = query.order_by(MockJAMBResult.total_score.asc())
    elif sort_by == 'name':
        if sort_order == 'desc':
            query = query.order_by(Student.surname.desc())
        else:
            query = query.order_by(Student.surname.asc())
    else:
        query = query.order_by(MockJAMBResult.total_score.desc())
    
    results = query.all()

    from utils.broadsheet_export import _abbr_one

    def subj_arr(r):
        out = []
        for i in (1, 2, 3, 4):
            name = getattr(r, f'subject{i}')
            score = getattr(r, f'subject{i}_score')
            # `code` is the short CAPITAL subject abbreviation for the export grid.
            out.append({'name': name, 'code': _abbr_one(name), 'score': score} if name else None)
        return out

    results_payload = []
    for idx, r in enumerate(results):
        st = r.student
        results_payload.append({
            'rank': idx + 1,
            'student': {'id': st.id, 'full_name': st.full_name, 'student_id': st.student_id,
                        'progress_url': url_for('mock_jamb.student_progress', student_id=st.id)},
            'total_score': r.total_score,
            'performance_level': r.performance_level,
            'perf_class': r.performance_level.lower().replace(' ', '_'),
            'subjects': subj_arr(r),
            'edit_url': url_for('mock_jamb.edit_result', result_id=r.id),
            'delete_url': url_for('mock_jamb.delete_result', result_id=r.id),
            'slip_url': url_for('mock_jamb.result_slip', exam_id=exam.id, student_id=st.id),
        })

    stats_payload = None
    if statistics and statistics.get('statistics'):
        stats_payload = {
            'student_count': statistics['student_count'],
            'statistics': statistics['statistics'],
            'distribution': statistics['distribution'],
            'subject_analysis': statistics['subject_analysis'],
        }

    # School + branch for the export masthead (branch = the branch the exam/results
    # belong to).
    from utils.school import school_profile
    from models.models_branch import Branch
    _school_name = (school_profile() or {}).get('name') or ''
    _branch = db.session.get(Branch, exam.branch_id) if exam.branch_id else None
    _branch_name = _branch.name if _branch else ''

    return _render({
        'page': 'view_exam',
        'exam': {'id': exam.id, 'display_name': exam.display_name,
                 'exam_date': exam.exam_date.strftime('%d %B %Y') if exam.exam_date else '',
                 'session_name': exam.session.name if exam.session else '',
                 'school_name': _school_name, 'branch_name': _branch_name},
        'statistics': stats_payload,
        'results': results_payload,
        'filters': {'search': search, 'min_score': min_score or '', 'max_score': max_score or '',
                    'sort': sort_by, 'order': sort_order},
        'has_filter': bool(search or min_score or max_score),
        'export_cols': SCORE_COLS,
        'urls': {'add': url_for('mock_jamb.add_result', exam_id=exam.id),
                 'bulk': url_for('mock_jamb.bulk_entry', exam_id=exam.id),
                 'export': url_for('mock_jamb.export_results', exam_id=exam.id),
                 'slips': url_for('mock_jamb.result_slips_all', exam_id=exam.id),
                 'edit': url_for('mock_jamb.edit_exam', exam_id=exam.id),
                 'deep': url_for('mock_jamb.deep', exam_id=exam.id),
                 'questions': url_for('mock_jamb.questions', exam_id=exam.id),
                 'items': url_for('mock_jamb.items', exam_id=exam.id),
                 'index': url_for('mock_jamb.index'),
                 'self': url_for('mock_jamb.view_exam', exam_id=exam.id),
                 'delete_exam': url_for('mock_jamb.delete_exam', exam_id=exam.id)},
    })


# =============================================================================
# PRINTABLE RESULTS — one student, or every student (one A4 page each)
# =============================================================================

def _slip_opts():
    from utils.mock_jamb_slip import SLIP_FLAGS
    return {f: request.args.get(f, '1') not in ('0', '') for f in SLIP_FLAGS}


def _slip_signers():
    v = request.args.get('signers', 'both')
    return v if v in ('both', 'principal', 'teacher', 'none') else 'both'


def _slip_preview(exam, title, pdf_url, show_order):
    from utils.mock_jamb_slip import SLIP_OPTIONS, TOC_OPTION, jamb_logo_url
    from utils.access_control import is_read_only, exam_student_scope
    try:
        can_logo = not is_read_only() and exam_student_scope() is None
    except Exception:
        can_logo = True
    return render_template('mock_jamb/result_preview.html', exam=exam, title=title, show_cols=False,
                           show_signers=True, show_order=show_order,
                           options=([TOC_OPTION] if show_order else []) + list(SLIP_OPTIONS),
                           jamb_logo_url=jamb_logo_url(), can_logo=can_logo, pdf_url=pdf_url,
                           back_url=url_for('mock_jamb.view_exam', exam_id=exam.id))


def _slip_pdf(exam, student_ids, name):
    from flask import send_file
    from utils.mock_jamb_slip import build_slips, render
    from utils.school import school_profile
    order = 'rank' if request.args.get('order') == 'rank' else 'name'
    slips = build_slips(exam, student_ids=student_ids, order=order)
    buf = render(slips, exam, school_profile(), opts=_slip_opts(), signers=_slip_signers(),
                 bw=request.args.get('bw') in ('1', 'true', 'yes'))
    return send_file(buf, mimetype='application/pdf', as_attachment=request.args.get('download') == '1',
                     download_name=name)


@mock_jamb_bp.route('/exam/<int:exam_id>/student/<int:student_id>/result')
@login_required
def result_slip(exam_id, student_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)
    student = db.get_or_404(Student, student_id)
    return _slip_preview(exam, 'Result — %s' % student.full_name,
                         url_for('mock_jamb.result_slip_pdf', exam_id=exam_id, student_id=student_id), False)


@mock_jamb_bp.route('/exam/<int:exam_id>/results/print')
@login_required
def result_slips_all(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    return _slip_preview(exam, 'All results (PDF)', url_for('mock_jamb.result_slips_pdf', exam_id=exam_id), True)


@mock_jamb_bp.route('/exam/<int:exam_id>/student/<int:student_id>/result.pdf')
@login_required
def result_slip_pdf(exam_id, student_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)
    student = db.get_or_404(Student, student_id)
    if not MockJAMBResult.query.filter_by(mock_exam_id=exam_id, student_id=student_id).first():
        abort(404)
    return _slip_pdf(exam, [student_id], ('mock_jamb_result_%s.pdf' % student.full_name).replace(' ', '_'))


@mock_jamb_bp.route('/exam/<int:exam_id>/results.pdf')
@login_required
def result_slips_pdf(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    ids = None
    from utils.access_control import exam_student_scope
    allowed = exam_student_scope()
    if allowed is not None:
        ids = list(allowed)
    sess = exam.session.name.replace('/', '-') if exam.session else ''
    return _slip_pdf(exam, ids, ('mock_jamb_%s_results_%s.pdf' % (exam.exam_number, sess)).replace(' ', '_'))


def _safe_next(default):
    nxt = request.form.get('next') or ''
    return nxt if nxt.startswith('/mock-jamb/') and '//' not in nxt else default


@mock_jamb_bp.route('/jamb-logo', methods=['POST'])
@login_required
@csrf_protect
def jamb_logo_upload():
    from utils.mock_jamb_slip import save_jamb_logo
    f = request.files.get('logo')
    if not f or not f.filename:
        flash('Choose an image to upload.', 'warning')
    else:
        try:
            save_jamb_logo(f)
            flash('JAMB logo saved — it now appears on every Mock JAMB result.', 'success')
        except ValueError as e:
            flash(str(e), 'danger')
    return redirect(_safe_next(url_for('mock_jamb.index')))


@mock_jamb_bp.route('/jamb-logo/remove', methods=['POST'])
@login_required
@csrf_protect
def jamb_logo_remove():
    from utils.mock_jamb_slip import remove_jamb_logo
    remove_jamb_logo()
    flash('JAMB logo removed.', 'info')
    return redirect(_safe_next(url_for('mock_jamb.index')))


@mock_jamb_bp.route('/exam/<int:exam_id>/edit', methods=['GET', 'POST'])
@login_required
@csrf_protect
def edit_exam(exam_id):
    """Edit mock exam details"""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)

    if request.method == 'POST':
        try:
            exam.name = request.form.get('name', '').strip()
            exam.description = request.form.get('description', '').strip()
            
            exam_date = request.form.get('exam_date')
            if exam_date:
                exam.exam_date = datetime.strptime(exam_date, '%Y-%m-%d').date()
            
            exam.is_completed = request.form.get('is_completed') == 'on'

            db.session.commit()
            return _ok('Exam updated successfully!', url_for('mock_jamb.view_exam', exam_id=exam_id))

        except Exception as e:
            db.session.rollback()
            return _err(f'Error updating exam: {str(e)}', url_for('mock_jamb.edit_exam', exam_id=exam_id))

    return _render({
        'page': 'edit_exam',
        'exam': {'id': exam.id, 'name': exam.name or '', 'description': exam.description or '',
                 'exam_date': exam.exam_date.strftime('%Y-%m-%d') if exam.exam_date else '',
                 'is_completed': bool(exam.is_completed), 'display_name': exam.display_name,
                 'session_name': exam.session.name if exam.session else ''},
        'submit_url': url_for('mock_jamb.edit_exam', exam_id=exam.id),
        'delete_url': url_for('mock_jamb.delete_exam', exam_id=exam.id),
        'view_url': url_for('mock_jamb.view_exam', exam_id=exam.id),
    })


@mock_jamb_bp.route('/exam/<int:exam_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_exam(exam_id):
    """Delete a mock exam and all its results"""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    session_id = exam.session_id
    exam_name = exam.display_name
    
    try:
        db.session.delete(exam)
        db.session.commit()
        return _ok(f'{exam_name} and all its results have been deleted.',
                   url_for('mock_jamb.index', session_id=session_id))
    except Exception as e:
        db.session.rollback()
        return _err(f'Error deleting exam: {str(e)}', url_for('mock_jamb.index', session_id=session_id))


# =============================================================================
# RESULT ENTRY
# =============================================================================

@mock_jamb_bp.route('/exam/<int:exam_id>/results/add', methods=['GET', 'POST'])
@login_required
@csrf_protect
def add_result(exam_id):
    """Add results for a student"""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    
    # SSS3 students who don't already have a result for this exam.
    existing_student_ids = {r.student_id for r in exam.results}
    students = [s for s in get_sss3_students() if s.id not in existing_student_ids]
    
    if request.method == 'POST':
        try:
            student_id = request.form.get('student_id', type=int)

            if not student_id:
                return _err('Please select a student.', url_for('mock_jamb.add_result', exam_id=exam_id))
            from utils.access_control import assert_exam_student
            assert_exam_student(student_id)          # own-arm only for SSS3 teachers

            # Check if result already exists
            existing = MockJAMBResult.query.filter_by(student_id=student_id, mock_exam_id=exam_id).first()
            if existing:
                return _err('Result already exists for this student. Edit instead.', url_for('mock_jamb.add_result', exam_id=exam_id))

            # Read each subject and convert the raw number of correct answers
            # (out of 60 for English, 40 for others) into a score over 100.
            subjects_payload = _read_subject_scores(request.form)
            total_score = sum(s['score'] for s in subjects_payload if s['score'] is not None)

            if total_score < 0 or total_score > MAX_TOTAL_SCORE:
                return _err(f'Total score must be between 0 and {MAX_TOTAL_SCORE}.', url_for('mock_jamb.add_result', exam_id=exam_id))

            result = MockJAMBResult(
                student_id=student_id,
                mock_exam_id=exam_id,
                total_score=total_score,
                subject1=subjects_payload[0]['name'],
                subject1_score=subjects_payload[0]['score'],
                subject2=subjects_payload[1]['name'],
                subject2_score=subjects_payload[1]['score'],
                subject3=subjects_payload[2]['name'],
                subject3_score=subjects_payload[2]['score'],
                subject4=subjects_payload[3]['name'],
                subject4_score=subjects_payload[3]['score'],
            )

            db.session.add(result)
            db.session.commit()
            from utils.access_control import has_sss3_exam_access
            if request.form.get('add_another'):
                dest = url_for('mock_jamb.add_result', exam_id=exam_id)
            elif has_sss3_exam_access():   # can't open the cohort exam view
                dest = url_for('mock_jamb.student_progress', student_id=student_id)
            else:
                dest = url_for('mock_jamb.view_exam', exam_id=exam_id)
            return _ok('Result added successfully!', dest)

        except Exception as e:
            db.session.rollback()
            return _err(f'Error adding result: {str(e)}', url_for('mock_jamb.add_result', exam_id=exam_id))

    return _render({
        'page': 'add_result',
        'exam': {'id': exam.id, 'display_name': exam.display_name,
                 'exam_date': exam.exam_date.strftime('%d %B %Y') if exam.exam_date else ''},
        'students': [{'id': s.id, 'label': f'{s.full_name} ({s.student_id})', 'name': s.full_name,
                      'student_id': s.student_id, 'gender': s.gender or ''} for s in students],
        'entered': len(existing_student_ids),
        'bulk_url': url_for('mock_jamb.bulk_entry', exam_id=exam.id),
        'subjects': list(WAEC_SUBJECTS),
        'question_counts': question_count_map(WAEC_SUBJECTS),
        'compulsory_subject': COMPULSORY_SUBJECT,
        'subject_map': student_subject_map(students),
        'max_total': MAX_TOTAL_SCORE,
        'submit_url': url_for('mock_jamb.add_result', exam_id=exam.id),
        'view_url': url_for('mock_jamb.view_exam', exam_id=exam.id),
    })


def _bulk_row(it):
    """One student on the bulk-entry screen: saved result (if any) plus the
    JAMB subjects on their profile, so the four subjects fill themselves."""
    st, r = it['student'], it['existing_result']
    saved = [s for s in (st.jamb_subject_list or []) if s]
    subs = []
    for n in range(1, 5):
        name = getattr(r, f'subject{n}') if r else None
        score = getattr(r, f'subject{n}_score') if r else None
        if not name:
            name = saved[n - 1] if len(saved) >= n else (COMPULSORY_SUBJECT if n == 1 else '')
        subs.append({'name': name or '', 'score': score})
    return {'id': st.id, 'full_name': st.full_name, 'student_id': st.student_id, 'arm': it['arm'],
            'gender': st.gender or '', 'total_score': r.total_score if r else None,
            'entered': bool(r), 'subjects': subs, 'has_profile_subjects': bool(saved)}


@mock_jamb_bp.route('/exam/<int:exam_id>/results/bulk', methods=['GET', 'POST'])
@login_required
@csrf_protect
def bulk_entry(exam_id):
    """Bulk entry of results for multiple students"""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    
    # Get active term to find enrolled students
    active_term = get_active_term()
    
    # Only SSS3 sit Mock JAMB — resolve the class tolerantly of naming.
    from utils.helpers import get_sss3_class
    sss3 = get_sss3_class()
    
    students = []
    if sss3 and active_term:
        assignments = scope_query(ClassArmAssignment.query.filter_by(
            class_id=sss3.id, term_id=active_term.id), ClassArmAssignment).all()
        # Bulk-fetch this exam's existing results once — the old code ran a
        # MockJAMBResult lookup query per student on every GET (page render),
        # not just on save.
        existing_by_student = {r.student_id: r for r in
                               MockJAMBResult.query.filter_by(mock_exam_id=exam_id).all()}
        for assignment in assignments:
            enrollments = (StudentEnrollment.query.filter_by(
                class_arm_assignment_id=assignment.id, is_active=True)
                .join(Student).options(contains_eager(StudentEnrollment.student))
                .order_by(Student.surname).all())

            for enrollment in enrollments:
                students.append({
                    'student': enrollment.student,
                    'arm': assignment.arm_label,
                    'existing_result': existing_by_student.get(enrollment.student_id)
                })
    
    if request.method == 'POST':
        try:
            added = 0
            updated = 0
            problems = []
            from utils.access_control import assert_exam_student

            def safe_int(val):
                try:
                    return int(val) if val not in (None, '') else None
                except (TypeError, ValueError):
                    return None

            for student_data in students:
                student = student_data['student']
                sfx = f'_{student.id}'
                has_subjects = any(request.form.get(f'subject{n}_correct{sfx}') not in (None, '') or
                                   request.form.get(f'subject{n}_score{sfx}') not in (None, '')
                                   for n in range(1, 5))
                total_raw = request.form.get(f'score{sfx}')
                if not has_subjects and total_raw in (None, ''):
                    continue                                  # row not touched
                assert_exam_student(student.id)               # own-arm only for SSS3 teachers
                existing = student_data['existing_result']
                if has_subjects:
                    # Correct answers per subject → scores over 100 → total.
                    rows = _read_subject_scores(request.form, sfx)
                    total_score = sum(r['score'] for r in rows if r['score'] is not None)
                else:
                    rows = None                               # total only: keep any subject breakdown
                    total_score = safe_int(total_raw)
                if total_score is None or total_score < 0 or total_score > MAX_TOTAL_SCORE:
                    problems.append(student.full_name)
                    continue
                target = existing or MockJAMBResult(student_id=student.id, mock_exam_id=exam_id)
                target.total_score = total_score
                if rows is not None:
                    for n, r in enumerate(rows, start=1):
                        setattr(target, f'subject{n}', r['name'])
                        setattr(target, f'subject{n}_score', r['score'])
                if existing:
                    updated += 1
                else:
                    db.session.add(target)
                    added += 1

            db.session.commit()
            if added or updated:
                from utils import automations
                if automations.is_enabled('mock_results_entered'):
                    try:
                        from utils.notify import notify_branch_admins
                        notify_branch_admins(
                            'Mock exam results entered',
                            body=f'{exam.display_name} — {added} added, {updated} updated',
                            url=url_for('mock_jamb.view_exam', exam_id=exam_id),
                            branch_id=exam.branch_id, category='success')
                    except Exception:
                        pass
            msg = (f'Saved {added + updated} result{"s" if added + updated != 1 else ""}'
                   f' ({added} new, {updated} updated).') if (added or updated) else 'Nothing to save.'
            if problems:
                msg += f' Not saved (total must be 0–{MAX_TOTAL_SCORE}): {", ".join(problems[:5])}.'
            return _ok(msg, url_for('mock_jamb.view_exam', exam_id=exam_id),
                       added=added, updated=updated, problems=problems)

        except Exception as e:
            db.session.rollback()
            return _err(f'Error saving results: {str(e)}', url_for('mock_jamb.bulk_entry', exam_id=exam_id))

    return _render({
        'page': 'bulk_entry',
        'exam': {'id': exam.id, 'display_name': exam.display_name},
        'students': [_bulk_row(it) for it in students],
        'subjects': list(WAEC_SUBJECTS),
        'question_counts': question_count_map(WAEC_SUBJECTS),
        'compulsory_subject': COMPULSORY_SUBJECT,
        'max_total': MAX_TOTAL_SCORE,
        'submit_url': url_for('mock_jamb.bulk_entry', exam_id=exam.id),
        'urls': {'view': url_for('mock_jamb.view_exam', exam_id=exam.id),
                 'add': url_for('mock_jamb.add_result', exam_id=exam.id)},
    })


@mock_jamb_bp.route('/result/<int:result_id>/edit', methods=['GET', 'POST'])
@login_required
@csrf_protect
def edit_result(result_id):
    """Edit a specific result"""
    from utils.branch_scope import require_branch_access
    result = db.get_or_404(MockJAMBResult, result_id)
    require_branch_access(result.student.branch_id)   # scope by the result's student
    from utils.access_control import assert_exam_student
    assert_exam_student(result.student_id)            # own-arm only for SSS3 teachers

    if request.method == 'POST':
        try:
            total_score = request.form.get('total_score', type=int)
            
            if total_score is None or total_score < 0 or total_score > 400:
                return _err('Invalid total score. Must be between 0 and 400.',
                            url_for('mock_jamb.edit_result', result_id=result_id))
            
            def safe_int(val):
                try:
                    return int(val) if val else None
                except Exception:
                    return None
            
            result.total_score = total_score
            result.subject1 = request.form.get('subject1', '').strip() or None
            result.subject1_score = safe_int(request.form.get('subject1_score'))
            result.subject2 = request.form.get('subject2', '').strip() or None
            result.subject2_score = safe_int(request.form.get('subject2_score'))
            result.subject3 = request.form.get('subject3', '').strip() or None
            result.subject3_score = safe_int(request.form.get('subject3_score'))
            result.subject4 = request.form.get('subject4', '').strip() or None
            result.subject4_score = safe_int(request.form.get('subject4_score'))
            
            db.session.commit()
            return _ok('Result updated successfully!', url_for('mock_jamb.view_exam', exam_id=result.mock_exam_id))

        except Exception as e:
            db.session.rollback()
            return _err(f'Error updating result: {str(e)}', url_for('mock_jamb.edit_result', result_id=result_id))

    r = result
    return _render({
        'page': 'edit_result',
        'result': {'id': r.id, 'student_name': r.student.full_name, 'student_id': r.student.student_id,
                   'subject1': r.subject1 or '', 'subject1_score': r.subject1_score if r.subject1_score is not None else '',
                   'subject2': r.subject2 or '', 'subject2_score': r.subject2_score if r.subject2_score is not None else '',
                   'subject3': r.subject3 or '', 'subject3_score': r.subject3_score if r.subject3_score is not None else '',
                   'subject4': r.subject4 or '', 'subject4_score': r.subject4_score if r.subject4_score is not None else '',
                   'total_score': r.total_score, 'exam_name': r.exam.display_name,
                   'exam_id': r.mock_exam_id},
        'subjects': list(WAEC_SUBJECTS),
        'submit_url': url_for('mock_jamb.edit_result', result_id=r.id),
        'delete_url': url_for('mock_jamb.delete_result', result_id=r.id),
        'view_url': url_for('mock_jamb.view_exam', exam_id=r.mock_exam_id),
    })


@mock_jamb_bp.route('/result/<int:result_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_result(result_id):
    """Delete a result"""
    from utils.branch_scope import require_branch_access
    result = db.get_or_404(MockJAMBResult, result_id)
    require_branch_access(result.student.branch_id)   # scope by the result's student
    exam_id = result.mock_exam_id
    student_name = result.student.full_name
    
    try:
        db.session.delete(result)
        db.session.commit()
        return _ok(f'Result for {student_name} deleted.', url_for('mock_jamb.view_exam', exam_id=exam_id))
    except Exception as e:
        db.session.rollback()
        return _err(f'Error deleting result: {str(e)}', url_for('mock_jamb.view_exam', exam_id=exam_id))


# =============================================================================
# STUDENT PROGRESS & ANALYTICS
# =============================================================================

@mock_jamb_bp.route('/student/<int:student_id>')
@login_required
def student_progress(student_id):
    """View a student's progress across all mock exams"""
    student = db.get_or_404(Student, student_id)
    from utils.access_control import assert_student_access, assert_exam_student
    assert_student_access(student)   # branch + form-teacher scope
    assert_exam_student(student_id)  # own-arm only for derived SSS3 exam teachers

    session_id = request.args.get('session_id', type=int)
    active_session = get_active_session()
    if not session_id and active_session:
        session_id = active_session.id
    
    progress = MockJAMBAnalytics.get_student_progress(student_id, session_id)
    prediction = MockJAMBAnalytics.predict_real_jamb(student_id, session_id)
    recommendations = MockJAMBAnalytics.get_improvement_recommendations(student_id, session_id)

    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()

    prog_payload = None
    if progress:
        prog_payload = {
            'average_score': progress['average_score'],
            'best_score': progress['best_score'],
            'latest_score': progress['latest_score'],
            'exam_count': progress['exam_count'],
            'progress': [{'exam': p['exam'], 'exam_number': p['exam_number'],
                          'exam_date': p['exam_date'].strftime('%d %b %Y') if p['exam_date'] else '',
                          'score': p['score'], 'change': p['change'],
                          'subjects': p['subjects']} for p in progress['progress']],
        }

    return _render({
        'page': 'student_progress',
        'student': {'id': student.id, 'full_name': student.full_name,
                    'student_id': student.student_id, 'gender': student.gender or '',
                    'jamb_target': student.jamb_target},
        'progress': prog_payload,
        'prediction': prediction,
        'recommendations': recommendations,
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'selected_session_id': session_id or '',
        'urls': {'index': url_for('mock_jamb.index'),
                 'self': url_for('mock_jamb.student_progress', student_id=student.id),
                 'predictions': url_for('results.student_predictions', student_id=student.id)},
    })


@mock_jamb_bp.route('/analytics')
@login_required
def analytics():
    """Comprehensive analytics dashboard"""
    session_id = request.args.get('session_id', type=int)
    active_session = get_active_session()
    if not session_id and active_session:
        session_id = active_session.id
    
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    
    comparison = None
    exams_stats = []
    
    if session_id:
        comparison = MockJAMBAnalytics.compare_mock_exams(session_id)
        exams = scope_query(MockJAMBExam.query.filter_by(session_id=session_id),
                            MockJAMBExam).order_by(MockJAMBExam.exam_number).all()
        # Only the creator's branch should appear; compare_mock_exams is not
        # branch-scoped, so intersect it with the scoped exam ids.
        scoped_ids = {e.id for e in exams}
        comparison = [c for c in (comparison or []) if c['exam'].id in scoped_ids]
        for exam in exams:
            stats = MockJAMBAnalytics.get_exam_statistics(exam.id)
            if stats:
                exams_stats.append(stats)

    comp_payload = [{'exam': {'id': c['exam'].id, 'display_name': c['exam'].display_name},
                     'student_count': c['student_count'], 'average': c['average'],
                     'max': c['max'], 'min': c['min'], 'above_200': c['above_200'],
                     'above_250_pct': c['above_250_pct']} for c in comparison]
    estats_payload = [{'exam': {'id': s['exam'].id, 'display_name': s['exam'].display_name,
                                'view_url': url_for('mock_jamb.view_exam', exam_id=s['exam'].id),
                                'exam_date': s['exam'].exam_date.strftime('%d %B %Y') if s['exam'].exam_date else ''},
                       'student_count': s['student_count'], 'statistics': s['statistics'],
                       'distribution': s['distribution'], 'subject_analysis': s['subject_analysis']}
                      for s in exams_stats if s.get('statistics')]

    return _render({
        'page': 'analytics',
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'selected_session_id': session_id or '',
        'comparison': comp_payload,
        'exams_stats': estats_payload,
        'urls': {'index': url_for('mock_jamb.index'), 'create': url_for('mock_jamb.create_exam'),
                 'validation': url_for('mock_jamb.validation'), 'self': url_for('mock_jamb.analytics')},
    })


@mock_jamb_bp.route('/exam/<int:exam_id>/deep')
@login_required
def deep(exam_id):
    """Decision-grade deep analytics for one Mock JAMB exam — per subject, per
    teacher, per class arm, with evidence-based recommendations."""
    from utils.mock_deep_analytics import deep_analytics
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    data = deep_analytics('jamb', exam_id)
    return _render({
        'page': 'deep',
        'exam': {'id': exam.id, 'display_name': exam.display_name,
                 'exam_date': exam.exam_date.strftime('%d %B %Y') if exam.exam_date else '',
                 'session_name': exam.session.name if exam.session else ''},
        'deep': data,
        'compose_base': url_for('comms.compose'),
        'urls': {'view': url_for('mock_jamb.view_exam', exam_id=exam.id),
                 'index': url_for('mock_jamb.index'),
                 'analytics': url_for('mock_jamb.analytics'),
                 'items': url_for('mock_jamb.items', exam_id=exam.id),
                 'trends': url_for('mock_jamb.trends', session_id=exam.session_id),
                 'self': url_for('mock_jamb.deep', exam_id=exam.id),
                 'export_pdf': url_for('mock_jamb.deep_export', exam_id=exam.id, format='pdf'),
                 'export_excel': url_for('mock_jamb.deep_export', exam_id=exam.id, format='excel'),
                 'export_image': url_for('mock_jamb.deep_export', exam_id=exam.id, format='image')},
    })


@mock_jamb_bp.route('/trends')
@login_required
def trends():
    """Longitudinal deep analytics across many Mock JAMB exams — one session, or
    all sessions (year-over-year progress)."""
    from utils.mock_deep_analytics import deep_trends
    scope = request.args.get('scope')            # 'all' -> every session
    session_id = request.args.get('session_id', type=int)
    active = get_active_session()
    if scope != 'all' and not session_id and active:
        session_id = active.id
    if scope == 'all':
        session_id = None
    data = deep_trends('jamb', session_id=session_id)
    for p in data.get('periods', []):
        p['deep_url'] = url_for('mock_jamb.deep', exam_id=p['exam_id'])
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()
    return _render({
        'page': 'trends',
        'trends': data,
        'scope': 'all' if session_id is None else 'session',
        'selected_session_id': session_id or '',
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'compose_base': url_for('comms.compose'),
        'urls': {'index': url_for('mock_jamb.index'),
                 'analytics': url_for('mock_jamb.analytics'),
                 'self': url_for('mock_jamb.trends'),
                 'all': url_for('mock_jamb.trends', scope='all'),
                 'export_pdf': url_for('mock_jamb.trends_export', format='pdf',
                                       scope=('all' if session_id is None else ''), session_id=session_id or ''),
                 'export_excel': url_for('mock_jamb.trends_export', format='excel',
                                         scope=('all' if session_id is None else ''), session_id=session_id or ''),
                 'export_image': url_for('mock_jamb.trends_export', format='image',
                                         scope=('all' if session_id is None else ''), session_id=session_id or '')},
    })


@mock_jamb_bp.route('/trends/export')
@login_required
def trends_export():
    """Export the Mock JAMB progress trends. ``format`` = pdf | excel | image."""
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
    data = deep_trends('jamb', session_id=session_id)
    if not data or data['meta'].get('insufficient'):
        flash('Need at least two mocks with results to chart progress.', 'warning')
        return redirect(url_for('mock_jamb.trends', scope=scope or '', session_id=session_id or ''))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(trends_xlsx(data), trends_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(trends_png(data), trends_filename(meta, 'png'), inline=False)
    return pdf_response(trends_pdf(data), trends_filename(meta, 'pdf'), inline=False)


@mock_jamb_bp.route('/exam/<int:exam_id>/deep/export')
@login_required
def deep_export(exam_id):
    """Export the Mock JAMB deep analytics. ``format`` = pdf | excel | image."""
    from utils.mock_deep_analytics import deep_analytics
    from utils.mock_deep_report import deep_pdf, deep_xlsx, deep_png, deep_filename
    from utils.web_exports import pdf_response, xlsx_response, png_response
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    data = deep_analytics('jamb', exam_id)
    if not data or data['meta'].get('empty'):
        flash('No results yet — enter scores to unlock deep analytics.', 'warning')
        return redirect(url_for('mock_jamb.deep', exam_id=exam_id))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(deep_xlsx(data), deep_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(deep_png(data), deep_filename(meta, 'png'), inline=False)
    return pdf_response(deep_pdf(data), deep_filename(meta, 'pdf'), inline=False)


@mock_jamb_bp.route('/exam/<int:exam_id>/items')
@login_required
def items(exam_id):
    """Item- & topic-level analysis of the ONLINE sitting for one Mock JAMB —
    per-question difficulty/discrimination, distractor analysis, topic and
    sub-topic mastery, flagged items and audience recommendations."""
    from utils.mock_jamb_item_analysis import item_analysis
    from utils.mock_jamb_sitting import auto_submit_expired
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    auto_submit_expired(exam=exam)          # finalise any timed-out sittings first
    data = item_analysis(exam_id)
    return render_template(
        'mock_jamb/items.html', exam=exam, data=data,
        urls={'view': url_for('mock_jamb.view_exam', exam_id=exam.id),
              'questions': url_for('mock_jamb.questions', exam_id=exam.id),
              'deep': url_for('mock_jamb.deep', exam_id=exam.id),
              'index': url_for('mock_jamb.index'),
              'mastery': url_for('mock_jamb.mastery'),
              'self': url_for('mock_jamb.items', exam_id=exam.id),
              'export_pdf': url_for('mock_jamb.items_export', exam_id=exam.id, format='pdf'),
              'export_excel': url_for('mock_jamb.items_export', exam_id=exam.id, format='excel'),
              'export_image': url_for('mock_jamb.items_export', exam_id=exam.id, format='image'),
              'weakness_pdf': url_for('mock_jamb.weakness_export', exam_id=exam.id, format='pdf'),
              'weakness_excel': url_for('mock_jamb.weakness_export', exam_id=exam.id, format='excel')})


def _mastery_allowed_ids():
    """Branch-scoped student ids for cohort mastery — None (all) for central."""
    from utils.branch_scope import is_central
    if is_central():
        return None
    from models import Student
    return [s.id for s in scope_query(Student.query, Student).all()]


@mock_jamb_bp.route('/mastery')
@login_required
def mastery():
    """Cohort topic/sub-topic mastery across all online Mock JAMB sittings: the
    topics most students get wrong (and excel at), plus a searchable roster to
    drill into any one student's topic mastery and improvement across mocks."""
    from utils.mock_student_mastery import cohort_topic_gaps
    from models import Student, MockJAMBAttempt
    allowed = _mastery_allowed_ids()
    data = cohort_topic_gaps(allowed_ids=allowed)
    # roster of students who have sat at least one online mock
    q = (db.session.query(Student.id, Student.first_name, Student.surname,
                          Student.student_id, func.count(MockJAMBAttempt.id))
         .join(MockJAMBAttempt, MockJAMBAttempt.student_id == Student.id)
         .filter(MockJAMBAttempt.status == 'Submitted'))
    if allowed is not None:
        q = q.filter(Student.id.in_(allowed or [-1]))
    roster = [{'id': i, 'name': f'{sn or ""} {fn or ""}'.strip(), 'code': code, 'mocks': n}
              for (i, fn, sn, code, n) in
              q.group_by(Student.id).order_by(Student.surname, Student.first_name).all()]
    return render_template('mock_jamb/mastery.html', data=data, roster=roster,
                           urls={'index': url_for('mock_jamb.index')})


@mock_jamb_bp.route('/student/<int:student_id>/mastery')
@login_required
def student_mastery_view(student_id):
    """One student's topic/sub-topic mastery across every mock they have sat:
    strengths, weaknesses, per-subject topic tables, and their improvement or
    decline over successive mocks."""
    from utils.mock_student_mastery import student_mastery
    from models import Student
    student = db.get_or_404(Student, student_id)
    require_branch_access(student.branch_id)
    from utils.access_control import assert_exam_student
    assert_exam_student(student_id)   # own-arm only for derived SSS3 exam teachers
    data = student_mastery(student_id)
    from utils import study_fresh
    try:
        remembering = study_fresh.memorised_report(student)
    except Exception:
        db.session.rollback()
        remembering = []
    return render_template('mock_jamb/student_mastery.html', data=data, student=student, remembering=remembering,
                           urls={'index': url_for('mock_jamb.index'),
                                 'mastery': url_for('mock_jamb.mastery')})


@mock_jamb_bp.route('/exam/<int:exam_id>/items/export')
@login_required
def items_export(exam_id):
    """Export the Mock JAMB item analysis. ``format`` = pdf | excel | image."""
    from utils.mock_jamb_item_analysis import item_analysis
    from utils.mock_deep_report import items_pdf, items_xlsx, items_png, items_filename
    from utils.web_exports import pdf_response, xlsx_response, png_response
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    data = item_analysis(exam_id)
    if not data or data['meta'].get('empty'):
        flash('No online sittings yet — publish the mock and let students sit it to unlock item analysis.', 'warning')
        return redirect(url_for('mock_jamb.items', exam_id=exam_id))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(items_xlsx(data), items_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(items_png(data), items_filename(meta, 'png'), inline=False)
    return pdf_response(items_pdf(data), items_filename(meta, 'pdf'), inline=False)


@mock_jamb_bp.route('/exam/<int:exam_id>/weakness/export')
@login_required
def weakness_export(exam_id):
    """Printable failure report — the questions, topics and sub-topics the cohort
    got wrong (weakest first). ``format`` = pdf | excel | image."""
    from utils.mock_jamb_item_analysis import item_analysis
    from utils.mock_deep_report import (weakness_pdf, weakness_xlsx, weakness_png,
                                        weakness_filename)
    from utils.web_exports import pdf_response, xlsx_response, png_response
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    data = item_analysis(exam_id)
    if not data or data['meta'].get('empty'):
        flash('No online sittings yet — publish the mock and let students sit it to unlock the failure report.', 'warning')
        return redirect(url_for('mock_jamb.items', exam_id=exam_id))
    fmt = (request.args.get('format') or 'pdf').lower()
    meta = data['meta']
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(weakness_xlsx(data), weakness_filename(meta, 'xlsx'))
    if fmt in ('image', 'png'):
        return png_response(weakness_png(data), weakness_filename(meta, 'png'), inline=False)
    return pdf_response(weakness_pdf(data), weakness_filename(meta, 'pdf'), inline=False)


@mock_jamb_bp.route('/validation')
@login_required
def validation():
    """Mock→actual validation: how well this session's Mock JAMB predicts the
    real JAMB (correlation, error, bias, calibration, cut-off reliability)."""
    from models import JAMBResult
    from utils.mock_validation import jamb_validation
    session_id = request.args.get('session_id', type=int)
    mock_exam_id = request.args.get('mock_exam_id', type=int)
    year = request.args.get('year', type=int)
    active = get_active_session()
    if not session_id and not mock_exam_id and active:
        session_id = active.id
    sessions = AcademicSession.query.order_by(AcademicSession.name.desc()).all()

    exams = (scope_query(MockJAMBExam.query.filter_by(session_id=session_id), MockJAMBExam)
             .order_by(MockJAMBExam.exam_number).all() if session_id else [])
    scoped = {e.id for e in exams}
    if mock_exam_id and mock_exam_id not in scoped:
        mock_exam_id = None                       # out of the caller's branch scope
    if not mock_exam_id and exams:
        mock_exam_id = exams[-1].id               # default to the final mock
    data = jamb_validation(mock_exam_id=mock_exam_id, year=year) if mock_exam_id else None
    years = sorted({y for (y,) in db.session.query(JAMBResult.exam_year).distinct().all()}, reverse=True)

    return _render({
        'page': 'validation',
        'sessions': [{'id': s.id, 'name': s.name} for s in sessions],
        'selected_session_id': session_id or '',
        'exams': [{'id': e.id, 'display_name': e.display_name, 'number': e.exam_number} for e in exams],
        'selected_mock_exam_id': mock_exam_id or '',
        'years': years, 'selected_year': year or '',
        'validation': data,
        'urls': {'index': url_for('mock_jamb.index'), 'analytics': url_for('mock_jamb.analytics'),
                 'self': url_for('mock_jamb.validation'),
                 'export_pdf': url_for('mock_jamb.validation_export', format='pdf',
                                       mock_exam_id=mock_exam_id or '', year=year or ''),
                 'export_excel': url_for('mock_jamb.validation_export', format='excel',
                                         mock_exam_id=mock_exam_id or '', year=year or '')},
    })


@mock_jamb_bp.route('/validation/export')
@login_required
def validation_export():
    """Export the Mock→actual JAMB validation. ``format`` = pdf | excel."""
    from utils.mock_validation import jamb_validation
    from utils.mock_validation_report import validation_pdf, validation_xlsx
    from utils.web_exports import pdf_response, xlsx_response
    mock_exam_id = request.args.get('mock_exam_id', type=int)
    year = request.args.get('year', type=int)
    if mock_exam_id:
        m = db.session.get(MockJAMBExam, mock_exam_id)
        if m:
            require_branch_access(m.branch_id)
    data = jamb_validation(mock_exam_id=mock_exam_id, year=year) if mock_exam_id else None
    if not data or data['meta'].get('insufficient'):
        flash('Not enough matched candidates to validate this mock yet.', 'warning')
        return redirect(url_for('mock_jamb.validation', mock_exam_id=mock_exam_id or ''))
    stem = 'jamb_mock_validation'
    if (request.args.get('format') or 'pdf').lower() in ('excel', 'xlsx'):
        return xlsx_response(validation_xlsx(data), f'{stem}.xlsx')
    return pdf_response(validation_pdf(data), f'{stem}.pdf', inline=False)


# =============================================================================
# ONLINE QUESTION BANK — JAMB-standard questions (with comprehension passages,
# topics/sub-topics and diagrams) that students will sit in-app (Phase 3).
# =============================================================================

# ext_ok compares against file_ext(), which returns the extension WITH its dot
# (".jpg"), so these must be dotted too — otherwise every upload is rejected.
_MOCK_IMG_EXTS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}


def _save_mock_image(file):
    """Save an uploaded figure under static/uploads/mock_jamb, re-encoded to PNG
    (decompression-bomb capped); returns its URL, or None."""
    if not file or not file.filename:
        return None
    from utils.uploads import ext_ok, open_image
    if not ext_ok(file.filename, _MOCK_IMG_EXTS):
        return None
    try:
        im = open_image(file).convert('RGB')
    except Exception:
        return None
    name = secrets.token_hex(8) + '.png'
    folder = os.path.join(current_app.root_path, 'static', 'uploads', 'mock_jamb')
    os.makedirs(folder, exist_ok=True)
    im.save(os.path.join(folder, name), 'PNG')
    return url_for('static', filename='uploads/mock_jamb/' + name)


def _mock_subjects():
    return Subject.query.filter_by(is_active=True).order_by(Subject.name).all()


def _sss3_subjects(current_id=None):
    """Subjects SSS3 offers (set up for the SSS3 class under Class Subjects) —
    the only ones a Mock JAMB candidate can sit. ``?all=1`` shows every subject;
    the subject being viewed is always kept. Falls back to every subject when
    SSS3 has none set up. Returns (subjects, limited)."""
    from models import ClassSubject
    from utils.helpers import get_sss3_class
    everything = _mock_subjects()
    if request.args.get('all') == '1':
        return everything, False
    sss3 = get_sss3_class()
    ids = set()
    if sss3 is not None:
        ids = {sid for (sid,) in db.session.query(ClassSubject.subject_id)
               .filter(ClassSubject.class_id == sss3.id, ClassSubject.is_active.isnot(False))
               .distinct().all()}
    if not ids:
        return everything, False
    subs = [x for x in everything if x.id in ids or x.id == current_id]
    return subs, len(subs) < len(everything)


def _default_subject_id(subjects):
    """With no subject chosen, open the one with the most bank questions (not
    simply the first alphabetically, which may be empty)."""
    if not subjects:
        return None
    ids = [x.id for x in subjects]
    row = (db.session.query(MockJAMBQuestion.subject_id, func.count(MockJAMBQuestion.id).label('n'))
           .filter(MockJAMBQuestion.mock_exam_id.is_(None), MockJAMBQuestion.subject_id.in_(ids))
           .group_by(MockJAMBQuestion.subject_id).order_by(func.count(MockJAMBQuestion.id).desc()).first())
    return row[0] if row else subjects[0].id


# =============================================================================
# CENTRAL QUESTION BANK — subject-scoped, section-tagged questions & passages
# (mock_exam_id NULL) that mocks draw from per the JAMB blueprint.
# =============================================================================

def _bank_url(subject_id, section=None):
    return url_for('mock_jamb.bank', subject_id=subject_id or '', section=section or '')


def _bank_coverage(subject):
    """Per-section stock vs the JAMB blueprint need for a subject: a list of
    ``{section, label, have, need, passage, short}`` plus the totals."""
    from utils.jamb_blueprint import blueprint_for, sections_for
    from models import MockJAMBQuestion
    from utils.mock_jamb_sitting import jamb_usable
    counts = dict(db.session.query(MockJAMBQuestion.section, func.count(MockJAMBQuestion.id))
                  .filter(MockJAMBQuestion.subject_id == subject.id,
                          MockJAMBQuestion.mock_exam_id.is_(None),
                          jamb_usable(MockJAMBQuestion))       # what a JAMB mock can draw
                  .group_by(MockJAMBQuestion.section).all())
    bp = {s['section']: s['count'] for s in blueprint_for(subject.name)['sections']}
    rows = []
    for s in sections_for(subject.name):
        have = counts.get(s['section'], 0)
        need = bp.get(s['section'], 0)
        rows.append({'section': s['section'], 'label': s['label'], 'passage': s['passage'],
                     'have': have, 'need': need, 'short': need > 0 and have < need})
    untagged = counts.get(None, 0) + counts.get('', 0)
    return {'rows': rows, 'total': sum(counts.values()), 'untagged': untagged,
            'need': sum(bp.values())}


@mock_jamb_bp.context_processor
def _coded_label_helper():
    """``qlabel(q)`` -> (topic, sub-topic) to show for a question: its coded
    syllabus names (or "Not yet coded" in a coded subject); a Novel question
    keeps its book title."""
    def qlabel(q):
        if (q.section or '') == 'novel':
            return q.topic, q.subtopic
        from utils.coded_topics import label_maps, label
        maps, coded = label_maps({q.subject_id})
        return label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
    return {'qlabel': qlabel}


def _has_coded(subject_id):
    """Does this subject have an imported, coded syllabus?"""
    from models import MockJAMBSyllabus
    return bool(subject_id) and MockJAMBSyllabus.query.filter_by(subject_id=subject_id).first() is not None


def _coded_only(subject):
    """Refuse a keyword/free-text tagger for a subject with a coded syllabus:
    its questions are tagged by syllabus code (AI retag), not by keywords."""
    if subject and _has_coded(subject.id):
        flash(f'{subject.name} has a coded syllabus, so its questions are tagged by syllabus code. '
              f'Use AI retag on the Syllabus page instead.', 'info')
        return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject.id))
    return None


def _mj_topic_tree(subject_id):
    """Topic / sub-topic picker for Mock JAMB authoring: the subject's coded
    syllabus (JAMB's own topic and item names) when one is imported, else the
    school's CBT topic list."""
    from utils.coded_topics import coded_tree
    tree = coded_tree(subject_id)
    if tree:
        return tree
    from routes.cbt import _subject_topic_tree
    return _subject_topic_tree(subject_id)


def _bank_filter_options(subject_id):
    """Distinct topics / sub-topics / years / exam bodies present in a subject's
    bank — the option lists that drive the filter drop-downs. Sub-topics are
    grouped by their topic so the picker can narrow as the topic changes."""
    from models import MockJAMBQuestion
    from utils.coded_topics import coded_tree, NOT_CODED
    tree = coded_tree(subject_id)
    if tree:   # the coded syllabus's own topic and item names
        rows = [(t['title'], s['title']) for t in tree for s in t['subtopics']] + \
               [(t['title'], None) for t in tree] + [(NOT_CODED, None)]
    else:
        rows = (db.session.query(MockJAMBQuestion.topic, MockJAMBQuestion.subtopic)
                .filter(MockJAMBQuestion.subject_id == subject_id,
                        MockJAMBQuestion.mock_exam_id.is_(None)).distinct().all())
    topics, subs_by_topic = set(), {}
    for topic, sub in rows:
        t = (topic or '').strip()
        if t:
            topics.add(t)
            if (sub or '').strip():
                subs_by_topic.setdefault(t, set()).add(sub.strip())
    years = sorted({(y or '').strip() for (y,) in db.session.query(MockJAMBQuestion.exam_year)
                    .filter(MockJAMBQuestion.subject_id == subject_id,
                            MockJAMBQuestion.mock_exam_id.is_(None)).distinct().all()
                    if (y or '').strip()}, reverse=True)
    bodies = sorted({(b or '').strip() for (b,) in db.session.query(MockJAMBQuestion.exam_body)
                     .filter(MockJAMBQuestion.subject_id == subject_id,
                             MockJAMBQuestion.mock_exam_id.is_(None)).distinct().all()
                     if (b or '').strip()})
    return {
        'topics': ([t['title'] for t in tree] + [NOT_CODED]) if tree else sorted(topics, key=str.lower),
        'subtopics_by_topic': {t: sorted(v, key=str.lower) for t, v in subs_by_topic.items()},
        'all_subtopics': sorted({s for v in subs_by_topic.values() for s in v}, key=str.lower),
        'years': years, 'exam_bodies': bodies,
    }


def _bank_filter_args(src):
    """The bank list's filters from request args (or a form): section, topic,
    sub-topic, year, exam body, question type and search text."""
    g = lambda k: (src.get(k) or '').strip() or None
    qtype = g('qtype')
    return {'section': g('section'), 'topic': g('topic'), 'subtopic': g('subtopic'),
            'year': g('year'), 'body': g('exam_body'),
            'qtype': qtype if qtype in ('objective', 'theory') else None, 'q': g('q'),
            'ai': g('ai') if g('ai') in AI_CHECK_FILTERS else None}


# the bank's "AI check" filter: value -> label
AI_CHECK_FILTERS = {'none': 'Not checked by AI', 'agree': 'AI agrees', 'differ': 'AI says another answer',
                    'unsure': 'AI unsure', 'kept': 'Key confirmed after a check'}


def _bank_query_filter(subject_id, section=None, topic=None, subtopic=None, year=None,
                       body=None, qtype=None, q=None, ai=None):
    """A function applying the bank list's filters to a MockJAMBQuestion query —
    shared by the page and by 'delete everything matching these filters', so
    both always mean the same questions."""
    from utils.coded_topics import label_maps, codes_matching, NOT_CODED
    coded_filter = subject_id in label_maps({subject_id})[1]
    from utils import english_revision as _er
    english_topic = not subtopic and _er.handles(subject_id, topic)   # Vowels, Synonyms, Novel · Chapter 3 …

    def _apply(query):
        if section:
            query = query.filter(MockJAMBQuestion.section == section)
        if english_topic:
            query = _er.filter_query(subject_id, topic, query)
        elif coded_filter and (topic or subtopic):
            if topic == NOT_CODED:
                query = query.filter((MockJAMBQuestion.syllabus_item_code.is_(None))
                                     | (MockJAMBQuestion.syllabus_item_code == ''))
            else:
                codes = codes_matching(subject_id, topic, subtopic) or ['__none__']
                query = query.filter(MockJAMBQuestion.syllabus_item_code.in_(codes))
        else:
            if topic:
                query = query.filter(MockJAMBQuestion.topic == topic)
            if subtopic:
                query = query.filter(MockJAMBQuestion.subtopic == subtopic)
        if year:
            query = query.filter(MockJAMBQuestion.exam_year == year)
        if body:
            query = query.filter(MockJAMBQuestion.exam_body == body)
        if qtype == 'theory':
            query = query.filter(MockJAMBQuestion.question_type == 'theory')
        elif qtype == 'objective':
            query = query.filter((MockJAMBQuestion.question_type.is_(None))
                                 | (MockJAMBQuestion.question_type != 'theory'))
        if q:
            query = query.filter(MockJAMBQuestion.question_text.ilike(f'%{q}%'))
        if ai == 'none':
            query = query.filter(MockJAMBQuestion.ai_answer_check.is_(None))
        elif ai in AI_CHECK_FILTERS:
            query = query.filter(MockJAMBQuestion.ai_answer_check == ai)
        return query
    return _apply


def _ai_batch_state(subject_id):
    try:
        from utils.answer_ai_batch import state
        return state(subject_id) if subject_id else None
    except Exception:
        db.session.rollback()
        return None


def _jobs_on():
    from utils import jobs
    try:
        return jobs.async_enabled()
    except Exception:
        return False


def _has_theory(subject_id):
    """Does this subject's bank hold any theory questions (shows the Type filter)?"""
    if not subject_id:
        return False
    return db.session.query(MockJAMBQuestion.id).filter(
        MockJAMBQuestion.subject_id == subject_id, MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.question_type == 'theory').first() is not None


@mock_jamb_bp.route('/bank')
@login_required
def bank():
    """Central question bank: author section-tagged questions & passages per
    subject that every mock draws from by the JAMB blueprint."""
    from routes.cbt import _subject_topic_tree
    from utils.jamb_blueprint import sections_for
    req_sid = request.args.get('subject_id', type=int)
    subjects, subjects_limited = _sss3_subjects(req_sid)
    subject_id = req_sid or _default_subject_id(subjects)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    section = (request.args.get('section') or '').strip() or None

    q_search = (request.args.get('q') or '').strip()
    # extra bank filters (all optional): topic, sub-topic, past-question year, exam body
    f_topic = (request.args.get('topic') or '').strip() or None
    f_subtopic = (request.args.get('subtopic') or '').strip() or None
    f_year = (request.args.get('year') or '').strip() or None
    f_body = (request.args.get('exam_body') or '').strip() or None
    f_type = (request.args.get('qtype') or '').strip()
    f_type = f_type if f_type in ('objective', 'theory') else None
    f_ai = (request.args.get('ai') or '').strip()
    f_ai = f_ai if f_ai in AI_CHECK_FILTERS else None
    page = max(1, request.args.get('page', 1, type=int))
    passages, standalone, coverage, sections = [], [], None, []
    pagination = pager = None
    passage_total = 0
    filtered_total = 0
    filter_options = None
    if subject:
        sections = sections_for(subject.name)
        coverage = _bank_coverage(subject)
        filter_options = _bank_filter_options(subject_id)
        _apply = _bank_query_filter(subject_id, section=section, topic=f_topic, subtopic=f_subtopic,
                                    year=f_year, body=f_body, qtype=f_type, q=q_search, ai=f_ai)

        # Paging keeps every page small (fast on slow networks): 20 questions
        # a page. Passage subjects (English) page their passages too: 4 a page
        # in a passage section, or 2 passages + 10 stand-alone questions when
        # all sections show together (one page number drives both lists).
        passage_secs = {s['section'] for s in sections if s.get('passage')}
        if not passage_secs:
            p_per, s_per = 0, 20
        elif section in passage_secs:
            p_per, s_per = 4, 20
        elif section:
            p_per, s_per = 0, 20
        else:
            p_per, s_per = 2, 10
        q_filtered = bool(f_topic or f_subtopic or f_year or f_body or f_type or q_search or f_ai)
        if p_per:
            pq = MockJAMBPassage.query.filter_by(subject_id=subject_id).filter(
                MockJAMBPassage.mock_exam_id.is_(None))
            if section:
                pq = pq.filter(MockJAMBPassage.section == section)
            if q_filtered:
                # only passages that still have matching questions
                hit = _apply(MockJAMBQuestion.query.filter(
                    MockJAMBQuestion.subject_id == subject_id,
                    MockJAMBQuestion.passage_id.isnot(None))).with_entities(MockJAMBQuestion.passage_id)
                pq = pq.filter(MockJAMBPassage.id.in_(hit))
            ppag = pq.order_by(MockJAMBPassage.section, MockJAMBPassage.order,
                               MockJAMBPassage.id).paginate(page=page, per_page=p_per, error_out=False)
            passage_total = ppag.total
            prows = ppag.items
            by_p = {p.id: [] for p in prows}
            if prows:
                # one query for every question of this page's passages (not one per passage)
                for q in _apply(MockJAMBQuestion.query.filter(
                        MockJAMBQuestion.passage_id.in_(list(by_p)))).order_by(
                        MockJAMBQuestion.order, MockJAMBQuestion.id).all():
                    by_p[q.passage_id].append(q)
            passages = [{'p': p, 'questions': by_p[p.id]} for p in prows]
        sq = _apply(MockJAMBQuestion.query.filter_by(
            subject_id=subject_id, passage_id=None).filter(
            MockJAMBQuestion.mock_exam_id.is_(None)))
        sq = sq.order_by(MockJAMBQuestion.section, MockJAMBQuestion.order,
                         MockJAMBQuestion.id)
        pagination = sq.paginate(page=page, per_page=s_per, error_out=False)
        standalone = pagination.items
        if q_filtered or section:
            # everything these filters match (stand-alone + passage questions), for
            # "Delete all N matching these filters"
            filtered_total = pagination.total + _apply(MockJAMBQuestion.query.filter(
                MockJAMBQuestion.subject_id == subject_id, MockJAMBQuestion.mock_exam_id.is_(None),
                MockJAMBQuestion.passage_id.isnot(None))).count()
        pages = max(pagination.pages or 0,
                    ((passage_total + p_per - 1) // p_per) if p_per else 0, 1)
        pager = {'page': min(page, pages), 'pages': pages,
                 'prev': page - 1 if page > 1 else None,
                 'next': page + 1 if page < pages else None}
    from utils.myschool import on_jamb
    jamb_ok_ids = {s.id for s in subjects if on_jamb(s.name)}
    from utils import mock_figures
    mock_figures.sync_soon()
    external_images = mock_figures.external_count()
    needs_image_count = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.needs_image.is_(True)).count()
    # per-subject provenance breakdown for the bulk-delete panel
    bank_sources, bank_untagged = [], 0
    if subject:
        src_rows = (db.session.query(MockJAMBQuestion.source, func.count(MockJAMBQuestion.id))
                    .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                            MockJAMBQuestion.subject_id == subject_id,
                            MockJAMBQuestion.passage_id.is_(None))
                    .group_by(MockJAMBQuestion.source).all())
        bank_sources = [{'source': s or '', 'label': (s or 'unknown'), 'count': n}
                        for s, n in sorted(src_rows, key=lambda r: -r[1])]
        bank_untagged = (MockJAMBQuestion.query
                         .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                                 MockJAMBQuestion.subject_id == subject_id,
                                 MockJAMBQuestion.passage_id.is_(None),
                                 (MockJAMBQuestion.topic.is_(None)) | (MockJAMBQuestion.topic == '')).count())
    subject_counts = dict(db.session.query(MockJAMBQuestion.subject_id, func.count(MockJAMBQuestion.id))
                          .filter(MockJAMBQuestion.mock_exam_id.is_(None))
                          .group_by(MockJAMBQuestion.subject_id).all())
    from utils.cbt_symbols import editor_config as _mx_config
    return render_template('mock_jamb/bank.html', subjects=subjects, subject=subject,
                           math_editor=_mx_config(subject.name if subject else ''),
                           src_link=mock_figures.source_link, subjects_limited=subjects_limited,
                           needs_image_count=needs_image_count, subject_counts=subject_counts,
                           external_images=external_images,
                           subject_id=subject_id, section=section, sections=sections,
                           passages=passages, standalone=standalone, coverage=coverage,
                           pagination=pagination, pager=pager, passage_total=passage_total,
                           filtered_total=filtered_total, harvest_on_server=_jobs_on(),
                           q_search=q_search, jamb_ok_ids=jamb_ok_ids,
                           topic_tree=_mj_topic_tree(subject_id),
                           filter_options=filter_options,
                           f_topic=f_topic, f_subtopic=f_subtopic, f_year=f_year, f_body=f_body,
                           f_type=f_type, has_theory=_has_theory(subject_id),
                           f_ai=f_ai, ai_filters=AI_CHECK_FILTERS,
                           ai_batch=_ai_batch_state(subject_id), ai_batch_ok=_jobs_on(),
                           calc=calc_info(subject_id), theory=theory_info(subject_id),
                           has_passage_sections=any(s['passage'] for s in sections),
                           novel_section=any(s['section'] == 'novel' for s in sections),
                           novel_cards=(_novel_choices()[0] if section == 'novel' else []),
                           novel_untagged=(_novel_untagged() if section == 'novel' else (0, None)),
                           syllabus_url=(None if _has_coded(subject_id) else url_for('cbt.syllabus', subject_id=subject_id or '')),
                           coded_syllabus_url=url_for('mock_jamb.bank_syllabus', subject_id=subject_id or ''),
                           analytics_url=url_for('mock_jamb.bank_analytics', subject_id=subject_id or ''),
                           index_url=url_for('mock_jamb.index'),
                           bank_untagged=bank_untagged, bank_sources=bank_sources,
                           **_bank_app_extras(standalone, passages))


def _bank_app_extras(standalone, passages):
    """For the staff app, which can't call the template helpers: each shown
    question's topic label and myschool.ng link, and each passage's kind."""
    from utils import mock_figures
    ql = _coded_label_helper()['qlabel']
    qs = list(standalone or []) + [q for x in (passages or []) for q in x['questions']]
    labels, sources, exact = {}, {}, {}
    for q in qs:
        t = ql(q) or ()
        if t and t[0]:
            labels[q.id] = t[0] + (' › ' + t[1] if len(t) > 1 and t[1] else '')
        if q.needs_image or (q.source or '') == 'myschool':
            url, ok = mock_figures.source_link(q)
            if url:
                sources[q.id], exact[q.id] = url, bool(ok)
    return {'labels': labels, 'sources': sources, 'source_exact': exact,
            'passage_kinds': {x['p'].id: x['p'].kind_label for x in (passages or [])}}


def _syllabus_tree(subject_id):
    """The stored coded syllabus for a subject as a nested list for display:
    [{code,name,count, topics:[{code,name, items:[{code,name}]}]}]."""
    from models import MockJAMBSyllabus, MockJAMBSyllabusNode
    syll = MockJAMBSyllabus.query.filter_by(subject_id=subject_id).first()
    if not syll:
        return None, None
    nodes = (MockJAMBSyllabusNode.query.filter_by(syllabus_id=syll.id)
             .order_by(MockJAMBSyllabusNode.sort_order, MockJAMBSyllabusNode.code).all())
    by_parent = {}
    for n in nodes:
        by_parent.setdefault(n.parent_id, []).append(n)

    def kids(pid, kind):
        return [n for n in by_parent.get(pid, []) if n.kind == kind]

    tree = []
    for sec in kids(None, 'section'):
        tree.append({
            'code': sec.code, 'name': sec.name, 'count': sec.question_count,
            'topics': [{
                'code': t.code, 'name': t.name,
                'items': [{'code': it.code, 'name': it.name} for it in kids(t.id, 'item')],
            } for t in kids(sec.id, 'topic')],
        })
    return syll, tree


def _bundled_syllabi():
    """Syllabus JSON files shipped in the repo (data, not code) that an admin can
    one-click import: {slug: {label, path}}."""
    base = os.path.join(current_app.root_path, 'data', 'jamb_syllabi')
    out = {}
    try:
        for fn in sorted(os.listdir(base)):
            if fn.endswith('.json'):
                out[fn[:-5]] = {'label': fn[:-5].replace('_', ' ').title(),
                                'path': os.path.join(base, fn)}
    except OSError:
        pass
    return out


def _match_subject(name):
    """Find the tenant's Subject row whose name matches an imported syllabus's
    subject, tolerant of the usual Nigerian exam aliases (Maths/Mathematics …)."""
    from utils.jamb_blueprint import norm_subject
    key = norm_subject(name)
    for s in _mock_subjects():
        if norm_subject(s.name) == key:
            return s
    return None


@mock_jamb_bp.route('/bank/syllabus')
@login_required
def bank_syllabus():
    """Coded-syllabus manager: view a subject's imported syllabus (stable codes)
    and import/replace it from JSON or CSV."""
    import json as _json
    req_sid = request.args.get('subject_id', type=int)
    subjects, subjects_limited = _sss3_subjects(req_sid)
    subject_id = req_sid or _default_subject_id(subjects)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    syll, tree = _syllabus_tree(subject_id) if subject_id else (None, None)
    if syll and subject is not None:
        try:            # an earlier bundled default left unchanged: save the current one
            from utils.syllabus_sections import sync_blueprint
            sync_blueprint(subject)
        except Exception:
            db.session.rollback()
    blueprint = []
    if syll and syll.blueprint:
        try:
            blueprint = _json.loads(syll.blueprint)
        except (ValueError, TypeError):
            blueprint = []
    # Each bundled file labelled with the subject it will import into.
    bundled = _bundled_syllabi()
    for slug, b in bundled.items():
        try:
            with open(b['path'], encoding='utf-8') as fh:
                b['target'] = (_json.load(fh) or {}).get('subject') or b['label']
        except (OSError, ValueError):
            b['target'] = b['label']
    # Retag context: available years, whether an Anthropic key is set, and how
    # many stand-alone questions are already coded.
    years, tagged_count, total_q, key_set = [], 0, 0, False
    year_cov = {}
    from sqlalchemy import case
    if subject_id:
        yr = (db.session.query(MockJAMBQuestion.exam_year)
              .filter(MockJAMBQuestion.subject_id == subject_id,
                      MockJAMBQuestion.mock_exam_id.is_(None),
                      MockJAMBQuestion.exam_year.isnot(None), MockJAMBQuestion.exam_year != '')
              .distinct().all())
        years = sorted({y[0] for y in yr}, reverse=True)
        # per-year coding progress over the questions the AI retag works on
        # (stand-alone, not Novel): {year: {'coded': n, 'total': n}}
        coded_expr = func.sum(case(((MockJAMBQuestion.syllabus_item_code.isnot(None))
                                    & (MockJAMBQuestion.syllabus_item_code != ''), 1), else_=0))
        for y, n, c in (db.session.query(MockJAMBQuestion.exam_year, func.count(MockJAMBQuestion.id), coded_expr)
                        .filter(MockJAMBQuestion.subject_id == subject_id,
                                MockJAMBQuestion.mock_exam_id.is_(None),
                                MockJAMBQuestion.passage_id.is_(None),
                                (MockJAMBQuestion.section.is_(None)) | (MockJAMBQuestion.section != 'novel'),
                                MockJAMBQuestion.exam_year.isnot(None), MockJAMBQuestion.exam_year != '')
                        .group_by(MockJAMBQuestion.exam_year).all()):
            year_cov[y] = {'coded': int(c or 0), 'total': int(n or 0)}
        base = MockJAMBQuestion.query.filter(
            MockJAMBQuestion.subject_id == subject_id,
            MockJAMBQuestion.mock_exam_id.is_(None),
            MockJAMBQuestion.passage_id.is_(None))
        total_q = base.count()
        tagged_count = base.filter(MockJAMBQuestion.syllabus_item_code.isnot(None),
                                   MockJAMBQuestion.syllabus_item_code != '').count()
        try:
            from utils.waec_ocr import _vision_config
            key_set = _vision_config().get('has_key', False)
        except Exception:
            key_set = False
    # How many banked questions sit on each code, rolled up to topics and
    # sections, so the tree shows where the bank is thin.
    cover = {'items': 0, 'covered': 0}
    if tree and subject_id:
        counts = dict(db.session.query(MockJAMBQuestion.syllabus_item_code, func.count(MockJAMBQuestion.id))
                      .filter(MockJAMBQuestion.subject_id == subject_id,
                              MockJAMBQuestion.mock_exam_id.is_(None),
                              MockJAMBQuestion.syllabus_item_code.isnot(None))
                      .group_by(MockJAMBQuestion.syllabus_item_code).all())
        for sec in tree:
            sec_n = counts.get(sec.get('code'), 0)
            for t in sec.get('topics') or []:
                t_n = counts.get(t.get('code'), 0)
                for it in t.get('items') or []:
                    it['banked'] = counts.get(it.get('code'), 0)
                    t_n += it['banked']
                    cover['items'] += 1
                    cover['covered'] += 1 if it['banked'] else 0
                t['banked'] = t_n
                sec_n += t_n
            sec['banked'] = sec_n
    from utils import jobs as _jobs
    batch_async = _jobs.async_enabled()
    batch_job = None
    if subject_id:
        try:
            from models import BackgroundJob
            batch_job = (BackgroundJob.query
                         .filter(BackgroundJob.kind == 'bank_batch_retag',
                                 BackgroundJob.params.like(f'%"subject_id": {subject_id}%'))
                         .order_by(BackgroundJob.id.desc()).first())
        except Exception:
            batch_job = None
    return render_template('mock_jamb/bank_syllabus.html',
                           subjects=subjects, subject=subject, subject_id=subject_id,
                           syllabus=syll, tree=tree, blueprint=blueprint, bundled=bundled, cover=cover,
                           subjects_limited=subjects_limited,
                           years=years, year_cov=year_cov, tagged_count=tagged_count, total_questions_q=total_q,
                           years_with_q=sum(1 for v in year_cov.values() if v['total']),
                           years_done=sum(1 for v in year_cov.values() if v['total'] and v['coded'] >= v['total']),
                           key_set=key_set, batch_async=batch_async, batch_job=batch_job,
                           batch_job_in_progress=_batch_job_in_progress(batch_job),
                           batch_view=(_batch_view(batch_job) if batch_job else None),
                           bank_url=url_for('mock_jamb.bank', subject_id=subject_id or ''))


@mock_jamb_bp.route('/bank/syllabus/import', methods=['POST'])
@login_required
@csrf_protect
def bank_syllabus_import():
    """Import a syllabus (pasted text, uploaded file, or a bundled data file) and
    reconcile it into the coded tables for a subject."""
    from utils.jamb_syllabus_import import import_syllabus, parse, SyllabusImportError
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None

    fmt = (request.form.get('format') or 'auto').lower()
    version = (request.form.get('version') or '').strip() or None
    text = None
    bundled = (request.form.get('bundled') or '').strip()
    if bundled:
        b = _bundled_syllabi().get(bundled)
        if not b:
            flash('That bundled syllabus is unavailable.', 'error')
            return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id or ''))
        with open(b['path'], encoding='utf-8') as fh:
            text = fh.read()
        fmt = 'json'
        # A bundled file prefers the subject IT declares (e.g. the Mathematics
        # file -> the Mathematics subject) so clicking "Mathematics" can't land
        # on Accounting. But schools rename subjects (Accounting for "Principles
        # of Accounts", Digital Technologies for "Computer Studies"), so when the
        # declared subject has no match here, fall back to the SELECTED subject.
        try:
            declared = parse(text, fmt='json').get('subject')
        except SyllabusImportError:
            declared = None
        matched = _match_subject(declared) if declared else None
        if matched is not None:
            subject = matched
            subject_id = subject.id
        elif subject is None:
            flash(f'No subject named "{declared}" exists here. Select the subject '
                  f'to import it into, then click the bundled button again.', 'error')
            return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id or ''))
        else:
            flash(f'No subject named "{declared}" here — imported into the selected '
                  f'subject "{subject.name}" instead.', 'warning')

    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus'))

    if text is None and request.files.get('file') and request.files['file'].filename:
        f = request.files['file']
        text = f.read().decode('utf-8', 'replace')
        if fmt == 'auto':
            fmt = 'csv' if f.filename.lower().endswith('.csv') else 'json'
    if text is None:
        text = request.form.get('text') or ''
    if not text.strip():
        flash('Paste a syllabus, upload a file, or choose a bundled one.', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))

    try:
        diff = import_syllabus(subject, text, fmt=fmt, version=version)
    except SyllabusImportError as e:
        db.session.rollback()
        flash(f'Import failed: {e}', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))

    flash(f"Syllabus imported for {subject.name}: "
          f"{len(diff['added'])} added, {len(diff['renamed'])} renamed, "
          f"{len(diff['removed'])} removed "
          f"({diff['sections']} sections, {diff['topics']} topics, {diff['items']} items).",
          'success')
    return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))


@mock_jamb_bp.route('/bank/syllabus/clear', methods=['POST'])
@login_required
@csrf_protect
def bank_syllabus_clear():
    """Remove a subject's imported syllabus entirely (its nodes cascade). Bank
    questions and their draw blueprint are untouched — only the coded syllabus
    tree is deleted, so it can be re-imported cleanly."""
    from models import MockJAMBSyllabus
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    syll = MockJAMBSyllabus.query.filter_by(subject_id=subject_id).first() if subject_id else None
    if not syll:
        flash('No syllabus to clear for this subject.', 'warning')
        return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id or ''))
    db.session.delete(syll)            # nodes cascade via the relationship
    db.session.commit()
    flash(f'Syllabus cleared for {subject.name if subject else "the subject"}.', 'success')
    return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id or ''))



def _years_label(years):
    """'2025', '2024 & 2025', or '2021–2026 (4 years)' for flash messages."""
    years = list(years or [])
    if not years:
        return ''
    if len(years) <= 2:
        return ' & '.join(years)
    return f'{years[0]}–{years[-1]} ({len(years)} years)'

@mock_jamb_bp.route('/bank/syllabus/retag', methods=['POST'])
@login_required
@csrf_protect
def bank_syllabus_retag():
    """AI-retag a subject's bank questions to its CODED syllabus items, using the
    Anthropic key in Settings. The model may only pick from the imported syllabus
    codes — it can never invent one."""
    from utils.mock_bank_coded_retag import coded_retag
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus'))
    from utils.mock_bank_retag import year_values
    year = year_values(request.form.getlist('year')) or None   # one, several or all years
    exam_body = (request.form.get('exam_body') or '').strip() or None
    mode = 'untagged' if request.form.get('mode') == 'untagged' else 'all'

    res = coded_retag(subject, year=year, exam_body=exam_body, mode=mode,
                      model=(request.form.get('model') or '').strip() or None)
    err = res.get('error')
    scope = ' '.join(filter(None, [exam_body, _years_label(year)]))
    scope = f' ({scope})' if scope else ''
    if err == 'no_key':
        flash('No Anthropic API key is set. Add one under Settings → AI Vision OCR to use AI tagging.', 'error')
    elif err == 'not_installed':
        flash('The "anthropic" package is not installed on the server, so AI tagging is unavailable.', 'error')
    elif err == 'no_syllabus':
        flash(f'Import a coded syllabus for {subject.name} first — the retag classifies against it.', 'error')
    elif res['tagged'] or res['outside']:
        more = (f" {res['total'] - res['scanned']} more remain — run again to continue."
                if res.get('capped') else '')
        outside = f"; {res['outside']} marked outside the syllabus" if res['outside'] else ''
        flash(f"AI classified {res['tagged']} of {res['scanned']} {subject.name}{scope} "
              f"question(s) to a syllabus code{outside}.{more}", 'success')
    elif res['scanned']:
        flash(f"AI reviewed {res['scanned']} {subject.name}{scope} question(s) but set no codes — "
              f"check the key and model under Settings → AI Vision OCR.", 'info')
    else:
        flash(f'No stand-alone {subject.name}{scope} bank questions to tag.', 'info')
    return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))


@mock_jamb_bp.route('/bank/syllabus/batch-retag', methods=['POST'])
@login_required
@csrf_protect
def bank_syllabus_batch_retag():
    """Queue a batch AI-retag (Anthropic Message Batches API — 50% cheaper, async)
    to the coded syllabus. Runs in the background jobs worker."""
    from utils import jobs
    from utils.mock_bank_retag import year_values
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus'))
    if not jobs.async_enabled():
        flash('Batch retag runs in the background — enable the jobs worker '
              '(ASYNC_JOBS / the edusyncra-jobs service) to use it. The inline retag works now.', 'error')
        return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))

    params = {
        'subject_id': subject_id,
        'model': (request.form.get('model') or '').strip(),
        'year': year_values(request.form.getlist('year')) or None,
        'exam_body': (request.form.get('exam_body') or '').strip() or None,
        'force': request.form.get('force') == '1',       # re-tag already-coded too
        'phase': 'submit',
    }
    jobs.enqueue('bank_batch_retag', params)
    scope = 'everything' if params['force'] else 'untagged questions'
    flash(f'Batch retag queued for {subject.name} ({scope}). It runs in the background — '
          f'refresh this page to watch progress; the tagged count updates as results apply.', 'success')
    return redirect(url_for('mock_jamb.bank_syllabus', subject_id=subject_id))


_BATCH_IN_PROGRESS_MARKERS = ('awaiting results', 'processing… (poll', 'Claude is tagging', 'Saving results')


def _batch_job_in_progress(job):
    """True while the batch-retag job chain (submit -> poll -> poll -> ... ->
    apply) is still re-enqueueing itself. Each phase's own row ends 'done', so
    this reads the status *message* set by utils.jobs._handle_bank_batch_retag,
    not job.status -- except 'failed', which always means stopped (e.g. the
    stale-job watchdog reaped it after a worker crash mid-call)."""
    if not job or (job.status or '') == 'failed':
        return False
    if (job.status or '') in ('queued', 'running'):
        return True              # the next check is waiting for / on the worker
    message = job.message or job.status or ''
    return any(marker in message for marker in _BATCH_IN_PROGRESS_MARKERS)


@mock_jamb_bp.route('/bank/syllabus/batch-status')
@login_required
def bank_syllabus_batch_status():
    """Poll target for the auto-refreshing batch-retag status pill. Cheap: one
    indexed lookup, no AI call — the actual Claude batch is only ever checked
    from the jobs worker's own tick, never from a page view."""
    from models import BackgroundJob
    subject_id = request.args.get('subject_id', type=int)
    job = None
    if subject_id:
        job = (BackgroundJob.query
               .filter(BackgroundJob.kind == 'bank_batch_retag',
                       BackgroundJob.params.like(f'%"subject_id": {subject_id}%'))
               .order_by(BackgroundJob.id.desc()).first())
    if not job:
        return jsonify({'found': False})
    return jsonify(_batch_view(job))


def _json_subject(job):
    import json
    try:
        return json.loads(job.params or '{}').get('subject_id')
    except Exception:
        return None


def _batch_view(job):
    """What the progress card shows for the latest batch-retag job row."""
    from models import local_now, BackgroundJob
    shown = job
    if not job.message and (job.status or '') in ('queued', 'running'):
        # this check hasn't run yet: show the last one that reported something
        prev = (BackgroundJob.query.filter(BackgroundJob.kind == job.kind, BackgroundJob.params.like(
                    '%"subject_id": ' + str(_json_subject(job)) + '%'), BackgroundJob.id < job.id,
                    BackgroundJob.message.isnot(None))
                .order_by(BackgroundJob.id.desc()).first())
        shown = prev or job
    msg = shown.message or job.status or ''
    running = _batch_job_in_progress(job)
    if running:
        stage = ('submitted' if 'awaiting results' in msg else
                 'saving' if 'Saving results' in msg else 'tagging')
    else:
        stage = 'done' if msg.startswith('Batch done') else ('failed' if (job.status or '') == 'failed' else 'stopped')
    when = shown.finished_at or shown.started_at or shown.created_at
    ago = int((local_now() - when).total_seconds()) if when else None
    total, progress = shown.total or 0, shown.progress or 0
    detail = (f'{progress:,} of {total:,} questions done' if stage == 'tagging' and total else msg)
    return {'found': True, 'message': msg, 'detail': detail, 'total': total, 'progress': progress,
            'in_progress': running, 'stage': stage, 'checked_ago': ago}


def _uncoded_q(subject_id):
    """Stand-alone, non-Novel bank questions of a subject with no syllabus code
    (the ones the AI retag works on and the analytics show as 'Not yet coded')."""
    return MockJAMBQuestion.query.filter(
        MockJAMBQuestion.subject_id == subject_id,
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.passage_id.is_(None),
        (MockJAMBQuestion.section.is_(None)) | (MockJAMBQuestion.section != 'novel'),
        (MockJAMBQuestion.syllabus_item_code.is_(None)) | (MockJAMBQuestion.syllabus_item_code == ''))


@mock_jamb_bp.route('/bank/uncoded')
@login_required
def bank_uncoded():
    """Every subject's questions still without a syllabus code, in one place:
    tick several and give them a syllabus item together."""
    from models import MockJAMBSyllabus
    from utils.coded_topics import coded_tree
    coded_ids = [s for (s,) in db.session.query(MockJAMBSyllabus.subject_id).all()]
    subjects = (Subject.query.filter(Subject.id.in_(coded_ids or [-1])).order_by(Subject.name).all())
    counts = {}
    if coded_ids:
        for sid, n in (db.session.query(MockJAMBQuestion.subject_id, func.count(MockJAMBQuestion.id))
                       .filter(MockJAMBQuestion.subject_id.in_(coded_ids),
                               MockJAMBQuestion.mock_exam_id.is_(None),
                               MockJAMBQuestion.passage_id.is_(None),
                               (MockJAMBQuestion.section.is_(None)) | (MockJAMBQuestion.section != 'novel'),
                               (MockJAMBQuestion.syllabus_item_code.is_(None))
                               | (MockJAMBQuestion.syllabus_item_code == ''))
                       .group_by(MockJAMBQuestion.subject_id).all()):
            counts[sid] = n
    subject_id = request.args.get('subject_id', type=int)
    if not subject_id or subject_id not in coded_ids:
        subject_id = max(counts, key=counts.get) if counts else (subjects[0].id if subjects else None)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    year = (request.args.get('year') or '').strip() or None
    was = (request.args.get('was') or '').strip() or None
    search = (request.args.get('q') or '').strip()
    page = max(1, request.args.get('page', 1, type=int))
    pagination, years, tree, was_topics = None, [], [], []
    if subject:
        q = _uncoded_q(subject.id)
        years = sorted({(y or '').strip() for (y,) in q.with_entities(MockJAMBQuestion.exam_year).distinct()
                        if (y or '').strip()}, reverse=True)
        # the topic each question was downloaded with: questions sharing one usually
        # belong to the same syllabus item, so they can be coded together
        was_topics = sorted(((t, n) for t, n in q.with_entities(MockJAMBQuestion.topic, func.count(MockJAMBQuestion.id))
                             .group_by(MockJAMBQuestion.topic).all() if (t or '').strip()),
                            key=lambda x: (-x[1], x[0].lower()))
        if year:
            q = q.filter(MockJAMBQuestion.exam_year == year)
        if was:
            q = q.filter(MockJAMBQuestion.topic == was)
        if search:
            q = q.filter(MockJAMBQuestion.question_text.ilike(like_term(search), escape='\\'))
        pagination = q.order_by(MockJAMBQuestion.exam_year.desc(), MockJAMBQuestion.id).paginate(
            page=page, per_page=20, error_out=False)
        tree = coded_tree(subject.id)
    return render_template('mock_jamb/bank_uncoded.html', subjects=subjects, counts=counts,
                           subject=subject, subject_id=subject_id, year=year, years=years, search=search,
                           was=was, was_topics=was_topics,
                           pagination=pagination, questions=(pagination.items if pagination else []),
                           tree=tree, total_uncoded=sum(counts.values()))


@mock_jamb_bp.route('/bank/uncoded/assign', methods=['POST'])
@login_required
@csrf_protect
def bank_uncoded_assign():
    """Give the ticked questions one syllabus item: its code, its topic names
    and (by the usual rules) its paper section."""
    from utils.mock_bank_coded_retag import coded_nodes, place_section
    from utils.coded_topics import label_maps
    from utils.jamb_blueprint import sections_for
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    back = url_for('mock_jamb.bank_uncoded', subject_id=subject_id or '',
                   year=request.form.get('year') or None, q=request.form.get('q') or None,
                   was=request.form.get('was') or None,
                   page=request.form.get('page') or None)
    code = (request.form.get('code') or '').strip()
    ids = [int(x) for x in request.form.getlist('ids') if str(x).isdigit()]
    if not subject or not ids or not code:
        flash('Tick at least one question and choose a syllabus item.', 'error')
        return redirect(back)
    by_code, _s = coded_nodes(subject.id)
    node = by_code.get(code)
    if node is None:
        flash('That syllabus item is not in this subject\'s syllabus.', 'error')
        return redirect(back)
    by_id = {n.id: n for n in by_code.values()}
    valid = {x['section'] for x in sections_for(subject.name)}
    topic, item = label_maps({subject.id})[0].get(subject.id, {}).get(code, (node.name, None))
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids),
                                         MockJAMBQuestion.subject_id == subject.id,
                                         MockJAMBQuestion.mock_exam_id.is_(None)).all()
    for q in rows:
        q.syllabus_item_code = code
        q.topic = (topic or '')[:100] or None
        q.subtopic = (item or '')[:120] or None
        place_section(q, subject.name, node, by_id, valid)
    db.session.commit()
    flash(f'Coded {len(rows)} {subject.name} question{"" if len(rows) == 1 else "s"} as '
          f'{topic}{" › " + item if item else ""}.', 'success')
    return redirect(back)


@mock_jamb_bp.route('/bank/analytics')
@login_required
def bank_analytics():
    """Per-subject breakdown of the question bank: how questions distribute across
    topics, sub-topics, years and exam bodies, plus the cold/never-tested syllabus
    areas — so teachers can see what to focus students on."""
    from utils.mock_bank_analytics import subject_breakdown
    req_sid = request.args.get('subject_id', type=int)
    subjects, subjects_limited = _sss3_subjects(req_sid)
    subject_id = req_sid or _default_subject_id(subjects)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    data = subject_breakdown(subject) if subject else None
    # Past-question years present in this subject's bank, for the tag-scope picker.
    years = []
    if subject_id:
        years = sorted({(y or '').strip() for (y,) in db.session.query(MockJAMBQuestion.exam_year)
                        .filter(MockJAMBQuestion.subject_id == subject_id,
                                MockJAMBQuestion.mock_exam_id.is_(None),
                                MockJAMBQuestion.exam_year.isnot(None)).distinct().all()
                        if (y or '').strip()}, reverse=True)
    try:
        from utils.waec_ocr import _vision_config
        _vc = _vision_config()
        ai_ready = bool(_vc['installed'] and _vc['has_key'])
    except Exception:
        ai_ready = False
    # Local (offline) tagger: package present, and the latest run for this subject.
    try:
        from utils.mock_bank_local_tag import available as _local_available
        local_ready = _local_available()
    except Exception:
        local_ready = False
    local_job = None
    if subject_id:
        try:
            from models import BackgroundJob
            local_job = (BackgroundJob.query
                         .filter(BackgroundJob.kind == 'bank_local_tag',
                                 BackgroundJob.params.like(f'%"subject_id": {subject_id}%'))
                         .order_by(BackgroundJob.id.desc()).first())
        except Exception:
            local_job = None
    subject_counts = dict(db.session.query(MockJAMBQuestion.subject_id, func.count(MockJAMBQuestion.id))
                          .filter(MockJAMBQuestion.mock_exam_id.is_(None))
                          .group_by(MockJAMBQuestion.subject_id).all())
    return render_template('mock_jamb/bank_analytics.html', subjects=subjects,
                           subject_counts=subject_counts, subjects_limited=subjects_limited,
                           subject=subject, subject_id=subject_id, data=data, years=years,
                           ai_ready=ai_ready, local_ready=local_ready, local_job=local_job,
                           bank_url=url_for('mock_jamb.bank', subject_id=subject_id or ''),
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/bank/retag', methods=['POST'])
@login_required
def bank_retag():
    """Auto-tag / re-tag a subject's bank questions with the keyword classifier.
    ``mode=all`` re-classifies already-tagged questions too (upgrading them with
    improved keywords); ``ensure_section`` makes still-unmatched questions drawable."""
    from utils.mock_bank_retag import retag_untagged
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_analytics'))
    stop = _coded_only(subject)
    if stop:
        return stop
    mode = 'all' if request.form.get('mode') == 'all' else 'untagged'
    ensure_section = bool(request.form.get('ensure_section'))
    year = (request.form.get('year') or '').strip() or None
    res = retag_untagged(subject, mode=mode, ensure_section=ensure_section, year=year)
    verb = 'Re-classified' if mode == 'all' else 'Auto-tagged'
    if res['topic_set'] or res['section_ensured']:
        parts = []
        if res['topic_set']:
            parts.append(f"{verb} {res['topic_set']} question(s)")
        if res['section_set']:
            parts.append(f"{res['section_set']} got a section from the match")
        if res['section_ensured']:
            parts.append(f"{res['section_ensured']} unmatched made drawable")
        msg = ' · '.join(parts) + f" in {subject.name}."
        if res['still_untagged'] and not ensure_section:
            msg += (f" {res['still_untagged']} still have no topic (notation-only, figure-only "
                    f"or out-of-syllabus) — tick 'make drawable' or tag them by hand.")
        flash(msg, 'success')
    else:
        flash(f"No {subject.name} question matched the syllabus keywords — nothing changed.", 'info')
    return redirect(url_for('mock_jamb.bank_analytics', subject_id=subject_id))


@mock_jamb_bp.route('/bank/ai-retag', methods=['POST'])
@login_required
def bank_ai_retag():
    """Tag a subject's bank questions with AI, using the Anthropic key linked in
    Settings → OCR. Assigns each question a real JAMB-syllabus topic (never an
    invented one), across the whole subject or one past-question year."""
    from utils.mock_bank_ai_retag import ai_retag
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_analytics'))
    year = (request.form.get('year') or '').strip() or None
    res = ai_retag(subject, year=year)
    err = res.get('error')
    scope = f' ({year})' if year else ''
    if err == 'no_key':
        flash('No Anthropic API key is set. Add one under Settings → OCR to use AI tagging.', 'error')
    elif err == 'not_installed':
        flash('The "anthropic" package is not installed on the server, so AI tagging is unavailable.', 'error')
    elif err == 'no_syllabus':
        flash(f'No JAMB syllabus is available for {subject.name}, so AI tagging has no topics to assign.', 'error')
    elif res['topic_set']:
        more = (f" {res['total'] - res['scanned']} more remain — run again"
                f"{' or pick a year' if not year else ''} to continue." if res.get('capped') else '')
        flash(f"AI tagged {res['topic_set']} of {res['scanned']} {subject.name}{scope} "
              f"question(s) with a syllabus topic.{more}", 'success')
    elif res['scanned']:
        flash(f"AI reviewed {res['scanned']} {subject.name}{scope} question(s) but set no topics — "
              f"check the key and model under Settings → OCR.", 'info')
    else:
        flash(f'No stand-alone {subject.name}{scope} bank questions to tag.', 'info')
    return redirect(url_for('mock_jamb.bank_analytics', subject_id=subject_id))


@mock_jamb_bp.route('/bank/local-tag', methods=['POST'])
@login_required
def bank_local_tag():
    """Queue local (offline, no-key) embedding-based topic + sub-topic tagging.
    It runs in the background jobs worker (loads a model) — never inline in a web
    request, so torch stays out of the web workers."""
    from utils.mock_bank_local_tag import available
    from utils import jobs
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Pick a subject first.', 'error')
        return redirect(url_for('mock_jamb.bank_analytics'))
    stop = _coded_only(subject)
    if stop:
        return stop
    if not available():
        flash('Local tagging needs the "sentence-transformers" package installed on the server.', 'error')
        return redirect(url_for('mock_jamb.bank_analytics', subject_id=subject_id))
    if not jobs.async_enabled():
        flash('Local tagging runs in the background — enable the jobs worker '
              '(ASYNC_JOBS / the edusyncra-jobs service) to use it.', 'error')
        return redirect(url_for('mock_jamb.bank_analytics', subject_id=subject_id))
    year = (request.form.get('year') or '').strip() or None
    mode = 'all' if request.form.get('mode') == 'all' else 'untagged'
    jobs.enqueue('bank_local_tag', {'subject_id': subject_id, 'mode': mode, 'year': year})
    flash(f'Local tagging of {subject.name} started in the background — questions get tagged '
          f'as it runs. The first full run can take a while; refresh to see progress.', 'success')
    return redirect(url_for('mock_jamb.bank_analytics', subject_id=subject_id))


def _valid_section(subject, section):
    from utils.jamb_blueprint import sections_for
    keys = {s['section'] for s in sections_for(subject.name)}
    return section if section in keys else None


@mock_jamb_bp.route('/bank/passage/add', methods=['POST'])
@login_required
@csrf_protect
def bank_add_passage():
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(_bank_url(subject_id))
    kind = (request.form.get('kind') or 'comprehension').strip()
    if kind not in MockJAMBPassage.KINDS:
        kind = 'comprehension'
    section = _valid_section(subject, (request.form.get('section') or '').strip())
    body = (request.form.get('body') or '').strip()
    if not body:
        flash('The passage text is required.', 'error')
        return redirect(_bank_url(subject_id))
    nextord = (db.session.query(func.coalesce(func.max(MockJAMBPassage.order), 0))
               .filter(MockJAMBPassage.mock_exam_id.is_(None),
                       MockJAMBPassage.subject_id == subject_id).scalar()) + 1
    db.session.add(MockJAMBPassage(
        mock_exam_id=None, subject_id=subject_id, kind=kind, section=section,
        title=(request.form.get('title') or '').strip() or None, body=body,
        image_url=_save_mock_image(request.files.get('image')), order=nextord))
    db.session.commit()
    flash('Passage added to the bank — now add its questions.', 'success')
    return redirect(_bank_url(subject_id, section))


@mock_jamb_bp.route('/bank/passage/<int:passage_id>/edit', methods=['POST'])
@login_required
@csrf_protect
def bank_edit_passage(passage_id):
    p = db.get_or_404(MockJAMBPassage, passage_id)
    if p.mock_exam_id is not None:
        flash('Not a bank passage.', 'error')
        return redirect(_bank_url(p.subject_id))
    p.title = (request.form.get('title') or '').strip() or None
    if (request.form.get('body') or '').strip():
        p.body = request.form.get('body').strip()
    kind = (request.form.get('kind') or '').strip()
    if kind in MockJAMBPassage.KINDS:
        p.kind = kind
    subject = db.session.get(Subject, p.subject_id)
    sec = _valid_section(subject, (request.form.get('section') or '').strip())
    if sec:
        p.section = sec
    img = _save_mock_image(request.files.get('image'))
    if img:
        p.image_url = img
    db.session.commit()
    flash('Passage updated.', 'success')
    return redirect(_bank_url(p.subject_id, p.section))


@mock_jamb_bp.route('/bank/passage/<int:passage_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def bank_delete_passage(passage_id):
    p = db.get_or_404(MockJAMBPassage, passage_id)
    if p.mock_exam_id is not None:
        flash('Not a bank passage.', 'error')
        return redirect(_bank_url(p.subject_id))
    sid = p.subject_id
    MockJAMBQuestion.query.filter_by(passage_id=p.id).delete()
    db.session.delete(p)
    db.session.commit()
    flash('Passage and its questions removed from the bank.', 'success')
    return redirect(_bank_url(sid))


def _theory_follow(questions):
    """A theory question saved without a model answer gets one written in the
    background (utils.theory_answer); never in the way of saving."""
    try:
        from utils.theory_answer import follow_up
        follow_up(questions)
    except Exception:
        logging.getLogger(__name__).warning('theory answer follow-up failed', exc_info=True)


def _read_bank_question(form, q, files, subject):
    """Populate a bank MockJAMBQuestion (section/exam_body/difficulty in addition
    to the shared fields). Returns an error string or None. A theory question
    (WAEC/NECO written paper) has no options: question + model answer instead.

    ``question_type`` on the form changes a saved question's type (one saved
    as theory that is really objective, or the other way). A passage's
    questions stay objective."""
    want = (form.get('question_type') or '').strip()
    was = 'theory' if q.question_type == 'theory' else 'objective'
    if q.id and want in ('objective', 'theory') and want != was and not q.passage_id:
        if want == 'objective':
            if not all((form.get('option_' + L) or '').strip() for L in 'abcd'):
                return 'To make it an objective question, fill in options A to D and pick the correct one.'
            q.question_type = 'objective'
        else:
            q.question_type = 'theory'
        # nothing else is wiped (options, key, explanation, model answer): a
        # mistaken switch, switched back, brings it all back
    if q.question_type == 'theory':
        text = (form.get('question_text') or '').strip()
        if not text:
            return 'Question text is required.'
        q.question_text = text
        new = (form.get('answer_text') or '').strip() or None
        from utils.mathtext import drop_ai_note
        if (new or '') == (drop_ai_note(q.answer_text or '') or '').strip():
            new = q.answer_text                 # the form hides the old AI note: an unchanged answer stays as it is
        if (new or '') != (q.answer_text or ''):
            # a teacher's change makes it theirs (the AI's note goes with it)
            from utils.theory_answer import NOTE
            new = (new or '').replace(NOTE, '').strip() or None
            q.answer_source = None
        q.answer_text = new
        q.topic = (form.get('topic') or '').strip() or None
        q.subtopic = (form.get('subtopic') or '').strip() or None
        q.marks = form.get('marks', type=float) or q.marks or 1
        if form.get('remove_image'):
            q.image_url = None
        img = _save_mock_image(files.get('image'))
        if img:
            q.image_url = img
    else:
        err = _read_question(form, q, files)
        if err:
            return err
        if 'explanation' in form:
            ex = (form.get('explanation') or '').strip() or None
            if ex:
                from utils.latex_wrap import normalize
                ex = normalize(ex)        # pasted bare LaTeX -> \( … \); \textbf -> bold
            if ex != (q.explanation or None):
                q.explanation, q.explanation_source = ex, ('staff' if ex else None)
    if not q.passage_id:   # a passage's questions inherit the passage section
        q.section = _valid_section(subject, (form.get('section') or '').strip())
    eb = (form.get('exam_body') or q.exam_body or 'JAMB').strip()
    q.exam_body = eb if eb in ('JAMB', 'WAEC', 'NECO', 'Both', 'Post-UTME') else (q.exam_body or 'JAMB')
    diff = (form.get('difficulty') or '').strip().lower()
    q.difficulty = diff if diff in ('easy', 'medium', 'hard') else None
    q.exam_year = (form.get('exam_year') or '').strip()[:8] or None
    _set_code_from_topic(q, subject, section_given=bool((form.get('section') or '').strip()))
    return None


def _set_code_from_topic(q, subject, section_given=False):
    """In a subject with a coded syllabus, the picked topic / sub-topic IS a
    syllabus item: store its code, and file the question in that code's paper
    section unless a section was chosen on the form."""
    from utils.coded_topics import code_for, label_maps
    if not subject:
        return
    maps, coded = label_maps({subject.id})
    if subject.id not in coded:
        return
    code = code_for(subject.id, q.topic, q.subtopic)
    q.syllabus_item_code = code
    if code and not section_given and not q.passage_id:
        from utils.mock_bank_coded_retag import coded_nodes, place_section
        from utils.jamb_blueprint import sections_for
        by_code, _s = coded_nodes(subject.id)
        node = by_code.get(code)
        if node is not None:
            place_section(q, subject.name, node, {n.id: n for n in by_code.values()},
                          {x['section'] for x in sections_for(subject.name)})


@mock_jamb_bp.route('/bank/question/add', methods=['POST'])
@login_required
@csrf_protect
def bank_add_question():
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(_bank_url(subject_id))
    passage_id = request.form.get('passage_id', type=int)
    passage = db.session.get(MockJAMBPassage, passage_id) if passage_id else None
    if passage and (passage.mock_exam_id is not None or passage.subject_id != subject_id):
        passage = None
    q = MockJAMBQuestion(mock_exam_id=None, subject_id=subject_id,
                         passage_id=(passage.id if passage else None))
    if passage:
        q.section = passage.section
    elif request.form.get('question_type') == 'theory':
        q.question_type = 'theory'           # a written-paper question: model answer, no options
    err = _read_bank_question(request.form, q, request.files, subject)
    if err:
        flash(err, 'error')
        return redirect(_bank_url(subject_id))
    q.order = (db.session.query(func.coalesce(func.max(MockJAMBQuestion.order), 0))
               .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                       MockJAMBQuestion.subject_id == subject_id).scalar()) + 1
    db.session.add(q)
    db.session.commit()
    _theory_follow([q])
    flash('Question added to the bank.', 'success')
    return redirect(_bank_url(subject_id, q.section))


@mock_jamb_bp.route('/bank/picture', methods=['POST'])
@login_required
@csrf_protect
def bank_picture():
    """A picture or diagram for an explanation or a model answer: saved like a
    question's figure; the editor puts [img: url] into the text where it goes."""
    url = _save_mock_image(request.files.get('image'))
    if not url:
        return jsonify({'ok': False, 'error': 'Choose a PNG, JPG, GIF or WEBP picture.'}), 400
    return jsonify({'ok': True, 'url': url, 'marker': '[img: %s]' % url})


@mock_jamb_bp.route('/bank/question/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
@csrf_protect
def bank_edit_question(question_id):
    from routes.cbt import _subject_topic_tree
    from utils.jamb_blueprint import sections_for
    q = db.get_or_404(MockJAMBQuestion, question_id)
    if q.mock_exam_id is not None:
        flash('Not a bank question.', 'error')
        return redirect(_bank_url(q.subject_id))
    subject = db.session.get(Subject, q.subject_id)
    if request.method == 'POST':
        old_key = q.correct_option
        err = _read_bank_question(request.form, q, request.files, subject)
        if err:
            flash(err, 'error')
            db.session.rollback()
            want = request.form.get('question_type')
            return redirect(url_for('mock_jamb.bank_edit_question', question_id=question_id,
                                    **({'as': want} if want in ('objective', 'theory') else {})))
        if (q.correct_option or '') != (old_key or ''):
            # the AI's verdict was about the old key
            q.ai_answer_check = q.ai_answer = q.ai_checked_at = None
        db.session.commit()
        _theory_follow([q])
        msg = 'Question updated.'
        try:
            from utils import question_variants as qv
            note = qv.follow_edit(q, subject.name if subject else None)
        except Exception:
            db.session.rollback()
            note = ''
        if note:
            msg += ' ' + note
        if (q.correct_option or '') != (old_key or ''):
            # answers already given in mock sittings are marked on the new key
            from utils.mock_running import remark
            r = remark(q)
            if r['answers']:
                msg += f" {r['answers']} answer{'s' if r['answers'] != 1 else ''} in mock sittings re-marked" \
                       + (f", {r['results']} result{'s' if r['results'] != 1 else ''} updated." if r['results'] else '.')
        flash(msg, 'success')
        nxt = request.form.get('next') or ''
        if nxt == url_for('mock_jamb.study_variant_edit', question_id=q.id):
            return redirect(nxt)                 # opened from its New numbers page: back there
        return redirect(_bank_url(q.subject_id, q.section))
    from utils import mock_figures
    from utils.cbt_symbols import editor_config as _mx_config
    # ?as=objective / ?as=theory: the form for the other type (a question saved
    # as the wrong one); a passage's questions stay objective
    kind = 'theory' if q.question_type == 'theory' else 'objective'
    if request.args.get('as') in ('objective', 'theory') and not q.passage_id:
        kind = request.args.get('as')
    return render_template('mock_jamb/bank_edit_question.html', q=q, subject=subject, kind=kind,
                           math_editor=_mx_config(subject.name if subject else ''),
                           src_link=mock_figures.source_link,
                           sections=sections_for(subject.name),
                           topic_tree=_mj_topic_tree(q.subject_id),
                           next_url=(request.args.get('next') if request.args.get('next') == url_for(
                               'mock_jamb.study_variant_edit', question_id=q.id) else ''),
                           back_url=(request.args.get('next') if request.args.get('next') == url_for(
                               'mock_jamb.study_variant_edit', question_id=q.id) else _bank_url(q.subject_id, q.section)))


@mock_jamb_bp.route('/bank/question/<int:question_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def bank_delete_question(question_id):
    q = db.get_or_404(MockJAMBQuestion, question_id)
    if q.mock_exam_id is not None:
        flash('Not a bank question.', 'error')
        return redirect(_bank_url(q.subject_id))
    sid, sec = q.subject_id, q.section
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted from the bank.', 'success')
    return redirect(_bank_url(sid, sec))


@mock_jamb_bp.route('/bank/import', methods=['POST'])
@login_required
@csrf_protect
def bank_import():
    """Bulk-add stand-alone bank questions from pasted rows. Each line (tab- or
    pipe-separated):
    ``question | A | B | C | D | correct | [section] | [topic] | [subtopic] | [year]``
    A default section / year applies when a row omits it. Duplicate questions
    (by text, within this subject's bank) are skipped."""
    import re as _re
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(_bank_url(subject_id))
    default_section = _valid_section(subject, (request.form.get('default_section') or '').strip())
    default_year = (request.form.get('default_year') or '').strip()[:8] or None
    exam_body = (request.form.get('exam_body') or 'JAMB').strip()
    if exam_body not in ('JAMB', 'WAEC', 'Both'):
        exam_body = 'JAMB'
    raw = request.form.get('rows') or ''
    base = (db.session.query(func.coalesce(func.max(MockJAMBQuestion.order), 0))
            .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                    MockJAMBQuestion.subject_id == subject_id).scalar())

    def _norm(t):
        return _re.sub(r'\s+', ' ', (t or '').lower()).strip()
    seen = {_norm(q.question_text) for q in MockJAMBQuestion.query.filter_by(
        subject_id=subject_id, mock_exam_id=None).all()}

    from utils import mock_figures
    added = skipped = duplicates = rehosted = 0
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [c.strip() for c in (line.split('\t') if '\t' in line else line.split('|'))]
        if len(parts) < 6:
            skipped += 1
            continue
        text, a, b, c, d, correct = parts[:6]
        correct = correct.strip().upper()
        if not text or correct not in ('A', 'B', 'C', 'D'):
            skipped += 1
            continue
        nt = _norm(text)
        if nt in seen:
            duplicates += 1
            continue
        seen.add(nt)
        section = _valid_section(subject, parts[6]) if len(parts) > 6 and parts[6] else default_section
        topic = parts[7] if len(parts) > 7 and parts[7] else None
        subtopic = parts[8] if len(parts) > 8 and parts[8] else None
        year = (parts[9].strip()[:8] if len(parts) > 9 and parts[9].strip() else default_year)
        # optional 11th column: a figure URL or data: image. Pictures on other
        # sites are copied onto this server (most block hotlinking, so a raw
        # link shows as a broken image); one that can't be fetched sends the
        # question to the needs-images queue.
        raw_img = parts[10].strip() if len(parts) > 10 else ''
        image, img_failed = None, False
        if raw_img.lower().startswith(('http://', 'https://', '//', 'data:image/')):
            if rehosted < 40:
                rehosted += 1
                image = mock_figures.save_copy(raw_img)
                img_failed = image is None
            elif not raw_img.lower().startswith('data:'):
                image = raw_img[:300]            # copied later by "Fix broken pictures"
            else:
                img_failed = True
        elif raw_img.startswith('/'):
            image = raw_img[:300]
        a, b, c, d = (mock_figures.fix_powers(mock_figures.fix_degrees(x)) for x in (a, b, c, d))
        text = mock_figures.fix_powers(text)
        # optional 12th column: the question's link on myschool.ng — kept so the
        # original page (and its diagram) is one click away.
        src_qid = mock_figures.myschool_qid(parts[11]) if len(parts) > 11 else None
        base += 1
        _nq = MockJAMBQuestion(
            mock_exam_id=None, subject_id=subject_id, section=section, exam_body=exam_body,
            question_text=text, option_a=a, option_b=b, option_c=c, option_d=d,
            correct_option=correct, marks=1, topic=topic, subtopic=subtopic,
            exam_year=year, image_url=image, order=base, needs_image=img_failed, image_required=img_failed,
            source='myschool' if src_qid else 'paste', source_ref=src_qid)
        db.session.add(_nq)
        _set_code_from_topic(_nq, subject, section_given=bool(len(parts) > 6 and parts[6]))
        added += 1
    db.session.commit()
    msg = f'Imported {added} question(s).'
    extra = []
    if duplicates:
        extra.append(f'{duplicates} duplicate(s) skipped')
    if skipped:
        extra.append(f'{skipped} malformed line(s)')
    if extra:
        msg += ' (' + ', '.join(extra) + ')'
    flash(msg, 'success' if added else 'warning')
    return redirect(_bank_url(subject_id, default_section))


# ---------------------------------------------------------------------------
# One-click myschool.ng harvest: scrape questions server-side into the bank.
# Resumable, chunked (the browser calls /step repeatedly).
# ---------------------------------------------------------------------------
@mock_jamb_bp.route('/bank/scrape/start', methods=['POST'])
@login_required
@csrf_protect
def bank_scrape_start():
    from utils.myschool_harvest import start_harvest
    raw = (request.form.get('subject_ids') or '').strip()
    ids = [int(x) for x in raw.split(',') if x.strip().isdigit()]
    subjects = [{'id': s.id, 'name': s.name}
                for s in Subject.query.filter(Subject.id.in_(ids or [-1])).all()]
    if not subjects:
        return jsonify({'error': 'Pick at least one subject to download.'}), 400
    exam = (request.form.get('exam') or 'jamb').strip().lower()
    if exam not in ('jamb', 'waec', 'neco', 'post-utme'):
        exam = 'jamb'
    y1 = request.form.get('year_from', type=int)
    y2 = request.form.get('year_to', type=int)
    kind = (request.form.get('kind') or 'objective').strip().lower()
    kinds = {'objective': ['objective'], 'theory': ['theory'],
             'both': ['objective', 'theory']}.get(kind, ['objective'])
    out = start_harvest(subjects, exam=exam, year_min=y1, year_max=y2, kinds=kinds)
    return jsonify(_harvest_on_server(out))


def _harvest_on_server(pub):
    """With the background worker on, the download runs on the server (the page
    can be closed); otherwise the page drives it in steps as before."""
    from utils import jobs
    from utils.myschool_harvest import queue_harvest_job
    if pub.get('status') == 'running' and jobs.async_enabled():
        return queue_harvest_job()
    return pub


@mock_jamb_bp.route('/bank/scrape/step', methods=['POST'])
@login_required
@csrf_protect
def bank_scrape_step():
    from utils.myschool_harvest import harvest_step, get_state, _public
    st = get_state()
    if st and st.get('runner') == 'server':
        return jsonify(_public(st))      # the background worker is doing it
    return jsonify(harvest_step(max_questions=6))


@mock_jamb_bp.route('/bank/scrape/stop', methods=['POST'])
@login_required
@csrf_protect
def bank_scrape_stop():
    from utils.myschool_harvest import pause_harvest
    return jsonify(pause_harvest())


@mock_jamb_bp.route('/bank/scrape/resume', methods=['POST'])
@login_required
@csrf_protect
def bank_scrape_resume():
    from utils.myschool_harvest import resume_harvest
    return jsonify(_harvest_on_server(resume_harvest()))


@mock_jamb_bp.route('/bank/scrape/status')
@login_required
def bank_scrape_status():
    from utils.myschool_harvest import _public, get_state, ensure_harvest_job
    try:
        ensure_harvest_job()          # restart a server download the worker lost
    except Exception:
        db.session.rollback()
    return jsonify(_public(get_state()))


@mock_jamb_bp.route('/bank/delete-bulk', methods=['POST'])
@login_required
@csrf_protect
def bank_delete_bulk():
    """Bulk-delete stand-alone bank questions for one subject, optionally scoped
    to a source (e.g. old 'aloc' imports), the untagged ones (no topic), or a
    year — so you can clear a subject and re-download cleanly. Scope 'filtered'
    deletes whatever the bank list's current filters match (passage questions
    included)."""
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(_bank_url(subject_id))
    scope = (request.form.get('scope') or 'all').strip()
    base = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.subject_id == subject_id,
        MockJAMBQuestion.passage_id.is_(None))
    label = 'all bank'
    if scope == 'untagged':
        base = base.filter((MockJAMBQuestion.topic.is_(None)) | (MockJAMBQuestion.topic == ''))
        label = 'untagged (no topic)'
    elif scope == 'source':
        src = (request.form.get('source') or '').strip()
        base = base.filter(MockJAMBQuestion.source == (src or None))
        label = f"'{src or 'unknown'}'-source"
    elif scope == 'year':
        yr = (request.form.get('year') or '').strip()
        base = base.filter(MockJAMBQuestion.exam_year == yr)
        label = f'year {yr}'

    elif scope == 'filtered':
        # everything the bank list's current filters show, passage questions included
        f = _bank_filter_args(request.form)
        if not any(f.values()):
            flash('Set a filter first (e.g. exam and year) — this deletes what the filters match.', 'warning')
            return redirect(_bank_url(subject_id))
        base = _bank_query_filter(subject_id, **f)(MockJAMBQuestion.query.filter(
            MockJAMBQuestion.mock_exam_id.is_(None), MockJAMBQuestion.subject_id == subject_id))
        label = 'matching'

    ids = [qid for (qid,) in base.with_entities(MockJAMBQuestion.id).all()]
    if not ids:
        flash('No matching questions to delete.', 'warning')
        return redirect(_bank_url(subject_id))
    deleted = _delete_bank_questions(ids)
    from utils.audit import log_action
    log_action('mock_jamb.bank_delete_bulk',
               detail=f'subject={subject_id} scope={label} deleted={deleted}',
               target_type='subject', target_id=subject_id)
    flash(f'Deleted {deleted} {label} question(s) from {subject.name}.', 'success')
    nxt = request.form.get('next') or ''
    return redirect(nxt if nxt.startswith('/mock-jamb/bank') else _bank_url(subject_id))


def _delete_bank_questions(ids):
    """Delete bank questions by id (chunked: SQLite caps bound variables),
    clearing their saved answers first so a question served in a past attempt
    can still go, then any bank passage left with no questions. Returns the
    number deleted."""
    from models import MockJAMBAnswer
    pids = {p for (p,) in db.session.query(MockJAMBQuestion.passage_id).filter(
        MockJAMBQuestion.id.in_(ids[:2000]), MockJAMBQuestion.passage_id.isnot(None)).distinct()}
    for i in range(2000, len(ids), 2000):
        pids |= {p for (p,) in db.session.query(MockJAMBQuestion.passage_id).filter(
            MockJAMBQuestion.id.in_(ids[i:i + 2000]), MockJAMBQuestion.passage_id.isnot(None)).distinct()}
    deleted = 0
    for i in range(0, len(ids), 400):
        chunk = ids[i:i + 400]
        MockJAMBAnswer.query.filter(MockJAMBAnswer.question_id.in_(chunk)).delete(synchronize_session=False)
        deleted += MockJAMBQuestion.query.filter(
            MockJAMBQuestion.id.in_(chunk), MockJAMBQuestion.mock_exam_id.is_(None)).delete(synchronize_session=False)
    for pid in pids:
        p = db.session.get(MockJAMBPassage, pid)
        if p is not None and p.mock_exam_id is None and \
                not MockJAMBQuestion.query.filter_by(passage_id=pid).first():
            db.session.delete(p)
    db.session.commit()
    return deleted


@mock_jamb_bp.route('/bank/delete-selected', methods=['POST'])
@login_required
@csrf_protect
def bank_delete_selected():
    """Delete the questions ticked in the bank list's Select mode."""
    ids = sorted({int(x) for x in request.form.getlist('ids') if str(x).isdigit()})
    rows = (db.session.query(MockJAMBQuestion.id, MockJAMBQuestion.subject_id)
            .filter(MockJAMBQuestion.id.in_(ids or [-1]), MockJAMBQuestion.mock_exam_id.is_(None)).all())
    nxt = request.form.get('next') or ''
    back = nxt if nxt.startswith('/mock-jamb/bank') else _bank_url(rows[0][1] if rows else None)
    if not rows:
        flash('Tick the questions to delete first.', 'warning')
        return redirect(back)
    deleted = _delete_bank_questions([r[0] for r in rows])
    from utils.audit import log_action
    log_action('mock_jamb.bank_delete_selected', detail=f'deleted={deleted}',
               target_type='subject', target_id=rows[0][1])
    flash(f'Deleted {deleted} question(s) from the bank.', 'success')
    return redirect(back)


@mock_jamb_bp.route('/bank/needs-images')
@login_required
def bank_needs_images():
    """Review queue of every bank question that needs a picture it doesn't have:
    flagged on import, or worded around a figure ("the diagram above", "Fig. 2",
    "the graph shown") with no image on the question or its passage. Filterable
    by subject, year, exam body and search; upload the figure (or rule it a false
    alarm) inline. Queued questions are held out of exams until resolved."""
    from sqlalchemy import func
    from utils import mock_figures
    # The scan for newly worded-around-a-figure questions reads the whole bank
    # (seconds on a big one), so it runs in the background, at most every 30s;
    # the list shows what is flagged now. Uploads and "not needed" clear their
    # own question's flag at once. Tests scan inline.
    if current_app.testing:
        mock_figures.sync(force=True)
    else:
        mock_figures.sync_soon(every=30)
    subjects = _mock_subjects()
    subject_id = request.args.get('subject_id', type=int)
    year = (request.args.get('year') or '').strip()
    exam_body = (request.args.get('exam_body') or '').strip()
    search = (request.args.get('q') or '').strip()
    page = max(1, request.args.get('page', 1, type=int))

    def _flagged():
        return MockJAMBQuestion.query.filter(
            MockJAMBQuestion.mock_exam_id.is_(None),
            MockJAMBQuestion.needs_image.is_(True))

    q = _flagged()
    if subject_id:
        q = q.filter(MockJAMBQuestion.subject_id == subject_id)
    if year:
        q = q.filter(MockJAMBQuestion.exam_year == year)
    if exam_body:
        q = q.filter(MockJAMBQuestion.exam_body == exam_body)
    if search:
        q = q.filter(MockJAMBQuestion.question_text.ilike('%' + search[:80] + '%'))
    q = q.order_by(MockJAMBQuestion.subject_id, MockJAMBQuestion.exam_year,
                   MockJAMBQuestion.id)
    per_page = request.args.get('per_page', 20, type=int)
    per_page = per_page if per_page in (20, 40, 50, 100, 150, 200, 250, 300) else 20
    pagination = q.paginate(page=page, per_page=per_page, error_out=False)
    if not pagination.items and page > 1 and pagination.pages:   # past the end (e.g. after clearing a page)
        pagination = q.paginate(page=pagination.pages, per_page=per_page, error_out=False)

    years = [y for (y,) in db.session.query(MockJAMBQuestion.exam_year)
             .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                     MockJAMBQuestion.needs_image.is_(True),
                     MockJAMBQuestion.exam_year.isnot(None))
             .distinct().order_by(MockJAMBQuestion.exam_year.desc()).all() if y]
    subj_name = {s.id: s.name for s in subjects}
    by_subject = dict(_flagged().with_entities(MockJAMBQuestion.subject_id, func.count())
                      .group_by(MockJAMBQuestion.subject_id).all())
    subject_counts = sorted(((sid, subj_name.get(sid, 'Subject'), n) for sid, n in by_subject.items()),
                            key=lambda r: (-r[2], r[1]))
    total = sum(by_subject.values())
    dismissed = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.image_not_needed.is_(True)).count()
    reasons = {x.id: mock_figures.reason(x) for x in pagination.items}
    external = mock_figures.external_count()
    return render_template('mock_jamb/needs_images.html', src_link=mock_figures.source_link,
                           subjects=subjects, subject_id=subject_id, year=year,
                           exam_body=exam_body, search=search, years=years, subj_name=subj_name,
                           subject_counts=subject_counts, reasons=reasons, dismissed=dismissed,
                           matching=pagination.total, external=external, per_page=per_page,
                           pagination=pagination, questions=pagination.items,
                           total=total, index_url=url_for('mock_jamb.index'),
                           bank_url=url_for('mock_jamb.bank'), **_needs_images_app_extras(pagination.items))


def _needs_images_app_extras(items):
    """For the staff app, which can't call the template helpers: each
    question's topic label, myschool.ng link and passage."""
    from utils import mock_figures
    ql = _coded_label_helper()['qlabel']
    links = {x.id: mock_figures.source_link(x) for x in items}
    return {
        'labels': {x.id: ' › '.join(t for t in (ql(x) or ()) if t) for x in items},
        'sources': {k: v[0] for k, v in links.items() if v[0]},
        'source_exact': {k: bool(v[1]) for k, v in links.items() if v[0]},
        'passages': {x.id: {'title': x.passage.title, 'body': x.passage.body}
                     for x in items if x.passage is not None},
    }


def _wants_json():
    """The needs-images page sends its actions with fetch() and updates in place."""
    return request.headers.get('X-Requested-With') == 'fetch'


def _done(message, tone='success', back=None, **extra):
    """JSON for the in-page caller, else flash + redirect as before."""
    if _wants_json():
        return jsonify(dict(ok=tone != 'error', tone=tone, message=message, **extra)), (400 if tone == 'error' else 200)
    flash(message, tone)
    return redirect(back or request.referrer or url_for('mock_jamb.bank_needs_images'))


@mock_jamb_bp.route('/bank/question/<int:question_id>/set-image', methods=['POST'])
@login_required
@csrf_protect
def bank_set_question_image(question_id):
    """Attach a figure to a flagged bank question (clearing needs_image so it
    re-enters the pool), or dismiss the flag when no image is actually needed."""
    q = db.get_or_404(MockJAMBQuestion, question_id)
    if q.mock_exam_id is not None:
        return _done('Not a bank question.', 'error', url_for('mock_jamb.bank_needs_images'))
    back = request.referrer or url_for('mock_jamb.bank_needs_images')
    if request.form.get('dismiss'):
        q.needs_image = False
        q.image_not_needed = True
        q.image_required = False
        db.session.commit()
        return _done('Marked as not needing an image — it can now be used in exams.', back=back, removed=[q.id])
    url = _save_mock_image(request.files.get('image'))
    if not url:
        return _done('Choose an image file to upload.', 'error', back)
    q.image_url = url
    q.needs_image = False
    db.session.commit()
    return _done('Image added — the question is now in the exam pool.', back=back, removed=[q.id], image_url=url)


@mock_jamb_bp.route('/bank/needs-images/bulk', methods=['POST'])
@login_required
@csrf_protect
def bank_needs_images_bulk():
    """Act on several flagged questions at once from the needs-images queue:
    ``action`` = ``dismiss`` (mark selected as not needing an image),
    ``dismiss_all`` (every flagged question matching the current filters) or
    ``delete`` (remove the selected questions)."""
    from models import MockJAMBAnswer
    action = (request.form.get('action') or '').strip()
    back = request.referrer or url_for('mock_jamb.bank_needs_images')
    base = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.needs_image.is_(True))

    if action == 'dismiss_all':
        subject_id = request.form.get('subject_id', type=int)
        year = (request.form.get('year') or '').strip()
        exam_body = (request.form.get('exam_body') or '').strip()
        if subject_id:
            base = base.filter(MockJAMBQuestion.subject_id == subject_id)
        if year:
            base = base.filter(MockJAMBQuestion.exam_year == year)
        if exam_body:
            base = base.filter(MockJAMBQuestion.exam_body == exam_body)
        ids = [qid for (qid,) in base.with_entities(MockJAMBQuestion.id).all()]
    else:
        raw = request.form.get('question_ids') or ''
        ids = [int(x) for x in raw.split(',') if x.strip().isdigit()]
        ids = [qid for (qid,) in base.filter(MockJAMBQuestion.id.in_(ids))
               .with_entities(MockJAMBQuestion.id).all()] if ids else []

    if not ids:
        return _done('Select at least one question first.', 'error', back)

    if action == 'delete':
        deleted = 0
        for i in range(0, len(ids), 400):
            chunk = ids[i:i + 400]
            MockJAMBAnswer.query.filter(MockJAMBAnswer.question_id.in_(chunk)).delete(synchronize_session=False)
            deleted += MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(chunk)).delete(synchronize_session=False)
        db.session.commit()
        return _done(f'Deleted {deleted} question(s).', back=back, removed=ids)
    else:
        n = 0
        for i in range(0, len(ids), 400):
            n += (MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids[i:i + 400]))
                  .update({MockJAMBQuestion.needs_image: False,
                           MockJAMBQuestion.image_not_needed: True}, synchronize_session=False))
        db.session.commit()
        return _done(f'Marked {n} question(s) as not needing an image — they can now be used in exams.',
                     back=back, removed=ids)


@mock_jamb_bp.route('/bank/needs-images/ai-check', methods=['POST'])
@login_required
@csrf_protect
def bank_needs_images_ai():
    """AI second opinion on flagged questions: each one the AI is confident
    can be answered from its text alone is marked "no image needed"; the rest
    stay in the queue. One small batch per call (JSON), so the page and the
    app loop with progress and can stop at any time.

    ``question_ids`` (comma list) checks those; ``scope=all`` checks every
    flagged question matching ``subject_id`` / ``year`` / ``exam_body`` / ``q``,
    resuming after question id ``after``."""
    from utils import needs_image_ai
    ok, cfg = needs_image_ai.config()
    if not ok:
        return jsonify(ok=False, error=cfg), 400
    base = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        MockJAMBQuestion.needs_image.is_(True))
    if (request.form.get('scope') or '') == 'all':
        subject_id = request.form.get('subject_id', type=int)
        year = (request.form.get('year') or '').strip()
        exam_body = (request.form.get('exam_body') or '').strip()
        search = (request.form.get('q') or '').strip()
        if subject_id:
            base = base.filter(MockJAMBQuestion.subject_id == subject_id)
        if year:
            base = base.filter(MockJAMBQuestion.exam_year == year)
        if exam_body:
            base = base.filter(MockJAMBQuestion.exam_body == exam_body)
        if search:
            base = base.filter(MockJAMBQuestion.question_text.ilike('%' + search[:80] + '%'))
        after = request.form.get('after', 0, type=int) or 0
        pending = base.filter(MockJAMBQuestion.id > after).order_by(MockJAMBQuestion.id)
        remaining = pending.count()
        rows = pending.limit(needs_image_ai.BATCH).all()
    else:
        raw = request.form.get('question_ids') or ''
        ids = [int(x) for x in raw.split(',') if x.strip().isdigit()][:needs_image_ai.BATCH]
        rows = base.filter(MockJAMBQuestion.id.in_(ids)).order_by(MockJAMBQuestion.id).all() if ids else []
        remaining = len(rows)
    if not rows:
        return jsonify(ok=True, checked=0, cleared=[], kept=[], remaining=0, done=True, after=None)
    subj_name = {s.id: s.name for s in _mock_subjects()}
    r = needs_image_ai.check(rows, subj_name)
    if r['error'] and not r['cleared']:
        db.session.rollback()
        return jsonify(ok=False, error=r['error']), 502
    db.session.commit()
    if r['cleared']:
        from utils.audit import log_action
        log_action('mock_jamb.bank_needs_images_ai',
                   detail=f"cleared={len(r['cleared'])} kept={len(r['kept'])}")
    left = max(0, remaining - len(rows))
    return jsonify(ok=True, checked=len(rows), cleared=r['cleared'], kept=r['kept'],
                   remaining=left, done=left == 0, after=rows[-1].id)


def _ai_answers_matching(f, subject_id, solutions):
    """Objective bank questions of a subject matching the bank filters in
    ``f`` (as the list shows them), for the AI answer check; with
    ``skip_checked=1`` minus those already checked (unsure ones stay in)."""
    base = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        (MockJAMBQuestion.question_type.is_(None)) | (MockJAMBQuestion.question_type != 'theory'))
    apply = _bank_query_filter(
        subject_id, section=(f.get('section') or '').strip() or None,
        topic=(f.get('topic') or '').strip() or None, subtopic=(f.get('subtopic') or '').strip() or None,
        year=(f.get('year') or '').strip() or None, body=(f.get('exam_body') or '').strip() or None,
        q=(f.get('q') or '').strip()[:80] or None,
        ai=(f.get('ai') or '').strip() if (f.get('ai') or '').strip() in AI_CHECK_FILTERS else None)
    base = apply(base.filter(MockJAMBQuestion.subject_id == subject_id))
    base = base.filter((MockJAMBQuestion.section.is_(None)) | (MockJAMBQuestion.section != 'novel'))
    if f.get('skip_checked') == '1':
        if solutions:
            base = base.filter(
                ((MockJAMBQuestion.ai_answer_check.is_(None))
                 | (MockJAMBQuestion.ai_answer_check.in_(('agree', 'unsure'))))
                & ((MockJAMBQuestion.explanation.is_(None)) | (MockJAMBQuestion.explanation == '')))
        else:
            # "unsure" ones get another try
            base = base.filter((MockJAMBQuestion.ai_answer_check.is_(None))
                               | (MockJAMBQuestion.ai_answer_check == 'unsure'))
    return base


@mock_jamb_bp.route('/bank/ai-answers/batch', methods=['POST'])
@login_required
@csrf_protect
def bank_ai_answers_batch():
    """Start the AI answer check in the background (Claude's Message Batches
    API: half price, results usually within the hour; the page can be closed).
    ``question_ids`` checks those; otherwise every objective question matching
    the bank filters (``skip_checked=1`` leaves out checked ones)."""
    from utils import answer_ai, answer_ai_batch, jobs
    ok, cfg = answer_ai.config()
    if not ok:
        return jsonify(ok=False, error=cfg), 400
    if not jobs.async_enabled():
        return jsonify(ok=False, error='Background checks need the jobs worker (the edusyncra-jobs service, '
                                       'ASYNC_JOBS=1). The live check works now.'), 400
    f = request.form
    subject_id = f.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    if answer_ai_batch.running(subject_id):
        return jsonify(ok=False, error=f'An AI check of {subject.name} is already running. '
                                       'Wait for it, or stop it first.'), 400
    solutions = f.get('solutions') == '1'
    raw = [int(x) for x in (f.get('question_ids') or '').split(',') if x.strip().isdigit()]
    if raw:
        ids = [i for (i,) in MockJAMBQuestion.query.filter(
            MockJAMBQuestion.id.in_(raw), MockJAMBQuestion.subject_id == subject_id,
            MockJAMBQuestion.mock_exam_id.is_(None)).with_entities(MockJAMBQuestion.id).all()]
    else:
        ids = [i for (i,) in _ai_answers_matching(f, subject_id, solutions)
               .order_by(MockJAMBQuestion.id).with_entities(MockJAMBQuestion.id).all()]
    if not ids:
        return jsonify(ok=False, error='No questions to check with these settings.'), 400
    st = answer_ai_batch.start(subject, ids, solutions=solutions, replace_staff=f.get('replace_staff') == '1',
                               created_by=session.get('username'))
    from utils.audit import log_action
    log_action('mock_jamb.bank_ai_answers_batch', detail=f'questions={len(ids)} solutions={int(solutions)}',
               target_type='subject', target_id=subject_id)
    capped = len(ids) > answer_ai_batch.MAX_QUESTIONS
    return jsonify(ok=True, state=st, message=(
        f'AI check of {st["total"]} {subject.name} question(s) started in the background. You can leave this page; '
        'results usually come back within the hour.' + (f' (The first {answer_ai_batch.MAX_QUESTIONS} only: '
                                                       'run it again for the rest.)' if capped else '')))


@mock_jamb_bp.route('/bank/ai-answers/batch-status')
@login_required
def bank_ai_answers_batch_status():
    """The subject's background AI check, for the bank page and the app (no AI
    call: the worker checks Claude, this only reads what it saved)."""
    from utils import answer_ai_batch
    subject_id = request.args.get('subject_id', type=int)
    st = answer_ai_batch.state(subject_id) if subject_id else None
    return jsonify(found=bool(st), state=st)


@mock_jamb_bp.route('/bank/ai-answers/batch-cancel', methods=['POST'])
@login_required
@csrf_protect
def bank_ai_answers_batch_cancel():
    from utils import answer_ai_batch
    subject_id = request.form.get('subject_id', type=int)
    if not subject_id:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    st = answer_ai_batch.cancel(subject_id)
    return jsonify(ok=True, state=st, message='Background AI check stopped. Finished questions keep their results.')


@mock_jamb_bp.route('/bank/calc-explain', methods=['POST'])
@login_required
@csrf_protect
def bank_calc_explain():
    """Rewrite "Why the answer is correct" for the subject's questions in the
    background, calculations in the calculation layout and the rest in the
    other one (see utils.calc_explain). ``redo=1`` also redoes ones already
    rewritten."""
    from utils import answer_ai, calc_explain, jobs
    ok, cfg = answer_ai.config()
    if not ok:
        return jsonify(ok=False, error=cfg), 400
    if not jobs.async_enabled():
        return jsonify(ok=False, error='This needs the background worker (the edusyncra-jobs service, ASYNC_JOBS=1).'), 400
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    if not calc_explain.subject_ok(subject):
        return jsonify(ok=False, error='Calculation explanations are for Physics, Mathematics, Chemistry, '
                                       'Economics and Accounting.'), 400
    if calc_explain.running(subject_id) or answer_ai_batch_running(subject_id):
        return jsonify(ok=False, error=f'An AI run on {subject.name} is already going. Wait for it, or stop it first.'), 400
    picked = [int(x) for x in (request.form.get('question_ids') or '').split(',') if x.strip().isdigit()]
    aside = request.form.get('aside') == '1'
    ids = calc_explain.eligible_ids(subject_id, redo=request.form.get('redo') == '1', only=picked or None, aside=aside)
    if not ids and aside:
        return jsonify(ok=False, error='Nothing is set aside.'), 400
    if not ids:
        return jsonify(ok=False, error=('None of those questions can be sent: they are reported, marked AI unsure, '
                                        'theory or novel questions, or waiting for a picture.') if picked else
                       'No questions to rewrite: every question is reported, marked AI unsure, or done already.'), 400
    left_out = len(set(picked) - set(ids)) if picked else 0
    st = calc_explain.start(subject, ids, created_by=session.get('username'))
    from utils.audit import log_action
    log_action('mock_jamb.bank_calc_explain', detail=f'questions={len(ids)}', target_type='subject', target_id=subject_id)
    return jsonify(ok=True, state=st, message=(
        f'Rewriting the explanations of {st["total"]} {subject.name} question(s) in the background. You can leave '
        + ('this page; a small run like this takes a few minutes.' if st['total'] <= calc_explain.QUICK_MAX
           else 'this page; results usually come back within the hour.')
        + (f' {left_out} picked question(s) left out (reported, AI unsure, theory, novel or waiting for a picture).' if left_out else '')))


def answer_ai_batch_running(subject_id):
    from utils import answer_ai_batch
    return answer_ai_batch.running(subject_id)


@mock_jamb_bp.route('/bank/calc-explain/status')
@login_required
def bank_calc_explain_status():
    from utils import calc_explain
    subject_id = request.args.get('subject_id', type=int)
    return jsonify(calc_info(subject_id))


@mock_jamb_bp.route('/bank/calc-explain/cancel', methods=['POST'])
@login_required
@csrf_protect
def bank_calc_explain_cancel():
    from utils import calc_explain
    subject_id = request.form.get('subject_id', type=int)
    if not subject_id:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    st = calc_explain.cancel(subject_id)
    return jsonify(ok=True, state=st, message='Stopped. Explanations already rewritten stay.')


def calc_info(subject_id):
    """For the bank page and the app: whether the subject qualifies, how many
    questions a run would send, and the latest run."""
    from utils import calc_explain
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not calc_explain.subject_ok(subject):
        return {'ok': False}
    try:
        n = calc_explain.counts(subject_id)
        st = calc_explain.state(subject_id)
    except Exception:
        db.session.rollback()
        return {'ok': False}
    return {'ok': True, 'pending': n['pending'], 'picture': n['picture'], 'aside': n['aside'], 'state': st,
            'workers': _jobs_on()}


@mock_jamb_bp.route('/bank/theory-answers', methods=['POST'])
@login_required
@csrf_protect
def bank_theory_answers():
    """AI model answers for the subject's theory questions that have none, in
    the background (utils.theory_answer). ``mode``: 'missing' (default: only
    those without one), 'ai' (also redo the AI's own; ``redo=1`` means this
    too) or 'all' (replace every model answer, a teacher's or an imported one
    included)."""
    from utils import answer_ai, jobs, theory_answer
    ok, cfg = answer_ai.config()
    if not ok:
        return jsonify(ok=False, error=cfg), 400
    if not jobs.async_enabled():
        return jsonify(ok=False, error='This needs the background worker (the edusyncra-jobs service, ASYNC_JOBS=1).'), 400
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    if theory_answer.running(subject_id):
        return jsonify(ok=False, error=f'Model answers for {subject.name} are already being written. Wait, or stop it first.'), 400
    mode = theory_answer._mode(request.form.get('mode'), request.form.get('redo') == '1')
    picked = [int(x) for x in (request.form.get('question_ids') or '').split(',') if x.strip().isdigit()]
    ids = theory_answer.eligible_ids(subject_id, mode, only=picked or None)
    if not ids:
        why = {'missing': 'already have a model answer', 'ai': "already have one written by a teacher or imported",
               'all': 'are not theory questions'}[mode]
        return jsonify(ok=False, error=(f'None of those can be sent: they {why}, are reported, or are novel '
                                        'questions.') if picked else
                       {'missing': 'Every theory question here already has a model answer (or is reported). Choose '
                                   '"Also redo the AI\'s" or "Replace all" to write them again.',
                        'ai': "Every theory question here has a teacher's or an imported model answer (or is "
                              'reported). Choose "Replace all" to replace those too.',
                        'all': 'No theory questions can be sent (they are all reported or novel questions).'}[mode]), 400
    st = theory_answer.start(subject, ids, created_by=session.get('username'), mode=mode)
    from utils.audit import log_action
    log_action('mock_jamb.bank_theory_answers', detail=f'questions={len(ids)} mode={mode}', target_type='subject', target_id=subject_id)
    return jsonify(ok=True, state=st, message=f'Writing model answers for {len(ids)} {subject.name} theory question(s) '
                                              'in the background. You can leave this page.')


@mock_jamb_bp.route('/bank/theory-answers/status')
@login_required
def bank_theory_answers_status():
    return jsonify(theory_info(request.args.get('subject_id', type=int)))


@mock_jamb_bp.route('/bank/theory-answers/cancel', methods=['POST'])
@login_required
@csrf_protect
def bank_theory_answers_cancel():
    from utils import theory_answer
    subject_id = request.form.get('subject_id', type=int)
    if not subject_id:
        return jsonify(ok=False, error='Pick a subject first.'), 400
    return jsonify(ok=True, state=theory_answer.cancel(subject_id), message='Stopped. Model answers already written stay.')


def theory_info(subject_id):
    """For the bank page and the app: whether the subject has theory questions,
    how many lack a model answer, and the latest run."""
    from utils import theory_answer
    if not subject_id:
        return {'ok': False}
    try:
        if not theory_answer.has_theory(subject_id):
            return {'ok': False}
        counts = theory_answer.counts(subject_id)
        st = theory_answer.state(subject_id)
    except Exception:
        db.session.rollback()
        return {'ok': False}
    return {'ok': True, 'pending': counts['missing'], 'counts': counts, 'state': st, 'workers': _jobs_on()}


@mock_jamb_bp.route('/bank/ai-answers', methods=['POST'])
@login_required
@csrf_protect
def bank_ai_answers():
    """AI answer check: the AI solves objective questions without seeing the
    key. Where its answer differs, a "wrong answer" report goes to staff (the
    same as a student's) and the key is left alone; where it agrees, and
    ``solutions=1``, its step-by-step working fills "Why the answer is
    correct" (never over a staff-written one unless ``replace_staff=1``).
    One small batch per call (JSON) so the page loops with progress.

    ``question_ids`` (comma list) checks those; ``scope=all`` checks every
    objective question matching the bank filters, resuming after question id
    ``after``; ``skip_checked=1`` leaves out questions the AI already checked
    (or, with solutions, already has a solution for), but tries "unsure" ones
    again."""
    from utils import answer_ai
    ok, cfg = answer_ai.config()
    if not ok:
        return jsonify(ok=False, error=cfg), 400
    f = request.form
    solutions = f.get('solutions') == '1'
    replace_staff = f.get('replace_staff') == '1'
    size = answer_ai.batch_size(solutions)
    base = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.mock_exam_id.is_(None),
        (MockJAMBQuestion.question_type.is_(None)) | (MockJAMBQuestion.question_type != 'theory'))
    if (f.get('scope') or '') == 'all':
        subject_id = f.get('subject_id', type=int)
        if not subject_id:
            return jsonify(ok=False, error='Pick a subject first.'), 400
        base = _ai_answers_matching(f, subject_id, solutions)
        after = f.get('after', 0, type=int) or 0
        pending = base.filter(MockJAMBQuestion.id > after).order_by(MockJAMBQuestion.id)
        remaining = pending.count()
        rows = pending.limit(size).all()
    else:
        ids = [int(x) for x in (f.get('question_ids') or '').split(',') if x.strip().isdigit()][:size]
        rows = base.filter(MockJAMBQuestion.id.in_(ids)).order_by(MockJAMBQuestion.id).all() if ids else []
        remaining = len(rows)
    if not rows:
        return jsonify(ok=True, checked=0, agree=[], differ=[], unsure=[], skipped=[], solutions=0,
                       remaining=0, done=True, after=None)
    subj = db.session.get(Subject, rows[0].subject_id)
    bodies = {r.exam_body for r in rows if r.exam_body}
    r = answer_ai.check(rows, subj.name if subj else '', body=(bodies.pop() if len(bodies) == 1 else 'JAMB'),
                        solutions=solutions, replace_staff=replace_staff)
    if r['error']:
        db.session.rollback()
        return jsonify(ok=False, error=r['error']), 502
    db.session.commit()
    from utils.audit import log_action
    log_action('mock_jamb.bank_ai_answers',
               detail=f"agree={len(r['agree'])} differ={len(r['differ'])} unsure={len(r['unsure'])} "
                      f"solutions={r['solutions']}", target_type='subject', target_id=rows[0].subject_id)
    left = max(0, remaining - len(rows))
    return jsonify(ok=True, checked=len(rows), agree=r['agree'], differ=r['differ'], unsure=r['unsure'],
                   skipped=r['skipped'], solutions=r['solutions'], remaining=left, done=left == 0,
                   after=rows[-1].id)


@mock_jamb_bp.route('/bank/images/repair', methods=['POST'])
@login_required
@csrf_protect
def bank_images_repair():
    """Save copies of question pictures that still point at another website
    (they show as broken images — sites like myschool.ng block hotlinking).
    Works in batches; a picture that can't be downloaded goes to the
    needs-images queue. Also turns '185 o' options into '185°'."""
    from utils import mock_figures
    r = mock_figures.repair()
    mock_figures.sync(force=True, full=True)
    parts = []
    if r['saved']:
        parts.append(f"saved {r['saved']} picture(s) on this server")
    if r['failed']:
        parts.append(f"{r['failed']} couldn't be downloaded and are now in the needs-images list")
    if r['degrees']:
        parts.append(f"fixed the degree sign in {r['degrees']} question(s)")
    msg = ('Done — ' + '; '.join(parts) + '.') if parts else 'Nothing to fix.'
    if r['left']:
        msg += f" {r['left']} still to go — click again to continue."
    return _done(msg, 'success' if not r['failed'] else 'warning', reload=True)


@mock_jamb_bp.route('/bank/question/<int:question_id>/fetch-figure', methods=['POST'])
@login_required
@csrf_protect
def bank_fetch_figure(question_id):
    """Find this bank question on myschool.ng, download its diagram and attach
    it. JSON for the needs-images page, which calls it once per selected
    question; ``searching`` means call again to continue a long search."""
    from utils.myschool_figures import fetch_figure
    q = db.get_or_404(MockJAMBQuestion, question_id)
    if q.mock_exam_id is not None:
        return jsonify({'status': 'error', 'message': 'Not a bank question.'}), 400
    try:
        out = fetch_figure(q)
    except Exception:
        db.session.rollback()
        current_app.logger.exception('fetch figure failed for %s', question_id)
        out = {'status': 'error', 'message': 'Something went wrong fetching from myschool.ng.'}
    return jsonify(out)


def _novel_from_form():
    """The novel picked on a form: one of the cards, or the typed "something
    else" title when that card is chosen."""
    v = (request.form.get('novel_title') or '').strip()
    if v == '__other__':
        v = (request.form.get('novel_title_other') or '').strip()
    return v


def _novel_untagged():
    """(count, subject_id) of bank Novel questions that name no book — empty or a
    placeholder like "Recommended Novel". A mock can't use them until tagged."""
    from utils.myschool import is_generic_novel_tag
    rows = (db.session.query(MockJAMBQuestion.topic, MockJAMBQuestion.subject_id, db.func.count(MockJAMBQuestion.id))
            .filter(MockJAMBQuestion.mock_exam_id.is_(None), MockJAMBQuestion.section == 'novel')
            .group_by(MockJAMBQuestion.topic, MockJAMBQuestion.subject_id).all())
    n, sid = 0, None
    for t, subj, c in rows:
        if not (t or '').strip() or is_generic_novel_tag(t):
            n += c; sid = sid or subj
    return n, sid


def _novel_choices(current=''):
    """Cards for the novel picker: the JAMB catalogue plus any other title the
    bank already uses, each with how many bank Novel questions carry it."""
    from utils.myschool import novel_catalogue, same_novel, is_generic_novel_tag
    rows = (db.session.query(MockJAMBQuestion.topic, db.func.count(MockJAMBQuestion.id))
            .filter(MockJAMBQuestion.mock_exam_id.is_(None), MockJAMBQuestion.section == 'novel')
            .group_by(MockJAMBQuestion.topic).all())
    tags = [((t or '').strip(), n) for t, n in rows if (t or '').strip() and not is_generic_novel_tag(t)]
    cards = novel_catalogue()
    same = same_novel
    used = set()
    for c in cards:
        c['count'] = 0
        for t, n in tags:
            if same(c['title'], t):
                c['count'] += n; used.add(t)
    extra = {}                             # titles only the bank knows about, one card per book
    for t, n in tags:
        if t in used:
            continue
        k = next((x for x in extra if same(x, t)), None)
        if k:
            extra[k] += n
        else:
            extra[t] = n
    for t, n in extra.items():
        title, _, author = t.partition(' — ')
        cards.append({'value': t, 'title': title, 'author': author, 'years': '', 'count': n})
    cur = (current or '').strip()
    if cur and not any(c['value'] == cur for c in cards):
        # keep a mock's saved title exactly as it is (e.g. "The Lekki Headmaster"
        # without the author) so re-saving the blueprint never rewrites it
        title, _, author = cur.partition(' — ')
        cards.insert(0, {'value': cur, 'title': title, 'author': author, 'years': '', 'saved': True,
                         'count': sum(n for t, n in tags if same(t, cur))})
    return cards, cur, ''


@mock_jamb_bp.route('/bank/assign-novel', methods=['POST'])
@login_required
@csrf_protect
def bank_assign_novel():
    """Tag the bank's Novel-section questions for a subject with a novel title
    (stored in ``topic``), so a mock naming that novel serves only these."""
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(_bank_url(subject_id))
    novel = _novel_from_form()
    scope = request.form.get('scope')
    empty_topic = db.or_(MockJAMBQuestion.topic.is_(None), MockJAMBQuestion.topic == '')
    make_novel = (scope == 'untagged_any')
    if make_novel:
        # Recover the note-less novel questions: any stand-alone question with no
        # topic (e.g. "Who makes this statement?") is treated as a Novel question —
        # move it into the Novel section and tag it with the recommended text.
        q = (MockJAMBQuestion.query.filter_by(subject_id=subject_id, mock_exam_id=None)
             .filter(MockJAMBQuestion.passage_id.is_(None), empty_topic))
    else:
        q = MockJAMBQuestion.query.filter_by(
            subject_id=subject_id, mock_exam_id=None, section='novel')
    from utils.myschool import is_generic_novel_tag
    rows = q.all()
    if scope == 'untagged':                # blank, or only a placeholder like "Recommended Novel"
        rows = [r for r in rows if not (r.topic or '').strip() or is_generic_novel_tag(r.topic)]
    if make_novel:                         # only questions whose wording is about a book
        from utils.myschool import looks_like_novel_question
        rows = [r for r in rows if looks_like_novel_question(r.question_text)]
    n = 0
    for row in rows:
        row.topic = novel or None
        if make_novel:
            row.section = 'novel'
        n += 1
    db.session.commit()
    if make_novel:
        flash(f'Moved {n} untagged question(s) into the Novel section and tagged them "{novel}".', 'success')
    else:
        flash(f'Tagged {n} novel question(s) with "{novel}".' if novel
              else f'Cleared the novel tag on {n} question(s).', 'success')
    return redirect(_bank_url(subject_id, 'novel'))


@mock_jamb_bp.route('/exam/<int:exam_id>/questions')
@login_required
def questions(exam_id):
    """Question manager for a mock exam, filtered to one subject: passages with
    their questions, plus stand-alone questions. Feeds the in-app sitting."""
    from routes.cbt import _subject_topic_tree
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    req_sid = request.args.get('subject_id', type=int)
    subjects, subjects_limited = _sss3_subjects(req_sid)
    subject_id = req_sid or _default_subject_id(subjects)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    page = max(1, request.args.get('page', 1, type=int))
    passages, standalone, qcount, pagination = [], [], 0, None
    if subject_id:
        prows = (MockJAMBPassage.query.filter_by(mock_exam_id=exam_id, subject_id=subject_id)
                 .order_by(MockJAMBPassage.order, MockJAMBPassage.id).all())
        passages = [{'p': p, 'questions': p.questions.order_by(
            MockJAMBQuestion.order, MockJAMBQuestion.id).all()} for p in prows]
        pagination = (MockJAMBQuestion.query.filter_by(
            mock_exam_id=exam_id, subject_id=subject_id, passage_id=None)
            .order_by(MockJAMBQuestion.order, MockJAMBQuestion.id)
            .paginate(page=page, per_page=20, error_out=False))
        standalone = pagination.items
        qcount = MockJAMBQuestion.query.filter_by(
            mock_exam_id=exam_id, subject_id=subject_id).count()
    subject_counts = dict(db.session.query(MockJAMBQuestion.subject_id, func.count(MockJAMBQuestion.id))
                          .filter(MockJAMBQuestion.mock_exam_id == exam_id)
                          .group_by(MockJAMBQuestion.subject_id).all())
    bank_count = MockJAMBQuestion.query.filter(MockJAMBQuestion.mock_exam_id.is_(None),
                                               MockJAMBQuestion.subject_id == subject_id).count() if subject_id else 0
    from utils.cbt_symbols import editor_config as _mx_config
    return render_template('mock_jamb/questions.html', exam=exam, subjects=subjects,
                           math_editor=_mx_config(subject.name if subject else ''),
                           subjects_limited=subjects_limited,
                           subject_counts=subject_counts, bank_count=bank_count,
                           subject=subject, subject_id=subject_id, passages=passages,
                           standalone=standalone, qcount=qcount, pagination=pagination,
                           topic_tree=_mj_topic_tree(subject_id),
                           syllabus_url=(None if _has_coded(subject_id) else url_for('cbt.syllabus', subject_id=subject_id or '')))


def _q_url(exam_id, subject_id):
    return url_for('mock_jamb.questions', exam_id=exam_id, subject_id=subject_id or '')


@mock_jamb_bp.route('/exam/<int:exam_id>/passages/add', methods=['POST'])
@login_required
@csrf_protect
def add_passage(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    subject_id = request.form.get('subject_id', type=int)
    kind = (request.form.get('kind') or 'comprehension').strip()
    if kind not in MockJAMBPassage.KINDS:
        kind = 'comprehension'
    body = (request.form.get('body') or '').strip()
    if not subject_id or not body:
        flash('A subject and the passage text are required.', 'error')
        return redirect(_q_url(exam_id, subject_id))
    nextord = (db.session.query(func.coalesce(func.max(MockJAMBPassage.order), 0))
               .filter(MockJAMBPassage.mock_exam_id == exam_id,
                       MockJAMBPassage.subject_id == subject_id).scalar()) + 1
    db.session.add(MockJAMBPassage(
        mock_exam_id=exam_id, subject_id=subject_id, kind=kind,
        title=(request.form.get('title') or '').strip() or None, body=body,
        image_url=_save_mock_image(request.files.get('image')), order=nextord))
    db.session.commit()
    flash('Passage added — now add its questions.', 'success')
    return redirect(_q_url(exam_id, subject_id))


@mock_jamb_bp.route('/passage/<int:passage_id>/edit', methods=['POST'])
@login_required
@csrf_protect
def edit_passage(passage_id):
    p = db.get_or_404(MockJAMBPassage, passage_id)
    require_branch_access(p.exam.branch_id)
    p.title = (request.form.get('title') or '').strip() or None
    if (request.form.get('body') or '').strip():
        p.body = request.form.get('body').strip()
    kind = (request.form.get('kind') or '').strip()
    if kind in MockJAMBPassage.KINDS:
        p.kind = kind
    img = _save_mock_image(request.files.get('image'))
    if img:
        p.image_url = img
    db.session.commit()
    flash('Passage updated.', 'success')
    return redirect(_q_url(p.mock_exam_id, p.subject_id))


@mock_jamb_bp.route('/passage/<int:passage_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_passage(passage_id):
    p = db.get_or_404(MockJAMBPassage, passage_id)
    require_branch_access(p.exam.branch_id)
    eid, sid = p.mock_exam_id, p.subject_id
    MockJAMBQuestion.query.filter_by(passage_id=p.id).delete()   # its questions go too
    db.session.delete(p)
    db.session.commit()
    flash('Passage and its questions removed.', 'success')
    return redirect(_q_url(eid, sid))


def _read_question(form, q, files):
    """Populate a MockJAMBQuestion from a submitted form. Returns an error string
    or None. A question attached to a passage is validated to belong to the same
    exam+subject, so a comprehension item can never be orphaned from its passage."""
    text = (form.get('question_text') or '').strip()
    correct = (form.get('correct_option') or '').strip().upper()
    opt_e = (form.get('option_e') or '').strip()
    if not text or correct not in ('A', 'B', 'C', 'D', 'E') or (correct == 'E' and not opt_e):
        return 'Question text and a correct option (A–D, or E when there is an option E) are required.'
    from utils.latex_wrap import normalize as _tidy
    # pasted LaTeX made displayable: $…$, \textbf{…}, align*, itemize …
    q.question_text = _tidy(text)
    q.correct_option = correct
    q.topic = (form.get('topic') or '').strip() or None
    q.subtopic = (form.get('subtopic') or '').strip() or None
    q.option_a = _tidy((form.get('option_a') or '').strip())
    q.option_b = _tidy((form.get('option_b') or '').strip())
    q.option_c = _tidy((form.get('option_c') or '').strip())
    q.option_d = _tidy((form.get('option_d') or '').strip())
    if 'option_e' in form or getattr(q, 'option_e', None):
        q.option_e = _tidy(opt_e) or None
    q.marks = form.get('marks', type=float) or 1
    if form.get('remove_image'):
        q.image_url = None
    img = _save_mock_image(files.get('image'))
    if img:
        q.image_url = img
    return None


@mock_jamb_bp.route('/exam/<int:exam_id>/questions/add', methods=['POST'])
@login_required
@csrf_protect
def add_mock_question(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    subject_id = request.form.get('subject_id', type=int)
    passage_id = request.form.get('passage_id', type=int)
    if not subject_id:
        flash('Choose a subject first.', 'error')
        return redirect(_q_url(exam_id, subject_id))
    passage = db.session.get(MockJAMBPassage, passage_id) if passage_id else None
    if passage and (passage.mock_exam_id != exam_id or passage.subject_id != subject_id):
        passage = None
    q = MockJAMBQuestion(mock_exam_id=exam_id, subject_id=subject_id,
                         passage_id=(passage.id if passage else None))
    err = _read_question(request.form, q, request.files)
    if err:
        flash(err, 'error')
        return redirect(_q_url(exam_id, subject_id))
    _set_code_from_topic(q, db.session.get(Subject, subject_id))
    q.order = (db.session.query(func.coalesce(func.max(MockJAMBQuestion.order), 0))
               .filter(MockJAMBQuestion.mock_exam_id == exam_id,
                       MockJAMBQuestion.subject_id == subject_id).scalar()) + 1
    db.session.add(q)
    db.session.commit()
    flash('Question added.', 'success')
    return redirect(_q_url(exam_id, subject_id))


@mock_jamb_bp.route('/question/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
@csrf_protect
def edit_mock_question(question_id):
    from routes.cbt import _subject_topic_tree
    q = db.get_or_404(MockJAMBQuestion, question_id)
    require_branch_access(q.exam.branch_id)
    if request.method == 'POST':
        err = _read_question(request.form, q, request.files)
        if err:
            flash(err, 'error')
            return redirect(url_for('mock_jamb.edit_mock_question', question_id=question_id))
        _set_code_from_topic(q, db.session.get(Subject, q.subject_id))
        db.session.commit()
        flash('Question updated.', 'success')
        return redirect(_q_url(q.mock_exam_id, q.subject_id))
    from utils.cbt_symbols import editor_config as _mx_config
    return render_template('mock_jamb/edit_question.html', q=q, exam=q.exam,
                           math_editor=_mx_config(q.subject.name if q.subject else ''),
                           topic_tree=_mj_topic_tree(q.subject_id),
                           back_url=_q_url(q.mock_exam_id, q.subject_id))


@mock_jamb_bp.route('/question/<int:question_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def delete_mock_question(question_id):
    q = db.get_or_404(MockJAMBQuestion, question_id)
    require_branch_access(q.exam.branch_id)
    eid, sid = q.mock_exam_id, q.subject_id
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted.', 'success')
    return redirect(_q_url(eid, sid))


# =============================================================================
# EXPORT FUNCTIONALITY
# =============================================================================

def _branded_export(exam, results, fmt):
    """The mock's results as the JAMB-style branded document (Students List or
    Subject Analysis) in PDF, image or Word — same design as the JAMB export."""
    from collections import defaultdict
    from utils import exam_results_doc as ERD
    etype = 'subjects' if request.args.get('type') == 'subjects' else 'students'
    cols = ERD.picked(request.args.get('cols'), ERD.SCORE_COLS[etype])
    lo, hi = request.args.get('min_score', type=int), request.args.get('max_score', type=int)
    results = [r for r in results if (lo is None or r.total_score >= lo) and (hi is None or r.total_score <= hi)]
    session = exam.session.name if getattr(exam, 'session', None) else ''
    ctx = ERD.export_ctx('MOCK JAMB RESULTS', ('%s %s' % (exam.display_name, session)).strip())
    if etype == 'subjects':
        by = defaultdict(list)
        for r in results:
            for s_, v in ERD.jamb_pairs(r):
                by[s_].append(v)
        prev = (MockJAMBExam.query.filter(MockJAMBExam.id != exam.id, MockJAMBExam.branch_id == exam.branch_id,
                                          MockJAMBExam.exam_date < exam.exam_date)
                .order_by(MockJAMBExam.exam_date.desc()).first()) if exam.exam_date else None
        prev_avg = {}
        if prev:
            pb = defaultdict(list)
            for r in MockJAMBResult.query.filter_by(mock_exam_id=prev.id).all():
                for s_, v in ERD.jamb_pairs(r):
                    if v is not None:
                        pb[s_].append(v)
            prev_avg = {k: sum(v) / len(v) for k, v in pb.items() if v}
        ctx['candidates'] = len(results)
        ctx['totals'] = [r.total_score for r in results]
        doc = ERD.score_subjects_doc(ctx, by, cols, prev_avg, ('Mock %d' % prev.exam_number) if prev else None)
    else:
        cands = [{'name': r.student.full_name, 'student_id': r.student.student_id, 'total': r.total_score,
                  'results': ERD.jamb_pairs(r)} for r in results]
        doc = ERD.score_students_doc(ctx, cands, cols)
    stem = 'mock_jamb_%s_%s' % (exam.exam_number, 'subject_analysis' if etype == 'subjects' else 'results')
    return ERD.file_response(doc, fmt, stem)


@mock_jamb_bp.route('/exam/<int:exam_id>/export')
@login_required
def export_results(exam_id):
    """Export exam results to Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    results = (MockJAMBResult.query.filter_by(mock_exam_id=exam_id).join(Student)
               .options(contains_eager(MockJAMBResult.student))
               .order_by(MockJAMBResult.total_score.desc()).all())
    fmt = request.args.get('format', 'excel')
    if fmt in ('pdf', 'image', 'word'):
        return _branded_export(exam, results, fmt)
    lo, hi = request.args.get('min_score', type=int), request.args.get('max_score', type=int)
    results = [r for r in results if (lo is None or r.total_score >= lo) and (hi is None or r.total_score <= hi)]

    wb = Workbook()
    ws = wb.active
    ws.title = "Mock JAMB Results"
    
    # Styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1a5f4a", end_color="1a5f4a", fill_type="solid")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Title
    ws.merge_cells('A1:M1')
    ws['A1'] = f"{exam.name} - Results"
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws.merge_cells('A2:M2')
    ws['A2'] = f"Date: {exam.exam_date.strftime('%d %B %Y')}"
    ws['A2'].alignment = Alignment(horizontal='center')
    
    # Headers
    headers = ['Rank', 'Student ID', 'Name', 'Subject 1', 'Score 1', 'Subject 2', 'Score 2',
               'Subject 3', 'Score 3', 'Subject 4', 'Score 4', 'Total Score', 'Performance']
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
        cell.alignment = Alignment(horizontal='center')
    
    # Data
    for row_idx, result in enumerate(results, 5):
        ws.cell(row=row_idx, column=1, value=row_idx - 4).border = border
        ws.cell(row=row_idx, column=2, value=result.student.student_id).border = border
        ws.cell(row=row_idx, column=3, value=formula_guard(result.student.full_name)).border = border
        ws.cell(row=row_idx, column=4, value=result.subject1 or '').border = border
        ws.cell(row=row_idx, column=5, value=result.subject1_score or 0).border = border
        ws.cell(row=row_idx, column=6, value=result.subject2 or '').border = border
        ws.cell(row=row_idx, column=7, value=result.subject2_score or 0).border = border
        ws.cell(row=row_idx, column=8, value=result.subject3 or '').border = border
        ws.cell(row=row_idx, column=9, value=result.subject3_score or 0).border = border
        ws.cell(row=row_idx, column=10, value=result.subject4 or '').border = border
        ws.cell(row=row_idx, column=11, value=result.subject4_score or 0).border = border
        ws.cell(row=row_idx, column=12, value=result.total_score).border = border
        ws.cell(row=row_idx, column=13, value=result.performance_level).border = border
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 6
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 25
    for col in ['D', 'F', 'H', 'J']:
        ws.column_dimensions[col].width = 18
    for col in ['E', 'G', 'I', 'K']:
        ws.column_dimensions[col].width = 8
    ws.column_dimensions['L'].width = 12
    ws.column_dimensions['M'].width = 15
    
    filename = f"mock_jamb_{exam.exam_number}_{exam.session.name.replace('/', '_')}.xlsx"

    ws.delete_cols(2)        # drop the admission-number column from the printout
    from utils import exam_results_doc as ERD
    if 'breakdown' in ERD.picked(request.args.get('cols'), ERD.SCORE_COLS['students']) and results:
        ERD.xlsx_breakdown(ws, [r.total_score for r in results], len(results) + 7)
    return xlsx_response(wb, filename)


# =============================================================================
# API ENDPOINTS
# =============================================================================

@mock_jamb_bp.route('/api/exam/<int:exam_id>/stats')
@login_required
def api_exam_stats(exam_id):
    """API endpoint for exam statistics (for charts)"""
    stats = MockJAMBAnalytics.get_exam_statistics(exam_id)
    
    if not stats or not stats['statistics']:
        return jsonify({'error': 'No data available'}), 404
    
    return jsonify({
        'exam_name': stats['exam'].name,
        'student_count': stats['student_count'],
        'statistics': stats['statistics'],
        'distribution': stats['distribution'],
        'subject_analysis': stats['subject_analysis']
    })


@mock_jamb_bp.route('/api/student/<int:student_id>/progress')
@login_required
def api_student_progress(student_id):
    """API endpoint for student progress (for charts)"""
    require_branch_access(db.get_or_404(Student, student_id).branch_id)
    session_id = request.args.get('session_id', type=int)
    progress = MockJAMBAnalytics.get_student_progress(student_id, session_id)
    
    if not progress:
        return jsonify({'error': 'No data available'}), 404
    
    return jsonify(progress)


# =============================================================================
# ADMIN: publish an exam for the online sitting + set its duration
# =============================================================================

def _editable_blueprints():
    """[(subject key, sections)] the paper blueprint page edits: for each JAMB
    subject (and any subject with an imported syllabus), the SAME base
    blueprint the draw uses -- the imported syllabus's sections and counts when
    one exists, else the built-in default -- with no per-mock override."""
    from utils.jamb_blueprint import JAMB_BLUEPRINT, blueprint_for, norm_subject
    from models import MockJAMBSyllabus
    keys = list(JAMB_BLUEPRINT.keys())
    for row in MockJAMBSyllabus.query.all():
        k = norm_subject(row.subject_name or (row.subject.name if row.subject else ''))
        if k and k not in keys:
            keys.append(k)
    return [(k, blueprint_for(k)['sections']) for k in keys]


@mock_jamb_bp.route('/exam/<int:exam_id>/blueprint', methods=['GET', 'POST'])
@login_required
@csrf_protect
def exam_blueprint(exam_id):
    """Per-mock JAMB blueprint editor: tune how many questions each subject draws
    from each section. A value equal to the JAMB default stores nothing; real
    deviations are kept as a compact override on the mock."""
    import json
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    editable = _editable_blueprints()
    if request.method == 'POST':
        override = {}
        for subj_key, secs_base in editable:
            for s in secs_base:
                raw = request.form.get(f'{subj_key}__{s["section"]}')
                if raw in (None, ''):
                    continue
                try:
                    n = max(0, int(raw))
                except (TypeError, ValueError):
                    continue
                if n != s['count']:               # only store real deviations
                    override.setdefault(subj_key, {})[s['section']] = n
        exam.blueprint = json.dumps(override) if override else None
        exam.novel_title = _novel_from_form() or None
        sm = (request.form.get('source_mode') or 'bank').strip()
        exam.source_mode = sm if sm in ('bank', 'manual') else 'bank'
        levels = request.form.getlist('eligible_levels')
        exam.eligible_levels = ','.join(x.strip() for x in levels if x.strip()) or None
        if 'extra_bodies_present' in request.form:
            from utils.mock_jamb_sitting import SCHOOL_EXAM_BODIES as _SB
            picked = [b for b in request.form.getlist('extra_bodies') if b in _SB]
            exam.extra_bodies = ','.join(picked) or None
        db.session.commit()
        flash('Blueprint saved.' if override else 'Reset to the JAMB default.', 'success')
        return redirect(url_for('mock_jamb.exam_blueprint', exam_id=exam_id))

    current = {}
    if exam.blueprint:
        try:
            current = json.loads(exam.blueprint)
        except Exception:
            current = {}
    subjects_view = []
    for subj_key, secs_base in editable:
        ov = current.get(subj_key, {})
        secs = [{'section': s['section'], 'label': s['label'], 'passage': s['passage'],
                 'count': ov.get(s['section'], s['count']), 'default': s['count']}
                for s in secs_base]
        subjects_view.append({'key': subj_key, 'name': subj_key.title(),
                              'total': sum(x['count'] for x in secs),
                              'default_total': sum(x['default'] for x in secs),
                              'sections': secs,
                              'customised': any(x['count'] != x['default'] for x in secs)})
    # Bank stock per blueprint subject and section, so short sections stand out.
    from utils.jamb_blueprint import norm_subject
    from utils.mock_jamb_sitting import jamb_usable, SCHOOL_EXAM_BODIES, extra_bodies
    stock = {}
    key_of = {sb.id: norm_subject(sb.name) for sb in Subject.query.all()}
    sec_col = func.coalesce(MockJAMBQuestion.section, MockJAMBPassage.section)
    for sid, sec, n in (db.session.query(MockJAMBQuestion.subject_id, sec_col, func.count(MockJAMBQuestion.id))
                        .outerjoin(MockJAMBPassage, MockJAMBQuestion.passage_id == MockJAMBPassage.id)
                        .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                                MockJAMBQuestion.needs_image.isnot(True),
                                jamb_usable(MockJAMBQuestion, exam))
                        .group_by(MockJAMBQuestion.subject_id, sec_col).all()):
        k = key_of.get(sid)
        if k and sec:
            from utils.jamb_blueprint import canon_section
            sec = canon_section(sec)
            stock.setdefault(k, {})[sec] = stock.get(k, {}).get(sec, 0) + n
    for sv in subjects_view:
        st = stock.get(sv['key'], {})
        for x in sv['sections']:
            x['stock'] = st.get(x['section'], 0)
        sv['stock'] = sum(st.values())
        keys = {x['section'] for x in sv['sections']}
        # questions not yet sorted into this blueprint's sections (e.g. 'general'):
        # they still fill a paper when a section runs short
        sv['unsorted'] = sum(n for sec, n in st.items() if sec not in keys and sec != 'novel')
        sv['short'] = sum(1 for x in sv['sections'] if x['count'] and x['stock'] < x['count'])
    # Well-known JAMB recommended novels (suggestions; the field is free text).
    novel_cards, novel_pick, novel_other = _novel_choices(exam.novel_title or '')
    from models import SchoolClass
    from utils.helpers import get_sss3_class
    all_classes = SchoolClass.query.order_by(SchoolClass.level, SchoolClass.name).all()
    selected_levels = [x.strip() for x in (exam.eligible_levels or '').split(',') if x.strip()]
    sss3 = get_sss3_class()
    _on = extra_bodies(exam)
    _bc = dict(db.session.query(func.upper(MockJAMBQuestion.exam_body), func.count(MockJAMBQuestion.id))
               .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                       func.upper(MockJAMBQuestion.exam_body).in_(SCHOOL_EXAM_BODIES),
                       (MockJAMBQuestion.question_type.is_(None)) | (MockJAMBQuestion.question_type != 'theory'))
               .group_by(func.upper(MockJAMBQuestion.exam_body)).all())
    school_bodies = [{'body': b, 'count': _bc.get(b, 0), 'on': b in _on} for b in SCHOOL_EXAM_BODIES]
    return render_template('mock_jamb/blueprint.html', exam=exam, subjects=subjects_view,
                           school_bodies=school_bodies,
                           novel_title=exam.novel_title or '', novel_cards=novel_cards, novel_pick=novel_pick, novel_other=novel_other, novel_untagged=_novel_untagged(),
                           source_mode=exam.source_mode or 'bank',
                           all_classes=all_classes, selected_levels=selected_levels,
                           default_level=(sss3.name if sss3 else 'SSS3'),
                           urls={'questions': url_for('mock_jamb.questions', exam_id=exam.id),
                                 'bank': url_for('mock_jamb.bank'),
                                 'view': url_for('mock_jamb.view_exam', exam_id=exam.id),
                                 'self': url_for('mock_jamb.exam_blueprint', exam_id=exam.id)})


@mock_jamb_bp.route('/exam/<int:exam_id>/review-mode', methods=['POST'])
@login_required
@csrf_protect
def set_review_mode(exam_id):
    """When students may see the correct answers after submitting this mock."""
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    mode = request.form.get('review_mode')
    if mode in dict(MockJAMBExam.REVIEW_MODES):
        exam.review_mode = mode
        db.session.commit()
        flash('Answer review: ' + dict(MockJAMBExam.REVIEW_MODES)[mode].lower() + '.', 'success')
    return redirect(url_for('mock_jamb.questions', exam_id=exam_id))


@mock_jamb_bp.route('/exam/<int:exam_id>/publish', methods=['POST'])
@login_required
@csrf_protect
def toggle_publish(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    if not exam.is_published and exam.questions.count() == 0:
        # A bank-source mock owns no questions — it draws a unique paper per student
        # from the central bank — so it can publish as long as the bank holds
        # questions. Only a 'manual' mock (or an empty bank) blocks publishing.
        bank_has = db.session.query(MockJAMBQuestion.id).filter(
            MockJAMBQuestion.mock_exam_id.is_(None)).first() is not None
        if not (exam.source_mode == 'bank' and bank_has):
            if exam.source_mode != 'bank' and bank_has:
                msg = ('This mock is set to use its OWN questions but has none. Set its source to '
                       '"Question bank" so it draws a different paper per student from the bank, '
                       'or add questions to the mock.')
            else:
                msg = ('The question bank has no questions yet — add or download questions in the '
                       'Question Bank first, then publish. The mock draws each student a unique '
                       'paper from the bank.')
            flash(msg, 'error')
            return redirect(url_for('mock_jamb.questions', exam_id=exam_id))
    dur = request.form.get('duration_minutes', type=int)
    if dur and 5 <= dur <= 300:
        exam.duration_minutes = dur
    if 'questions_per_subject' in request.form:
        qps = request.form.get('questions_per_subject', type=int)
        exam.questions_per_subject = qps if (qps and qps > 0) else None
    exam.is_published = not exam.is_published
    db.session.commit()
    if exam.is_published:
        from utils import mock_figures
        mock_figures.sync(force=True)     # hold out figure questions with no picture
    flash('Online sitting opened for students.' if exam.is_published
          else 'Online sitting closed.', 'success')
    return redirect(url_for('mock_jamb.questions', exam_id=exam_id))


# =============================================================================
# STUDENT PORTAL: sit the mock JAMB online (shares the CBT portal login)
# =============================================================================

def _portal_guard(exam):
    """Ensure the exam is published and the student may sit it: same branch and
    an eligible class (SSS3 by default, configurable per mock)."""
    from flask import session
    from routes.cbt import _current_student
    from utils.mock_jamb_sitting import student_eligible
    student = _current_student()
    if not student:
        return None, None
    if not exam or not exam.is_published or not exam.is_active:
        return student, None
    if exam.branch_id and student.branch_id and exam.branch_id != student.branch_id:
        return student, None
    # student_eligible() costs 2 queries (class placement + the mock's eligible-
    # class lookup), neither of which can change mid-sitting -- but this guard
    # runs on every autosave too (every ~1-30s for the whole exam), so cache the
    # verdict in the student's own signed session instead of re-querying on
    # every save for the whole cohort's entire sitting duration.
    cache_key = f'mjb_elig_{exam.id}'
    cached = session.get(cache_key)
    if cached is None:
        cached = bool(student_eligible(exam, student))
        session[cache_key] = cached
    if not cached:
        return student, None
    return student, exam


def _payload_has_math(payload):
    """True if any served question/option/passage in the sitting_payload()
    output actually contains LaTeX — so the sitting page can skip loading
    MathJax (1.17MB, its single heaviest asset) for the typical mock that has
    no math notation at all."""
    from utils.mathjax_content import has_math_markup
    # Mock JAMB's own MathJax config has no $ / $$ delimiters (see
    # mathjax-setup.js) — matched here so a currency amount doesn't force a
    # 1.17MB load for a mock that has no actual LaTeX in it.
    for s in payload:
        for g in s.get('groups', []):
            passage = g.get('passage')
            if passage and has_math_markup(passage.body, dollar_delims=False):
                return True
            for qi in g.get('questions', []):
                if has_math_markup(qi['q'].question_text, *[t for _, t in qi['options']],
                                   dollar_delims=False):
                    return True
        for si in s.get('standalone', []):
            if has_math_markup(si['q'].question_text, *[t for _, t in si['options']],
                               dollar_delims=False):
                return True
    return False


@mock_jamb_portal_bp.route('/')
def portal_list():
    """Every student hits this landing page before sitting anything, so with many
    students loading it around the same time (right before a mass sitting) an
    N+1 here multiplies fast. Batches what the naive per-exam loop used to repeat:
    the student's class placement (exam-independent -- was re-queried once per
    exam), each distinct eligible_levels' class set, each distinct question pool
    (every bank-drawn exam shares the identical pool query), and every attempt
    lookup (now one IN query instead of one per exam)."""
    from routes.cbt import cbt_login_required, _current_student
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt
        from utils.mock_jamb_sitting import (
            candidate_subject_ids_from_pool, exam_subject_pool,
            eligible_class_ids, _exam_owns_questions)
        student = _current_student()
        exams = (MockJAMBExam.query.filter_by(is_published=True, is_active=True)
                 .order_by(MockJAMBExam.exam_date.desc()).all())
        exams = [e for e in exams
                 if not (e.branch_id and student.branch_id and e.branch_id != student.branch_id)]

        class_id = None
        try:
            from routes.cbt import _student_placement
            from utils.helpers import get_active_term
            class_id, _arm = _student_placement(student.id, get_active_term())
        except Exception:
            class_id = None

        elig_cache = {}
        def _eligible(e):
            key = (e.eligible_levels or '').strip().lower()
            if key not in elig_cache:
                elig_cache[key] = eligible_class_ids(e)
            ids = elig_cache[key]
            return not ids or class_id is None or class_id in ids
        exams = [e for e in exams if _eligible(e)]

        exam_ids = [e.id for e in exams]
        attempts = {a.mock_exam_id: a for a in MockJAMBAttempt.query.filter(
            MockJAMBAttempt.student_id == student.id,
            MockJAMBAttempt.mock_exam_id.in_(exam_ids)).all()} if exam_ids else {}

        pool_cache = {}
        rows = []
        for e in exams:
            key = e.id if _exam_owns_questions(e) else 'bank'
            if key not in pool_cache:
                pool_cache[key] = exam_subject_pool(e)
            subj_ids, subjects = pool_cache[key]
            subs = candidate_subject_ids_from_pool(subj_ids, subjects, student)
            if not subs:
                continue
            att = attempts.get(e.id)
            rows.append({'exam': e, 'subjects': len(subs),
                         'submitted': bool(att and att.status == 'Submitted'),
                         'in_progress': bool(att and att.status != 'Submitted'),
                         'score': att.total_score if att and att.status == 'Submitted' else None})
        return render_template('mock_jamb/portal_list.html', student=student, rows=rows,
                               record=_portal_record(student))
    return _inner()


def _portal_record(student):
    """The candidate's Mock JAMB history for the portal landing page: every
    recorded result in date order (one query), plus best / latest / change and
    whether each has an online result page to open. Best-effort."""
    from models import MockJAMBAttempt, MockJAMBResult
    try:
        rows = (db.session.query(MockJAMBResult, MockJAMBExam)
                .join(MockJAMBExam, MockJAMBResult.mock_exam_id == MockJAMBExam.id)
                .filter(MockJAMBResult.student_id == student.id)
                .order_by(MockJAMBExam.exam_date, MockJAMBExam.id).all())
        if not rows:
            return None
        online = {a.mock_exam_id for a in MockJAMBAttempt.query.filter(
            MockJAMBAttempt.student_id == student.id, MockJAMBAttempt.status == 'Submitted',
            MockJAMBAttempt.mock_exam_id.in_([e.id for _r, e in rows])).all()}
        items = []
        for r, e in rows:
            n = len(r.subjects_list) or 4
            items.append({'name': e.display_name, 'date': e.exam_date, 'total': r.total_score or 0,
                          'max': n * 100, 'exam_id': e.id, 'online': e.id in online,
                          'subjects': r.subjects_list})
        last = items[-1]
        best = max(items, key=lambda x: x['total'])
        change = (last['total'] - items[-2]['total']) if len(items) > 1 else None
        weakest = min(last['subjects'], key=lambda s: s['score']) if last['subjects'] else None
        return {'items': items, 'last': last, 'best': best, 'change': change, 'weakest': weakest,
                # chart scale: room above the best score and the 200 line
                'top': max(240, int(max(x['total'] for x in items) * 1.18))}
    except Exception:
        db.session.rollback()
        return None


@mock_jamb_portal_bp.route('/<int:exam_id>')
def portal_sit(exam_id):
    from routes.cbt import cbt_login_required
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt
        from utils.mock_jamb_sitting import sitting_payload, subject_ids_for_attempt
        exam = db.session.get(MockJAMBExam, exam_id)
        student, ok = _portal_guard(exam)
        if not ok:
            flash('This mock is not open for you.', 'error')
            return redirect(url_for('mock_jamb_portal.portal_list'))
        # Look up (don't create yet) any existing attempt so a reload/resume can
        # read its already-drawn subject list straight from the cached paper --
        # subject_ids_for_attempt() then skips candidate_subject_ids()'s exam-wide
        # pool scan entirely, which matters when a whole cohort is reloading the
        # same mock at once.
        att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=student.id).first()
        subject_ids = subject_ids_for_attempt(exam, student, att)
        if not subject_ids:
            flash('You have no subjects to sit in this mock.', 'error')
            return redirect(url_for('mock_jamb_portal.portal_list'))
        # Safety net: if the student's timer already elapsed while the tab was
        # closed, force-submit (grade) it now instead of resuming a dead attempt.
        # Mutates the same `att` object we already hold (identity-mapped), so no
        # re-fetch is needed to see the just-graded status below.
        from utils.mock_jamb_sitting import auto_submit_expired
        auto_submit_expired(exam=exam, student=student)
        if att and (att.status == 'Submitted' or att.submitted_at):
            return redirect(url_for('mock_jamb_portal.portal_done', exam_id=exam.id))
        if not att:
            att = MockJAMBAttempt(mock_exam_id=exam.id, student_id=student.id,
                                  duration_minutes=exam.duration_minutes or 120)
            db.session.add(att)
            try:
                db.session.commit()
            except IntegrityError:
                # A near-simultaneous request (double-tap on Start, or a client
                # retry over a flaky connection) already created this attempt --
                # fall back to it instead of a 500 on the unique_mock_attempt
                # constraint.
                db.session.rollback()
                att = MockJAMBAttempt.query.filter_by(
                    mock_exam_id=exam.id, student_id=student.id).first()
        saved = {a.question_id: a.selected_option for a in att.answers}
        # seconds left = duration - elapsed
        from utils.timeutil import server_now      # started_at is written with the server clock
        elapsed = (server_now() - att.started_at).total_seconds() if att.started_at else 0
        remaining = max(0, int((att.duration_minutes or 120) * 60 - elapsed))
        from utils.mock_jamb_sitting import is_calculation_subject
        payload = sitting_payload(exam, subject_ids, att)
        # Persist the freshly-drawn paper (cached on the attempt) so reloads/resume
        # and grading reuse it instead of re-scanning the bank on every load. Scoped
        # expire_on_commit=False so this commit doesn't expire the Subject/Question/
        # Passage objects already loaded into `payload` -- the very next line (and
        # the template render) touch them, and a normal commit would otherwise force
        # a fresh per-object reload of each one right after (one query per subject
        # and one per question).
        _sess = db.session()
        _sess.expire_on_commit = False
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        finally:
            _sess.expire_on_commit = True
        show_calc = any(s.get('subject') and is_calculation_subject(s['subject'].name)
                        for s in payload)
        show_math = _payload_has_math(payload)
        return render_template('mock_jamb/portal_sit.html', exam=exam, student=student,
                               subjects=payload, saved=saved, show_calc=show_calc,
                               show_math=show_math, attempt=att, remaining=remaining)
    return _inner()


@mock_jamb_portal_bp.route('/<int:exam_id>/save', methods=['POST'])
def portal_save(exam_id):
    from routes.cbt import cbt_login_required
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion
        exam = db.session.get(MockJAMBExam, exam_id)
        student, ok = _portal_guard(exam)
        if not ok:
            return jsonify({'error': 'closed'}), 403
        att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=student.id).first()
        if not att or att.status == 'Submitted' or att.submitted_at:
            return jsonify({'error': 'not-active'}), 400
        from utils.mock_jamb_sitting import attempt_expired
        if attempt_expired(att):          # server time is the authority, not the browser's timer
            return jsonify({'error': 'time-up'}), 409
        qid = request.form.get('question_id', type=int)
        opt = (request.form.get('option') or '').strip().upper()
        q = db.session.get(MockJAMBQuestion, qid)
        if not q or opt not in ('A', 'B', 'C', 'D', 'E'):
            return jsonify({'error': 'bad'}), 400
        # The question must belong to THIS mock's pool — its own rows for a legacy
        # mock, or the shared bank (mock_exam_id NULL) for a bank-drawn mock. (The
        # earlier `q.mock_exam_id == exam.id` check silently rejected every
        # bank-drawn answer, since those questions are owned by no exam.)
        from utils.mock_jamb_sitting import _pool_condition
        in_pool = db.session.query(MockJAMBQuestion.id).filter(
            MockJAMBQuestion.id == qid, _pool_condition(MockJAMBQuestion, exam)).first()
        if not in_pool:
            return jsonify({'error': 'bad'}), 400
        ans = MockJAMBAnswer.query.filter_by(attempt_id=att.id, question_id=qid).first()
        if not ans:
            ans = MockJAMBAnswer(attempt_id=att.id, question_id=qid)
            db.session.add(ans)
        ans.selected_option = opt
        ans.is_correct = (opt == (q.correct_option or '').upper())
        db.session.commit()
        return jsonify({'ok': True})
    return _inner()


@mock_jamb_portal_bp.route('/<int:exam_id>/save-batch', methods=['POST'])
def portal_save_batch(exam_id):
    """Save several answers in one request (the sitting batches queued changes).
    Accepts ``answers`` as ``qid:opt,qid:opt`` (form) or a JSON ``{qid: opt}`` map.
    Each question is validated against THIS mock's pool (own rows or the bank)."""
    from routes.cbt import cbt_login_required
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion
        from utils.mock_jamb_sitting import _pool_condition
        exam = db.session.get(MockJAMBExam, exam_id)
        student, ok = _portal_guard(exam)
        if not ok:
            return jsonify({'error': 'closed'}), 403
        att = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=student.id).first()
        if not att or att.status == 'Submitted' or att.submitted_at:
            return jsonify({'error': 'not-active'}), 400
        from utils.mock_jamb_sitting import attempt_expired
        if attempt_expired(att):          # time limit + the 2-minute grace for slow networks
            return jsonify({'error': 'time-up'}), 409

        raw = {}
        payload = request.get_json(silent=True) if request.is_json else None
        if isinstance(payload, dict):
            raw = payload.get('answers') if isinstance(payload.get('answers'), dict) else payload
        else:
            for tok in (request.form.get('answers') or '').split(','):
                if ':' in tok:
                    k, v = tok.split(':', 1)
                    raw[k.strip()] = v.strip()

        norm = {}
        for k, v in (raw or {}).items():
            try:
                qid = int(k)
            except (TypeError, ValueError):
                continue
            opt = (str(v) or '').strip().upper()
            if opt in ('A', 'B', 'C', 'D', 'E'):
                norm[qid] = opt
        if not norm:
            return jsonify({'ok': True, 'saved': 0})

        qs = {q.id: q for q in MockJAMBQuestion.query.filter(
            MockJAMBQuestion.id.in_(list(norm)), _pool_condition(MockJAMBQuestion, exam)).all()}
        existing = {a.question_id: a for a in MockJAMBAnswer.query.filter(
            MockJAMBAnswer.attempt_id == att.id,
            MockJAMBAnswer.question_id.in_(list(norm))).all()}
        saved = 0
        for qid, opt in norm.items():
            q = qs.get(qid)
            if not q:
                continue
            ans = existing.get(qid)
            if not ans:
                ans = MockJAMBAnswer(attempt_id=att.id, question_id=qid)
                db.session.add(ans)
            ans.selected_option = opt
            ans.is_correct = (opt == (q.correct_option or '').upper())
            saved += 1
        db.session.commit()
        return jsonify({'ok': True, 'saved': saved})
    return _inner()


@mock_jamb_portal_bp.route('/<int:exam_id>/submit', methods=['POST'])
def portal_submit(exam_id):
    from routes.cbt import cbt_login_required
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt
        from utils.mock_jamb_sitting import grade_attempt, queue_grading, async_grading_enabled
        exam = db.session.get(MockJAMBExam, exam_id)
        from routes.cbt import _current_student
        student = _current_student()
        att = (MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=student.id).first()
               if (exam and student) else None)
        if not att:
            flash('No attempt to submit.', 'error')
            return redirect(url_for('mock_jamb_portal.portal_list'))
        if att.status not in ('Submitted', 'Submitting'):
            # Queue grading so a whole cohort submitting at the deadline doesn't
            # grade synchronously on the web workers -- the done page shows a
            # brief "grading…" state and the jobs worker finalises within
            # seconds; if unreachable, portal_done() self-heals after a grace.
            if async_grading_enabled():
                queue_grading(att)
            else:
                grade_attempt(att)
        return redirect(url_for('mock_jamb_portal.portal_done', exam_id=exam_id))
    return _inner()


@mock_jamb_portal_bp.route('/<int:exam_id>/done')
def portal_done(exam_id):
    from routes.cbt import cbt_login_required, _current_student
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt, MockJAMBResult
        from utils.mock_jamb_sitting import grade_attempt
        from utils import timeutil
        student = _current_student()
        exam = db.session.get(MockJAMBExam, exam_id)
        att = (MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=student.id).first()
               if (exam and student) else None)
        if not att:
            return redirect(url_for('mock_jamb_portal.portal_sit', exam_id=exam_id))
        if att.status == 'Submitting':
            # Queued grading in flight. Self-heal: if the worker hasn't
            # finalised within a short grace, grade inline now so a student is
            # never stuck waiting on a dead/overloaded worker.
            grace = att.submitted_at and (timeutil.now() - att.submitted_at).total_seconds() > 60
            if grace:
                grade_attempt(att)
            else:
                return render_template('mock_jamb/portal_grading.html', exam=exam, student=student)
        if att.status != 'Submitted':
            return redirect(url_for('mock_jamb_portal.portal_sit', exam_id=exam_id))
        result = MockJAMBResult.query.filter_by(student_id=student.id, mock_exam_id=exam_id).first()
        stats, prev = _portal_done_stats(exam, student, att)
        return render_template('mock_jamb/portal_done.html', exam=exam, student=student,
                               attempt=att, result=result, stats=stats, prev=prev,
                               can_review=exam.answers_visible())
    return _inner()


@mock_jamb_portal_bp.route('/<int:exam_id>/review')
def portal_review(exam_id):
    """After submitting: every question the student was served, in the order
    and option order they saw, with their pick and the correct answer (plus the
    explanation where there is one). One subject per page and, by default, only
    the questions to look at again (wrong or not answered) — light on a slow
    connection. Only the candidate's own submitted paper, and only when the mock
    allows it (straight away / after the sitting closes / never)."""
    from routes.cbt import cbt_login_required, _current_student
    @cbt_login_required
    def _inner():
        from models import MockJAMBAttempt
        from utils.mock_jamb_sitting import sitting_payload, subject_ids_for_attempt
        student = _current_student()
        exam = db.session.get(MockJAMBExam, exam_id)
        att = (MockJAMBAttempt.query.filter_by(mock_exam_id=exam_id, student_id=student.id).first()
               if (exam and student) else None)
        if not att or att.status != 'Submitted':
            return redirect(url_for('mock_jamb_portal.portal_done', exam_id=exam_id) if att
                            else url_for('mock_jamb_portal.portal_list'))
        if not exam.answers_visible():
            flash('Your teacher will open the answers for this mock later.' if exam.review_mode == 'closed'
                  else 'Answers for this mock are not shown.', 'info')
            return redirect(url_for('mock_jamb_portal.portal_done', exam_id=exam_id))
        subject_ids = subject_ids_for_attempt(exam, student, att)
        if not subject_ids:
            return redirect(url_for('mock_jamb_portal.portal_done', exam_id=exam_id))
        sid = request.args.get('s', type=int)
        if sid not in subject_ids:
            sid = subject_ids[0]
        show = request.args.get('show') if request.args.get('show') in ('todo', 'wrong', 'skipped', 'correct', 'all') else 'todo'
        # Every subject's counts first: they read the whole paper, so building one
        # subject below can never leave a one-subject paper behind on an old
        # attempt saved before papers were cached.
        stats, _prev = _portal_done_stats(exam, student, att)
        payload = sitting_payload(exam, [sid], att)[0]
        picks = {a.question_id: (a.selected_option or None) for a in att.answers}
        rows, n = [], 0

        def row(qd, passage=None):
            nonlocal n
            n += 1
            q = qd['q']
            pick = picks.get(q.id)
            right = (q.correct_option or '').upper()
            state = 'skipped' if not pick else ('correct' if pick == right else 'wrong')
            opts = [{'label': 'ABCDE'[i], 'text': text, 'pick': letter == pick, 'right': letter == right}
                    for i, (letter, text) in enumerate(qd['options'])]
            shown_right = next((o['label'] for o in opts if o['right']), None)
            shown_pick = next((o['label'] for o in opts if o['pick']), None)
            rows.append({'n': n, 'q': q, 'state': state, 'options': opts, 'passage': passage,
                         'right': shown_right, 'pick': shown_pick})

        for g in payload['groups']:
            for qd in g['questions']:
                row(qd, g['passage'])
        for qd in payload['standalone']:
            row(qd)
        counts = {k: sum(1 for r in rows if r['state'] == k) for k in ('correct', 'wrong', 'skipped')}
        db.session.expire(att, ['paper'])     # read-only page: never save a rebuilt paper here
        from models import Subject
        tabs = [(x.id, x.name) for x in Subject.query.filter(Subject.id.in_(subject_ids)).all()]
        tabs.sort(key=lambda t: subject_ids.index(t[0]))
        from utils.mathjax_content import has_math_markup
        show_math = _payload_has_math([payload]) or any(
            r['q'].explanation and has_math_markup(r['q'].explanation, dollar_delims=False) for r in rows)
        return render_template('mock_jamb/portal_review.html', exam=exam, student=student, rows=rows,
                               counts=counts, tabs=tabs, sid=sid, subject=payload['subject'], show=show,
                               stats=stats, show_math=show_math)
    return _inner()


def _portal_done_stats(exam, student, att):
    """Per-subject answered/correct counts over the served paper and the
    candidate's previous Mock JAMB total (for a "vs last mock" cue).
    Best-effort: any failure just hides the extra detail on the result page."""
    from models import MockJAMBResult, Subject
    stats, prev = {}, None
    try:
        from utils.mock_jamb_sitting import subject_ids_for_attempt, subject_items
        ans = {a.question_id: a for a in att.answers}
        for sid in subject_ids_for_attempt(exam, student, att):
            _items, served = subject_items(exam, sid, att)
            subj = db.session.get(Subject, sid)
            if not subj:
                continue
            stats[subj.name] = {
                'total': len(served),
                'answered': sum(1 for q in served if ans.get(q) and ans[q].selected_option),
                'correct': sum(1 for q in served if ans.get(q) and ans[q].is_correct),
            }
    except Exception:
        stats = {}
    try:
        row = (MockJAMBResult.query.join(MockJAMBExam, MockJAMBResult.mock_exam_id == MockJAMBExam.id)
               .filter(MockJAMBResult.student_id == student.id,
                       MockJAMBResult.mock_exam_id != exam.id,
                       MockJAMBExam.exam_date <= exam.exam_date)
               .order_by(MockJAMBExam.exam_date.desc(), MockJAMBExam.id.desc()).first())
        if row:
            prev = {'name': row.exam.display_name if row.exam else 'last mock',
                    'total': row.total_score,
                    'subjects': {x['name']: x['score'] for x in row.subjects_list}}
    except Exception:
        prev = None
    return stats, prev


def _mockjamb_grade_job(app, payload):
    """utils.jobqueue handler: finalise a queued Mock JAMB grading job."""
    from models import db, MockJAMBAttempt
    from utils.mock_jamb_sitting import grade_attempt
    attempt_id = payload.get('attempt_id')
    att = db.session.get(MockJAMBAttempt, attempt_id) if attempt_id else None
    if not att or att.status == 'Submitted':
        return
    grade_attempt(att)


from utils import jobqueue as _mj_jobqueue   # noqa: E402
_mj_jobqueue.register('mockjamb_grade', _mockjamb_grade_job)


# ---------------------------------------------------------------------------
# Student portal: study past questions (practice with instant feedback, or a
# timed quiz). Logic in utils/study.py.
# ---------------------------------------------------------------------------
def _study_student():
    from routes.cbt import _current_student
    return _current_student()


@mock_jamb_portal_bp.route('/study')
def study_home():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        from utils import study_work
        row = study.daily(student, create=False)
        dsubs = study.daily_subjects(student)
        board = study_work.leaderboard(student) if study_work.leaderboard_on() else None
        from utils import study_paper as sp
        proj = study.projection(student)
        study.record_progress(student, proj)
        from utils import study_coach as sc
        try:
            plan_today = sc.plan_view(student, only_today=True)['today'] if sc.my_subjects(student) else []
        except Exception:
            db.session.rollback()
            plan_today = []
        from utils import word_of_day as wd
        try:
            word = wd.today()
        except Exception:
            db.session.rollback()
            word = None
        from utils import badges as _bd
        try:
            badge_sum = _bd.summary(student)
        except Exception:
            db.session.rollback()
            badge_sum = None
        from utils import study_buddy as _sbd
        _sbd.ensure_table()
        friends_waiting = _sbd.waiting(student) if _sbd.enabled() else None
        return render_template('mock_jamb/study_home.html', student=student, word=word, badge_sum=badge_sum,
                               friends_waiting=friends_waiting,
                               plan_today=plan_today, cards=sc.deck_counts(student),
                               fix=sp.mock_fix(student), paper_open=sp.in_progress(student) is not None,
                               past_papers=sp.history(student, 3), target=study.target_info(student),
                               sprint_ok=study.english_subject() is not None,
                               novel=study.novel_for_students(),
                               subjects=study.subjects_for(student), ov=study.overview(student),
                               jamb_focus=study.jamb_focus(student),
                               week_goal=sc.week_goal(student),
                               daily_row=row, daily_subjects=dsubs,
                               daily_streak=study.daily_streak(student),
                               daily_size=(row.total if row else study.daily_per_subject() * len(dsubs)),
                               proj=proj, countdown=study.countdown(student),
                               work=study_work.work_for(student), board=board,
                               fixed=study_work.fixed_for(student), revise=_revise_summary(student),
                               final_month=sc._final_safe(student, None), english=_english_card(student))
    return _inner()


def _english_card(student):
    """Study home: this week's novel reading and the weakest sound."""
    from utils import english_revision as er
    return er.card(student)


def _revise_summary(student):
    from utils import study_review as sr
    try:
        return sr.summary(student)
    except Exception:
        db.session.rollback()
        return None


@mock_jamb_portal_bp.route('/study/reports')
def study_my_reports():
    """The questions this student reported: fixed and checked ones in full
    with the right answer, open ones as "being checked". Opening it counts as
    seeing the "fixed" note."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        student = _study_student()
        items = study_work.my_reports(student)
        study_work.mark_fixed_seen(student)
        return render_template('mock_jamb/study_reports.html', student=student, items=items,
                               n_fixed=sum(1 for x in items if x['status'] == 'fixed'),
                               n_open=sum(1 for x in items if x['status'] == 'open'))
    return _inner()


@mock_jamb_portal_bp.route('/study/reports/seen', methods=['POST'])
@csrf_protect
def study_reports_seen():
    """The student read the "questions you reported were fixed" note."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        study_work.mark_fixed_seen(_study_student())
        if request.headers.get('X-Requested-With') == 'fetch':
            return jsonify({'ok': True})
        return redirect(url_for('mock_jamb_portal.study_home'))
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>')
def study_subject(subject_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        if not study.usable(subject_id).first():
            flash('There are no past questions for this subject yet.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        from utils import fact_sheets as _fs
        from utils import study_review as _sr
        try:
            revise = _sr.by_topic(student, subject_id)
        except Exception:
            db.session.rollback()
            revise = {}
        from utils import topic_groups as _tg
        noted = _published_note_topics(subject_id)
        from utils import note_places as _np
        reading = _np.last(student, subject_id)
        if reading and reading['topic'] not in noted:
            reading = None                              # that note is gone (unpublished or deleted)
        return render_template('mock_jamb/study_subject.html', student=student, subject=subject, revise=revise,
                               has_sheet=_fs.has_sheet(subject_id), reading=reading,
                               due=len(study.due_ids(student, subject_id)),
                               topics=study.topic_stats(student, subject_id),
                               opts=study.filter_options(subject_id),
                               total=study.usable(subject_id).count(),
                               mistakes=len(study.mistake_ids(student, subject_id)),
                               bookmarks=_study_bookmark_count(student, subject_id),
                               sizes=study.SIZES, noted=noted,
                               noted_groups=_tg.groups(subject, sorted(noted)),
                               rounds=study.recent_rounds(student, subject_id, limit=8),
                               repeats=__import__('utils.question_repeats', fromlist=['x']).counts_by_subject([subject_id]).get(subject_id, 0))
    return _inner()


@mock_jamb_portal_bp.route('/study/daily')
def study_daily():
    """Today's Daily mix: 3 questions from each of the student's JAMB subjects —
    one due for review, one from a weak topic, one new. Fixed for the day."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        row = study.daily(student)
        qs = study.daily_questions(row) if row else []
        if not qs:
            flash('No questions for a Daily mix yet — ask your school to add past questions for your subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        items = study.serialize(qs, student, variants=True)
        sched = study.review_schedule(student)
        from utils.study_paper import mock_wrong_ids
        missed = set(mock_wrong_ids(student))
        for it in items:                                   # say why each one is here
            it['why'] = 'review' if (it['id'] in sched or it['id'] in missed) else 'new'
        return render_template('mock_jamb/study_session.html', student=student, subject=None, mode='daily',
                               title='Daily mix', back_url=url_for('mock_jamb_portal.study_home'),
                               items=items, minutes=None, pick='daily', daily_row=row,
                               show_math=any(('\\(' in i['html'] or '\\[' in i['html']) for i in items),
                               show_calc=False, again_url=url_for('mock_jamb_portal.study_home'),
                               **_study_flags())
    return _inner()


@mock_jamb_portal_bp.route('/study/daily/done', methods=['POST'])
def study_daily_done():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        from models import local_now
        student = _study_student()
        row = study.daily(student, create=False)
        if row is None:
            return jsonify({'error': 'no daily mix today'}), 404
        d = request.get_json(silent=True) or {}
        try:
            row.correct = max(0, min(int(d.get('correct') or 0), row.total or 0))
        except (TypeError, ValueError):
            row.correct = 0
        if row.completed_at is None:
            row.completed_at = local_now()
        db.session.commit()
        return jsonify({'ok': True, 'streak': study.daily_streak(student)})
    return _inner()


@mock_jamb_portal_bp.route('/study/review')
def study_review():
    """The weekend review (Saturday and Sunday): this week's topics, the
    questions missed this week, then older topics due for revision."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_review as sr
        student = _study_student()
        day = sr.review_day(student)
        if not sr.is_open(day):
            flash('Your weekend review opens on Saturday. Keep studying this week: every topic you do goes into it.', 'info')
            return redirect(url_for('mock_jamb_portal.study_revise'))
        row = sr.review(student, day)
        qs = sr.questions(row) if row else []
        if not qs:
            flash('Nothing to review yet: practise a few topics this week and they come back here at the weekend.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        items = study.serialize(qs, student, variants=True)
        for it in items:
            it['why'] = 'review'
        return render_template('mock_jamb/study_session.html', student=student, subject=None, mode='review',
                               title='Weekend review', back_url=url_for('mock_jamb_portal.study_home'),
                               items=items, minutes=None, pick='review', daily_row=None,
                               show_math=any(('\\(' in i['html'] or '\\[' in i['html']) for i in items),
                               show_calc=False, again_url=url_for('mock_jamb_portal.study_home'),
                               **_study_flags())
    return _inner()


@mock_jamb_portal_bp.route('/study/review/done', methods=['POST'])
def study_review_done():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_review as sr
        student = _study_student()
        row = sr.review(student, sr.review_day(student), create=False)
        if row is None:
            return jsonify({'error': 'no review this week'}), 404
        sr.mark_done(row, (request.get_json(silent=True) or {}).get('correct'))
        return jsonify({'ok': True, 'correct': row.correct, 'total': row.total})
    return _inner()


@mock_jamb_portal_bp.route('/study/revise')
def study_revise():
    """Every topic the student has studied, with when it's due for revision."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_review as sr
        student = _study_student()
        rows = sr.schedule(student)
        nl, nl_total = sr.not_learnt(student)
        return render_template('mock_jamb/study_revise.html', student=student, rows=rows,
                               not_learnt=nl, not_learnt_total=nl_total, studied_min=sr.STUDIED_MIN,
                               due=[r for r in rows if r['status'] == 'due'],
                               later=[r for r in rows if r['status'] != 'due'],
                               review=sr.review_state(student, sched=rows), gaps=sr.GAPS,
                               fm=__import__('utils.study_coach', fromlist=['x'])._final_safe(student, None))
    return _inner()


def _study_bookmark_count(student, subject_id):
    from models import StudyBookmark
    return (StudyBookmark.query.join(MockJAMBQuestion, MockJAMBQuestion.id == StudyBookmark.question_id)
            .filter(StudyBookmark.student_id == student.id, MockJAMBQuestion.subject_id == subject_id).count())


@mock_jamb_portal_bp.route('/study/<int:subject_id>/go')
def study_session(subject_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        a = request.args
        mode = a.get('mode') if a.get('mode') in study.MODES else 'practice'
        pick = a.get('pick') if a.get('pick') in study.PICKS else 'all'
        n = a.get('n', type=int) or (10 if mode == 'drill' else 20)
        qtype = a.get('qtype') if a.get('qtype') in ('objective', 'theory') else None
        step = None
        if a.get('step') and a.get('topic'):          # Learn in steps: one round on one step
            from utils import topic_steps as ts
            step = ts.step_info(student, subject_id, a.get('topic'), a.get('step'))
            if step is None:
                return redirect(url_for('mock_jamb_portal.study_steps', subject_id=subject_id, topic=a.get('topic')))
            mode = 'practice'
            qs = ts.round_set(student, subject_id, a.get('topic'), a.get('step'))
        elif a.get('word', type=int):                 # Word of the day: its question, then a few like it
            from utils import word_of_day as wd
            wq = _study_question(a.get('word', type=int))
            mode = 'practice'
            qs = wd.more_like(student, wq) if wq is not None and wq.subject_id == subject_id else []
        else:
            qs = study.build_set(student, subject_id, mode='quiz' if mode == 'drill' else mode, n=n,
                                 year=(a.get('year') or None),
                                 body=(a.get('exam_body') or None), topic=(a.get('topic') or None),
                                 qtype=qtype, pick=pick)
        if not qs:
            if step:
                flash('No past questions on this step yet.', 'info')
                return redirect(url_for('mock_jamb_portal.study_steps', subject_id=subject_id, topic=a.get('topic')))
            flash('No questions match that choice — try fewer filters.', 'info')
            return redirect(url_for('mock_jamb_portal.study_subject', subject_id=subject_id))
        minutes = max(5, round(len(qs) * 0.9)) if mode == 'quiz' else None   # JAMB pace: ~54s a question
        items = study.serialize(qs, student, variants=True)
        if step:
            ts.mark_review(student, subject_id, a.get('topic'), a.get('step'), items)
        from utils.mock_jamb_sitting import is_calculation_subject
        lesson = None
        if a.get('topic') and mode != 'quiz':        # the topic's lesson, to look back at mid-practice
            from utils import topic_notes as tn
            note = tn.note_for(subject_id, a.get('topic'), published_only=True)
            lesson = tn.render(note.body) if note else None
        steps_url = url_for('mock_jamb_portal.study_steps', subject_id=subject_id, topic=a.get('topic')) if step else None
        if step:
            from markupsafe import Markup
            lesson = Markup(step['html']) if step['html'] else None    # just this step's lesson
            step = dict(step, url=steps_url, html=None)
        return render_template('mock_jamb/study_session.html', student=student, subject=subject, mode=mode,
                               title=('%s · %s' % (a.get('topic'), step['label'])) if step else subject.name,
                               lesson=lesson, lesson_topic=(step['label'] if step else a.get('topic')), step=step,
                               back_url=steps_url or url_for('mock_jamb_portal.study_subject', subject_id=subject_id),
                               items=items, minutes=minutes, pick=pick,
                               show_math=any(('\\(' in i['html'] or '\\[' in i['html'] or '\\(' in i['answer'])
                                             for i in items),
                               show_calc=is_calculation_subject(subject.name),
                               again_url=request.full_path, **_study_flags())
    return _inner()


def _study_question(qid):
    q = db.session.get(MockJAMBQuestion, qid) if qid else None
    return q if (q is not None and q.mock_exam_id is None) else None


@mock_jamb_portal_bp.route('/study/answer', methods=['POST'])
def study_answer():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        q = _study_question(int(d.get('qid') or 0))
        if q is None:
            return jsonify({'error': 'not found'}), 404
        raw = str(d.get('correct', '')).lower()
        ok = study.record(student, q, selected=d.get('selected'),
                          correct='partly' if raw == 'partly' else raw in ('1', 'true', 'yes'),
                          mode=d.get('mode') if d.get('mode') in ('daily', 'work', 'offline', 'drill', 'review') else 'practice',
                          confident=d.get('sure'), seconds=d.get('seconds'), variant=d.get('variant'))
        db.session.commit()
        return jsonify({'ok': True, 'correct': ok, 'key': study.variant_key(q, d.get('variant'))})
    return _inner()


@mock_jamb_portal_bp.route('/study/round', methods=['POST'])
def study_round():
    """The score for a finished practice set, timed quiz, quick drill or Learn
    in steps round, so it shows under "Your recent scores"."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        d = request.get_json(silent=True) or {}
        sid = d.get('subject_id')
        if sid and not study.subject_allowed(student, int(sid) if str(sid).isdigit() else 0):
            return jsonify({'error': 'subject'}), 403
        row = study.record_round(student, sid, d.get('mode'), d.get('correct'), d.get('answered'), d.get('asked'),
                                 topic=d.get('topic'), step=d.get('step'),
                                 question_ids=d.get('qids') if isinstance(d.get('qids'), list) else None)
        if row is None:
            return jsonify({'ok': False})
        db.session.commit()
        from routes.api_v1.study import _step_result
        return jsonify({'ok': True, 'id': row.id, 'step': _step_result(student, row.subject_id, d)})
    return _inner()


@mock_jamb_portal_bp.route('/study/round/<int:round_id>')
def study_round_review(round_id):
    """One of "Your recent scores" again: the score, the questions got wrong
    and their explanations. Only while the score is on the list (an hour)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        rv = study.round_review(student, round_id)
        if rv is None:
            flash('That set has left your recent scores (they show for an hour), so it can no longer be reviewed.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        return render_template('mock_jamb/study_round_review.html', student=student, rv=rv)
    return _inner()


@mock_jamb_portal_bp.route('/study/submit', methods=['POST'])
def study_submit():
    """A timed quiz handed in: mark every answer at once (blank = wrong)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        d = request.get_json(silent=True) or {}
        out = {}
        for row in (d.get('answers') or [])[:100]:
            try:
                q = _study_question(int(row.get('qid') or 0))
            except (TypeError, ValueError):
                q = None
            if q is None or q.question_type == 'theory':
                continue
            out[q.id] = {'correct': study.record(student, q, selected=row.get('selected'), mode='quiz',
                                                 confident=row.get('sure'), seconds=row.get('seconds'),
                                                 variant=row.get('variant')),
                         'key': study.variant_key(q, row.get('variant'))}
        db.session.commit()
        return jsonify({'ok': True, 'results': out})
    return _inner()


@mock_jamb_portal_bp.route('/study/bookmark', methods=['POST'])
def study_bookmark():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from models import StudyBookmark
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        q = _study_question(int(d.get('qid') or 0))
        if q is None:
            return jsonify({'error': 'not found'}), 404
        b = StudyBookmark.query.filter_by(student_id=student.id, question_id=q.id).first()
        if b:
            db.session.delete(b)
            on = False
        else:
            db.session.add(StudyBookmark(student_id=student.id, question_id=q.id))
            on = True
        db.session.commit()
        return jsonify({'ok': True, 'bookmarked': on})
    return _inner()


def _study_flags():
    from utils import study_work
    from models import QuestionReport
    return {'ai_on': study_work.ai_on(), 'report_reasons': QuestionReport.REASONS}


def _study_q_from(d):
    try:
        return _study_question(int(d.get('qid') or 0))
    except (TypeError, ValueError):
        return None


@mock_jamb_portal_bp.route('/study/note', methods=['POST'])
def study_note():
    """Save the student's own note on a question (empty text removes it)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        q = _study_q_from(d)
        if q is None:
            return jsonify({'error': 'not found'}), 404
        text = study.save_note(student, q.id, d.get('text'))
        db.session.commit()
        return jsonify({'ok': True, 'note': text or ''})
    return _inner()


@mock_jamb_portal_bp.route('/study/report', methods=['POST'])
def study_report():
    """'Something's wrong with this question' from a student."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        q = _study_q_from(d)
        if q is None:
            return jsonify({'error': 'not found'}), 404
        study_work.report(student, q, (d.get('reason') or '').strip(), d.get('note') or '', d.get('variant'))
        db.session.commit()
        return jsonify({'ok': True})
    return _inner()


@mock_jamb_portal_bp.route('/study/format-fix', methods=['POST'])
def study_format_fix():
    """"Fix the formatting" from the report box (see utils.question_format)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import question_format as qf
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        action = d.get('action') or 'propose'
        q = _study_q_from(d)
        if q is None or action not in ('propose', 'accept', 'reject'):
            return jsonify({'error': 'not found'}), 404
        return jsonify(ok=True, **qf.respond(student, q, action, d.get('fix_id'), str(d.get('note') or '')[:400],
                                    reason=str(d.get('reason') or 'broken_text')))
    return _inner()


@mock_jamb_portal_bp.route('/study/picture-fix', methods=['POST'])
def study_picture_fix():
    """"Fix the picture" from the report box (see utils.picture_fix)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import picture_fix as pf
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        action = d.get('action') or 'propose'
        q = _study_q_from(d)
        if q is None or action not in ('propose', 'accept', 'reject'):
            return jsonify({'error': 'not found'}), 404
        return jsonify(ok=True, **pf.respond(student, q, action, d.get('fix_id'), d.get('choice'),
                                             str(d.get('note') or '')[:400]))
    return _inner()


@mock_jamb_portal_bp.route('/study/explain', methods=['POST'])
def study_explain():
    """Why is the key right? A saved explanation, or (when the school turned it
    on) one written once by AI and then reused for every student."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        student = _study_student()
        d = request.get_json(silent=True) or request.form
        q = _study_q_from(d)
        if q is None:
            return jsonify({'error': 'not found'}), 404
        return jsonify(study_work.explain(q, student))
    return _inner()


@mock_jamb_portal_bp.route('/study/leaderboard')
def study_leaderboard():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        if not study_work.leaderboard_on():
            return redirect(url_for('mock_jamb_portal.study_home'))
        student = _study_student()
        return render_template('mock_jamb/study_leaderboard.html', student=student,
                               board=study_work.leaderboard(student, top=30))
    return _inner()


@mock_jamb_portal_bp.route('/study/work/<int:work_id>')
def study_work_session(work_id):
    """Study work a teacher set: the same fixed questions for the whole class."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_work
        from models import StudyAssignment
        student = _study_student()
        a = db.get_or_404(StudyAssignment, work_id)
        if not study_work.student_can_do(student, a):
            flash('That study work is for another class.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        qs = study_work.work_questions(a)
        if not qs:
            flash('That study work has no questions left in the bank — tell your teacher.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        items = study.serialize(qs, student)
        return render_template('mock_jamb/study_session.html', student=student, subject=a.subject, mode='work',
                               title=a.title, back_url=url_for('mock_jamb_portal.study_home'),
                               items=items, minutes=None, pick='work', daily_row=None, work=a,
                               show_math=any(('\\(' in i['html'] or '\\[' in i['html']) for i in items),
                               show_calc=False, again_url=request.path, **_study_flags())
    return _inner()


@mock_jamb_portal_bp.route('/study/work/<int:work_id>/done', methods=['POST'])
def study_work_done(work_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_work
        from models import StudyAssignment
        student = _study_student()
        a = db.get_or_404(StudyAssignment, work_id)
        if not study_work.student_can_do(student, a):
            return jsonify({'error': 'not yours'}), 403
        d = request.get_json(silent=True) or {}
        try:
            correct = int(d.get('correct') or 0)
        except (TypeError, ValueError):
            correct = 0
        r = study_work.finish_work(student, a, correct)
        return jsonify({'ok': True, 'best': r.correct, 'total': r.total})
    return _inner()


# ---- offline study: download a set while online, answer with no data -------
@mock_jamb_portal_bp.route('/study/offline')
def study_offline():
    """The offline study page. The service worker keeps a copy, so it opens
    with no connection; the sets themselves live in the browser."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        resp = make_response(render_template('mock_jamb/study_offline.html', student=_study_student()))
        resp.headers['Cache-Control'] = 'no-cache'
        return resp
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/pack')
def study_pack(subject_id):
    """A set of questions (JSON) to keep for offline study."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        a = request.args
        pick = a.get('pick') if a.get('pick') in study.PICKS else 'all'
        n = max(5, min(a.get('n', type=int) or 40, 60))
        qs = study.build_set(student, subject_id, mode='practice', n=n, topic=(a.get('topic') or None),
                             year=(a.get('year') or None), pick=pick, qtype='objective')
        items = study.serialize(qs, student)
        from models import local_now
        return jsonify({'subject': subject.name, 'subject_id': subject.id, 'items': items,
                        'pick': pick, 'topic': a.get('topic') or '', 'saved_at': local_now().isoformat()})
    return _inner()


@mock_jamb_portal_bp.route('/study/sync', methods=['POST'])
def study_sync():
    """Answers given offline, sent once the phone is back online."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        from models import StudyAnswer, local_now
        student = _study_student()
        d = request.get_json(silent=True) or {}
        now = local_now()
        saved = 0
        for row in (d.get('answers') or [])[:500]:
            q = _study_q_from(row)
            if q is None or q.question_type == 'theory':
                continue
            at = None
            try:
                at = datetime.fromisoformat(str(row.get('at') or '')[:19])
            except ValueError:
                at = None
            if at is None or at > now or at < now - timedelta(days=60):
                at = now
            study.record(student, q, selected=row.get('selected'), mode='offline', variant=row.get('variant'))
            db.session.flush()
            last = StudyAnswer.query.filter_by(student_id=student.id, question_id=q.id).order_by(
                StudyAnswer.id.desc()).first()
            if last is not None:
                last.created_at = at
            saved += 1
        db.session.commit()
        return jsonify({'ok': True, 'saved': saved})
    return _inner()


# ---------------------------------------------------------------------------
# Staff: the student study area — study work for a class, settings, and the
# question reports students send while studying.
# ---------------------------------------------------------------------------
def _study_subject_topics():
    """{subject_id: {'name', 'topics': [...], 'years': [...]}} for subjects with
    objective questions students can study."""
    from utils import study
    from utils.coded_topics import label_maps, label
    out = {}
    Q = MockJAMBQuestion
    base = study.usable().filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))
    rows = base.with_entities(Q.subject_id, Q.syllabus_item_code, Q.topic, Q.subtopic, Q.exam_year).distinct().all()
    sids = {r[0] for r in rows}
    if not sids:
        return out
    maps, coded = label_maps(sids)
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(sids)).all()}
    for sid, code, topic, sub, year in rows:
        d = out.setdefault(sid, {'name': names.get(sid, ''), 'topics': set(), 'years': set()})
        t, _s = label(sid, code, topic, sub, maps, coded)
        if t and t != 'Not yet coded':
            d['topics'].add(t)
        if year and str(year).strip():
            d['years'].add(str(year))
    for d in out.values():
        d['topics'] = sorted(d['topics'], key=str.lower)
        d['years'] = sorted(d['years'], reverse=True)
    return dict(sorted(out.items(), key=lambda kv: kv[1]['name'].lower()))


@mock_jamb_bp.route('/study')
@login_required
def study_admin():
    """Study area for staff: set study work for a class and follow it; school
    settings for the student study pages (exam date, leaderboard, AI)."""
    from models import StudyAssignment, StudyAssignmentResult, SchoolClass, ClassArm
    from utils import study, study_work
    works = StudyAssignment.query.order_by(StudyAssignment.created_at.desc()).limit(200).all()
    done = dict(db.session.query(StudyAssignmentResult.assignment_id, func.count(StudyAssignmentResult.id))
                .filter(StudyAssignmentResult.completed_at.isnot(None),
                        StudyAssignmentResult.assignment_id.in_([w.id for w in works] or [-1]))
                .group_by(StudyAssignmentResult.assignment_id).all())
    classes = SchoolClass.query.order_by(SchoolClass.level, SchoolClass.name).all()
    arms = ClassArm.query.order_by(ClassArm.name).all()
    cls_names = {c.id: c.name for c in classes}
    arm_names = {a.id: a.name for a in arms}
    sizes = {}
    for w in works:
        k = (w.class_id, w.arm_id)
        if k not in sizes:
            sizes[k] = len(study_work.class_students(*k))
    cfg = study_work._ai_cfg()
    from utils import automations
    from utils import question_repeats as qr
    from models import Subject as _Sub, BackgroundJob
    rep_counts = qr.counts_by_subject(None)
    rep_subjects = sorted(((db.session.get(_Sub, sid).name, n) for sid, n in rep_counts.items() if n), key=lambda x: -x[1])
    try:
        rep_job = (BackgroundJob.query.filter_by(kind='question_repeats').order_by(BackgroundJob.id.desc()).first())
    except Exception:
        db.session.rollback()
        rep_job = None
    try:
        from models import QuestionTemplate
        variants_waiting = QuestionTemplate.query.filter(QuestionTemplate.status == 'pending').count()
    except Exception:
        db.session.rollback()
        variants_waiting = 0
    return render_template('mock_jamb/study_admin.html', variants_waiting=variants_waiting, works=works, rep_subjects=rep_subjects, rep_job=rep_job, done=done, sizes=sizes,
                           classes=classes, arms=[a for a in arms if not getattr(a, 'is_default', False)],
                           cls_names=cls_names, arm_names=arm_names,
                           subjects=_study_subject_topics(), work_sizes=study_work.WORK_SIZES,
                           exam_date=study.exam_date(), leaderboard=bool(study.setting(study.SETTING_LEADERBOARD, False)),
                           challenges=bool(study.setting(study.SETTING_CHALLENGES, True)),
                           qtypes=study.question_type_choice()[0] if study.question_type_choice()[1] else 'auto', qtype_choices=study.QTYPES,
                           qtypes_note=study.question_types_note(), can_set_qtypes=is_admin(),
                           ai_enabled=bool(study.setting(study.SETTING_AI, False)), ai_model=cfg['model'],
                           ai_models=study.AI_MODELS, ai_ready=(cfg['installed'] and cfg['has_key']),
                           ai_installed=cfg['installed'],
                           parent_weekly=automations.is_enabled('study_parent_weekly'),
                           reports_open=study_work.open_report_count(),
                           novel_chosen=(study.setting(study.SETTING_NOVEL, '') or ''),
                           novel_list=__import__('utils.myschool', fromlist=['x']).novel_catalogue(),
                           novel_custom={(r.get('title') or '').strip().lower() for r in
                                         __import__('utils.myschool', fromlist=['x']).custom_novels()},
                           novel_auto=__import__('utils.myschool', fromlist=['x']).current_novel(study.utme_year()),
                           novel_titles=(study.novel_titles(study.english_subject().id) if study.english_subject() else []),
                           today=_local_today(), index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/study/work/new', methods=['POST'])
@login_required
@csrf_protect
def study_work_create():
    from utils import study_work
    f = request.form
    sid = f.get('subject_id', type=int)
    cid = f.get('class_id', type=int)
    if not sid or not cid:
        flash('Choose a subject and a class.', 'error')
        return redirect(url_for('mock_jamb.study_admin'))
    due = None
    if f.get('due_date'):
        try:
            due = datetime.strptime(f.get('due_date'), '%Y-%m-%d').date()
        except ValueError:
            due = None
    from flask import session as _sess
    a = study_work.create_work(f.get('title') or '', sid, cid, arm_id=f.get('arm_id', type=int),
                               topic=(f.get('topic') or None), year=(f.get('year') or None),
                               n=f.get('n', type=int) or 20, due=due, note=f.get('note'),
                               by=_sess.get('user_id'))
    if a is None:
        flash('No questions match that subject, topic and year — try a wider choice.', 'error')
        return redirect(url_for('mock_jamb.study_admin'))
    flash(f'Study work set: {a.total} questions. Students see it on their study page.', 'success')
    return redirect(url_for('mock_jamb.study_work_view', work_id=a.id))


@mock_jamb_bp.route('/study/work/<int:work_id>')
@login_required
def study_work_view(work_id):
    from models import StudyAssignment, SchoolClass, ClassArm
    from utils import study_work
    a = db.get_or_404(StudyAssignment, work_id)
    cls = db.session.get(SchoolClass, a.class_id)
    arm = db.session.get(ClassArm, a.arm_id) if a.arm_id else None
    return render_template('mock_jamb/study_work_view.html', a=a, cls=cls, arm=arm,
                           prog=study_work.work_progress(a), today=_local_today(),
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/study/work/<int:work_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def study_work_delete(work_id):
    from models import StudyAssignment, StudyAssignmentResult
    a = db.get_or_404(StudyAssignment, work_id)
    StudyAssignmentResult.query.filter_by(assignment_id=a.id).delete()
    db.session.delete(a)
    db.session.commit()
    flash('Study work removed.', 'success')
    return redirect(url_for('mock_jamb.study_admin'))


@mock_jamb_bp.route('/study/settings', methods=['POST'])
@login_required
@csrf_protect
def study_settings():
    from models import SchoolSettings
    from utils import study, automations
    f = request.form
    raw = (f.get('exam_date') or '').strip()
    if raw:
        try:
            datetime.strptime(raw, '%Y-%m-%d')
        except ValueError:
            raw = ''
    SchoolSettings.set(study.SETTING_EXAM_DATE, raw, 'string', 'JAMB exam date for the study countdown')
    SchoolSettings.set(study.SETTING_LEADERBOARD, bool(f.get('leaderboard')), 'bool', 'Weekly study leaderboard')
    SchoolSettings.set(study.SETTING_CHALLENGES, bool(f.get('challenges')), 'bool', 'Students can challenge classmates in the app')
    if f.get('qtypes') in dict(study.QTYPES) and is_admin():
        study.set_question_types(f.get('qtypes'))
    if 'novel' in f:
        SchoolSettings.set(study.SETTING_NOVEL, (f.get('novel') or '').strip()[:150], 'string',
                           'Novel students study (empty = automatic)')
    SchoolSettings.set(study.SETTING_AI, bool(f.get('ai')), 'bool', 'AI explanations in the study area')
    m = f.get('ai_model') or ''
    if m in dict(study.AI_MODELS):
        SchoolSettings.set(study.SETTING_AI_MODEL, m, 'string', 'Model for study explanations')
    try:
        automations.set_enabled('study_parent_weekly', bool(f.get('parent_weekly')))
    except Exception:
        pass
    db.session.commit()
    flash('Study area settings saved.', 'success')
    return redirect(url_for('mock_jamb.study_admin') + '#settings')


@mock_jamb_bp.route('/bank/reports')
@login_required
def bank_reports():
    """Questions students reported while studying (and ones the AI explainer
    thinks have the wrong key): fix, mark as needing a picture, or dismiss."""
    from models import QuestionReport
    from utils import study_work, mock_figures
    status = request.args.get('status') if request.args.get('status') in ('open', 'fixed', 'dismissed') else 'open'
    subject_id = request.args.get('subject_id', type=int)
    all_groups = study_work.grouped_reports(status, subject_id)
    from utils.answer_ai import suggested
    # every AI pick on the list (for "Accept all"), but only one page of questions is shown
    all_picks = {g['question'].id: p for g in all_groups for p in [suggested(g['question'], g['reports'])] if p} \
        if status == 'open' else {}
    per = 20
    pages = max(1, (len(all_groups) + per - 1) // per)
    page = min(max(1, request.args.get('page', 1, type=int)), pages)
    groups = all_groups[(page - 1) * per: page * per]
    # the page's subjects and passages in two queries, not one per question
    from sqlalchemy.orm import selectinload
    if groups:
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([g['question'].id for g in groups])).options(
            selectinload(MockJAMBQuestion.subject), selectinload(MockJAMBQuestion.passage)).all()
    pager = {'page': page, 'pages': pages, 'total': len(all_groups), 'per_page': per,
             'prev': page - 1 if page > 1 else None, 'next': page + 1 if page < pages else None}
    counts = dict(db.session.query(QuestionReport.status, func.count(func.distinct(QuestionReport.question_id)))
                  .group_by(QuestionReport.status).all())
    subj = dict(db.session.query(MockJAMBQuestion.subject_id, func.count(func.distinct(QuestionReport.question_id)))
                .join(QuestionReport, QuestionReport.question_id == MockJAMBQuestion.id)
                .filter(QuestionReport.status == status).group_by(MockJAMBQuestion.subject_id).all())
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(list(subj) or [-1])).all()}
    students = {s.id: s for s in Student.query.filter(Student.id.in_(
        {r.student_id for g in groups for r in g['reports'] if r.student_id} or {-1})).all()}
    # Running mock sittings that still hold each question (so staff can swap it out).
    from utils.mock_running import running_use_many
    running = {qid: u for qid, u in running_use_many([g['question'].id for g in groups]).items() if u['can_swap']}
    return render_template('mock_jamb/bank_reports.html', groups=groups, status=status, counts=counts, running=running,
                           swap_urls={qid: url_for('mock_jamb.bank_swap_running', question_id=qid) for qid in running},
                           subject_id=subject_id, subject_counts=sorted(((k, names.get(k, ''), v) for k, v in subj.items()),
                                                                       key=lambda x: x[1].lower()),
                           subject_names=names, students=students, src_link=mock_figures.source_link,
                           # what a student saw when they reported new numbers (not the bank's own numbers)
                           shown=_report_shown(groups),
                           # for the staff app, which can't call src_link or follow q.passage
                           sources={g['question'].id: mock_figures.source_link(g['question'])[0] for g in groups},
                           ai_picks={g['question'].id: all_picks[g['question'].id] for g in groups if g['question'].id in all_picks},
                           ai_pick_ids=list(all_picks), pager=pager,
                           passages={g['question'].id: {'title': g['question'].passage.title, 'body': g['question'].passage.body}
                                     for g in groups if g['question'].passage is not None},
                           index_url=url_for('mock_jamb.index'), bank_url=url_for('mock_jamb.bank'))


@mock_jamb_bp.route('/bank/format-fixes')
@login_required
def bank_format_fixes():
    """Questions students fixed with "Fix the formatting": before and after,
    who, when, and Undo. JSON for the staff app."""
    import json as _json
    from models import QuestionFormatFix
    from utils import question_format as qf
    page = max(1, request.args.get('page', 1, type=int))
    per = 30
    base = QuestionFormatFix.query.filter(QuestionFormatFix.status.in_(('applied', 'undone')))
    total = base.count()
    rows = base.order_by(QuestionFormatFix.id.desc()).offset((page - 1) * per).limit(per).all()
    qs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([r.question_id for r in rows] or [-1]))}
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_({q.subject_id for q in qs.values()} or {-1}))}
    studs = {s.id: s for s in Student.query.filter(Student.id.in_({r.student_id for r in rows if r.student_id} or {-1}))}
    items = []
    for r in rows:
        q = qs.get(r.question_id)
        st = studs.get(r.student_id)
        after = _json.loads(r.after or 'null')
        items.append({'id': r.id, 'question_id': r.question_id, 'status': r.status,
                      'subject': names.get(q.subject_id, '') if q else '', 'topic': (q.topic or '') if q else '',
                      'student': ('%s %s' % (st.first_name or '', st.surname or '')).strip() if st else '',
                      'at': r.applied_at.strftime('%d %b %Y, %H:%M') if r.applied_at else '',
                      'before': qf.html_of(_json.loads(r.before)), 'after': qf.html_of(after) if after else None,
                      # Undo only while the fix is still what the question says
                      'can_undo': r.status == 'applied' and q is not None and after == qf.snapshot(q)})
    # pictures fixed ("Fix the picture"): newest first, one page
    from models import QuestionPictureFix
    prows = (QuestionPictureFix.query.filter(QuestionPictureFix.status.in_(('applied', 'undone')))
             .order_by(QuestionPictureFix.id.desc()).limit(60).all())
    pqs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([r.question_id for r in prows] or [-1]))}
    pnames = {s.id: s.name for s in Subject.query.filter(Subject.id.in_({q.subject_id for q in pqs.values()} or {-1}))}
    pstuds = {s.id: s for s in Student.query.filter(Student.id.in_({r.student_id for r in prows if r.student_id} or {-1}))}
    pictures = []
    for r in prows:
        q, st = pqs.get(r.question_id), pstuds.get(r.student_id)
        pictures.append({'id': r.id, 'question_id': r.question_id, 'status': r.status, 'before': r.before_url,
                         'after': r.chosen_url, 'kind': 'Redrawn' if r.chosen == 'redraw' else 'Cleaned up',
                         'subject': pnames.get(q.subject_id, '') if q else '', 'topic': (q.topic or '') if q else '',
                         'student': ('%s %s' % (st.first_name or '', st.surname or '')).strip() if st else '',
                         'at': r.applied_at.strftime('%d %b %Y, %H:%M') if r.applied_at else '',
                         'can_undo': r.status == 'applied' and q is not None and q.image_url == r.chosen_url})
    pages = max(1, (total + per - 1) // per)
    data = {'items': items, 'total': total, 'page': page, 'pages': pages, 'pictures': pictures}
    if request.headers.get('X-Requested-With') == 'fetch':
        return jsonify(data)
    return render_template('mock_jamb/bank_format_fixes.html', **data, bank_url=url_for('mock_jamb.bank'),
                           reports_url=url_for('mock_jamb.bank_reports'), index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/bank/format-fixes/<int:fix_id>/undo', methods=['POST'])
@login_required
@csrf_protect
def bank_format_fix_undo(fix_id):
    from flask_login import current_user
    from utils import question_format as qf
    ok = qf.undo(fix_id, getattr(current_user, 'id', None))
    msg = 'Put back as it was.' if ok else 'This fix can\'t be undone: the question was changed again since.'
    if request.headers.get('X-Requested-With') == 'fetch':
        return jsonify(ok=ok, message=msg), (200 if ok else 409)
    flash(msg, 'success' if ok else 'warning')
    return redirect(url_for('mock_jamb.bank_format_fixes'))


@mock_jamb_bp.route('/bank/picture-fixes/<int:fix_id>/undo', methods=['POST'])
@login_required
@csrf_protect
def bank_picture_fix_undo(fix_id):
    from flask_login import current_user
    from utils import picture_fix as pf
    ok = pf.undo(fix_id, getattr(current_user, 'id', None))
    msg = 'The old picture is back.' if ok else 'This fix can\'t be undone: the picture was changed again since.'
    if request.headers.get('X-Requested-With') == 'fetch':
        return jsonify(ok=ok, message=msg), (200 if ok else 409)
    flash(msg, 'success' if ok else 'warning')
    return redirect(url_for('mock_jamb.bank_format_fixes'))


def _report_shown(groups):
    from utils import question_variants as qv
    from utils.mathtext import question_html
    out = {}
    for rid, v in qv.shown_for_reports([r.id for g in groups for r in g['reports']]).items():
        out[rid] = {'html': str(question_html(v.get('text') or '')), 'correct': v.get('correct'), 'selected': v.get('selected'),
                    'options': [[L, str(question_html(t))] for L, t in v.get('options') or []],
                    'text': v.get('text') or '', 'plain_options': v.get('options') or []}
    return out


@mock_jamb_bp.route('/bank/reports/<int:question_id>/resolve', methods=['POST'])
@login_required
@csrf_protect
def bank_report_resolve(question_id):
    from utils import study_work
    from flask import session as _sess
    q = db.get_or_404(MockJAMBQuestion, question_id)
    action = request.form.get('action')
    if action == 'accept_ai':
        return _accept_ai_answer(q)
    if action == 'needs_picture':
        q.needs_image = True
        q.image_required = True
        q.image_not_needed = False
        status = 'fixed'
    elif action == 'dismissed':
        status = 'dismissed'
    else:
        status = 'fixed'
    if action == 'fixed' and request.form.get('clear_ai') and q.explanation_source == 'ai':
        q.explanation, q.explanation_source = None, None
    if q.ai_answer_check == 'differ':
        # the AI answer check's dispute is settled: dismissed = the key stays
        # (don't re-report it on the next run); fixed = check it afresh
        if status == 'dismissed':
            q.ai_answer_check = 'kept'
        else:
            q.ai_answer_check = q.ai_answer = q.ai_checked_at = None
    n = study_work.resolve_reports(q.id, status, by=_sess.get('user_id'))
    db.session.commit()
    from utils import mock_running
    rem = mock_running.remark(q) if status == 'fixed' else {'answers': 0, 'results': 0}
    use = mock_running.running_use(q.id)
    if request.headers.get('X-Requested-With') == 'fetch':
        return jsonify({'ok': True, 'resolved': n, 'remarked': rem, 'running': use,
                        'swap_url': url_for('mock_jamb.bank_swap_running', question_id=q.id)})
    flash({'needs_picture': 'Sent to the Needs images list.', 'dismissed': 'Report dismissed.'}.get(action, 'Marked as fixed.'), 'success')
    return redirect(request.form.get('next') or url_for('mock_jamb.bank_reports'))


@mock_jamb_bp.route('/bank/question/<int:question_id>/swap-running', methods=['GET', 'POST'])
@login_required
@csrf_protect
def bank_swap_running(question_id):
    """Running mock sittings and a reported question: GET says how many
    papers hold it (JSON); POST swaps it, where the student hasn't answered
    it yet, for a clean question on the same topic (utils.mock_running)."""
    from utils import mock_running
    q = db.get_or_404(MockJAMBQuestion, question_id)
    if request.method == 'GET':
        return jsonify(ok=True, running=mock_running.running_use(q.id))
    res = mock_running.swap_out(q)
    db.session.commit()
    if res['swapped']:
        from utils.audit import log_action
        log_action('mock_jamb.bank_swap_running', detail=f"{res['swapped']} papers", target_type='mock_jamb_question',
                   target_id=q.id)
    msg = mock_running.summary_text(res)
    if request.headers.get('X-Requested-With') == 'fetch':
        return jsonify(ok=True, message=msg, **res)
    flash(msg, 'success' if res['swapped'] else 'info')
    return redirect(request.form.get('next') or url_for('mock_jamb.bank_reports'))


def _accept_ai_answer(q):
    """Reported questions: take the AI's answer as the key, have it write the
    solution, and close the question's reports."""
    from models import QuestionReport
    from utils import answer_ai, study_work
    from flask import session as _sess
    fetch = request.headers.get('X-Requested-With') == 'fetch'
    back = request.form.get('next') or url_for('mock_jamb.bank_reports')
    reports = QuestionReport.query.filter_by(question_id=q.id, status='open').all()
    pick = answer_ai.suggested(q, reports)
    want = (request.form.get('answer') or '').strip().upper()[:1]
    if not pick or (want and want != pick):
        msg = "There's no AI answer to accept for this question any more. Refresh the page."
        if fetch:
            return jsonify(ok=False, error=msg), 400
        flash(msg, 'error')
        return redirect(back)
    old = answer_ai.key_of(q) or '?'
    subject = db.session.get(Subject, q.subject_id)
    wrote, why = answer_ai.accept(q, pick, subject.name if subject else '', q.exam_body or 'JAMB')
    n = study_work.resolve_reports(q.id, 'fixed', by=_sess.get('user_id'))
    db.session.commit()
    answer_ai._calc_follow([q])      # calculation questions: the calculation layout, in the background
    from utils.mock_running import remark
    remark(q)
    from utils.audit import log_action
    log_action('mock_jamb.bank_accept_ai_answer', detail=f'{old} -> {pick}', target_type='mock_jamb_question',
               target_id=q.id)
    msg = (f'The answer is now {pick} (was {old}). '
           + ('The AI wrote “Why the answer is correct”.' if wrote else f'No solution written: {why}.'))
    if fetch:
        return jsonify(ok=True, resolved=n, message=msg, answer=pick, solution=wrote)
    flash(msg, 'success' if wrote else 'info')
    return redirect(back)


@mock_jamb_bp.route('/bank/reports/accept-ai', methods=['POST'])
@login_required
@csrf_protect
def bank_reports_accept_ai():
    """Accept the AI's answer for several reported questions at once (the
    page sends a few at a time so it can show progress): each becomes the
    key, the AI writes the solutions (one call per subject), and the reports
    close as fixed. JSON."""
    from models import QuestionReport
    from utils import answer_ai, study_work
    from flask import session as _sess
    ids = [int(x) for x in (request.form.get('question_ids') or '').split(',') if x.strip().isdigit()][:6]
    if not ids:
        return jsonify(ok=False, error='No questions given.'), 400
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).all()
    reps = {}
    for r in QuestionReport.query.filter(QuestionReport.question_id.in_(ids), QuestionReport.status == 'open').all():
        reps.setdefault(r.question_id, []).append(r)
    by_subject, skipped = {}, []
    for q in rows:
        pick = answer_ai.suggested(q, reps.get(q.id, []))
        if pick:
            by_subject.setdefault(q.subject_id, []).append((q, pick, answer_ai.key_of(q) or '?'))
        else:
            skipped.append(q.id)
    accepted = []
    for sid, items in by_subject.items():
        subject = db.session.get(Subject, sid)
        bodies = {q.exam_body for q, _, _ in items if q.exam_body}
        res = answer_ai.accept_many([(q, p) for q, p, _ in items], subject.name if subject else '',
                                    bodies.pop() if len(bodies) == 1 else 'JAMB')
        for q, p, old in items:
            wrote, why = res[q.id]
            study_work.resolve_reports(q.id, 'fixed', by=_sess.get('user_id'))
            accepted.append({'id': q.id, 'answer': p, 'old': old, 'solution': wrote, 'why': why})
    db.session.commit()
    answer_ai._calc_follow([q for items in by_subject.values() for q, _p, _o in items])
    from utils.mock_running import remark
    for sid, items in by_subject.items():
        for q, _p, _old in items:
            remark(q)
    if accepted:
        from utils.audit import log_action
        log_action('mock_jamb.bank_accept_ai_answer', detail='bulk: ' + ', '.join(
            f"#{x['id']} {x['old']}->{x['answer']}" for x in accepted)[:480])
    return jsonify(ok=True, accepted=accepted, skipped=skipped,
                   solutions=sum(1 for x in accepted if x['solution']))


@mock_jamb_bp.app_template_global('mj_reports_count')
def _mj_reports_count():
    """Open question reports, for the bank's Reports tab badge."""
    try:
        from utils.study_work import open_report_count
        return open_report_count()
    except Exception:
        return 0


def _local_today():
    from models import local_now
    return local_now().date()


# ---------------------------------------------------------------------------
# Student study area, round 4: practice papers (students' own — never school
# mocks), Fix your mock, English sprint, progress, settings and reminders.
# ---------------------------------------------------------------------------
@mock_jamb_portal_bp.app_template_global('is_calc_subject')
def _is_calc_subject(name):
    """Templates: does this subject get the JAMB calculator (Maths, Physics, …)?"""
    from utils.mock_jamb_sitting import is_calculation_subject
    return bool(name) and is_calculation_subject(name)


@mock_jamb_portal_bp.app_template_global('study_sheet_for')
def _study_sheet_for(items):
    """Templates: the formula / fact sheet for a session whose questions are
    all from one subject, as {'subject_id', 'html'}; else None."""
    sids = {it.get('subject_id') for it in (items or []) if isinstance(it, dict)}
    if len(sids) != 1 or None in sids:
        return None
    from utils import fact_sheets
    sid = sids.pop()
    html = fact_sheets.sheet_html(sid)
    return {'subject_id': sid, 'html': Markup(html)} if html else None


@mock_jamb_portal_bp.route('/study/<int:subject_id>/sheet')
def study_sheet(subject_id):
    """A subject's formula / fact sheet."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import fact_sheets
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        html = fact_sheets.sheet_html(subject_id)
        if not html:
            flash('There is no formula sheet for %s yet.' % subject.name, 'info')
            return redirect(url_for('mock_jamb_portal.study_subject', subject_id=subject_id))
        return render_template('mock_jamb/study_sheet.html', student=student, subject=subject, html=Markup(html))
    return _inner()


def _study_session_page(student, items, mode, title, back_url, again_url, subject=None):
    return render_template('mock_jamb/study_session.html', student=student, subject=subject, mode=mode,
                           title=title, back_url=back_url, items=items, minutes=None, pick=mode,
                           daily_row=None, show_calc=False, again_url=again_url,
                           show_math=False, **_study_flags())


@mock_jamb_portal_bp.route('/study/paper')
def study_paper_home():
    """Start a full practice paper (or carry on with one), and past papers."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_paper as sp
        student = _study_student()
        subs = sp.choosable_subjects(student)
        return render_template('mock_jamb/study_paper_home.html', student=student, subjects=subs,
                               chosen=sp.default_subject_ids(student), current=sp.in_progress(student),
                               past=sp.history(student, limit=200), per_subject=sp.MINUTES_PER_SUBJECT,
                               max_subjects=sp.PAPER_SUBJECTS, scores_of=sp.scores_of,
                               full_minutes=sp.FULL_MINUTES, english_id=sp.english_id(subs), sp=sp,
                               trend=sp.trend(student))
    return _inner()


@mock_jamb_portal_bp.route('/study/paper/start', methods=['POST'])
def study_paper_start():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_paper as sp
        student = _study_student()
        sids = [int(x) for x in request.form.getlist('subject_id') if str(x).isdigit()]
        kind = request.form.get('kind') or ''
        if kind and kind not in sp.SHORT_PAPERS:
            kind = ''
        if kind and len(set(sids)) != sp.PAPER_SUBJECTS:
            flash('A shorter paper needs your four UTME subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_paper_home'))
        paper = sp.start_quick(student, sids, kind) if kind else sp.start(student, sids)
        if paper is None:
            flash('Choose up to four subjects that have questions (Use of English is always in).', 'info')
            return redirect(url_for('mock_jamb_portal.study_paper_home'))
        return redirect(url_for('mock_jamb_portal.study_paper_sit', paper_id=paper.id))
    return _inner()


def _own_paper(paper_id, student):
    from models import StudyPaper
    p = db.get_or_404(StudyPaper, paper_id)
    if p.student_id != student.id:
        from flask import abort
        abort(404)
    return p


@mock_jamb_portal_bp.route('/study/paper/<int:paper_id>')
def study_paper_sit(paper_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_paper as sp
        student = _study_student()
        paper = _own_paper(paper_id, student)
        if paper.status == 'In progress' and sp.seconds_left(paper) <= 0:
            sp.submit(paper)                       # time ran out while away
        if paper.status == 'Submitted':
            per = sp.topic_scores(paper)
            return render_template('mock_jamb/study_paper_result.html', student=student, paper=paper,
                                   per=per, look=sp.look(paper), weak_pct=sp.WEAK_PCT, out_of=100 * len(per), review=sp.review(paper),
                                   habits=sp.habits(paper), weak_n=len(sp.weak_topics(paper)),
                                   wrong=len(sp.wrong_ids(paper)), timing=sp.timing(paper))
        data = sp.payload(paper)
        db.session.commit()                        # a re-drawn subject is kept
        return render_template('mock_jamb/study_paper_sit.html', student=student, paper=paper, data=data, look=sp.look(paper),
                               answers={str(k): v for k, v in sp.answers_of(paper).items()},
                               seconds_left=sp.seconds_left(paper))
    return _inner()


@mock_jamb_portal_bp.route('/study/paper/<int:paper_id>/save', methods=['POST'])
def study_paper_save(paper_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_paper as sp
        student = _study_student()
        paper = sp.lock(_own_paper(paper_id, student))
        if paper.status != 'In progress':
            return jsonify({'ok': False, 'submitted': True})
        d = request.get_json(silent=True) or {}
        got = sp.save_answers(paper, d.get('answers') or {})
        sp.save_times(paper, d.get('times') or {})
        sp.save_marks(paper, d.get('flags'), d.get('first'), d.get('answers'))
        db.session.commit()
        return jsonify({'ok': True, 'saved': len(got), 'seconds_left': sp.seconds_left(paper)})
    return _inner()


@mock_jamb_portal_bp.route('/study/paper/<int:paper_id>/submit', methods=['POST'])
def study_paper_submit(paper_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_paper as sp
        student = _study_student()
        paper = sp.lock(_own_paper(paper_id, student))
        d = request.get_json(silent=True) or {}
        if paper.status == 'In progress':
            sp.save_answers(paper, d.get('answers') or {})
            sp.save_times(paper, d.get('times') or {})
            sp.save_marks(paper, d.get('flags'), d.get('first'), d.get('answers'))
            sp.submit(paper)
        return jsonify({'ok': True, 'url': url_for('mock_jamb_portal.study_paper_sit', paper_id=paper.id)})
    return _inner()


@mock_jamb_portal_bp.route('/study/paper/<int:paper_id>/weak')
def study_paper_weak(paper_id):
    """Fresh questions from the paper's weak topics (not the paper's own)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_paper as sp
        student = _study_student()
        paper = _own_paper(paper_id, student)
        back = url_for('mock_jamb_portal.study_paper_sit', paper_id=paper.id)
        qs = sp.weak_set(paper, student) if paper.status == 'Submitted' else []
        items = study.serialize(qs, student, variants=True)
        if not items:
            if sp.weak_topics(paper) if paper.status == 'Submitted' else False:
                flash("No new questions left in those topics yet — read each topic's key points, or practise what you missed.", 'info')
            else:
                flash('No weak topics on that paper — well done.', 'success')
            return redirect(back)
        return _study_session_page(student, items, 'fix', 'Weak topics from your paper', back, request.path)
    return _inner()


@mock_jamb_portal_bp.route('/study/paper/<int:paper_id>/mistakes')
def study_paper_mistakes(paper_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_paper as sp
        student = _study_student()
        paper = _own_paper(paper_id, student)
        ids = sp.wrong_ids(paper)[:60]
        qs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids or [-1])).all()}
        items = study.serialize([qs[i] for i in ids if i in qs], student, variants=True)
        if not items:
            flash('Nothing to fix on that paper — well done.', 'success')
            return redirect(url_for('mock_jamb_portal.study_paper_sit', paper_id=paper.id))
        return _study_session_page(student, items, 'fix', 'Practice paper mistakes',
                                   url_for('mock_jamb_portal.study_paper_sit', paper_id=paper.id), request.path)
    return _inner()


@mock_jamb_portal_bp.route('/study/fix')
def study_fix_mock():
    """The questions missed in the latest school Mock JAMB, not yet put right."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_paper as sp
        student = _study_student()
        f = sp.mock_fix(student)
        ids = (f['left'] if f else [])[:40]
        qs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids or [-1])).all()}
        items = study.serialize([qs[i] for i in ids if i in qs], student, variants=True)
        if not items:
            flash('Nothing left to fix from your last mock.', 'success')
            return redirect(url_for('mock_jamb_portal.study_home'))
        return _study_session_page(student, items, 'fix', 'Fix your mock: ' + f['name'],
                                   url_for('mock_jamb_portal.study_home'), request.path)
    return _inner()


@mock_jamb_portal_bp.route('/study/sprint')
def study_sprint():
    """English sprint: quick lexis & structure questions, one tap each."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        eng = study.english_subject()
        if eng is None:
            flash('No English questions to practise yet.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        secs = study.sprint_sections(eng.id)
        section = request.args.get('section')
        if section is None:
            from utils import english_revision as er
            return render_template('mock_jamb/study_sprint_home.html', student=student, sections=secs,
                                   sizes=study.NOVEL_SIZES, sound=er.public(er.weakest_sound(student, eng.id)),
                                   size=study.SPRINT_SIZE)
        n = request.args.get('n', type=int) or study.SPRINT_SIZE
        qs = study.sprint_set(student, eng.id, section=section or None, n=max(5, min(n, 60)))
        if not qs:
            flash('No questions in that part yet — try another.', 'info')
            return redirect(url_for('mock_jamb_portal.study_sprint'))
        label = study.sprint_label(section)
        return _study_session_page(student, study.serialize(qs, student), 'sprint', 'English sprint · ' + label,
                                   url_for('mock_jamb_portal.study_sprint'), request.full_path, subject=eng)
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/repeats')
def study_repeats(subject_id):
    """Past questions this subject's examiners asked more than once — the
    latest wording with its answer, and the other wordings it appeared in."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import question_repeats as qr
        from utils.mathtext import question_html
        from utils.latex_wrap import normalize
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        groups = qr.subject_groups(subject_id)
        page = max(1, request.args.get('page', type=int) or 1)
        per = 25
        view = []
        for g in groups[(page - 1) * per: page * per]:
            qs = []
            for q in g['questions']:
                key = (q.correct_option or '').upper()
                qs.append({'id': q.id, 'paper': ' '.join(x for x in ((q.exam_body or '').upper(), str(q.exam_year or '')) if x),
                           'html': str(question_html(normalize(q.question_text))),
                           'theory': q.question_type == 'theory',
                           'answer': (key, str(question_html(normalize(dict(q.options).get(key, ''))))) if key else None,
                           'model': str(question_html(q.answer_text)) if q.question_type == 'theory' and q.answer_text else '',
                           'image': q.image_url})
            view.append({'count': g['count'], 'papers': [x['paper'] for x in qs], 'main': qs[0], 'others': qs[1:],
                         'same': len({x['html'] for x in qs}) == 1, 'topic': g['questions'][0].topic or ''})
        return render_template('mock_jamb/study_repeats.html', student=student, subject=subject, groups=view,
                               total=len(groups), page=page, per=per,
                               show_math=any('\\(' in g['main']['html'] or '\\[' in g['main']['html'] for g in view))
    return _inner()


@mock_jamb_portal_bp.route('/study/surewrong')
def study_sure_wrong():
    """Questions the student was sure of but got wrong (and hasn't put right):
    the misconceptions worth fixing first. All subjects."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_coach
        student = _study_student()
        ids = study_coach.confidence(student)['misconception_ids'][-40:]
        qs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids or [-1])).all()}
        items = study.serialize([qs[i] for i in ids if i in qs], student, variants=True)
        if not items:
            flash('Nothing to fix — no "sure but wrong" answers right now.', 'success')
            return redirect(url_for('mock_jamb_portal.study_progress'))
        return _study_session_page(student, items, 'fix', 'Sure, but wrong',
                                   url_for('mock_jamb_portal.study_progress'), request.path)
    return _inner()


@mock_jamb_portal_bp.route('/study/cards')
def study_cards():
    """Today's flashcards (new ones are added each day, up to a limit)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_coach as sc
        student = _study_student()
        cards = sc.deck(student, subject_id=request.args.get('subject_id', type=int))
        from models import Subject
        from utils.mock_jamb_sitting import is_calculation_subject
        sids = {c.subject_id for c in cards if c.subject_id}
        calc_on = any(is_calculation_subject(s.name) for s in Subject.query.filter(Subject.id.in_(sids or [-1])))
        return render_template('mock_jamb/study_cards.html', student=student,
                               cards=[sc.card_view(c) for c in cards], counts=sc.deck_counts(student),
                               boxes=sc.LEITNER, calc_on=calc_on)
    return _inner()


@mock_jamb_portal_bp.route('/study/cards/<int:card_id>', methods=['POST'])
def study_card_grade(card_id):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from models import StudyCard
        from utils import study_coach as sc
        student = _study_student()
        card = db.session.get(StudyCard, card_id)
        if student is None or card is None or card.student_id != student.id:
            return jsonify({'error': 'not found'}), 404
        d = request.get_json(silent=True) or request.form
        sc.grade(card, str(d.get('knew', '')).lower() in ('1', 'true', 'yes'))
        db.session.commit()
        return jsonify({'ok': True, 'box': card.box, 'due': card.due.isoformat() if card.due else None,
                        'mastered': card.box >= sc.MASTERED_BOX})
    return _inner()


@mock_jamb_portal_bp.route('/study/friends', methods=['GET', 'POST'])
def study_friends():
    """Study with a friend: ask a classmate, say yes, see each other's effort."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_buddy as sb
        student = _study_student()
        sb.ensure_table()
        if not sb.enabled():
            flash('Your school has turned this off.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        if request.method == 'POST':
            action = request.form.get('action')
            try:
                if action == 'ask':
                    row = sb.ask(student, request.form.get('friend_id', type=int) or 0)
                    flash('You are study friends now.' if row.status == 'accepted' else
                          'Asked — you will see each other once they say yes.', 'success')
                elif action == 'accept':
                    sb.accept(student, request.form.get('id', type=int) or 0)
                    flash('You are study friends now.', 'success')
                elif action == 'remove':
                    sb.remove(student, request.form.get('id', type=int) or 0)
                    flash('Done.', 'success')
            except sb.BuddyError as e:
                flash(str(e), 'info')
            return redirect(url_for('mock_jamb_portal.study_friends'))
        return render_template('mock_jamb/study_friends.html', student=student, v=sb.view(student))
    return _inner()


@mock_jamb_portal_bp.route('/study/badges')
def study_badges():
    """Badges and milestones earned from studying."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import badges
        student = _study_student()
        return render_template('mock_jamb/study_badges.html', student=student, b=badges.view(student, mark_seen=True))
    return _inner()


@mock_jamb_portal_bp.route('/study/plan', methods=['GET', 'POST'])
def study_plan():
    """This week's study plan, ticked off from what the student practises."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study, study_coach as sc
        student = _study_student()
        if request.method == 'POST':
            sc.plan(student, rebuild=True)
            flash('Your plan for this week has been rebuilt from your latest results.', 'success')
            return redirect(url_for('mock_jamb_portal.study_plan'))
        return render_template('mock_jamb/study_plan.html', student=student, pv=sc.plan_view(student),
                               countdown=study.countdown(student), has_subjects=bool(sc.my_subjects(student)))
    return _inner()


@mock_jamb_portal_bp.route('/study/progress')
def study_progress():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        student = _study_student()
        proj = study.projection(student)
        study.record_progress(student, proj)
        from utils import study_coach
        return render_template('mock_jamb/study_progress.html', student=student, proj=proj,
                               series=study.progress_series(student), target=study.target_info(student),
                               ov=study.overview(student), conf=study_coach.confidence(student),
                               speed=study_coach.speed(student))
    return _inner()


@mock_jamb_portal_bp.route('/study/settings', methods=['GET', 'POST'])
def study_settings_page():
    """Reminders, data saver and installing the study app."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study_remind as rm
        student = _study_student()
        if request.method == 'POST':
            d = request.get_json(silent=True) or {}
            prefs = rm.prefs_for(student, create=True)
            if 'remind' in d:
                prefs.remind = bool(d.get('remind'))
            at = str(d.get('remind_at') or '')
            if re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', at) or at == rm.AUTO:
                prefs.remind_at = at
            if d.get('subscription'):
                rm.save_subscription(student, d['subscription'])
            db.session.commit()
            return jsonify({'ok': True, 'remind': prefs.remind, 'remind_at': prefs.remind_at,
                            'at': rm.remind_time(student, prefs)})
        prefs = rm.prefs_for(student)
        at = (prefs.remind_at if prefs else None) or rm.DEFAULT_AT
        return render_template('mock_jamb/study_settings.html', student=student,
                               remind=bool(prefs and prefs.remind), auto=(at == rm.AUTO),
                               remind_at=(rm.DEFAULT_AT if at == rm.AUTO else at), usual=rm.usual_time(student),
                               push_ok=rm.available(), vapid=rm.public_key() or '',
                               has_device=rm.has_device(student))
    return _inner()


@mock_jamb_portal_bp.route('/study/novel')
def study_novel():
    """The current JAMB novel: quick-fire questions on the set text, new and
    previously missed ones first (like the English sprint)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import study
        from models import JambNovelChapter
        from utils import novels, novel_reading
        student = _study_student()
        eng = study.english_subject()
        title = study.novel_for_students()
        if not title:
            flash('No novel to study yet.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        n = request.args.get('n', type=int)
        ch = request.args.get('ch', type=int)
        if n is None or eng is None:
            prog = (study.novel_progress(student, eng.id, title) if eng is not None
                    else {'questions': 0, 'tried': 0, 'accuracy': None})
            sizes = study.novel_sizes(prog['questions'])
            row = novels.get(title)
            chapters = (row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
                        if row is not None else [])
            from utils import novel_plan, novel_reading
            nplan = novel_plan.plan(student)
            wpm = novel_reading.student_pace(student.id, row) if row is not None else novel_reading.DEFAULT_WPM
            return render_template('mock_jamb/study_novel_home.html', student=student, title=title, prog=prog,
                                   nplan=nplan, nplan_line=novel_plan.line(nplan),
                                   sizes=sizes, default=(study.NOVEL_SIZE if study.NOVEL_SIZE in sizes
                                                         else (sizes[-1] if sizes else 0)),
                                   chapters=chapters, read_minutes=lambda w: novels.read_minutes(w, wpm), nkey=novels.key_for(title),
                                   ch_counts=(study.novel_chapter_counts(eng.id, title) if eng is not None else {}),
                                   pdf=(row if row is not None and row.pdf_downloadable is not False
                                        and novels.pdf_path(row) else None),
                                   nice_size=novels.nice_size,
                                   goals=novel_reading.GOALS,
                                   reading=(novel_reading.get(student.id, row.id)
                                            if row is not None else novel_reading.public(novel_reading._clean({}))))
        qs = study.novel_set(student, eng.id, title, n=max(1 if ch else 5, min(n, 60)), chapter=ch)
        if not qs:
            flash(('No questions on chapter %d yet.' % ch) if ch else
                  ('No questions on %s in the bank yet.' % title.split(' — ')[0]), 'info')
            return redirect(url_for('mock_jamb_portal.study_novel'))
        back = url_for('mock_jamb_portal.study_novel')
        if ch:
            row = novels.get(title)
            if row is not None and row.chapters.filter_by(number=ch, published=True).first() is not None:
                back = url_for('mock_jamb_portal.study_novel_read', number=ch)
        return _study_session_page(student, study.serialize(qs, student, shuffle_options=True), 'sprint',
                                   'Novel · ' + (('Chapter %d' % ch) if ch else title.split(' — ')[0]),
                                   back, request.full_path, subject=eng)
    return _inner()


# ---------------------------------------------------------------------------
# Topic notes: lesson notes per topic written from past questions (Claude
# drafts, a teacher checks and publishes) + the free past-question list.
# ---------------------------------------------------------------------------
def _notes_job(subject_id):
    from models import BackgroundJob
    import json as _json
    for j in (BackgroundJob.query.filter(BackgroundJob.kind == 'topic_notes')
              .order_by(BackgroundJob.id.desc()).limit(20).all()):
        try:
            if _json.loads(j.params or '{}').get('subject_id') == subject_id:
                return j
        except ValueError:
            continue
    return None


@mock_jamb_bp.route('/study/notes')
@login_required
def study_notes_admin():
    from utils import topic_notes as tn, study
    subs = sorted(study.subjects_for_staff(), key=lambda s: s.name.lower())
    sid = request.args.get('subject_id', type=int) or (subs[0].id if subs else None)
    subject = db.session.get(Subject, sid) if sid else None
    rows = []
    if subject:
        notes = tn.notes_by_topic(sid)
        for t, n in tn.topic_counts(sid):
            note = notes.get(t)
            rows.append({'topic': t, 'count': n, 'note': note, 'outdated': tn.is_outdated(note, n)})
    job = _notes_job(sid) if sid else None
    from models import BackgroundJob
    all_job = BackgroundJob.query.filter_by(kind='topic_notes_full').order_by(BackgroundJob.id.desc()).first()
    try:
        plan = tn.all_plan()
    except Exception:  # noqa: BLE001
        plan = None
    ready = None
    if subject:
        from utils import ready_notes
        mod = ready_notes.module_for_subject(subject)
        if mod is not None:
            ready = {'status': ready_notes.status(sid), 'topics': len(mod.topics()),
                     'url': url_for('mock_jamb.study_notes_ready_install')}
    return render_template('mock_jamb/study_notes_admin.html', subjects=subs, subject=subject, rows=rows, ready=ready,
                           all_job=all_job, all_plan=plan, all_url=url_for('mock_jamb.study_notes_write_all'),
                           job=job, ai_ready=tn.ai_ready(), index_url=url_for('mock_jamb.index'),
                           published=sum(1 for r in rows if r['note'] and r['note'].status == 'published'),
                           drafts=sum(1 for r in rows if r['note'] and r['note'].status == 'draft' and r['note'].body))


@mock_jamb_bp.route('/study/notes/write', methods=['POST'])
@login_required
@csrf_protect
def study_notes_write():
    from utils import topic_notes as tn
    from utils.jobs import async_enabled, enqueue
    from flask import session as _sess
    sid = request.form.get('subject_id', type=int)
    topic = (request.form.get('topic') or '').strip()
    back = url_for('mock_jamb.study_notes_admin', subject_id=sid)
    if not sid:
        return redirect(url_for('mock_jamb.study_notes_admin'))
    if not tn.ai_ready():
        flash('Add the Anthropic API key in Settings first — the notes are written by Claude.', 'error')
        return redirect(back)
    if topic:
        n = tn.write_full_note(sid, topic, by=_sess.get('user_id'))
        flash(n.error or 'Notes written for %s — read them, then publish.' % topic, 'error' if n.error else 'success')
        return redirect(url_for('mock_jamb.study_note_edit', note_id=n.id) if not n.error else back)
    job = _notes_job(sid)
    if job and job.status in ('queued', 'running'):
        flash('Notes are already being written for this subject.', 'info')
        return redirect(back)
    params = {'subject_id': sid, 'only_missing': True, 'by': _sess.get('user_id')}
    job = enqueue('topic_notes', params)
    if not async_enabled():
        from utils.jobs import run_job
        run_job(job.id)                                   # no background worker: do it now
    flash('Writing notes for every topic without them. This runs in the background — come back in a few '
          'minutes; each topic appears as a draft for you to check.', 'success')
    return redirect(back)


@mock_jamb_bp.route('/study/notes/ready-install', methods=['POST'])
@login_required
@csrf_protect
def study_notes_ready_install():
    """Install the subject's ready-made notes again now, and say what happened."""
    import json as _json
    from models import SchoolSettings
    from utils import ready_notes
    sid = request.form.get('subject_id', type=int)
    back = url_for('mock_jamb.study_notes_admin', subject_id=sid)
    subject = db.session.get(Subject, sid) if sid else None
    mod = ready_notes.module_for_subject(subject)
    if mod is None:
        return _err('There are no ready-made notes for this subject yet.', back)
    state = _json.loads(SchoolSettings.get(ready_notes.SETTING, '') or '{}')
    if str(sid) in state:
        state[str(sid)]['v'] = 'again'          # keep what teachers changed; check every topic again
        SchoolSettings.set(ready_notes.SETTING, _json.dumps(state), 'string', 'Ready-made subject notes installed')
        db.session.commit()
    ready_notes.reset()
    ready_notes.ensure(sid)
    st = ready_notes.status(sid) or {}
    if st.get('ok'):
        return _ok('Ready-made notes installed: %d topics are live for students.' % (st.get('topics') or 0), back)
    return _err('The ready-made notes could not be installed: %s' % (st.get('error') or 'unknown error'), back)


@mock_jamb_bp.route('/study/notes/write-all', methods=['POST'])
@login_required
@csrf_protect
def study_notes_write_all():
    """Full notes (with 'Easy ways to remember' in steps) for every topic of
    every subject, in the background."""
    from models import BackgroundJob
    from utils import topic_notes as tn
    from utils.jobs import async_enabled, enqueue
    from flask import session as _sess
    back = url_for('mock_jamb.study_notes_admin', subject_id=request.form.get('subject_id', type=int))
    if not tn.ai_ready():
        return _err('Add the Anthropic API key in Settings first — the notes are written by Claude.', back)
    last = BackgroundJob.query.filter_by(kind='topic_notes_full').order_by(BackgroundJob.id.desc()).first()
    if last and last.status in ('queued', 'running'):
        return _err('Notes are already being written for every subject.', back)
    publish = request.form.get('publish') in ('1', 'on', 'true')
    job = enqueue('topic_notes_full', {'publish': publish, 'by': _sess.get('user_id')})
    if not async_enabled():
        from utils.jobs import run_job
        run_job(job.id)
    return _ok('Writing full notes for every subject in the background. It takes a few hours; you can leave '
               'this page. ' + ('Each topic goes live as soon as it is written.' if publish
                                else 'Each topic appears as a draft for you to check and publish.'), back)


@mock_jamb_bp.route('/study/notes/<int:note_id>', methods=['GET', 'POST'])
@login_required
@csrf_protect
def study_note_edit(note_id):
    from models import TopicNote
    from utils import topic_notes as tn
    from flask import session as _sess
    note = db.get_or_404(TopicNote, note_id)
    if request.method == 'POST':
        action = request.form.get('action', 'save')
        if action == 'delete':
            sid = note.subject_id
            db.session.delete(note)
            db.session.commit()
            flash('Notes deleted.', 'success')
            return redirect(url_for('mock_jamb.study_notes_admin', subject_id=sid))
        body = (request.form.get('body') or '').strip()
        if body != (note.body or '').strip():
            note.body, note.source = body, 'staff'
        if action == 'publish':
            note.status = 'published' if note.body else 'draft'
        elif action == 'unpublish':
            note.status = 'draft'
        note.updated_by = _sess.get('user_id')
        db.session.commit()
        flash({'publish': 'Published — students can read these notes now.',
               'unpublish': 'Unpublished — students no longer see these notes.'}.get(action, 'Saved.'), 'success')
        return redirect(url_for('mock_jamb.study_note_edit', note_id=note.id))
    count = len(tn.topic_questions(note.subject_id, note.topic))
    return render_template('mock_jamb/study_note_edit.html', note=note, subject=db.session.get(Subject, note.subject_id),
                           html=tn.render(note.body), count=count, outdated=tn.is_outdated(note, count),
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/study/notes/<int:note_id>/steps', methods=['GET', 'POST'])
@login_required
@csrf_protect
def study_note_steps(note_id):
    """Learn in steps, for teachers: the questions in each step of a note, to
    check and move, and Claude matching the ones not yet matched."""
    from models import TopicNote
    from utils import topic_steps as ts, topic_notes as tn
    from utils.mathtext import strip_underline
    note = db.get_or_404(TopicNote, note_id)
    parsed = ts.parse(note.body)
    back = url_for('mock_jamb.study_note_steps', note_id=note.id)
    if request.method == 'POST' and parsed:
        if request.form.get('action') == 'ai':
            if not tn.ai_ready():
                flash('Add the Anthropic API key in Settings first.', 'error')
                return redirect(back)
            from utils.jobs import async_enabled, enqueue
            if async_enabled():
                enqueue('topic_steps', {'subject_id': note.subject_id, 'topic': note.topic})
                flash('Claude is matching the questions to the steps in the background. Come back in a minute.', 'success')
            else:
                done, err = ts.ai_match(note.subject_id, note.topic)
                flash(err or '%d questions matched to the steps.' % done, 'error' if err else 'success')
            return redirect(back)
        qid = request.form.get('question_id', type=int)
        key = (request.form.get('step') or '').strip()
        if qid and (key == '' or key in [x['key'] for x in parsed['steps']]):
            ts.set_step(note.subject_id, note.topic, qid, key)
            flash('Moved.', 'success')
        return redirect(back + '#q%d' % (qid or 0))
    groups, left = [], 0
    if parsed:
        qs = ts.pool(note.subject_id, note.topic)
        smap = ts.step_map(note.subject_id, note.topic, parsed, qs)
        from models import TopicStepTag
        how = {t.question_id: t.source for t in TopicStepTag.query.filter_by(subject_id=note.subject_id, topic=note.topic).all()}
        rows = [{'id': q.id, 'text': strip_underline(q.question_text or '')[:220], 'paper': ' '.join(
                    x for x in (q.exam_body, q.exam_year) if x), 'key': smap.get(q.id, ''),
                 'how': how.get(q.id) or ('rule' if smap.get(q.id) else '')} for q in qs]
        for i, st in enumerate(parsed['steps'], 1):
            groups.append({'key': st['key'], 'title': 'Step %d: %s' % (i, st['title']),
                           'rows': [r for r in rows if r['key'] == st['key']]})
        groups.append({'key': '', 'title': 'Only in "Put it all together" (fits no single step)',
                       'rows': [r for r in rows if not r['key']]})
        left = len(ts.untagged(note.subject_id, note.topic, parsed, qs))
    return render_template('mock_jamb/study_note_steps.html', note=note, subject=db.session.get(Subject, note.subject_id),
                           parsed=parsed, groups=groups, left=left, ai=tn.ai_ready(), index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/study/sheet/<int:subject_id>', methods=['GET', 'POST'])
@login_required
@csrf_protect
def study_sheet_edit(subject_id):
    """A subject's formula / fact sheet for teachers: start from the
    ready-made one, rewrite it, hide it or go back to the ready-made one."""
    from models import SubjectSheet
    from utils import fact_sheets
    from utils import topic_notes as tn
    from flask import session as _sess
    subject = db.get_or_404(Subject, subject_id)
    row = SubjectSheet.query.filter_by(subject_id=subject_id).first()
    if request.method == 'POST':
        action = request.form.get('action', 'save')
        if action == 'reset':
            if row is not None:
                db.session.delete(row)
            flash('Back to the ready-made sheet.' if fact_sheets.ready_body(subject) else 'Sheet removed.', 'success')
        else:
            if row is None:
                row = SubjectSheet(subject_id=subject_id)
                db.session.add(row)
            if action == 'hide':
                row.status = 'hidden'
                flash('Hidden — students no longer see a sheet for %s.' % subject.name, 'success')
            else:
                row.body = (request.form.get('body') or '').strip()
                row.status = 'published' if row.body else 'hidden'
                flash('Saved — students see this sheet now.' if row.body else 'Empty sheet: hidden from students.', 'success')
            row.updated_by = _sess.get('user_id')
        db.session.commit()
        return redirect(url_for('mock_jamb.study_sheet_edit', subject_id=subject_id))
    ready = fact_sheets.ready_body(subject)
    body = (row.body if row is not None and row.body else ready) or ''
    status = 'hidden' if (row is not None and row.status == 'hidden') or not (row.body if row is not None else ready) \
        else ('teacher' if row is not None else 'ready')
    return render_template('mock_jamb/study_sheet_edit.html', subject=subject, body=body, ready=bool(ready),
                           status=status, html=tn.render(body) if body else '', index_url=url_for('mock_jamb.index'))


@mock_jamb_portal_bp.route('/study/<int:subject_id>/steps')
def study_steps(subject_id):
    """Learn in steps: a topic's notes one small step at a time, each step
    followed by real past questions on just that step."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import topic_steps as ts
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        topic = (request.args.get('topic') or '').strip()
        pr = ts.progress(student, subject_id, topic) if topic else None
        if pr is None:
            return redirect(url_for('mock_jamb_portal.study_topic_notes', subject_id=subject_id, topic=topic)
                            if topic else url_for('mock_jamb_portal.study_subject', subject_id=subject_id))
        if pr['untagged']:
            ts.maybe_queue_ai(subject_id, topic)
        return render_template('mock_jamb/study_steps.html', student=student, subject=subject, topic=topic,
                               pr=pr, final_key=ts.FINAL_KEY, master_of=ts.MASTER_OF, master_right=ts.MASTER_RIGHT)
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/notes')
def study_topic_notes(subject_id):
    """A topic's lesson notes (when published) and its past questions with
    their answers."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import topic_notes as tn
        from utils import study_work as _sw
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        from utils.study import subject_allowed as _sub_ok
        if not _sub_ok(student, subject_id):
            flash('Until JAMB is over, the study area keeps to your four JAMB subjects.', 'info')
            return redirect(url_for('mock_jamb_portal.study_home'))
        topic = (request.args.get('topic') or '').strip()
        # ?q=<question>: a question they got wrong; open its topic at the line that answers it
        from utils import note_jump as _nj
        jq = None
        _qid = request.args.get('q', type=int)
        if _qid:
            from models import MockJAMBQuestion as _MQ
            jq = db.session.get(_MQ, _qid)
            if jq is None or jq.mock_exam_id is not None or jq.subject_id != subject_id:
                jq = None
            elif not topic:
                topic = _nj.topic_of(jq)
        if not topic:
            return redirect(url_for('mock_jamb_portal.study_subject', subject_id=subject_id))
        note = tn.note_for(subject_id, topic, published_only=True)
        items = tn.facts(subject_id, topic)
        if note is not None:
            try:
                from utils import study_coach as sc
                sc.mark_note_read(student, subject_id, topic)      # "read the note" ticked on the plan
            except Exception:
                db.session.rollback()
        plan_n = request.args.get('plan', type=int)
        lesson, tricks = tn.render_parts_checked(note.body, subject_id, topic) if note else (None, None)
        jump = False
        if lesson and jq is not None:
            lesson, jump = _nj.mark(lesson, jq)
        if lesson:                                   # their own "Explain this" answers, under their lines
            from utils import note_saved as _ns
            lesson = _ns.add(lesson, _ns.for_topic(student, subject_id, topic))
        from utils import ready_notes as _rn
        fast = _rn.shortcuts_for(subject, topic)
        shortcuts = tn.render(fast) if fast else None
        steps = None
        if note is not None:
            from utils import topic_steps as ts
            steps = ts.progress(student, subject_id, topic, note=note)
        from utils import note_places as _np
        return render_template('mock_jamb/study_topic_notes.html', student=student, subject=subject, topic=topic,
                               note=note, lesson=lesson, tricks=tricks, shortcuts=shortcuts, items=items, steps=steps,
                               place=None if jump else _np.get(student, subject_id, topic), jump=jump,
                               note_size=_np.size_of(student), note_sizes=_np.SIZES,
                               ai_explain=bool(note is not None and _sw.ai_on()),
                               total=len(tn.topic_questions(subject_id, topic)),
                               plan_n=plan_n if plan_n and 0 < plan_n <= 100 else None)
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/notes/explain', methods=['POST'])
def study_note_explain(subject_id):
    """'Explain this': the AI explains a highlighted line of the topic's notes."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    @csrf_protect
    def _inner():
        from utils import note_explain as ne
        from utils.study import subject_allowed as _sub_ok
        student = _study_student()
        subject = db.get_or_404(Subject, subject_id)
        if not _sub_ok(student, subject_id):
            return jsonify(ok=False, status='off', message='Not one of your subjects.'), 403
        d = request.get_json(silent=True) or {}
        r = ne.explain(student, subject, str(d.get('topic') or ''), str(d.get('text') or ''), str(d.get('context') or ''))
        if r['status'] == 'ok':                  # kept in their notes, under this line
            from utils import note_saved as _ns
            r['saved'] = _ns.save(student, r.pop('id', None), subject_id, ne._norm(str(d.get('topic') or ''))[:200])
        r.pop('id', None)
        return jsonify(ok=r['status'] == 'ok', **r)
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/notes/unsave', methods=['POST'])
def study_note_unsave(subject_id):
    """Remove an 'Explain this' answer from the student's notes."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    @csrf_protect
    def _inner():
        from utils import note_saved as _ns
        d = request.get_json(silent=True) or {}
        return jsonify(ok=_ns.remove(_study_student(), d.get('id')))
    return _inner()


@mock_jamb_portal_bp.route('/study/notes/size', methods=['POST'])
def study_note_size():
    """The student's notes text size (kept for every topic, here and in the app)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    @csrf_protect
    def _inner():
        from utils import note_places as _np
        v = _np.set_size(_study_student(), (request.get_json(silent=True) or {}).get('size'))
        return jsonify(ok=v is not None, size=v)
    return _inner()


@mock_jamb_portal_bp.route('/study/<int:subject_id>/notes/place', methods=['POST'])
def study_note_place(subject_id):
    """Remember where the student stopped reading this topic's notes."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    @csrf_protect
    def _inner():
        from utils import note_places as _np
        d = request.get_json(silent=True) or {}
        ok = _np.save(_study_student(), subject_id, d.get('topic'), d)
        return jsonify(ok=ok)
    return _inner()


def _published_note_topics(subject_id):
    from models import TopicNote
    from utils import english_notes
    english_notes.ensure(subject_id)          # the ready-made English notes, once
    try:
        return {t for (t,) in TopicNote.query.with_entities(TopicNote.topic).filter_by(
            subject_id=subject_id, status='published').all()}
    except Exception:
        db.session.rollback()
        return set()


@mock_jamb_bp.route('/study/repeats', methods=['POST'])
@login_required
@csrf_protect
def study_repeats_find():
    """Find repeated past questions (all subjects) — a background job."""
    from utils.jobs import async_enabled, enqueue, run_job
    job = enqueue('question_repeats', {})
    if not async_enabled():
        run_job(job.id)
        db.session.refresh(job)
        flash(job.message or 'Repeated questions updated.', 'success' if job.status == 'done' else 'error')
    else:
        flash('Looking for repeated questions — this takes a minute. Refresh to see the result.', 'info')
    return redirect(url_for('mock_jamb.study_admin') + '#repeats')


@mock_jamb_bp.route('/study/novels', methods=['POST'])
@login_required
@csrf_protect
def study_novels():
    """Add (or remove) a JAMB recommended novel the school types in itself — so
    a new set text never needs a code change."""
    from models import SchoolSettings
    from utils import myschool as ms
    rows = list(SchoolSettings.get(ms.CUSTOM_NOVELS_KEY, []) or [])
    f = request.form
    if f.get('action') == 'remove':
        title = (f.get('title') or '').strip()
        rows = [r for r in rows if (r.get('title') or '').strip() != title]
        msg = 'Removed %s.' % title
    else:
        title = re.sub(r'\s+', ' ', (f.get('title') or '')).strip()[:120]
        author = re.sub(r'\s+', ' ', (f.get('author') or '')).strip()[:80]
        first, last = f.get('first', type=int), f.get('last', type=int)
        if not title:
            flash('Type the novel\'s title.', 'error')
            return redirect(url_for('mock_jamb.study_admin') + '#novels')
        if first and not (1978 <= first <= 2100) or last and first and last < first:
            flash('Check the years: the last UTME year can\'t be before the first.', 'error')
            return redirect(url_for('mock_jamb.study_admin') + '#novels')
        chars = ', '.join(n.strip() for n in (f.get('characters') or '').split(',') if n.strip())[:600]
        rows = [r for r in rows if not ms.same_novel(r.get('title') or '', title)]
        rows.append({'title': title, 'author': author, 'first': first or None, 'last': last or None,
                     'characters': chars})
        msg = 'Added %s.' % title + (' It is the set text from the %d UTME.' % first if first else '')
    SchoolSettings.set(ms.CUSTOM_NOVELS_KEY, rows, 'json', 'JAMB novels added by the school')
    db.session.commit()
    flash(msg, 'success')
    return redirect(url_for('mock_jamb.study_admin') + '#novels')


# ---------------------------------------------------------------------------
# Novel library: a JAMB novel's PDF, chapters to read online, the school's own
# practice questions, and which questions students get (utils/novels.py).
# ---------------------------------------------------------------------------
def _novel_or_404(key):
    from utils import novels
    e = novels.entry(key)
    if e is None:
        abort(404)
    return e


def _novel_url(key, tab=None):
    return url_for('mock_jamb.novel_manage', key=key) + ('#' + tab if tab else '')


def _novel_ch_counts(eng, title):
    """{chapter: questions tagged with it} for staff — every novel question,
    whatever the novel's student setting."""
    from models import MockJAMBQuestion as Q
    from utils.myschool import same_novel
    from utils.novels import chapter_of
    out = {}
    if eng is None:
        return out
    for topic, sub in (Q.query.filter(Q.subject_id == eng.id, Q.mock_exam_id.is_(None), Q.section == 'novel')
                       .with_entities(Q.topic, Q.subtopic).all()):
        n = chapter_of(sub)
        if n and same_novel(title, topic or ''):
            out[n] = out.get(n, 0) + 1
    return out


@mock_jamb_bp.route('/novels')
@login_required
def novels_library():
    from utils import novels, study
    eng = novels.english_subject()
    items = novels.library(eng.id if eng else None)
    from utils.myschool import same_novel
    cur = study.current_novel() or ''
    for it in items:
        it['current'] = bool(cur) and same_novel(cur, it['value'])
    return render_template('mock_jamb/novels.html', items=items,
                           eng=eng, index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/novels/reading')
@login_required
def novel_reading_class():
    """How SSS3 students are reading the current novel: chapters finished,
    minutes this week, streak, last read, words saved (JSON with ?json=1)."""
    from models import Student, JambNovelChapter
    from utils import novels, study, novel_reading
    from utils.helpers import get_sss3_students
    from routes.main import _viewer_student_scope, current_class_map
    title = study.current_novel()
    row = novels.get(title) if title else None
    total = row.chapters.filter_by(published=True).count() if row is not None else 0
    rows = []
    if row is not None:
        ids = [s.id for s in get_sss3_students()]
        sts = _viewer_student_scope(Student.query.filter(Student.id.in_(ids or [-1]))).all() if ids else []
        cls = current_class_map([s.id for s in sts])
        rows = novel_reading.class_summary(row.id, [(s.id, s.full_name, cls.get(s.id, '')) for s in sts], total)
        rows.sort(key=lambda r: (-r['finished'], -r['week_minutes'], r['name']))
    started = sum(1 for r in rows if r['started'])
    if request.args.get('json'):
        return jsonify(title=title or '', total=total, students=rows, started=started)
    return render_template('mock_jamb/novel_reading_class.html', title=title, total=total, rows=rows,
                           started=started, index_url=url_for('mock_jamb.novels_library'))


@mock_jamb_bp.route('/admission-targets')
@login_required
def admission_targets():
    """SSS3 students against their 1st choice: aggregate, cut-off, the PUTME
    score they need and Safe / Borderline / Risky (JSON with ?json=1)."""
    from models import Student
    from utils import admission_calc as ac
    from utils.helpers import get_sss3_students
    from routes.main import _viewer_student_scope, current_class_map
    ac.ensure_presets()
    ids = [s.id for s in get_sss3_students()]
    sts = _viewer_student_scope(Student.query.filter(Student.id.in_(ids or [-1]))).all() if ids else []
    sess = get_active_session()
    rows = ac.class_rows(sts, sess.id if sess else None)
    cls = current_class_map([s.id for s in sts])
    order = {'risky': 0, 'borderline': 1, 'safe': 2}
    for r in rows:
        r['class'] = cls.get(r['id'], '')
    rows.sort(key=lambda r: (order.get(r.get('label'), 3), r['name']))
    counts = {k: sum(1 for r in rows if r.get('label') == k) for k in ('safe', 'borderline', 'risky')}
    counts['none'] = sum(1 for r in rows if not r.get('choice'))
    if request.args.get('json'):
        return jsonify(students=rows, counts=counts, margin=ac.MARGIN_PCT)
    return render_template('mock_jamb/admission_targets.html', rows=rows, counts=counts, margin=ac.MARGIN_PCT)


@mock_jamb_bp.route('/novels/words/save', methods=['POST'])
@login_required
@csrf_protect
def novel_words_save():
    """Write a word's meaning, or have the AI improve the dictionary ones."""
    from utils import novels, study, novel_reading
    title = study.current_novel()
    row = novels.get(title) if title else None
    if row is None:
        abort(404)
    if request.form.get('action') == 'improve':
        if not novel_reading.ai_ready():
            flash('The AI is not available yet (no key, or no credits). The dictionary meanings stay until it is.', 'warning')
        else:
            from utils import jobs
            jobs.enqueue('novel_word_upgrade', {'novel_id': row.id})
            flash('Improving the meanings with the AI in the background. Refresh in a minute.', 'success')
    elif novel_reading.set_meaning(row.id, request.form.get('word'), request.form.get('meaning')):
        flash('Meaning saved. Students see it from now on, also in their saved words.', 'success')
    else:
        flash('Write a meaning for the word.', 'warning')
    return redirect(url_for('mock_jamb.novel_words', show=request.form.get('show', '')))


@mock_jamb_bp.route('/novels/words')
@login_required
def novel_words():
    """Words students looked up in the current novel, with where each meaning
    came from (AI, teacher, dictionary, none yet)."""
    from models import NovelWordMeaning as M
    from utils import novels, study, novel_reading
    title = study.current_novel()
    row = novels.get(title) if title else None
    show = request.args.get('show', '')
    words = []
    counts = {'all': 0, 'waiting': 0}
    if row is not None:
        try:
            q = M.query.filter(M.novel_id == row.id)
            counts['all'] = q.count()
            counts['waiting'] = q.filter(M.source.in_(('dict', 'pending'))).count()
            if show == 'waiting':
                q = q.filter(M.source.in_(('dict', 'pending')))
            words = [{'word': r.word, 'meaning': r.meaning, 'source': r.source or 'ai', 'sentence': r.sentence or '',
                      'lookups': r.lookups or 1} for r in q.order_by(M.lookups.desc(), M.word).limit(500).all()]
        except Exception:
            from models import db
            db.session.rollback()
    return render_template('mock_jamb/novel_words.html', title=title, words=words, counts=counts, show=show,
                           ai_ready=novel_reading.ai_ready(), index_url=url_for('mock_jamb.novels_library'))


@mock_jamb_bp.route('/novels/<key>')
@login_required
def novel_manage(key):
    from utils import novels, study
    e = _novel_or_404(key)
    eng = novels.english_subject()
    row = e['row']
    chapters = row.chapters.all() if row else []
    practice = novels.practice_questions(eng.id, e['value']) if eng else []
    return render_template('mock_jamb/novel_manage.html', e=e, row=row, chapters=chapters,
                           ch_counts=_novel_ch_counts(eng, e['value']),
                           practice=practice,
                           myschool_link='%s/english-language?novel=%s' % (
                               __import__('utils.myschool', fromlist=['x']).BASE,
                               __import__('utils.myschool', fromlist=['x']).novel_slug(e['title'])),
                           eng=eng, sources=novels.SOURCES, nice_size=novels.nice_size,
                           is_current=bool(study.current_novel()) and
                           __import__('utils.myschool', fromlist=['x']).same_novel(study.current_novel(), e['value']),
                           preview=None, raw='', errors=[], index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/novels/<key>/source', methods=['POST'])
@login_required
@csrf_protect
def novel_source(key):
    from utils import novels
    e = _novel_or_404(key)
    mode = request.form.get('question_source')
    if mode not in novels.SOURCE_KEYS:
        abort(400)
    row = novels.get(e['value'], create=True)
    row.question_source = mode
    row.updated_by = session.get('user_id')
    db.session.commit()
    novels.forget_cache()
    label = dict((k, l) for k, l, _d in novels.SOURCES)[mode]
    flash('%s: students now get %s.' % (e['title'], {'both': 'real JAMB past questions and your practice questions',
                                                      'jamb': 'only real JAMB past questions',
                                                      'school': 'only your practice questions'}[mode])
          + ' This applies to the study area and to Mock JAMB papers.', 'success')
    return redirect(_novel_url(key, 'source'))


@mock_jamb_bp.route('/novels/<key>/pdf', methods=['GET', 'POST'])
@login_required
@csrf_protect
def novel_pdf(key):
    from flask import send_file
    from utils import novels
    e = _novel_or_404(key)
    if request.method == 'GET':
        p = novels.pdf_path(e['row'])
        if not p:
            abort(404)
        return send_file(p, mimetype='application/pdf', download_name=e['row'].pdf_original or 'novel.pdf')
    row = novels.get(e['value'], create=True)
    try:
        novels.save_pdf(row, request.files.get('pdf'))
    except ValueError as err:
        db.session.rollback()
        flash(str(err), 'error')
        return redirect(_novel_url(key, 'pdf'))
    row.pdf_downloadable = True
    row.updated_by = session.get('user_id')
    db.session.commit()
    flash('PDF saved (%s). Students can download it from their Novel page.' % novels.nice_size(row.pdf_size), 'success')
    return redirect(_novel_url(key, 'pdf'))


@mock_jamb_bp.route('/novels/<key>/pdf/remove', methods=['POST'])
@login_required
@csrf_protect
def novel_pdf_remove(key):
    from utils import novels
    e = _novel_or_404(key)
    if e['row'] is not None:
        novels.remove_pdf(e['row'])
        db.session.commit()
    flash('PDF removed.', 'info')
    return redirect(_novel_url(key, 'pdf'))


@mock_jamb_bp.route('/novels/<key>/myschool', methods=['POST'])
@login_required
@csrf_protect
def novel_myschool_start(key):
    """Download every question myschool.ng lists for this novel (its link, e.g.
    myschool.ng/classroom/english-language?novel=wounds-to-wings) into the bank,
    tagged with the novel. Runs like the bank's myschool download: progress,
    Stop and Resume use the same /bank/scrape/* endpoints."""
    from utils import novels
    from utils import myschool as ms
    from utils.myschool_harvest import start_novel_harvest, get_state
    e = _novel_or_404(key)
    eng = novels.english_subject()
    if eng is None:
        return jsonify({'error': 'Add the "Use of English" subject first (Subjects).'}), 400
    link = (request.form.get('link') or '').strip()
    parsed = ms.parse_novel_link(link)
    if not parsed:
        return jsonify({'error': 'Paste the novel\'s myschool.ng link — it looks like '
                                 'https://myschool.ng/classroom/english-language?novel=wounds-to-wings'}), 400
    st = get_state() or {}
    if st.get('status') == 'running':
        what = ('the questions on %s' % st['novel']) if st.get('novel') else 'past questions for the question bank'
        return jsonify({'error': 'A myschool download is already running (%s). Stop it first, or wait for '
                                 'it to finish.' % what}), 409
    slug, novel = parsed
    out = start_novel_harvest(eng.id, eng.name, slug, novel, e['value'])
    from utils.audit import log_action
    log_action('mock_jamb.novel_myschool_start', detail='%s novel=%s' % (e['value'], novel))
    return jsonify(_harvest_on_server(out))


@mock_jamb_bp.route('/novels/<key>/questions.pdf')
@login_required
@rate_limited('export', max_requests=40, window_minutes=10)
def novel_questions_pdf(key):
    """The novel's questions as a printable paper, answer key on the last page.
    ``ch``: one chapter (else all); ``which``: both | jamb | school. Each
    download shuffles the questions and each question's options afresh."""
    from io import BytesIO
    from werkzeug.utils import secure_filename
    from utils import cbt_paper, novel_paper, novels
    from utils.school import school_profile, document_branding
    from utils.web_exports import pdf_response
    e = _novel_or_404(key)
    eng = novels.english_subject()
    ch = request.args.get('ch', type=int)
    which = request.args.get('which') if request.args.get('which') in novel_paper.WHICH else 'both'
    qs = novel_paper.questions(eng.id if eng else None, e['value'], chapter=ch, which=which)
    if not qs:
        flash(('No questions on chapter %d to download.' % ch) if ch else 'No questions on this novel to download yet.',
              'info')
        return redirect(_novel_url(key, 'download'))
    spec = novel_paper.spec(e['value'], novel_paper.shuffled(qs), chapter=ch, school=school_profile(),
                            branding=document_branding(), root=current_app.root_path,
                            size=request.args.get('size', 'm'), cols=request.args.get('cols', '1'))
    from utils.audit import log_action
    log_action('mock_jamb.novel_questions_pdf', detail='%s ch=%s which=%s n=%d' % (e['value'], ch or 'all', which, len(qs)))
    stem = secure_filename('%s %s questions' % (e['title'], ('chapter %d' % ch) if ch else 'all')) or 'novel_questions'
    return pdf_response(BytesIO(cbt_paper.render_pdf(spec)), stem + '.pdf', inline=False)


@mock_jamb_bp.route('/novels/<key>/questions', methods=['POST'])
@login_required
@csrf_protect
def novel_questions_add(key):
    """Bulk-add practice questions: pasted blocks / lines, or an Excel / CSV
    file. "Check" shows what was read without saving."""
    from utils import novels, study
    e = _novel_or_404(key)
    eng = novels.english_subject()
    if eng is None:
        flash('Add the subject "Use of English" (or "English Language") first.', 'error')
        return redirect(_novel_url(key, 'questions'))
    raw = request.form.get('raw') or ''
    f = request.files.get('file')
    if f and f.filename:
        rows, errors = novels.parse_sheet(f.read(), f.filename)
    else:
        rows, errors = novels.parse_text(raw)
    chapter = request.form.get('chapter', type=int)
    if request.form.get('action') != 'save' or not rows:
        if not rows and not errors:
            errors = ['No questions found. Paste them in the format shown, or choose a file.']
        row = e['row']
        return render_template('mock_jamb/novel_manage.html', e=e, row=row,
                               chapters=(row.chapters.all() if row else []),
                               ch_counts=_novel_ch_counts(eng, e['value']),
                               practice=novels.practice_questions(eng.id, e['value']), eng=eng,
                               sources=novels.SOURCES, nice_size=novels.nice_size,
                               is_current=__import__('utils.myschool', fromlist=['x']).same_novel(
                                   study.current_novel() or '', e['value']),
                               preview=rows, raw=raw, errors=errors, chapter=chapter,
                               index_url=url_for('mock_jamb.index'))
    novels.get(e['value'], create=True)
    added, dupes = novels.add_practice(eng, e['value'], rows, chapter=chapter,
                                       user_id=session.get('user_id'))
    db.session.commit()
    msg = 'Added %d practice question%s on %s.' % (added, '' if added == 1 else 's', e['title'])
    if dupes:
        msg += ' %d already in the bank were skipped.' % dupes
    if errors:
        msg += ' %d could not be read.' % len(errors)
    flash(msg, 'success' if added else 'warning')
    return redirect(_novel_url(key, 'questions'))


@mock_jamb_bp.route('/novels/<key>/questions/delete', methods=['POST'])
@login_required
@csrf_protect
def novel_questions_delete(key):
    from models import MockJAMBQuestion as Q, MockJAMBAnswer
    from utils import novels
    e = _novel_or_404(key)
    eng = novels.english_subject()
    mine = {q.id: q for q in (novels.practice_questions(eng.id, e['value']) if eng else [])}
    ids = mine.keys() if request.form.get('all') == '1' else \
        [i for i in (request.form.getlist('ids', type=int)) if i in mine]
    ids = list(ids)
    # a practice question a student already met in a mock stays (its answers
    # are part of a result) — it is only hidden from new papers by the setting
    used = {i for (i,) in db.session.query(MockJAMBAnswer.question_id).filter(
        MockJAMBAnswer.question_id.in_(ids or [-1])).distinct().all()}
    n = 0
    for i in ids:
        if i in used:
            continue
        db.session.delete(mine[i])
        n += 1
    db.session.commit()
    msg = 'Deleted %d practice question%s.' % (n, '' if n == 1 else 's')
    if used:
        msg += ' %d were kept because students answered them in a mock.' % len(used)
    flash(msg, 'success' if n else 'warning')
    return redirect(_novel_url(key, 'questions'))


@mock_jamb_bp.route('/novels/<key>/questions/chapter', methods=['POST'])
@login_required
@csrf_protect
def novel_questions_chapter(key):
    """Tag the ticked practice questions with a chapter (empty = no chapter),
    so students can answer questions on that chapter alone."""
    from utils import novels
    e = _novel_or_404(key)
    eng = novels.english_subject()
    mine = {q.id: q for q in (novels.practice_questions(eng.id, e['value']) if eng else [])}
    ids = [i for i in request.form.getlist('ids', type=int) if i in mine]
    ch = request.form.get('chapter', type=int)
    if not ids:
        flash('Tick the questions first.', 'warning')
        return redirect(_novel_url(key, 'questions'))
    for i in ids:
        mine[i].subtopic = novels.chapter_tag(ch if ch and 0 < ch < 1000 else None)
    db.session.commit()
    flash(('Moved %d question%s to chapter %d.' % (len(ids), '' if len(ids) == 1 else 's', ch)) if ch
          else 'Removed the chapter from %d question%s.' % (len(ids), '' if len(ids) == 1 else 's'), 'success')
    return redirect(_novel_url(key, 'questions'))


@mock_jamb_bp.route('/novels/<key>/chapter/new', methods=['GET', 'POST'], endpoint='novel_chapter_new')
@mock_jamb_bp.route('/novels/<key>/chapter/<int:chapter_id>', methods=['GET', 'POST'])
@login_required
@csrf_protect
def novel_chapter_edit(key, chapter_id=None):
    from models import JambNovelChapter
    from utils import novels
    e = _novel_or_404(key)
    row = e['row']
    ch = None
    if chapter_id:
        ch = db.session.get(JambNovelChapter, chapter_id)
        if ch is None or row is None or ch.novel_id != row.id:
            abort(404)
    if request.method == 'POST':
        body = novels.clean_body(request.form.get('body'))
        number = request.form.get('number', type=int)
        title = re.sub(r'\s+', ' ', request.form.get('title') or '').strip()[:200]
        if not body or not number or number < 0 or number > 999:
            flash('Give the chapter a number and paste its text.', 'error')
        else:
            row = novels.get(e['value'], create=True)
            if ch is None:
                ch = JambNovelChapter(novel_id=row.id)
                db.session.add(ch)
            ch.number, ch.title, ch.body = number, title or None, body
            ch.summary = novels.clean_body(request.form.get('summary')) or None
            ch.words = novels.word_count(body)
            ch.published = request.form.get('published') == '1'
            db.session.commit()
            flash('Saved chapter %d%s (%d words).' % (number, (' — ' + title) if title else '', ch.words), 'success')
            if request.form.get('next') == 'new':
                return redirect(url_for('mock_jamb.novel_chapter_new', key=key))
            return redirect(_novel_url(key, 'chapters'))
    nxt = 1
    if row is not None and ch is None:
        last = row.chapters.order_by(None).order_by(JambNovelChapter.number.desc()).first()
        nxt = (last.number + 1) if last else 1
    return render_template('mock_jamb/novel_chapter_edit.html', e=e, ch=ch, next_number=nxt,
                           form=request.form if request.method == 'POST' else None,
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/novels/<key>/chapter/<int:chapter_id>/delete', methods=['POST'])
@login_required
@csrf_protect
def novel_chapter_delete(key, chapter_id):
    from models import JambNovelChapter
    e = _novel_or_404(key)
    ch = db.session.get(JambNovelChapter, chapter_id)
    if ch is None or e['row'] is None or ch.novel_id != e['row'].id:
        abort(404)
    db.session.delete(ch)
    db.session.commit()
    flash('Chapter deleted.', 'info')
    return redirect(_novel_url(key, 'chapters'))


@mock_jamb_bp.route('/novels/<key>/chapters/split', methods=['POST'])
@login_required
@csrf_protect
def novel_chapters_split(key):
    """Paste the whole book at once: it is split on its "Chapter …" headings.
    A chapter number that already exists is replaced."""
    from models import JambNovelChapter
    from utils import novels
    e = _novel_or_404(key)
    parts = novels.split_chapters(request.form.get('book') or '')
    if not parts:
        flash('No "Chapter 1", "CHAPTER ONE" or "Chapter I" headings found — add the chapters one at a time instead.', 'error')
        return redirect(_novel_url(key, 'chapters'))
    row = novels.get(e['value'], create=True)
    have = {c.number: c for c in row.chapters.all()}
    for number, title, body in parts:
        ch = have.get(number) or JambNovelChapter(novel_id=row.id, number=number)
        if ch.id is None:
            db.session.add(ch)
            have[number] = ch
        ch.title, ch.body = title or None, body
        ch.words = novels.word_count(body)
        ch.published = True
    db.session.commit()
    flash('Saved %d chapters (%d words). Check a chapter or two to see the paragraphs came out right.'
          % (len(parts), sum(novels.word_count(b) for _n, _t, b in parts)), 'success')
    return redirect(_novel_url(key, 'chapters'))


# ---- students: read the novel online / download the PDF ----------------------
def _student_novel():
    """(title, library row) of the novel students study now, or (None, None)."""
    from utils import novels, study
    title = study.current_novel()
    return (title, novels.get(title)) if title else (None, None)


@mock_jamb_portal_bp.route('/study/novel/read/<int:number>')
def study_novel_read(number):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from models import JambNovelChapter
        from utils import novels
        title, row = _student_novel()
        if row is None:
            abort(404)
        chs = row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
        ch = next((c for c in chs if c.number == number), None)
        if ch is None:
            abort(404)
        i = chs.index(ch)
        from utils import study
        eng = study.english_subject()
        nq = len(study.novel_ids(eng.id, title, ch.number)) if eng is not None else 0
        view = 'summary' if (request.args.get('view') == 'summary' and (ch.summary or '').strip()) else 'full'
        from utils import novel_marks, novel_reading
        student = _study_student()
        reading = novel_reading.get(student.id, row.id)
        wpm = novel_reading.student_pace(student.id, row)
        return render_template('mock_jamb/study_novel_read.html', wpm=wpm, student=student, title=title,
                               spot=(reading['chapters'].get(str(ch.number)) if view == 'full' else None),
                               bookmarks=reading['bookmarks'], stats=reading['stats'],
                               marks=novel_marks.marks_for(student.id, row.id, ch.number), mark_colors=novel_marks.COLORS,
                               nq=nq, view=view, summary=novels.summary_html(ch.summary or ''),
                               summary_minutes=novels.read_minutes(novels.word_count(ch.summary or ''), wpm),
                               ch=ch, body=novels.chapter_html(ch.body), chapters=chs,
                               prev=(chs[i - 1] if i else None), nxt=(chs[i + 1] if i + 1 < len(chs) else None),
                               minutes=novels.read_minutes(ch.words, wpm), nkey=novels.key_for(title),
                               has_pdf=bool(row.pdf_downloadable is not False and novels.pdf_path(row)))
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/reading', methods=['GET', 'POST'])
def study_novel_reading():
    """Where the student is in the novel, shared with the student app: GET it,
    or POST this browser's progress to fold in (the newer entry wins)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import novel_reading
        title, row = _student_novel()
        if row is None:
            abort(404)
        student = _study_student()
        if request.method == 'POST':
            return jsonify(reading=novel_reading.merge(student.id, row.id, request.get_json(silent=True) or {}))
        return jsonify(reading=novel_reading.get(student.id, row.id))
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/define', methods=['POST'])
def study_novel_define():
    """The meaning of a selected word, as used in its sentence."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import novel_reading
        title, row = _student_novel()
        if row is None:
            abort(404)
        student = _study_student()
        d = request.get_json(silent=True) or {}
        res, err = novel_reading.define(student.id, row.id, title, d.get('word'), d.get('sentence'))
        if err:
            return jsonify(ok=False, error=err), 400
        w = novel_reading.clean_word(d.get('word')).lower()
        saved = any(x['word'].lower() == w for x in novel_reading.get(student.id, row.id)['words'])
        return jsonify(ok=True, meaning=res['meaning'], source=res['source'], note=res['note'],
                       pending=res['source'] == 'pending', saved=saved)
    return _inner()


@mock_jamb_portal_bp.route('/study/admission')
def study_admission():
    """My admission target: the aggregate for each choice, the PUTME and JAMB
    scores needed, and Safe / Borderline / Risky (JSON with ?json=1)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import admission_calc as ac
        student = _study_student()
        sess = get_active_session()
        data = ac.page(student, request.args, sess.id if sess else None)
        if request.args.get('json'):
            return jsonify(data)
        return render_template('mock_jamb/study_admission.html', student=student, data=data)
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/people')
def study_novel_people():
    """Who's who: the characters from the chapter summaries (JSON with ?json=1)."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from models import JambNovelChapter
        from utils import novel_reading
        title, row = _student_novel()
        if row is None:
            abort(404)
        chs = row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
        people = novel_reading.characters(chs)
        if request.args.get('json'):
            return jsonify(characters=people)
        return render_template('mock_jamb/study_novel_people.html', student=_study_student(), title=title,
                               people=people)
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/words')
def study_novel_words():
    """The student's saved words, with their meanings."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import novel_reading
        title, row = _student_novel()
        if row is None:
            abort(404)
        student = _study_student()
        return render_template('mock_jamb/study_novel_words.html', student=student, title=title,
                               reading=novel_reading.get(student.id, row.id))
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/marks', methods=['GET', 'POST'])
def study_novel_marks():
    """The student's highlights and notes on the novel: GET the page that
    lists them all (or JSON with ?json=1), POST to add or change one."""
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import novel_marks, novels
        title, row = _student_novel()
        if row is None:
            abort(404)
        student = _study_student()
        if request.method == 'POST':
            m, err = novel_marks.save(student.id, row.id, request.get_json(silent=True) or request.form)
            return (jsonify(ok=True, mark=m) if m else (jsonify(ok=False, error=err), 400))
        marks = novel_marks.marks_for(student.id, row.id)
        if request.args.get('json'):
            return jsonify(marks=marks)
        from models import JambNovelChapter
        chs = {c.number: c.title for c in row.chapters.filter_by(published=True).order_by(JambNovelChapter.number)}
        color = request.args.get('color') if request.args.get('color') in novel_marks.COLORS else ''
        return render_template('mock_jamb/study_novel_marks.html', student=student, title=title, chapters=chs,
                               marks=[m for m in marks if not color or m['color'] == color], all_marks=marks,
                               color=color, colors=novel_marks.COLORS)
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/marks/<int:mid>/delete', methods=['POST'])
def study_novel_mark_delete(mid):
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from utils import novel_marks
        title, row = _student_novel()
        if row is None:
            abort(404)
        return jsonify(ok=bool(novel_marks.remove(_study_student().id, row.id, mid)))
    return _inner()


@mock_jamb_portal_bp.route('/study/novel/pdf')
def study_novel_pdf():
    from routes.cbt import cbt_login_required

    @cbt_login_required
    def _inner():
        from flask import send_file
        from utils import novels
        title, row = _student_novel()
        p = novels.pdf_path(row) if row is not None and row.pdf_downloadable is not False else None
        if not p:
            abort(404)
        name = re.sub(r'[^A-Za-z0-9 _-]+', '', title.split(' — ')[0]).strip() or 'novel'
        resp = send_file(p, mimetype='application/pdf', as_attachment=request.args.get('view') != '1',
                         download_name=name + '.pdf', max_age=0)
        resp.headers['Cache-Control'] = 'private, no-store'
        return resp
    return _inner()


# ---------------------------------------------------------------------------
# Offline sitting with the Exam Kit app (utils/mock_jamb_offline.py,
# offline_kit/): download the papers for a teacher's phone, upload results.
# ---------------------------------------------------------------------------
KIT_APK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       'offline_kit', 'releases', 'exam-kit.apk')


def _offline_page(exam, summary=None, qr_text=''):
    from models import MockJAMBOfflinePackage
    from utils.mock_jamb_offline import eligible_students, eligibility_summary
    pkgs = (MockJAMBOfflinePackage.query.filter_by(mock_exam_id=exam.id)
            .order_by(MockJAMBOfflinePackage.id.desc()).limit(10).all())
    try:
        n_eligible = len(eligible_students(exam))
        for_classes, for_session = eligibility_summary(exam)
    except Exception:
        db.session.rollback()
        n_eligible, for_classes, for_session = None, [], ''
    return render_template('mock_jamb/offline.html', exam=exam, packages=pkgs, n_eligible=n_eligible,
                           summary=summary, qr_text=qr_text, kit_ready=os.path.isfile(KIT_APK),
                           for_classes=for_classes, for_session=for_session,
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/exam/<int:exam_id>/offline')
@login_required
def offline_sitting(exam_id):
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    return _offline_page(exam)


@mock_jamb_bp.route('/exam/<int:exam_id>/offline/package', methods=['POST'])
@login_required
@csrf_protect
def offline_package(exam_id):
    from utils.mock_jamb_offline import build_package
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    try:
        data, row, info = build_package(exam, session.get('user_id'))
    except ValueError as e:
        flash(str(e), 'error')
        return redirect(url_for('mock_jamb.offline_sitting', exam_id=exam_id))
    name = re.sub(r'[^A-Za-z0-9]+', '-', exam.display_name or 'mock').strip('-')[:50] or 'mock'
    resp = make_response(data)
    resp.headers['Content-Type'] = 'application/zip'
    resp.headers['Content-Disposition'] = 'attachment; filename="%s-offline-%d.zip"' % (name, row.id)
    resp.headers['Cache-Control'] = 'private, no-store'
    tok = re.sub(r'[^0-9]', '', request.form.get('dl_token') or '')[:24]
    if tok:      # lets the page know the download has started (it can't see the file itself)
        resp.set_cookie('ofpkg', tok, max_age=120, samesite='Lax', secure=request.is_secure, httponly=False)
    return resp


@mock_jamb_bp.route('/exam/<int:exam_id>/offline/upload', methods=['POST'])
@login_required
@csrf_protect
def offline_upload(exam_id):
    from utils.mock_jamb_offline import import_results
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    f = request.files.get('results')
    text = ''
    if f and f.filename:
        text = f.read(20 * 1024 * 1024).decode('utf-8', 'replace')
    qr = (request.form.get('qr') or '').strip()
    if not text and not qr:
        flash('Choose the results file from the Exam Kit, or paste QR codes.', 'error')
        return redirect(url_for('mock_jamb.offline_sitting', exam_id=exam_id))
    summary = {'added': [], 'skipped': [], 'errors': []}
    for part in (text, qr):
        if part.strip():
            s = import_results(exam, part)
            for k in summary:
                summary[k].extend(s[k])
    if summary['added']:
        flash('Added %d result%s. They are marked and show on the results page.'
              % (len(summary['added']), '' if len(summary['added']) == 1 else 's'), 'success')
    elif not summary['errors']:
        flash('Nothing new to add.', 'info')
    return _offline_page(exam, summary=summary, qr_text='' if summary['added'] else qr)


@mock_jamb_bp.route('/exam/<int:exam_id>/offline/slips')
@login_required
def offline_slips(exam_id):
    """Printable login slips: each student's name, Student ID and 4-digit
    exam PIN for the Exam Kit (they can use their portal password instead)."""
    from utils.mock_jamb_offline import pin_slips
    from utils.school import school_profile
    exam = db.get_or_404(MockJAMBExam, exam_id)
    require_branch_access(exam.branch_id)
    rows = pin_slips(exam)
    classes = sorted({c for _, c, _ in rows if c})
    want = request.args.get('cls') or ''
    if want:
        rows = [r for r in rows if r[1] == want]
    try:
        school = (school_profile() or {}).get('name') or ''
    except Exception:
        school = ''
    resp = make_response(render_template('mock_jamb/offline_slips.html', exam=exam, rows=rows,
                                          classes=classes, want=want, school=school))
    resp.headers['Cache-Control'] = 'private, no-store'
    return resp


@mock_jamb_bp.route('/offline/exam-kit.apk')
@login_required
def offline_kit_apk():
    from flask import send_file
    if not os.path.isfile(KIT_APK):
        abort(404)
    return send_file(KIT_APK, mimetype='application/vnd.android.package-archive', as_attachment=True,
                     download_name='exam-kit.apk', max_age=0)


# ---- number variants (utils/question_variants.py) -------------------------------------
def _variant_subjects():
    from utils import study, question_variants as qv
    return sorted([s for s in study.subjects_for_staff() if qv.calc_subject(s.name)], key=lambda s: s.name.lower())


@mock_jamb_bp.route('/study/variants')
@login_required
def study_variants_admin():
    """Number templates: which calculation questions can be shown with new
    numbers to a student who has seen them before."""
    from utils import question_variants as qv
    subs = _variant_subjects()
    sid = request.args.get('subject_id', type=int) or (subs[0].id if subs else None)
    subject = db.session.get(Subject, sid) if sid else None
    show = request.args.get('show') if request.args.get('show') in ('pending', 'ok', 'off', 'check') else ''
    per = qv.PER_PAGE
    total = qv.subject_total(sid, show or None) if subject else 0
    pages = max(1, -(-total // per))
    page = min(max(request.args.get('page', 1, type=int) or 1, 1), pages)
    from utils.mathtext import question_html
    rows = []
    # only what the list shows, so the staff app downloads a few KB, not every
    # question's worked solution and template
    for r in (qv.subject_rows(sid, status=show or None, page=page, per=per) if subject else []):
        q, smp, row = r['question'], r['sample'], r['row']
        out = {'row': {'question_id': row.question_id, 'status': row.status, 'source': row.source,
                       'why': qv.check_why(row)},
               'question': ({'id': q.id, 'exam_year': q.exam_year, 'question_text': q.question_text} if q is not None else None),
               'sample': ({'text': smp['text'], 'options': smp['options'], 'correct': smp['correct']} if smp else None)}
        if q is not None:
            out['copy'] = qv.copy_text(q, smp, row.status)
        if smp:
            out['sample_html'] = question_html(smp['text'])
            out['sample_opts'] = [(L, question_html(t)) for L, t in smp['options']]
        rows.append(out)
    from utils import formula_ai
    ai = formula_ai.status()
    ai['left'] = len(formula_ai.candidates(sid)) if subject and ai['on'] else 0
    ai['job'] = _variants_ai_job(sid) if subject else None
    return render_template('mock_jamb/study_variants_admin.html', subjects=subs, subject=subject, rows=rows, show=show,
                           ai=ai,
                           counts=qv.counts(sid) if subject else {}, index_url=url_for('mock_jamb.index'),
                           page=page, pages=pages, per=per, total=total,
                           report=(request.args.get('report') or ''))


@mock_jamb_bp.route('/study/variants/build', methods=['POST'])
@login_required
@csrf_protect
def study_variants_build():
    from utils import question_variants as qv
    sid = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, sid) if sid else None
    if subject is None or subject not in _variant_subjects():
        abort(404)
    res = qv.build_subject(subject, apply=True)
    top = sorted(res['reasons'].items(), key=lambda kv: -kv[1])[:4]
    flash('Checked %d calculation question%s: %d can now get new numbers%s.' % (
        res['checked'], '' if res['checked'] == 1 else 's', res['made'],
        (' (left alone: ' + '; '.join('%s — %d' % kv for kv in top) + ')') if top else ''), 'success')
    return redirect(url_for('mock_jamb.study_variants_admin', subject_id=sid))


def _variants_ai_job(subject_id):
    """The latest AI run for a subject (to show its progress), or None."""
    try:
        from models import BackgroundJob
        from utils.jobs import _ensure_table
        _ensure_table()
        j = (BackgroundJob.query.filter(BackgroundJob.kind == 'variants_ai',
                                        BackgroundJob.params.like('%%"subject_id": %d,%%' % subject_id))
             .order_by(BackgroundJob.id.desc()).first())
    except Exception:
        db.session.rollback()
        return None
    if j is None:
        return None
    return {'status': j.status, 'progress': j.progress or 0, 'total': j.total or 0, 'message': j.message or ''}


@mock_jamb_bp.route('/study/variants/ai', methods=['POST'])
@login_required
@csrf_protect
def study_variants_ai():
    """Switch AI help on or off; or run it on the questions the bulk run
    skipped (in the background when the jobs worker runs, else a few now)."""
    from utils import formula_ai, jobs
    sid = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, sid) if sid else None
    if subject is None or subject not in _variant_subjects():
        abort(404)
    act = request.form.get('action')
    if act in ('on', 'off'):
        formula_ai.set_enabled(act == 'on')
        flash('AI help switched %s.%s' % (act, '' if act == 'on' else
              ' Nothing uses tokens now: formulas come from the worked solutions and what you type.'), 'success')
    elif act == 'run':
        st = formula_ai.status()
        if not st['on']:
            flash('AI help is switched off. Switch it on first.', 'error')
        elif not st['ready']:
            flash(st['why'], 'error')
        else:
            ids = formula_ai.candidates(subject.id)
            if not ids:
                flash('No questions left for the AI to try in %s.' % subject.name, 'success')
            elif jobs.async_enabled():
                jobs.enqueue('variants_ai', {'subject_id': subject.id, 'ids': ids})
                flash('AI is working through %d question%s in the background. Refresh to see progress; '
                      'what it makes waits for your approval.' % (len(ids), '' if len(ids) == 1 else 's'), 'success')
            else:
                res = formula_ai.run_bulk(subject.id, ids[:INLINE_AI])
                flash('AI tried %d question%s: %d can now get new numbers (waiting for approval).%s%s' % (
                    res['tried'], '' if res['tried'] == 1 else 's', res['made'],
                    (' Stopped: %s.' % res['stopped']) if res['stopped'] else '',
                    (' Tap again for the next %d.' % INLINE_AI) if len(ids) > INLINE_AI and not res['stopped'] else ''),
                    'success' if not res['stopped'] else 'error')
    return redirect(url_for('mock_jamb.study_variants_admin', subject_id=sid))


INLINE_AI = 10       # without the jobs worker, questions per tap (each is one AI call)


def _version_subjects():
    from utils import study
    return sorted(study.subjects_for_staff(), key=lambda s: s.name.lower())


def _job_of(kind, subject_id):
    try:
        from models import BackgroundJob
        from utils.jobs import _ensure_table
        _ensure_table()
        j = (BackgroundJob.query.filter(BackgroundJob.kind == kind,
                                        BackgroundJob.params.like('%%"subject_id": %d,%%' % subject_id))
             .order_by(BackgroundJob.id.desc()).first())
    except Exception:
        db.session.rollback()
        return None
    return None if j is None else {'status': j.status, 'progress': j.progress or 0, 'total': j.total or 0,
                                   'message': j.message or ''}


INLINE_VERSIONS = 3      # without the jobs worker, questions per tap (each is about 7 AI calls)


@mock_jamb_bp.route('/study/versions', methods=['GET', 'POST'])
@login_required
@csrf_protect
def study_versions():
    """Versions of questions written by AI: write them in bulk, check and
    approve them. Students who have met a question get an approved version."""
    from utils import ai_versions, formula_ai, jobs
    from utils import question_variants as qv
    from utils.mathtext import question_html
    from models import QuestionAIVersion, local_now
    subs = _version_subjects()
    src = request.form if request.method == 'POST' else request.args
    sid = src.get('subject_id', type=int) or (subs[0].id if subs else None)
    subject = db.session.get(Subject, sid) if sid else None
    if request.method == 'POST':
        if subject is None or subject not in subs:
            abort(404)
        act = request.form.get('action')
        back = dict(subject_id=sid, show=request.form.get('show') or 'pending', page=request.form.get('page', type=int) or 1)
        if act == 'write':
            st = formula_ai.status()
            if not st['on']:
                flash('AI help is switched off (New numbers page). Switch it on first.', 'error')
            elif not st['ready']:
                flash(st['why'], 'error')
            else:
                ids = ai_versions.candidates(subject.id)
                if not ids:
                    flash('Every question the AI can read in %s already has versions.' % subject.name, 'success')
                elif jobs.async_enabled():
                    jobs.enqueue('ai_versions', {'subject_id': subject.id, 'ids': ids})
                    flash('AI is writing versions for %d questions in the background. Refresh to see progress; '
                          'they wait for your approval.' % len(ids), 'success')
                else:
                    res = ai_versions.run_bulk(subject.id, ids[:INLINE_VERSIONS])
                    flash('AI wrote %d versions for %d question%s (waiting for approval); the checks refused %d.%s' % (
                        res['made'], res['tried'], '' if res['tried'] == 1 else 's', res['refused'],
                        (' Stopped: %s.' % res['stopped']) if res['stopped'] else ''),
                        'error' if res['stopped'] else 'success')
        elif act in ('approve', 'off', 'on'):
            ids = [int(x) for x in request.form.getlist('version_id') if str(x).isdigit()]
            qy = QuestionAIVersion.query.filter(QuestionAIVersion.subject_id == sid)
            if act == 'approve' and request.form.get('all') == '1':
                qy = qy.filter(QuestionAIVersion.status == 'pending')
            elif ids:
                qy = qy.filter(QuestionAIVersion.id.in_(ids))
            else:
                qy = None
                flash('Tick the versions you have checked.', 'error')
            if qy is not None:
                n = 0
                for r in qy.all():
                    r.status = 'off' if act == 'off' else 'ok'
                    r.why = None if act != 'off' else r.why
                    r.updated_at = local_now()
                    n += 1
                db.session.commit()
                flash('%d version%s %s.' % (n, '' if n == 1 else 's', 'switched off' if act == 'off' else 'approved: students who have met these questions can now get them'), 'success')
        return redirect(url_for('mock_jamb.study_versions', **back))
    show = request.args.get('show') if request.args.get('show') in ('pending', 'ok', 'off', 'check', 'all') else 'pending'
    per = qv.PER_PAGE
    rows, total, counts = [], 0, {}
    if subject:
        qv.ensure_table()
        qy = QuestionAIVersion.query.filter(QuestionAIVersion.subject_id == sid)
        if show != 'all':
            qy = qy.filter(QuestionAIVersion.status == show)
        total = qy.count()
        counts = ai_versions.counts(sid)
    pages = max(1, -(-total // per))
    page = min(max(request.args.get('page', 1, type=int) or 1, 1), pages)
    if subject and total:
        found = qy.order_by(QuestionAIVersion.question_id, QuestionAIVersion.id).offset((page - 1) * per).limit(per).all()
        qs = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_({r.question_id for r in found})).all()}
        for r in found:
            d, q = ai_versions._d(r), qs.get(r.question_id)
            rows.append({'id': r.id, 'question_id': r.question_id, 'status': r.status, 'kind': r.kind, 'why': r.why or '',
                         'checks': d.get('checks') or [],
                         'text': d.get('text', ''), 'options': d.get('options') or [], 'correct': d.get('correct', ''),
                         'html': str(question_html(d.get('text', ''))),
                         'opts_html': [[L, str(question_html(t))] for L, t in d.get('options') or []],
                         'explain_html': str(question_html(d.get('explain') or '')),
                         'original': ({'html': str(question_html(q.question_text)), 'correct': (q.correct_option or '').upper(),
                                       'text': q.question_text, 'options': [[L, t] for L, t in q.options if t],
                                       'opts_html': [[L, str(question_html(t))] for L, t in q.options if t]} if q else None)})
    ai = formula_ai.status()
    ai['left'] = len(ai_versions.candidates(sid)) if subject and ai['on'] and ai['ready'] else 0
    ai['calls'] = ai_versions.CALLS_PER_QUESTION
    ai['job'] = _job_of('ai_versions', sid) if subject else None
    return render_template('mock_jamb/study_versions.html', subjects=subs, subject=subject, rows=rows, show=show,
                           counts=counts, ai=ai, page=page, pages=pages, per=per, total=total,
                           index_url=url_for('mock_jamb.index'))


@mock_jamb_bp.route('/study/variants/approve', methods=['POST'])
@login_required
@csrf_protect
def study_variants_approve():
    """Approve waiting templates after looking at their examples: the ticked
    ones, or every waiting one in the subject."""
    from utils import question_variants as qv
    sid = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, sid) if sid else None
    if subject is None or subject not in _variant_subjects():
        abort(404)
    ids = [int(x) for x in request.form.getlist('question_id') if str(x).isdigit()]
    if not ids and request.form.get('all') != '1':
        flash('Tick the questions you have checked, or approve them all.', 'error')
    else:
        n = qv.approve(ids if ids else None, subject_id=sid)
        flash('%d question%s approved: students who have seen them now get new numbers.' % (n, '' if n == 1 else 's'),
              'success')
    return redirect(url_for('mock_jamb.study_variants_admin', subject_id=sid, show=request.form.get('show') or '',
                            page=request.form.get('page', type=int) or 1))


def _ai_on():
    from utils import formula_ai
    return formula_ai.enabled()


def _printed(text):
    """The numbers the question prints, as they're written: the only values a
    formula's givens may use (besides 0 and stated constants)."""
    from utils import num_forms as nf
    out = []
    for t in nf.scan(text or ''):
        if t['ok'] and t['raw'] not in out:
            out.append(t['raw'])
    return out


@mock_jamb_bp.route('/study/variants/<int:question_id>', methods=['GET', 'POST'])
@login_required
@csrf_protect
def study_variant_edit(question_id):
    """One question's template: see sample variants, switch it off/on, or
    write the formula by hand."""
    import json as _json
    from models import QuestionTemplate
    from utils import question_variants as qv
    from utils.mathtext import question_html
    q = db.get_or_404(MockJAMBQuestion, question_id)
    subject = db.session.get(Subject, q.subject_id)
    if subject is None or subject not in _variant_subjects():
        abort(404)
    qv.ensure_table()
    row = QuestionTemplate.query.filter_by(question_id=q.id).first()
    edit_note, fits = '', True
    if request.method == 'GET' and row is not None:
        # the question may have been edited since its new numbers were made
        # (in the bank, the staff app or an import): rebuild them, or say why not,
        # rather than show examples of the old wording
        try:
            edit_note = qv.follow_edit(q, subject.name)
        except Exception:
            db.session.rollback()
        if edit_note:
            fits = not edit_note.startswith('New numbers are switched off')
            row = QuestionTemplate.query.filter_by(question_id=q.id).first()
    tpl = _json.loads(row.data) if row and row.data else None
    form = qv.parts(tpl)
    why, suggested = '', None
    if request.method == 'POST':
        act = request.form.get('action')
        if act in ('off', 'on', 'approve') and row is not None:
            if act == 'off':
                row.status = 'off'
            else:
                qv.set_live(row)                 # back in use; results watched afresh
            db.session.commit()
            flash('Approved: students who have seen this question now get new numbers.' if act == 'approve'
                  else 'New numbers switched %s for this question.' % act, 'success')
            return redirect(url_for('mock_jamb.study_variant_edit', question_id=q.id))
        if act == 'auto':
            new, why = qv.build(q, subject.name)
            if new:
                if row is not None:
                    row.source = 'auto'
                qv.save(q, new, 'auto')
                db.session.commit()
                flash('Template read from the worked solution and checked. Look at the examples, then approve it.', 'success')
                return redirect(url_for('mock_jamb.study_variant_edit', question_id=q.id))
        if act == 'save':
            form = {k: request.form.get(k) or '' for k in ('formula', 'givens', 'find')}
            new, why = qv.build_from_parts(q, form['formula'], form['givens'], form['find'])
            if new:
                qv.save(q, new, 'staff')
                db.session.commit()
                flash('Your template is checked and saved.', 'success')
                return redirect(url_for('mock_jamb.study_variant_edit', question_id=q.id))
        if act == 'suggest':
            from utils import formula_ai
            got, swhy = (formula_ai.suggest(q, subject.name) if formula_ai.enabled()
                         else (None, 'AI help is switched off (New numbers page)'))
            if got:
                suggested = got                  # shown as a Preview below: nothing saved
            else:
                flash("Couldn't work out a formula: %s." % swhy, 'error')
        if why:
            flash("Not saved: %s." % why, 'error')
    # Preview (GET, nothing saved): examples from the formula typed in the form
    preview = None
    src = request.args if request.method == 'GET' else request.form
    if suggested:
        src = dict(suggested, preview='1')
    if suggested or (request.method == 'GET' and src.get('preview')) or (request.method == 'POST' and src.get('action') == 'preview'):
        form = {k: src.get(k) or '' for k in ('formula', 'givens', 'find')}
        ptpl, pwhy = qv.build_from_parts(q, form['formula'], form['givens'], form['find'])
        preview = {'ok': bool(ptpl), 'why': pwhy or '', 'samples': [], 'numbers': None,
                   'formula_html': str(question_html('\\(%s\\)' % form['formula'])) if form['formula'].strip() else ''}
        if ptpl:
            preview['samples'] = [v for v in (qv.make(ptpl, s) for s in qv.SAMPLE_SEEDS[:3]) if v]
            if not preview['samples']:
                preview.update(ok=False, why="no sensible new numbers could be made from it")

    from utils.mathtext import latex_to_text

    def _nums(t):
        n = qv.numbers(t)
        return {k: [{'html': str(question_html('\\(%s\\)' % x)), 'text': latex_to_text(x)} for x in v] for k, v in n.items()}

    def _show(vs):
        for v in vs:
            v['html'] = question_html(v['text'])
            v['opts'] = [(L, question_html(t)) for L, t in v['options']]
            v['explain_html'] = question_html(v['explain'])
            v.pop('values', None)
        return vs
    samples = _show([v for v in (qv.make(tpl, s) for s in qv.SAMPLE_SEEDS[:3]) if v] if tpl and fits else [])
    if preview:
        _show(preview['samples'])
        preview['numbers'] = _nums(ptpl) if preview['ok'] else {'changes': [], 'fixed': []}
    return render_template('mock_jamb/study_variant_edit.html', q=q, subject=subject, row=row, tpl=tpl, form=form,
                           check_why=qv.check_why(row), edit_note=edit_note,
                           copy=qv.copy_text(q, samples[0] if samples else None, row.status if row else None),
                           q_options=[[L, getattr(q, 'option_' + L.lower())] for L in 'ABCD' if getattr(q, 'option_' + L.lower(), None)],
                           samples=samples, q_html=question_html(q.question_text), preview=preview,
                           suggested=bool(suggested and preview and preview['ok']),
                           ai_on=_ai_on(),
                           printed=_printed(q.question_text),
                           numbers=_nums(tpl),
                           formula_html=(question_html('\\(%s\\)' % tpl['formula_tex']) if tpl and tpl.get('formula_tex') else ''),
                           bank_edit_url=url_for('mock_jamb.bank_edit_question', question_id=q.id,
                                                 next=url_for('mock_jamb.study_variant_edit', question_id=q.id)),
                           back=url_for('mock_jamb.study_variants_admin', subject_id=subject.id),
                           index_url=url_for('mock_jamb.index'))
