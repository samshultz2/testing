"""
CBT / Online Tests.

Two surfaces:
  * Admin/teacher (``cbt_bp`` at /cbt): build exams + questions, set the per-exam
    access password, publish, view results, and manage student portal passwords.
  * Student portal (``cbt_portal_bp`` at /exam): a separate login (student ID +
    portal password); shows exams active for the student's class *today*; each
    exam is gated by its own access password; answers are auto-graded.
"""
from datetime import datetime, timedelta
from utils.helpers import get_active_term, safe_redirect, session_terms
from functools import wraps
import hmac
import io
import os
import random
import secrets

from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, session, jsonify, Response, current_app, abort)
from werkzeug.utils import secure_filename
from utils.web_exports import xlsx_response, pdf_response, formula_guard
from sqlalchemy import func
from sqlalchemy.orm import contains_eager

from models import (db, CBTExam, CBTQuestion, CBTAttempt, CBTAnswer, CBTViolation,
                    QuestionBank, CBTLoginEvent, CBTDeviceSession, Subject, SchoolClass,
                    ClassArm, Term, Student, StudentEnrollment, ClassArmAssignment,
                    SchoolSettings)
from utils.access_control import login_required, admin_required, is_admin
from utils import timeutil
from utils.useragent import parse_user_agent
from utils.search import like_term

cbt_bp = Blueprint('cbt', __name__, url_prefix='/cbt')
cbt_portal_bp = Blueprint('cbt_portal', __name__, url_prefix='/exam')

from utils import student_presence as _presence   # noqa: E402
_presence.install(cbt_portal_bp)                  # who's online + what they're doing

# Auto-generated portal PINs are printed on credential sheets and typed by
# students/parents, so we use an unambiguous alphabet (no 0/O/1/I/L) and 8
# characters (~40 bits) — far stronger than the old 24-bit 6-hex token while
# staying easy to read and key in.
_PIN_ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'


def _gen_portal_pin(n=8):
    return ''.join(secrets.choice(_PIN_ALPHABET) for _ in range(n))


# ── answer-key cache ──────────────────────────────────────────────────────────
# The correct-option map for an exam is read on every autosave batch by the whole
# cohort and never changes during a sitting, so cache it (Redis when available,
# in-process otherwise). Invalidated automatically whenever an exam's questions
# change via the SQLAlchemy event listener below — it can't be bypassed by a
# route that forgets to clear it.
def _tns():
    """Cache-key namespace for the active school. In multi-tenant mode a single
    Redis is shared by every school, so keys MUST be namespaced per tenant or
    school A's exam 42 would collide with school B's exam 42 (wrong answer key →
    cross-tenant mis-grading). 'single' in single-school mode."""
    try:
        from utils.tenant_runtime import current_tenant
        t = current_tenant()
        return t.subdomain if t is not None else 'single'
    except Exception:
        return 'single'


def _exam_answer_key(exam_id):
    """{question_id: correct_option} for an exam, cached (tenant-namespaced)."""
    from utils import cache
    ck = f'cbt:{_tns()}:key:{exam_id}'
    cached = cache.get_json(ck)
    if cached is not None:
        return {int(k): v for k, v in cached.items()}
    rows = (CBTQuestion.query.filter_by(exam_id=exam_id)
            .with_entities(CBTQuestion.id, CBTQuestion.correct_option).all())
    key = {qid: opt for qid, opt in rows}
    cache.set_json(ck, {str(k): v for k, v in key.items()}, ttl=6 * 3600)
    return key


def _invalidate_answer_key(exam_id):
    from utils import cache
    cache.delete(f'cbt:{_tns()}:key:{exam_id}')


from sqlalchemy import event as _sa_event   # noqa: E402


@_sa_event.listens_for(CBTQuestion, 'after_insert')
@_sa_event.listens_for(CBTQuestion, 'after_update')
@_sa_event.listens_for(CBTQuestion, 'after_delete')
def _drop_answer_key_cache(mapper, connection, target):
    try:
        _invalidate_answer_key(target.exam_id)
    except Exception:
        pass


# ── async analytics + grading (see utils.jobqueue) ────────────────────────────
def _async_grading_enabled():
    """Queued grading only when explicitly enabled AND a real queue backs it —
    otherwise submit() grades inline (the correct, immediate default)."""
    from utils import jobqueue
    flag = os.environ.get('CBT_ASYNC_GRADING', '').strip().lower()
    return flag in ('1', 'true', 'yes', 'on') and jobqueue.backend_enabled()


def _refresh_exam_analytics(exam_id):
    """Recompute the psychometric item analysis and cache it. Called only from the
    background worker (never on a user request), so analytics stay asynchronous."""
    from utils import cache
    from utils.psychometrics import item_analysis as _analyse
    try:
        data = _analyse(exam_id)
    except Exception:
        return
    cache.set_json(f'cbt:{_tns()}:ia:{exam_id}', data, ttl=6 * 3600)


def _cbt_grade_job(app, payload):
    attempt_id = payload.get('attempt_id')
    a = db.session.get(CBTAttempt, attempt_id) if attempt_id else None
    if not a or a.status == 'Submitted':
        return
    exam = db.session.get(CBTExam, a.exam_id)
    if not exam:
        return
    # _finalize itself enqueues the best-effort analytics refresh on commit.
    _finalize(a, exam)


def _cbt_analytics_job(app, payload):
    exam_id = payload.get('exam_id')
    if exam_id:
        _refresh_exam_analytics(exam_id)


from utils import jobqueue as _jobqueue   # noqa: E402
_jobqueue.register('cbt_grade', _cbt_grade_job)
_jobqueue.register('cbt_analytics', _cbt_analytics_job)


# --- SPA helpers (no-reload React shell + JSON-aware action responses) ---
from utils.spa import section_responders
_wants_json, _render, _ok, _err = section_responders(
    'cbt/app.html', 'cbt_json', 'cbt.dashboard')


def _notify_exam_scheduled(exam, *, verb):
    """Bell the branch's admins that a CBT exam was created or published.
    Students have no persistent session this app could notify into (their
    portal login only lasts the time they're on the exam-taking page), so
    this is staff-facing only -- they're expected to tell students some
    other way (announcement, SMS, in class)."""
    from utils import automations
    if not automations.is_enabled('cbt_exam_scheduled'):
        return
    try:
        from utils.notify import notify_branch_admins, actor_label
        bits = []
        if exam.subject:
            bits.append(exam.subject.name)
        if exam.school_class:
            cls = exam.school_class.name
            if exam.arm and not getattr(exam.arm, 'is_default', False):
                cls += f' {exam.arm.name}'
            bits.append(cls)
        where = ' — ' + ' '.join(bits) if bits else ''
        when = exam.exam_date.strftime('%d %b %Y') if exam.exam_date else 'an unset date'
        notify_branch_admins(
            f'CBT exam {verb}',
            body=f'{exam.title}{where}, {when} · by {actor_label()}',
            url=url_for('cbt.exam_detail', exam_id=exam.id),
            branch_id=exam.branch_id, category='success' if verb == 'published' else 'info')
    except Exception:
        pass


def _exam_403(exam_id):
    """Load a staff-managed CBT exam by id, enforcing branch access so a guessed
    id can't reach another branch's exam (central users still see everything)."""
    from utils.branch_scope import require_branch_access
    e = db.get_or_404(CBTExam, exam_id)
    require_branch_access(e.branch_id)
    return e


def _nav_urls():
    return {'dashboard': url_for('cbt.dashboard'), 'add_exam': url_for('cbt.add_exam'),
            'bank': url_for('cbt.bank'), 'passwords': url_for('cbt.passwords'),
            'settings': url_for('cbt.settings'), 'lab_setup': url_for('cbt.lab_setup'),
            'syllabus': url_for('cbt.syllabus'), 'portal': url_for('cbt_portal.login')}

PORTAL_KEY = 'cbt_student_id'
MAX_VIOLATIONS = 3   # leave-page events allowed before the test auto-submits
# After the timer expires, how long a returning student's device still gets the
# chance to sync its locally-saved answers and submit them, before the server
# force-grades the attempt from what it already has (network-outage recovery).
OFFLINE_GRACE_SECONDS = 30 * 60


def _d(value, default=None):
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return default


# Raster images only — NO '.svg' (an SVG can carry <script> and, served from our
# own /static origin, would be stored XSS). The uploaded image is also re-encoded
# through Pillow below, so polyglots / spoofed content never reach disk.
_IMG_EXTS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}


def _qform():
    """The question form's text, options and answer — normalised (see
    :func:`_mtext`). When the options are empty and the question box holds a
    pasted "question + A. … B. … C. … D. …" block, it is split into its parts."""
    from utils.latex_wrap import normalize
    from utils.cbt_paste import split_pasted
    raw = (request.form.get('question_text') or '').strip()
    opts = {L: (request.form.get('option_' + L.lower()) or '').strip() for L in 'ABCD'}
    correct = (request.form.get('correct_option') or '').strip().upper()
    if not any(opts.values()):
        sp = split_pasted(raw)
        if sp:
            raw = sp['question']
            opts.update({L: sp['options'].get(L, '') for L in 'ABCD'})
            correct = correct if correct in ('A', 'B', 'C', 'D') else sp['answer']
    out = {'question_text': normalize(raw), 'correct_option': correct}
    for L in 'ABCD':
        out['option_' + L.lower()] = normalize(opts[L])
    return out


def _save_question_image(file):
    """Save an uploaded question figure under static/uploads/cbt; return its URL.

    The bytes are decoded and re-encoded via Pillow (with a decompression-bomb
    cap), so only a genuine raster image is ever written, and compressed to a
    ≤600 KB budget (JPEG for photos, PNG when the figure has transparency)."""
    if not file or not file.filename:
        return None
    from utils.uploads import ext_ok, open_image, encode_to_target
    if not ext_ok(file.filename, _IMG_EXTS):
        return None
    try:
        im = open_image(file)                     # raises on non-image / bomb / SVG
    except Exception:
        return None
    raw, mime = encode_to_target(im)              # ≤600 KB, keeps alpha as PNG
    ext = 'png' if mime == 'image/png' else 'jpg'
    name = secrets.token_hex(8) + '.' + ext
    folder = os.path.join(current_app.root_path, 'static', 'uploads', 'cbt')
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), 'wb') as fh:
        fh.write(raw)
    return url_for('static', filename='uploads/cbt/' + name)


def _active_term():
    return get_active_term()


