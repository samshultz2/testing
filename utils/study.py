"""Studying past questions in the student portal.

Students pick a subject, narrow by exam / year / topic / type, and either
practise (instant feedback) or sit a timed quiz. Every try is a StudyAnswer,
which gives "my mistakes", per-topic accuracy and "weak topics"; bookmarks are
StudyBookmark rows. Only bank questions that are ready to use are offered
(questions waiting for a picture are held back, as in a mock).
"""
import json
import random
from datetime import datetime, timedelta

from sqlalchemy import func

PICKS = ('all', 'new', 'due', 'mistakes', 'bookmarks', 'weak', 'repeats')
MODES = ('practice', 'quiz', 'drill')
SIZES = (10, 15, 20, 40, 50)


def _norm(name):
    import re
    return re.sub(r'[^a-z0-9]', '', (name or '').lower())


def _req_store():
    """This request's memo dict, or None outside a request."""
    from flask import g, has_request_context
    if not has_request_context():
        return None
    return g.__dict__.setdefault('_study_memo', {})


def _req_memo(name, key, fn):
    """Compute once per request (the study home asks for the same subject /
    topic statistics several times). Outside a request: no caching."""
    store = _req_store()
    if store is None:
        return fn()
    k = (name, key)
    if k not in store:
        store[k] = fn()
    return store[k]


_REPORT_TABLE = {}


def not_reported(model):
    """SQL condition: the question has no open report (from a student, or the
    AI answer check). Reported questions are held back from studying and from
    new mock papers until staff fix or dismiss the report. Returns None (no
    condition) on a database that has never had a report table."""
    from models import db, QuestionReport
    key = str(db.engine.url)
    if not _REPORT_TABLE.get(key):
        from sqlalchemy import inspect
        try:
            _REPORT_TABLE[key] = inspect(db.engine).has_table('question_reports')
        except Exception:
            return None
        if not _REPORT_TABLE[key]:
            _REPORT_TABLE.pop(key, None)        # look again next time (it may be created later)
            return None
    held = db.select(QuestionReport.question_id).where(QuestionReport.status == 'open')
    return model.id.notin_(held)


def usable(subject_id=None, all_novels=False, unread_ok=False):
    """Bank questions a student may study: not tied to one mock, not waiting
    for a missing picture, not under an open report, and (Use of English) not
    on an older novel unless ``all_novels``, nor on a chapter of the current
    novel the asking student hasn't read yet unless ``unread_ok``."""
    from models import MockJAMBQuestion as Q
    q = Q.query.filter(Q.mock_exam_id.is_(None), Q.needs_image.isnot(True))
    held = not_reported(Q)
    if held is not None:
        q = q.filter(held)
    if subject_id:
        q = q.filter(Q.subject_id == subject_id)
    # objective only unless an admin chose theory only, or both
    kind = type_clause(Q)
    if kind is not None:
        q = q.filter(kind)
    # a novel set to "real JAMB only" / "practice only" hides the other kind
    from utils.novels import hidden_clause
    hide = hidden_clause(Q)
    if hide is not None:
        q = q.filter(hide)
    # Use of English: questions on JAMB's older texts stay out — only the
    # novel students are studying now (see current_novel)
    old = set() if all_novels else _old_novel_ids(subject_id)
    # and, for the student asking, only chapters they have finished reading
    if not all_novels and not unread_ok:
        old = old | _unread_novel_ids(subject_id)
    return q.filter(~Q.id.in_(sorted(old))) if old else q


def _asking_student_id():
    """The student this request is for (app token or student portal), else None."""
    from flask import g, has_request_context, session
    if not has_request_context():
        return None
    st = g.get('api_student')
    if st is not None:
        return st.id
    try:
        return session.get('cbt_student_id')
    except Exception:
        return None


def _unread_novel_ids(subject_id=None):
    """Ids of the current novel's questions the asking student hasn't read
    the chapter for: a question tagged "Chapter N" until they finish chapter N,
    an untagged one (it can be on any part) until they finish every chapter.
    Nothing is held back when the novel has no chapters to read here, or
    outside a student's request."""
    sid = _asking_student_id()
    if not sid:
        return set()
    return set(_req_memo('unread_novel', (sid, subject_id), lambda: _unread(sid, subject_id)))


def _unread(sid, subject_id):
    from models import db, MockJAMBQuestion as Q
    try:
        eng = _req_memo('english_ids', None, _english_ids)
        if subject_id and subject_id not in eng:
            return set()
        title = _req_memo('current_novel', None, current_novel)
        if not title:
            return set()
        from utils import novels, novel_reading, myschool as ms
        row = novels.get(title)
        if row is None:
            return set()
        chapters = {c.number for c in row.chapters.filter_by(published=True)}
        if not chapters:
            return set()
        spots = novel_reading._load(sid, row.id)['chapters']
        done = {int(k) for k, v in spots.items() if v.get('done')}
        whole = chapters <= done
        out = set()
        for i, topic, sub in Q.query.filter(Q.subject_id.in_([subject_id] if subject_id else eng),
                                            Q.section == 'novel').with_entities(Q.id, Q.topic, Q.subtopic):
            if not ms.same_novel(title, topic or ''):
                continue
            ch = novels.chapter_of(sub)
            if (ch is None and not whole) or (ch is not None and ch not in done):
                out.add(i)
        return out
    except Exception:
        db.session.rollback()
        return set()


def _english_ids():
    from models import Subject
    from utils.jamb_blueprint import norm_subject
    return [s.id for s in Subject.query.filter(Subject.name.ilike('%english%')).all()
            if norm_subject(s.name) == 'english language']


def _old_novel_ids(subject_id=None):
    """Ids of English questions on a novel other than the current one."""
    try:
        eng = _req_memo('english_ids', None, _english_ids)
        if subject_id and subject_id not in eng:
            return set()
        title = _req_memo('current_novel', None, current_novel)
        if not title:
            return set()
        from utils.novels import other_novel_ids
        out = set()
        for sid in ([subject_id] if subject_id else eng):
            out |= other_novel_ids(sid, title)
        return out
    except Exception:
        from models import db
        db.session.rollback()
        return set()


def student_subject_names(student):
    names = list(getattr(student, 'jamb_subject_list', None) or [])
    raw = getattr(student, 'waec_subjects', None) or ''
    names += [x.strip() for x in raw.split(',') if x.strip()]
    return {_norm(n) for n in names} | {_norm('English Language')}


def subjects_for(student):
    """Subjects with questions to study, each with question count, how many
    they've tried and their accuracy. Until JAMB is over a student with JAMB
    subjects sees only those (English first); otherwise their own subjects
    come first, then the rest."""
    if jamb_focus(student):
        mine = jamb_subject_rows(student)
        if mine:
            return mine
    return all_subjects_for(student)


def all_subjects_for(student):
    """Every subject with questions, the student's own first (English leading)."""
    return [dict(r) for r in _req_memo('subjects_for', student.id, lambda: _subjects_for(student))]


def subject_allowed(student, subject_id, today=None):
    """May this student study this subject now? Until JAMB is over, a student
    with JAMB subjects studies only those (direct links included)."""
    if not jamb_focus(student, today):
        return True
    rows = jamb_subject_rows(student)
    return not rows or any(r['id'] == int(subject_id) for r in rows)


def jamb_focus(student, today=None):
    """True while the study area should stay on the student's JAMB subjects:
    they have JAMB subjects recorded and the JAMB date (if set) hasn't passed."""
    if getattr(student, 'is_test', False):
        return False                     # the school's test student studies every subject
    if not [n for n in (getattr(student, 'jamb_subject_list', None) or []) if (n or '').strip()]:
        return False
    left = days_to_exam(today)
    return left is None or left >= 0


def _subjects_for(student):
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
    """Questions whose LATEST try was wrong (one query: the database picks each
    question's latest try)."""
    return set(_req_memo('mistake_ids', (student.id, subject_id), lambda: _mistake_ids(student, subject_id)))


def _mistake_ids(student, subject_id):
    from models import db, StudyAnswer
    latest = db.session.query(func.max(StudyAnswer.id)).filter(StudyAnswer.student_id == student.id)
    if subject_id:
        latest = latest.filter(StudyAnswer.subject_id == subject_id)
    latest = latest.group_by(StudyAnswer.question_id)
    return frozenset(qid for (qid,) in db.session.query(StudyAnswer.question_id).filter(
        StudyAnswer.id.in_(latest.scalar_subquery()), StudyAnswer.is_correct.is_(False)).all())


def _topic_of(q, maps, coded):
    from utils.coded_topics import NOT_CODED
    from utils import english_revision as er           # English: by section (Vowels, Synonyms, Novel …)
    t = er.label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, getattr(q, 'section', None),
                 q.question_text, maps, coded)
    return None if t == NOT_CODED else t          # an admin label, not a topic to show students


