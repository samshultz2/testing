"""Admission aggregate targets: each institution's way of turning JAMB, PUTME
and O'level grades into its admission aggregate, and what a student needs.

Every institution's method fits one shape, written the way they publish it:

    aggregate = JAMB × a  +  PUTME × b  +  (O'level points + one-sitting bonus) × c

e.g. UNIBEN "JAMB ÷ 8 + PUTME ÷ 2" (a = 1/8, b = 1/2, c = 0), UNN "0.9 × JAMB +
0.1 × screening score" where the screening score is the O'level points of the
four UTME subjects (A1 = 90 …) + 40 for one sitting, so UNN's aggregate is out
of 400. The aggregate is shown on the institution's own scale, and cut-offs are
entered on that scale.

The admin sets each institution's formula (Settings → Admission formulas) from
its admission notice. Twelve starting points come from published admission
guides (which disagree, and formulas change from year to year), so each starts
"not confirmed" until the admin checks it.

For a student and a choice (institution + course) this gives the aggregate
from their JAMB score (real, else the Mock JAMB prediction, else the study-area
estimate), their O'level grades (real WAEC, else the latest Mock WAEC) and an
expected PUTME score; the PUTME and JAMB scores needed; Safe / Borderline /
Risky against the course's cut-off; and what would stop them being considered.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction

GRADES = ('A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8', 'F9')
CREDITS = GRADES[:6]
CORE = ('English Language', 'Mathematics')
MARGIN_PCT = 3        # within 3% of the institution's scale either side of the cut-off is borderline
MARGIN = MARGIN_PCT   # on a scale of 100 that is 3 aggregate points
EXPECTED_PUTME = 0.6  # default expected PUTME score, as a share of its maximum
LABELS = {'safe': 'Safe', 'borderline': 'Borderline', 'risky': 'Risky'}
RULES = {'course': "English, Maths and the course's subjects", 'jamb': 'the four UTME (JAMB) subjects'}

STD_POINTS = {'A1': 6, 'B2': 5, 'B3': 4, 'C4': 3, 'C5': 2, 'C6': 1}
UNILAG_POINTS = {'A1': 4, 'B2': 3.6, 'B3': 3.2, 'C4': 2.8, 'C5': 2.4, 'C6': 2}
UNN_POINTS = {'A1': 90, 'B2': 80, 'B3': 70, 'C4': 60, 'C5': 50, 'C6': 40}
UNIZIK_POINTS = {'A1': 90, 'B2': 80, 'B3': 70, 'C4': 60, 'C5': 55, 'C6': 50}
LASU_POINTS = {'A1': 10, 'B2': 9, 'B3': 8, 'C4': 7, 'C5': 6, 'C6': 5}

_NO_OL = dict(olevel_mult=0, olevel_points=STD_POINTS, olevel_count=5, olevel_rule='course', sitting_bonus=0)
_50_50 = dict(jamb_mult=1 / 8, putme_mult=1 / 2, putme_max=100, **_NO_OL)
_JAMB_ONLY = dict(jamb_mult=1 / 4, putme_mult=0, putme_max=100, **_NO_OL)

# Starting points, by abbreviation in the institutions list, from published
# admission guides for 2025/2026 (none from the institutions themselves).
PRESETS = {
    'UNIBEN': dict(_50_50, min_jamb=200, session='2025/2026',
                   note="JAMB ÷ 8 + PUTME ÷ 2, out of 100. O'level is required but not scored. "
                        'Screening is for candidates with 200+ who chose UNIBEN first.'),
    'DELSU': dict(jamb_mult=0.175, putme_mult=0, putme_max=100, olevel_mult=1, olevel_points=STD_POINTS,
                  olevel_count=5, olevel_rule='course', sitting_bonus=0, min_jamb=160, session='2025/2026',
                  note="No PUTME test since 2025: JAMB 70% + O'level 30%, out of 100. "
                       "O'level: 5 subjects for the course, A1=6, B2=5, B3=4, C4=3, C5=2, C6=1 (out of 30)."),
    'UNIDEL': dict(_50_50, min_jamb=140, session='2025/2026',
                   note='Guides disagree (some say JAMB 50% + O\'level 50%); the common JAMB ÷ 8 + PUTME ÷ 2 is used. '
                        'In 2025 candidates with 140+ who chose UNIDEL first could apply.'),
    'AUCHIPOLY': dict(_50_50, min_jamb=120, session='2025/2026',
                      note='ND screening: JAMB ÷ 8 + screening score ÷ 2, out of 100. Guides give 120–160 as the lowest JAMB.'),
    'UNN': dict(jamb_mult=0.9, putme_mult=0, putme_max=100, olevel_mult=0.1, olevel_points=UNN_POINTS,
                olevel_count=4, olevel_rule='jamb', sitting_bonus=40, min_jamb=150, session='2025/2026',
                note='0.9 × JAMB + 0.1 × screening score, out of 400. The screening score is the O\'level points '
                     'of your four UTME subjects (A1=90, B2=80, B3=70, C4=60, C5=50, C6=40) + 40 for one sitting. '
                     'UNN plans a CBT screening for 2026/2027, which may change this.'),
    'UNIZIK': dict(jamb_mult=0.7, putme_mult=0, putme_max=100, olevel_mult=0.3, olevel_points=UNIZIK_POINTS,
                   olevel_count=4, olevel_rule='jamb', sitting_bonus=10, min_jamb=150, session='2025/2026',
                   note='0.7 × JAMB + 0.3 × (O\'level points + bonus), out of 391. O\'level: your four UTME '
                        'subjects, A1=90, B2=80, B3=70, C4=60, C5=55, C6=50, +10 for one sitting. No PUTME test.'),
    'UNILAG': dict(jamb_mult=1 / 8, putme_mult=0.75, putme_max=40, olevel_mult=1, olevel_points=UNILAG_POINTS,
                   olevel_count=5, olevel_rule='course', sitting_bonus=0, min_jamb=200, session='2025/2026',
                   note='JAMB ÷ 8 (50) + PUTME correct answers × 0.75 (40 questions, 30) + O\'level points (20), '
                        'out of 100. O\'level: 5 subjects for the course, A1=4, B2=3.6, B3=3.2, C4=2.8, C5=2.4, '
                        'C6=2. Some guides say JAMB ÷ 8 + PUTME ÷ 2.'),
    'UI': dict(_50_50, min_jamb=200, session='2025/2026',
               note="JAMB ÷ 8 + PUTME ÷ 2, out of 100 (e.g. JAMB 287 + PUTME 75 = 73.375). O'level is required "
                    'but not scored.'),
    'LASU': dict(jamb_mult=1 / 8, putme_mult=0, putme_max=100, olevel_mult=1, olevel_points=LASU_POINTS,
                 olevel_count=5, olevel_rule='course', sitting_bonus=0, min_jamb=195, session='2025/2026',
                 note="Screening by JAMB and O'level, no written PUTME: JAMB ÷ 8 (50) + O'level points (50), "
                      "out of 100. O'level: 5 subjects for the course, A1=10, B2=9, B3=8, C4=7, C5=6, C6=5. "
                      'Some guides use JAMB × 0.15 instead. Guides give 190–195 as the lowest JAMB.'),
    'UNIABUJA': dict(_50_50, min_jamb=180, session='2025/2026',
                     note='JAMB ÷ 8 + screening score ÷ 2, out of 100, the method most guides give. Guides disagree: '
                          "some say 2025 screening was online with JAMB 70% + O'level 30% and no written test."),
    'IUO': dict(_JAMB_ONLY, min_jamb=160, session='2025/2026',
                note="No published formula: screening reviews your uploaded JAMB and O'level results, so JAMB "
                     '÷ 4 (out of 100) is used. Guides give 150–180 as the lowest JAMB; Medicine and Law ask 200.'),
    'BIU': dict(_JAMB_ONLY, min_jamb=150, session='2025/2026',
                note="No PUTME test: admission by JAMB score with BIU as first choice and the O'level "
                     'requirements, so JAMB ÷ 4 (out of 100). Medicine, Law and Nursing ask 200.'),
}

# Earlier starting formulas, as (JAMB, PUTME, O'level) weights. An unconfirmed
# formula still exactly like one of these is moved to the current preset; one
# the admin edited or checked is kept.
OLD_PRESETS = {
    'UNIBEN': [(50, 50, 0)], 'DELSU': [(50, 50, 0), (70, 0, 30)], 'UNIDEL': [(50, 50, 0)],
    'AUCHIPOLY': [(50, 50, 0)], 'UNN': [(60, 40, 0)], 'UNIZIK': [(70, 0, 30)], 'UNILAG': [(50, 30, 20)],
    'UI': [(50, 50, 0)], 'IUO': [(50, 50, 0)], 'BIU': [(100, 0, 0)],
}

TEXT_FIELDS = ('session', 'note')


# ---- formulas -----------------------------------------------------------------
def _apply(f, p):
    p = dict(p)
    f.olevel_points = json.dumps(p.pop('olevel_points', STD_POINTS))
    for k, v in p.items():
        setattr(f, k, v)
    # keep the old weight columns filled (shares of the scale), for older code
    d = _mults(f)
    sc = _scale(d) or 1
    f.jamb_weight = round(400 * d['jamb_mult'] / sc * 100, 2)
    f.putme_weight = round(d['putme_max'] * d['putme_mult'] / sc * 100, 2)
    f.olevel_weight = round(_ol_top(d) * d['olevel_mult'] / sc * 100, 2)


def ensure_presets(cached=False):
    """Load the starting formulas once, for institutions that have none, and
    move untouched old starting formulas to the current ones. Never changes a
    formula the admin edited or checked."""
    from models import db, University, AdmissionFormula
    import time as _time
    school = str(db.session.get_bind().url)
    if cached and _time.monotonic() - _PRESETS_CHECKED.get(school, -1e9) < 600:
        return 0                     # a student page: checked in the last 10 minutes
    try:
        rows = AdmissionFormula.query.all()
        have = {f.university_id for f in rows}
        changed = 0
        for f in rows:
            u = f.university
            abbr = (u.abbreviation or '') if u else ''
            if f.confirmed or f.jamb_mult is not None or abbr not in PRESETS:
                continue
            w = (float(f.jamb_weight or 0), float(f.putme_weight or 0), float(f.olevel_weight or 0))
            if w in [tuple(map(float, o)) for o in OLD_PRESETS.get(abbr, [])]:
                _apply(f, PRESETS[abbr])
                changed += 1
        unis = {}
        for u in University.query.filter(University.abbreviation.in_(list(PRESETS))).order_by(University.id).all():
            unis.setdefault(u.abbreviation, u)        # one query, not one per institution
        for abbr, p in PRESETS.items():
            u = unis.get(abbr)
            if u is None or u.id in have:
                continue
            f = AdmissionFormula(university_id=u.id, confirmed=False)
            _apply(f, p)
            db.session.add(f)
            changed += 1
        if changed:
            db.session.commit()
        _PRESETS_CHECKED[school] = _time.monotonic()
        return changed
    except Exception:
        db.session.rollback()
        return 0


_PRESETS_CHECKED = {}                # school database -> when ensure_presets last ran


def points_of(f):
    try:
        pts = json.loads(f.olevel_points or '') if f is not None else None
    except (TypeError, ValueError):
        pts = None
    pts = pts or STD_POINTS
    return {g: float(pts.get(g, 0) or 0) for g in GRADES}


def _ol_top(d):
    """The most O'level points possible, bonus included."""
    pts = d['points'] if 'points' in d else None
    top = max(pts.values()) if pts else 0
    return top * d['olevel_count'] + d['sitting_bonus']


