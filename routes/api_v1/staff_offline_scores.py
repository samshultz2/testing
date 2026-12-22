"""Offline score entry for the staff app.

The phone keeps the score sheets a teacher fills in (one class, one subject:
its students, the subject's columns with their maximums, and every score
already saved) so scores can be typed with no connection. Edits wait on the
phone and are sent here together. They go through the same rules as the
website's score page (utils: persist rules in routes.subjects): the term's
publication lock, the column's maximum, and "may add new scores but not change
saved ones" for enter-only teachers. Where someone else changed the same score
after the phone did, the most recent change wins (on the school's clock; see
staff_offline for how the phone's clock is corrected).
"""
from datetime import datetime

from flask import g, jsonify, request

from routes.api_v1 import api_error, api_v1_bp, body
from routes.api_v1.staff import allowed, staff_required
from routes.api_v1.staff_offline import MAX_CHANGES, _branch_ok, _from_ms, _ms, _now, _term, _who


def _sheets(term):
    """[(assignment, class_subject, columns[(at, max)])] this person may fill in."""
    from models import ClassArmAssignment, ClassSubject, Subject
    from utils.access_control import can_enter_results, filter_classes_for_user, get_teacher_profile, is_admin
    from utils.assessments import subject_columns
    from utils.helpers import strip_sss3_third_term
    if not can_enter_results() and not is_admin():
        return []
    asgs = strip_sss3_third_term(filter_classes_for_user(
        ClassArmAssignment.query.filter_by(term_id=term.id).all()), term.id)
    teacher = None if is_admin() else get_teacher_profile()
    cols_cache, out = {}, []
    for a in asgs:
        css = (ClassSubject.query.filter_by(term_id=term.id, class_id=a.class_id, is_active=True)
               .filter((ClassSubject.arm_id == None) | (ClassSubject.arm_id == a.arm_id))  # noqa: E711
               .join(Subject).order_by(Subject.name).all())
        if teacher is not None:
            mine = {x.subject_id for x in teacher.subject_assignments.filter_by(
                class_arm_assignment_id=a.id, is_active=True).all()}
            css = [cs for cs in css if cs.subject_id in mine]
        for cs in css:
            if not can_enter_results(a.id, cs.subject_id):
                continue
            if cs.subject_id not in cols_cache:
                cols_cache[cs.subject_id] = subject_columns(cs.subject, term=term.id)
            if cols_cache[cs.subject_id]:
                out.append((a, cs, cols_cache[cs.subject_id]))
    return out


def _roster(asg, term_id):
    from models import Student, StudentEnrollment
    from utils.helpers import term_roster_filter
    from sqlalchemy.orm import contains_eager
    return (StudentEnrollment.query.filter_by(class_arm_assignment_id=asg.id, is_active=True)
            .join(Student).filter(term_roster_filter(term_id))
            .options(contains_eager(StudentEnrollment.student))
            .order_by(Student.surname, Student.first_name).all())


def _sheet_key(asg_id, cs_id):
    return f'{asg_id}-{cs_id}'


@api_v1_bp.route('/staff/offline/scores')
@staff_required
def staff_offline_scores_meta():
    """The score sheets this person may fill in for the term, with each
    subject's columns and maximums."""
    if not allowed('subjects.save_scores', True):
        return api_error("You can't enter scores.", 403, 'forbidden')
    from routes.subjects import can_edit_existing_results, results_locked
    term = _term(request.args.get('term_id', type=int))
    if term is None:
        return jsonify(term=None, sheets=[], server_time=_ms(_now()))
    from routes.api_v1.staff_offline import own_profile
    prof = own_profile()
    mine = set()
    if prof is not None:            # subjects this person is assigned to teach: always kept offline
        mine = {(x.class_arm_assignment_id, x.subject_id)
                for x in prof.subject_assignments.filter_by(is_active=True).all()}
    sheets = []
    for a, cs, cols in _sheets(term):
        sheets.append({
            'key': _sheet_key(a.id, cs.id), 'assignment_id': a.id, 'class_subject_id': cs.id,
            'class_name': a.display_name, 'subject': cs.subject.name,
            'columns': [{'id': at.id, 'name': at.name, 'max': mx} for at, mx in cols],
            'may_edit': bool(can_edit_existing_results(a.id, cs.subject_id)),
            'mine': (a.id, cs.subject_id) in mine,
        })
    sheets.sort(key=lambda s: (s['class_name'], s['subject']))
    return jsonify(term={'id': term.id, 'name': term.full_name}, locked=bool(results_locked(term.id)),
                   sheets=sheets, server_time=_ms(_now()))


