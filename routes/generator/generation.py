"""generator_bp — generation routes (split from the former routes/generator.py)."""
from routes.generator import *  # noqa: F401,F403


def _level_for_classes(class_ids):
    """The school level to generate under, derived from the classes actually
    selected — not the session's last-viewed level tab. The tab can go stale
    (two tabs open, or switching levels elsewhere after this page loaded)
    and silently applying the wrong level's periods_per_day/day_start would
    reintroduce the exact 'infeasible for no reason' bug this guards
    against. Returns (level, error_message); error_message is set if the
    selection spans more than one level or matches no classes at all."""
    configs = GenClassConfig.query.filter(GenClassConfig.id.in_(class_ids)).all()
    levels = {c.school_level for c in configs}
    if len(levels) > 1:
        return None, 'Selected classes span both JSS and SSS — generate each level separately.'
    if not levels:
        return get_current_level(), None   # fall back only if the classes vanished mid-request
    return levels.pop(), None


def _notify_generation_result(success, *, message, detail='', batch_id=None, category='info'):
    """Bell admins with the outcome of a generation run -- so a failure (or
    its auto-probe diagnosis) isn't lost the moment the flash message is
    missed or the admin navigates away. Best-effort; never breaks the run
    that triggered it."""
    from utils import automations
    if not automations.is_enabled('generation_result'):
        return
    try:
        from utils.notify import notify_branch_admins
        title = 'Timetable generated' if success else 'Timetable generation failed'
        body = message
        if detail:
            # The auto-probe diagnosis especially can run long -- keep the
            # bell body skimmable; the full text is still in the flash.
            body = f'{body} · {detail[:300]}' + ('…' if len(detail) > 300 else '')
        url = (url_for('generator.view_results', batch_id=batch_id) if (success and batch_id)
              else url_for('generator.generate_page'))
        notify_branch_admins(title, body=body, url=url, branch_id=gen_bid(), category=category)
    except Exception:
        pass


def _assignments_back():
    """Back to the assignments page on the class the user was working in."""
    cid = request.form.get('return_class', type=int) or request.form.get('class_config_id', type=int)
    return redirect(url_for('generator.teacher_assignments', **({'class': cid} if cid else {})))


@generator_bp.route('/assignments')
@login_required
def teacher_assignments():
    level = get_current_level()
    classes = GenClassConfig.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenClassConfig.class_name).all()
    teachers = GenTeacher.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenTeacher.name).all()
    
    # Get subjects for this level
    subjects = GenSubject.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenSubject.name).all()
    
    from sqlalchemy.orm import contains_eager, joinedload

    assignments_by_class = {}
    for cc in classes:
        assignments_by_class[cc.id] = (GenTeacherAssignment.query
            .filter_by(class_config_id=cc.id, is_active=True)
            .join(GenSubject, GenTeacherAssignment.subject_id == GenSubject.id)
            .options(contains_eager(GenTeacherAssignment.subject), joinedload(GenTeacherAssignment.teacher))
            .order_by(GenSubject.name)
            .all())

    # Per class: one row per subject it takes (or already has a teacher for),
    # one cell per arm with whoever teaches it there. A cell with nobody is a
    # gap the generator can't fill; two different teachers is a conflict --
    # the generator would silently use only one of them.
    need = _required_periods(level)
    subj_by_id = {s.id: s for s in subjects}
    grids, gaps_total, clash_total, cells_total = {}, 0, 0, 0
    for cc in classes:
        arms = cc.arm_list or ['']
        rows = {}
        for arm in arms:
            for sid, periods in need.get((cc.class_name, arm), {}).items():
                rows.setdefault(sid, {})[arm] = periods
        for a in assignments_by_class[cc.id]:
            rows.setdefault(a.subject_id, {})
        out, gaps, clashes = [], 0, 0
        own = {a.subject_id: a.subject for a in assignments_by_class[cc.id]}
        for sid, per_arm in rows.items():
            subj = subj_by_id.get(sid) or own.get(sid)   # keep a since-deactivated subject removable
            if not subj:
                continue
            cells = []
            for arm in arms:
                who = [a for a in assignments_by_class[cc.id]
                       if a.subject_id == sid and (a.arm_name is None or a.arm_name == arm)]
                taken = arm in per_arm
                state = ('clash' if len({a.teacher_id for a in who}) > 1 else 'ok' if who
                         else 'gap' if taken else 'none')
                gaps += state == 'gap'
                clashes += state == 'clash'
                cells_total += taken
                cells.append({'arm': arm, 'who': who, 'state': state, 'periods': per_arm.get(arm)})
            out.append({'subject': subj, 'cells': cells,
                        'periods': max([p for p in per_arm.values() if p] or [0])})
        out.sort(key=lambda r: r['subject'].name.lower())
        grids[cc.id] = {'arms': arms, 'rows': out, 'gaps': gaps, 'clashes': clashes}
        gaps_total += gaps
        clash_total += clashes

    # Each teacher's planned weekly load, to pick someone with room to spare.
    # (Worked out from the same period rules as the reports, so a subject
    # with only its general periods set still counts.)
    load = {}
    for cc in classes:
        for a in assignments_by_class[cc.id]:
            for arm in ([a.arm_name] if a.arm_name else (cc.arm_list or [''])):
                load[a.teacher_id] = load.get(a.teacher_id, 0) + (need.get((cc.class_name, arm), {}).get(a.subject_id) or 0)
    teacher_subjects = {}
    for ts in GenTeacherSubject.query.filter(GenTeacherSubject.teacher_id.in_([t.id for t in teachers] or [-1])).all():
        teacher_subjects.setdefault(ts.teacher_id, []).append(ts.subject_id)
    current = request.args.get('class', type=int)
    if current not in grids:
        current = next((c.id for c in classes if grids[c.id]['gaps'] or grids[c.id]['clashes']),
                       classes[0].id if classes else None)
    return render_template('generator/teacher_assignments.html',
        classes=classes, teachers=teachers, subjects=subjects,
        assignments_by_class=assignments_by_class, level=level,
        grids=grids, gaps_total=gaps_total, clash_total=clash_total, cells_total=cells_total,
        load=load, current_class=current, teacher_subjects=teacher_subjects
    )


def _sync_class_subject_teacher(teacher, subject, class_config, arm_name):
    """Mirror a generator teacher assignment into the main academic
    ClassSubject.teacher_name for the active term, so the teacher shown on
    /subjects/class-subjects for this class/subject/arm matches what was just
    set on the generator's Teacher Assignments page. Best-effort: silently
    does nothing if there's no active term, or no matching class/subject on
    the academic side to attach it to (a generator-only setup not yet wired
    to real classes/subjects) — never blocks the generator assignment itself."""
    from models import SchoolClass, ClassArm, ClassSubject
    from utils.helpers import get_active_term
    import re as _re

    def norm(s):
        return _re.sub(r'[^a-z0-9]', '', (s or '').lower())

    term = get_active_term()
    if not term:
        return

    sc = SchoolClass.query.filter(
        db.func.lower(SchoolClass.name) == (class_config.class_name or '').lower()).first()
    if not sc:
        return

    subj = None
    target = norm(subject.name)
    for candidate in Subject.query.filter_by(is_active=True).all():
        if norm(candidate.name) == target or (candidate.short_name and norm(candidate.short_name) == target):
            subj = candidate
            break
    if not subj:
        return

    arm_id = None
    if arm_name:
        arm = ClassArm.query.filter(db.func.lower(ClassArm.name) == arm_name.lower()).first()
        if not arm:
            return   # named an arm that doesn't exist on the academic side — don't guess
        arm_id = arm.id

    existing = ClassSubject.query.filter_by(
        subject_id=subj.id, class_id=sc.id, arm_id=arm_id, term_id=term.id).first()
    if existing:
        existing.teacher_name = teacher.name
        existing.is_active = True
    else:
        db.session.add(ClassSubject(subject_id=subj.id, class_id=sc.id, arm_id=arm_id,
                                    term_id=term.id, teacher_name=teacher.name, is_active=True))