def _scale(d):
    return 400 * d['jamb_mult'] + d['putme_max'] * d['putme_mult'] + _ol_top(d) * d['olevel_mult']


def _mults(f):
    """The formula's numbers. A formula saved before multipliers existed is
    read from its weights (each part's share of 100)."""
    pts = points_of(f)
    d = dict(putme_max=int(f.putme_max or 100), olevel_count=int(f.olevel_count or 5),
             sitting_bonus=float(f.sitting_bonus or 0), points=pts,
             olevel_rule=(getattr(f, 'olevel_rule', None) or 'course'))
    if f.jamb_mult is not None:
        d.update(jamb_mult=float(f.jamb_mult or 0), putme_mult=float(f.putme_mult or 0),
                 olevel_mult=float(f.olevel_mult or 0))
    else:
        top = max(pts.values()) * d['olevel_count'] + d['sitting_bonus']
        d.update(jamb_mult=float(f.jamb_weight or 0) / 400,
                 putme_mult=float(f.putme_weight or 0) / d['putme_max'],
                 olevel_mult=(float(f.olevel_weight or 0) / top) if top else 0.0)
    return d


def mult_text(m):
    """1/8 → "÷ 8", 0.9 → "× 0.9"."""
    if not m:
        return ''
    inv = 1 / m
    if inv > 1 and abs(inv - round(inv)) < 1e-6 and round(inv) % 10:
        return '÷ %d' % round(inv)
    return '× %s' % ('%.4f' % m).rstrip('0').rstrip('.')


