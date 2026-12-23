"""Admission aggregate targets: each institution's way of turning JAMB, PUTME
and O'level grades into an aggregate out of 100, and what a student needs.

The admin sets each institution's formula (Settings → Admission formulas) from
its admission notice; ten starting points are loaded once. Published guides
disagree and formulas change from year to year, so every preset starts as
"not confirmed" until the admin checks it.

For a student and a choice (institution + course) this gives:
- the aggregate now, from their JAMB score (real, else the Mock JAMB
  prediction, else the study-area estimate), their O'level grades (real
  WAEC, else the latest Mock WAEC) and an expected PUTME score;
- the PUTME score they need, and the JAMB score to aim for;
- Safe / Borderline / Risky against the course's cut-off;
- what would stop them being considered (minimum JAMB, subjects).
"""
from __future__ import annotations

import json
import math

GRADES = ('A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8', 'F9')
CREDITS = GRADES[:6]
CORE = ('English Language', 'Mathematics')
MARGIN = 3            # aggregate points either side of the cut-off that count as borderline
EXPECTED_PUTME = 0.6  # default expected PUTME score, as a share of its maximum
LABELS = {'safe': 'Safe', 'borderline': 'Borderline', 'risky': 'Risky'}

STD_POINTS = {'A1': 6, 'B2': 5, 'B3': 4, 'C4': 3, 'C5': 2, 'C6': 1}
UNILAG_POINTS = {'A1': 4, 'B2': 3.6, 'B3': 3.2, 'C4': 2.8, 'C5': 2.4, 'C6': 2}
DELSU_POINTS = {'A1': 6, 'B2': 5, 'B3': 4, 'C4': 3, 'C5': 3, 'C6': 3}
UNIZIK_POINTS = {'A1': 18, 'B2': 16, 'B3': 14, 'C4': 12, 'C5': 10, 'C6': 8}

# Starting points, by abbreviation in the institutions list. From published
# admission guides (which disagree); the admin confirms each from the notice.
PRESETS = {
    'UNIBEN': dict(jamb_weight=50, putme_weight=50, putme_max=100, olevel_weight=0, min_jamb=200,
                   note='JAMB ÷ 8 + PUTME ÷ 2. O\'level is needed but not scored.'),
    'DELSU': dict(jamb_weight=70, putme_weight=0, putme_max=100, olevel_weight=30, min_jamb=160,
                  olevel_points=DELSU_POINTS,
                  note='JAMB 70% + O\'level 30% (WAEC/NECO). No PUTME test since 2025. '
                       'O\'level points as reported: A1=6, B2=5, B3=4, any C=3.'),
    'UNIDEL': dict(jamb_weight=50, putme_weight=50, putme_max=100, olevel_weight=0, min_jamb=150,
                   note='No published method found: the common 50/50 method. Check the screening notice.'),
    'AUCHIPOLY': dict(jamb_weight=50, putme_weight=50, putme_max=100, olevel_weight=0, min_jamb=100,
                      note='Polytechnic (ND): JAMB 50% + screening 50%.'),
    'UNN': dict(jamb_weight=60, putme_weight=40, putme_max=100, olevel_weight=0, min_jamb=180,
                note='JAMB 60% + PUTME 40% (older guides average the two).'),
    'UNIZIK': dict(jamb_weight=70, putme_weight=0, putme_max=100, olevel_weight=30, min_jamb=180,
                   olevel_points=UNIZIK_POINTS, sitting_bonus=10,
                   note='JAMB 70% + O\'level 30%, +10 O\'level points for one sitting. No PUTME test.'),
    'UNILAG': dict(jamb_weight=50, putme_weight=30, putme_max=100, olevel_weight=20, min_jamb=200,
                   olevel_points=UNILAG_POINTS,
                   note='JAMB 50% + PUTME 30% + O\'level 20% (A1=4 … C6=2). Some guides say 50/50.'),
    'UI': dict(jamb_weight=50, putme_weight=50, putme_max=100, olevel_weight=0, min_jamb=200,
               note='JAMB ÷ 8 + PUTME ÷ 2.'),
    'IUO': dict(jamb_weight=50, putme_weight=50, putme_max=100, olevel_weight=0, min_jamb=160,
                note='Private: JAMB + the university\'s own screening. No published formula found.'),
    'BIU': dict(jamb_weight=100, putme_weight=0, putme_max=100, olevel_weight=0, min_jamb=140,
                note='Its admissions page says it holds no PUTME: admission by JAMB score.'),
}