@generator_bp.route('/assignments/add', methods=['POST'])
@login_required
def add_teacher_assignment():
    try:
        teacher_id = request.form.get('teacher_id', type=int)
        subject_id = request.form.get('subject_id', type=int)
        class_config_id = request.form.get('class_config_id', type=int)
        # One or more specific arms, or none at all for "all arms" (arm_name=None).
        arm_names = list(dict.fromkeys(a.strip() for a in request.form.getlist('arm_names[]') if a.strip()))

        if not all([teacher_id, subject_id, class_config_id]):
            flash('Teacher, subject, and class are required.', 'error')
            return _assignments_back()

        teacher = db.session.get(GenTeacher, teacher_id)
        subject = db.session.get(GenSubject, subject_id)
        class_config = db.session.get(GenClassConfig, class_config_id)

        # Empty selection means "All Arms" — a single assignment with
        # arm_name=None, same as before. One or more selected arms means one
        # assignment per arm, so the teacher is assigned to each of them.
        targets = arm_names if arm_names else [None]

        added, skipped = 0, 0
        for arm_name in targets:
            # Match on the full unique key regardless of is_active — the DB
            # constraint doesn't care whether a row is "removed", so a
            # previously soft-deleted assignment for this exact combo must be
            # reactivated in place, not inserted as a second row (that's a
            # duplicate-key error, not a fresh insert).
            existing = GenTeacherAssignment.query.filter_by(
                teacher_id=teacher_id, subject_id=subject_id,
                class_config_id=class_config_id, arm_name=arm_name
            ).first()
            if existing:
                if existing.is_active:
                    skipped += 1
                    continue
                existing.is_active = True
            else:
                db.session.add(GenTeacherAssignment(
                    teacher_id=teacher_id, subject_id=subject_id,
                    class_config_id=class_config_id, arm_name=arm_name, branch_id=gen_bid()
                ))
            if teacher and subject and class_config:
                _sync_class_subject_teacher(teacher, subject, class_config, arm_name)
            added += 1

        db.session.commit()
        if added and skipped:
            flash(f'{added} assignment(s) added, {skipped} already existed.', 'success')
        elif added:
            flash(f'{added} assignment(s) added!' if added > 1 else 'Teacher assignment added!', 'success')
        else:
            flash('Assignment(s) already exist.', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return _assignments_back()


@generator_bp.route('/assignments/<int:assignment_id>/delete', methods=['POST'])
@login_required
def delete_teacher_assignment(assignment_id):
    assignment = gen_owned_or_404(GenTeacherAssignment, assignment_id)
    try:
        assignment.is_active = False
        db.session.commit()
        flash('Assignment removed.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return _assignments_back()


@generator_bp.route('/assignments/bulk-delete', methods=['POST'])
@login_required
def bulk_delete_teacher_assignments():
    from utils.branch_scope import can_access_branch

    ids = [int(v) for v in request.form.getlist('assignment_ids[]') if v.isdigit()]
    if not ids:
        flash('No assignments selected.', 'error')
        return _assignments_back()
    try:
        # Skip (rather than 404/403 the whole batch on) any id the current
        # user can't touch — a stale checkbox from a branch switch mid-page
        # shouldn't block removing the rest of a valid selection.
        assignments = GenTeacherAssignment.query.filter(
            GenTeacherAssignment.id.in_(ids)).all()
        removed = skipped = 0
        for a in assignments:
            if not can_access_branch(a.branch_id):
                skipped += 1
                continue
            a.is_active = False
            removed += 1
        db.session.commit()
        if removed and skipped:
            flash(f'{removed} assignment(s) removed, {skipped} skipped (not accessible).', 'success')
        elif removed:
            flash(f'{removed} assignment(s) removed.', 'success')
        else:
            flash('No assignments were removed.', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return _assignments_back()


@generator_bp.route('/generate')
@login_required
def generate_page():
    level = get_current_level()
    classes = GenClassConfig.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenClassConfig.class_name).all()
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).all()}
    
    # Validation. Each issue carries a fix action (url + button label) so the
    # generate page can guide the user straight to what's missing.
    issues = []
    if GenTeacher.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).count() == 0:
        issues.append({'type': 'error', 'msg': 'No teachers added yet',
                       'hint': 'Add the teachers who will be timetabled for this branch.',
                       'url': url_for('generator.teachers_list'), 'cta': 'Add teachers'})
    if GenSubjectConfig.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).count() == 0:
        issues.append({'type': 'error', 'msg': 'No subjects configured',
                       'hint': 'Set up the subjects and their weekly periods.',
                       'url': url_for('generator.subjects_config'), 'cta': 'Configure subjects'})
    if not classes:
        issues.append({'type': 'error', 'msg': 'No classes configured',
                       'hint': 'Define the classes and arms to generate timetables for.',
                       'url': url_for('generator.classes_config'), 'cta': 'Add classes'})

    # Check for assignments
    assignment_count = GenTeacherAssignment.query.join(GenClassConfig).filter(
        GenTeacherAssignment.is_active == True,
        GenTeacherAssignment.branch_id == gen_bid(),
        GenClassConfig.school_level == level
    ).count()
    if assignment_count == 0:
        issues.append({'type': 'error', 'msg': 'No teacher assignments',
                       'hint': 'Assign teachers to the subjects they teach in each class.',
                       'url': url_for('generator.teacher_assignments'), 'cta': 'Assign teachers'})

    # Check subjects without teachers
    for config in GenSubjectConfig.query.filter_by(is_active=True, school_level=level, category='core', branch_id=gen_bid()).all():
        if not GenTeacherAssignment.query.join(GenClassConfig).filter(
            GenTeacherAssignment.subject_id == config.subject_id,
            GenTeacherAssignment.is_active == True,
            GenTeacherAssignment.branch_id == gen_bid(),
            GenClassConfig.school_level == level
        ).first():
            subj_name = config.subject.name if config.subject else f'Subject {config.subject_id}'
            issues.append({'type': 'warning', 'msg': f'{subj_name} has no teacher',
                           'hint': 'A core subject with no one assigned to teach it.',
                           'url': url_for('generator.teacher_assignments'), 'cta': 'Assign'})
    
    # Solver time choices: never offer more than the server actually allows
    # (runs are clamped to SOLVER_MAX_SECONDS so they can't outlive a worker).
    from config import Config
    cap = int(getattr(Config, 'SOLVER_MAX_SECONDS', 90))

    def _label(sec):
        if sec < 60:
            return f'{sec} sec'
        m, r = divmod(sec, 60)
        return f'{m} min' + (f' {r} s' if r else '')
    limits = sorted({x for x in (30, 60, cap) if 5 <= x <= cap})
    time_limits = [{'value': x, 'label': _label(x), 'best': x == cap} for x in limits]

    return render_template('generator/generate.html',
        time_limits=time_limits, solver_cap=cap, solver_cap_label=_label(cap),
        classes=classes, rules=rules, issues=issues[:15], level=level,
        teachers_count=GenTeacher.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).count(),
        subjects_count=GenSubjectConfig.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).count(),
        assignments_count=assignment_count
    )