def _student_placement(student_id, term):
    if not term:
        return None, None
    enr = (StudentEnrollment.query
           .join(ClassArmAssignment,
                 StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
           .filter(StudentEnrollment.student_id == student_id,
                   StudentEnrollment.is_active == True,
                   ClassArmAssignment.term_id == term.id).first())
    if not enr:
        return None, None
    asg = enr.class_arm_assignment
    return asg.class_id, asg.arm_id


# ============================================================================
# ADMIN — DASHBOARD + EXAM MANAGEMENT
# ============================================================================

@cbt_bp.route('/')
@login_required
def dashboard():
    terms = session_terms()
    active = _active_term()
    # Term-scoped (default active term); 'all' shows history across terms.
    raw = request.args.get('term_id')
    if raw == 'all':
        term_id = None
    else:
        term_id = request.args.get('term_id', type=int) or (active.id if active else None)
    # Online tests are a shared catalogue: every CBT-permissioned user sees the
    # same exams across all branches (access to manage them is gated by the CBT
    # module permission, not by branch).
    q = CBTExam.query
    if term_id:
        q = q.filter(CBTExam.term_id == term_id)
    exams = q.order_by(CBTExam.exam_date.desc(), CBTExam.id.desc()).all()
    total = len(exams)
    published = sum(1 for e in exams if e.is_published)
    today_count = sum(1 for e in exams if e.exam_date == timeutil.today() and e.is_published)
    exam_ids = [e.id for e in exams]
    attempts = (CBTAttempt.query.filter(CBTAttempt.status == 'Submitted',
                CBTAttempt.exam_id.in_(exam_ids)).count() if exam_ids else 0)
    # Per-exam activity in one grouped query: finished attempts (submitted or
    # auto-submitted), students writing right now, and the average score %.
    from sqlalchemy import func, case
    stats = {}
    if exam_ids:
        done = CBTAttempt.status != 'In progress'
        for eid, n_done, n_live, avg in (db.session.query(
                CBTAttempt.exam_id,
                func.sum(case((done, 1), else_=0)),
                func.sum(case((CBTAttempt.status == 'In progress', 1), else_=0)),
                func.avg(case((done & (CBTAttempt.total > 0), CBTAttempt.score * 100.0 / CBTAttempt.total), else_=None)))
                .filter(CBTAttempt.exam_id.in_(exam_ids)).group_by(CBTAttempt.exam_id).all()):
            stats[eid] = (int(n_done or 0), int(n_live or 0), round(float(avg), 1) if avg is not None else None)
    now = timeutil.now()

    def _state(e):
        if not e.is_published:
            return 'draft'
        st, _msg = e.access_state(now)
        return {'open': 'live', 'before': 'today', 'wrong_day': 'scheduled', 'closed': 'closed'}.get(st, st)

    def _t(hhmm):
        try:
            h, m = [int(x) for x in (hhmm or '').split(':')]
            return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"
        except (ValueError, AttributeError):
            return ''
    return _render({
        'page': 'dashboard', 'nav': _nav_urls(),
        'total': total, 'published': published, 'today_count': today_count, 'attempts': attempts,
        'term_id': term_id or '', 'show_all': (raw == 'all'),
        'terms': [{'id': t.id, 'full_name': t.full_name} for t in terms],
        'exams': [{'id': e.id, 'title': e.title,
                   'subject': e.subject.name if e.subject else '—',
                   'class_name': (e.school_class.name if e.school_class else '—') + (f' {e.arm.name}' if e.arm and not e.arm.is_default else ''),
                   'exam_date': e.exam_date.strftime('%d %b %Y') if e.exam_date else '',
                   'question_count': e.question_count, 'is_published': bool(e.is_published),
                   'iso_date': e.exam_date.isoformat() if e.exam_date else '',
                   'state': _state(e), 'opens': _t(e.start_time), 'closes': _t(e.end_time),
                   'duration': e.duration_minutes, 'strict': bool(e.strict_mode),
                   'has_password': bool(e.access_password),
                   'done': stats.get(e.id, (0, 0, None))[0], 'live': stats.get(e.id, (0, 0, None))[1],
                   'avg': stats.get(e.id, (0, 0, None))[2],
                   'monitor_url': url_for('cbt.monitor', exam_id=e.id),
                   'detail_url': url_for('cbt.exam_detail', exam_id=e.id),
                   'results_url': url_for('cbt.results', exam_id=e.id),
                   'delete_url': url_for('cbt.delete_exam', exam_id=e.id)} for e in exams],
        'self_url': url_for('cbt.dashboard'),
        'urls': {'add': url_for('cbt.add_exam'), 'export_all': url_for('cbt.results_export_all'),
                 'delete_many': url_for('cbt.delete_exams_bulk'),
                 'subject_topics': url_for('cbt.subject_topics')},
    })


@cbt_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        if not is_admin():
            return _err('Admins only.', url_for('cbt.settings'), status=403)
        SchoolSettings.set('cbt_supervisor_pin', (request.form.get('supervisor_pin') or '').strip(),
                           'string', 'CBT supervisor override PIN')
        return _ok('CBT settings saved.', url_for('cbt.settings'))
    return _render({
        'page': 'settings', 'nav': _nav_urls(), 'is_admin': is_admin(),
        'supervisor_pin': SchoolSettings.get('cbt_supervisor_pin', ''),
        'submit_url': url_for('cbt.settings'),
    })


@cbt_bp.route('/lab-setup')
@login_required
def lab_setup():
    """Invigilator guide: launch lab laptops in locked kiosk mode."""
    portal_url = url_for('cbt_portal.login', _external=True)
    return _render({'page': 'lab_setup', 'nav': _nav_urls(), 'portal_url': portal_url})


def _exam_choices():
    return {
        'subjects': Subject.query.filter_by(is_active=True).order_by(Subject.name).all(),
        'classes': SchoolClass.query.filter_by(is_active=True).order_by(SchoolClass.level).all(),
        'arms': ClassArm.query.filter_by(is_active=True, is_default=False).order_by(ClassArm.name).all(),
        'terms': session_terms(),
    }


def _exam_form_payload(e, submit_url, cancel_url):
    ch = _exam_choices()
    active = _active_term()
    ex = None
    if e:
        ex = {'id': e.id, 'title': e.title or '', 'subject_id': e.subject_id or '',
              'class_id': e.class_id or '', 'arm_id': e.arm_id or '', 'term_id': e.term_id or '',
              'exam_date': e.exam_date.isoformat() if e.exam_date else '',
              'start_time': e.start_time or '', 'end_time': e.end_time or '',
              'duration_minutes': e.duration_minutes or 30,
              'max_score': e.max_score if e.max_score else '',
              'access_password': e.access_password or '', 'instructions': e.instructions or '',
              'shuffle': bool(e.shuffle), 'strict_mode': bool(e.strict_mode),
              'violation_limit': e.violation_limit if e.violation_limit is not None else 3}
    return {
        'page': 'exam_form', 'nav': _nav_urls(), 'mode': 'edit' if e else 'add', 'exam': ex,
        'active_term_id': active.id if active else '',
        'subjects': [{'id': s.id, 'name': s.name} for s in ch['subjects']],
        'classes': [{'id': c.id, 'name': c.name} for c in ch['classes']],
        'arms': [{'id': a.id, 'name': a.name} for a in ch['arms']],
        'terms': [{'id': t.id, 'full_name': t.full_name} for t in ch['terms']],
        'submit_url': submit_url, 'cancel_url': cancel_url,
    }


def _read_exam(e):
    e.title = (request.form.get('title') or '').strip()
    e.subject_id = request.form.get('subject_id', type=int) or None
    e.class_id = request.form.get('class_id', type=int) or None
    e.arm_id = request.form.get('arm_id', type=int) or None
    e.term_id = request.form.get('term_id', type=int) or None
    e.exam_date = _d(request.form.get('exam_date')) or timeutil.today()
    e.start_time = (request.form.get('start_time') or '').strip() or None
    e.end_time = (request.form.get('end_time') or '').strip() or None
    e.duration_minutes = request.form.get('duration_minutes', type=int) or 30
    e.max_score = request.form.get('max_score', type=float)
    e.access_password = (request.form.get('access_password') or '').strip()
    e.instructions = (request.form.get('instructions') or '').strip() or None
    e.shuffle = bool(request.form.get('shuffle'))
    e.strict_mode = bool(request.form.get('strict_mode'))
    vl = request.form.get('violation_limit', type=int)
    e.violation_limit = vl if vl is not None and vl >= 0 else 3


@cbt_bp.route('/exams/add', methods=['GET', 'POST'])
@login_required
def add_exam():
    if request.method == 'POST':
        if not (request.form.get('title') and request.form.get('access_password')):
            return _err('Title and an access password are required.', url_for('cbt.add_exam'))
        from flask import session as _s
        e = CBTExam(created_by=_s.get('username') or 'Admin')
        _read_exam(e)
        from utils.branch_scope import branch_for_new
        e.branch_id = branch_for_new()
        db.session.add(e)
        db.session.commit()
        from utils.audit import log_action
        log_action('cbt.exam_create', target=e)
        _notify_exam_scheduled(e, verb='scheduled')
        return _ok('Exam created — now add questions.', url_for('cbt.exam_detail', exam_id=e.id))
    return _render(_exam_form_payload(None, url_for('cbt.add_exam'), url_for('cbt.dashboard')))


@cbt_bp.route('/exams/<int:exam_id>')
@login_required
def exam_detail(exam_id):
    e = _exam_403(exam_id)
    questions = e.questions.order_by(CBTQuestion.order, CBTQuestion.id).all()
    from utils.cbt_symbols import editor_config
    return render_template('cbt/exam_detail.html', e=e, questions=questions,
                           math_editor=editor_config(e.subject.name if e.subject else ''),
                           topic_tree=_subject_topic_tree(e.subject_id),
                           syllabus_url=url_for('cbt.syllabus', subject_id=e.subject_id or ''))


@cbt_bp.route('/exams/<int:exam_id>/paper')
@login_required
def exam_paper(exam_id):
    """The exam as a typeset A4 question paper — PDF, or one PNG per page
    (``page``). ``version``: paper | marked | key_end | key; ``cols`` 1|2;
    ``size`` s|m|l; ``name_box`` / ``instructions`` 1|0. ``preview=1`` returns
    a smaller inline page image for the download dialog."""
    from io import BytesIO
    from utils import cbt_paper
    from utils.school import school_profile, document_branding
    from utils.web_exports import pdf_response
    e = _exam_403(exam_id)
    questions = e.questions.order_by(CBTQuestion.order, CBTQuestion.id).all()
    a = request.args
    opts = {'version': a.get('version', 'paper'), 'cols': a.get('cols', '1'), 'size': a.get('size', 'm'),
            'name_box': a.get('name_box', '1') != '0', 'instructions': a.get('instructions', '1') != '0',
            'root': current_app.root_path}
    spec = cbt_paper.build_spec(e, questions, opts, school=school_profile(), branding=document_branding())
    stem = secure_filename('%s %s' % (e.title or 'exam', {
        'marked': 'teacher copy', 'key': 'answer key', 'key_end': 'with key'}.get(spec['version'], ''))).strip('_') or 'exam'
    from utils.audit import log_action
    if a.get('preview') != '1':
        log_action('cbt.paper_download', detail=f'exam={e.id} version={spec["version"]} format={a.get("format", "pdf")}',
                   target=e)
    if a.get('format') == 'image':
        preview = a.get('preview') == '1'
        page = max(1, a.get('page', type=int) or 1)
        pages, total = cbt_paper.render_images(spec, zoom=1.25 if preview else 2.5, only_page=page)
        suffix = '' if total == 1 else '_p%d' % min(page, total)
        return Response(pages[0], mimetype='image/png', headers={
            'Content-Disposition': '%s; filename="%s%s.png"' % ('inline' if preview else 'attachment', stem, suffix),
            'X-Total-Pages': str(total), 'Access-Control-Expose-Headers': 'X-Total-Pages',
            'Cache-Control': 'no-store'})
    return pdf_response(BytesIO(cbt_paper.render_pdf(spec)), stem + '.pdf', inline=False)


@cbt_bp.route('/exams/<int:exam_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_exam(exam_id):
    e = _exam_403(exam_id)
    if request.method == 'POST':
        _read_exam(e)
        db.session.commit()
        return _ok('Exam updated.', url_for('cbt.exam_detail', exam_id=e.id))
    return _render(_exam_form_payload(e, url_for('cbt.edit_exam', exam_id=e.id),
                                      url_for('cbt.exam_detail', exam_id=e.id)))


@cbt_bp.route('/exams/<int:exam_id>/publish', methods=['POST'])
@login_required
def toggle_publish(exam_id):
    e = _exam_403(exam_id)
    if not e.is_published and e.question_count == 0:
        flash('Add at least one question before publishing.', 'error')
        return redirect(url_for('cbt.exam_detail', exam_id=e.id))
    e.is_published = not e.is_published
    db.session.commit()
    from utils.audit import log_action
    log_action('cbt.exam_publish' if e.is_published else 'cbt.exam_unpublish', target=e)
    if e.is_published:
        _notify_exam_scheduled(e, verb='published')
    flash('Exam published.' if e.is_published else 'Exam unpublished.', 'success')
    return redirect(url_for('cbt.exam_detail', exam_id=e.id))


@cbt_bp.route('/exams/<int:exam_id>/delete', methods=['POST'])
@login_required
def delete_exam(exam_id):
    e = _exam_403(exam_id)
    from utils.audit import log_action
    title = e.title
    log_action('cbt.exam_delete', detail=getattr(e, 'title', None), target=e)
    db.session.delete(e)
    db.session.commit()
    return _ok(f'Deleted “{title}”.', url_for('cbt.dashboard'), deleted=1)


def _picked_ids():
    """The ticked ids from a select-and-delete form (``ids`` repeated, or one
    comma-separated value from the React app)."""
    out = []
    for raw in request.form.getlist('ids'):
        for part in str(raw).split(','):
            part = part.strip()
            if part.isdigit():
                out.append(int(part))
    return list(dict.fromkeys(out))


@cbt_bp.route('/exams/delete', methods=['POST'])
@login_required
def delete_exams_bulk():
    """Delete several exams at once (with their questions and every student
    attempt), from the overview's select mode."""
    ids = _picked_ids()
    if not ids:
        return _err('Tick at least one exam to delete.', url_for('cbt.dashboard'))
    from utils.audit import log_action
    titles = []
    for eid in ids:
        e = _exam_403(eid)
        titles.append(e.title)
        log_action('cbt.exam_delete', detail=e.title, target=e)
        db.session.delete(e)
    db.session.commit()
    n = len(titles)
    return _ok(f'Deleted {n} exam{"" if n == 1 else "s"}.', url_for('cbt.dashboard'), deleted=n)


@cbt_bp.route('/exams/<int:exam_id>/questions/delete', methods=['POST'])
@login_required
def delete_questions_bulk(exam_id):
    """Delete the ticked questions of one exam."""
    e = _exam_403(exam_id)
    ids = _picked_ids()
    rows = e.questions.filter(CBTQuestion.id.in_(ids)).all() if ids else []
    back = url_for('cbt.exam_detail', exam_id=e.id)
    if not rows:
        flash('Tick at least one question to delete.', 'error')
        return redirect(back)
    from utils.audit import log_action
    log_action('cbt.question_delete', detail=f'exam={e.id} questions={len(rows)}',
               target_type='cbtexam', target_id=e.id)
    for q in rows:
        db.session.delete(q)
    db.session.commit()
    flash(f'Deleted {len(rows)} question{"" if len(rows) == 1 else "s"}.', 'success')
    return redirect(back)


@cbt_bp.route('/exams/<int:exam_id>/questions/add', methods=['POST'])
@login_required
def add_question(exam_id):
    e = _exam_403(exam_id)
    qf = _qform()
    text, correct = qf['question_text'], qf['correct_option']
    if not text or correct not in ('A', 'B', 'C', 'D'):
        flash('Question text and a correct option (A–D) are required.', 'error')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))
    nextord = (db.session.query(func.coalesce(func.max(CBTQuestion.order), 0))
               .filter(CBTQuestion.exam_id == exam_id).scalar()) + 1
    image_url = _save_question_image(request.files.get('image'))
    db.session.add(CBTQuestion(
        exam_id=exam_id, question_text=text, image_url=image_url,
        topic=(request.form.get('topic') or '').strip() or None,
        subtopic=(request.form.get('subtopic') or '').strip() or None,
        option_a=qf['option_a'],
        option_b=qf['option_b'],
        option_c=qf['option_c'],
        option_d=qf['option_d'],
        correct_option=correct, marks=request.form.get('marks', type=float) or 1,
        order=nextord))
    db.session.commit()
    flash('Question added.', 'success')
    return redirect(url_for('cbt.exam_detail', exam_id=exam_id))


@cbt_bp.route('/exams/<int:exam_id>/import-file', methods=['POST'])
@login_required
def import_questions_file(exam_id):
    """Bulk-add questions to an exam from an uploaded Excel/CSV file."""
    from utils import cbt_import
    e = _exam_403(exam_id)
    f = request.files.get('file')
    if not f or not f.filename:
        flash('Choose an Excel or CSV file.', 'error')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))
    try:
        parsed = cbt_import.parse_file(f.read(), f.filename)
    except Exception as ex:
        flash(f'Could not read the file: {ex}', 'error')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))
    if not parsed:
        flash('No valid questions found. Check the columns (Question, A, B, C, D, Correct, Marks).', 'warning')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))
    nextord = (db.session.query(func.coalesce(func.max(CBTQuestion.order), 0))
               .filter(CBTQuestion.exam_id == exam_id).scalar())
    for q in parsed:
        nextord += 1
        db.session.add(CBTQuestion(exam_id=exam_id, order=nextord, topic=q.get('topic'), **{k: q[k] for k in
            ('question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option', 'marks')}))
    db.session.commit()
    flash(f'Imported {len(parsed)} question(s) into the exam.', 'success')
    return redirect(url_for('cbt.exam_detail', exam_id=exam_id))


@cbt_bp.route('/exams/<int:exam_id>/import-bank', methods=['GET', 'POST'])
@login_required
def import_from_bank(exam_id):
    """Pick questions from the bank to copy into an exam."""
    e = _exam_403(exam_id)
    if request.method == 'POST':
        ids = request.form.getlist('bank_id', type=int)
        nextord = (db.session.query(func.coalesce(func.max(CBTQuestion.order), 0))
                   .filter(CBTQuestion.exam_id == exam_id).scalar())
        n = 0
        for bq in QuestionBank.query.filter(QuestionBank.id.in_(ids or [-1])).all():
            nextord += 1
            db.session.add(CBTQuestion(exam_id=exam_id, order=nextord,
                question_text=bq.question_text, image_url=bq.image_url, topic=bq.topic,
                option_a=bq.option_a, option_b=bq.option_b,
                option_c=bq.option_c, option_d=bq.option_d,
                correct_option=bq.correct_option, marks=bq.marks))
            n += 1
        db.session.commit()
        flash(f'Added {n} question(s) from the bank.', 'success')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))
    subject_id = request.args.get('subject_id', type=int) or e.subject_id
    q = QuestionBank.query.filter_by(is_active=True)
    if subject_id:
        q = q.filter_by(subject_id=subject_id)
    topic = (request.args.get('topic') or '').strip()
    if topic:
        q = q.filter(QuestionBank.topic.ilike(like_term(topic), escape='\\'))
    questions = q.order_by(QuestionBank.topic, QuestionBank.id.desc()).all()
    subjects = Subject.query.filter_by(is_active=True).order_by(Subject.name).all()
    return render_template('cbt/import_bank.html', e=e, questions=questions,
                           subjects=subjects, subject_id=subject_id, topic=topic)