def _sheet_ok(asg_id, cs_id):
    """(assignment, class_subject) when this person may fill in the sheet."""
    from models import db, ClassArmAssignment, ClassSubject
    from utils.access_control import can_enter_results
    from utils.helpers import is_sss3_third_term_assignment
    a = db.session.get(ClassArmAssignment, asg_id)
    cs = db.session.get(ClassSubject, cs_id)
    if a is None or cs is None or cs.term_id != a.term_id or cs.class_id != a.class_id \
            or (cs.arm_id is not None and cs.arm_id != a.arm_id):
        return None
    if is_sss3_third_term_assignment(a, a.term_id):
        return None
    if not can_enter_results(a.id, cs.subject_id) or not _branch_ok(a):
        return None
    return a, cs


@api_v1_bp.route('/staff/offline/scores/sheet/<int:asg_id>/<int:cs_id>')
@staff_required
def staff_offline_scores_sheet(asg_id, cs_id):
    """One score sheet: its students and every score saved in it. Sheets are
    small (a class by a few columns), so the phone takes the whole sheet when
    anything changed (that also brings deleted scores across); ``?v=`` answers
    {same: true} when nothing did."""
    from models import StudentScore
    from utils.assessments import subject_columns
    ok = _sheet_ok(asg_id, cs_id)
    if ok is None:
        return api_error("You can't enter scores for this subject in this class.", 403, 'forbidden')
    a, cs = ok
    roster = _roster(a, a.term_id)
    sids = [e.student_id for e in roster]
    col_ids = [at.id for at, _mx in subject_columns(cs.subject, term=a.term_id)]
    scores = {}
    for s in StudentScore.query.filter(StudentScore.class_subject_id == cs.id,
                                       StudentScore.student_id.in_(sids or [-1]),
                                       StudentScore.assessment_type_id.in_(col_ids or [-1])).all():
        scores.setdefault(str(s.student_id), {})[str(s.assessment_type_id)] = [
            s.score, _ms(s.updated_at or s.created_at)]
    students = [{'id': e.student_id, 'student_id': e.student.student_id or '', 'name': e.student.full_name,
                 'gender': e.student.gender or ''} for e in roster]
    # Unchanged since the phone's copy: a few bytes instead of the whole sheet
    # (lets the phone keep every sheet a person may fill in, not just a few).
    import hashlib
    import json
    v = hashlib.sha1(json.dumps([students, scores], sort_keys=True, default=str).encode()).hexdigest()[:16]
    if request.args.get('v') == v:
        return jsonify(same=True, v=v, server_time=_ms(_now()))
    return jsonify(
        key=_sheet_key(a.id, cs.id), assignment_id=a.id, class_subject_id=cs.id, term_id=a.term_id,
        students=students, scores=scores, server_time=_ms(_now()), v=v,
    )