def topic_stats(student, subject_id):
    """Per topic: questions available, tried, accuracy, weak flag — weakest first
    among those tried."""
    return [dict(r) for r in _req_memo('topic_stats', (student.id, subject_id),
                                       lambda: _topic_stats(student, subject_id))]


def _topic_stats(student, subject_id):
    from models import db, StudyAnswer, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    maps, coded = label_maps({subject_id})
    from utils import english_revision as er
    _store = _req_store()
    eng = er.is_english(subject_id, _store)
    avail = {}
    if eng:                                    # English: by section, so each part JAMB sets is a topic
        for code, topic, sub, sec, text in usable(subject_id).with_entities(
                Q.syllabus_item_code, Q.topic, Q.subtopic, Q.section, Q.question_text).all():
            t = er.label(subject_id, code, topic, sub, sec, text, maps, coded, _store)
            if t:
                avail[t] = avail.get(t, 0) + 1
    else:
        for code, topic, sub, n in (usable(subject_id).with_entities(Q.syllabus_item_code, Q.topic, Q.subtopic, func.count(Q.id))
                                    .group_by(Q.syllabus_item_code, Q.topic, Q.subtopic).all()):
            t, _s = label(subject_id, code, topic, sub, maps, coded)
            if t:
                avail[t] = avail.get(t, 0) + n
    # each try weighted: repeats of the same question count less, variants
    # and first tries in full (utils/study_fresh.py)
    from utils import study_fresh as sf
    extra = (StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.seconds, StudyAnswer.id)
    if eng:
        store, seen = _req_store(), {}

        def lab(qid, code, topic, sub, sec, text):
            if qid not in seen:
                seen[qid] = er.label(subject_id, code, topic, sub, sec, text, maps, coded, store)
            return seen[qid]
        rows = [(lab(qid, code, topic, sub, sec, text), qid, ok, secs, aid)
                for code, topic, sub, sec, text, qid, ok, secs, aid in
                db.session.query(Q.syllabus_item_code, Q.topic, Q.subtopic, Q.section, Q.question_text, *extra)
                .join(StudyAnswer, StudyAnswer.question_id == Q.id)
                .filter(StudyAnswer.student_id == student.id, Q.subject_id == subject_id)
                .order_by(StudyAnswer.id).all()]
    else:
        labs = {}                               # one label per (code, topic, subtopic), not per try

        def lab2(code, topic, sub):
            k = (code, topic, sub)
            if k not in labs:
                labs[k] = label(subject_id, code, topic, sub, maps, coded)[0]
            return labs[k]
        rows = [(lab2(code, topic, sub), qid, ok, secs, aid)
                for code, topic, sub, qid, ok, secs, aid in
                db.session.query(Q.syllabus_item_code, Q.topic, Q.subtopic, *extra)
                .join(StudyAnswer, StudyAnswer.question_id == Q.id)
                .filter(StudyAnswer.student_id == student.id, Q.subject_id == subject_id)
                .order_by(StudyAnswer.id).all()]
    rows += [(label(subject_id, code, topic, sub, maps, coded)[0], None, ok, None, None)
             for code, topic, sub, ok in _school_mock_tries(student, subject_id)]
    tries = sf.tally(rows, sf.variant_ids(student) if rows else set())
    rows = []
    for t, n in avail.items():
        tl = tries.get(t)
        k = tl.n if tl else 0
        accv = tl.accuracy() if tl else None
        rows.append({'topic': t, 'questions': n, 'tried': k, 'accuracy': accv,
                     'weak': k >= 3 and accv is not None and accv < 60, 'uncoded': t == NOT_CODED,
                     'fresh': tl.fresh() if tl else None, 'repeat': tl.repeat() if tl else None,
                     'memorised': bool(tl and tl.memorised())})
    rows.sort(key=lambda r: (r['uncoded'], r['accuracy'] is None, r['accuracy'] if r['accuracy'] is not None else 0,
                             r['topic'].lower()))
    return rows


def _school_mock_tries(student, subject_id):
    """The student's answers in submitted school mocks (bank questions and a
    mock's own questions), as evidence for topic accuracy. Read only: school
    mock data is never changed."""
    from models import db, MockJAMBQuestion as Q, MockJAMBAnswer, MockJAMBAttempt
    try:
        return (db.session.query(Q.syllabus_item_code, Q.topic, Q.subtopic, MockJAMBAnswer.is_correct)
                .join(MockJAMBAnswer, MockJAMBAnswer.question_id == Q.id)
                .join(MockJAMBAttempt, MockJAMBAttempt.id == MockJAMBAnswer.attempt_id)
                .filter(MockJAMBAttempt.student_id == student.id, MockJAMBAttempt.status == 'Submitted',
                        Q.subject_id == subject_id).all())
    except Exception:
        db.session.rollback()
        return []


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
    from utils import english_notes
    own = english_notes.questions_query(subject_id, topic, usable(subject_id)) if topic else None
    base = (_bank_query_filter(subject_id, year=year, body=body, qtype=qtype)(own) if own is not None   # a ready-made English note's section
            else _bank_query_filter(subject_id, year=year, body=body, topic=topic, qtype=qtype)(usable(subject_id)))
    size = max(1, min(int(n or 20), 60))
    if pick == 'all' and not topic:             # Any: a mix of every kind of question
        ids = _mixed_ids(student, subject_id, base, size, rng)
        rows = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1])).all()}
        return [rows[i] for i in ids if i in rows]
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
    if pick == 'repeats':                       # one wording from each repeated question
        rows = base.filter(Q.repeat_group.isnot(None)).with_entities(Q.id, Q.repeat_group).all()
        rng.shuffle(rows)
        seen, ids = set(), []
        for qid, gid in rows:
            if gid not in seen:
                seen.add(gid)
                ids.append(qid)
    elif not topic:                             # Mixed: every topic gets a fair turn
        ids = _take_turns(subject_id, base, max(1, min(int(n or 20), 60)), rng)
    else:
        ids = [i for (i,) in base.with_entities(Q.id).all()]
    rng.shuffle(ids)
    if pick not in ('due', 'mistakes'):         # answered right lately: only when nothing else is left
        ids = _rest_last(student, subject_id, ids)
    ids = ids[:max(1, min(int(n or 20), 60))]
    rng.shuffle(ids)
    rows = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1])).all()}
    return [rows[i] for i in ids if i in rows]


def _rest_last(student, subject_id, ids):
    from utils import study_fresh as sf
    try:
        resting = _req_memo('resting', (student.id, subject_id), lambda: sf.resting_ids(student, subject_id))
    except Exception:
        return ids
    return sf.rest_last(ids, resting)


# "Any": the share of a set each kind gets (of what it can give), in this
# order; whatever is left over is new questions, then any, topic by topic.
MIX = (('due', .2), ('mistakes', .2), ('weak', .15), ('bookmarks', .1), ('repeats', .1), ('new', .25))


def _mixed_ids(student, subject_id, base, n, rng):
    """n question ids drawn from every "Which questions" kind: due for review,
    my mistakes, weak topics, bookmarked, often repeated and new to me, then
    topped up from all questions (every topic in turn). Shuffled."""
    from models import StudyAnswer, StudyBookmark, MockJAMBQuestion as Q
    from routes.mock_jamb import _bank_query_filter
    allowed = None
    def pool(kind):
        nonlocal allowed
        if kind == 'due':
            q = base.filter(Q.id.in_(due_ids(student, subject_id) or [-1]))
        elif kind == 'mistakes':
            q = base.filter(Q.id.in_(list(mistake_ids(student, subject_id)) or [-1]))
        elif kind == 'bookmarks':
            q = base.filter(Q.id.in_(StudyBookmark.query.with_entities(StudyBookmark.question_id).filter_by(student_id=student.id)))
        elif kind == 'repeats':
            rows = base.filter(Q.repeat_group.isnot(None)).with_entities(Q.id, Q.repeat_group).all()
            rng.shuffle(rows)
            seen, out = set(), []
            for qid, gid in rows:
                if gid not in seen:
                    seen.add(gid); out.append(qid)
            return out
        elif kind == 'new':
            done = StudyAnswer.query.with_entities(StudyAnswer.question_id).filter_by(student_id=student.id)
            return _take_turns(subject_id, base.filter(~Q.id.in_(done)), n, rng)
        else:                                   # weak topics (only once some are known)
            ids = set()
            for t in [r['topic'] for r in topic_stats(student, subject_id) if r['weak']]:
                ids |= {i for (i,) in _bank_query_filter(subject_id, topic=t)(base).with_entities(Q.id).all()}
            return list(ids)
        return [i for (i,) in q.with_entities(Q.id).all()]
    out, seen = [], set()
    def add(ids, k):
        ids = [i for i in ids if i not in seen]
        rng.shuffle(ids)
        ids = _rest_last(student, subject_id, ids)
        for i in ids[:k]:
            seen.add(i); out.append(i)
    for kind, share in MIX:
        if len(out) >= n:
            break
        want = n - len(out) if kind == 'new' else max(1, round(n * share))
        try:
            add(pool(kind), min(want, n - len(out)))
        except Exception:
            continue
    if len(out) < n:                            # top up from every question, topic by topic
        add(_take_turns(subject_id, base.filter(~Q.id.in_(list(seen) or [-1])), n - len(out), rng), n - len(out))
    rng.shuffle(out)
    return out[:n]