# Earlier starting formulas: an unconfirmed formula still exactly like one of
# these is moved to the current preset (one the admin edited or checked is kept).
OLD_PRESETS = {
    'DELSU': [dict(jamb_weight=50, putme_weight=50, olevel_weight=0)],
}

FIELDS = ('jamb_weight', 'putme_weight', 'putme_max', 'olevel_weight', 'olevel_count',
          'sitting_bonus', 'min_jamb', 'session', 'note')


# ---- formulas -----------------------------------------------------------------
def ensure_presets():
    """Load the starting formulas once, for institutions that have none, and
    move untouched old starting formulas to the current ones. Never changes a
    formula the admin edited or checked."""
    from models import db, University, AdmissionFormula
    try:
        rows = AdmissionFormula.query.all()
        have = {f.university_id for f in rows}
        added = 0
        for f in rows:
            u = f.university
            abbr = (u.abbreviation or '') if u else ''
            if f.confirmed or abbr not in OLD_PRESETS or abbr not in PRESETS:
                continue
            if any(all(float(getattr(f, k) or 0) == v for k, v in old.items()) for old in OLD_PRESETS[abbr]):
                p = dict(PRESETS[abbr])
                f.olevel_points = json.dumps(p.pop('olevel_points', STD_POINTS))
                for k, v in p.items():
                    setattr(f, k, v)
                added += 1
        for abbr, p in PRESETS.items():
            u = University.query.filter_by(abbreviation=abbr).first()
            if u is None or u.id in have:
                continue
            p = dict(p)
            pts = p.pop('olevel_points', STD_POINTS)
            db.session.add(AdmissionFormula(university_id=u.id, olevel_points=json.dumps(pts),
                                            olevel_count=5, confirmed=False, **p))
            added += 1
        if added:
            db.session.commit()
        return added
    except Exception:
        db.session.rollback()
        return 0


def points_of(f):
    try:
        pts = json.loads(f.olevel_points or '') if f is not None else None
    except (TypeError, ValueError):
        pts = None
    pts = pts or STD_POINTS
    return {g: float(pts.get(g, 0) or 0) for g in GRADES}


def formula_dict(f, university=None):
    """A plain dict for pages and the app; ``f`` None gives the common 50/50."""
    u = university or (f.university if f is not None else None)
    if f is None:
        d = dict(jamb_weight=50.0, putme_weight=50.0, putme_max=100, olevel_weight=0.0,
                 olevel_count=5, sitting_bonus=0.0, min_jamb=150, session='', note='', confirmed=False,
                 set=False)
    else:
        d = {k: getattr(f, k) for k in FIELDS}
        d.update(confirmed=bool(f.confirmed), set=True)
        for k in ('jamb_weight', 'putme_weight', 'olevel_weight', 'sitting_bonus'):
            d[k] = float(d[k] or 0)
        d['putme_max'] = int(d['putme_max'] or 100)
        d['olevel_count'] = int(d['olevel_count'] or 5)
        d['min_jamb'] = int(d['min_jamb'] or 0)
    d['points'] = points_of(f)
    d['university_id'] = u.id if u else None
    d['university'] = (u.name if u else '')
    d['abbreviation'] = (u.abbreviation or '') if u else ''
    d['summary'] = summary(d)
    return d


def summary(d):
    parts = []
    if d['jamb_weight']:
        parts.append(f"JAMB {d['jamb_weight']:g}%")
    if d['putme_weight']:
        parts.append(f"PUTME {d['putme_weight']:g}%")
    if d['olevel_weight']:
        parts.append(f"O'level {d['olevel_weight']:g}%")
    return ' + '.join(parts) or '—'