@generator_bp.route('/generate/run', methods=['POST'])
@login_required
@timetable_generate_required
def run_generation():
    """Generate timetable using global scheduling approach"""
    # The chosen engine must come from the submitted form field, not from which URL
    # the client JS happened to post to. If JS didn't swap the form action (stale
    # service-worker cache, a JS error, CSP) the form posts here with method=ortools
    # selected — honour it server-side instead of silently running the fast method.
    if request.form.get('method') == 'ortools':
        return run_ortools_generation()
    try:
        class_ids = [int(x) for x in request.form.getlist('class_ids[]') if x]
        if not class_ids:
            flash('Select at least one class.', 'error')
            return redirect(url_for('generator.generate_page'))

        level, level_err = _level_for_classes(class_ids)
        if level_err:
            flash(level_err, 'error')
            return redirect(url_for('generator.generate_page'))

        rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).all()}
        periods_per_day = int(rules.get('periods_per_day', 8))
        break_after = int(rules.get('break_after_period', 5))
        
        # Use global generation
        from routes.generator_global import run_global_generation
        
        result = run_global_generation(class_ids, periods_per_day, break_after, num_attempts=25)
        
        # Save results
        batch_id = str(uuid.uuid4())[:8]
        
        # NOTE: previous batches are intentionally kept (each generation is its
        # own saved batch under a new batch_id), so a timetable already in use is
        # never wiped by a regeneration and can always be re-applied.

        # Save new results
        for (class_name, arm), days in result['timetables'].items():
            for day, periods in days.items():
                for period, entry in periods.items():
                    if entry:
                        db.session.add(GenTimetableResult(
                            batch_id=batch_id,
                            branch_id=gen_bid(),
                            school_level=level,
                            class_name=class_name,
                            arm_name=arm,
                            day_of_week=day,
                            period_number=period,
                            subject_id=entry.get('subject_id'),
                            teacher_id=entry.get('teacher_id'),
                            is_double_period=entry.get('is_double', False)
                        ))
        
        db.session.commit()
        
        empty = result['empty_count']
        total = result['total_slots']
        filled_pct = ((total - empty) / total) * 100 if total > 0 else 0
        
        if empty > 0:
            msg = f'Generated {len(result["class_arms"])} timetables. {empty} empty slots ({filled_pct:.1f}% filled).'
            flash(msg, 'warning')
            _notify_generation_result(True, message=msg, batch_id=batch_id, category='warning')
        else:
            msg = f'Successfully generated {len(result["class_arms"])} timetables with 100% slots filled!'
            flash(msg, 'success')
            _notify_generation_result(True, message=msg, batch_id=batch_id, category='success')

        return redirect(url_for('generator.view_results', batch_id=batch_id))

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        flash(f'Error: {str(e)}', 'error')
        _notify_generation_result(False, message=f'Error: {e}', category='error')
        return redirect(url_for('generator.generate_page'))


@generator_bp.route('/generate/ortools', methods=['POST'])
@login_required
@timetable_generate_required
def run_ortools_generation():
    """Generate timetable using OR-Tools constraint programming solver (optimal)"""
    try:
        class_ids = [int(x) for x in request.form.getlist('class_ids[]') if x]
        if not class_ids:
            flash('Select at least one class.', 'error')
            return redirect(url_for('generator.generate_page'))

        level, level_err = _level_for_classes(class_ids)
        if level_err:
            flash(level_err, 'error')
            return redirect(url_for('generator.generate_page'))

        # Check if OR-Tools is available
        from routes.generator_ortools import check_ortools_available, generate_with_ortools, save_ortools_result
        
        if not check_ortools_available():
            flash('OR-Tools not installed. Run: pip install ortools --break-system-packages', 'error')
            return redirect(url_for('generator.generate_page'))
        
        rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(
            is_active=True, school_level=level, branch_id=gen_bid()).all()}
        periods_per_day = int(rules.get('periods_per_day', 8))
        
        # Get time limit from form, but clamp to the configured ceiling so a
        # solve can't outrun the gunicorn worker timeout and stall the app.
        from config import Config
        _cap = getattr(Config, 'SOLVER_MAX_SECONDS', 90)
        time_limit = max(5, min(int(request.form.get('time_limit', _cap)), _cap))
        
        # Run OR-Tools solver
        # Get break_after from rules
        break_after = int(rules.get('break_after_period', 5))
        first_period_no_repeat = rules.get('first_period_no_repeat', 'true') == 'true'
        day_separation_default_enabled = rules.get('day_separation_enabled', 'true') == 'true'
        day_separation_default_day_a = int(rules.get('day_separation_day_a', 0))
        day_separation_default_day_b = int(rules.get('day_separation_day_b', 4))
        day_sep_auto_probe = rules.get('day_separation_auto_probe', 'true') == 'true'

        # Run OR-Tools solver
        result = generate_with_ortools(class_ids, periods_per_day, time_limit, break_after,
                                       first_period_no_repeat=first_period_no_repeat,
                                       day_separation_default_enabled=day_separation_default_enabled,
                                       day_separation_default_day_a=day_separation_default_day_a,
                                       day_separation_default_day_b=day_separation_default_day_b,
                                       day_sep_auto_probe=day_sep_auto_probe)
        
        if not result['success']:
            detail = ' '.join(result.get('reasons') or [])
            flash(f'Generation failed: {result["message"]}' + (f' {detail}' if detail else ''), 'error')
            _notify_generation_result(False, message=result['message'], detail=detail, category='error')
            return redirect(url_for('generator.generate_page'))

        # Save results
        batch_id = save_ortools_result(result, level)

        empty = result['empty_count']
        assigned = result['assigned_count']
        total = result['total_requirements']
        total_slots = len(result['class_arms']) * periods_per_day * 5
        filled_pct = ((total_slots - empty) / total_slots) * 100 if total_slots > 0 else 0

        if empty > 0:
            msg = f'OR-Tools: Assigned {assigned}/{total} requirements. {empty} empty slots ({filled_pct:.1f}% filled).'
            flash(msg, 'warning')
            _notify_generation_result(True, message=msg, batch_id=batch_id, category='warning')
        else:
            msg = f'OR-Tools: Perfect! Assigned all {assigned} requirements with 100% slots filled!'
            flash(msg, 'success')
            _notify_generation_result(True, message=msg, batch_id=batch_id, category='success')

        return redirect(url_for('generator.view_results', batch_id=batch_id))
        
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        flash(f'Error: {str(e)}', 'error')
        _notify_generation_result(False, message=f'Error: {e}', category='error')
        return redirect(url_for('generator.generate_page'))