def mult_input(m):
    """A multiplier as the admin would type it: 1/8 → "÷ 8", 0.9 → "0.9"."""
    t = mult_text(m)
    return t if t.startswith('÷') else (t[2:] if t else '0')


def formula_dict(f, university=None):
    """A plain dict for pages and the app; ``f`` None gives the common 50/50."""
    u = university or (f.university if f is not None else None)
    if f is None:
        d = dict(jamb_mult=1 / 8, putme_mult=1 / 2, putme_max=100, olevel_mult=0.0, olevel_count=5,
                 olevel_rule='course', sitting_bonus=0.0, points=points_of(None), min_jamb=150,
                 session='', note='', confirmed=False, set=False)
    else:
        d = _mults(f)
        d.update(min_jamb=int(f.min_jamb or 0), session=f.session or '', note=f.note or '',
                 confirmed=bool(f.confirmed), set=True)
    sc = _scale(d)
    d['scale'] = round(sc, 2)
    d['margin'] = round(sc * MARGIN_PCT / 100, 2)
    d['olevel_top'] = _ol_top(d)
    # each part's share of the whole, for a one-line summary
    d['jamb_weight'] = round(400 * d['jamb_mult'] / sc * 100, 1) if sc else 0
    d['putme_weight'] = round(d['putme_max'] * d['putme_mult'] / sc * 100, 1) if sc else 0
    d['olevel_weight'] = round(d['olevel_top'] * d['olevel_mult'] / sc * 100, 1) if sc else 0
    d['university_id'] = u.id if u else None
    d['university'] = (u.name if u else '')
    d['abbreviation'] = (u.abbreviation or '') if u else ''
    d['jamb_text'] = mult_text(d['jamb_mult'])
    d['putme_text'] = mult_text(d['putme_mult'])
    d['olevel_text'] = '' if abs(d['olevel_mult'] - 1) < 1e-9 else mult_text(d['olevel_mult'])
    d['text'] = formula_text(d)
    d['summary'] = summary(d)
    return d