def formula_for(university):
    from models import AdmissionFormula
    if university is None:
        return None
    return AdmissionFormula.query.filter_by(university_id=university.id).first()


def save_formula(university_id, form):
    """Save the admin's form. Returns (formula, error)."""
    from models import db, University, AdmissionFormula
    u = db.session.get(University, int(university_id))
    if u is None:
        return None, 'Choose an institution.'

    def num(k, lo, hi, default=0.0):
        try:
            v = float(str(form.get(k, '')).strip() or default)
        except ValueError:
            raise ValueError(k)
        if not (lo <= v <= hi):
            raise ValueError(k)
        return v
    try:
        jw, pw, ow = num('jamb_weight', 0, 100), num('putme_weight', 0, 100), num('olevel_weight', 0, 100)
        pm = int(num('putme_max', 1, 1000, 100))
        cnt = int(num('olevel_count', 1, 9, 5))
        bonus = num('sitting_bonus', 0, 100)
        mj = int(num('min_jamb', 0, 400, 150))
        pts = {g: num('pt_' + g, 0, 100) for g in CREDITS}
    except ValueError as e:
        return None, f'Check the value for {str(e).replace("_", " ").replace("pt ", "grade ")}.'
    if abs(jw + pw + ow - 100) > 0.01:
        return None, f'The weights add up to {jw + pw + ow:g}; they must add up to 100.'
    if jw <= 0:
        return None, 'JAMB must count for something.'
    if ow and not any(pts.values()):
        return None, "Give O'level grades their points."
    f = AdmissionFormula.query.filter_by(university_id=u.id).first()
    if f is None:
        f = AdmissionFormula(university_id=u.id)
        db.session.add(f)
    f.jamb_weight, f.putme_weight, f.olevel_weight, f.putme_max = jw, pw, ow, pm
    f.olevel_count, f.sitting_bonus, f.min_jamb = cnt, bonus, mj
    f.olevel_points = json.dumps(pts)
    f.session = (form.get('session') or '').strip()[:20] or None
    f.note = (form.get('note') or '').strip()[:600] or None
    f.confirmed = bool(form.get('confirmed'))
    db.session.commit()
    return f, None


# ---- the student's scores -----------------------------------------------------
def jamb_score(student, session_id=None):
    """{'score', 'source', 'label'} or None. Real JAMB, else the Mock JAMB
    prediction, else the study area's estimate."""
    from utils import exam_insights as ei
    try:
        j = ei.projected_jamb(student, session_id)
    except Exception:
        j = None
    if j and j.get('score') is not None:
        lab = 'Your JAMB result' if j['source'] == 'actual' else 'Predicted from your Mock JAMB'
        return {'score': int(round(j['score'])), 'source': j['source'], 'label': lab}
    try:
        from utils import study
        p = study.projection(student)
    except Exception:
        p = None
    if p and p.get('ready') and p.get('out_of') == 400:
        return {'score': int(p['total']), 'source': 'study', 'label': 'Estimated from your practice'}
    return None


def olevel_grades(student, session_id=None):
    """({subject: (grade, sitting)}, source) — real WAEC (best grade per subject
    across sittings) else the latest Mock WAEC grade per subject; ({}, None)."""
    rows = list(student.waec_results.all())
    if rows:
        out = {}
        for r in rows:
            g = (r.grade or '').upper()
            if g not in GRADES:
                continue
            old = out.get(r.subject)
            if old is None or GRADES.index(g) < GRADES.index(old[0]):
                out[r.subject] = (g, r.exam_year)
        if out:
            return out, 'actual'
    from models.mock_waec import MockWAECExam, MockWAECResult
    q = MockWAECResult.query.filter_by(student_id=student.id).join(MockWAECExam)
    if session_id:
        q = q.filter(MockWAECExam.session_id == session_id)
    out = {}
    for r in q.order_by(MockWAECExam.exam_number.desc(), MockWAECResult.id.desc()).all():
        g = (r.grade or '').upper()
        if r.subject not in out and g in GRADES:
            out[r.subject] = (g, 'mock')
    return out, ('mock' if out else None)


