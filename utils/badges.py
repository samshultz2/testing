"""Study badges and milestones, worked out from what a student has actually
done (answers, streaks, Daily mixes, practice papers, topics mastered,
challenges). Each earned badge is kept once (``StudyBadge``) with the day it
was earned, so new ones can be shown and nothing is lost if a rule changes.
"""
from __future__ import annotations

from datetime import timedelta

# family: (title, icon, what it counts, [(tier, label)])
FAMILIES = [
    ('answers', 'Questions answered', 'fa-pen', 'past questions answered',
     [50, 200, 500, 1000, 2500, 5000, 10000]),
    ('streak', 'Study streak', 'fa-fire', 'days in a row with some study (best run)',
     [3, 7, 14, 30, 60, 100]),
    ('daily', 'Daily mix', 'fa-bolt', 'Daily mixes finished',
     [1, 10, 30, 60, 100]),
    ('papers', 'Practice papers', 'fa-file-lines', 'practice papers handed in',
     [1, 3, 5, 10, 20]),
    ('utme', 'UTME score', 'fa-trophy', 'best score on a full 4-subject practice paper (out of 400)',
     [200, 250, 280, 300, 320]),
    ('topics', 'Topics mastered', 'fa-star', 'topics with 80% or more right over at least 10 answers',
     [1, 5, 10, 25, 50]),
    ('challenges', 'Challenges', 'fa-handshake', 'challenge quizzes finished with a schoolmate',
     [1, 5, 10, 25]),
]
TIER_NAMES = ['Bronze', 'Silver', 'Gold', 'Platinum', 'Diamond', 'Legend', 'Hall of fame']


def _best_streak(days):
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev is not None and d - prev == timedelta(days=1) else 1
        best = max(best, run)
        prev = d
    return best


def counts(student):
    """{family: number} for one student."""
    from sqlalchemy import func, case
    from models import db, StudyAnswer, StudyDaily, StudyPaper, MockJAMBQuestion as Q
    sid = student.id
    out = {'answers': StudyAnswer.query.filter_by(student_id=sid).count()}
    days = {d.date() for (d,) in db.session.query(StudyAnswer.created_at)
            .filter(StudyAnswer.student_id == sid).distinct().all() if d}
    out['streak'] = _best_streak(days)
    out['daily'] = StudyDaily.query.filter(StudyDaily.student_id == sid, StudyDaily.completed_at.isnot(None)).count()
    papers = StudyPaper.query.filter_by(student_id=sid, status='Submitted').all()
    out['papers'] = len(papers)
    full = [p.total_score or 0 for p in papers if len([x for x in (p.subject_ids or '').split(',') if x]) >= 4]
    out['utme'] = max(full) if full else 0
    rows = (db.session.query(StudyAnswer.subject_id, Q.topic, func.count(StudyAnswer.id),
                             func.sum(case((StudyAnswer.is_correct.is_(True), 1), else_=0)))
            .join(Q, Q.id == StudyAnswer.question_id)
            .filter(StudyAnswer.student_id == sid, Q.topic.isnot(None), Q.topic != '')
            .group_by(StudyAnswer.subject_id, Q.topic).all())
    out['topics'] = sum(1 for _s, _t, n, ok in rows if n >= 10 and (ok or 0) * 100 >= 80 * n)
    try:
        from models.models_challenges import StudyChallengeEntry
        out['challenges'] = StudyChallengeEntry.query.filter_by(student_id=sid).count()
    except Exception:
        db.session.rollback()
        out['challenges'] = 0
    return out


def _key(fam, tier):
    return '%s:%d' % (fam, tier)


def sync(student, commit=True):
    """Save any badge newly earned. Returns the list of keys earned just now."""
    from models import db, StudyBadge
    have = {b.key for b in StudyBadge.query.filter_by(student_id=student.id).all()}
    c = counts(student)
    new = []
    for fam, *_rest, tiers in FAMILIES:
        for t in tiers:
            k = _key(fam, t)
            if c.get(fam, 0) >= t and k not in have:
                db.session.add(StudyBadge(student_id=student.id, key=k))
                new.append(k)
    if new and commit:
        try:
            db.session.commit()
        except Exception:                      # two tabs at once: the other one saved them
            db.session.rollback()
            return []
    return new


def view(student, mark_seen=False):
    """Everything for the badges page: each family with its tiers (earned or
    not, with the date), the next goal and how far along, plus the new ones."""
    from models import db, StudyBadge
    sync(student)
    rows = {b.key: b for b in StudyBadge.query.filter_by(student_id=student.id).all()}
    c = counts(student)
    fams, new = [], []
    for fam, title, icon, what, tiers in FAMILIES:
        n = c.get(fam, 0)
        items = []
        for i, t in enumerate(tiers):
            b = rows.get(_key(fam, t))
            items.append({'key': _key(fam, t), 'tier': t, 'name': TIER_NAMES[min(i, len(TIER_NAMES) - 1)],
                          'earned': b is not None, 'on': b.earned_at.date().isoformat() if b and b.earned_at else None})
            if b is not None and not b.seen:
                new.append({'key': b.key, 'title': '%s · %s' % (title, TIER_NAMES[min(i, len(TIER_NAMES) - 1)]),
                            'line': '%s %s' % (t, what), 'icon': icon})
        nxt = next((t for t in tiers if n < t), None)
        prev = max([t for t in tiers if n >= t] or [0])
        pct = 100 if nxt is None else round(100 * (n - prev) / max(1, nxt - prev))
        fams.append({'family': fam, 'title': title, 'icon': icon, 'what': what, 'count': n,
                     'earned': sum(1 for x in items if x['earned']), 'tiers': items,
                     'next': nxt, 'pct': max(0, min(100, pct))})
    if mark_seen:
        for b in rows.values():
            b.seen = True
        db.session.commit()
    total = sum(f['earned'] for f in fams)
    return {'families': fams, 'new': new, 'earned': total, 'of': sum(len(f['tiers']) for f in fams)}


def summary(student):
    """For the study home: how many earned, and any not seen yet."""
    from models import StudyBadge
    sync(student)
    rows = StudyBadge.query.filter_by(student_id=student.id).all()
    unseen = [b.key for b in rows if not b.seen]
    names = []
    for k in unseen[:3]:
        fam, t = k.split(':')
        f = next((x for x in FAMILIES if x[0] == fam), None)
        if f:
            i = f[4].index(int(t)) if int(t) in f[4] else 0
            names.append('%s · %s' % (f[1], TIER_NAMES[min(i, len(TIER_NAMES) - 1)]))
    return {'earned': len(rows), 'new': len(unseen), 'names': names}