@generator_bp.route('/results')
@login_required
def results_list():
    level = get_current_level()
    batches = db.session.query(
        GenTimetableResult.batch_id,
        db.func.min(GenTimetableResult.generated_at).label('generated_at'),
        db.func.count(db.distinct(GenTimetableResult.class_name + GenTimetableResult.arm_name)).label('class_count')
    ).filter(GenTimetableResult.school_level == level, GenTimetableResult.branch_id == gen_bid()).group_by(GenTimetableResult.batch_id).order_by(db.desc('generated_at')).all()
    from models import ActiveTimetableBatch
    from utils.branch_scope import viewing_branch_id
    from utils.access_control import can_generate_timetable
    active_batch_id = ActiveTimetableBatch.active_batch_id(viewing_branch_id(), level)
    return render_template('generator/results_list.html', batches=batches, level=level,
                           active_batch_id=active_batch_id, can_publish=can_generate_timetable())


@generator_bp.route('/results/<batch_id>')
@login_required
def view_results(batch_id):
    level = get_current_level()
    from sqlalchemy.orm import joinedload
    results = (GenTimetableResult.query
               .filter_by(batch_id=batch_id, school_level=level, branch_id=gen_bid())
               .options(joinedload(GenTimetableResult.subject), joinedload(GenTimetableResult.teacher))
               .all())
    if not results:
        flash('No results found.', 'error')
        return redirect(url_for('generator.results_list'))
    
    timetables = {}
    for r in results:
        key = f"{r.class_name}_{r.arm_name}"
        if key not in timetables:
            timetables[key] = {'class_name': r.class_name, 'arm_name': r.arm_name, 'grid': {d: {} for d in range(5)}}
        timetables[key]['grid'][r.day_of_week][r.period_number] = r
    
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).all()}
    
    return render_template('generator/view_results.html',
        batch_id=batch_id, timetables=dict(sorted(timetables.items())),
        periods_per_day=int(rules.get('periods_per_day', 8)),
        break_after_period=int(rules.get('break_after_period', 4)),
        days=DAYS_OF_WEEK, level=level
    )


@generator_bp.route('/results/<batch_id>/apply', methods=['POST'])
@timetable_generate_required
def apply_results(batch_id):
    """Publish a generated batch into the per-class timetables for the active term."""
    applied, msg, cat = _apply_batch(batch_id)
    flash(msg, cat)
    return redirect(url_for('generator.view_results', batch_id=batch_id))


@generator_bp.route('/results/<batch_id>/set-in-use', methods=['POST'])
@timetable_generate_required
def set_in_use(batch_id):
    """Publish a batch live AND mark it the timetable currently 'in use' for this
    branch + school level (one in-use batch per branch/level)."""
    from models import ActiveTimetableBatch
    from utils.branch_scope import viewing_branch_id
    from utils.access_control import get_current_user
    applied, msg, cat = _apply_batch(batch_id)
    if applied:
        user = get_current_user()
        ActiveTimetableBatch.set_active(viewing_branch_id(), get_current_level(),
                                        batch_id, user.id if user else None)
        db.session.commit()
    flash(msg, cat)
    return redirect(url_for('generator.results_list'))


@generator_bp.route('/results/<batch_id>/edit/<class_name>/<arm_name>')
@login_required
def edit_timetable(batch_id, class_name, arm_name):
    level = get_current_level()
    results = GenTimetableResult.query.filter_by(batch_id=batch_id, class_name=class_name, arm_name=arm_name, school_level=level, branch_id=gen_bid()).all()
    grid = {d: {} for d in range(5)}
    for r in results:
        grid[r.day_of_week][r.period_number] = r
    
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).all()}
    
    # Get subjects for this level
    subjects = GenSubject.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenSubject.name).all()
    
    teachers = GenTeacher.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenTeacher.name).all()
    
    return render_template('generator/edit_timetable.html',
        batch_id=batch_id, class_name=class_name, arm_name=arm_name, grid=grid,
        periods_per_day=int(rules.get('periods_per_day', 8)),
        break_after_period=int(rules.get('break_after_period', 4)),
        days=DAYS_OF_WEEK, subjects=subjects, teachers=teachers, level=level
    )


@generator_bp.route('/results/<batch_id>/edit/<class_name>/<arm_name>/save', methods=['POST'])
@login_required
def save_timetable_edit(batch_id, class_name, arm_name):
    level = get_current_level()
    try:
        rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).all()}
        periods_per_day = int(rules.get('periods_per_day', 8))
        break_after = int(rules.get('break_after_period', 4))
        
        for day in range(5):
            for period in range(1, periods_per_day + 1):
                # The break comes AFTER period `break_after`; that period is a
                # normal lesson (the form shows it and generation fills it).
                subject_id = request.form.get(f'subject_{day}_{period}', type=int)
                teacher_id = request.form.get(f'teacher_{day}_{period}', type=int)
                is_locked = request.form.get(f'locked_{day}_{period}') == 'on'
                
                existing = GenTimetableResult.query.filter_by(
                    batch_id=batch_id, class_name=class_name, arm_name=arm_name,
                    day_of_week=day, period_number=period, school_level=level, branch_id=gen_bid()
                ).first()
                
                if subject_id:
                    if existing:
                        existing.subject_id = subject_id
                        existing.teacher_id = teacher_id
                        existing.is_locked = is_locked
                    else:
                        db.session.add(GenTimetableResult(
                            batch_id=batch_id, branch_id=gen_bid(), class_name=class_name, arm_name=arm_name,
                            day_of_week=day, period_number=period, school_level=level,
                            subject_id=subject_id, teacher_id=teacher_id, is_locked=is_locked
                        ))
                elif existing:
                    db.session.delete(existing)
        
        db.session.commit()
        flash('Timetable updated!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('generator.view_results', batch_id=batch_id))


@generator_bp.route('/results/<batch_id>/delete', methods=['POST'])
@login_required
def delete_results(batch_id):
    try:
        GenTimetableResult.query.filter_by(batch_id=batch_id, branch_id=gen_bid()).delete()
        db.session.commit()
        flash('Deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('generator.results_list'))


@generator_bp.route('/results/bulk-delete', methods=['POST'])
@login_required
def bulk_delete_results():
    """Delete every selected generated-timetable batch at once — same effect
    as the single-batch delete above, just for however many were checked on
    the results list. Only removes this branch's own GenTimetableResult rows
    for those batches; a batch already published (applied/set-in-use) is
    unaffected in the actual per-class timetables, which were copied out
    separately and don't live in this table."""
    batch_ids = [b for b in request.form.getlist('batch_ids[]') if b]
    if not batch_ids:
        flash('Select at least one timetable.', 'error')
        return redirect(url_for('generator.results_list'))

    try:
        deleted = GenTimetableResult.query.filter(
            GenTimetableResult.batch_id.in_(batch_ids), GenTimetableResult.branch_id == gen_bid()
        ).delete(synchronize_session=False)
        db.session.commit()
        flash(f'Deleted {len(batch_ids)} timetable(s).' if deleted else 'Nothing to delete.',
              'success' if deleted else 'error')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('generator.results_list'))


@generator_bp.route('/reports')
@login_required
def reports_index():
    """Reports for a specific timetable batch — passed through from wherever
    the user was (e.g. 'Reports' on a results page), so links here always
    point at what was actually being viewed, not just whatever generated
    most recently. Falls back to the latest batch for the current level tab
    only when landing here with no batch in context at all."""
    batch_id = (request.args.get('batch_id') or '').strip()
    if not batch_id:
        from models import ActiveTimetableBatch
        from utils.branch_scope import viewing_branch_id
        batch_id = ActiveTimetableBatch.active_batch_id(viewing_branch_id(), get_current_level())
        if not batch_id:
            latest = (GenTimetableResult.query.filter_by(branch_id=gen_bid(), school_level=get_current_level())
                      .order_by(GenTimetableResult.generated_at.desc()).first())
            batch_id = latest.batch_id if latest else None
    if not batch_id:
        return render_template('generator/reports_index.html', batch=None, meta=None, active_report='home')
    return _report_page('generator/reports_index.html', batch_id, 'home', batch=True)


def _period_count_data(batch_id):
    """(counts, configs, subjects) for the period-count report — shared by
    the HTML page and its image/PDF exports so all three show the same
    numbers. counts: {"Class Arm": {subject_id: actual_count}}."""
    results = GenTimetableResult.query.filter_by(batch_id=batch_id, branch_id=gen_bid()).all()
    counts = {}
    for r in results:
        key = f"{r.class_name} {r.arm_name}"
        if key not in counts:
            counts[key] = {}
        if r.subject_id:
            counts[key][r.subject_id] = counts[key].get(r.subject_id, 0) + 1

    level = get_current_level()
    configs = {c.subject_id: c for c in GenSubjectConfig.query.filter_by(school_level=level, branch_id=gen_bid()).all()}
    subjects = GenSubject.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenSubject.name).all()
    return counts, configs, subjects