def pick_olevel(grades, course, count=5):
    """The subjects that count: English, Maths and the course's subjects first
    (best of any alternatives), then the student's best others, up to ``count``.
    Returns (picked [(subject, grade, sitting)], missing [slot text])."""
    slots = [[s] for s in CORE]
    for g in (course.waec_requirement_groups if course is not None else []):
        if not any(set(g) <= set(s) for s in slots) and not any(x in CORE for x in g):
            slots.append(g)
    picked, used, missing = [], set(), []
    rank = lambda s: GRADES.index(grades[s][0])
    for alts in slots:
        have = [s for s in alts if s in grades and s not in used]
        best = min(have, key=rank) if have else None
        if best is None or grades[best][0] not in CREDITS:
            missing.append(' or '.join(alts))
        if best is not None:
            used.add(best)
            picked.append((best, grades[best][0], grades[best][1]))
    rest = sorted((s for s in grades if s not in used), key=rank)
    for s in rest:
        if len(picked) >= count:
            break
        picked.append((s, grades[s][0], grades[s][1]))
    return picked[:count], missing


def olevel_part(d, picked):
    """The O'level share of the aggregate (0 … weight), and the points behind it."""
    if not d['olevel_weight']:
        return 0.0, 0.0
    pts = d['points']
    n = d['olevel_count']
    top = max(pts.values()) * n
    got = sum(pts.get(g, 0) for _, g, _ in picked[:n])
    sittings = {s for _, g, s in picked if g in CREDITS}
    bonus = d['sitting_bonus'] if (d['sitting_bonus'] and len(sittings) <= 1 and picked) else 0
    full = top + d['sitting_bonus']
    if full <= 0:
        return 0.0, got
    return min(got + bonus, full) / full * d['olevel_weight'], got + bonus


def aggregate(d, jamb, putme, ol_part):
    j = max(0, min(jamb or 0, 400)) / 400 * d['jamb_weight']
    p = (max(0, min(putme or 0, d['putme_max'])) / d['putme_max'] * d['putme_weight']) if d['putme_weight'] else 0
    return round(j + p + ol_part, 2), round(j, 2), round(p, 2)


def needed_putme(d, jamb, ol_part, goal):
    """The PUTME score that reaches ``goal``: 0 if already there, None if out of reach."""
    if not d['putme_weight']:
        return None
    rest = goal - aggregate(d, jamb, 0, ol_part)[0]
    if rest <= 0:
        return 0
    need = math.ceil(rest / d['putme_weight'] * d['putme_max'] - 1e-9)
    return need if need <= d['putme_max'] else None


def needed_jamb(d, putme, ol_part, goal):
    """The JAMB score that reaches ``goal`` with that PUTME score (at least the
    minimum), None if out of reach."""
    rest = goal - aggregate(d, 0, putme, ol_part)[0]
    need = max(math.ceil(rest / d['jamb_weight'] * 400 - 1e-9), d['min_jamb'] or 0, 0)
    return need if need <= 400 else None


def cutoff(d, university, course):
    """({'aggregate', 'estimated', 'session', 'jamb'}) for a course, or None.
    An admin-entered aggregate, else an estimate: the aggregate of a candidate
    on the course's JAMB cut-off, the same share in PUTME and five B3s."""
    from models import AdmissionCutoff
    from models.models_university import effective_cutoff
    if course is None or university is None:
        return None
    jc = effective_cutoff(university, course)
    row = AdmissionCutoff.query.filter_by(university_id=university.id, course_id=course.id).first()
    if row is not None:
        return {'aggregate': round(float(row.aggregate), 2), 'estimated': False, 'session': row.session or '',
                'jamb': jc}
    if not jc:
        return None
    b3 = [('x%d' % i, 'B3', 'one') for i in range(d['olevel_count'])]
    agg = aggregate(d, jc, jc / 400 * d['putme_max'], olevel_part(d, b3)[0])[0]
    return {'aggregate': round(agg, 1), 'estimated': True, 'session': '', 'jamb': jc}