def _take_turns(subject_id, base, n, rng):
    """n question ids from ``base``, one topic at a time in turn, so a small
    topic comes up as often as a big one (until it runs out). Topics are the
    syllabus topics; questions not yet coded go by their section, else
    together."""
    from models import MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    maps, coded = label_maps({subject_id})
    groups = {}
    for qid, code, top, sub, sec in base.with_entities(Q.id, Q.syllabus_item_code, Q.topic, Q.subtopic,
                                                         Q.section).all():
        t, _s = label(subject_id, code, top, sub, maps, coded)
        key = t if t and t != NOT_CODED else ('s', sec or '')
        groups.setdefault(key, []).append(qid)
    queues = list(groups.values())
    for qu in queues:
        rng.shuffle(qu)
    rng.shuffle(queues)
    out = []
    while len(out) < n and any(queues):
        for qu in queues:
            if qu and len(out) < n:
                out.append(qu.pop())
    return out


def _en_note(q):
    from utils.english_notes import note_topic
    return note_topic(q)


def serialize(qs, student, shuffle_options=True, rng=None, variants=False):
    """Questions as the study page needs them (text already made safe HTML).

    ``shuffle_options``: list each question's options in a new random order
    (on by default, so students learn the answer, not its letter). Each
    option keeps its real letter as its value, so answers are marked and
    saved exactly as before; the page labels options A, B, C... by position."""
    rng = rng or random.Random()
    from models import StudyBookmark
    from utils.mathtext import question_html
    from utils.coded_topics import label_maps
    from utils.jamb_blueprint import is_cloze
    maps, coded = label_maps({q.subject_id for q in qs})
    from models import Subject
    names = {sb.id: sb.name for sb in Subject.query.filter(Subject.id.in_({q.subject_id for q in qs} or {-1})).all()}
    marked = {b for (b,) in StudyBookmark.query.with_entities(StudyBookmark.question_id).filter(
        StudyBookmark.student_id == student.id, StudyBookmark.question_id.in_([q.id for q in qs] or [-1])).all()}
    notes = notes_for(student, {q.id for q in qs})
    # topics with published lesson notes: the summary's "Study the notes" button prefers them
    from models import TopicNote
    from utils import english_notes
    for sid_ in {q.subject_id for q in qs}:
        english_notes.ensure(sid_)
    noted = set(TopicNote.query.with_entities(TopicNote.subject_id, TopicNote.topic).filter(
        TopicNote.subject_id.in_({q.subject_id for q in qs} or {-1}), TopicNote.status == 'published').all())
    out = []
    for q in qs:
        theory = q.question_type == 'theory'
        novel = (q.section or '') == 'novel'         # the AI hasn't read the set novel
        p = q.passage
        out.append({
            'id': q.id, 'theory': theory,
            'html': str(question_html(q.question_text)),
            'options': [] if theory else _ordered([[L, str(question_html(v))] for L, v in q.options if v],
                                                   shuffle_options and not is_cloze(q), rng),
            'correct': None if theory else (q.correct_option or '').upper(),
            'answer': str(question_html(q.answer_text)) if (theory and q.answer_text) else '',
            'passage': ({'title': p.title or p.kind_label, 'html': str(question_html(p.body))} if p is not None else None),
            'image': q.image_url or (p.image_url if p is not None else None),
            'topic': (tp := _topic_of(q, maps, coded) or ''), 'year': q.exam_year or '',
            'subject_id': q.subject_id,
            # an English oral-form / grammar / concord question points at its ready-made note
            'notes_topic': (nt := (_en_note(q) if (q.subject_id, _en_note(q)) in noted else tp)),
            'has_notes': (q.subject_id, nt) in noted,
            'body': ('Practice' if (q.source or '') == 'practice' else (q.exam_body or '')), 'bookmarked': q.id in marked, 'subject': names.get(q.subject_id, ''),
            'note': notes.get(q.id, ''),
            'explain': (str(question_html(q.explanation))
                        if (not theory and q.explanation and not (novel and q.explanation_source == 'ai')) else ''),
            'explain_ai': q.explanation_source == 'ai', 'novel': novel,
            'repeat': q.repeat_count or 0,
            # oral forms: the app offers "Listen" (the phone's own voice)
            'oral': (q.section or '') if (q.section or '') in ORAL_KEYS else '',
        })
    if variants:                                  # seen before: new numbers, same method
        try:
            from utils import question_variants as qv
            qv.apply_to_items(out, qs, student, rng)
        except Exception:
            from models import db
            db.session.rollback()
    return out


def _ordered(opts, shuffle, rng):
    if shuffle and len(opts) > 1:
        rng.shuffle(opts)
    return opts


def _confident(v):
    """'sure' / True → True, 'guess' / False → False, anything else → None."""
    if v in (True, False):
        return v
    v = str(v or '').strip().lower()
    return True if v in ('1', 'true', 'sure', 'yes') else False if v in ('0', 'false', 'guess', 'no') else None


def _seconds(v):
    try:
        n = int(round(float(v)))
    except (TypeError, ValueError):
        return None
    return n if 0 < n <= 3600 else None


def record(student, question, selected=None, correct=None, mode='practice', confident=None, seconds=None,
           variant=None):
    """Save one try. Objective: marked against the key. Theory: the student's
    own 'I got it' / 'I missed it'. ``confident`` is the student's "sure" /
    "guessing"; ``seconds`` the time they spent on it. ``variant``: the seed
    of the new numbers it was shown with (utils/question_variants) — marked
    against that variant's own answer."""
    from models import db, StudyAnswer
    vkey = None
    if question.question_type == 'theory':
        partly = str(correct).lower() == 'partly'
        ok, sel = (False if partly else bool(correct)), ('P' if partly else None)
        mode = 'theory'
    else:
        sel = (selected or '').strip().upper()[:1] or None
        if variant not in (None, '', 0, '0'):
            from utils import question_variants as qv
            vkey = qv.mark(question, variant)
        ok = bool(sel) and sel == (vkey or (question.correct_option or '').upper())
    row = StudyAnswer(student_id=student.id, question_id=question.id, subject_id=question.subject_id,
                      selected=sel, is_correct=ok, mode=mode,
                      confident=None if mode == 'theory' else _confident(confident),
                      seconds=None if mode == 'theory' else _seconds(seconds))
    db.session.add(row)
    if vkey:
        from utils import question_variants as qv
        qv.remember(student, question, variant, row)
    return ok


def variant_key(question, variant):
    """The key to show back after an answer: the variant's own when it was one."""
    if variant not in (None, '', 0, '0'):
        from utils import question_variants as qv
        k = qv.mark(question, variant)
        if k:
            return k
    return (question.correct_option or '').upper()


# ---- spaced repetition + the Daily mix -------------------------------------
# After a try, a question comes back for review: wrong -> the next day; right
# -> after a gap that grows with each right answer in a row. Reviewing just as
# you're about to forget is what makes it stick.
INTERVALS = (1, 3, 7, 16, 35)        # days, by how many times in a row it was right (0 = last try wrong)
DAILY_PER_SUBJECT = 3                # one review, one weak topic, one new
DAILY_SUBJECTS = 4
PARTLY_GAP = 2                       # theory marked "partly": back in two days


def review_schedule(student, subject_id=None):
    """{question_id: (due_date, streak)} for every question the student has tried."""
    from datetime import timedelta
    from models import db, StudyAnswer
    q = db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at,
                         StudyAnswer.selected, StudyAnswer.confident).filter(StudyAnswer.student_id == student.id)
    if subject_id:
        q = q.filter(StudyAnswer.subject_id == subject_id)
    hist = {}
    for qid, ok, at, sel, sure in q.order_by(StudyAnswer.id).all():
        hist.setdefault(qid, []).append((ok and sure is not False, at, sel, ok))
    out = {}
    for qid, tries in hist.items():
        streak = 0
        for ok, _at, _sel, _raw in reversed(tries):
            if not ok:
                break
            streak += 1
        last = tries[-1][1]
        if tries[-1][0]:
            gap = INTERVALS[min(streak, len(INTERVALS) - 1)]
        elif tries[-1][3]:                      # right, but a guess: not learnt yet — back in 3 days
            gap = INTERVALS[1]
        else:                                   # wrong: tomorrow; theory "partly": in two days
            gap = PARTLY_GAP if tries[-1][2] == 'P' else INTERVALS[0]
        out[qid] = ((last.date() if last else None) and last.date() + timedelta(days=gap), streak)
    return out