def _batch_meta(batch_id):
    """Header facts for a batch: when it was generated, its level, how many
    class-arms it covers, and every batch in this branch for the picker."""
    rows = (db.session.query(GenTimetableResult.class_name, GenTimetableResult.arm_name,
                             GenTimetableResult.school_level, GenTimetableResult.generated_at)
            .filter_by(batch_id=batch_id, branch_id=gen_bid()).distinct().all())
    batches = (db.session.query(GenTimetableResult.batch_id,
                                db.func.min(GenTimetableResult.generated_at).label('generated_at'))
               .filter(GenTimetableResult.branch_id == gen_bid())
               .group_by(GenTimetableResult.batch_id).order_by(db.desc('generated_at')).all())
    return {
        'batch_id': batch_id,
        'generated_at': min((r.generated_at for r in rows if r.generated_at), default=None),
        'level': rows[0].school_level if rows else get_current_level(),
        'arms': len({(r.class_name, r.arm_name) for r in rows}),
        'batches': batches,
    }


def _required_periods(level):
    """{(class_name, arm_name): {subject_id: periods}} -- how many periods a
    week each class-arm should get per subject, resolved the same way the
    Fast generator does: class-stream > stream > per-class > the subject's
    general setting, skipping anything switched off for that class."""
    from collections import defaultdict
    bid = gen_bid()
    classes = GenClassConfig.query.filter_by(is_active=True, school_level=level, branch_id=bid).all()
    ids = [c.id for c in classes] or [-1]
    general = {c.subject_id: c for c in GenSubjectConfig.query.filter_by(
        is_active=True, school_level=level, branch_id=bid).all()}
    per_class = defaultdict(dict)
    for c in GenClassSubjectConfig.query.filter(GenClassSubjectConfig.class_config_id.in_(ids),
                                                GenClassSubjectConfig.is_active == True).all():
        per_class[c.class_config_id][c.subject_id] = c
    arm_stream = {(a.class_config_id, a.arm_name): a.stream_id
                  for a in GenClassArmStream.query.filter(GenClassArmStream.class_config_id.in_(ids)).all()}
    stream_ids = {v for v in arm_stream.values() if v} or {-1}
    stream_subj = defaultdict(dict)
    for ss in GenStreamSubject.query.filter(GenStreamSubject.stream_id.in_(stream_ids)).all():
        stream_subj[ss.stream_id][ss.subject_id] = ss
    class_stream = defaultdict(dict)
    for css in GenClassStreamSubject.query.filter(GenClassStreamSubject.class_config_id.in_(ids),
                                                  GenClassStreamSubject.stream_id.in_(stream_ids)).all():
        class_stream[(css.class_config_id, css.stream_id)][css.subject_id] = css

    out = {}
    for cc in classes:
        own = per_class.get(cc.id, {})
        for arm in cc.arm_list:
            need = {}
            sid_stream = arm_stream.get((cc.id, arm)) if cc.has_streams else None
            if sid_stream:
                for subject_id, ss in stream_subj.get(sid_stream, {}).items():
                    ccfg, css = own.get(subject_id), class_stream.get((cc.id, sid_stream), {}).get(subject_id)
                    if (ccfg and not ccfg.is_enabled) or (css and not css.is_enabled):
                        continue
                    if css and css.periods_per_week is not None:
                        need[subject_id] = css.periods_per_week
                    elif ss.periods_per_week is not None:
                        need[subject_id] = ss.periods_per_week
                    elif ccfg:
                        need[subject_id] = ccfg.periods_per_week
                    elif subject_id in general:
                        need[subject_id] = general[subject_id].periods_per_week
            else:
                for subject_id in set(general) | set(own):
                    ccfg = own.get(subject_id)
                    if ccfg and not ccfg.is_enabled:
                        continue
                    need[subject_id] = ccfg.periods_per_week if ccfg else general[subject_id].periods_per_week
            out[(cc.class_name, arm)] = {k: v for k, v in need.items() if v}
    return out


def _period_check(batch_id):
    """Planned vs required periods for every class-arm in a batch. Returns
    {'subjects': [GenSubject...], 'arms': [{'class', 'arm', 'cells':
    {subject_id: (got, need)}, 'off': n}], 'off': total mismatched cells}."""
    results = GenTimetableResult.query.filter_by(batch_id=batch_id, branch_id=gen_bid()).all()
    level = results[0].school_level if results else get_current_level()
    got = {}
    for r in results:
        cell = got.setdefault((r.class_name, r.arm_name), {})
        if r.subject_id:
            cell[r.subject_id] = cell.get(r.subject_id, 0) + 1
    need = _required_periods(level)
    used = set()
    arms = []
    for key in sorted(got):
        want = need.get(key, {})
        cells = {}
        for sid in set(got[key]) | set(want):
            cells[sid] = (got[key].get(sid, 0), want.get(sid, 0))
            used.add(sid)
        off = sum(1 for g, n in cells.values() if g != n)
        arms.append({'class': key[0], 'arm': key[1], 'cells': cells, 'off': off})
    subjects = sorted(GenSubject.query.filter(GenSubject.id.in_(used or {-1})).all(), key=lambda s: s.name.lower())
    return {'subjects': subjects, 'arms': arms, 'off': sum(a['off'] for a in arms)}