def formula_text(d):
    parts = ['JAMB ' + mult_text(d['jamb_mult'])]
    if d['putme_mult']:
        parts.append('PUTME ' + mult_text(d['putme_mult']) + (f" (out of {d['putme_max']})" if d['putme_max'] != 100 else ''))
    if d['olevel_mult']:
        ol = "O'level points" + (' + bonus' if d['sitting_bonus'] else '')
        if abs(d['olevel_mult'] - 1) < 1e-9:
            parts.append(ol)
        else:
            parts.append((f'({ol}) ' if d['sitting_bonus'] else ol + ' ') + mult_text(d['olevel_mult']))
    return ' + '.join(parts)


def summary(d):
    parts = []
    for k, name in (('jamb_weight', 'JAMB'), ('putme_weight', 'PUTME'), ('olevel_weight', "O'level")):
        if d[k]:
            parts.append(f'{name} {d[k]:g}%')
    out = ' + '.join(parts) or '—'
    if abs(d['scale'] - 100) > 0.01:
        out += f" · out of {d['scale']:g}"
    return out


def formula_for(university):
    from models import AdmissionFormula
    if university is None:
        return None
    return AdmissionFormula.query.filter_by(university_id=university.id).first()


def parse_num(raw):
    """"1/8", "0.125", "÷8" or "8" after ÷ → a float; ValueError if not a number."""
    s = str(raw or '').strip().replace(' ', '')
    if not s:
        return 0.0
    if s.startswith('÷'):
        return 1 / float(Fraction(s[1:]))
    return float(Fraction(s))


def save_formula(university_id, form):
    """Save the admin's form. Returns (formula, error)."""
    from models import db, University, AdmissionFormula
    u = db.session.get(University, int(university_id))
    if u is None:
        return None, 'Choose an institution.'
    names = {'jamb_mult': 'JAMB multiplier', 'putme_mult': 'PUTME multiplier', 'olevel_mult': "O'level multiplier",
             'putme_max': 'PUTME marked out of', 'olevel_count': 'subjects counted',
             'sitting_bonus': 'one-sitting bonus', 'min_jamb': 'lowest JAMB'}

    def num(k, lo, hi):
        try:
            v = parse_num(form.get(k))
        except (ValueError, ZeroDivisionError):
            raise ValueError(k)
        if not (lo <= v <= hi):
            raise ValueError(k)
        return v
    try:
        jm, pmm, om = num('jamb_mult', 0, 10), num('putme_mult', 0, 100), num('olevel_mult', 0, 100)
        pmax = int(num('putme_max', 1, 1000) or 100)
        cnt = int(num('olevel_count', 1, 9) or 5)
        bonus = num('sitting_bonus', 0, 1000)
        mj = int(num('min_jamb', 0, 400))
        pts = {g: num('pt_' + g, 0, 1000) for g in CREDITS}
    except ValueError as e:
        k = str(e)
        return None, f'Check the value for {names.get(k, k.replace("pt_", "grade "))}.'
    if jm <= 0:
        return None, 'JAMB must count for something.'
    if om and not any(pts.values()):
        return None, "Give O'level grades their points."
    rule = form.get('olevel_rule') if form.get('olevel_rule') in RULES else 'course'
    f = AdmissionFormula.query.filter_by(university_id=u.id).first()
    if f is None:
        f = AdmissionFormula(university_id=u.id)
        db.session.add(f)
    _apply(f, dict(jamb_mult=jm, putme_mult=pmm, olevel_mult=om, putme_max=pmax, olevel_count=cnt,
                   olevel_rule=rule, sitting_bonus=bonus, min_jamb=mj, olevel_points=pts))
    f.session = (form.get('session') or '').strip()[:20] or None
    f.note = (form.get('note') or '').strip()[:600] or None
    f.confirmed = bool(form.get('confirmed'))
    db.session.commit()
    return f, None