@cbt_bp.route('/exams/<int:exam_id>/fill-from-jamb', methods=['GET', 'POST'])
@login_required
def fill_from_jamb_bank(exam_id):
    """Fill a CBT exam with questions drawn from the central Mock JAMB question
    bank for the exam's subject — the teacher picks topics and a count, and the
    system copies a random sample (de-duplicated against the exam) as CBT
    questions. Great for a quick class test off the banked past questions."""
    import random as _random
    from models import MockJAMBQuestion
    e = _exam_403(exam_id)
    if not e.subject_id:
        flash('Set the exam\'s subject first, then fill from the bank.', 'error')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))

    base = (MockJAMBQuestion.query
            .filter(MockJAMBQuestion.mock_exam_id.is_(None),
                    MockJAMBQuestion.subject_id == e.subject_id,
                    MockJAMBQuestion.passage_id.is_(None)))   # standalone only

    if request.method == 'POST':
        topics = [t for t in request.form.getlist('topics') if t.strip()]
        count = max(1, min(request.form.get('count', type=int) or 20, 200))
        marks = request.form.get('marks', type=float) or 1
        q = base
        if topics:
            q = q.filter(MockJAMBQuestion.topic.in_(topics))
        pool = q.all()
        # de-dup against what the exam already has (by normalised text)
        import re as _re
        def _norm(t):
            return _re.sub(r'\s+', ' ', (t or '').lower()).strip()
        have = {_norm(x.question_text) for x in e.questions}
        pool = [bq for bq in pool if _norm(bq.question_text) not in have]
        _random.shuffle(pool)
        chosen = pool[:count]
        nextord = (db.session.query(func.coalesce(func.max(CBTQuestion.order), 0))
                   .filter(CBTQuestion.exam_id == exam_id).scalar())
        for bq in chosen:
            nextord += 1
            db.session.add(CBTQuestion(
                exam_id=exam_id, order=nextord, question_text=bq.question_text,
                image_url=bq.image_url, topic=bq.topic, subtopic=bq.subtopic,
                option_a=bq.option_a, option_b=bq.option_b, option_c=bq.option_c,
                option_d=bq.option_d, correct_option=bq.correct_option, marks=marks))
        db.session.commit()
        if chosen:
            flash(f'Added {len(chosen)} question(s) from the bank'
                  + (f' ({len(pool) - len(chosen)} more available)' if len(pool) > len(chosen) else '') + '.',
                  'success')
        else:
            flash('No new bank questions matched — the bank may be empty for this '
                  'subject/topics, or you already have them all.', 'warning')
        return redirect(url_for('cbt.exam_detail', exam_id=exam_id))

    # GET: per-topic availability for the picker
    from sqlalchemy import func as _f
    rows = (base.with_entities(MockJAMBQuestion.topic, _f.count(MockJAMBQuestion.id))
            .group_by(MockJAMBQuestion.topic).all())
    topics = sorted(({'topic': t or '(untagged)', 'value': t or '', 'count': n}
                     for t, n in rows), key=lambda x: (-x['count'], x['topic']))
    total = sum(t['count'] for t in topics)
    return render_template('cbt/fill_from_jamb.html', e=e, topics=topics, total=total)


def _regrade_exam(exam):
    """Re-mark every finished attempt of ``exam`` from its saved answers, after
    a question's answer or marks changed. Status and submission time stay as
    they were; only correctness and the scores move. Returns how many scripts
    were re-marked."""
    qs = exam.questions.all()
    key = {q.id: q.correct_option for q in qs}
    marks = {q.id: (q.marks or 0) for q in qs}
    n = 0
    for att in exam.attempts.filter(CBTAttempt.status != 'In progress').all():
        raw = 0.0
        for a in att.answers:
            ok = a.question_id in key and a.selected_option == key[a.question_id]
            a.is_correct = ok
            if ok:
                raw += marks[a.question_id]
        att.raw_score = raw
        att.raw_total = exam.raw_total
        att.total = exam.total_marks
        att.score = exam.scale(raw)
        n += 1
    return n