def _clashes(batch_id):
    """Every slot where one teacher is booked into two or more classes."""
    from sqlalchemy.orm import joinedload
    results = (GenTimetableResult.query.filter_by(batch_id=batch_id, branch_id=gen_bid())
               .options(joinedload(GenTimetableResult.subject)).all())
    slots = {}
    for r in results:
        if r.teacher_id:
            slots.setdefault(r.teacher_id, {}).setdefault((r.day_of_week, r.period_number), []).append({
                'class': f"{r.class_name} {r.arm_name}", 'class_name': r.class_name, 'arm_name': r.arm_name,
                'subject': r.subject.name if r.subject else '-'})
    teachers = {t.id: t for t in GenTeacher.query.filter(GenTeacher.id.in_(list(slots) or [-1])).all()}
    out = []
    for tid, by_slot in slots.items():
        for (day, period), entries in sorted(by_slot.items()):
            if len(entries) > 1:
                out.append({'teacher': teachers.get(tid), 'day': DAYS_OF_WEEK[day], 'day_index': day,
                            'period': period, 'entries': entries})
    out.sort(key=lambda c: ((c['teacher'].name if c['teacher'] else ''), c['day_index'], c['period']))
    return out


def _report_overview(batch_id):
    """The headline number for each report, shown on the overview and as
    badges on the report tabs."""
    workload = _teacher_workload(batch_id)
    rows, _ = _unassigned_rows(batch_id)
    return {
        'periods_off': _period_check(batch_id)['off'],
        'overloaded': sum(1 for w in workload.values()
                          if w['teacher'].max_periods_per_week and w['total'] > w['teacher'].max_periods_per_week),
        'teachers': len(workload),
        'clashes': len(_clashes(batch_id)),
        'empty': sum(r['total'] for r in rows),
    }


def _report_page(template, batch_id, active, **ctx):
    meta = _batch_meta(batch_id)
    if not meta['arms']:
        flash('That timetable batch was not found.', 'error')
        return redirect(url_for('generator.results_list'))
    return render_template(template, batch_id=batch_id, meta=meta, active_report=active,
                           overview=_report_overview(batch_id), **ctx)


@generator_bp.route('/reports/period-count/<batch_id>')
@login_required
def period_count_report(batch_id):
    return _report_page('generator/report_period_count.html', batch_id, 'periods',
                        check=_period_check(batch_id))


def _periods_for_arm(cc, arm_name, subject_id, global_subject_configs, class_subject_configs,
                     arm_stream, stream_subjects, class_stream_subject_configs):
    """Periods/week a subject counts for in one specific class-arm — same
    resolution order generate_with_ortools() uses (class-stream override >
    stream default > per-class config > global config), so this report's
    numbers always match what generation would actually schedule. None if
    the subject isn't actually configured/enabled for this arm at all."""
    class_cfg = class_subject_configs.get(cc.id, {}).get(subject_id)
    stream_id = arm_stream.get((cc.id, arm_name)) if cc.has_streams else None
    if stream_id:
        ss = stream_subjects.get(stream_id, {}).get(subject_id)
        if not ss:
            return None
        if class_cfg and not class_cfg.is_enabled:
            return None
        css = class_stream_subject_configs.get((cc.id, stream_id), {}).get(subject_id)
        if css and not css.is_enabled:
            return None
        if css and css.periods_per_week:
            return css.periods_per_week
        if ss.periods_per_week:
            return ss.periods_per_week
        gcfg = global_subject_configs.get(subject_id)
        return gcfg.periods_per_week if gcfg else 2
    if not class_cfg or not class_cfg.is_enabled:
        return None
    return class_cfg.periods_per_week


def _format_assignment_line(class_name, subject_name, arm_name, num_arms, periods_list, line_total):
    """One human-readable line for the teacher-assignment report, e.g.
    "SSS1 - Maths all arms 4 periods each" or, for a single named arm,
    "SSS1 - Govt (Rose) 3 periods". Falls back to something honest (rather
    than a made-up number) when a subject isn't actually configured for
    some or all of the arms it's assigned to."""
    known = [p for p in periods_list if p is not None]
    unknown = len(periods_list) - len(known)

    def periods_word(n):
        return f"{n} period{'s' if n != 1 else ''}"

    if arm_name:
        if known:
            return f"{class_name} - {subject_name} ({arm_name}) {periods_word(known[0])}"
        return f"{class_name} - {subject_name} ({arm_name}) — periods not configured"

    if known and unknown == 0 and len(set(known)) == 1:
        return f"{class_name} - {subject_name} all arms {periods_word(known[0])} each"
    if known and unknown == 0:
        return f"{class_name} - {subject_name} all arms ({periods_word(line_total)} total, varies by arm)"
    if known:
        return (f"{class_name} - {subject_name} all arms ({periods_word(line_total)} total across "
                f"{len(known)} of {num_arms} arms — not configured for the rest)")
    return f"{class_name} - {subject_name} all arms — periods not configured"