# ---- the student's scores -----------------------------------------------------
PRACTICE_DAYS = 28        # "recent" practice window for the trend
PRACTICE_TREND_MIN = 20   # answers needed in each window before a trend counts
PRACTICE_TREND_CAP = 25   # most a practice trend can move the score, in JAMB points


def practice_trend(student, days=PRACTICE_DAYS):
    """How practice accuracy in the JAMB subjects has moved: the last `days`
    against everything before. {'recent', 'before', 'change' (percentage
    points), 'points' (JAMB points it adds or takes off), 'days'} or None."""
    from datetime import datetime, timedelta
    from sqlalchemy import func
    from models import db, StudyAnswer
    from utils import study
    try:
        subs = [x['id'] for x in study.daily_subjects(student)]
    except Exception:
        subs = []
    if not subs:
        return None
    from utils import timeutil
    since = timeutil.now() - timedelta(days=days)
    def acc(*cond):
        n, c = (db.session.query(func.count(StudyAnswer.id), func.sum(func.cast(StudyAnswer.is_correct, db.Integer)))
                .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id.in_(subs), *cond).one())
        return (n or 0), (100.0 * (c or 0) / n if n else None)
    nr, ar = acc(StudyAnswer.created_at >= since)
    nb, ab = acc(StudyAnswer.created_at < since)
    if nr < PRACTICE_TREND_MIN or nb < PRACTICE_TREND_MIN:
        return None
    change = ar - ab
    # 4 subjects × 100: a point of accuracy is worth 4 JAMB points; half of it
    # counts, since the practice estimate already includes the recent answers.
    pts = max(-PRACTICE_TREND_CAP, min(PRACTICE_TREND_CAP, round(change * 2)))
    return {'recent': round(ar), 'before': round(ab), 'change': round(change, 1), 'points': pts, 'days': days}


def _practice_weight(answered, mock_date):
    """How much the practice estimate counts next to the Mock JAMB prediction:
    more with more answers, and more again when the latest mock is old."""
    from datetime import date
    w = 0.2 if answered < 60 else (0.3 if answered < 200 else 0.4)
    from utils import timeutil
    if mock_date and (timeutil.today() - mock_date).days > 42:
        w += 0.15
    return w