@cbt_bp.route('/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_question(question_id):
    """Change a question's wording, options, correct answer, marks, topic or
    figure. Changing the answer or marks re-marks scripts already submitted."""
    q = db.get_or_404(CBTQuestion, question_id)
    e = _exam_403(q.exam_id)
    back = url_for('cbt.exam_detail', exam_id=e.id) + f'#q{q.id}'
    sat = e.attempts.filter(CBTAttempt.status != 'In progress').count()
    if request.method == 'POST':
        qf = _qform()
        text, correct = qf['question_text'], qf['correct_option']
        if not text or correct not in ('A', 'B', 'C', 'D'):
            flash('Question text and a correct option (A–D) are required.', 'error')
            return redirect(url_for('cbt.edit_question', question_id=q.id))
        old = (q.correct_option, float(q.marks or 0))
        q.question_text = text
        for L in 'abcd':
            setattr(q, 'option_' + L, qf['option_' + L])
        q.correct_option = correct
        q.marks = request.form.get('marks', type=float) or 1
        q.topic = (request.form.get('topic') or '').strip() or None
        q.subtopic = (request.form.get('subtopic') or '').strip() or None
        new_img = _save_question_image(request.files.get('image'))
        if new_img:
            q.image_url = new_img
        elif request.form.get('remove_image'):
            q.image_url = None
        db.session.flush()
        remarked = _regrade_exam(e) if old != (q.correct_option, float(q.marks or 0)) else 0
        db.session.commit()
        from utils.audit import log_action
        log_action('cbt.question_edit', detail=f'exam={e.id} question={q.id} remarked={remarked}',
                   target_type='cbtquestion', target_id=q.id)
        msg = 'Question saved.'
        if remarked:
            msg += f' {remarked} submitted script{"" if remarked == 1 else "s"} re-marked.'
        flash(msg, 'success')
        return redirect(back)
    qs = e.questions.order_by(CBTQuestion.order, CBTQuestion.id).with_entities(CBTQuestion.id).all()
    ids = [r[0] for r in qs]
    pos = ids.index(q.id) if q.id in ids else 0
    from utils.cbt_symbols import editor_config
    return render_template('cbt/question_edit.html', e=e, q=q, number=pos + 1, total=len(ids),
                           prev_id=ids[pos - 1] if pos > 0 else None,
                           next_id=ids[pos + 1] if pos + 1 < len(ids) else None,
                           sat=sat, back=back,
                           math_editor=editor_config(e.subject.name if e.subject else ''),
                           topic_tree=_subject_topic_tree(e.subject_id))


@cbt_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@login_required
def delete_question(question_id):
    q = db.get_or_404(CBTQuestion, question_id)
    exam_id = q.exam_id
    from utils.audit import log_action
    log_action('cbt.question_delete', detail=f'exam={exam_id} question={question_id}',
               target_type='cbtquestion', target_id=question_id)
    db.session.delete(q)
    db.session.commit()
    flash('Question removed.', 'success')
    return redirect(url_for('cbt.exam_detail', exam_id=exam_id))


# ============================================================================
# QUESTION BANK
# ============================================================================

@cbt_bp.route('/bank')
@login_required
def bank():
    from sqlalchemy import func
    subject_id = request.args.get('subject_id', type=int)
    topic = (request.args.get('topic') or '').strip()
    search = (request.args.get('q') or '').strip()
    difficulty = (request.args.get('difficulty') or '').strip().title()
    if difficulty not in ('Easy', 'Medium', 'Hard'):
        difficulty = ''
    page = max(1, request.args.get('page', 1, type=int) or 1)
    active = QuestionBank.query.filter_by(is_active=True)
    q = active
    if subject_id:
        q = q.filter_by(subject_id=subject_id)
    if topic:
        q = q.filter(QuestionBank.topic.ilike(like_term(topic), escape='\\'))
    if search:
        q = q.filter(QuestionBank.question_text.ilike(like_term(search), escape='\\'))
    if difficulty:
        q = q.filter(QuestionBank.difficulty == difficulty)
    pagination = q.order_by(QuestionBank.id.desc()).paginate(page=page, per_page=25, error_out=False)
    subjects = Subject.query.filter_by(is_active=True).order_by(Subject.name).all()
    total = active.count()
    # per-subject counts for the subject chips (only subjects that have questions)
    subject_counts = dict(db.session.query(QuestionBank.subject_id, func.count(QuestionBank.id))
                          .filter(QuestionBank.is_active.is_(True))
                          .group_by(QuestionBank.subject_id).all())
    # the selected subject's topics, for the topic filter
    tq = db.session.query(QuestionBank.topic, func.count(QuestionBank.id)).filter(
        QuestionBank.is_active.is_(True), QuestionBank.topic.isnot(None), QuestionBank.topic != '')
    if subject_id:
        tq = tq.filter(QuestionBank.subject_id == subject_id)
    topics = sorted(tq.group_by(QuestionBank.topic).all(), key=lambda r: r[0].lower())
    from utils.cbt_symbols import editor_config, kind_for_subject
    sel = next((s for s in subjects if s.id == subject_id), None)
    return render_template('cbt/bank.html', questions=pagination.items, pagination=pagination,
        subjects=subjects, subject_id=subject_id, subject=sel, topic=topic, search=search,
        difficulty=difficulty, total=total, subject_counts=subject_counts, topics=topics,
        math_editor=editor_config(sel.name if sel else ''),
        subject_kinds={s.id: kind_for_subject(s.name) for s in subjects})


@cbt_bp.route('/bank/add', methods=['POST'])
@login_required
def bank_add():
    qf = _qform()
    text, correct = qf['question_text'], qf['correct_option']
    if not text or correct not in ('A', 'B', 'C', 'D'):
        flash('Question text and a correct option (A–D) are required.', 'error')
        return redirect(url_for('cbt.bank'))
    from flask import session as _s
    db.session.add(QuestionBank(
        question_text=text, correct_option=correct,
        image_url=_save_question_image(request.files.get('image')),
        subject_id=request.form.get('subject_id', type=int) or None,
        topic=(request.form.get('topic') or '').strip() or None,
        difficulty=request.form.get('difficulty') or 'Medium',
        option_a=qf['option_a'],
        option_b=qf['option_b'],
        option_c=qf['option_c'],
        option_d=qf['option_d'],
        marks=request.form.get('marks', type=float) or 1,
        created_by=_s.get('username') or 'Admin'))
    db.session.commit()
    flash('Question added to the bank.', 'success')
    return redirect(url_for('cbt.bank', subject_id=request.form.get('subject_id') or ''))


@cbt_bp.route('/bank/<int:bank_id>/delete', methods=['POST'])
@login_required
def bank_delete(bank_id):
    bq = db.get_or_404(QuestionBank, bank_id)
    bq.is_active = False
    db.session.commit()
    flash('Question removed from the bank.', 'success')
    return safe_redirect(url_for('cbt.bank'))


@cbt_bp.route('/bank/delete', methods=['POST'])
@login_required
def bank_delete_bulk():
    """Remove the ticked questions from the bank."""
    ids = _picked_ids()
    n = (QuestionBank.query.filter(QuestionBank.id.in_(ids), QuestionBank.is_active.is_(True))
         .update({QuestionBank.is_active: False}, synchronize_session=False)) if ids else 0
    db.session.commit()
    if n:
        flash(f'Removed {n} question{"" if n == 1 else "s"} from the bank.', 'success')
    else:
        flash('Tick at least one question to remove.', 'error')
    return safe_redirect(url_for('cbt.bank'))


@cbt_bp.route('/bank/import', methods=['GET', 'POST'])
@login_required
def bank_import():
    subjects = Subject.query.filter_by(is_active=True).order_by(Subject.name).all()
    if request.method == 'POST':
        from utils import cbt_import
        from flask import session as _s
        f = request.files.get('file')
        subject_id = request.form.get('subject_id', type=int) or None
        if not f or not f.filename:
            flash('Choose an Excel or CSV file.', 'error')
            return redirect(url_for('cbt.bank_import'))
        try:
            parsed = cbt_import.parse_file(f.read(), f.filename)
        except Exception as ex:
            flash(f'Could not read the file: {ex}', 'error')
            return redirect(url_for('cbt.bank_import'))
        if not parsed:
            flash('No valid questions found. Check the column headers.', 'warning')
            return redirect(url_for('cbt.bank_import'))
        for q in parsed:
            db.session.add(QuestionBank(subject_id=subject_id, created_by=_s.get('username') or 'Admin',
                question_text=q['question_text'], option_a=q['option_a'], option_b=q['option_b'],
                option_c=q['option_c'], option_d=q['option_d'], correct_option=q['correct_option'],
                marks=q['marks'], topic=q.get('topic'), difficulty=q.get('difficulty') or 'Medium'))
        db.session.commit()
        flash(f'Imported {len(parsed)} question(s) into the bank.', 'success')
        return redirect(url_for('cbt.bank', subject_id=subject_id or ''))
    return render_template('cbt/bank_import.html', subjects=subjects)


# Sample rows for the import template, per subject palette — they double as a
# how-to for writing formulas in a spreadsheet: LaTeX inside \( … \).
_TEMPLATE_SAMPLES = {
    'maths': [
        ['Simplify \\(\\frac{3}{4} \\div \\frac{9}{16}\\)', '\\(\\frac{4}{3}\\)', '\\(\\frac{3}{4}\\)',
         '\\(\\frac{27}{64}\\)', '\\(\\frac{16}{9}\\)', 'A', 1, 'Fractions', 'Easy'],
        ['Solve \\(x^{2} - 5x + 6 = 0\\)', '2 or 3', '−2 or −3', '1 or 6', '−1 or 6', 'A', 1, 'Quadratic equations', 'Medium'],
    ],
    'further_maths': [
        ['Find \\(\\frac{dy}{dx}\\) if \\(y = 3x^{2} + 2x\\)', '\\(6x + 2\\)', '\\(3x + 2\\)',
         '\\(6x\\)', '\\(x^{3} + x^{2}\\)', 'A', 1, 'Differentiation', 'Easy'],
        ['Evaluate \\(\\begin{vmatrix} 2 & 1 \\\\ 3 & 4 \\end{vmatrix}\\)', '5', '11', '8', '−5', 'A', 1, 'Matrices', 'Easy'],
    ],
    'physics': [
        ['A car accelerates from rest at \\(2\\,\\mathrm{m\\,s^{-2}}\\) for 5 s. Its final velocity is',
         '\\(10\\,\\mathrm{m\\,s^{-1}}\\)', '\\(2.5\\,\\mathrm{m\\,s^{-1}}\\)', '\\(7\\,\\mathrm{m\\,s^{-1}}\\)',
         '\\(25\\,\\mathrm{m\\,s^{-1}}\\)', 'A', 1, 'Motion', 'Easy'],
        ['Three 6 Ω resistors in parallel have an effective resistance of', '2 Ω', '18 Ω', '6 Ω', '3 Ω', 'A', 1, 'Electricity', 'Easy'],
    ],
    'chemistry': [
        ['Balance: \\(\\mathrm{H_{2}(g)} + \\mathrm{O_{2}(g)} \\rightarrow \\mathrm{H_{2}O(l)}\\). The coefficient of water is',
         '2', '1', '3', '4', 'A', 1, 'Chemical equations', 'Easy'],
        ['Which ion is present in all acids?', '\\(\\mathrm{H^{+}}\\)', '\\(\\mathrm{OH^{-}}\\)',
         '\\(\\mathrm{SO_{4}^{2-}}\\)', '\\(\\mathrm{Na^{+}}\\)', 'A', 1, 'Acids and bases', 'Easy'],
    ],
    'general': [
        ['What is 5 + 7?', '10', '12', '13', '11', 'B', 1, 'Arithmetic', 'Easy'],
        ['Water is made of hydrogen and ___?', 'Oxygen', 'Nitrogen', 'Carbon', 'Helium', 'A', 1, 'Science', 'Easy'],
    ],
}


def _question_template(kind='general'):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook()
    ws = wb.active
    ws.title = 'Questions'
    headers = ['Question', 'A', 'B', 'C', 'D', 'Correct', 'Marks', 'Topic', 'Difficulty']
    fill = PatternFill(start_color='0d6a4e', end_color='0d6a4e', fill_type='solid')
    for col, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.fill = fill
        c.font = Font(bold=True, color='FFFFFF')
    for row in _TEMPLATE_SAMPLES.get(kind) or _TEMPLATE_SAMPLES['general']:
        ws.append(row)
    for col, w in zip('ABCDEFGHI', (60, 22, 22, 22, 22, 9, 8, 22, 11)):
        ws.column_dimensions[col].width = w
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    if kind != 'general':
        notes = wb.create_sheet('How to write formulas')
        notes.append(['Write any formula, symbol or unit as LaTeX between \\( and \\) — it renders for students.'])
        notes.append(['Fraction', '\\(\\frac{a}{b}\\)'])
        notes.append(['Power / subscript', '\\(x^{2}\\)   \\(x_{1}\\)'])
        notes.append(['Square root', '\\(\\sqrt{x}\\)'])
        notes.append(['Units', '\\(\\mathrm{m\\,s^{-2}}\\)'])
        notes.append(['Chemical formula / ion', '\\(\\mathrm{H_{2}SO_{4}}\\)   \\(\\mathrm{SO_{4}^{2-}}\\)'])
        notes.append(['Reversible reaction', '\\(\\rightleftharpoons\\)'])
        notes.append(['Tip', 'The symbol buttons on the Add Question form produce exactly this text — copy it from there.'])
        notes.column_dimensions['A'].width = 28
        notes.column_dimensions['B'].width = 60
    return wb


@cbt_bp.route('/bank/template')
@login_required
def bank_template():
    return xlsx_response(_question_template(), 'cbt_question_template.xlsx')


@cbt_bp.route('/exams/<int:exam_id>/import-template')
@login_required
def exam_import_template(exam_id):
    """The Excel import template for this exam, with sample rows in the exam's
    subject (formulas written the way the importer and the student screen read them)."""
    from utils.cbt_symbols import kind_for_subject
    e = _exam_403(exam_id)
    kind = kind_for_subject(e.subject.name if e.subject else '')
    return xlsx_response(_question_template(kind), 'cbt_question_template.xlsx')


@cbt_bp.route('/exams/<int:exam_id>/results')
@login_required
def results(exam_id):
    e = _exam_403(exam_id)
    attempts = (e.attempts.join(Student).order_by(Student.surname, Student.first_name).all())
    submitted = [a for a in attempts if a.status == 'Submitted']
    avg = round(sum(a.score for a in submitted) / len(submitted), 1) if submitted else 0

    # Per-question analytics: % of submitted attempts that got each question right.
    questions = e.questions.order_by(CBTQuestion.order, CBTQuestion.id).all()
    sub_ids = [a.id for a in submitted]
    analysis = []
    for q in questions:
        correct = 0
        if sub_ids:
            correct = CBTAnswer.query.filter(
                CBTAnswer.question_id == q.id,
                CBTAnswer.attempt_id.in_(sub_ids),
                CBTAnswer.is_correct == True).count()
        pct = round(correct / len(submitted) * 100, 1) if submitted else 0
        analysis.append({'q': q, 'correct': correct, 'pct': pct})
    return _render({
        'page': 'results', 'nav': _nav_urls(),
        'exam': {'id': e.id, 'title': e.title, 'total_marks': e.total_marks,
                 'question_count': e.question_count},
        'avg': avg, 'submitted_count': len(submitted),
        'attempts': [{'id': a.id, 'student': a.student.full_name if a.student else '—',
                      'student_id': a.student.student_id if a.student else '',
                      'raw_score': a.raw_score, 'raw_total': a.raw_total,
                      'score': a.score, 'total': a.total, 'percentage': a.percentage,
                      'violations': a.violations, 'status': a.status,
                      'review_url': url_for('cbt.attempt_review', attempt_id=a.id)} for a in attempts],
        'analysis': [{'text': it['q'].question_text, 'correct': it['correct'], 'pct': it['pct']}
                     for it in analysis],
        'urls': {'export': url_for('cbt.results_export', exam_id=e.id),
                 'detail': url_for('cbt.exam_detail', exam_id=e.id),
                 'item_analysis': url_for('cbt.item_analysis', exam_id=e.id)},
    })


@cbt_bp.route('/exams/<int:exam_id>/item-analysis')
@login_required
def item_analysis(exam_id):
    """Psychometric item analysis for a CBT exam — difficulty, discrimination,
    point-biserial, distractor analysis and KR-20 reliability."""
    e = _exam_403(exam_id)
    # Prefer the analytics snapshot refreshed asynchronously by the background
    # worker after each submission; only compute inline when the cache is cold
    # (e.g. no worker configured) so the heavy psychometrics never block a sitting.
    from utils import cache
    _iak = f'cbt:{_tns()}:ia:{e.id}'
    data = cache.get_json(_iak)
    if data is None:
        from utils.psychometrics import item_analysis as _analyse
        data = _analyse(e.id)
        cache.set_json(_iak, data, ttl=6 * 3600)
    # The cached text is cut short for the table; the app draws each question
    # (maths included) in full, so give it the whole question and options.
    items = (data or {}).get('items') or []
    if items:
        qmap = {q.id: q for q in CBTQuestion.query.filter(
            CBTQuestion.id.in_([it.get('question_id') for it in items])).all()}
        for it in items:
            q = qmap.get(it.get('question_id'))
            if q:
                it['full_text'] = q.question_text or ''
                it['image_url'] = q.image_url or ''
                it['option_texts'] = {L: getattr(q, 'option_' + L.lower()) or '' for L in 'ABCD'}
    return _render({
        'page': 'item_analysis', 'nav': _nav_urls(),
        'exam': {'id': e.id, 'title': e.title},
        'analysis': data,
        'urls': {'results': url_for('cbt.results', exam_id=e.id),
                 'detail': url_for('cbt.exam_detail', exam_id=e.id),
                 'export_pdf': url_for('cbt.item_analysis_export', exam_id=e.id, format='pdf'),
                 'export_excel': url_for('cbt.item_analysis_export', exam_id=e.id, format='excel')},
    })


@cbt_bp.route('/exams/<int:exam_id>/item-analysis/export')
@login_required
def item_analysis_export(exam_id):
    """Item-analysis export. ``format`` = pdf (default) | excel."""
    e = _exam_403(exam_id)
    from utils.psychometrics import item_analysis as _analyse
    from utils.psychometrics_report import item_analysis_pdf, item_analysis_xlsx
    from utils.web_exports import pdf_response, xlsx_response
    data = _analyse(e.id)
    if not data or data.get('meta', {}).get('insufficient'):
        flash('Not enough submitted attempts for an item analysis yet.', 'warning')
        return redirect(url_for('cbt.item_analysis', exam_id=e.id))
    stem = ('item_analysis_' + (e.title or 'exam')).replace(' ', '_')
    fmt = (request.args.get('format') or 'pdf').lower()
    if fmt in ('excel', 'xlsx'):
        return xlsx_response(item_analysis_xlsx(data), f'{stem}.xlsx')
    return pdf_response(item_analysis_pdf(data), f'{stem}.pdf', inline=False)


# =============================================================================
# SYLLABUS TOPICS & SUB-TOPICS (WAEC / JAMB) — the curriculum vocabulary that
# powers the topic drop-downs when authoring questions and the mastery analytics.
# =============================================================================

def _subject_topic_tree(subject_id):
    """[{id, title, exam_body, subtopics: [{id, title}]}] of active topics for a
    subject, ordered — the shape the authoring drop-downs and the API consume."""
    from models import SyllabusTopic
    if not subject_id:
        return []
    rows = (SyllabusTopic.query.filter_by(subject_id=subject_id, is_active=True)
            .order_by(SyllabusTopic.order, SyllabusTopic.title).all())
    tops = [t for t in rows if t.parent_id is None]
    kids = {}
    for t in rows:
        if t.parent_id is not None:
            kids.setdefault(t.parent_id, []).append(t)
    return [{'id': t.id, 'title': t.title, 'exam_body': t.exam_body,
             'subtopics': [{'id': c.id, 'title': c.title} for c in kids.get(t.id, [])]}
            for t in tops]


# Complete JAMB/WAEC syllabus for the core & main subjects — an admin can seed a
# subject's full curriculum with one click, then edit/extend. Keys are matched on
# a normalised subject name so 'Maths'/'Mathematics' both resolve. See
# ``utils.syllabus_data`` for the data itself.
from utils.syllabus_data import FULL_SYLLABUS as _STARTER_SYLLABUS


def _norm_subject_name(name):
    import re
    key = re.sub(r'[^a-z0-9]', '', (name or '').lower())
    aliases = {
        'maths': 'mathematics', 'math': 'mathematics', 'mathematic': 'mathematics',
        'english': 'english language', 'englishlanguage': 'english language',
        'useofenglish': 'english language', 'bio': 'biology', 'chem': 'chemistry',
        'phy': 'physics', 'physic': 'physics', 'econs': 'economics', 'econ': 'economics',
        'govt': 'government', 'gov': 'government', 'lit': 'literature in english',
        'literature': 'literature in english', 'literatureinenglish': 'literature in english',
        'crs': 'christian religious studies', 'crk': 'christian religious studies',
        'geo': 'geography', 'accounts': 'accounting', 'financialaccounting': 'accounting',
        'agric': 'agricultural science', 'agriculture': 'agricultural science',
        'civic': 'civic education', 'civics': 'civic education',
    }
    return aliases.get(key, ' '.join(re.findall(r'[a-z]+|[0-9]+', (name or '').lower())).strip())


@cbt_bp.route('/syllabus')
@login_required
def syllabus():
    """Curriculum manager: add/edit/remove a subject's WAEC/JAMB topics and
    sub-topics. These feed the topic drop-downs when authoring questions."""
    subjects = Subject.query.filter_by(is_active=True).order_by(Subject.name).all()
    subject_id = request.args.get('subject_id', type=int) or (subjects[0].id if subjects else None)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    tree = _subject_topic_tree(subject_id)
    can_seed = bool(subject and not tree
                    and _norm_subject_name(subject.name) in _STARTER_SYLLABUS)
    # How many subjects could be bulk-seeded (have a syllabus + no topics yet).
    from models import SyllabusTopic
    seed_all_count = 0
    for s in subjects:
        if (_norm_subject_name(s.name) in _STARTER_SYLLABUS
                and not SyllabusTopic.query.filter_by(subject_id=s.id, parent_id=None).first()):
            seed_all_count += 1
    return render_template('cbt/syllabus.html', subjects=subjects, subject=subject,
                           subject_id=subject_id, tree=tree, can_seed=can_seed,
                           seed_all_count=seed_all_count,
                           dashboard_url=url_for('cbt.dashboard'))


@cbt_bp.route('/syllabus/add', methods=['POST'])
@login_required
def syllabus_add():
    """Add a topic (parent_id blank) or a sub-topic (parent_id set)."""
    from models import SyllabusTopic
    subject_id = request.form.get('subject_id', type=int)
    title = (request.form.get('title') or '').strip()
    parent_id = request.form.get('parent_id', type=int)
    exam_body = (request.form.get('exam_body') or 'Both').strip()
    if exam_body not in ('WAEC', 'JAMB', 'Both'):
        exam_body = 'Both'
    if not subject_id or not title:
        flash('A subject and a title are required.', 'error')
        return redirect(url_for('cbt.syllabus', subject_id=subject_id or ''))
    parent = db.session.get(SyllabusTopic, parent_id) if parent_id else None
    if parent and parent.subject_id != subject_id:
        parent = None
    exists = SyllabusTopic.query.filter_by(
        subject_id=subject_id, parent_id=(parent.id if parent else None), title=title).first()
    if exists:
        flash('That topic already exists here.', 'warning')
        return redirect(url_for('cbt.syllabus', subject_id=subject_id))
    nextord = (db.session.query(func.coalesce(func.max(SyllabusTopic.order), 0))
               .filter(SyllabusTopic.subject_id == subject_id,
                       SyllabusTopic.parent_id == (parent.id if parent else None)).scalar()) + 1
    db.session.add(SyllabusTopic(
        subject_id=subject_id, parent_id=(parent.id if parent else None), title=title,
        exam_body=(parent.exam_body if parent else exam_body), order=nextord))
    db.session.commit()
    flash('Sub-topic added.' if parent else 'Topic added.', 'success')
    return redirect(url_for('cbt.syllabus', subject_id=subject_id))


@cbt_bp.route('/syllabus/<int:topic_id>/edit', methods=['POST'])
@login_required
def syllabus_edit(topic_id):
    from models import SyllabusTopic
    t = db.get_or_404(SyllabusTopic, topic_id)
    title = (request.form.get('title') or '').strip()
    if title:
        t.title = title
    eb = (request.form.get('exam_body') or '').strip()
    if eb in ('WAEC', 'JAMB', 'Both'):
        t.exam_body = eb
    db.session.commit()
    flash('Updated.', 'success')
    return redirect(url_for('cbt.syllabus', subject_id=t.subject_id))


@cbt_bp.route('/syllabus/<int:topic_id>/delete', methods=['POST'])
@login_required
def syllabus_delete(topic_id):
    from models import SyllabusTopic
    t = db.get_or_404(SyllabusTopic, topic_id)
    sid = t.subject_id
    db.session.delete(t)   # cascade removes sub-topics
    db.session.commit()
    flash('Removed.', 'success')
    return redirect(url_for('cbt.syllabus', subject_id=sid))


@cbt_bp.route('/syllabus/seed', methods=['POST'])
@login_required
def syllabus_seed():
    """One-click starter WAEC/JAMB syllabus for a core subject."""
    from models import SyllabusTopic
    subject_id = request.form.get('subject_id', type=int)
    subject = db.session.get(Subject, subject_id) if subject_id else None
    if not subject:
        flash('Choose a subject first.', 'error')
        return redirect(url_for('cbt.syllabus'))
    starter = _STARTER_SYLLABUS.get(_norm_subject_name(subject.name))
    if not starter:
        flash('No starter syllabus for this subject yet — add topics manually.', 'warning')
        return redirect(url_for('cbt.syllabus', subject_id=subject_id))
    added = 0
    for i, (topic, subs) in enumerate(starter):
        if SyllabusTopic.query.filter_by(subject_id=subject_id, parent_id=None, title=topic).first():
            continue
        t = SyllabusTopic(subject_id=subject_id, title=topic, order=i + 1, exam_body='Both')
        db.session.add(t); db.session.flush(); added += 1
        for j, sub in enumerate(subs):
            db.session.add(SyllabusTopic(subject_id=subject_id, parent_id=t.id, title=sub,
                                         order=j + 1, exam_body='Both')); added += 1
    db.session.commit()
    flash(f'Seeded {added} topics & sub-topics — edit or extend as needed.', 'success')
    return redirect(url_for('cbt.syllabus', subject_id=subject_id))


@cbt_bp.route('/syllabus/seed-all', methods=['POST'])
@login_required
def syllabus_seed_all():
    """Seed the full JAMB/WAEC syllabus for every active subject that has one and
    isn't already populated — a one-click curriculum bootstrap for the school."""
    from models import SyllabusTopic
    subjects = Subject.query.filter_by(is_active=True).all()
    added, seeded_subjects = 0, 0
    for subject in subjects:
        starter = _STARTER_SYLLABUS.get(_norm_subject_name(subject.name))
        if not starter:
            continue
        # Skip a subject that already has any topics (never duplicate).
        if SyllabusTopic.query.filter_by(subject_id=subject.id, parent_id=None).first():
            continue
        seeded_subjects += 1
        for i, (topic, subs) in enumerate(starter):
            t = SyllabusTopic(subject_id=subject.id, title=topic, order=i + 1, exam_body='Both')
            db.session.add(t); db.session.flush(); added += 1
            for j, sub in enumerate(subs):
                db.session.add(SyllabusTopic(subject_id=subject.id, parent_id=t.id, title=sub,
                                             order=j + 1, exam_body='Both')); added += 1
    db.session.commit()
    if added:
        flash(f'Seeded {added} topics & sub-topics across {seeded_subjects} subject(s).', 'success')
    else:
        flash('Nothing to seed — matching subjects already have a syllabus.', 'info')
    return redirect(url_for('cbt.syllabus'))


@cbt_bp.route('/api/subjects/<int:subject_id>/topics')
@login_required
def api_subject_topics(subject_id):
    """JSON topic tree for a subject — consumed by the question-authoring
    drop-downs (topic → filtered sub-topic)."""
    return jsonify({'topics': _subject_topic_tree(subject_id)})


@cbt_bp.route('/subject-topics')
@login_required
def subject_topics():
    """Topic mastery aggregated across all of a subject's CBT exams."""
    from utils.subject_topics import subject_topic_mastery
    from utils.branch_scope import viewing_branch_id
    from models import Subject, Term
    # Subjects that actually have CBT exams (so the picker is never empty noise).
    subj_ids = [s for (s,) in db.session.query(CBTExam.subject_id).filter(
        CBTExam.subject_id.isnot(None)).distinct().all()]
    subjects = (Subject.query.filter(Subject.id.in_(subj_ids)).order_by(Subject.name).all()
                if subj_ids else [])
    terms = session_terms()
    subject_id = request.args.get('subject_id', type=int) or (subjects[0].id if subjects else None)
    term_id = request.args.get('term_id', type=int)
    data = subject_topic_mastery(subject_id, term_id, viewing_branch_id()) if subject_id else None
    return _render({
        'page': 'subject_topics', 'nav': _nav_urls(),
        'subjects': [{'id': s.id, 'name': s.name} for s in subjects],
        'terms': [{'id': t.id, 'full_name': t.full_name} for t in terms],
        'selected_subject_id': subject_id or '', 'selected_term_id': term_id or '',
        'analysis': data,
        'self_url': url_for('cbt.subject_topics'),
        'urls': {'dashboard': url_for('cbt.dashboard'),
                 'export_excel': url_for('cbt.subject_topics_export',
                                         subject_id=subject_id or '', term_id=term_id or '')},
    })


@cbt_bp.route('/subject-topics/export')
@login_required
def subject_topics_export():
    """Excel export of subject topic mastery."""
    from utils.subject_topics import subject_topic_mastery
    from utils.branch_scope import viewing_branch_id
    from utils.web_exports import xlsx_response
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    subject_id = request.args.get('subject_id', type=int)
    term_id = request.args.get('term_id', type=int)
    data = subject_topic_mastery(subject_id, term_id, viewing_branch_id()) if subject_id else None
    if not data or data['meta'].get('insufficient'):
        flash('No tagged topic data for that subject yet.', 'warning')
        return redirect(url_for('cbt.subject_topics', subject_id=subject_id or ''))
    wb = Workbook(); ws = wb.active; ws.title = 'Topic mastery'
    ws.append(['Topic', 'Mastery %', 'Band', 'Items', 'Exams', 'Students'])
    for c in ws[1]:
        c.fill = PatternFill('solid', fgColor='0D6A4E'); c.font = Font(bold=True, color='FFFFFF')
        c.alignment = Alignment(horizontal='center')
    for t in data['topics']:
        ws.append([t['topic'], t['mastery'], t['band'], t['items'], t['exams'], t['students']])
    for col in ws.columns:
        w = max((len(str(c.value)) if c.value is not None else 0) for c in col) + 2
        ws.column_dimensions[col[0].column_letter].width = min(max(w, 12), 40)
    stem = ('topic_mastery_' + (data['meta'].get('subject') or 'subject')).replace(' ', '_')
    return xlsx_response(wb, f'{stem}.xlsx')


@cbt_bp.route('/exams/<int:exam_id>/monitor')
@login_required
def monitor(exam_id):
    e = _exam_403(exam_id)
    # Central users get a branch filter (CBT is school-wide); branch users are
    # already scoped to their own branch.
    from utils.branch_scope import is_central
    from models import Branch
    branches = (Branch.query.filter_by(is_active=True).order_by(Branch.name).all()
                if is_central() else [])
    return render_template('cbt/monitor.html', e=e, branches=branches)


@cbt_bp.route('/attempts/<int:attempt_id>/force-submit', methods=['POST'])
@login_required
def force_submit(attempt_id):
    """Invigilator action: end an in-progress attempt and grade it from the
    answers already saved on the server. The recovery tool for a student whose
    device died / went offline and never came back to submit."""
    attempt = db.get_or_404(CBTAttempt, attempt_id)
    if attempt.status == 'Submitted':
        return jsonify({'ok': True, 'already': True})
    exam = db.session.get(CBTExam, attempt.exam_id)
    _finalize(attempt, exam)
    from utils.audit import log_action
    log_action('cbt.force_submit',
               f'attempt {attempt.id} ({attempt.student.full_name if attempt.student else "?"}) '
               f'exam {exam.id}')
    return jsonify({'ok': True, 'score': attempt.score, 'total': attempt.total})


@cbt_bp.route('/exams/<int:exam_id>/monitor/data')
@login_required
def monitor_data(exam_id):
    """Live JSON snapshot of every attempt for the invigilator monitor.

    CBT exams are school-wide (set centrally for every branch), but the device
    fingerprints/attempts can be filtered by branch to make tracking easier.
    Branch users are always restricted to their own branch.
    """
    e = _exam_403(exam_id)
    now = timeutil.now()
    qcount = e.question_count
    # Resolve the branch filter: branch users -> their branch; a central user may
    # pick one via the ?branch= param (else sees all branches).
    from utils.branch_scope import viewing_branch_id
    _vbid = viewing_branch_id()
    if _vbid is not None:
        branch_filter = _vbid
    else:
        branch_filter = request.args.get('branch', type=int)
    # answered counts per attempt (only saved answers with a choice)
    answered = dict(db.session.query(CBTAnswer.attempt_id, func.count(CBTAnswer.id))
                    .join(CBTAttempt, CBTAnswer.attempt_id == CBTAttempt.id)
                    .filter(CBTAttempt.exam_id == exam_id,
                            CBTAnswer.selected_option != None)
                    .group_by(CBTAnswer.attempt_id).all())
    # Latest device fingerprint per student for this exam (login or start event).
    # Bound the scan: this exam's events, plus recent global-login events only,
    # newest first, capped — so the monitor never loads the full history table.
    fp_by_student = {}
    _recent_cut = now - timedelta(days=1)
    fps = (CBTLoginEvent.query
           .filter(db.or_(CBTLoginEvent.exam_id == exam_id,
                          db.and_(CBTLoginEvent.exam_id == None,
                                  CBTLoginEvent.created_at >= _recent_cut)))
           .order_by(CBTLoginEvent.created_at.desc())
           .limit(6000).all())
    for fp in fps:
        fp_by_student.setdefault(fp.student_id, fp)
    # Live devices per student (pinged recently) -> flag concurrent sessions.
    active_cut = now - timedelta(seconds=DEVICE_ACTIVE_WINDOW)
    active_by_student = {}
    for ds in (CBTDeviceSession.query
               .filter(CBTDeviceSession.exam_id == exam_id,
                       CBTDeviceSession.last_seen >= active_cut).all()):
        active_by_student.setdefault(ds.student_id, []).append(ds)
    rows = []
    # join Student for filter/order AND map it onto each attempt (no per-row load).
    _attempts_q = e.attempts.join(Student).options(contains_eager(CBTAttempt.student))
    if branch_filter:
        _attempts_q = _attempts_q.filter(Student.branch_id == branch_filter)
    for a in _attempts_q.order_by(Student.surname, Student.first_name).all():
        deadline = _deadline(a, e)
        remaining = int((deadline - now).total_seconds())
        seen_ago = int((now - a.last_seen).total_seconds()) if a.last_seen else None
        paused = bool(a.paused_until and now < a.paused_until)
        active_devs = active_by_student.get(a.student_id, [])
        concurrent = a.status == 'In progress' and len(active_devs) >= 2
        fp = fp_by_student.get(a.student_id)
        device = None
        if fp:
            bits = [fp.device_model or fp.device_type, fp.browser, fp.os]
            device = {
                'model': fp.device_model,
                'type': fp.device_type,
                'is_mobile': bool(fp.is_mobile),
                'browser': fp.browser,
                'os': fp.os,
                'ip': fp.ip_address or a.ip_address,
                'location': fp.location,
                'label': ' · '.join(b for b in bits if b) or '—',
            }
        rows.append({
            'id': a.id,
            'name': a.student.full_name if a.student else '—',
            'sid': a.student.student_id if a.student else '',
            'status': a.status,
            'answered': answered.get(a.id, 0),
            'questions': qcount,
            'violations': a.violations or 0,
            'remaining': max(remaining, 0) if a.status == 'In progress' else 0,
            'seen_ago': seen_ago,
            'online': (a.status == 'In progress' and seen_ago is not None and seen_ago <= 35),
            'paused': paused,
            'score': a.score if a.status == 'Submitted' else None,
            'total': a.total,
            'device': device,
            'concurrent': concurrent,
            'concurrent_devices': [d.label for d in active_devs] if concurrent else [],
        })
    inprog = sum(1 for r in rows if r['status'] == 'In progress')
    return jsonify({'rows': rows, 'in_progress': inprog,
                    'submitted': sum(1 for r in rows if r['status'] == 'Submitted'),
                    'concurrent': sum(1 for r in rows if r['concurrent']),
                    'server_time': now.strftime('%H:%M:%S')})


def _review_rows(exam, attempt):
    """Per-question review: each question with the student's pick + correctness."""
    ans = {a.question_id: a for a in attempt.answers}
    rows = []
    for q in exam.questions.order_by(CBTQuestion.order, CBTQuestion.id).all():
        a = ans.get(q.id)
        rows.append({'q': q,
                     'selected': a.selected_option if a else None,
                     'is_correct': bool(a and a.is_correct)})
    return rows


@cbt_bp.route('/attempts/<int:attempt_id>/review')
@login_required
def attempt_review(attempt_id):
    attempt = db.get_or_404(CBTAttempt, attempt_id)
    rows = _review_rows(attempt.exam, attempt)
    violations = attempt.violation_log.order_by(CBTViolation.created_at).all()
    total_away = sum(v.away_seconds or 0 for v in violations)
    # Device fingerprints recorded for this student around this exam.
    logins = (CBTLoginEvent.query
              .filter(CBTLoginEvent.student_id == attempt.student_id)
              .filter((CBTLoginEvent.exam_id == attempt.exam_id)
                      | (CBTLoginEvent.exam_id == None))
              .order_by(CBTLoginEvent.created_at.desc()).limit(10).all())
    return render_template('cbt/attempt_review.html', attempt=attempt,
                           exam=attempt.exam, rows=rows, violations=violations,
                           total_away=total_away, logins=logins)



def _exam_sheet(ws, exam):
    """Write one exam's results (alphabetical by name) into an openpyxl sheet."""
    from openpyxl.styles import Font, PatternFill
    head_fill = PatternFill(start_color='0d6a4e', end_color='0d6a4e', fill_type='solid')
    head_font = Font(bold=True, color='FFFFFF')
    title = f'{exam.subject.name if exam.subject else "Exam"} — {exam.title}'
    ws.merge_cells('A1:E1')
    ws['A1'] = title
    ws['A1'].font = Font(bold=True, size=13)
    ws.merge_cells('A2:E2')
    ws['A2'] = (f'{exam.school_class.name if exam.school_class else ""} · '
                f'{exam.exam_date.strftime("%d %b %Y") if exam.exam_date else ""} · '
                f'Total {exam.total_marks} marks')
    ws['A2'].font = Font(italic=True, color='666666')
    headers = ['S/N', 'Student ID', 'Name', 'Raw', f'Score (/{exam.total_marks:g})', '%']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=h)
        cell.fill = head_fill
        cell.font = head_font
    # Submitted attempts, alphabetical by surname then first name.
    attempts = (exam.attempts.filter_by(status='Submitted')
                .join(Student).order_by(Student.surname, Student.first_name).all())
    r = 5
    for i, a in enumerate(attempts, 1):
        ws.cell(row=r, column=1, value=i)
        ws.cell(row=r, column=2, value=a.student.student_id if a.student else '')
        ws.cell(row=r, column=3, value=formula_guard(a.student.full_name if a.student else ''))
        ws.cell(row=r, column=4, value=f'{a.raw_score:g}/{a.raw_total:g}' if a.raw_total else a.score)
        ws.cell(row=r, column=5, value=a.score)
        ws.cell(row=r, column=6, value=a.percentage)
        r += 1
    widths = [6, 16, 32, 12, 12, 8]
    for i, wd in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = wd
    return len(attempts)