def _teacher_assignment_summary():
    """Per-teacher breakdown of every active GenTeacherAssignment for the
    current level/branch — which class+subject(+arm) each covers, how many
    periods/week that amounts to, and each teacher's weekly total. Returns
    a list of {teacher, lines: [{text, line_total}], total}, sorted by
    teacher name; lines within a teacher sorted by class then subject."""
    from collections import defaultdict
    from sqlalchemy.orm import joinedload

    level = get_current_level()
    bid = gen_bid()

    classes = GenClassConfig.query.filter_by(is_active=True, school_level=level, branch_id=bid).all()
    class_by_id = {c.id: c for c in classes}
    if not class_by_id:
        return []

    assignments = (GenTeacherAssignment.query
                   .filter(GenTeacherAssignment.class_config_id.in_(class_by_id.keys()),
                           GenTeacherAssignment.is_active == True)
                   .options(joinedload(GenTeacherAssignment.subject))
                   .all())
    if not assignments:
        return []

    teacher_ids = {a.teacher_id for a in assignments}
    teachers = {t.id: t for t in GenTeacher.query.filter(GenTeacher.id.in_(teacher_ids)).all()}

    global_subject_configs = {
        sc.subject_id: sc for sc in GenSubjectConfig.query.filter_by(school_level=level, branch_id=bid).all()
    }

    class_subject_configs = defaultdict(dict)
    for cfg in GenClassSubjectConfig.query.filter(
            GenClassSubjectConfig.class_config_id.in_(class_by_id.keys()),
            GenClassSubjectConfig.is_active == True).all():
        class_subject_configs[cfg.class_config_id][cfg.subject_id] = cfg

    arm_stream = {}
    for cas in GenClassArmStream.query.filter(GenClassArmStream.class_config_id.in_(class_by_id.keys())).all():
        arm_stream[(cas.class_config_id, cas.arm_name)] = cas.stream_id

    stream_ids = {sid for sid in arm_stream.values() if sid}
    stream_subjects = defaultdict(dict)
    class_stream_subject_configs = defaultdict(dict)
    if stream_ids:
        for ss in GenStreamSubject.query.filter(GenStreamSubject.stream_id.in_(stream_ids)).all():
            stream_subjects[ss.stream_id][ss.subject_id] = ss
        for css in GenClassStreamSubject.query.filter(
                GenClassStreamSubject.class_config_id.in_(class_by_id.keys()),
                GenClassStreamSubject.stream_id.in_(stream_ids)).all():
            class_stream_subject_configs[(css.class_config_id, css.stream_id)][css.subject_id] = css

    grouped = defaultdict(list)
    for a in assignments:
        cc = class_by_id.get(a.class_config_id)
        if not cc or not a.subject:
            continue
        arms = [a.arm_name] if a.arm_name else cc.arm_list
        periods_list = [_periods_for_arm(cc, arm, a.subject_id, global_subject_configs,
                                         class_subject_configs, arm_stream, stream_subjects,
                                         class_stream_subject_configs) for arm in arms]
        grouped[a.teacher_id].append({
            'class_name': cc.class_name, 'subject_name': a.subject.name, 'arm_name': a.arm_name,
            'num_arms': len(arms), 'periods_list': periods_list,
        })

    result = []
    for tid, rows in grouped.items():
        teacher = teachers.get(tid)
        if not teacher:
            continue
        rows.sort(key=lambda r: (r['class_name'], r['subject_name']))
        lines = []
        total = 0
        for r in rows:
            line_total = sum(p for p in r['periods_list'] if p is not None)
            total += line_total
            known = [x for x in r['periods_list'] if x is not None]
            if r['arm_name']:
                arms = r['arm_name']
            else:
                arms = 'All %d arm%s' % (r['num_arms'], '' if r['num_arms'] == 1 else 's')
            if not known:
                each = None
            elif len(set(known)) == 1:
                each = known[0]
            else:
                each = 'varies'
            lines.append({
                'text': _format_assignment_line(r['class_name'], r['subject_name'], r['arm_name'],
                                                r['num_arms'], r['periods_list'], line_total),
                'line_total': line_total,
                'class_name': r['class_name'], 'subject_name': r['subject_name'], 'arms': arms,
                'num_arms': 1 if r['arm_name'] else r['num_arms'], 'each': each,
                'missing': len(r['periods_list']) - len(known),
            })
        result.append({'teacher': teacher, 'lines': lines, 'total': total})

    result.sort(key=lambda r: r['teacher'].name)
    return result


@generator_bp.route('/assignments/report')
@login_required
def teacher_assignment_summary_report():
    summary = _teacher_assignment_summary()
    return render_template('generator/teacher_assignment_summary.html', summary=summary)


def _teacher_workload(batch_id):
    """Per-teacher weekly load for a batch, sorted alphabetically by teacher
    name: {teacher_id: {teacher, total, per_day: {0..4: count}, classes: set
    of "Class Arm" strings}}. Shared by the web report, image, and PDF
    exports, which all iterate this dict directly -- sorting it here once
    covers all three."""
    from sqlalchemy.orm import joinedload
    results = (GenTimetableResult.query
               .filter_by(batch_id=batch_id, branch_id=gen_bid())
               .options(joinedload(GenTimetableResult.teacher))
               .all())
    workload = {}
    for r in results:
        if r.teacher_id:
            if r.teacher_id not in workload:
                workload[r.teacher_id] = {
                    'teacher': r.teacher, 'total': 0,
                    'per_day': {d: 0 for d in range(5)}, 'classes': set()
                }
            workload[r.teacher_id]['total'] += 1
            workload[r.teacher_id]['per_day'][r.day_of_week] += 1
            workload[r.teacher_id]['classes'].add(f"{r.class_name} {r.arm_name}")
    return dict(sorted(workload.items(), key=lambda kv: (kv[1]['teacher'].name or '').lower()))


@generator_bp.route('/reports/teacher-workload/<batch_id>')
@login_required
def teacher_workload_report(batch_id):
    return _report_page('generator/report_teacher_workload.html', batch_id, 'workload',
                        workload=_teacher_workload(batch_id), days=DAYS_OF_WEEK)


@generator_bp.route('/reports/clashes/<batch_id>')
@login_required
def clash_report(batch_id):
    return _report_page('generator/report_clashes.html', batch_id, 'clashes', clashes=_clashes(batch_id))


def _unassigned_rows(batch_id):
    """Empty-slot counts for a batch, one row per class-arm: a count for
    each weekday plus the weekly total. Every period from 1..periods_per_day
    is a real teaching slot — the break sits *between* two period numbers,
    it doesn't consume one — so all of them count toward "empty" if unfilled.
    (A previous version skipped the period right before the break entirely,
    silently undercounting.) Returns (rows, periods_per_day) — rows sorted
    by class then arm, each {'class', 'arm', 'per_day': [Mon..Fri], 'total'}."""
    results = GenTimetableResult.query.filter_by(batch_id=batch_id, branch_id=gen_bid()).all()
    # A batch belongs to one school level — read the rules for that level
    # specifically (not whichever level tab happens to be open right now),
    # since periods_per_day can differ between JSS and SSS.
    level = results[0].school_level if results else get_current_level()
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(
        is_active=True, school_level=level, branch_id=gen_bid()).all()}
    periods_per_day = int(rules.get('periods_per_day', 8))

    class_arms = sorted(set((r.class_name, r.arm_name) for r in results))

    rows = []
    for cn, an in class_arms:
        filled = {(r.day_of_week, r.period_number) for r in results
                 if r.class_name == cn and r.arm_name == an}
        per_day = []
        for day in range(5):
            count = sum(1 for period in range(1, periods_per_day + 1)
                       if (day, period) not in filled)
            per_day.append(count)
        gaps = [(day, period) for day in range(5) for period in range(1, periods_per_day + 1)
                if (day, period) not in filled]
        rows.append({'class': cn, 'arm': an, 'per_day': per_day, 'total': sum(per_day), 'gaps': gaps})
    return rows, periods_per_day


@generator_bp.route('/reports/unassigned/<batch_id>')
@login_required
def unassigned_report(batch_id):
    rows, periods_per_day = _unassigned_rows(batch_id)
    grand_total = sum(r['total'] for r in rows)
    return _report_page('generator/report_unassigned.html', batch_id, 'empty',
        rows=rows, days=DAYS_OF_WEEK, grand_total=grand_total, periods_per_day=periods_per_day)


