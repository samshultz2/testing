"""Studying past questions in the student portal.

Students pick a subject, narrow by exam / year / topic / type, and either
practise (instant feedback) or sit a timed quiz. Every try is a StudyAnswer,
which gives "my mistakes", per-topic accuracy and "weak topics"; bookmarks are
StudyBookmark rows. Only bank questions that are ready to use are offered
(questions waiting for a picture are held back, as in a mock).
"""
import random

from sqlalchemy import func

PICKS = ('all', 'new', 'due', 'mistakes', 'bookmarks', 'weak')
SIZES = (10, 20, 40)


def _norm(name):
    import re
    return re.sub(r'[^a-z0-9]', '', (name or '').lower())


def usable(subject_id=None):
    """Bank questions a student may study: not tied to one mock, not waiting
    for a missing picture."""
    from models import MockJAMBQuestion as Q
    q = Q.query.filter(Q.mock_exam_id.is_(None), Q.needs_image.isnot(True))
    if subject_id:
        q = q.filter(Q.subject_id == subject_id)
    return q


def student_subject_names(student):
    names = list(getattr(student, 'jamb_subject_list', None) or [])
    raw = getattr(student, 'waec_subjects', None) or ''
    names += [x.strip() for x in raw.split(',') if x.strip()]
    return {_norm(n) for n in names} | {_norm('English Language')}


def subjects_for(student):
    """Subjects with questions to study: the student's own first (English
    leading), then the rest — each with question count, how many they've
    tried and their accuracy."""
    from models import db, Subject, StudyAnswer, MockJAMBQuestion as Q
    counts = dict(usable().with_entities(Q.subject_id, func.count(Q.id)).group_by(Q.subject_id).all())
    if not counts:
        return []
    subs = Subject.query.filter(Subject.id.in_(list(counts))).all()
    tried = dict(db.session.query(StudyAnswer.subject_id, func.count(func.distinct(StudyAnswer.question_id)))
                 .filter(StudyAnswer.student_id == student.id).group_by(StudyAnswer.subject_id).all())
    acc = {sid: (c, n) for sid, c, n in db.session.query(
        StudyAnswer.subject_id, func.sum(func.cast(StudyAnswer.is_correct, db.Integer)), func.count(StudyAnswer.id))
        .filter(StudyAnswer.student_id == student.id).group_by(StudyAnswer.subject_id).all()}
    mine = student_subject_names(student)
    out = []
    for s in subs:
        c, n = acc.get(s.id, (0, 0))
        out.append({'id': s.id, 'name': s.name, 'questions': counts[s.id], 'tried': tried.get(s.id, 0),
                    'accuracy': round(100 * (c or 0) / n) if n else None, 'mine': _norm(s.name) in mine})
    out.sort(key=lambda r: (not r['mine'], 'english' not in r['name'].lower(), r['name'].lower()))
    return out


def overview(student):
    """Headline numbers for the study home."""
    from models import db, StudyAnswer, StudyBookmark
    from datetime import timedelta
    from models import local_now
    total = StudyAnswer.query.filter_by(student_id=student.id).count()
    correct = StudyAnswer.query.filter_by(student_id=student.id, is_correct=True).count()
    week = StudyAnswer.query.filter(StudyAnswer.student_id == student.id,
                                    StudyAnswer.created_at >= local_now() - timedelta(days=7)).count()
    days = {d.date() for (d,) in db.session.query(StudyAnswer.created_at)
            .filter(StudyAnswer.student_id == student.id,
                    StudyAnswer.created_at >= local_now() - timedelta(days=60)).all() if d}
    streak, day = 0, local_now().date()
    if day not in days:
        day -= timedelta(days=1)                 # today not started yet: count from yesterday
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return {'answered': total, 'accuracy': round(100 * correct / total) if total else None,
            'this_week': week, 'streak': streak, 'due': len(due_ids(student)),
            'bookmarks': StudyBookmark.query.filter_by(student_id=student.id).count(),
            'mistakes': len(mistake_ids(student))}