def _safe_sheet_title(text):
    bad = set('[]:*?/\\')
    return ''.join(c for c in text if c not in bad)[:31] or 'Sheet'


@cbt_bp.route('/exams/<int:exam_id>/results/export')
@login_required
def results_export(exam_id):
    from openpyxl import Workbook
    e = _exam_403(exam_id)
    wb = Workbook()
    ws = wb.active
    ws.title = _safe_sheet_title(e.subject.name if e.subject else 'Results')
    _exam_sheet(ws, e)
    fname = _safe_sheet_title(f'{e.subject.name if e.subject else "exam"}_{e.title}') + '.xlsx'
    return xlsx_response(wb, fname)


@cbt_bp.route('/results/export-all')
@login_required
def results_export_all():
    """Workbook with one alphabetical results sheet per exam (grouped by subject)."""
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    exams = (CBTExam.query.join(Subject, isouter=True)
             .order_by(Subject.name, CBTExam.exam_date).all())
    exams = [e for e in exams if e.attempts.filter_by(status='Submitted').count()]
    if not exams:
        ws = wb.create_sheet('No results')
        ws['A1'] = 'No submitted exam results yet.'
    seen = {}
    for e in exams:
        base = _safe_sheet_title(f'{e.subject.name if e.subject else "Exam"}-{e.title}')
        title, n = base, seen.get(base, 0)
        if n:
            title = _safe_sheet_title(f'{base} {n+1}')
        seen[base] = n + 1
        _exam_sheet(wb.create_sheet(title), e)
    return xlsx_response(wb, 'cbt_all_results.xlsx')


# ============================================================================
# ADMIN — STUDENT PORTAL PASSWORDS
# ============================================================================

@cbt_bp.route('/app-problems', methods=['GET', 'POST'])
@admin_required
def app_problems():
    """Problems the EduSyncra apps hit on phones (screen, phone model, app
    version and the error; never who was using it). Mark one fixed to hide it;
    it comes back by itself if it happens again."""
    from models import db, local_now, AppErrorReport
    from utils import app_errors
    app_errors.ensure_table()
    if request.method == 'POST':
        rid = request.form.get('id', type=int)
        row = db.session.get(AppErrorReport, rid) if rid else None
        if request.form.get('action') == 'fix_all':
            q = AppErrorReport.query.filter(AppErrorReport.resolved_at.is_(None))
            if request.form.get('app') in ('student', 'staff'):
                q = q.filter(AppErrorReport.app == request.form.get('app'))
            n = q.update({AppErrorReport.resolved_at: local_now()}, synchronize_session=False)
            db.session.commit()
            flash('%d problem%s marked fixed.' % (n, '' if n == 1 else 's'), 'success')
        elif row is not None:
            row.resolved_at = None if request.form.get('action') == 'reopen' else local_now()
            db.session.commit()
        return redirect(url_for('cbt.app_problems', show=request.form.get('show') or 'open',
                                app=request.form.get('app') or ''))
    show = request.args.get('show') if request.args.get('show') in ('open', 'fixed', 'all') else 'open'
    app = request.args.get('app') if request.args.get('app') in ('student', 'staff') else ''
    rows = app_errors.recent(show, app or None)
    week_ago = local_now() - timedelta(days=7)
    open_rows = app_errors.recent('open', None, 1000)
    stats = {'open': len(open_rows),
             'week': sum(r.count or 0 for r in open_rows if r.last_at and r.last_at >= week_ago),
             'crashes': sum(1 for r in open_rows if r.kind == 'crash'),
             'phones': len({p for r in open_rows for p in (r.phones or '').split(', ') if p})}
    return render_template('cbt/app_problems.html', rows=rows, show=show, app=app, stats=stats)