@api_v1_bp.route('/staff/offline/scores/sync', methods=['POST'])
@staff_required
def staff_offline_scores_sync():
    """Apply scores typed on the phone. Body: {sent_at, changes:[{assignment_id,
    class_subject_id, assessment_type_id, student_id, score (number or null to
    clear), at}]}. The most recent change of a score wins; older ones come back
    in ``kept`` with the score that stayed."""
    if not allowed('subjects.save_scores', True):
        return api_error("You can't enter scores.", 403, 'forbidden')
    from models import db, StudentScore
    from routes.subjects import can_edit_existing_results, log_score_changes, results_locked
    from utils.assessments import subject_columns
    d = body()
    changes = d.get('changes') or []
    if not isinstance(changes, list) or len(changes) > MAX_CHANGES:
        return api_error('Too many changes at once.', 400, 'bad')
    now = _now()
    try:
        skew = _ms(now) - int(d.get('sent_at') or 0) if d.get('sent_at') else 0
    except (TypeError, ValueError):
        skew = 0
    me = g.api_user
    my_name = me.full_name or me.username
    applied, kept, rejected = 0, [], []
    sheets, audit, told = {}, {}, {}

    def reject(c, why):
        rejected.append({k: c.get(k) for k in ('assignment_id', 'class_subject_id', 'assessment_type_id',
                                               'student_id')} | {'reason': why})

    for c in changes:
        try:
            aid, csid = int(c.get('assignment_id')), int(c.get('class_subject_id'))
            atid, sid = int(c.get('assessment_type_id')), int(c.get('student_id'))
            val = c.get('score')
            val = None if val is None or val == '' else float(val)
            at = min(_from_ms(int(c.get('at') or 0) + skew), now)
        except (TypeError, ValueError):
            reject(c, 'Not readable.')
            continue
        k = (aid, csid)
        if k not in sheets:
            ok = _sheet_ok(aid, csid)
            if ok is None:
                sheets[k] = None
            else:
                a, cs = ok
                sheets[k] = {'a': a, 'cs': cs, 'locked': results_locked(a.term_id),
                             'may_edit': can_edit_existing_results(a.id, cs.subject_id),
                             'cols': {t.id: mx for t, mx in subject_columns(cs.subject, term=a.term_id)},
                             'roster': {e.student_id for e in _roster(a, a.term_id)}}
        sh = sheets[k]
        if sh is None:
            reject(c, "You can't enter scores for this subject in this class.")
            continue
        if sh['locked']:
            reject(c, 'Results for this term are published. Ask an admin to unlock them.')
            continue
        if atid not in sh['cols']:
            reject(c, "This subject doesn't use that column.")
            continue
        if sid not in sh['roster']:
            reject(c, 'The student is no longer in this class.')
            continue
        mx = sh['cols'][atid]
        if val is not None and (val < 0 or val > mx):
            reject(c, f'Outside the 0–{mx:g} range.')
            continue
        row = StudentScore.query.filter_by(student_id=sid, class_subject_id=csid, assessment_type_id=atid).first()
        old = row.score if row else None
        if old == val:
            applied += 1
            continue
        if row is not None:
            if (row.updated_at or row.created_at or datetime.min) > at:
                kept.append({'assignment_id': aid, 'class_subject_id': csid, 'assessment_type_id': atid,
                             'student_id': sid, 'score': row.score, 'at': _ms(row.updated_at),
                             'by': row.marked_by or ''})
                continue
            if not sh['may_edit']:
                reject(c, "You can enter new scores but not change saved ones.")
                continue
            other = _who(row.marked_by)
            if other is not None and other.id != me.id:
                told.setdefault(other.id, set()).add((sh['a'].display_name, sh['cs'].subject.name, aid, csid))
        if val is None:
            if row is not None:
                db.session.delete(row)
        elif row is None:
            db.session.add(StudentScore(student_id=sid, class_subject_id=csid, assessment_type_id=atid,
                                        score=val, marked_by=my_name, created_at=at, updated_at=at))
        else:
            row.score, row.marked_by, row.updated_at = val, my_name, at
        audit.setdefault((sh['a'].term_id, csid), []).append((sid, old, val))
        applied += 1
    try:
        for (term_id, csid), ch in audit.items():
            log_score_changes(term_id, csid, ch)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return api_error('Could not save the scores. Try again.', 500, 'error')
    _refresh_results({(sheets[k]['a'].term_id, sheets[k]['a'].id, sheets[k]['a'].class_id)
                      for k in sheets if sheets[k] and (sheets[k]['a'].term_id, k[1]) in audit})
    if told:
        _tell_replaced(told, my_name)
    return jsonify(ok=True, applied=applied, kept=kept, rejected=rejected, server_time=_ms(_now()))


def _refresh_results(touched):
    """Positions and term summaries follow the new scores, as on the website."""
    from models import db
    try:
        from utils.report_card import compute_term_summaries
        from utils.results_analytics import bust
        from utils.results_analytics_org import bust_all
        for term_id, aid, class_id in touched:
            compute_term_summaries(term_id, class_id)
            bust(term_id, aid)
        if touched:
            bust_all()
    except Exception:
        db.session.rollback()


def _tell_replaced(told, by):
    from utils.notify import notify
    for uid, items in told.items():
        items = sorted(items)
        cls, subj, aid, csid = items[0]
        more = len(items) - 1
        what = f'{subj} for {cls}' + (f' and {more} more' if more else '')
        try:
            notify('Scores changed', f'{by} saved newer scores in {what}, replacing yours.',
                   f'/scores?assignment_id={aid}&class_subject_id={csid}', user_id=uid, category='info')
        except Exception:
            pass