def mistake_ids(student, subject_id=None):
    """Questions whose LATEST try was wrong."""
    from models import db, StudyAnswer
    q = db.session.query(StudyAnswer.question_id, func.max(StudyAnswer.id)).filter(
        StudyAnswer.student_id == student.id)
    if subject_id:
        q = q.filter(StudyAnswer.subject_id == subject_id)
    latest = [mid for _qid, mid in q.group_by(StudyAnswer.question_id).all()]
    if not latest:
        return set()
    wrong = set()
    for i in range(0, len(latest), 500):
        wrong |= {qid for (qid,) in db.session.query(StudyAnswer.question_id).filter(
            StudyAnswer.id.in_(latest[i:i + 500]), StudyAnswer.is_correct.is_(False)).all()}
    return wrong


def _topic_of(q, maps, coded):
    from utils.coded_topics import label, NOT_CODED
    t, _s = label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
    return None if t == NOT_CODED else t          # an admin label, not a topic to show students


def topic_stats(student, subject_id):
    """Per topic: questions available, tried, accuracy, weak flag — weakest first
    among those tried."""
    from models import db, StudyAnswer, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    maps, coded = label_maps({subject_id})
    avail = {}
    for code, topic, sub, n in (usable(subject_id).with_entities(Q.syllabus_item_code, Q.topic, Q.subtopic, func.count(Q.id))
                                .group_by(Q.syllabus_item_code, Q.topic, Q.subtopic).all()):
        t, _s = label(subject_id, code, topic, sub, maps, coded)
        if t:
            avail[t] = avail.get(t, 0) + n
    tries = {}
    for code, topic, sub, ok in (db.session.query(Q.syllabus_item_code, Q.topic, Q.subtopic, StudyAnswer.is_correct)
                                 .join(StudyAnswer, StudyAnswer.question_id == Q.id)
                                 .filter(StudyAnswer.student_id == student.id, Q.subject_id == subject_id).all()):
        t, _s = label(subject_id, code, topic, sub, maps, coded)
        if t:
            a = tries.setdefault(t, [0, 0])
            a[0] += 1 if ok else 0
            a[1] += 1
    rows = []
    for t, n in avail.items():
        c, k = tries.get(t, (0, 0))
        accv = round(100 * c / k) if k else None
        rows.append({'topic': t, 'questions': n, 'tried': k, 'accuracy': accv,
                     'weak': k >= 3 and accv is not None and accv < 60, 'uncoded': t == NOT_CODED})
    rows.sort(key=lambda r: (r['uncoded'], r['accuracy'] is None, r['accuracy'] if r['accuracy'] is not None else 0,
                             r['topic'].lower()))
    return rows


def filter_options(subject_id):
    from models import MockJAMBQuestion as Q
    years = sorted({y for (y,) in usable(subject_id).with_entities(Q.exam_year).distinct().all()
                    if y and str(y).strip()}, reverse=True)
    bodies = sorted({b for (b,) in usable(subject_id).with_entities(Q.exam_body).distinct().all() if b})
    has_theory = usable(subject_id).filter(Q.question_type == 'theory').first() is not None
    return {'years': years, 'bodies': bodies, 'has_theory': has_theory}


def build_set(student, subject_id, mode='practice', n=20, year=None, body=None, topic=None,
              qtype=None, pick='all', rng=None):
    """The questions for one practice / quiz session (random order)."""
    from models import StudyAnswer, StudyBookmark, MockJAMBQuestion as Q
    from routes.mock_jamb import _bank_query_filter
    rng = rng or random.Random()
    if mode == 'quiz':
        qtype = 'objective'                     # a timed quiz is marked automatically
    base = _bank_query_filter(subject_id, year=year, body=body, topic=topic, qtype=qtype)(usable(subject_id))
    if pick == 'new':
        done = StudyAnswer.query.with_entities(StudyAnswer.question_id).filter_by(student_id=student.id)
        base = base.filter(~Q.id.in_(done))
    elif pick == 'mistakes':
        base = base.filter(Q.id.in_(list(mistake_ids(student, subject_id)) or [-1]))
    elif pick == 'due':
        base = base.filter(Q.id.in_(due_ids(student, subject_id) or [-1]))
    elif pick == 'bookmarks':
        marked = StudyBookmark.query.with_entities(StudyBookmark.question_id).filter_by(student_id=student.id)
        base = base.filter(Q.id.in_(marked))
    elif pick == 'weak' and not topic:
        weak = [r['topic'] for r in topic_stats(student, subject_id) if r['weak']]
        if not weak:                             # nothing weak yet: least-practised topics
            weak = [r['topic'] for r in sorted(topic_stats(student, subject_id),
                                               key=lambda r: r['tried']) if not r['uncoded']][:3]
        ids = set()
        for t in weak:
            ids |= {i for (i,) in _bank_query_filter(subject_id, topic=t)(base).with_entities(Q.id).all()}
        base = base.filter(Q.id.in_(list(ids) or [-1]))
    ids = [i for (i,) in base.with_entities(Q.id).all()]
    rng.shuffle(ids)
    ids = ids[:max(1, min(int(n or 20), 60))]
    rows = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1])).all()}
    return [rows[i] for i in ids if i in rows]