def _trend_text(t):
    if not t or not t['points']:
        return ''
    return ' (accuracy %s from %d%% to %d%% in the last %d weeks, %+d)' % (
        'up' if t['change'] > 0 else 'down', t['before'], t['recent'], t['days'] // 7, t['points'])


def jamb_score(student, session_id=None, _mock=None):
    """{'score', 'source', 'label', 'detail', 'parts'} or None.

    Real JAMB as soon as one is recorded. Until then the Mock JAMB prediction
    (recent mocks count more, a rising or falling trend moves it) blended with
    the practice-test estimate, which is itself moved by how practice accuracy
    has changed over the last four weeks. With no Mock JAMB prediction, the
    practice estimate (with the one mock, if any) alone."""
    from utils import exam_insights as ei
    if _mock is None:
        try:
            _mock = ei.projected_jamb(student, session_id)
        except Exception:
            _mock = None
    j = _mock
    if j and j.get('score') is not None and j['source'] == 'actual':
        return {'score': int(round(j['score'])), 'source': 'actual', 'label': 'Your JAMB result',
                'detail': '', 'parts': None}
    from utils import study
    trend = None
    try:
        trend = practice_trend(student)
    except Exception:
        trend = None
    if j and j.get('score') is not None:
        mock = int(round(j['score']))
        try:
            p = study.projection(student, with_mock=False)
        except Exception:
            p = None
        if not (p and p.get('ready') and p.get('out_of') == 400):
            if trend and trend['points']:      # no full practice estimate, but a clear practice trend
                score = max(0, min(400, mock + round(trend['points'] / 2)))
                return {'score': score, 'source': 'mock', 'label': 'Predicted from your Mock JAMB and practice',
                        'detail': 'Mock JAMB %d%s' % (mock, _trend_text(trend)),
                        'parts': {'mock': mock, 'practice': None, 'practice_weight': 0, 'trend': trend}}
            return {'score': mock, 'source': 'mock', 'label': 'Predicted from your Mock JAMB',
                    'detail': '', 'parts': {'mock': mock, 'practice': None, 'practice_weight': 0, 'trend': None}}
        practice = max(0, min(400, int(p['total']) + (trend['points'] if trend else 0)))
        last = study.latest_mock(student)
        w = _practice_weight(p.get('answered') or 0, last.get('date') if last else None)
        score = int(round((1 - w) * mock + w * practice))
        return {'score': score, 'source': 'mock', 'label': 'Predicted from your Mock JAMB and practice',
                'detail': 'Mock JAMB %d and practice tests %d%s; practice counts %d%%' % (
                    mock, practice, _trend_text(trend), round(w * 100)),
                'parts': {'mock': mock, 'practice': practice, 'practice_weight': round(w * 100), 'trend': trend}}
    try:
        p = study.projection(student)
    except Exception:
        p = None
    if p and p.get('ready') and p.get('out_of') == 400:
        score = max(0, min(400, int(p['total']) + (trend['points'] if trend else 0)))
        return {'score': score, 'source': 'study', 'label': 'Estimated from your practice',
                'detail': ('Practice tests %d%s' % (int(p['total']), _trend_text(trend))) if trend and trend['points'] else '',
                'parts': {'mock': None, 'practice': score, 'practice_weight': 100, 'trend': trend}}
    return None


def olevel_grades(student, session_id=None):
    """({subject: (grade, sitting)}, source) — real WAEC (best grade per subject
    across sittings) as soon as any is recorded, else the latest Mock WAEC grade
    per subject (this session's, else the most recent earlier one); ({}, None)."""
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
    base = MockWAECResult.query.filter_by(student_id=student.id).join(MockWAECExam)
    order = (MockWAECExam.session_id.desc(), MockWAECExam.exam_number.desc(), MockWAECResult.id.desc())
    # This session's mocks first; with none yet, their most recent from an
    # earlier session (e.g. SSS2's) rather than nothing.
    for q in ((base.filter(MockWAECExam.session_id == session_id),) if session_id else ()) + (base,):
        out = {}
        for r in q.order_by(*order).all():
            g = (r.grade or '').upper()
            if r.subject not in out and g in GRADES:
                out[r.subject] = (g, 'mock')
        if out:
            return out, 'mock'
    return {}, None


def _course_slots(course):
    slots = [[s] for s in CORE]
    for g in (course.waec_requirement_groups if course is not None else []):
        if not any(set(g) <= set(s) for s in slots) and not any(x in CORE for x in g):
            slots.append(g)
    return slots


def missing_credits(grades, course):
    """The O'level credits the course needs that the student doesn't have."""
    out = []
    for alts in _course_slots(course):
        if not any(grades.get(s, ('F9',))[0] in CREDITS for s in alts):
            out.append(' or '.join(alts))
    return out


def pick_olevel(grades, course, count=5, rule='course', jamb_subjects=None):
    """The subjects that score, [(subject, grade, sitting)].
    'course': English, Maths and the course's subjects first (best of any
    alternatives), then the student's best others, up to ``count``.
    'jamb': the student's UTME subjects (English + their three), else the
    course's UTME subjects."""
    rank = lambda s: GRADES.index(grades[s][0])
    picked, used = [], set()
    if rule == 'jamb':
        subs = list(jamb_subjects or [])
        if not subs and course is not None:
            subs = ['English Language'] + [g[0] for g in course.jamb_requirement_groups if g and g[0] != 'English Language']
        if 'English Language' not in subs:
            subs = ['English Language'] + subs
        for s in subs[:count]:
            if s in grades:
                picked.append((s, grades[s][0], grades[s][1]))
            else:
                picked.append((s, '—', None))
        return picked
    for alts in _course_slots(course):
        have = [s for s in alts if s in grades and s not in used]
        if have:
            best = min(have, key=rank)
            used.add(best)
            picked.append((best, grades[best][0], grades[best][1]))
    for s in sorted((s for s in grades if s not in used), key=rank):
        if len(picked) >= count:
            break
        picked.append((s, grades[s][0], grades[s][1]))
    return picked[:count]


def olevel_part(d, picked):
    """(the O'level part of the aggregate, the points behind it incl. bonus)."""
    if not d['olevel_mult']:
        return 0.0, 0.0
    pts = d['points']
    got = sum(pts.get(g, 0) for _, g, _ in picked[:d['olevel_count']])
    sittings = {s for _, g, s in picked if g in CREDITS}
    one = bool(picked) and len(sittings) <= 1 and all(g in GRADES for _, g, _ in picked)
    bonus = d['sitting_bonus'] if (d['sitting_bonus'] and one) else 0
    return (got + bonus) * d['olevel_mult'], got + bonus


def aggregate(d, jamb, putme, ol_part):
    j = max(0, min(jamb or 0, 400)) * d['jamb_mult']
    p = max(0, min(putme or 0, d['putme_max'])) * d['putme_mult'] if d['putme_mult'] else 0
    return round(j + p + ol_part, 2), round(j, 2), round(p, 2)


def needed_putme(d, jamb, ol_part, goal):
    """The PUTME score that reaches ``goal``: 0 if already there, None if out of reach."""
    if not d['putme_mult']:
        return None
    rest = goal - aggregate(d, jamb, 0, ol_part)[0]
    if rest <= 0:
        return 0
    need = math.ceil(rest / d['putme_mult'] - 1e-9)
    return need if need <= d['putme_max'] else None


def needed_jamb(d, putme, ol_part, goal):
    """The JAMB score that reaches ``goal`` with that PUTME score (at least the
    minimum), None if out of reach."""
    rest = goal - aggregate(d, 0, putme, ol_part)[0]
    need = max(math.ceil(rest / d['jamb_mult'] - 1e-9), d['min_jamb'] or 0, 0)
    return need if need <= 400 else None


def cutoff(d, university, course):
    """{'aggregate', 'estimated', 'session', 'jamb'} for a course, or None.
    An admin-entered aggregate, else an estimate: the aggregate of a candidate
    on the course's JAMB cut-off, the same share in PUTME, B3s in one sitting."""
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


def label(agg, cut, margin=MARGIN):
    if agg >= cut + margin:
        return 'safe'
    if agg >= cut - margin:
        return 'borderline'
    return 'risky'


def _fmt(x):
    return ('%.2f' % x).rstrip('0').rstrip('.')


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
    picked = pick_olevel(grades, course, d['olevel_count'], d['olevel_rule'], student.jamb_subject_list)
    missing_ol = missing_credits(grades, course) if gsrc else []
    op, ol_points = olevel_part(d, picked)
    cut = cutoff(d, university, course)
    margin = d['margin']
    out = {'university': d['university'], 'university_id': d['university_id'], 'abbreviation': d['abbreviation'],
           'course': course.name if course else '', 'course_id': course.id if course else None,
           'formula': d, 'jamb': js, 'jamb_used': j, 'putme_used': pm if d['putme_mult'] else None,
           'putme_default': pm_default, 'margin': margin, 'scale': d['scale'],
           'olevel': {'source': gsrc, 'rule': d['olevel_rule'], 'rule_text': RULES[d['olevel_rule']],
                      'subjects': [{'subject': s, 'grade': g, 'points': d['points'].get(g, 0)} for s, g, _ in picked],
                      'part': round(op, 2), 'points': ol_points},
           'cutoff': cut, 'reasons': [], 'tips': []}
    have_jamb = set(student.jamb_subject_list)
    missing_jamb = [' or '.join(g) for g in (course.jamb_requirement_groups if course else [])
                    if not any(x in have_jamb for x in g)]
    if missing_jamb and have_jamb:
        out['reasons'].append('Your JAMB subjects don’t include ' + ', '.join(missing_jamb) + ', which this course needs.')
    if missing_ol:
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
    out['label'] = 'risky' if not out['eligible'] else label(agg, c, margin)
    out['label_text'] = LABELS[out['label']]
    out['status'] = 'ok'
    out['gap'] = round(agg - c, 2)
    # the target: the cut-off plus the margin, where "Safe" starts
    out['target'] = round(c + margin, 2)
    out['to_target'] = round(agg - out['target'], 2)
    out['progress'] = round(max(0.0, min(100.0, agg / out['target'] * 100)), 1) if out['target'] > 0 else None
    out['need_putme'] = needed_putme(d, j, op, c)
    out['safe_putme'] = needed_putme(d, j, op, c + margin)
    out['need_jamb'] = needed_jamb(d, pm, op, c)
    out['safe_jamb'] = needed_jamb(d, pm, op, c + margin)
    if d['olevel_mult'] and picked:
        step = []
        for s, g, _ in picked:
            if g not in GRADES or g == 'A1':
                continue
            i = GRADES.index(g)
            better = GRADES[i - 1] if i <= 6 else 'C6'
            gain = (d['points'].get(better, 0) - d['points'].get(g, 0)) * d['olevel_mult']
            if gain > 0:
                step.append((gain, s, g, better))
        if step:
            gain, s, g, better = max(step)
            out['tips'].append(f'Raising {s} from {g} to {better} adds {_fmt(gain)} to your aggregate.')
    out['tips'].append(f"Every 10 more marks in JAMB adds {_fmt(10 * d['jamb_mult'])} to your aggregate.")
    return out


def choices(student):
    """The student's saved choices (1st and 2nd) as (university, course) pairs."""
    out = []
    for u, c in ((getattr(student, 'target_university', None), getattr(student, 'target_course', None)),
                 (getattr(student, 'target2_university', None), getattr(student, 'target2_course', None))):
        if u is not None and c is not None:
            out.append((u, c))
    return out


def page(student, args, session_id=None):
    """The student page: only the choices on the student's profile (1st and
    2nd), never other institutions or courses."""
    ensure_presets(cached=True)
    scores = (jamb_score(student, session_id), olevel_grades(student, session_id))

    def num(k):
        try:
            return int(args.get(k)) if args.get(k) not in (None, '') else None
        except (TypeError, ValueError):
            return None
    pct, jamb = num('putme'), num('jamb')           # PUTME as a percentage, the same for every choice
    pct = round(EXPECTED_PUTME * 100) if pct is None else max(0, min(pct, 100))
    if jamb is not None:
        jamb = max(0, min(jamb, 400))
    rows = [target(student, u, c, putme_pct=pct, jamb=jamb, _scores=scores) for u, c in choices(student)]
    return {'jamb': scores[0], 'olevel_source': scores[1][1], 'choices': rows, 'tried': None,
            'margin': MARGIN_PCT, 'margin_pct': MARGIN_PCT, 'putme_pct': pct,
            'jamb_used': jamb if jamb is not None else (scores[0] or {}).get('score')}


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
        try:
            js = jamb_score(s, session_id, _mock=j or {})
        except Exception:
            js = None
        if js:
            js = dict(js, label={'actual': 'JAMB result', 'mock': 'Mock JAMB + practice' if js['parts'] and js['parts'].get('practice_weight') else 'Mock JAMB',
                                 'study': 'Practice'}[js['source']])
        row = {'id': s.id, 'name': s.full_name if hasattr(s, 'full_name') else str(s), 'jamb': js}
        if ch:
            u, c = ch[0]
            t = target(s, u, c, _scores=(js, olevel_grades(s, session_id)), session_id=session_id)
            row.update(choice=f"{c.name}, {u.abbreviation or u.name}", aggregate=t.get('aggregate'),
                       cutoff=(t.get('cutoff') or {}).get('aggregate'), label=t.get('label'),
                       target=t.get('target'), to_target=t.get('to_target'), progress=t.get('progress'),
                       need_putme=t.get('need_putme'), putme_max=t['formula']['putme_max'],
                       putme_weight=t['formula']['putme_mult'], reasons=t['reasons'], scale=t['scale'],
                       estimated=(t.get('cutoff') or {}).get('estimated'))
        out.append(row)
    return out


def student_view(student, args=None, session_id=None):
    """One student, for staff: each choice's target aggregate, the student's
    current aggregate and how far apart they are, with the working."""
    ensure_presets(cached=True)
    args = args or {}
    scores = (jamb_score(student, session_id), olevel_grades(student, session_id))
    try:
        pct = int(args.get('putme')) if args.get('putme') not in (None, '') else None
    except (TypeError, ValueError):
        pct = None
    pct = round(EXPECTED_PUTME * 100) if pct is None else max(0, min(pct, 100))
    rows = [target(student, u, c, putme_pct=pct, _scores=scores) for u, c in choices(student)]
    for t, head in zip(rows, ('1st choice', '2nd choice')):
        t['head'] = head
    return {'id': student.id, 'name': student.full_name if hasattr(student, 'full_name') else str(student),
            'jamb': scores[0], 'olevel_source': scores[1][1], 'choices': rows, 'putme_pct': pct,
            'margin_pct': MARGIN_PCT}

