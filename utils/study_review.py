"""Keep every topic a student has studied fresh until JAMB.

1. **Due for revision.** Each topic a student has answered questions on gets a
   revision gap that grows each time they revise it well: 1, 3, 7, 14, 30 and
   then 60 days. A day with at least 60% right on or after the due date moves
   the topic up one gap. A poor day moves it back (below 40% right: back to
   the start). Revising early does no harm but doesn't move it up. When the
   school has set the JAMB date, every topic last studied before the final two
   weeks comes due again inside them, so nothing is left unrevised on the day.
   Worked out from the answers already saved; nothing new is stored.

   Only topics the student has **studied on purpose** come up: at least
   STUDIED_MIN answers (or all its questions, if it has fewer) on the topic from topic practice, quizzes, drills,
   Learn in steps, teacher-set work or offline practice. A question or two met
   in a practice paper, the Daily mix, a challenge or the weekend review
   doesn't count as having learnt the topic (those topics are listed under
   "Not learnt yet" instead); once a topic is studied, every answer on it,
   papers included, moves its revision date.

2. **Weekend review.** On Saturday and Sunday a fixed set (like the Daily
   mix) of up to 30 objective questions: for each topic practised Monday to
   Sunday, a question the student got wrong this week (asked again) and two
   they haven't seen this week, then one or two from each older topic that's
   due. Stored one row per student per week (``study_weekly``).
"""
import json
import random
from datetime import timedelta

GAPS = (1, 3, 7, 14, 30, 60)       # days until a topic is due again, by level
GOOD = 60                          # % right on a day that counts as "remembered"
BAD = 40                           # below this: back to the first gap
SWEEP_DAYS = 14                    # the final weeks before JAMB: everything comes back once
HOME_SHOWN = 5                     # topics listed on Study home
STUDIED_MIN = 5                    # answers "on purpose" before a topic counts as studied
MIXED_MODES = ('paper', 'daily', 'challenge', 'review')   # answers that don't make a topic studied
NOT_LEARNT_SHOWN = 8

REVIEW_MAX = 30                    # questions in a weekend review
PER_WEEK_TOPIC = 3                 # one missed this week + two not seen this week
PER_DUE_TOPIC = 2
REVIEW_TOPICS = 10                 # this week's topics in the review, most missed first


def _today(today=None):
    from models import local_now
    return today or local_now().date()


def _subject_rows(student):
    from utils import study
    return study.subjects_for(student)


def _tries(student, subject_ids, since=None):
    """[(subject_id, topic, question_id, is_correct, date, mode)] oldest first,
    topics as students see them (coded syllabus names where coded).

    Read once per request (the study home asks for every try and for this
    week's); ``since`` filters that list."""
    from utils import study
    if not subject_ids:
        return []
    rows = study._req_memo('review_tries', (student.id, tuple(sorted(subject_ids))),
                           lambda: _read_tries(student, subject_ids))
    if since is None:
        return list(rows)
    return [r for r in rows if r[4] >= since]


def _read_tries(student, subject_ids):
    from models import db, StudyAnswer, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, NOT_CODED
    if not subject_ids:
        return []
    q = (db.session.query(Q.subject_id, Q.syllabus_item_code, Q.topic, Q.subtopic, Q.section, Q.question_text,
                          StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at, StudyAnswer.mode)
         .join(StudyAnswer, StudyAnswer.question_id == Q.id)
         .filter(StudyAnswer.student_id == student.id, Q.subject_id.in_(list(subject_ids))))
    rows = q.order_by(StudyAnswer.id).all()
    maps, coded = label_maps(set(subject_ids))
    from utils import english_revision as er
    from utils import study
    old_novel = study._old_novel_ids() if any(er.is_english(s) for s in subject_ids) else set()
    out, store, seen = [], study._req_store(), {}
    for sid, code, topic, sub, sec, text, qid, ok, at, mode in rows:
        if qid in old_novel:
            continue                        # a novel JAMB no longer sets
        if qid not in seen:                 # each question labelled once, however often it was tried
            seen[qid] = (er.label(sid, code, topic, sub, sec, text, maps, coded, store) or '').strip()
        t = seen[qid]
        if not t or t == NOT_CODED or at is None:
            continue
        out.append((sid, t, qid, bool(ok), at.date(), mode or 'practice'))
    return out