@cbt_bp.route('/activity')
@login_required
def student_activity():
    """Who's on the student portal now, what they're doing, and when each
    student last logged in. ``show``: online | all | inactive | nostudy (no
    past questions since Monday)."""
    from utils import student_activity as sa
    a = request.args
    show = a.get('show') if a.get('show') in ('online', 'all', 'inactive', 'nostudy', 'tests', 'alerts',
                                              'progress') else 'online'
    class_id, arm_id, q = a.get('class_id', type=int), a.get('arm_id', type=int), (a.get('q') or '').strip()
    rows, _c = sa.roster(class_id, arm_id, q, 'all')
    stats = sa.summary(rows)
    usage = sa.week_usage(rows) if a.get('partial') != '1' else None
    from utils import student_devices as sdev
    ids = [r['id'] for r in rows]
    shared = sdev.shared_devices(ids)
    shared_ids = {sid for g in shared for sid, _n in g['students']}
    for r in rows:
        r['shared'] = r['id'] in shared_ids
    stats['tests'] = len(sa.in_tests_now(rows))
    stats['alerts'] = sum(1 for r in rows if r['failed'] or r['new_device'] or r['shared'])
    stats['minutes_today'] = sum(r['today_minutes'] for r in rows)
    insights = None
    if a.get('partial') != '1' and show not in ('progress',):
        insights = {'trend': sa.daily_active(ids, 30), 'hours': sa.busy_hours(ids, 30), 'shared': shared[:10]}
    progress_note = ''
    if show == 'progress':
        if not class_id and len(rows) > 80:
            progress_note = 'Choose a class to see each student\'s progress.'
            rows = []
        else:
            from utils.student_performance import performance
            for r in rows:
                st_obj = db.session.get(Student, r['id'])
                perf = performance(st_obj, weak_topics=False) if st_obj else None
                r['perf'] = perf['overall'] if perf else None
                r['perf_subjects'] = perf['subjects'] if perf else []
            rows = sorted(rows, key=lambda r: ({'declining': 0, 'steady': 1, 'new': 2, 'improving': 3}[
                (r['perf'] or {}).get('direction', 'new')], (r['perf'] or {}).get('level') or 101))
    if show == 'tests':
        rows = sa.in_tests_now(rows)
    elif show == 'alerts':
        rows = [r for r in rows if r['failed'] or r['new_device'] or r['shared']]
    elif show == 'online':
        rows = [r for r in rows if r['online']]
    elif show == 'inactive':
        rows = [r for r in rows if r['idle_days'] is None or r['idle_days'] >= 7]
    elif show == 'nostudy':
        rows = sorted((r for r in rows if not r['week']), key=lambda r: (r['where'], r['name']))
    if a.get('format') == 'xlsx':
        return _activity_xlsx(rows, show)
    page = max(1, a.get('page', type=int) or 1)
    per = 60
    total = len(rows)
    rows_page = rows[(page - 1) * per: page * per]
    classes = SchoolClass.query.filter_by(is_active=True).order_by(SchoolClass.level).all()
    arms = ClassArm.query.filter_by(is_active=True, is_default=False).order_by(ClassArm.name).all()
    tpl = 'cbt/_activity_rows.html' if a.get('partial') == '1' else 'cbt/activity.html'
    return render_template(tpl, rows=rows_page, total=total, page=page, per=per, stats=stats, show=show, usage=usage,
                           insights=insights, progress_note=progress_note,
                           class_id=class_id, arm_id=arm_id, q=q, classes=classes, arms=arms,
                           online_minutes=__import__('utils.student_presence', fromlist=['x']).ONLINE_MINUTES)


def _activity_xlsx(rows, show):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    from utils.web_exports import xlsx_response, formula_guard
    wb = Workbook()
    ws = wb.active
    ws.title = 'Student activity'
    head = ['Name', 'Student ID', 'Class', 'Online now', 'Doing now / last', 'Last seen', 'Last login',
            'Login device', 'Questions this week']
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append([formula_guard(r['name']), formula_guard(r['student_id']), formula_guard(r['where']),
                   'Yes' if r['online'] else '', formula_guard(r['activity']),
                   r['last_seen'].strftime('%Y-%m-%d %H:%M') if r['last_seen'] else 'Never',
                   r['last_login'].strftime('%Y-%m-%d %H:%M') if r['last_login'] else 'Never',
                   formula_guard(r['login_device']), r['week']])
    for col, w in zip('ABCDEFGHI', (30, 14, 14, 11, 40, 18, 18, 26, 12)):
        ws.column_dimensions[col].width = w
    return xlsx_response(wb, 'student_activity_%s.xlsx' % show)


def _can_manage_portal():
    from utils.access_control import is_admin
    from utils.branch_scope import is_central
    try:
        return bool(is_central() or is_admin())
    except Exception:
        return False


@cbt_bp.route('/activity/<int:student_id>')
@login_required
def student_activity_detail(student_id):
    """One student: where they are now and everything they did lately."""
    from utils import student_activity as sa
    from utils.branch_scope import require_branch_access
    from models import StudentPresence, CBTLoginEvent, StudyAnswer, local_now
    from utils.student_presence import online_cut
    st = db.get_or_404(Student, student_id)
    require_branch_access(st.branch_id)
    days = request.args.get('days', type=int) or 30
    days = 7 if days <= 7 else (90 if days >= 90 else 30)
    events = sa.timeline(st, days=days)
    pres = StudentPresence.query.filter_by(student_id=st.id).first()
    online = bool(pres and pres.last_seen and pres.last_seen >= online_cut() and pres.area != 'out')
    logins = sa._last_logins([st.id]).get(st.id, (None, ''))
    now = local_now()
    since = now - timedelta(days=days)
    n_logins = CBTLoginEvent.query.filter(CBTLoginEvent.student_id == st.id,
                                          CBTLoginEvent.event.in_(('login', 'app_login')),
                                          CBTLoginEvent.created_at >= since).count()
    n_answers = StudyAnswer.query.filter(StudyAnswer.student_id == st.id, StudyAnswer.created_at >= since).count()
    days_active = len({e['at'].date() for e in events})
    term = _active_term()
    cls_id, arm_id = _student_placement(st.id, term)
    where = ' '.join(x for x in [
        (db.session.get(SchoolClass, cls_id).name if cls_id and db.session.get(SchoolClass, cls_id) else ''),
        (db.session.get(ClassArm, arm_id).name if arm_id and db.session.get(ClassArm, arm_id)
         and not db.session.get(ClassArm, arm_id).is_default else '')] if x)
    groups = []
    for e in events:
        d = e['at'].date()
        if not groups or groups[-1][0] != d:
            groups.append((d, []))
        groups[-1][1].append(e)
    from utils import student_devices as sdev
    from utils.student_performance import performance
    try:
        perf = performance(st)
    except Exception:
        db.session.rollback()
        perf = None
    spent = sa.time_spent(st.id, days=days)
    hours = sa.busy_hours([st.id], days=days)
    failed = sa.failed_logins([st.id], days).get(st.id, 0)
    weak, studied_n = sa.struggling(st)
    idle = bool(online and pres.last_seen < now - timedelta(minutes=sa.IDLE_MINUTES))
    try:                                         # their own practice papers (not ones left empty)
        from utils import study_paper as _sp
        papers = [_sp.summary(p) for p in _sp.history(st, limit=20, scored=True)]   # all-zero papers left out
        n_papers = len(_sp.history(st, limit=None, scored=True))
        trend = _sp.trend(st, scored=True)
    except Exception:
        db.session.rollback()
        papers, n_papers, trend = [], 0, []
    try:                                         # how far they are in the JAMB novel
        from utils.novel_plan import teacher_view
        novel = teacher_view(st)
    except Exception:
        db.session.rollback()
        novel = None
    return render_template('cbt/activity_student.html', st=st, where=where, pres=pres, online=online, idle=idle, novel=novel,
                           last_login=logins, groups=groups, papers=papers, n_papers=n_papers, trend=trend, days=days, n_logins=n_logins, n_answers=n_answers,
                           days_active=days_active, ago=sa.ago, today=now.date(), perf=perf, spent=spent, weak=weak, studied_n=studied_n,
                           hours=hours, devices=sdev.for_student(st.id), failed=failed,
                           sessions=[{'kind': t.kind, 'device': t.device, 'created_at': t.created_at, 'last_used_at': t.last_used_at}
                                     for t in __import__('utils.student_remember', fromlist=['x']).signed_in(st.id)],
                           can_sign_out=_can_manage_portal(), can_clear_topics=is_admin(),
                           jamb=_jamb_projection(st) if is_admin() else None)


def _jamb_projection(st):
    """The student's projected JAMB score, as their study page shows it (None
    when they have no JAMB subjects)."""
    from utils import study
    try:
        p = study.projection(st)
    except Exception:
        db.session.rollback()
        return None
    if not p:
        return None
    keep = ('ready', 'answered', 'need', 'total', 'out_of', 'confidence', 'tip', 'scaled', 'mock')
    out = {k: p.get(k) for k in keep if k in p}
    out['subjects'] = [{'name': r['name'], 'score': r.get('score'), 'answered': r.get('answered', 0),
                        'coverage': r.get('coverage', 0)} for r in p.get('subjects') or []]
    out['target'] = getattr(st, 'jamb_target', None)
    return out


@cbt_bp.route('/activity/<int:student_id>/topics', methods=['GET', 'POST'])
@login_required
def student_study_topics(student_id):
    """Admins: one student's study history by topic, and removing chosen
    topics from it (their questions stop coming back for review and stop
    counting as seen; other topics, streaks and badges stay)."""
    from utils import study_history
    from utils.branch_scope import require_branch_access
    from utils.test_student import everywhere
    from utils.audit import log_action
    if not is_admin():
        abort(403)
    st = everywhere(Student.query.filter(Student.id == student_id)).first_or_404()
    require_branch_access(st.branch_id)
    here = url_for('cbt.student_study_topics', student_id=st.id)
    if request.method == 'POST':
        try:
            n = study_history.clear(st, request.form.getlist('topic'))
        except study_history.NothingPicked as e:
            return _err(str(e), here)
        log_action('study_history.clear_topics', target_type='student', target_id=st.id, target_label=st.full_name)
        return _ok('Removed %d answer%s from those topics: they no longer come back for review or count as seen. '
                   'Other topics, streaks and badges stay.' % (n, '' if n == 1 else 's'), here)
    topics = [{'key': t['key'], 'subject': t['subject'], 'topic': t['topic'], 'answers': t['answers'],
               'questions': t['questions'], 'last': t['last'].strftime('%d %b %Y') if t['last'] else ''}
              for t in study_history.topics(st)]
    if _wants_json():      # the staff app
        return jsonify({'st': {'id': st.id, 'name': st.full_name, 'student_id': st.student_id},
                        'topics': topics, 'submit_url': here})
    return render_template('cbt/student_topics.html', st=st, topics=topics, submit_url=here,
                           back_url=url_for('cbt.student_activity_detail', student_id=st.id))


@cbt_bp.route('/activity/<int:student_id>/sign-out', methods=['POST'])
@login_required
def student_sign_out_everywhere(student_id):
    """End all of a student's app and kept website sign-ins (a lost phone).
    Admins only, like portal passwords."""
    from utils.access_control import is_admin
    from utils.branch_scope import is_central, require_branch_access
    if not (is_central() or is_admin()):
        abort(403)
    st = db.get_or_404(Student, student_id)
    require_branch_access(st.branch_id)
    from utils import student_remember, student_presence
    n = student_remember.sign_out_everywhere(st.id)
    student_presence.clear(st.id)
    _record_login_event(st, event='signed_out_all')
    flash('%s is signed out of %d device%s. They sign in again with their password.'
          % (st.full_name, n, '' if n == 1 else 's'), 'success')
    return redirect(url_for('cbt.student_activity_detail', student_id=st.id))


@cbt_bp.route('/passwords', methods=['GET', 'POST'])
@login_required
def passwords():
    # Portal passwords are sensitive: only a central admin or a (branch) admin
    # may view/manage them — not every CBT-module user.
    from utils.access_control import is_admin
    from utils.branch_scope import is_central
    if not (is_central() or is_admin()):
        abort(403)
    term = _active_term()
    class_id = request.values.get('class_id', type=int)
    arm_id = request.values.get('arm_id', type=int)
    classes = SchoolClass.query.filter_by(is_active=True).order_by(SchoolClass.level).all()
    arms = ClassArm.query.filter_by(is_active=True, is_default=False).order_by(ClassArm.name).all()

    if request.method == 'POST':
        action = request.form.get('action')
        ids = request.form.getlist('student_id', type=int)
        students = Student.query.filter(Student.id.in_(ids or [-1])).all()
        if action == 'set_individual':
            sid = request.form.get('one_student_id', type=int)
            pw = (request.form.get('one_password') or '').strip()
            s = db.session.get(Student, sid) if sid else None
            if s and pw:
                s.set_portal_password(pw)
                db.session.commit()
                flash(f'Password set for {s.full_name}.', 'success')
        elif action == 'set_same' and students:
            pw = (request.form.get('bulk_password') or '').strip()
            if pw:
                for s in students:
                    s.set_portal_password(pw)
                db.session.commit()
                flash(f'Set the same password for {len(students)} student(s).', 'success')
        elif action in ('generate', 'generate_all', 'generate_one'):
            # Hash-only: generate fresh PINs, set the hashes, and show/print or
            # download the raw PINs in THIS response — nothing recoverable is
            # ever stored (no DB plaintext, no session — Flask sessions are
            # signed cookies, so a PIN there would leak to the client).
            if action == 'generate_all':
                targets = _password_roster(class_id, arm_id, term)
            elif action == 'generate_one':
                one = db.session.get(Student, request.form.get('one_student_id', type=int))
                targets = [one] if one else []
            else:
                targets = students
            if targets:
                generated = []
                for s in targets:
                    pw = _gen_portal_pin()      # ~40-bit readable PIN
                    s.set_portal_password(pw)
                    generated.append((s, pw))
                db.session.commit()
                output = (request.form.get('output') or 'html').lower()
                if output in ('xlsx', 'docx', 'pdf'):
                    label = _roster_label(class_id, arm_id, classes, arms)
                    school = SchoolSettings.get('school_name', 'School')
                    safe = ''.join(c for c in label if c.isalnum() or c in ' -_').strip().replace(' ', '_') or 'students'
                    rows = [(i + 1, s.student_id, s.full_name, pw)
                            for i, (s, pw) in enumerate(generated)]
                    if output == 'docx':
                        return _passwords_docx(school, label, rows, safe)
                    if output == 'pdf':
                        return _passwords_pdf(school, label, rows, safe)
                    return _passwords_xlsx(school, label, rows, safe)
                roster = _password_directory(term)
                where = {r['id']: r['where'] for r in roster}
                return render_template('cbt/passwords.html', classes=classes, arms=arms, term=term,
                    class_id=class_id, arm_id=arm_id, roster=_page_roster(roster, class_id, arm_id),
                    generated=[(st, pw, where.get(st.id, '')) for st, pw in generated], **_roster_extra(roster))
        return redirect(url_for('cbt.passwords', class_id=class_id or '', arm_id=arm_id or ''))

    roster = _password_directory(term)
    return render_template('cbt/passwords.html', classes=classes, arms=arms, term=term,
        class_id=class_id, arm_id=arm_id, roster=_page_roster(roster, class_id, arm_id), generated=None,
        **_roster_extra(roster))


APP_SEARCH_LIMIT = 60


def _from_app():
    from flask import g
    return bool(getattr(g, 'site_endpoint', None))


def _page_roster(roster, class_id, arm_id):
    """The website gets every student (its page filters them live in the
    browser). The staff app gets only what it shows — the chosen class / arm,
    or students matching its search — so a phone doesn't download and sort the
    whole school (hundreds of KB) on every load and after every password."""
    if not _from_app():
        return roster
    if class_id:
        return [r for r in roster if r['class_id'] == class_id and (not arm_id or r['arm_id'] == arm_id)]
    q = (request.values.get('q') or '').strip().lower()
    if q:
        return [r for r in roster if q in ('%s %s' % (r['name'], r['student_id'])).lower()][:APP_SEARCH_LIMIT]
    return []


def _roster_extra(roster):
    if not _from_app():
        return {}
    return {'roster_total': len(roster), 'app_scoped': True, 'q': (request.values.get('q') or '').strip(),
            'search_limit': APP_SEARCH_LIMIT}