def due_ids(student, subject_id=None, today=None):
    """Questions due for review today (or overdue), most overdue first."""
    from models import local_now
    today = today or local_now().date()
    sched = review_schedule(student, subject_id)
    due = [(d, qid) for qid, (d, _s) in sched.items() if d and d <= today]
    return [qid for _d, qid in sorted(due)]


def jamb_subject_rows(student):
    """``subjects_for`` rows for the student's JAMB subjects only (Use of English
    always among them), English first — [] when no JAMB subjects are recorded."""
    from utils.jamb_blueprint import norm_subject

    def key(name):                       # "Use of English" == "English Language", "Maths" == "Mathematics"
        return _norm(norm_subject(name or ''))
    reg = {key(n) for n in (getattr(student, 'jamb_subject_list', None) or []) if (n or '').strip()}
    if not reg:
        return []
    reg.add(key('English Language'))
    mine = [r for r in all_subjects_for(student) if key(r['name']) in reg]
    mine.sort(key=lambda r: ('english' not in r['name'].lower(), r['name'].lower()))
    return mine


def daily_subjects(student):
    """The student's JAMB subjects that have questions (English first, up to 4)
    — none until their JAMB subjects are recorded."""
    return jamb_subject_rows(student)[:DAILY_SUBJECTS]


def daily_per_subject(today=None):
    """Questions per subject in the Daily mix: 3, rising to 4 in the last 60
    days before JAMB and 5 in the last 30 (when the school set the date)."""
    left = days_to_exam(today)
    if left is None or left < 0:
        return DAILY_PER_SUBJECT
    return 5 if left <= 30 else (4 if left <= 60 else DAILY_PER_SUBJECT)


def _daily_fill(student, sid, pool, picks, per, rng, due_all, tried_q, studied, english, last):
    """Add up to ``per`` of one subject's Daily mix questions from ``pool`` to
    ``picks``: due reviews, weak topics (only ``studied`` ones, when given), new
    ones; English always gets an oral-forms and a novel question. ``last``: the
    final pass, which takes any question when nothing else is left."""
    from models import MockJAMBQuestion as Q
    from sqlalchemy import func
    from routes.mock_jamb import _bank_query_filter
    from utils.study_paper import mock_wrong_ids

    def in_pool(ids):
        if not ids:
            return []
        ok = {i for (i,) in pool.filter(Q.id.in_(ids)).with_entities(Q.id).all()}
        return [i for i in ids if i in ok]

    def sample(q, n):
        return [i for (i,) in q.with_entities(Q.id).order_by(func.random()).limit(n).all()]

    due = in_pool(due_all[:200])
    due += [q for q in in_pool(list(mock_wrong_ids(student, sid))[:200]) if q not in due]
    weak_topics = [r['topic'] for r in topic_stats(student, sid)
                   if r['weak'] and (studied is None or r['topic'] in studied)]
    rng.shuffle(weak_topics)
    weak = [sample(_bank_query_filter(sid, topic=t)(pool), per) for t in weak_topics[:3]]
    new = sample(pool.filter(~Q.id.in_(tried_q)), per * 2)
    k = 0
    from utils import english_revision as er
    if english and er.is_english(sid) and not picks:     # always one oral-forms and one novel question
        ok_ids = {i for (i,) in pool.with_entities(Q.id).all()}
        picks += er.daily_picks(student, sid, ok_ids, rng)[:max(0, per - 1)]

    def take(lst):
        while lst:
            x = lst.pop(0)
            if x not in picks:
                picks.append(x)
                return True
        return False

    while len(picks) < per and (due or new or any(weak)):
        kind = k % 3
        k += 1
        if kind == 0 and take(due):
            continue
        if kind == 1 and weak:
            lst = weak[(k // 3) % len(weak)]
            if take(lst):
                continue
        take(new) or take(due) or any(take(w) for w in weak)
    if len(picks) < per and last:                          # everything tried, nothing due: any
        rest = [i for i in sample(pool, per * 3) if i not in picks]
        picks += rest[:per - len(picks)]


def _pick_daily(student, today):
    """Choose today's questions: per subject one due review, one from a weak
    topic, one new (repeating that pattern when the mix is bigger near the
    exam), first from the topics the student has studied on purpose
    (study_review.studied_topics); a student who hasn't studied enough yet
    gets the rest from the whole bank as before. Objective only (marked
    instantly).

    Asks the database for a handful of random candidates instead of loading
    every question id of a subject (a big bank made this take a second)."""
    from models import MockJAMBQuestion as Q, StudyAnswer
    from utils import study_review as _sr
    rng = random.Random('%s-%s' % (student.id, today.isoformat()))
    sched = review_schedule(student)
    due_all = [qid for _d, qid in sorted((d, q) for q, (d, _s) in sched.items() if d and d <= today)]
    tried_q = StudyAnswer.query.with_entities(StudyAnswer.question_id).filter_by(student_id=student.id)
    per = daily_per_subject(today)
    chosen = []
    for sub in daily_subjects(student):
        sid = sub['id']
        full = usable(sid).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))
        mine = _sr.studied_query(student, sid, full)
        studied = {t for _s, t in _sr.studied_topics(student, [sid])}
        picks = []
        if mine is not None:                       # first: topics the student has studied
            _daily_fill(student, sid, mine, picks, per, rng, due_all, tried_q, studied, english=True, last=False)
        if len(picks) < per:                       # not studied (enough) yet: the usual mix tops it up
            _daily_fill(student, sid, full, picks, per, rng, due_all, tried_q, None, english=True, last=True)
        chosen += picks[:per]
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


# ---- school settings for the study area -----------------------------------
SETTING_EXAM_DATE = 'study_exam_date'          # ISO date of the JAMB exam (UTME)
SETTING_LEADERBOARD = 'study_leaderboard'      # bool, off by default
SETTING_CHALLENGES = 'study_challenges'       # bool, on by default: challenge a classmate
SETTING_AI = 'study_ai_explain'                # bool, off by default
SETTING_AI_MODEL = 'study_ai_model'
AI_MODELS = (('claude-opus-5-5', 'Claude Opus 5.5 — best explanations'),
             ('claude-sonnet-5-5', 'Claude Sonnet 5.5 — good, cheaper'),
             ('claude-haiku-5-5', 'Claude Haiku 5.5 — cheapest'))


SETTING_QTYPES = 'study_question_types'       # auto (default) | objective | theory | both
SETTING_QTYPES_UNTIL = 'study_question_types_until'   # the JAMB date an admin's choice was made for
QTYPES = (('auto', 'Automatic: both, then objective only in the last 3 months before JAMB'),
          ('objective', 'Objective only'), ('theory', 'Theory only'), ('both', 'Objective and theory'))


def _three_months_before(d):
    from datetime import date
    m, y = d.month - 3, d.year
    if m < 1:
        m, y = m + 12, y - 1
    for day in (d.day, 30, 29, 28):
        try:
            return date(y, m, day)
        except ValueError:
            continue


def auto_question_types(today=None):
    """Objective only in the 3 months before JAMB; both when JAMB is further
    off, has passed, or no JAMB date is set."""
    from models import local_now
    today = today or local_now().date()
    d = exam_date()
    if d is None:
        return 'both'
    if today > d:
        return 'both'
    return 'objective' if today >= _three_months_before(d) else 'both'


def question_type_choice(today=None):
    """(what the admin chose, whether it still applies). A choice is kept
    until the JAMB date it was made for has passed, then it's back to auto."""
    from datetime import date
    from models import local_now
    v = (setting(SETTING_QTYPES, 'auto') or 'auto').strip().lower()
    if v not in dict(QTYPES) or v == 'auto':
        return 'auto', True
    until = (setting(SETTING_QTYPES_UNTIL, '') or '').strip()
    try:
        if until and (today or local_now().date()) > date.fromisoformat(until):
            return v, False
    except ValueError:
        pass
    return v, True


def question_types(today=None):
    """objective | theory | both: what students are shown now."""
    v, live = question_type_choice(today)
    return v if (live and v != 'auto') else auto_question_types(today)


def set_question_types(value):
    from models import SchoolSettings
    if value not in dict(QTYPES):
        return
    d = exam_date()
    SchoolSettings.set(SETTING_QTYPES, value, 'string', 'Question types students study')
    SchoolSettings.set(SETTING_QTYPES_UNTIL, d.isoformat() if (d and value != 'auto') else '', 'string',
                       'The JAMB date the question-type choice holds until')