def serialize(qs, student):
    """Questions as the study page needs them (text already made safe HTML)."""
    from models import StudyBookmark
    from utils.mathtext import question_html
    from utils.coded_topics import label_maps
    maps, coded = label_maps({q.subject_id for q in qs})
    from models import Subject
    names = {sb.id: sb.name for sb in Subject.query.filter(Subject.id.in_({q.subject_id for q in qs} or {-1})).all()}
    marked = {b for (b,) in StudyBookmark.query.with_entities(StudyBookmark.question_id).filter(
        StudyBookmark.student_id == student.id, StudyBookmark.question_id.in_([q.id for q in qs] or [-1])).all()}
    out = []
    for q in qs:
        theory = q.question_type == 'theory'
        p = q.passage
        out.append({
            'id': q.id, 'theory': theory,
            'html': str(question_html(q.question_text)),
            'options': [] if theory else [[L, str(question_html(v))] for L, v in q.options if v],
            'correct': None if theory else (q.correct_option or '').upper(),
            'answer': str(question_html(q.answer_text)) if (theory and q.answer_text) else '',
            'passage': ({'title': p.title or p.kind_label, 'html': str(question_html(p.body))} if p is not None else None),
            'image': q.image_url or (p.image_url if p is not None else None),
            'topic': _topic_of(q, maps, coded) or '', 'year': q.exam_year or '',
            'body': q.exam_body or '', 'bookmarked': q.id in marked, 'subject': names.get(q.subject_id, ''),
        })
    return out


def record(student, question, selected=None, correct=None, mode='practice'):
    """Save one try. Objective: marked against the key. Theory: the student's
    own 'I got it' / 'I missed it'."""
    from models import db, StudyAnswer
    if question.question_type == 'theory':
        ok, sel = bool(correct), None
        mode = 'theory'
    else:
        sel = (selected or '').strip().upper()[:1] or None
        ok = bool(sel) and sel == (question.correct_option or '').upper()
    db.session.add(StudyAnswer(student_id=student.id, question_id=question.id, subject_id=question.subject_id,
                               selected=sel, is_correct=ok, mode=mode))
    return ok


# ---- spaced repetition + the Daily mix -------------------------------------
# After a try, a question comes back for review: wrong -> the next day; right
# -> after a gap that grows with each right answer in a row. Reviewing just as
# you're about to forget is what makes it stick.
INTERVALS = (1, 3, 7, 16, 35)        # days, by how many times in a row it was right (0 = last try wrong)
DAILY_PER_SUBJECT = 3                # one review, one weak topic, one new
DAILY_SUBJECTS = 4


def review_schedule(student, subject_id=None):
    """{question_id: (due_date, streak)} for every question the student has tried."""
    from datetime import timedelta
    from models import db, StudyAnswer
    q = db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at).filter(
        StudyAnswer.student_id == student.id)
    if subject_id:
        q = q.filter(StudyAnswer.subject_id == subject_id)
    hist = {}
    for qid, ok, at in q.order_by(StudyAnswer.id).all():
        hist.setdefault(qid, []).append((ok, at))
    out = {}
    for qid, tries in hist.items():
        streak = 0
        for ok, _at in reversed(tries):
            if not ok:
                break
            streak += 1
        last = tries[-1][1]
        gap = INTERVALS[min(streak, len(INTERVALS) - 1)] if tries[-1][0] else INTERVALS[0]
        out[qid] = ((last.date() if last else None) and last.date() + timedelta(days=gap), streak)
    return out