def _password_directory(term):
    """Every active student the viewer may manage, with this term's class and
    arm, so the page can filter by class / arm / status live in the browser.

    Built for speed on big schools: three narrow column queries (placements,
    classes+arms, students) and no ORM objects — loading full Student rows would
    also decrypt every student's address / medical fields for nothing."""
    from utils.branch_scope import scope_query
    placed = {}
    if term:
        rows = (scope_query(db.session.query(StudentEnrollment.student_id, ClassArmAssignment.class_id,
                                             ClassArmAssignment.arm_id)
                            .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
                            .filter(StudentEnrollment.is_active == True,  # noqa: E712
                                    ClassArmAssignment.term_id == term.id), ClassArmAssignment)
                .order_by(StudentEnrollment.id).all())
        for sid, cid, aid in rows:
            placed.setdefault(sid, (cid, aid))
    cls = {cid: (name, level) for cid, name, level in
           db.session.query(SchoolClass.id, SchoolClass.name, SchoolClass.level).all()}
    arms = {aid: (name if not is_def else '') for aid, name, is_def in
            db.session.query(ClassArm.id, ClassArm.name, ClassArm.is_default).all()}
    students = (scope_query(db.session.query(
        Student.id, Student.surname, Student.first_name, Student.middle_name, Student.student_id,
        Student.gender, (func.coalesce(Student.portal_password_hash, '') != '').label('has_pw'))
        .filter(Student.is_active == True), Student).all())  # noqa: E712
    out = []
    for sid, sur, first, mid, code, gender, has_pw in students:
        cid, aid = placed.get(sid, (None, None))
        cname, level = cls.get(cid, ('', None))
        arm_name = arms.get(aid, '') if aid else ''
        name = ' '.join(x for x in (sur, first, mid) if x)
        out.append({'id': sid, 'name': name, 'student_id': code or '',
                    'gender': gender or '', 'set': bool(has_pw),
                    'class_id': cid or 0, 'class_name': cname,
                    'arm_id': (aid if arm_name else 0), 'arm_name': arm_name,
                    'where': ' '.join(x for x in [cname, arm_name] if x) or 'Not in a class',
                    '_sort': (level if level is not None else 999, cname, arm_name,
                              (sur or '').lower(), (first or '').lower())})
    out.sort(key=lambda r: r['_sort'])
    return out


def _password_roster(class_id, arm_id, term):
    from utils.branch_scope import scope_query
    if class_id and term:
        q = scope_query(StudentEnrollment.query
             .join(ClassArmAssignment,
                   StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
             .filter(StudentEnrollment.is_active == True,
                     ClassArmAssignment.term_id == term.id,
                     ClassArmAssignment.class_id == class_id), ClassArmAssignment)
        if arm_id:
            q = q.filter(ClassArmAssignment.arm_id == arm_id)
        ids = [e.student_id for e in q.all()]
        return scope_query(Student.query.filter(Student.id.in_(ids or [-1])), Student).order_by(Student.surname, Student.first_name).all()
    return scope_query(Student.current_query(), Student).order_by(Student.surname).limit(300).all()


def _roster_label(class_id, arm_id, classes, arms):
    cls = next((c for c in classes if c.id == class_id), None)
    arm = next((a for a in arms if a.id == arm_id), None)
    return ' '.join(p for p in [cls.name if cls else 'All students',
                                 arm.name if arm and not arm.is_default else ''] if p)


# NOTE: there is deliberately no "export existing passwords" route — portal
# passwords are stored hash-only and cannot be recovered. The credential sheet
# (Excel/Word/PDF) is produced from freshly-generated PINs inside `passwords()`
# at generation time; the `_passwords_*` builders below are reused for that.


def _passwords_xlsx(school, label, rows, safe):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = 'Passwords'
    ws.merge_cells('A1:D1')
    ws['A1'] = f'{school} — Test Portal Passwords ({label})'
    ws['A1'].font = Font(bold=True, size=13)
    fill = PatternFill(start_color='0d6a4e', end_color='0d6a4e', fill_type='solid')
    for col, h in enumerate(['S/N', 'Student ID', 'Name', 'Password'], 1):
        c = ws.cell(row=3, column=col, value=h)
        c.fill = fill
        c.font = Font(bold=True, color='FFFFFF')
    for r, row in enumerate(rows, 4):
        for col, val in enumerate(row, 1):
            ws.cell(row=r, column=col, value=val)
    for i, w in enumerate([6, 18, 34, 16], 1):
        ws.column_dimensions[chr(64 + i)].width = w
    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return Response(out.getvalue(),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': f'attachment; filename=passwords_{safe}.xlsx'})


def _passwords_docx(school, label, rows, safe):
    from docx import Document
    doc = Document()
    doc.add_heading(f'{school}', level=1)
    doc.add_heading(f'Test Portal Passwords — {label}', level=2)
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Light Grid Accent 1'
    hdr = table.rows[0].cells
    for i, h in enumerate(['S/N', 'Student ID', 'Name', 'Password']):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].font.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    out = io.BytesIO()
    doc.save(out)
    out.seek(0)
    return Response(out.getvalue(),
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        headers={'Content-Disposition': f'attachment; filename=passwords_{safe}.docx'})


def _passwords_pdf(school, label, rows, safe):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from utils.web_exports import pdf_escape
    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, topMargin=18 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    elems = [Paragraph(f'<b>{pdf_escape(school)}</b>', styles['Title']),
             Paragraph(f'Test Portal Passwords — {pdf_escape(label)}', styles['Heading2']),
             Spacer(1, 6 * mm)]
    data = [['S/N', 'Student ID', 'Name', 'Password']] + [[str(c) for c in row] for row in rows]
    t = Table(data, colWidths=[14 * mm, 32 * mm, 78 * mm, 36 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6a4e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f6f4')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (3, 1), (3, -1), 'Courier-Bold'),
    ]))
    elems.append(t)
    doc.build(elems)
    return pdf_response(out, f'passwords_{safe}.pdf', inline=False)


# ============================================================================
# STUDENT PORTAL
# ============================================================================

def cbt_login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get(PORTAL_KEY):
            return redirect(url_for('cbt_portal.login'))
        return f(*args, **kwargs)
    return wrapper


def _current_student():
    sid = session.get(PORTAL_KEY)
    return db.session.get(Student, sid) if sid else None


def _record_login_event(student, event='login', exam_id=None):
    """Capture an IP + parsed-UA device fingerprint for investigations.

    Returns the event id so the client can enrich it (screen/timezone/geo).
    """
    try:
        ua = (request.headers.get('User-Agent') or '')
        info = parse_user_agent(ua)
        ev = CBTLoginEvent(
            student_id=student.id, exam_id=exam_id, event=event,
            ip_address=(request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:60],
            user_agent=ua[:400], browser=info['browser'], os=info['os'],
            device_type=info['device_type'], is_mobile=info['is_mobile'],
            device_model=info.get('model'))
        db.session.add(ev)
        db.session.commit()
        return ev.id
    except Exception:
        db.session.rollback()
        return None


# A device is "still live" if it pinged within this window (≈2 missed pings).
DEVICE_ACTIVE_WINDOW = 50


def _touch_device_session(student, exam_id, client_fields=None):
    """Upsert the live device (per-browser token) the student is active on."""
    token = (request.form.get('client_token') or '').strip()[:64]
    if not student or not token:
        return None
    try:
        sess = CBTDeviceSession.query.filter_by(
            student_id=student.id, client_token=token).first()
        if not sess:
            sess = CBTDeviceSession(student_id=student.id, client_token=token,
                                    first_seen=timeutil.now())
            db.session.add(sess)
        if exam_id:
            sess.exam_id = exam_id
        info = parse_user_agent(request.headers.get('User-Agent') or '')
        sess.ip_address = (request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:60]
        sess.browser = info['browser']
        sess.os = info['os']
        sess.device_type = info['device_type']
        sess.is_mobile = info['is_mobile']
        if info.get('model'):
            sess.device_model = info['model']
        for k in ('device_model', 'latitude', 'longitude'):
            if client_fields and client_fields.get(k) is not None:
                setattr(sess, k, client_fields[k])
        sess.last_seen = timeutil.now()
        db.session.commit()
        return sess
    except Exception:
        db.session.rollback()
        return None


@cbt_portal_bp.route('/login', methods=['GET', 'POST'])
def login():
    if session.get(PORTAL_KEY):
        return redirect(url_for('cbt_portal.home'))
    if request.method == 'POST':
        from utils.security import login_limiter
        student_id = (request.form.get('student_id') or '').strip()
        password = request.form.get('password') or ''
        # Throttle by client IP AND by target account (enumerable Student IDs).
        rkey = f"cbt_login:{request.remote_addr or 'unknown'}"
        akey = f"cbt_login_acct:{student_id.lower()}" if student_id else rkey
        # Per account: 10 wrong passwords in 15 minutes (the brute-force guard for
        # one Student ID). Per IP: 50, because a whole class signs in from one
        # school router and a few typos each must not lock everyone out.
        if (login_limiter.is_rate_limited(rkey, max_attempts=50, window_minutes=15)
                or login_limiter.is_rate_limited(akey, max_attempts=10, window_minutes=15)):
            wait = login_limiter.get_remaining_time(rkey, 15) // 60 + 1
            flash(f'Too many attempts. Try again in about {wait} minute(s).', 'error')
            return render_template('cbt/portal_login.html')
        from utils.test_student import everywhere
        student = everywhere(Student.query.filter_by(student_id=student_id, is_active=True)).first()   # the test student can sign in
        if student and student.check_portal_password(password):
            # Clear only this account's failures. Clearing the IP's too would let
            # anyone with one valid login reset the counter between guesses.
            login_limiter.clear_attempts(akey)
            session.clear()           # prevent session fixation
            session[PORTAL_KEY] = student.id
            if student.is_test:
                from utils.test_student import ensure_enrolled
                ensure_enrolled(student)   # its class, this term
            from utils.csrf import rotate_csrf_token
            rotate_csrf_token()
            ev_id = _record_login_event(student, event='login')
            if ev_id:
                session['cbt_login_event'] = ev_id
            from utils import student_devices as sdev
            from utils.useragent import parse_user_agent
            dkey = sdev.web_key(request.cookies.get(sdev.COOKIE))
            info = parse_user_agent(request.headers.get('User-Agent') or '')
            if sdev.record(student.id, dkey, 'web', ' · '.join(
                    x for x in (info.get('model') or info.get('device_type'), info.get('browser'), info.get('os')) if x)):
                _record_login_event(student, event='new_device')
            resp = redirect(url_for('cbt_portal.home'))
            resp.set_cookie(sdev.COOKIE, dkey, max_age=63072000, httponly=True, samesite='Lax',
                            secure=request.is_secure)
            if request.form.get('remember'):
                from utils import student_remember
                student_remember.issue(resp, student)
            return resp
        login_limiter.record_attempt(rkey)
        login_limiter.record_attempt(akey)
        if student:                       # a real account: staff can see wrong-password attempts
            _record_login_event(student, event='login_failed')
        flash('Invalid student ID or password.', 'error')
    return render_template('cbt/portal_login.html')


@cbt_portal_bp.route('/logout')
def logout():
    sid = session.pop(PORTAL_KEY, None)
    if sid:
        from utils import student_presence
        student_presence.clear(sid)
    from utils import student_remember
    return student_remember.forget(redirect(url_for('cbt_portal.login')))


@cbt_portal_bp.route('/')
@cbt_login_required
def home():
    student = _current_student()
    if not student:
        session.pop(PORTAL_KEY, None)
        return redirect(url_for('cbt_portal.login'))
    term = _active_term()
    class_id, arm_id = _student_placement(student.id, term)
    exams = []
    if class_id:
        q = CBTExam.query.filter(CBTExam.is_published == True,
                                 CBTExam.exam_date == timeutil.today(),
                                 CBTExam.class_id == class_id)
        q = q.filter((CBTExam.arm_id == None) | (CBTExam.arm_id == arm_id))
        # Online tests are shared across branches: a student sees every published
        # exam for their class/arm today, regardless of which branch created it.
        exams = q.order_by(CBTExam.start_time, CBTExam.title).all()
    # attach this student's attempt status + availability window
    rows = []
    for e in exams:
        att = CBTAttempt.query.filter_by(exam_id=e.id, student_id=student.id).first()
        state, msg = e.access_state()
        rows.append({'exam': e, 'attempt': att, 'state': state, 'msg': msg})
    try:
        from utils import announcements as N
        _ns = N.for_student(student, 20)
        _seen = N.seen_ids(student.id, [a.id for a in _ns])
        new_notices = len([a for a in _ns if a.id not in _seen])
        notice_count = len(_ns)
    except Exception:
        db.session.rollback()
        new_notices = notice_count = 0
    return render_template('cbt/portal_home.html', student=student, rows=rows,
                           has_class=bool(class_id), new_notices=new_notices, notice_count=notice_count)


@cbt_portal_bp.route('/notices')
@cbt_login_required
def notices():
    """School notices for this student (their class, posted, not ended).
    Opening the page counts as seeing them."""
    from utils import announcements as N
    student = _current_student()
    if not student:
        return redirect(url_for('cbt_portal.login'))
    rows = N.for_student(student, 50)
    N.mark_seen(student.id, [a.id for a in rows])
    return render_template('cbt/portal_notices.html', student=student,
                           notices=[N.public(a) for a in rows])


def _student_can_access(student, exam):
    """The exam must be for the student's current class/arm."""
    class_id, arm_id = _student_placement(student.id, _active_term())
    if not class_id or exam.class_id != class_id:
        return False
    if exam.arm_id and exam.arm_id != arm_id:
        return False
    # Branch isolation: an exam stamped to a branch is only for that branch.
    if exam.branch_id and student.branch_id and exam.branch_id != student.branch_id:
        return False
    return True


@cbt_portal_bp.route('/<int:exam_id>/start', methods=['GET', 'POST'])
@cbt_login_required
def start(exam_id):
    student = _current_student()
    exam = db.get_or_404(CBTExam, exam_id)
    if not exam.is_published or not _student_can_access(student, exam):
        flash('This exam is not available for your class.', 'error')
        return redirect(url_for('cbt_portal.home'))
    existing = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=student.id).first()
    if existing and existing.status == 'Submitted':
        return redirect(url_for('cbt_portal.result', exam_id=exam.id))
    state, msg = exam.access_state()
    if state != 'open' and not (existing and existing.status == 'In progress'):
        flash(f'This test is not open right now — {msg}.', 'error')
        return redirect(url_for('cbt_portal.home'))
    if request.method == 'POST':
        pw = (request.form.get('access_password') or '').strip()
        if pw != (exam.access_password or ''):
            flash('Incorrect exam password.', 'error')
            return render_template('cbt/portal_start.html', exam=exam, student=student)
        if not existing:
            existing = CBTAttempt(exam_id=exam.id, student_id=student.id,
                                  started_at=timeutil.now(), total=exam.total_marks,
                                  last_seen=timeutil.now(),
                                  ip_address=(request.headers.get('X-Forwarded-For', request.remote_addr) or '')[:50],
                                  user_agent=(request.headers.get('User-Agent') or '')[:255])
            db.session.add(existing)
            db.session.commit()
            _record_login_event(student, event='start', exam_id=exam.id)
        return redirect(url_for('cbt_portal.take', exam_id=exam.id))
    return render_template('cbt/portal_start.html', exam=exam, student=student)


def _deadline(attempt, exam):
    return attempt.started_at + timedelta(minutes=exam.duration_minutes or 30)


def _past_deadline(attempt, exam):
    """True once the SERVER-authoritative exam time (plus the offline grace) has
    elapsed. Answer/submit writes must stop here: the browser timer is only a
    display — a candidate scripting requests must not be able to keep saving or
    submitting answers after their time is genuinely up."""
    if not attempt.started_at:
        return False                                   # not actually started — don't block
    return timeutil.now() > _deadline(attempt, exam) + timedelta(seconds=OFFLINE_GRACE_SECONDS)