def question_types_note(today=None):
    """One line for the settings page: what students see now, and why."""
    v, live = question_type_choice(today)
    now = dict(QTYPES)[question_types(today)].split(':')[0]
    d = exam_date()
    if v != 'auto' and live:
        return 'Now: %s (your choice%s).' % (now, ', until JAMB on %s' % d.strftime('%d %b %Y') if d else '')
    if v != 'auto':
        return 'Now: %s. Your earlier choice ended when JAMB passed, so it is automatic again.' % now
    if d is None:
        return 'Now: %s. Set the JAMB date and it will switch to objective only for the last 3 months before JAMB.' % now
    return 'Now: %s (automatic; objective only from %s, both again after JAMB on %s).' % (
        now, _three_months_before(d).strftime('%d %b'), d.strftime('%d %b %Y'))


def type_clause(Q):
    """The filter for the question types students may study, or None for both."""
    mode = question_types()
    if mode == 'both':
        return None
    if mode == 'theory':
        return Q.question_type == 'theory'
    return (Q.question_type.is_(None)) | (Q.question_type != 'theory')


def setting(key, default=None):
    try:
        from models import SchoolSettings
        return SchoolSettings.get(key, default)
    except Exception:
        return default


def exam_date():
    from datetime import date
    raw = (setting(SETTING_EXAM_DATE, '') or '').strip()
    try:
        return date.fromisoformat(raw) if raw else None
    except ValueError:
        return None


def days_to_exam(today=None):
    from models import local_now
    d = exam_date()
    if not d:
        return None
    return (d - (today or local_now().date())).days


def countdown(student, today=None):
    """{'days', 'date', 'weak'} for the study home, or None when no date is set
    (or it has passed)."""
    left = days_to_exam(today)
    if left is None or left < 0:
        return None
    weak = sum(1 for sub in daily_subjects(student) for r in topic_stats(student, sub['id']) if r['weak'])
    return {'days': left, 'date': exam_date(), 'weak': weak, 'per_subject': daily_per_subject(today)}


# ---- projected JAMB score ---------------------------------------------------
# Each subject is scored out of 100 like JAMB. A topic counts by how often it
# comes up in JAMB past questions; the student's accuracy on it is their own
# tries, pulled towards their subject average when they've tried only a few
# (and towards a cautious 40% when they've tried none in the subject).
PROJ_MIN_ANSWERS = 15
_PRIOR_K = 3
_BASE = 0.4
_TARGET = 0.8


_WEIGHTS = {}
WEIGHTS_SECONDS = 600


def _topic_weights(subject_id):
    """Share of the bank in each topic (cached 10 min: it only changes when
    questions are added)."""
    import time
    from flask import has_app_context
    try:
        from utils.tenant_runtime import current_tenant
        t = current_tenant() if has_app_context() else None
        tkey = t.subdomain if t is not None else ''
    except Exception:
        tkey = ''
    k = (tkey, subject_id)
    hit = _WEIGHTS.get(k)
    if hit and time.monotonic() - hit[0] < WEIGHTS_SECONDS:
        return dict(hit[1])
    w = _topic_weights_now(subject_id)
    _WEIGHTS[k] = (time.monotonic(), w)
    return dict(w)


def _topic_weights_now(subject_id):
    from models import MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label
    maps, coded = label_maps({subject_id})
    base = usable(subject_id).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))
    jamb = base.filter(Q.exam_body.in_(('JAMB', 'Both')))
    src = jamb if jamb.first() is not None else base
    counts = {}
    for code, topic, sub, n in (src.with_entities(Q.syllabus_item_code, Q.topic, Q.subtopic, func.count(Q.id))
                                .group_by(Q.syllabus_item_code, Q.topic, Q.subtopic).all()):
        t, _s = label(subject_id, code, topic, sub, maps, coded)
        if t:
            counts[t] = counts.get(t, 0) + n
    total = sum(counts.values())
    return {t: n / total for t, n in counts.items()} if total else {}


# The latest Mock JAMB counts too: its answers like practice answers, and its
# score per subject blended in at MOCK_WEIGHT, fading as the student practises
# that subject afterwards (half weight after MOCK_FADE more answers).
MOCK_WEIGHT = 0.4
MOCK_FADE = 60
_SUBJECT_ALIASES = {'useofenglish': 'englishlanguage', 'english': 'englishlanguage'}


def _subject_key(name):
    k = _norm(name)
    return _SUBJECT_ALIASES.get(k, k)


def _mock_answer_counts(student, subject_ids):
    """{subject_id: (answered, correct)} over the student's submitted online mocks."""
    from models import db, MockJAMBQuestion as Q, MockJAMBAnswer, MockJAMBAttempt
    if not subject_ids:
        return {}
    try:
        rows = (db.session.query(Q.subject_id, func.count(MockJAMBAnswer.id),
                                 func.sum(func.cast(MockJAMBAnswer.is_correct, db.Integer)))
                .join(MockJAMBAnswer, MockJAMBAnswer.question_id == Q.id)
                .join(MockJAMBAttempt, MockJAMBAttempt.id == MockJAMBAnswer.attempt_id)
                .filter(MockJAMBAttempt.student_id == student.id, MockJAMBAttempt.status == 'Submitted',
                        MockJAMBAnswer.selected_option.isnot(None), Q.subject_id.in_(list(subject_ids)))
                .group_by(Q.subject_id).all())
    except Exception:
        db.session.rollback()
        return {}
    return {sid: (n or 0, c or 0) for sid, n, c in rows}


def latest_mock(student):
    """The student's most recent Mock JAMB result (sat online or typed in):
    {'name', 'total', 'date', 'subjects': {subject key: score /100}}, or None."""
    from models import db
    from models.mock_jamb import MockJAMBResult, MockJAMBExam
    try:
        row = (db.session.query(MockJAMBResult, MockJAMBExam)
               .join(MockJAMBExam, MockJAMBExam.id == MockJAMBResult.mock_exam_id)
               .filter(MockJAMBResult.student_id == student.id)
               .order_by(MockJAMBExam.exam_date.desc(), MockJAMBExam.id.desc()).first())
    except Exception:
        db.session.rollback()
        return None
    if not row:
        return None
    r, ex = row
    subs = {_subject_key(x['name']): x['score'] for x in r.subjects_list if x.get('name') and x.get('score') is not None}
    if not subs:
        return None
    return {'name': ex.display_name, 'total': r.total_score, 'date': ex.exam_date, 'subjects': subs}


def projection(student, with_mock=True):
    """Estimated JAMB score per subject (out of 100) and in total, with the topic
    that would add the most points. None until the student has answered enough
    questions in their JAMB subjects. with_mock=False leaves the latest Mock
    JAMB out (for a caller that weighs the mocks separately)."""
    from utils.coded_topics import NOT_CODED
    from models import db, StudyAnswer
    subs = daily_subjects(student)
    if not subs:
        return None
    rows, answered = [], 0
    mock = latest_mock(student) if with_mock else None
    mock_counts = _mock_answer_counts(student, [x["id"] for x in subs]) if with_mock else {}
    counts = _req_memo('answer_counts', (student.id, tuple(x['id'] for x in subs)), lambda: {
        sid: (n, c) for sid, n, c in db.session.query(
            StudyAnswer.subject_id, func.count(StudyAnswer.id), func.sum(func.cast(StudyAnswer.is_correct, db.Integer)))
        .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id.in_([x['id'] for x in subs]))
        .group_by(StudyAnswer.subject_id).all()})
    for sub in subs:
        stats = {r['topic']: r for r in topic_stats(student, sub['id'])}
        weights = _topic_weights(sub['id'])
        n, c = counts.get(sub['id'], (0, 0))
        n, c = n or 0, c or 0                                  # every answer, topic-tagged or not
        mn, mc = mock_counts.get(sub['id'], (0, 0))            # + answers in submitted online mocks
        n, c = n + mn, c + mc
        answered += n
        mean = (c + _PRIOR_K * _BASE) / (n + _PRIOR_K)
        if not weights and n:                                  # no topic tags: the subject average
            weights = {}
            rows.append({'id': sub['id'], 'name': sub['name'], 'answered': n, 'score': round(100 * mean),
                         'coverage': 0, 'gain': None})
            continue
        score, covered, best = 0.0, 0.0, None
        for t, w in weights.items():
            r = stats.get(t)
            k = r['tried'] if r else 0
            ct = round((r['accuracy'] or 0) * k / 100) if k else 0
            acc = (ct + _PRIOR_K * mean) / (k + _PRIOR_K)
            score += w * acc
            covered += w if k else 0
            gain = 100 * w * max(0.0, _TARGET - acc)
            if t != NOT_CODED and (best is None or gain > best[1]):
                best = (t, gain)
        rows.append({'id': sub['id'], 'name': sub['name'], 'answered': n,
                     'score': round(100 * score) if weights else None,
                     'coverage': round(100 * covered),
                     'gain': ({'topic': best[0], 'points': max(1, round(best[1]))} if best and best[1] >= 0.5 else None)})
    mock_used = _blend_mock(student, rows, mock)
    if answered < PROJ_MIN_ANSWERS and not mock_used:
        return {'ready': False, 'answered': answered, 'need': PROJ_MIN_ANSWERS - answered, 'subjects': rows}
    scored = [r for r in rows if r['score'] is not None]
    total = sum(r['score'] for r in scored)
    out_of = 100 * len(scored)
    if len(scored) < 4 and scored:                          # fewer than 4 subjects: scale to 400
        total, out_of = round(total * 400 / out_of), 400
    gains = sorted([r for r in scored if r['gain']], key=lambda r: -r['gain']['points'])
    conf = 'rough' if answered < 60 else ('fair' if answered < 200 else 'good')
    if mock_used and conf == 'rough':
        conf = 'fair'                                        # a full timed paper is real evidence
    return {'ready': True, 'answered': answered, 'total': total, 'out_of': out_of, 'subjects': rows,
            'confidence': conf, 'tip': ({'subject': gains[0]['name'], 'topic': gains[0]['gain']['topic'],
                                         'points': gains[0]['gain']['points'], 'id': gains[0]['id']}
                                        if gains else None),
            'scaled': len(scored) < 4,
            'mock': ({'name': mock['name'], 'total': mock['total'],
                      'weight': round(100 * sum(r.get('mock_weight', 0) for r in scored) / len(scored))}
                     if mock_used and scored else None)}