def label(agg, cut):
    if agg >= cut + MARGIN:
        return 'safe'
    if agg >= cut - MARGIN:
        return 'borderline'
    return 'risky'


def target(student, university, course, putme=None, jamb=None, session_id=None, _scores=None, putme_pct=None):
    """Everything the target page shows for one choice."""
    f = formula_for(university)
    d = formula_dict(f, university)
    js, (grades, gsrc) = _scores if _scores else (jamb_score(student, session_id), olevel_grades(student, session_id))
    j = int(jamb) if jamb is not None else (js['score'] if js else None)
    pm_default = round(d['putme_max'] * EXPECTED_PUTME)
    if putme is None and putme_pct is not None:
        putme = round(max(0, min(putme_pct, 100)) / 100 * d['putme_max'])
    pm = max(0, min(int(putme), d['putme_max'])) if putme is not None else pm_default
    picked, missing_ol = pick_olevel(grades, course, d['olevel_count'])
    op, ol_points = olevel_part(d, picked)
    cut = cutoff(d, university, course)
    out = {'university': d['university'], 'university_id': d['university_id'], 'abbreviation': d['abbreviation'],
           'course': course.name if course else '', 'course_id': course.id if course else None,
           'formula': d, 'jamb': js, 'jamb_used': j, 'putme_used': pm if d['putme_weight'] else None,
           'putme_default': pm_default, 'olevel': {'source': gsrc, 'subjects': [
               {'subject': s, 'grade': g, 'points': d['points'].get(g, 0)} for s, g, _ in picked],
               'part': round(op, 2), 'points': ol_points, 'missing': missing_ol},
           'cutoff': cut, 'reasons': [], 'tips': []}
    # can they be considered at all?
    have_jamb = set(student.jamb_subject_list)
    missing_jamb = [' or '.join(g) for g in (course.jamb_requirement_groups if course else [])
                    if not any(x in have_jamb for x in g)]
    if missing_jamb and have_jamb:
        out['reasons'].append('Your JAMB subjects don’t include ' + ', '.join(missing_jamb) + ', which this course needs.')
    if missing_ol and gsrc:
        out['reasons'].append('You need a credit (C6 or better) in ' + ', '.join(missing_ol) + '.')
    if j is not None and d['min_jamb'] and j < d['min_jamb']:
        out['reasons'].append(f"{d['university'] or 'This institution'} considers JAMB {d['min_jamb']} and above.")
    out['eligible'] = not out['reasons']
    if j is None:
        out.update(status='no_jamb', aggregate=None)
        return out
    agg, jp, pp = aggregate(d, j, pm, op)
    out.update(aggregate=agg, parts={'jamb': jp, 'putme': pp, 'olevel': round(op, 2)})
    if cut is None:
        out['status'] = 'no_cutoff'
        return out
    c = cut['aggregate']
    out['label'] = 'risky' if not out['eligible'] else label(agg, c)
    out['label_text'] = LABELS[out['label']]
    out['status'] = 'ok'
    out['gap'] = round(agg - c, 2)
    out['need_putme'] = needed_putme(d, j, op, c)
    out['safe_putme'] = needed_putme(d, j, op, c + MARGIN)
    out['need_jamb'] = needed_jamb(d, pm, op, c)
    out['safe_jamb'] = needed_jamb(d, pm, op, c + MARGIN)
    # tips
    if d['olevel_weight'] and picked:
        step = []
        for s, g, _ in picked:
            i = GRADES.index(g)
            if 0 < i < len(GRADES):
                better = GRADES[i - 1] if i <= 6 else 'C6'
                gain = (d['points'].get(better, 0) - d['points'].get(g, 0)) / (max(d['points'].values()) * d['olevel_count'] + d['sitting_bonus']) * d['olevel_weight']
                if gain > 0:
                    step.append((gain, s, g, better))
        if step:
            gain, s, g, better = max(step)
            out['tips'].append(f'Raising {s} from {g} to {better} adds {gain:.1f} to your aggregate.')
    if d['jamb_weight']:
        out['tips'].append(f"Every 10 more marks in JAMB adds {10 / 400 * d['jamb_weight']:.2f} to your aggregate.")
    return out