def due_ids(student, subject_id=None, today=None):
    """Questions due for review today (or overdue), most overdue first."""
    from models import local_now
    today = today or local_now().date()
    sched = review_schedule(student, subject_id)
    due = [(d, qid) for qid, (d, _s) in sched.items() if d and d <= today]
    return [qid for _d, qid in sorted(due)]


def daily_subjects(student):
    """The student's JAMB subjects that have questions (English first, up to 4);
    with none set, their most-studied / listed subjects."""
    rows = subjects_for(student)
    reg = {_norm(n) for n in (getattr(student, 'jamb_subject_list', None) or [])}
    mine = [r for r in rows if _norm(r['name']) in reg] if reg else []
    if not mine:
        mine = [r for r in rows if r['mine']] or rows
    mine.sort(key=lambda r: ('english' not in r['name'].lower(), r['name'].lower()))
    return mine[:DAILY_SUBJECTS]


def _pick_daily(student, today):
    """Choose today's questions: per subject one due review, one from a weak
    topic, one new — topped up with new questions when there's nothing due or
    weak. Objective only (marked instantly)."""
    from models import MockJAMBQuestion as Q
    rng = random.Random('%s-%s' % (student.id, today.isoformat()))
    tried = {qid for qid in review_schedule(student)}
    chosen = []
    for sub in daily_subjects(student):
        sid = sub['id']
        pool = usable(sid).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))
        pool_ids = {i for (i,) in pool.with_entities(Q.id).all()}
        if not pool_ids:
            continue
        picks = []
        due = [q for q in due_ids(student, sid, today) if q in pool_ids]
        if due:
            picks.append(due[0])
        weak = [r['topic'] for r in topic_stats(student, sid) if r['weak']]
        if weak:
            from routes.mock_jamb import _bank_query_filter
            wids = [i for (i,) in _bank_query_filter(sid, topic=rng.choice(weak))(pool).with_entities(Q.id).all()
                    if i not in picks]
            if wids:
                picks.append(rng.choice(sorted(wids)))
        new = sorted(pool_ids - tried - set(picks))
        rng.shuffle(new)
        extra_due = [q for q in due[1:] if q not in picks]
        while len(picks) < DAILY_PER_SUBJECT and (new or extra_due):
            picks.append(new.pop() if new else extra_due.pop(0))
        if len(picks) < DAILY_PER_SUBJECT:                     # everything tried, nothing due: any
            rest = sorted(pool_ids - set(picks))
            rng.shuffle(rest)
            picks += rest[:DAILY_PER_SUBJECT - len(picks)]
        chosen += picks[:DAILY_PER_SUBJECT]
    return chosen


def daily(student, today=None, create=True):
    """Today's Daily mix row (created on first open, then fixed for the day)."""
    import json
    from models import db, StudyDaily, local_now
    today = today or local_now().date()
    row = StudyDaily.query.filter_by(student_id=student.id, day=today).first()
    if row is None and create:
        ids = _pick_daily(student, today)
        if not ids:
            return None
        row = StudyDaily(student_id=student.id, day=today, question_ids=json.dumps(ids), total=len(ids))
        db.session.add(row)
        try:
            db.session.commit()
        except Exception:                                      # opened twice at once
            db.session.rollback()
            row = StudyDaily.query.filter_by(student_id=student.id, day=today).first()
    return row


def daily_questions(row):
    import json
    from models import MockJAMBQuestion as Q
    ids = json.loads(row.question_ids or '[]')
    got = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1]), Q.mock_exam_id.is_(None)).all()}
    return [got[i] for i in ids if i in got]


def daily_streak(student, today=None):
    """Days in a row the Daily mix was finished (today counts once done)."""
    from datetime import timedelta
    from models import StudyDaily, local_now
    today = today or local_now().date()
    days = {d for (d,) in StudyDaily.query.with_entities(StudyDaily.day).filter(
        StudyDaily.student_id == student.id, StudyDaily.completed_at.isnot(None),
        StudyDaily.day >= today - timedelta(days=400)).all()}
    day, n = (today if today in days else today - timedelta(days=1)), 0
    while day in days:
        n += 1
        day -= timedelta(days=1)
    return n