def _blend_mock(student, rows, mock):
    """Blend the latest mock's subject scores into the practice estimate. A
    subject's mock weight starts at MOCK_WEIGHT and halves after MOCK_FADE
    practice answers in that subject since the mock. Returns True if used."""
    from datetime import datetime, time as dtime
    from models import db, StudyAnswer
    if not mock:
        return False
    since = datetime.combine(mock['date'], dtime.min) if mock.get('date') else None
    used = False
    for r in rows:
        ms = mock['subjects'].get(_subject_key(r['name']))
        if ms is None:
            continue
        after = 0
        if since is not None:
            after = (db.session.query(func.count(StudyAnswer.id))
                     .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id == r['id'],
                             StudyAnswer.created_at >= since).scalar()) or 0
        w = MOCK_WEIGHT * MOCK_FADE / (MOCK_FADE + after)
        if r['score'] is None or not r.get('answered'):      # nothing answered yet: the mock is all we have
            r['score'], w = int(round(ms)), 1.0
        else:
            r['practice'] = r['score']
            r['score'] = int(round((1 - w) * r['score'] + w * ms))
        r['mock'], r['mock_weight'] = ms, w
        used = True
    return used


# ---- personal notes ---------------------------------------------------------
NOTE_MAX = 500


def notes_for(student, qids):
    from models import StudyNote
    if not qids:
        return {}
    return {n.question_id: n.text for n in StudyNote.query.filter(
        StudyNote.student_id == student.id, StudyNote.question_id.in_(list(qids))).all()}


def save_note(student, question_id, text):
    from models import db, StudyNote
    text = (text or '').strip()[:NOTE_MAX]
    row = StudyNote.query.filter_by(student_id=student.id, question_id=question_id).first()
    if not text:
        if row:
            db.session.delete(row)
        return None
    if row:
        row.text = text
    else:
        db.session.add(StudyNote(student_id=student.id, question_id=question_id, text=text))
    return text


# ---- target course vs projection -------------------------------------------
def target_info(student):
    """{'score', 'course', 'university'} — the JAMB score the student's chosen
    course needs (their recorded target, else the course's cut-off), or None."""
    score = getattr(student, 'jamb_target', None)
    course = getattr(student, 'target_course_name', None)
    uni = getattr(student, 'target_university_name', None)
    if not score and getattr(student, 'target_course_id', None):
        try:
            from models.models_university import effective_cutoff
            score = effective_cutoff(getattr(student, 'target_university', None),
                                     getattr(student, 'target_course', None))
        except Exception:
            score = None
    if not score:
        return None
    return {'score': int(score), 'course': course, 'university': uni}


# ---- progress over time ----------------------------------------------------
PROGRESS_WEEKS = 12


def record_progress(student, proj, today=None):
    """Save this week's point (projected score + accuracy) — called when the
    study home is opened; one row per week, updated in place."""
    from models import db, StudyProgress, local_now
    if not proj or not proj.get('ready'):
        return
    today = today or local_now().date()
    week = today - timedelta(days=today.weekday())
    row = StudyProgress.query.filter_by(student_id=student.id, week=week).first()
    if row is None:
        row = StudyProgress(student_id=student.id, week=week)
        db.session.add(row)
    row.projected, row.out_of = proj['total'], proj['out_of']
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()


def progress_series(student, today=None):
    """The last 12 weeks: projected score (where recorded) and questions answered
    and accuracy that week."""
    from datetime import datetime
    from models import db, StudyProgress, StudyAnswer, local_now
    today = today or local_now().date()
    this_week = today - timedelta(days=today.weekday())
    weeks = [this_week - timedelta(weeks=k) for k in range(PROGRESS_WEEKS - 1, -1, -1)]
    snap = {r.week: r for r in StudyProgress.query.filter(StudyProgress.student_id == student.id,
                                                          StudyProgress.week >= weeks[0]).all()}
    since = datetime.combine(weeks[0], datetime.min.time())
    per = {}
    for ok, at in (db.session.query(StudyAnswer.is_correct, StudyAnswer.created_at)
                   .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= since).all()):
        if not at:
            continue
        d = at.date()
        w = d - timedelta(days=d.weekday())
        x = per.setdefault(w, [0, 0])
        x[0] += 1 if ok else 0
        x[1] += 1
    out = []
    for w in weeks:
        c, n = per.get(w, (0, 0))
        r = snap.get(w)
        out.append({'week': w, 'answered': n, 'accuracy': round(100 * c / n) if n else None,
                    'projected': r.projected if r else None, 'out_of': r.out_of if r else None})
    return out


# ---- English sprint (lexis & structure) -------------------------------------
# Every stand-alone part of the Use of English paper, in the syllabus order.
# With the English syllabus imported, grammar and the five oral forms have their
# own sections; without it they sit in 'lexis_structure' and 'oral'.
SPRINT_SECTIONS = (('sentence_interpretation', 'Sentence interpretation'), ('antonyms', 'Antonyms'),
                   ('synonyms', 'Synonyms'), ('basic_grammar', 'Basic grammar'),
                   ('lexis_structure', 'Sentence completion'),
                   ('vowels', 'Vowels'), ('consonants', 'Consonants'), ('rhymes', 'Rhymes'),
                   ('word_stress', 'Word stress'), ('emphatic_stress', 'Emphatic stress'),
                   ('oral', 'Oral forms'))
ORAL_KEYS = ('vowels', 'consonants', 'rhymes', 'word_stress', 'emphatic_stress', 'oral')
SPRINT_GROUPS = {'oral_all': ('All oral forms', ORAL_KEYS)}
SPRINT_SIZE = 20


def sprint_label(section):
    if section in SPRINT_GROUPS:
        return SPRINT_GROUPS[section][0]
    return dict(SPRINT_SECTIONS).get(section, 'Mixed')


def english_subject():
    from models import Subject
    from utils.jamb_blueprint import norm_subject
    for s in Subject.query.filter(Subject.name.ilike('%english%')).all():
        if norm_subject(s.name) == 'english language' and usable(s.id, unread_ok=True).first() is not None:
            return s
    return None


def sprint_sections(subject_id):
    """Sections that have questions, with how many."""
    from models import MockJAMBQuestion as Q
    keys = [k for k, _l in SPRINT_SECTIONS]
    counts = dict(usable(subject_id).filter(Q.section.in_(keys), Q.passage_id.is_(None),
                                            (Q.question_type.is_(None)) | (Q.question_type != 'theory'))
                  .with_entities(Q.section, func.count(Q.id)).group_by(Q.section).all())
    out = [{'key': k, 'label': l, 'count': counts.get(k, 0)} for k, l in SPRINT_SECTIONS if counts.get(k)]
    for g, (label, members) in SPRINT_GROUPS.items():
        have = [k for k in members if counts.get(k)]
        if len(have) > 1:                     # worth a "practise them all" choice
            out.append({'key': g, 'label': label, 'count': sum(counts[k] for k in have)})
    return out