def _bank_size(subject_id, topic):
    """Questions the study area has on a topic (memoised per request)."""
    from utils import study

    def count():
        from models import MockJAMBQuestion as Q
        from routes.mock_jamb import _bank_query_filter
        try:
            return _bank_query_filter(subject_id, topic=topic)(study.usable(subject_id)).with_entities(Q.id).count()
        except Exception:
            return STUDIED_MIN
    return study._req_memo('review_bank', (subject_id, topic), count)


def _studied(tries):
    """{(subject_id, topic)} studied on purpose: STUDIED_MIN or more answers
    outside papers, the Daily mix, challenges and the weekend review (or every
    question the topic has, when it has fewer)."""
    n = {}
    for sid, t, _qid, _ok, _d, mode in tries:
        if mode not in MIXED_MODES:
            n[(sid, t)] = n.get((sid, t), 0) + 1
    return {k for k, c in n.items() if c >= _need(k, c)}


def _need(key, have):
    if have >= STUDIED_MIN:
        return STUDIED_MIN
    return max(1, min(STUDIED_MIN, _bank_size(*key) or STUDIED_MIN))


def studied_topics(student, subject_ids=None):
    """The (subject_id, topic) pairs this student has studied on purpose."""
    subs = set(subject_ids) if subject_ids is not None else {r['id'] for r in _subject_rows(student)}
    return _studied(_tries(student, subs))


def studied_query(student, subject_id, query):
    """``query`` (MockJAMBQuestion) cut to the topics this student has studied on
    purpose in this subject, or None when they have studied none of them yet.
    The Daily mix and flashcards use these topics first."""
    from sqlalchemy import or_
    from routes.mock_jamb import _bank_query_filter
    from models import MockJAMBQuestion as Q
    topics = sorted(t for s, t in studied_topics(student, [subject_id]) if s == subject_id)
    if not topics:
        return None
    parts = []
    for t in topics:                       # each topic's own filter (codes, English sections, plain names)
        sub = _bank_query_filter(subject_id, topic=t)(Q.query.with_entities(Q.id)).subquery()
        parts.append(Q.id.in_(sub.select()))
    return query.filter(or_(*parts))


def studied_ids(student, subject_id):
    """Ids of every question in the topics this student has studied (one subject)."""
    from utils import study
    from models import MockJAMBQuestion as Q

    def read():
        q = studied_query(student, subject_id, Q.query.filter(Q.subject_id == subject_id))
        return frozenset(i for (i,) in q.with_entities(Q.id).all()) if q is not None else frozenset()
    return study._req_memo('studied_ids', (student.id, subject_id), read)


def studied(student, question_id):
    """True when this question is in a topic the student has studied."""
    from models import db, MockJAMBQuestion as Q
    q = db.session.get(Q, question_id)
    return bool(q) and question_id in studied_ids(student, q.subject_id)


def studied_labels(student, subject_ids=None):
    """{subject_id: {topic names studied, lower case}}."""
    out = {}
    for s, t in studied_topics(student, subject_ids):
        out.setdefault(s, set()).add(t.strip().lower())
    return out


def not_learnt(student, today=None, limit=NOT_LEARNT_SHOWN):
    """Topics met only in papers, mixes and the like (or practised fewer than
    STUDIED_MIN times): most missed first. {subject_id, subject, topic,
    tried, wrong, on_purpose, need}."""
    subs = {r['id']: r['name'] for r in _subject_rows(student)}
    tries = _tries(student, subs.keys())
    done = _studied(tries)
    agg = {}
    for sid, t, _qid, ok, _d, mode in tries:
        if (sid, t) in done:
            continue
        a = agg.setdefault((sid, t), [0, 0, 0])
        a[0] += 1
        a[1] += 0 if ok else 1
        a[2] += 0 if mode in MIXED_MODES else 1
    rows = [{'subject_id': sid, 'subject': subs[sid], 'topic': t, 'tried': n, 'wrong': w, 'on_purpose': p,
             'need': max(1, _need((sid, t), p) - p) if p else STUDIED_MIN} for (sid, t), (n, w, p) in agg.items()]
    rows.sort(key=lambda r: (-r['wrong'], -r['tried'], r['subject'].lower(), r['topic'].lower()))
    return rows[:limit] if limit else rows, len(rows)