@generator_bp.route('/teacher-timetable')
@generator_bp.route('/teacher-timetable')
@login_required
def teacher_timetable():
    """View individual teacher's timetable with workload breakdown"""
    from collections import defaultdict
    
    teacher_id = request.args.get('teacher_id', type=int)
    batch_id = request.args.get('batch_id')

    level = get_current_level()
    teachers = GenTeacher.query.filter_by(is_active=True, school_level=level, branch_id=gen_bid()).order_by(GenTeacher.name).all()
    
    if not batch_id:
        from models import ActiveTimetableBatch
        from utils.branch_scope import viewing_branch_id
        batch_id = ActiveTimetableBatch.active_batch_id(viewing_branch_id(), level)
        if not batch_id:
            latest = GenTimetableResult.query.filter_by(branch_id=gen_bid()).order_by(GenTimetableResult.generated_at.desc()).first()
            if latest:
                batch_id = latest.batch_id

    batches = db.session.query(
        GenTimetableResult.batch_id,
        db.func.min(GenTimetableResult.generated_at).label('generated_at')
    ).filter(GenTimetableResult.branch_id == gen_bid()).group_by(GenTimetableResult.batch_id).order_by(db.desc('generated_at')).all()

    teacher_grid = None
    selected_teacher = None
    total_periods = 0
    breakdown = {
        'by_subject': {},
        'by_class': {},
        'by_class_arm': {},
        'by_day': {},
        'by_stream': {},
        'details': []
    }
    
    if teacher_id and batch_id:
        from sqlalchemy.orm import joinedload
        selected_teacher = GenTeacher.query.get(teacher_id)
        results = (GenTimetableResult.query
                   .filter_by(batch_id=batch_id, teacher_id=teacher_id, branch_id=gen_bid())
                   .options(joinedload(GenTimetableResult.subject))
                   .all())

        rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, branch_id=gen_bid()).all()}
        teacher_grid = {d: {} for d in range(5)}

        # For breakdown statistics
        by_subject = defaultdict(int)
        by_class = defaultdict(int)
        by_class_arm = defaultdict(int)
        by_day = defaultdict(int)
        by_stream = defaultdict(int)
        class_arm_subject_periods = defaultdict(int)
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']

        # Resolve every distinct class this teacher appears in to its stream
        # name once, up front (batched), instead of a GenClassConfig +
        # GenClassArmStream query pair per period — previously re-run for
        # every row, even repeat periods of the same class.
        class_names = {r.class_name for r in results}
        class_configs = {c.class_name: c for c in GenClassConfig.query.filter(
            GenClassConfig.class_name.in_(class_names or ['']), GenClassConfig.branch_id == gen_bid()).all()}
        streamed_ids = [c.id for c in class_configs.values() if c.has_streams]
        stream_names = {}
        if streamed_ids:
            for as_ in (GenClassArmStream.query
                       .filter(GenClassArmStream.class_config_id.in_(streamed_ids))
                       .options(joinedload(GenClassArmStream.stream)).all()):
                if as_.stream:
                    stream_names[(as_.class_config_id, as_.arm_name)] = as_.stream.name

        def _stream_for(class_name, arm_name):
            cfg = class_configs.get(class_name)
            return stream_names.get((cfg.id, arm_name)) if cfg and cfg.has_streams else None

        for r in results:
            teacher_grid[r.day_of_week][r.period_number] = r
            total_periods += 1

            subject_name = r.subject.name if r.subject else 'Unknown'
            class_name = r.class_name
            arm_name = r.arm_name
            class_arm = f"{class_name} {arm_name}"

            # Count by different categories
            by_subject[subject_name] += 1
            by_class[class_name] += 1
            by_class_arm[class_arm] += 1
            by_day[day_names[r.day_of_week]] += 1

            # Track for detailed breakdown
            class_arm_subject_periods[(class_name, arm_name, subject_name)] += 1

            stream_name = _stream_for(class_name, arm_name)
            if stream_name:
                by_stream[stream_name] += 1

        # Build detailed breakdown list
        for (class_name, arm_name, subject_name), periods in sorted(class_arm_subject_periods.items()):
            breakdown['details'].append({
                'class': class_name,
                'arm': arm_name,
                'subject': subject_name,
                'stream': _stream_for(class_name, arm_name) or '-',
                'periods': periods
            })
        
        # Convert to regular dicts
        breakdown['by_subject'] = dict(by_subject)
        breakdown['by_class'] = dict(by_class)
        breakdown['by_class_arm'] = dict(by_class_arm)
        breakdown['by_day'] = dict(by_day)
        breakdown['by_stream'] = dict(by_stream)
    
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, branch_id=gen_bid()).all()}
    
    return render_template('generator/teacher_timetable.html',
        teachers=teachers, teacher_id=teacher_id, selected_teacher=selected_teacher,
        batches=batches, batch_id=batch_id, teacher_grid=teacher_grid,
        total_periods=total_periods,
        breakdown=breakdown,
        periods_per_day=int(rules.get('periods_per_day', 8)),
        break_after_period=int(rules.get('break_after_period', 4)),
        days=DAYS_OF_WEEK
    )


@generator_bp.route('/master-timetable')
@login_required
def master_timetable():
    batch_id = request.args.get('batch_id')
    from datetime import date as _date
    _wd = _date.today().weekday()
    selected_day = request.args.get('day', type=int, default=_wd if _wd < 5 else 0)
    selected_period = request.args.get('period', type=int, default=1)

    if not batch_id:
        from models import ActiveTimetableBatch
        from utils.branch_scope import viewing_branch_id
        batch_id = ActiveTimetableBatch.active_batch_id(viewing_branch_id(), get_current_level())
    if not batch_id:
        latest = GenTimetableResult.query.filter_by(branch_id=gen_bid()).order_by(GenTimetableResult.generated_at.desc()).first()
        if latest:
            batch_id = latest.batch_id
    
    batches = db.session.query(
        GenTimetableResult.batch_id,
        db.func.min(GenTimetableResult.generated_at).label('generated_at')
    ).filter(GenTimetableResult.branch_id == gen_bid()).group_by(GenTimetableResult.batch_id).order_by(db.desc('generated_at')).all()
    
    rules = {r.rule_type: r.value for r in GenTimetableRule.query.filter_by(is_active=True, branch_id=gen_bid()).all()}
    
    master_data = []
    batch_arms = []
    if batch_id:
        # The full class-arm list for this batch (day/period-independent), so
        # the arm-exclude checkboxes stay stable as the user browses different
        # slots — not just whichever arms happen to have a period right now.
        batch_arms = [
            {'class_name': cn, 'arm_name': an} for cn, an in
            db.session.query(GenTimetableResult.class_name, GenTimetableResult.arm_name)
            .filter_by(batch_id=batch_id, branch_id=gen_bid()).distinct()
            .order_by(GenTimetableResult.class_name, GenTimetableResult.arm_name).all()
        ]

        all_results = GenTimetableResult.query.filter_by(
            batch_id=batch_id, day_of_week=selected_day, period_number=selected_period, branch_id=gen_bid()
        ).order_by(GenTimetableResult.class_name, GenTimetableResult.arm_name).all()
        results = filter_results_by_arm(all_results)
        annotate_coschedule_pairs(all_results, results)

        for r in results:
            subject_label = r.subject.name if r.subject else '-'
            for pair in getattr(r, 'coschedule_pairs', None) or []:
                subject_label += ' / ' + pair.name
            master_data.append({
                'class_name': r.class_name, 'arm_name': r.arm_name,
                'subject': subject_label,
                'teacher': r.teacher.name if r.teacher else '-'
            })

    return render_template('generator/master_timetable.html',
        batches=batches, batch_id=batch_id,
        selected_day=selected_day, selected_period=selected_period,
        periods_per_day=int(rules.get('periods_per_day', 8)),
        break_after_period=int(rules.get('break_after_period', 4)),
        days=DAYS_OF_WEEK, master_data=master_data, batch_arms=batch_arms,
        selected_arms=set(request.args.getlist('arm'))
    )