def _finalize(attempt, exam):
    """Grade from saved answers, apply the exam's scaling, mark Submitted."""
    raw_score = 0.0
    raw_total = exam.raw_total
    saved = {a.question_id: a for a in attempt.answers}
    for q in exam.questions.all():
        ans = saved.get(q.id)
        correct = bool(ans and ans.selected_option == q.correct_option)
        if ans:
            ans.is_correct = correct
        if correct:
            raw_score += q.marks or 0
    attempt.raw_score = raw_score
    attempt.raw_total = raw_total
    attempt.total = exam.total_marks
    attempt.score = exam.scale(raw_score)
    attempt.status = 'Submitted'
    attempt.submitted_at = timeutil.now()
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        from flask import current_app
        current_app.logger.exception(
            'CBT grading failed to commit for attempt %s (exam %s)',
            getattr(attempt, 'id', '?'), getattr(exam, 'id', '?'))
        raise   # surface the failure instead of leaving a half-graded attempt
    # Keep the exam's cached analytics fresh — best-effort, worker-side only, so
    # it never runs on a student request.
    try:
        _jobqueue.enqueue('cbt_analytics', {'exam_id': exam.id}, inline_fallback=False)
    except Exception:
        pass


@cbt_portal_bp.route('/<int:exam_id>/take')
@cbt_login_required
def take(exam_id):
    student = _current_student()
    exam = db.get_or_404(CBTExam, exam_id)
    if not _student_can_access(student, exam):
        flash('This exam is not available for your class.', 'error')
        return redirect(url_for('cbt_portal.home'))
    attempt = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=student.id).first()
    if not attempt:
        return redirect(url_for('cbt_portal.start', exam_id=exam.id))
    if attempt.status in ('Submitted', 'Submitting'):
        return redirect(url_for('cbt_portal.result', exam_id=exam.id))
    # Timer already expired while away. Give a grace window first: if the
    # student went offline mid-exam, their latest answers may exist only on
    # their device — rendering the page (at 00:00) lets the browser restore
    # them and submit, instead of grading from stale server-side answers.
    remaining = int((_deadline(attempt, exam) - timeutil.now()).total_seconds())
    if remaining <= -OFFLINE_GRACE_SECONDS:
        _finalize(attempt, exam)
        flash('Time was up — your test was submitted automatically.', 'info')
        return redirect(url_for('cbt_portal.result', exam_id=exam.id))
    remaining = max(remaining, 0)
    questions = exam.questions.order_by(CBTQuestion.order, CBTQuestion.id).all()
    if exam.shuffle:
        random.Random(attempt.id).shuffle(questions)   # stable per attempt
    # Build per-question option lists, shuffled per attempt. Displayed labels
    # always read A, B, C, D top-to-bottom (less confusing), but the *content*
    # is shuffled and each radio carries the option's ORIGINAL letter as its
    # value — so the backend always knows the real option chosen, and grading
    # (selected_option vs correct_option) stays correct.
    from utils.mathjax_content import has_math_markup
    from utils.latex_wrap import normalize as wrap_bare
    qview = []
    show_math = False
    for q in questions:
        opts = [(letter, text) for letter, text in q.options if text]
        if exam.shuffle:
            random.Random(attempt.id * 1009 + q.id).shuffle(opts)
        options = [{'label': 'ABCD'[i], 'value': orig, 'text': wrap_bare(text)}
                   for i, (orig, text) in enumerate(opts)]
        qview.append({'q': q, 'options': options})
        if not show_math and has_math_markup(wrap_bare(q.question_text), *[o['text'] for o in options]):
            show_math = True   # skip MathJax's 1.17MB load for the typical exam without it
    saved = {a.question_id: a.selected_option for a in attempt.answers}
    has_pin = bool((SchoolSettings.get('cbt_supervisor_pin', '') or '').strip())
    # Maths, Physics, Chemistry … get the JAMB-style on-screen calculator, as in
    # Mock JAMB and the study area. It floats on the page, so using it is not
    # "leaving" the test.
    from utils.mock_jamb_sitting import is_calculation_subject
    show_calc = bool(exam.subject and is_calculation_subject(exam.subject.name))
    return render_template('cbt/portal_take.html', exam=exam, student=student,
        qview=qview, attempt=attempt, remaining=remaining, saved=saved,
        max_violations=(exam.violation_limit if exam.violation_limit is not None else 3),
        strict=bool(exam.strict_mode), has_supervisor_pin=has_pin, show_math=show_math,
        show_calc=show_calc)


# Event types that count toward the auto-submit limit (leaving the exam).
_COUNTING_TYPES = {'tab_switch', 'fullscreen_exit'}


@cbt_portal_bp.route('/<int:exam_id>/flag', methods=['POST'])
@cbt_login_required
def flag(exam_id):
    """Log an anti-malpractice event with its type, away-time and any detail."""
    student = _current_student()
    attempt = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=student.id).first()
    if not attempt or attempt.status != 'In progress':
        return jsonify({'ok': False}), 400
    exam = db.session.get(CBTExam, exam_id)
    vtype = (request.form.get('type') or 'tab_switch').strip()[:30]
    away = request.form.get('away', type=int) or 0
    detail = (request.form.get('detail') or '').strip()[:500] or None

    # During a supervisor-authorised pause, log but never count.
    paused = bool(attempt.paused_until and timeutil.now() < attempt.paused_until)
    counts = (vtype in _COUNTING_TYPES) and not paused

    db.session.add(CBTViolation(attempt_id=attempt.id, vtype=vtype, detail=detail,
                                away_seconds=max(away, 0), counted=counts))
    if counts:
        attempt.violations = (attempt.violations or 0) + 1
    attempt.last_seen = timeutil.now()
    db.session.commit()

    limit = exam.violation_limit if exam.violation_limit is not None else 3
    over = counts and bool(limit) and attempt.violations >= limit
    if over:
        _finalize(attempt, exam)   # forced submit
    return jsonify({'ok': True, 'violations': attempt.violations, 'max': limit,
                    'counted': counts, 'paused': paused, 'autosubmit': over})


@cbt_portal_bp.route('/<int:exam_id>/supervisor-unlock', methods=['POST'])
@cbt_login_required
def supervisor_unlock(exam_id):
    """A supervisor enters the PIN to pause lockdown (e.g. to fix the laptop)."""
    student = _current_student()
    attempt = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=student.id).first()
    if not attempt or attempt.status != 'In progress':
        return jsonify({'ok': False}), 400
    from utils.security import login_limiter
    # Throttle PIN guessing — it's a short, school-wide shared secret, so an
    # unlimited client-side check is brute-forceable. Keyed by attempt (not
    # just IP), so one student hammering their own exam can't be masked by a
    # classroom's shared network address resetting a global counter.
    rkey = f'cbt_sup_unlock:{attempt.id}'
    if login_limiter.is_rate_limited(rkey, max_attempts=8, window_minutes=15):
        return jsonify({'ok': False, 'error': 'Too many attempts. Please wait a few minutes.'}), 429
    pin = (request.form.get('pin') or '').strip()
    real = (SchoolSettings.get('cbt_supervisor_pin', '') or '').strip()
    if not real or not hmac.compare_digest(pin, real):
        login_limiter.record_attempt(rkey)
        return jsonify({'ok': False, 'error': 'Wrong supervisor PIN'}), 403
    login_limiter.clear_attempts(rkey)
    minutes = request.form.get('minutes', type=int) or 3
    minutes = max(1, min(minutes, 15))
    from datetime import timedelta
    attempt.paused_until = timeutil.now() + timedelta(minutes=minutes)
    db.session.add(CBTViolation(attempt_id=attempt.id, vtype='resume',
                                detail=f'Supervisor unlock for {minutes} min', counted=False))
    db.session.commit()
    return jsonify({'ok': True, 'minutes': minutes})


@cbt_portal_bp.route('/<int:exam_id>/ping', methods=['POST'])
@cbt_login_required
def ping(exam_id):
    """Heartbeat so admins can spot a disconnected/abandoned attempt."""
    student = _current_student()
    attempt = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=student.id).first()
    if attempt and attempt.status == 'In progress':
        # Coalesce: only persist last_seen at most once per ~25s. Clients ping
        # often (~every 30s); writing on every ping is the main heartbeat write
        # load at scale. The gate lives in Redis when available (so the coalescing
        # holds across all web workers), falling back to a per-process gate.
        from utils import cache
        if cache.should_run(f'cbt:{_tns()}:hb:{attempt.id}', 25):
            attempt.last_seen = timeutil.now()
            db.session.commit()
            _touch_device_session(student, exam_id)
    return jsonify({'ok': True})


@cbt_portal_bp.route('/fingerprint', methods=['POST'])
@cbt_login_required
def fingerprint():
    """Enrich the latest login event with client-side device details (best effort)."""
    student = _current_student()
    if not student:
        return jsonify({'ok': False}), 400
    ev = None
    ev_id = session.get('cbt_login_event')
    if ev_id:
        ev = CBTLoginEvent.query.filter_by(id=ev_id, student_id=student.id).first()
    if not ev:
        ev = (CBTLoginEvent.query.filter_by(student_id=student.id)
              .order_by(CBTLoginEvent.id.desc()).first())
    if not ev:
        return jsonify({'ok': False}), 400

    def _s(key, n):
        return (request.form.get(key) or '').strip()[:n] or None
    ev.screen = _s('screen', 20)
    ev.viewport = _s('viewport', 20)
    ev.timezone = _s('timezone', 60)
    ev.language = _s('language', 40)
    ev.platform = _s('platform', 60)
    # UA Client Hints model (more accurate than the UA string) wins if provided.
    model = _s('model', 80)
    if model:
        ev.device_model = model
    cf = {}
    for col, key in (('latitude', 'lat'), ('longitude', 'lon'), ('geo_accuracy', 'acc')):
        try:
            val = request.form.get(key)
            if val not in (None, ''):
                setattr(ev, col, float(val))
                cf[col] = float(val)
        except (ValueError, TypeError):
            pass
    if model:
        cf['device_model'] = model
    db.session.commit()
    # Also register this as a live device for concurrent-session detection.
    _touch_device_session(student, ev.exam_id, client_fields=cf)
    return jsonify({'ok': True})


@cbt_portal_bp.route('/<int:exam_id>/answer', methods=['POST'])
@cbt_login_required
def answer(exam_id):
    """Autosave a single answer so a refresh / disconnect never loses progress."""
    student = _current_student()
    attempt = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=student.id).first()
    if not attempt or attempt.status == 'Submitted':
        return jsonify({'ok': False}), 400
    exam = db.session.get(CBTExam, exam_id)
    if exam and _past_deadline(attempt, exam):
        _finalize(attempt, exam)                       # time is up — grade & stop accepting
        return jsonify({'ok': False, 'expired': True}), 409
    qid = request.form.get('question_id', type=int)
    sel = (request.form.get('option') or '').strip().upper() or None
    q = CBTQuestion.query.filter_by(id=qid, exam_id=exam_id).first()
    if not q:
        return jsonify({'ok': False}), 400
    ans = CBTAnswer.query.filter_by(attempt_id=attempt.id, question_id=qid).first()
    if not ans:
        ans = CBTAnswer(attempt_id=attempt.id, question_id=qid)
        db.session.add(ans)
    ans.selected_option = sel
    ans.is_correct = (sel == q.correct_option)
    db.session.commit()
    return jsonify({'ok': True})


@cbt_portal_bp.route('/<int:exam_id>/answers', methods=['POST'])
@cbt_login_required
def answers_batch(exam_id):
    """Autosave several answers in ONE request/commit (the scalable autosave path).

    The client batches changes and flushes here periodically; the final submit
    still posts every answer from the form, so a missed batch never loses data.
    Accepts form fields named ``q_<question_id>=<option>``.
    """
    student = _current_student()
    attempt = CBTAttempt.query.filter_by(exam_id=exam_id, student_id=student.id).first()
    if not attempt or attempt.status == 'Submitted':
        return jsonify({'ok': False}), 400
    exam = db.session.get(CBTExam, exam_id)
    if exam and _past_deadline(attempt, exam):
        _finalize(attempt, exam)                       # time is up — grade & stop accepting
        return jsonify({'ok': False, 'expired': True}), 409
    correct = _exam_answer_key(exam_id)
    existing = {a.question_id: a for a in attempt.answers}
    changed = 0
    for key, val in request.form.items():
        if not key.startswith('q_'):
            continue
        try:
            qid = int(key[2:])
        except ValueError:
            continue
        if qid not in correct:
            continue
        sel = (val or '').strip().upper() or None
        ans = existing.get(qid)
        if ans is None:
            ans = CBTAnswer(attempt_id=attempt.id, question_id=qid)
            db.session.add(ans)
            existing[qid] = ans
        ans.selected_option = sel
        ans.is_correct = (sel == correct[qid])
        changed += 1
    if changed:
        db.session.commit()
    return jsonify({'ok': True, 'saved': changed})


@cbt_portal_bp.route('/<int:exam_id>/submit', methods=['POST'])
@cbt_login_required
def submit(exam_id):
    student = _current_student()
    exam = db.get_or_404(CBTExam, exam_id)
    attempt = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=student.id).first()
    if not attempt:
        return redirect(url_for('cbt_portal.home'))
    if attempt.status in ('Submitted', 'Submitting'):
        return redirect(url_for('cbt_portal.result', exam_id=exam.id))
    # Persist any answers posted with the final submit (covers JS-off / last picks)
    # — but ONLY while within the server deadline (+ offline grace). Once time is
    # genuinely up, grade what was saved by the deadline and ignore late picks, so
    # a candidate can't gain extra time by submitting after expiry.
    if not _past_deadline(attempt, exam):
        for q in exam.questions.all():
            if f'q_{q.id}' not in request.form:
                continue
            sel = (request.form.get(f'q_{q.id}') or '').strip().upper() or None
            ans = CBTAnswer.query.filter_by(attempt_id=attempt.id, question_id=q.id).first()
            if not ans:
                ans = CBTAnswer(attempt_id=attempt.id, question_id=q.id)
                db.session.add(ans)
            ans.selected_option = sel
        db.session.flush()
    if _async_grading_enabled():
        # Queue grading so a whole cohort submitting at the deadline doesn't grade
        # synchronously on the web workers. The result page shows a brief
        # "grading…" state and the worker finalises within seconds; if the worker
        # is unreachable, result() self-heals by grading inline after a short grace.
        attempt.status = 'Submitting'
        attempt.submitted_at = timeutil.now()
        db.session.commit()
        _jobqueue.enqueue('cbt_grade', {'attempt_id': attempt.id})
    else:
        _finalize(attempt, exam)
    return redirect(url_for('cbt_portal.result', exam_id=exam.id))


@cbt_portal_bp.route('/<int:exam_id>/result')
@cbt_login_required
def result(exam_id):
    student = _current_student()
    exam = db.get_or_404(CBTExam, exam_id)
    attempt = CBTAttempt.query.filter_by(exam_id=exam.id, student_id=student.id).first()
    if not attempt:
        return redirect(url_for('cbt_portal.home'))
    if attempt.status == 'Submitting':
        # Queued grading in flight. Self-heal: if the worker hasn't finalised
        # within a short grace, grade inline now so a student is never stuck.
        grace = attempt.submitted_at and \
            (timeutil.now() - attempt.submitted_at).total_seconds() > 60
        if grace:
            _finalize(attempt, exam)
        else:
            return render_template('cbt/portal_grading.html', exam=exam, student=student)
    if attempt.status != 'Submitted':
        return redirect(url_for('cbt_portal.home'))
    rows = _review_rows(exam, attempt)
    return render_template('cbt/portal_result.html', exam=exam, student=student,
                           attempt=attempt, rows=rows)