def _level_walk(days):
    """days: [(date, right, asked)] oldest first -> (level, last date, last %)."""
    level, last, pct = 0, None, None
    for d, right, asked in days:
        pct = round(100 * right / asked) if asked else 0
        if last is not None:
            due = last + timedelta(days=GAPS[level])
            if pct < BAD:
                level = 0
            elif pct < GOOD:
                level = max(0, level - 1)
            elif d >= due:
                level = min(level + 1, len(GAPS) - 1)
        last = d
    return level, last, pct


def _due_date(level, last, exam=None):
    due = last + timedelta(days=GAPS[level])
    if exam is not None:
        sweep = exam - timedelta(days=SWEEP_DAYS)
        if last < sweep < due:            # studied before the final weeks: back once inside them
            due = sweep
    return due


def schedule(student, today=None, subject_id=None):
    """Every topic the student has studied on purpose, most overdue first:
    {subject_id, subject, topic, level, gap, last, due, days_left, status
    ('due' | 'soon' | 'fresh'), memory (0-100), tried, accuracy, last_pct}.
    Only the subjects the study area shows them (JAMB subjects before JAMB)."""
    from utils import study
    today = _today(today)
    subs = {r['id']: r['name'] for r in _subject_rows(student)}
    if subject_id is not None:
        subs = {k: v for k, v in subs.items() if k == subject_id}
    exam = study.exam_date()
    if exam is not None and exam < today:
        exam = None
    per = {}
    tries = _tries(student, subs.keys())
    done = _studied(tries)
    for sid, t, _qid, ok, d, _mode in tries:
        if (sid, t) not in done:
            continue                     # met in a paper or mix, not learnt yet
        topic = per.setdefault((sid, t), {})
        a = topic.setdefault(d, [0, 0])
        a[0] += 1 if ok else 0
        a[1] += 1
    out = []
    for (sid, t), days in per.items():
        seq = sorted((d, r, n) for d, (r, n) in days.items())
        level, last, pct = _level_walk(seq)
        due = _due_date(level, last, exam)
        left = (due - today).days
        gap = max(1, (due - last).days)
        since = max(0, (today - last).days)
        right = sum(r for _d, r, _n in seq)
        tried = sum(n for _d, _r, n in seq)
        out.append({'subject_id': sid, 'subject': subs[sid], 'topic': t, 'level': level, 'gap': gap,
                    'last': last.isoformat(), 'due': due.isoformat(), 'days_left': left,
                    'status': 'due' if left <= 0 else ('soon' if left == 1 else 'fresh'),
                    'memory': max(5, min(100, round(100 * 0.5 ** (since / gap)))),
                    'tried': tried, 'accuracy': round(100 * right / tried) if tried else None,
                    'last_pct': pct})
    out.sort(key=lambda r: (r['days_left'], r['memory'], r['subject'].lower(), r['topic'].lower()))
    return out


def summary(student, today=None, shown=HOME_SHOWN):
    """For Study home: {due, soon, total, top: [due topics, most overdue first],
    review: weekend review state}."""
    rows = schedule(student, today)
    due = [r for r in rows if r['status'] == 'due']
    return {'due': len(due), 'soon': sum(1 for r in rows if r['status'] == 'soon'), 'total': len(rows),
            'top': due[:shown], 'review': review_state(student, today, rows)}


def by_topic(student, subject_id, today=None):
    """{topic: schedule row} for one subject (the subject page's tags)."""
    return {r['topic']: r for r in schedule(student, today, subject_id=subject_id)}