def choices(student):
    """The student's saved choices (1st and 2nd) as (university, course) pairs."""
    out = []
    for u, c in ((getattr(student, 'target_university', None), getattr(student, 'target_course', None)),
                 (getattr(student, 'target2_university', None), getattr(student, 'target2_course', None))):
        if u is not None and c is not None:
            out.append((u, c))
    return out


def options():
    """Institutions with a formula (first) and every institution, plus courses."""
    from models import University, Course, AdmissionFormula
    ensure_presets()
    set_ids = {f.university_id: f for f in AdmissionFormula.query.all()}
    unis = [{'id': u.id, 'name': u.name, 'abbreviation': u.abbreviation or '', 'formula': u.id in set_ids}
            for u in University.query.filter_by(is_active=True).order_by(University.name).all()]
    unis.sort(key=lambda u: (not u['formula'], u['name']))
    courses = [{'id': c.id, 'name': c.name} for c in Course.query.filter_by(is_active=True).order_by(Course.name).all()]
    return unis, courses


def page(student, args, session_id=None):
    """The student page: saved choices plus an optional "try another" choice."""
    from models import db, University, Course
    ensure_presets()
    scores = (jamb_score(student, session_id), olevel_grades(student, session_id))

    def num(k):
        try:
            return int(args.get(k)) if args.get(k) not in (None, '') else None
        except (TypeError, ValueError):
            return None
    pct, jamb = num('putme'), num('jamb')           # PUTME as a percentage, the same for every choice
    pct = round(EXPECTED_PUTME * 100) if pct is None else max(0, min(pct, 100))
    rows = [target(student, u, c, putme_pct=pct, jamb=jamb, _scores=scores) for u, c in choices(student)]
    tried = None
    uid, cid = num('university_id'), num('course_id')
    if uid and cid:
        u, c = db.session.get(University, uid), db.session.get(Course, cid)
        if u is not None and c is not None:
            tried = target(student, u, c, putme_pct=pct, jamb=jamb, _scores=scores)
    return {'jamb': scores[0], 'olevel_source': scores[1][1], 'choices': rows, 'tried': tried,
            'margin': MARGIN, 'putme_pct': pct, 'jamb_used': jamb if jamb is not None else (scores[0] or {}).get('score')}


def class_rows(students, session_id=None):
    """The teacher's list: each student's 1st choice with the default PUTME."""
    from utils import exam_insights as ei
    ids = [s.id for s in students]
    try:
        jb = ei._batch_projected_jamb(ids, session_id)
    except Exception:
        jb = {}
    out = []
    for s in students:
        ch = choices(s)
        j = jb.get(s.id)
        js = ({'score': int(round(j['score'])), 'source': j['source'],
               'label': 'JAMB result' if j['source'] == 'actual' else 'Mock JAMB'} if j else None)
        if js is None:
            try:
                from utils import study
                p = study.projection(s)
                if p and p.get('ready') and p.get('out_of') == 400:
                    js = {'score': int(p['total']), 'source': 'study', 'label': 'Practice'}
            except Exception:
                pass
        row = {'id': s.id, 'name': s.full_name if hasattr(s, 'full_name') else str(s), 'jamb': js}
        if ch:
            u, c = ch[0]
            t = target(s, u, c, _scores=(js, olevel_grades(s, session_id)), session_id=session_id)
            row.update(choice=f"{c.name}, {u.abbreviation or u.name}", aggregate=t.get('aggregate'),
                       cutoff=(t.get('cutoff') or {}).get('aggregate'), label=t.get('label'),
                       need_putme=t.get('need_putme'), putme_max=t['formula']['putme_max'],
                       putme_weight=t['formula']['putme_weight'], reasons=t['reasons'],
                       estimated=(t.get('cutoff') or {}).get('estimated'))
        out.append(row)
    return out
