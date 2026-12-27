"""Keeping remembered answers from passing for understanding.

A student who has seen a question many times may just remember its answer.
So, when working out how well a topic is known:

* each try counts less the more often that question has been answered before
  (1st try full, 2nd 0.75, 3rd half, 4th 0.35, 5th and later 0.2);
* a try on a number variant (new numbers, utils/question_variants) counts as
  a first try — it can't be remembered;
* a right answer given very fast (under FAST_SECS) counts half: on a
  question with working that is usually recognition, not working;
* "fresh" accuracy is from first tries (and variants) only; "repeat"
  accuracy from 3rd and later tries. High repeat but low fresh means the
  student may be remembering answers, not the method (``memorised``);
* a question answered right is rested (kept out of practice sets) until it
  is due again (3, 7, 21 days after a right answer) unless nothing else is
  left;
* mastery checks (Learn in steps, the weekend review, the final month)
  prefer questions not seen for FRESH_DAYS.
"""
from datetime import timedelta

REPEAT_WEIGHTS = (1.0, 0.75, 0.5, 0.35, 0.2)
FAST_SECS = 4
FAST_WEIGHT = 0.5
FRESH_DAYS = 30
REST_DAYS = (3, 7, 21)
# the memorisation flag
MEM_REPEAT_N, MEM_FRESH_N, MEM_GAP = 5, 3, 25


def weight(nth, variant=False):
    """How much the nth try (1 = first) at a question counts."""
    if variant or nth <= 1:
        return 1.0
    return REPEAT_WEIGHTS[min(nth, len(REPEAT_WEIGHTS)) - 1]


class Tally:
    """Weighted, fresh and repeat counts for one topic."""
    __slots__ = ('n', 'w', 'wr', 'fn', 'fr', 'rn', 'rr')

    def __init__(self):
        self.n = 0                 # all tries
        self.w = self.wr = 0.0     # weighted tries / weighted right
        self.fn = self.fr = 0      # fresh tries / right
        self.rn = self.rr = 0      # repeat (3rd+) tries / right

    def add(self, ok, nth, variant=False, seconds=None):
        wt = weight(nth, variant)
        self.n += 1
        self.w += wt
        if ok:
            self.wr += wt * (FAST_WEIGHT if seconds is not None and 0 < seconds < FAST_SECS else 1.0)
        if variant or nth == 1:
            self.fn += 1
            self.fr += 1 if ok else 0
        elif nth >= 3:
            self.rn += 1
            self.rr += 1 if ok else 0

    def accuracy(self):
        return round(100 * self.wr / self.w) if self.w else None

    def fresh(self):
        return round(100 * self.fr / self.fn) if self.fn else None

    def repeat(self):
        return round(100 * self.rr / self.rn) if self.rn else None

    def memorised(self):
        f, r = self.fresh(), self.repeat()
        return (self.rn >= MEM_REPEAT_N and self.fn >= MEM_FRESH_N and f is not None and r is not None
                and r - f >= MEM_GAP)


def tally(rows, variant_ids=frozenset()):
    """rows: (key, question_id, ok, seconds, answer_id) oldest first ->
    {key: Tally}. Rows with no question id (school mocks) count as fresh."""
    seen, out = {}, {}
    for key, qid, ok, secs, aid in rows:
        if not key:
            continue
        if qid is None:
            nth = 1
        else:
            nth = seen.get(qid, 0) + 1
            seen[qid] = nth
        out.setdefault(key, Tally()).add(bool(ok), nth, aid in variant_ids, secs)
    return out


def variant_ids(student):
    try:
        from utils import question_variants as qv
        return qv.variant_answer_ids(student)
    except Exception:
        return set()


def resting_ids(student, subject_id=None, today=None):
    """Questions answered right lately and not yet due again: kept to the end
    of practice sets. The rest after a run of right answers grows 3, 7, 21 days."""
    from models import db, StudyAnswer
    from utils.timeutil import now
    today = today or now().date()
    q = db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at).filter(
        StudyAnswer.student_id == student.id, StudyAnswer.created_at >= _days_ago(today, max(REST_DAYS) + 1))
    if subject_id:
        q = q.filter(StudyAnswer.subject_id == subject_id)
    streak, last = {}, {}
    for qid, ok, at in q.order_by(StudyAnswer.id).all():
        streak[qid] = streak.get(qid, 0) + 1 if ok else 0
        last[qid] = at
    out = set()
    for qid, k in streak.items():
        if k <= 0 or last[qid] is None:
            continue
        gap = REST_DAYS[min(k, len(REST_DAYS)) - 1]
        if last[qid].date() + timedelta(days=gap) > today:
            out.add(qid)
    return out


def recent_ids(student, days=FRESH_DAYS, subject_id=None, today=None):
    """Questions this student answered in the last ``days`` days."""
    from models import db, StudyAnswer
    from utils.timeutil import now
    today = today or now().date()
    q = db.session.query(StudyAnswer.question_id).filter(
        StudyAnswer.student_id == student.id, StudyAnswer.created_at >= _days_ago(today, days))
    if subject_id:
        q = q.filter(StudyAnswer.subject_id == subject_id)
    return {i for (i,) in q.distinct().all()}


def _days_ago(today, days):
    from datetime import datetime, time
    return datetime.combine(today - timedelta(days=days), time.min)


def rest_last(ids, resting):
    """Keep the order, but resting questions go to the end."""
    return [i for i in ids if i not in resting] + [i for i in ids if i in resting]


def fresh_first(ids, recent, want):
    """Up to ``want`` ids, unseen-lately ones first (order kept within each)."""
    a = [i for i in ids if i not in recent]
    b = [i for i in ids if i in recent]
    return (a + b)[:want]


def memorised_topics(student, subject_id):
    """Topics where the student may be remembering answers, not the method."""
    from utils import study
    return [r['topic'] for r in study.topic_stats(student, subject_id) if r.get('memorised')]


def memorised_report(student):
    """For teachers: [{subject, topic, fresh, repeat, tried}] over the
    student's study subjects."""
    from utils import study
    out = []
    try:
        subs = study.subjects_for(student)
    except Exception:
        return out
    for s in subs[:8]:
        if not s.get('tried'):
            continue
        for r in study.topic_stats(student, s['id']):
            if r.get('memorised'):
                out.append({'subject': s['name'], 'topic': r['topic'], 'fresh': r['fresh'], 'repeat': r['repeat'],
                            'tried': r['tried']})
    return out