# ---- the weekend review ------------------------------------------------------------
def week_start(today=None):
    today = _today(today)
    return today - timedelta(days=today.weekday())


def is_open(today=None):
    """Saturday and Sunday."""
    return _today(today).weekday() >= 5


def week_topics(student, today=None):
    """[(subject_id, subject, topic, asked, wrong)] practised this week,
    most missed first. Only topics studied on purpose."""
    today = _today(today)
    subs = {r['id']: r['name'] for r in _subject_rows(student)}
    done = studied_topics(student, subs.keys())
    agg = {}
    for sid, t, _qid, ok, _d, _m in _tries(student, subs.keys(), since=week_start(today)):
        if (sid, t) not in done:
            continue
        a = agg.setdefault((sid, t), [0, 0])
        a[0] += 1
        a[1] += 0 if ok else 1
    rows = [(sid, subs[sid], t, n, w) for (sid, t), (n, w) in agg.items()]
    rows.sort(key=lambda r: (-r[4], -r[3], r[1].lower(), r[2].lower()))
    return rows


_READY = set()


def ensure_table():
    """Create study_weekly on first use (each school's database), as the
    other newer study tables do; the migration does the same."""
    from models import db, StudyWeekly
    try:
        key = str(db.engine.url)
        if key in _READY:
            return
        StudyWeekly.__table__.create(bind=db.engine, checkfirst=True)
        _READY.add(key)
    except Exception:
        db.session.rollback()


def _row(student, today=None):
    from models import StudyWeekly
    ensure_table()
    return StudyWeekly.query.filter_by(student_id=student.id, week=week_start(today)).first()


def review_day(student, today=None):
    """The day the weekend review is worked out for: today, except on a
    Monday when last weekend's review was missed (not done, and there was
    something to review): then Sunday, so it can still be caught up."""
    today = _today(today)
    if today.weekday() != 0:
        return today
    sunday = today - timedelta(days=1)
    try:
        row = _safe_row(student, sunday)
        if row is not None:
            return today if row.completed_at else sunday
        return sunday if week_topics(student, sunday) else today
    except Exception:
        return today


def review_state(student, today=None, sched=None):
    """{open, done, correct, total, topics (this week), due (older topics due),
    opens (the Saturday's date), catch_up (Monday, last weekend's missed)}."""
    today = _today(today)
    day = review_day(student, today)
    if day != today:
        st = review_state(student, day, sched)
        st['catch_up'] = True
        return st
    row = _safe_row(student, today)
    sched = sched if sched is not None else schedule(student, today)
    week = week_topics(student, today)
    keys = {(r[0], r[2]) for r in week}
    older_due = [r for r in sched if r['status'] == 'due' and (r['subject_id'], r['topic']) not in keys]
    return {'open': is_open(today), 'done': bool(row and row.completed_at),
            'correct': row.correct if row else None, 'total': row.total if row else None,
            'topics': len(week), 'due': len(older_due),
            'opens': (week_start(today) + timedelta(days=5)).isoformat(), 'catch_up': False}


def _safe_row(student, today):
    from models import db
    try:
        return _row(student, today)
    except Exception:                       # table not there yet (before the migration)
        db.session.rollback()
        return None


def _objective(pool, Q):
    return pool.filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))


