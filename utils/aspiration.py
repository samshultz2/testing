"""University-aspiration decision support.

Turns a stored target (university + course) into an actionable verdict for the
chosen course: does the student's registered JAMB combo match, are the required
O'level subjects projected to credit, and does the projected JAMB clear the
course's competitive target? Plus a recommender that surfaces courses the student
is actually competitive for. Built on the existing exam_insights projections — no
new modelling.
"""

# Status the chosen-course verdict can take.
ELIGIBILITY_STATUSES = ('ON_TRACK', 'CLOSE', 'OFF_TRACK', 'NO_DATA', 'NO_TARGET')

_CLOSE_MARGIN = 30   # within this many JAMB points of target counts as "close"


def _active_session_id():
    try:
        from utils.helpers import get_active_session
        sess = get_active_session()
        return sess.id if sess else None
    except Exception:
        return None


def blended_jamb(student, session_id, jamb):
    """The projected JAMB for the aspiration verdict: a real JAMB result as it
    is; otherwise the same blend as the admission aggregate (Mock JAMB
    prediction + practice tests and how practice has changed lately; see
    admission_calc.jamb_score). Only a projection: nothing is saved, and the
    real JAMB and Mock JAMB scores are never changed."""
    if jamb and jamb.get('source') == 'actual':
        return jamb
    try:
        from utils import admission_calc as ac
        b = ac.jamb_score(student, session_id, _mock=jamb or {})
    except Exception:
        return jamb
    if not b:
        return jamb
    return dict(jamb or {}, score=b['score'], source=b['source'], label=b['label'], detail=b.get('detail') or '')


def course_eligibility(student, session_id=None, readiness=None):
    """Verdict on the student's PRIMARY chosen course. Returns a dict with
    ``status`` plus the target/projection, the score gap, subject-combo and
    credit checks, and plain-English reasons. ``readiness`` may be passed to
    avoid recomputing the projection."""
    course = getattr(student, 'target_course', None)
    if course is None:
        return {'status': 'NO_TARGET'}
    from utils import exam_insights as ei
    if session_id is None and readiness is None:
        session_id = _active_session_id()
    r = readiness if readiness is not None else ei.admission_readiness(student, session_id)
    target = r.get('jamb_threshold') or getattr(student, 'jamb_target', None)
    jamb = blended_jamb(student, session_id, r.get('jamb'))
    waec = r.get('waec')
    base = {'status': None, 'target': target, 'course': course.name,
            'university': getattr(student, 'target_university_name', None),
            'department': getattr(student, 'target_department', None) or (course.department or None)}
    if not jamb and not waec:
        # No exam signal to project from — but a wrong JAMB subject combination
        # can still be caught from the registration alone.
        have = set(student.jamb_subject_list)
        missing = [' or '.join(g) for g in course.jamb_requirement_groups if not any(x in have for x in g)]
        out = {**base, 'status': 'NO_DATA', 'missing_jamb': missing}
        if missing:
            out['reasons'] = ['Not registered for required JAMB subject(s): ' + ', '.join(missing)]
        return out

    proj = jamb['score'] if jamb else None
    gap = (target - proj) if (target and proj is not None) else None
    have_jamb = set(student.jamb_subject_list)
    # Each requirement slot may list interchangeable subjects (e.g. Commerce or
    # Financial Accounting); a slot is satisfied when ANY of its options is held.
    missing_jamb = [' or '.join(g) for g in course.jamb_requirement_groups
                    if not any(s in have_jamb for s in g)]
    credited = set(waec['credited_subjects']) if waec else set()
    meets_ssc = bool(waec and waec.get('meets_ssc'))
    missing_waec = [' or '.join(g) for g in course.waec_requirement_groups
                    if not any(s in credited for s in g)]

    subject_ok = not missing_jamb
    credits_ok = meets_ssc and not missing_waec
    score_ok = bool(proj is not None and target and proj >= target)

    reasons = []
    if missing_jamb:
        reasons.append('Not registered for required JAMB subject(s): ' + ', '.join(missing_jamb))
    if not meets_ssc:
        reasons.append('Not projected for 5 credits including English & Maths')
    elif missing_waec:
        reasons.append("Required O'level subject(s) not projected to credit: " + ', '.join(missing_waec))
    if target and proj is not None and proj < target:
        reasons.append(f'Projected JAMB {proj} below target {target}')

    if subject_ok and credits_ok and score_ok:
        status = 'ON_TRACK'
    elif subject_ok and meets_ssc and (score_ok or (gap is not None and gap <= _CLOSE_MARGIN)):
        status = 'CLOSE'
    else:
        status = 'OFF_TRACK'

    return {**base, 'status': status, 'projected': proj, 'gap': gap,
            'projected_source': (jamb or {}).get('source'), 'projected_detail': (jamb or {}).get('detail') or '',
            'subject_ok': subject_ok, 'credits_ok': credits_ok, 'score_ok': score_ok,
            'missing_jamb': missing_jamb, 'missing_waec': missing_waec, 'reasons': reasons}


