"""How a student is doing in each subject, for staff: the level now, growth
or decline, and what needs work.

Evidence, per subject:
  * study area practice: accuracy week by week (repeats of the same
    question count less, like the topic tables, utils/study_fresh.py), the
    last 4 weeks against the 4 before, and the weekly trend;
  * school mocks (Mock JAMB sittings): the subject's score per sitting;
  * school CBT tests: the score per test;
  * term results: the total per term.

Read only."""
from __future__ import annotations

from datetime import timedelta

WEEKS = 8
MIN_WEEK = 5              # answers in a week before its accuracy counts
STEADY = 3                # points of change that still count as steady
STALE_DAYS = 14           # not practised this long: a reminder


def _pct(c, t):
    return round(100.0 * c / t) if t else None


def _direction(change):
    if change is None:
        return 'new'
    return 'improving' if change >= STEADY else 'declining' if change <= -STEADY else 'steady'


def _slope(points):
    """Least-squares change per step of (x, y) points, or None."""
    pts = [(x, y) for x, y in points if y is not None]
    if len(pts) < 3:
        return None
    n = len(pts)
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    den = sum((x - mx) ** 2 for x, _ in pts)
    return round(sum((x - mx) * (y - my) for x, y in pts) / den, 1) if den else None


def _study(student, now, names):
    """{subject_id: {...}} from the study area answers of the last WEEKS weeks."""
    from models import db, StudyAnswer as A
    from utils import study_fresh as sf
    start = now - timedelta(weeks=WEEKS)
    rows = (db.session.query(A.subject_id, A.question_id, A.is_correct, A.seconds, A.id, A.created_at)
            .filter(A.student_id == student.id).order_by(A.id).all())
    if not rows:
        return {}
    variants = sf.variant_ids(student)
    by_subject = {}
    for sid, qid, ok, secs, aid, at in rows:
        by_subject.setdefault(sid, []).append((qid, ok, secs, aid, at))
    out = {}
    for sid, items in by_subject.items():
        # every try is numbered against all earlier tries (so repeats from
        # before the window still count as repeats), then bucketed by week
        keyed = []
        for qid, ok, secs, aid, at in items:
            wk = (WEEKS - 1 - int((now - at).days // 7)) if at and at >= start else None
            keyed.append(((('w', wk) if wk is not None else ('old', 0)), qid, ok, secs, aid))
        t = sf.tally(keyed, variants)
        weekly, counts = [], []
        for w in range(WEEKS):
            tl = t.get(('w', w))
            counts.append(tl.n if tl else 0)
            weekly.append(tl.accuracy() if tl and tl.n >= MIN_WEEK else None)
        recent = [t.get(('w', w)) for w in range(WEEKS // 2, WEEKS)]
        before = [t.get(('w', w)) for w in range(WEEKS // 2)]

        def acc(parts):
            c = sum(p.wr for p in parts if p)
            n = sum(p.w for p in parts if p)
            return round(100 * c / n) if n else None

        n_recent = sum(p.n for p in recent if p)
        n_before = sum(p.n for p in before if p)
        a_recent = acc(recent) if n_recent >= MIN_WEEK else None
        a_before = acc(before) if n_before >= MIN_WEEK else None
        last = max((at for *_x, at in items if at), default=None)
        out[sid] = {'name': names.get(sid, 'Subject'), 'weekly': weekly, 'counts': counts,
                    'recent': a_recent, 'before': a_before, 'n_recent': n_recent, 'n_total': len(items),
                    'change': (a_recent - a_before) if a_recent is not None and a_before is not None else None,
                    'slope': _slope(list(enumerate(weekly))), 'last': last}
    return out


def _mocks(student):
    """{subject name: [(label, percent)]} oldest first, from submitted school mocks."""
    from models import db, MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion as Q, Subject
    out = {}
    try:
        rows = (db.session.query(MockJAMBAttempt.id, MockJAMBAttempt.submitted_at, Subject.name,
                                 db.func.sum(db.case((MockJAMBAnswer.is_correct.is_(True), 1), else_=0)),
                                 db.func.count(MockJAMBAnswer.id))
                .join(MockJAMBAnswer, MockJAMBAnswer.attempt_id == MockJAMBAttempt.id)
                .join(Q, Q.id == MockJAMBAnswer.question_id).join(Subject, Subject.id == Q.subject_id)
                .filter(MockJAMBAttempt.student_id == student.id, MockJAMBAttempt.status == 'Submitted')
                .group_by(MockJAMBAttempt.id, MockJAMBAttempt.submitted_at, Subject.name)
                .order_by(MockJAMBAttempt.submitted_at).all())
    except Exception:
        db.session.rollback()
        return out
    for _aid, at, name, c, n in rows:
        if n:
            out.setdefault(name, []).append((at.strftime('%d %b') if at else 'Mock', _pct(c or 0, n)))
    return out


def _cbt(student):
    """{subject name: [(label, percent)]} from submitted school CBT tests."""
    from models import db, CBTAttempt, CBTExam, Subject
    out = {}
    try:
        rows = (db.session.query(CBTAttempt.submitted_at, CBTAttempt.score, CBTAttempt.total, CBTExam.title, Subject.name)
                .join(CBTExam, CBTExam.id == CBTAttempt.exam_id).join(Subject, Subject.id == CBTExam.subject_id)
                .filter(CBTAttempt.student_id == student.id, CBTAttempt.submitted_at.isnot(None))
                .order_by(CBTAttempt.submitted_at).all())
    except Exception:
        db.session.rollback()
        return out
    for at, score, total, title, name in rows:
        if total:
            out.setdefault(name, []).append(((title or 'Test')[:30], round(100.0 * (score or 0) / total)))
    return out


def _terms(student):
    """{subject name: [(term label, total)]} oldest first."""
    from models import db, TermResult, Term, ClassSubject, Subject
    out = {}
    try:
        rows = (db.session.query(Term.id, Term.name, TermResult.total_score, Subject.name)
                .join(TermResult, TermResult.term_id == Term.id)
                .join(ClassSubject, ClassSubject.id == TermResult.class_subject_id)
                .join(Subject, Subject.id == ClassSubject.subject_id)
                .filter(TermResult.student_id == student.id, TermResult.total_score.isnot(None))
                .order_by(Term.id).all())
    except Exception:
        db.session.rollback()
        return out
    for _tid, tname, total, name in rows:
        out.setdefault(name, []).append((tname, round(total)))
    return out


def _series_change(points):
    """Last against the one before, in points (percent or score)."""
    vals = [v for _l, v in points if v is not None]
    return (vals[-1] - vals[-2]) if len(vals) >= 2 else None


def performance(student, now=None, weak_topics=True):
    """Per-subject level, growth or decline, weakest topics and a short
    'what needs work' list, plus an overall line."""
    from models import Subject, local_now
    now = now or local_now()
    names = {s.id: s.name for s in Subject.query.all()}
    ids = {v: k for k, v in names.items()}
    study = _study(student, now, names)
    mocks, cbt, terms = _mocks(student), _cbt(student), _terms(student)
    subjects = {}
    for sid, st in study.items():
        subjects[st['name']] = {'id': sid, 'name': st['name'], 'study': st}
    for src, data in (('mocks', mocks), ('cbt', cbt), ('terms', terms)):
        for name, pts in data.items():
            subjects.setdefault(name, {'id': ids.get(name), 'name': name})[src] = pts
    rows = []
    for s in subjects.values():
        st = s.get('study')
        changes = []                                # (points, what)
        if st and st['change'] is not None:
            changes.append((st['change'], 'practice'))
        for src, what in (('mocks', 'mocks'), ('cbt', 'tests'), ('terms', 'term results')):
            ch = _series_change(s.get(src) or [])
            if ch is not None:
                changes.append((ch, what))
        # the level: recent practice, else the latest mock / test
        level = st['recent'] if st and st['recent'] is not None else None
        if level is None:
            for src in ('mocks', 'cbt'):
                if s.get(src):
                    level = s[src][-1][1]
                    break
        change = round(sum(c for c, _w in changes) / len(changes)) if changes else None
        s.update(level=level, change=change, direction=_direction(change), changes=changes,
                 stale=bool(st and st['last'] and (now - st['last']).days >= STALE_DAYS),
                 last=st['last'] if st else None, weak=[], memorised=False)
        if weak_topics and s['id'] and st:
            try:
                from utils import study
                ts = study.topic_stats(student, s['id'])
                s['weak'] = sorted((t for t in ts if t['weak'] and not t['uncoded']),
                                   key=lambda t: t['accuracy'])[:3]
                s['memorised'] = any(t.get('memorised') for t in ts)
            except Exception:
                from models import db
                db.session.rollback()
        rows.append(s)
    order = {'declining': 0, 'new': 2, 'steady': 2, 'improving': 3}
    rows.sort(key=lambda s: (order[s['direction']], s['level'] if s['level'] is not None else 101, s['name']))
    levels = [s['level'] for s in rows if s['level'] is not None]
    chg = [s['change'] for s in rows if s['change'] is not None]
    overall = {'level': round(sum(levels) / len(levels)) if levels else None,
               'change': round(sum(chg) / len(chg)) if chg else None,
               'improving': sum(1 for s in rows if s['direction'] == 'improving'),
               'declining': sum(1 for s in rows if s['direction'] == 'declining'),
               'subjects': len(rows)}
    overall['direction'] = _direction(overall['change'])
    return {'subjects': rows, 'overall': overall, 'needs_work': needs_work(rows)}


def needs_work(rows):
    """Plain sentences, most urgent first."""
    out = []
    for s in rows:
        if s['direction'] == 'declining':
            why = ', '.join('%s %+d' % (w, c) for c, w in s['changes'] if c <= -STEADY)
            out.append(('down', '%s is going down (%s).' % (s['name'], why or '%+d' % s['change'])))
    for s in rows:
        if s['level'] is not None and s['level'] < 50 and s['direction'] != 'declining':
            out.append(('low', '%s is low at %d%%.' % (s['name'], s['level'])))
    for s in rows:
        if s['weak']:
            out.append(('topics', '%s: work on %s.' % (s['name'], ', '.join(
                '%s (%d%%)' % (t['topic'], t['accuracy']) for t in s['weak']))))
    for s in rows:
        if s['stale']:
            out.append(('stale', '%s not practised since %s.' % (s['name'], s['last'].strftime('%d %b'))))
    for s in rows:
        if s['memorised']:
            out.append(('memorised', '%s: may be remembering answers rather than the method.' % s['name']))
    return out