def _pick(student, today):
    """The review's question ids: this week's topics first (most missed
    first), then older topics that are due."""
    from models import MockJAMBQuestion as Q
    from sqlalchemy import func
    from routes.mock_jamb import _bank_query_filter
    from utils import study
    rng = random.Random('review-%s-%s' % (student.id, week_start(today).isoformat()))
    subs = {r['id'] for r in _subject_rows(student)}
    this_week = _tries(student, subs, since=week_start(today))
    seen = {qid for _s, _t, qid, _ok, _d, _m in this_week}
    last_try = {}
    for sid, t, qid, ok, _d, _m in this_week:
        last_try[qid] = (sid, t, ok)
    missed = {}
    for qid, (sid, t, ok) in last_try.items():
        if not ok:
            missed.setdefault((sid, t), []).append(qid)
    picks = []
    from utils import study_fresh as sf
    lately = sf.recent_ids(student, today=today)   # a check of understanding: not questions seen lately

    def sample(sid, topic, n, avoid):
        pool = _bank_query_filter(sid, topic=topic)(_objective(study.usable(sid), Q))
        if avoid:
            pool = pool.filter(~Q.id.in_(list(avoid)[:900]))
        out = []
        if lately:
            out = [i for (i,) in pool.filter(~Q.id.in_(list(lately)[:2000])).with_entities(Q.id)
                   .order_by(func.random()).limit(n).all()]
        if len(out) < n:                         # too few unseen: seen ones too
            out += [i for (i,) in pool.filter(~Q.id.in_(out or [-1])).with_entities(Q.id)
                    .order_by(func.random()).limit(n - len(out)).all()]
        return out

    def ok_ids(ids):
        if not ids:
            return []
        good = {i for (i,) in _objective(Q.query, Q).filter(Q.id.in_(ids), Q.mock_exam_id.is_(None))
                .with_entities(Q.id).all()}
        return [i for i in ids if i in good]

    for sid, _name, t, _n, _w in week_topics(student, today)[:REVIEW_TOPICS]:
        wrong = ok_ids(missed.get((sid, t), []))
        rng.shuffle(wrong)
        take = wrong[:1]
        take += sample(sid, t, PER_WEEK_TOPIC - len(take), seen | set(picks))
        picks += [i for i in take if i not in picks]
        if len(picks) >= REVIEW_MAX:
            break
    keys = {(s, t) for s, t, _q, _o, _d, _m in this_week}
    for r in schedule(student, today):
        if len(picks) >= REVIEW_MAX:
            break
        if r['status'] != 'due' or (r['subject_id'], r['topic']) in keys:
            continue
        picks += [i for i in sample(r['subject_id'], r['topic'], PER_DUE_TOPIC, seen | set(picks)) if i not in picks]
    picks = picks[:REVIEW_MAX]
    rng.shuffle(picks)
    return picks


def review(student, today=None, create=True):
    """This week's review row (made on first open at the weekend, then fixed)."""
    from models import db, StudyWeekly
    today = _today(today)
    row = _row(student, today)
    if row is None and create and is_open(today):
        ids = _pick(student, today)
        if not ids:
            return None
        row = StudyWeekly(student_id=student.id, week=week_start(today), question_ids=json.dumps(ids), total=len(ids))
        db.session.add(row)
        try:
            db.session.commit()
        except Exception:                   # opened twice at once
            db.session.rollback()
            row = _row(student, today)
    return row


def questions(row):
    from models import MockJAMBQuestion as Q
    ids = json.loads(row.question_ids or '[]')
    got = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1]), Q.mock_exam_id.is_(None)).all()}
    return [got[i] for i in ids if i in got]


def mark_done(row, correct):
    from models import db, local_now
    try:
        row.correct = max(0, min(int(correct or 0), row.total or 0))
    except (TypeError, ValueError):
        row.correct = 0
    if row.completed_at is None:
        row.completed_at = local_now()
    db.session.commit()


def reminder(student, today=None, catch_up=False):
    """(title, body) for a weekend reminder, or None (weekday, done, or
    nothing studied this week and nothing due)."""
    today = _today(today)
    if not is_open(today):
        return None
    st = review_state(student, today)
    if st['done'] or not (st['topics'] or st['due']):
        return None
    if catch_up:
        return 'Catch up on last weekend\'s review', 'You missed it at the weekend. It is here until tonight. About 15 minutes.'
    bits = []
    if st['topics']:
        bits.append('%d topic%s you studied this week' % (st['topics'], '' if st['topics'] == 1 else 's'))
    if st['due']:
        bits.append('%d older topic%s due for revision' % (st['due'], '' if st['due'] == 1 else 's'))
    return 'Your weekend review is ready', 'Questions on %s. About 15 minutes.' % ' and '.join(bits)