ELIGIBILITY_LABELS = {
    'ON_TRACK': 'On track', 'CLOSE': 'Close', 'OFF_TRACK': 'Off track',
    'NO_DATA': 'No exam signal yet', 'NO_TARGET': 'No target set',
}

# Per-subject bands (JAMB is scored out of 100 per subject). Aligned with the
# focus_areas concern lines (50 = concern, 40 = just below).
SUBJECT_LEVELS = ('strong', 'moderate', 'weak', 'critical', 'no_data')
_SUBJECT_ORDER = {'critical': 0, 'weak': 1, 'no_data': 2, 'moderate': 3, 'strong': 4}


def course_subject_diagnosis(student, session_id=None):
    """Attribute the JAMB target gap to specific subjects: for each subject the
    target course requires, the student's Mock JAMB average (0–100) and a
    strong / moderate / weak / critical band — worst first, so the intervention
    priorities lead. Reuses the recorded Mock JAMB sittings (no new modelling);
    returns ``[]`` when there's no target course. A required subject the student
    hasn't sat shows as ``no_data`` — itself a signal."""
    course = getattr(student, 'target_course', None)
    if course is None:
        return []
    from models.mock_jamb import MockJAMBExam, MockJAMBResult
    q = MockJAMBResult.query.filter_by(student_id=student.id)
    if session_id:
        q = q.join(MockJAMBExam).filter(MockJAMBExam.session_id == session_id)
    sums, counts = {}, {}
    for r in q.all():
        for i in (1, 2, 3, 4):
            name = getattr(r, f'subject{i}', None)
            score = getattr(r, f'subject{i}_score', None)
            if name and score is not None:
                sums[name] = sums.get(name, 0) + score
                counts[name] = counts.get(name, 0) + 1

    def _band(avg):
        if avg >= 70:
            return 'strong'
        if avg >= 50:
            return 'moderate'
        if avg >= 40:
            return 'weak'
        return 'critical'

    out = []
    for subj in course.jamb_subject_list:
        if counts.get(subj):
            avg = sums[subj] / counts[subj]
            out.append({'subject': subj, 'avg': round(avg, 1), 'level': _band(avg)})
        else:
            out.append({'subject': subj, 'avg': None, 'level': 'no_data'})
    out.sort(key=lambda x: _SUBJECT_ORDER.get(x['level'], 9))
    return out


def recommend_courses(student, session_id=None, university=None, limit=8):
    """Courses the student is projected to be competitive for at a given (or their
    target) university — projected JAMB at/above the course cut-off — ranked by
    subject fit then margin. Empty when there's no JAMB signal to project from."""
    from utils import exam_insights as ei
    from models import Course, effective_cutoff
    if session_id is None:
        session_id = _active_session_id()
    r = ei.admission_readiness(student, session_id)
    jamb = blended_jamb(student, session_id, r.get('jamb'))
    proj = jamb['score'] if jamb else None
    if proj is None:
        return []
    uni = university if university is not None else getattr(student, 'target_university', None)
    have_jamb = set(student.jamb_subject_list)
    out = []
    for c in Course.query.filter_by(is_active=True).all():
        cutoff = effective_cutoff(uni, c) or (c.base_cutoff or 180)
        if proj < cutoff:
            continue
        subj_fit = bool(have_jamb) and all(
            any(s in have_jamb for s in g) for g in c.jamb_requirement_groups)
        out.append({'course_id': c.id, 'course': c.name, 'department': c.department or '',
                    'cutoff': cutoff, 'margin': proj - cutoff, 'subject_fit': subj_fit})
    out.sort(key=lambda x: (x['subject_fit'], x['margin']), reverse=True)
    return out[:limit]