def sprint_set(student, subject_id, section=None, n=SPRINT_SIZE, rng=None):
    """Quick stand-alone English questions, new and missed ones first. Mixed
    and "All oral forms" take turns across their parts, so a small part
    (rhymes) comes up as often as a big one (grammar)."""
    from models import MockJAMBQuestion as Q
    rng = rng or random.Random()
    keys = [k for k, _l in SPRINT_SECTIONS]
    base = usable(subject_id).filter(Q.passage_id.is_(None),
                                     (Q.question_type.is_(None)) | (Q.question_type != 'theory'))
    if section in SPRINT_GROUPS:
        base = base.filter(Q.section.in_(SPRINT_GROUPS[section][1]))
    else:
        base = base.filter(Q.section == section) if section in keys else base.filter(Q.section.in_(keys))
    by_sec = {}
    for i, sec in base.with_entities(Q.id, Q.section).all():
        by_sec.setdefault(sec, []).append(i)
    sched = review_schedule(student, subject_id)
    share = -(-n // max(1, len(by_sec)))          # each part's fair share, rounded up

    def order(ids):
        """One part's questions, best first: some missed ones, then new, then the rest."""
        new = [i for i in ids if i not in sched]
        missed = [i for i in ids if i in sched and sched[i][1] == 0]
        rest = [i for i in ids if i in sched and sched[i][1] > 0]
        for lst in (new, missed, rest):
            rng.shuffle(lst)
        first = missed[:max(1, share // 3)] + new
        return first + [i for i in rest + missed if i not in first]

    queues = [order(ids) for ids in by_sec.values()]
    rng.shuffle(queues)
    from utils import english_revision as er           # lean on the student's weakest sound
    have = {i for ids in by_sec.values() for i in ids}
    pick = [i for i in er.sprint_share(student, subject_id, section, n, rng) if i in have][:n]
    queues = [[i for i in qu if i not in pick] for qu in queues]
    while len(pick) < n and any(queues):
        for qu in queues:                          # one from each part in turn
            if qu and len(pick) < n:
                pick.append(qu.pop(0))
    rng.shuffle(pick)
    rows = {q.id: q for q in Q.query.filter(Q.id.in_(pick or [-1])).all()}
    return [rows[i] for i in pick if i in rows]


# ---- the recommended novel ----------------------------------------------------
SETTING_NOVEL = 'study_novel'           # staff override; empty = the UTME's current text
NOVEL_SIZE = 20


def utme_year(today=None):
    """The UTME students are preparing for: the JAMB date when set, else this
    year's (Jan–Jun) or next year's (Jul–Dec)."""
    from models import local_now
    d = exam_date()
    if d:
        return d.year
    today = today or local_now().date()
    return today.year + (1 if today.month >= 7 else 0)


def current_novel(today=None):
    """The JAMB novel students should study now (staff choice, else the one
    JAMB set for the coming UTME), or None."""
    from utils import myschool as ms
    chosen = (setting(SETTING_NOVEL, '') or '').strip()
    return chosen or ms.current_novel(utme_year(today))


def novel_titles(subject_id):
    """Novels with questions in the bank: [(title, count)], most questions first."""
    from models import MockJAMBQuestion as Q
    from utils import myschool as ms
    agg, names = {}, {}
    for topic, n in (usable(subject_id, all_novels=True).filter(Q.section == 'novel')
                     .with_entities(Q.topic, func.count(Q.id)).group_by(Q.topic).all()):
        if not topic or ms.is_generic_novel_tag(topic):
            continue
        k = ms.novel_key(topic)
        names.setdefault(k, topic)
        agg[k] = agg.get(k, 0) + n
    return sorted(((names[k], n) for k, n in agg.items()), key=lambda x: -x[1])


def novel_for_students():
    """The novel students see on their study page — when it has questions,
    chapters to read or a PDF — else None."""
    title = current_novel()
    if not title:
        return None
    eng = english_subject()
    if eng is not None and novel_ids(eng.id, title, unread_ok=True):
        return title
    from utils import novels
    row = novels.get(title)
    if row is not None and (row.pdf_name or row.chapters.filter_by(published=True).first() is not None):
        return title
    return None


NOVEL_SIZES = (5, 10, 20, 40, 60)


def novel_sizes(total):
    """Set sizes a student can pick: 5, 10, 20, 40, 60 — those below what the
    novel has, then "all" (up to 60)."""
    if not total:
        return []
    out = [n for n in NOVEL_SIZES if n < total]
    out.append(min(total, NOVEL_SIZES[-1]))
    return sorted(set(out))


def novel_ids(subject_id, title, chapter=None, unread_ok=None):
    """Question ids on a novel students may get — only one chapter's when
    ``chapter`` is given (questions tagged "Chapter N")."""
    from models import MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.novels import chapter_of
    if not title:
        return []
    return [i for i, topic, sub in usable(subject_id, unread_ok=(chapter is not None) if unread_ok is None else unread_ok).filter(
        Q.section == 'novel', (Q.question_type.is_(None)) | (Q.question_type != 'theory'))
        .with_entities(Q.id, Q.topic, Q.subtopic).all()
        if ms.same_novel(title, topic or '') and (chapter is None or chapter_of(sub) == chapter)]


def novel_chapter_counts(subject_id, title):
    """{chapter number: questions students may get on that chapter}."""
    from models import MockJAMBQuestion as Q
    from utils import myschool as ms
    from utils.novels import chapter_of
    out = {}
    if not title or not subject_id:
        return out
    for topic, sub in usable(subject_id, unread_ok=True).filter(
            Q.section == 'novel', (Q.question_type.is_(None)) | (Q.question_type != 'theory')) \
            .with_entities(Q.topic, Q.subtopic).all():
        n = chapter_of(sub)
        if n and ms.same_novel(title, topic or ''):
            out[n] = out.get(n, 0) + 1
    return out


def _fresh_first(student, subject_id, ids, n, rng):
    """Up to ``n`` of ``ids``: some recently missed, then new, then the rest."""
    sched = review_schedule(student, subject_id)
    new = [i for i in ids if i not in sched]
    missed = [i for i in ids if i in sched and sched[i][1] == 0]
    rest = [i for i in ids if i in sched and sched[i][1] > 0]
    for lst in (new, missed, rest):
        rng.shuffle(lst)
    pick = (missed[:n // 3] + new)[:n]
    pick += [i for i in rest + missed if i not in pick][:n - len(pick)]
    rng.shuffle(pick)
    return pick


def novel_set(student, subject_id, title, n=NOVEL_SIZE, rng=None, chapter=None):
    from models import MockJAMBQuestion as Q
    rng = rng or random.Random()
    pick = _fresh_first(student, subject_id, novel_ids(subject_id, title, chapter), n, rng)
    rows = {q.id: q for q in Q.query.filter(Q.id.in_(pick or [-1])).all()}
    return [rows[i] for i in pick if i in rows]


def novel_progress(student, subject_id, title, chapter=None):
    """{'questions', 'tried', 'accuracy', 'locked'} for one novel (or one chapter
    of it); 'locked': questions that unlock as the student reads more chapters."""
    from models import db, StudyAnswer
    ids = novel_ids(subject_id, title, chapter)
    # questions waiting for chapters the student hasn't finished reading
    locked = 0 if chapter is not None else max(0, len(novel_ids(subject_id, title, unread_ok=True)) - len(ids))
    if not ids:
        return {'questions': 0, 'tried': 0, 'accuracy': None, 'locked': locked}
    rows = db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct).filter(
        StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(ids)).all()
    n = len(rows)
    c = sum(1 for _q, ok in rows if ok)
    return {'questions': len(ids), 'tried': len({q for q, _ok in rows}),
            'accuracy': round(100 * c / n) if n else None, 'locked': locked}


def subjects_for_staff():
    """Subjects that have past questions students can study."""
    from models import Subject, MockJAMBQuestion as Q
    ids = [i for (i,) in usable().with_entities(Q.subject_id).distinct().all()]
    return Subject.query.filter(Subject.id.in_(ids or [-1])).all()


# ---- finished sets (practice, timed quiz, quick drill, Learn in steps) ----
ROUND_MODES = ('practice', 'quiz', 'drill', 'steps')


def _count(v, top=200):
    try:
        return max(0, min(int(v or 0), top))
    except (TypeError, ValueError):
        return 0


def record_round(student, subject_id, mode, correct, answered, asked, topic=None, step=None, question_ids=None):
    """Save the score for one finished set, or None when it doesn't make sense
    (nothing answered, an unknown kind of set). The page or app sends it once
    per set; numbers are kept within what's possible. ``question_ids``: the
    set's answered questions, so the set can be reviewed from the list."""
    from models import db, StudyRound
    if mode not in ROUND_MODES:
        return None
    asked = _count(asked)
    answered = min(_count(answered), asked) if asked else _count(answered)
    correct = min(_count(correct), answered)
    if not answered:
        return None
    try:
        subject_id = int(subject_id) if subject_id else None
    except (TypeError, ValueError):
        subject_id = None
    row = StudyRound(student_id=student.id, subject_id=subject_id, mode=mode,
                     topic=(str(topic).strip()[:200] or None) if topic else None,
                     step=(str(step).strip()[:120] or None) if step else None,
                     correct=correct, answered=answered, asked=max(asked, answered))
    from utils.timeutil import now as _tnow
    row.created_at = _tnow()        # the school's clock, as the hour on the list is counted
    ids = []
    for v in (question_ids or [])[:200]:
        try:
            v = int(v)
        except (TypeError, ValueError):
            continue
        if v > 0 and v not in ids:
            ids.append(v)
    if ids:
        row.question_ids = json.dumps(ids)
    db.session.add(row)
    return row


ROUND_LABEL = {'practice': 'Practice', 'quiz': 'Timed quiz', 'drill': 'Quick drill', 'steps': 'Learn in steps'}


ROUND_SHOWN_FOR = timedelta(hours=1)     # a finished set's score stays on the list this long


def recent_rounds(student, subject_id=None, limit=10, shown_for=ROUND_SHOWN_FOR):
    """The student's latest finished sets, newest first, ready to show. Only
    sets finished within ``shown_for`` (an hour) are listed, so the list is
    about the session in hand; the scores stay saved for reports."""
    from models import StudyRound
    from utils.timeutil import now as _tnow
    q = StudyRound.query.filter(StudyRound.student_id == student.id)
    if shown_for is not None:
        q = q.filter(StudyRound.created_at >= _tnow() - shown_for)
    if subject_id:
        q = q.filter(StudyRound.subject_id == subject_id)
    out = []
    for r in q.order_by(StudyRound.created_at.desc(), StudyRound.id.desc()).limit(limit).all():
        out.append({'id': r.id, 'subject_id': r.subject_id, 'mode': r.mode, 'label': ROUND_LABEL.get(r.mode, r.mode),
                    'topic': r.topic, 'step': r.step, 'correct': r.correct, 'answered': r.answered,
                    'asked': r.asked, 'pct': round(100 * r.correct / r.answered) if r.answered else 0,
                    'at': r.created_at.isoformat(timespec='minutes') if r.created_at else None})
    return out


ROUND_ANSWER_MODES = ('practice', 'quiz', 'drill', 'offline', 'theory')


def _round_answers(round_row):
    """[StudyAnswer] of one finished set, in the order answered: the saved
    question list's latest answers before the score was saved, or (sets saved
    before the list was kept) the answers given on the subject just before."""
    from models import StudyAnswer, StudyRound
    from utils.timeutil import now as _tnow, server_now
    # answers carry the server's clock, the score the school's: line them up
    skew = timedelta(minutes=round((server_now() - _tnow()).total_seconds() / 60))
    at = round_row.created_at + skew
    end = at + timedelta(minutes=2)
    base = StudyAnswer.query.filter(StudyAnswer.student_id == round_row.student_id, StudyAnswer.created_at <= end)
    try:
        ids = [int(i) for i in json.loads(round_row.question_ids or '[]')]
    except (TypeError, ValueError):
        ids = []
    if ids:
        rows = (base.filter(StudyAnswer.question_id.in_(ids), StudyAnswer.created_at >= at - timedelta(days=2))
                .order_by(StudyAnswer.created_at.desc(), StudyAnswer.id.desc()).all())
        last = {}
        for a in rows:
            last.setdefault(a.question_id, a)
        return [last[i] for i in ids if i in last]
    prev = (StudyRound.query.filter(StudyRound.student_id == round_row.student_id, StudyRound.id < round_row.id,
                                    StudyRound.subject_id == round_row.subject_id,
                                    StudyRound.created_at <= round_row.created_at)
            .order_by(StudyRound.id.desc()).first())
    since = max(at - timedelta(hours=3), (prev.created_at + skew) if prev and prev.created_at else datetime.min)
    q = base.filter(StudyAnswer.created_at > since, StudyAnswer.mode.in_(ROUND_ANSWER_MODES))
    if round_row.subject_id:
        q = q.filter(StudyAnswer.subject_id == round_row.subject_id)
    rows = q.order_by(StudyAnswer.created_at.desc(), StudyAnswer.id.desc()).limit(max(1, round_row.answered or 0) * 2).all()
    seen, out = set(), []
    for a in rows:
        if a.question_id in seen:
            continue
        seen.add(a.question_id)
        out.append(a)
        if len(out) >= (round_row.answered or 0):
            break
    return list(reversed(out))


def round_review(student, round_id, shown_for=ROUND_SHOWN_FOR):
    """One finished set from the recent scores, question by question: what
    the student chose, the right answer and the explanation (as the student
    saw it, new numbers included). None when it isn't theirs or has left the
    recent scores list (an hour after it was finished)."""
    from models import db, StudyRound, MockJAMBQuestion as Q, QuestionVariantAnswer, Subject
    from utils.mathtext import question_html
    from utils.timeutil import now as _tnow
    r = db.session.get(StudyRound, int(round_id or 0))
    if r is None or r.student_id != student.id or r.created_at is None:
        return None
    if shown_for is not None and r.created_at < _tnow() - shown_for:
        return None
    answers = _round_answers(r)
    qs = {q.id: q for q in Q.query.filter(Q.id.in_([a.question_id for a in answers] or [-1])).all()}
    seeds = {}
    try:
        seeds = {v.answer_id: v.seed for v in QuestionVariantAnswer.query.filter(
            QuestionVariantAnswer.answer_id.in_([a.id for a in answers] or [-1])).all()}
    except Exception:
        db.session.rollback()
    sub = db.session.get(Subject, r.subject_id) if r.subject_id else None
    rows = []
    for a in answers:
        q = qs.get(a.question_id)
        if q is None:
            continue
        theory = q.question_type == 'theory'
        novel = (q.section or '') == 'novel'
        text, opts, key = q.question_text, [(L, v) for L, v in q.options if v], (q.correct_option or '').upper()
        explain = q.explanation if (q.explanation and not (novel and q.explanation_source == 'ai')) else ''
        note = ''
        seed = seeds.get(a.id)
        if seed:
            v = _variant_view(q, seed)
            if v:
                text, opts, key, explain = v['text'], v['options'], v['correct'], v.get('explain') or ''
                note = 'New numbers, same method' if seed > 0 else 'Same point, new wording'
        o = {L: str(question_html(t)) for L, t in opts}
        mine = (a.selected or '').upper() if not theory else ''
        p = q.passage
        rows.append({'id': q.id, 'n': len(rows) + 1, 'theory': theory, 'html': str(question_html(text)),
                     'image': q.image_url or (p.image_url if p is not None else '') or '',
                     'passage': ({'title': p.title or p.kind_label, 'html': str(question_html(p.body))} if p is not None else None),
                     'ok': bool(a.is_correct), 'mine': mine, 'mine_text': o.get(mine, ''),
                     'key': '' if theory else key, 'key_text': '' if theory else o.get(key, ''),
                     'answer': str(question_html(q.answer_text)) if (theory and q.answer_text) else '',
                     'partly': theory and a.selected == 'P',
                     'explain': str(question_html(explain)) if explain else '', 'novel': novel, 'variant_note': note})
    from utils.note_jump import notes_topics
    nt = notes_topics(list(qs.values()))
    for x in rows:
        x['notes_topic'] = nt.get(x['id'], '')
        x['subject_id'] = qs[x['id']].subject_id
    right = sum(1 for x in rows if x['ok'])
    return {'id': r.id, 'label': ROUND_LABEL.get(r.mode, r.mode), 'mode': r.mode, 'topic': r.topic or '', 'step': r.step or '',
            'subject_id': r.subject_id, 'subject': sub.name if sub else '',
            'correct': r.correct, 'answered': r.answered, 'asked': r.asked,
            'pct': round(100 * r.correct / r.answered) if r.answered else 0,
            'at': r.created_at.isoformat(timespec='minutes'),
            'rows': rows, 'wrong': sum(1 for x in rows if not x['ok']), 'found': len(rows), 'found_right': right}


def _variant_view(q, seed):
    """{text, options, correct, explain} of the version (new numbers or AI
    wording) a student was shown, or None."""
    try:
        seed = int(seed)
        if seed < 0:
            from utils import ai_versions
            d = ai_versions.shown(q, seed)
            return {'text': d['text'], 'options': d['options'], 'correct': d['correct'], 'explain': d.get('explain')} if d else None
        from utils import question_variants as qv
        tpl = qv.template_for(q.id)
        v = qv.make(tpl, seed) if tpl else None
        return {'text': v['text'], 'options': v['options'], 'correct': v['correct'], 'explain': v.get('explain')} if v else None
    except Exception:
        return None
