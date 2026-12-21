"""Offline study for the student app.

A subject is downloaded once (every usable objective question with its key and
explanation, the passages, topic list and published topic lessons), together
with the Daily mixes for the next 7 days. The phone then marks answers, works
out accuracy, weak topics and the streak by itself, and sends what was done at
the next sync. At that sync the server says which downloaded questions are no
longer usable (reported, waiting for a picture, deleted) so the phone drops them.

Times: the phone sends ``sent_at`` (its clock, ms) and each item's ``at`` (same
clock). The server corrects for a wrong phone clock (``at + server_now -
sent_at``) and never records a time in the future.
"""
from datetime import timedelta

from flask import g, jsonify, request

from routes.api_v1 import api_v1_bp, api_error, body, student_required
from routes.api_v1.staff_offline import _from_ms, _ms, _now
from routes.api_v1.study import _abs_items, _bank_question, plain

PAGE = 300               # questions per download page
AHEAD_DAYS = 7
KEEP_DAYS = 60           # answers older than this are recorded as "now" (as /study/sync)


def _objective(q):
    from models import MockJAMBQuestion as Q
    return q.filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))


def _serialize(qs):
    from utils import study
    items = _abs_items(study.serialize(qs, g.api_student))
    for it in items:            # the phone keeps only what it needs
        for k in ('bookmarked', 'theory', 'answer'):
            it.pop(k, None)
    return plain(items)


@api_v1_bp.route('/study/offline/pack/<int:subject_id>')
@student_required
def study_offline_pack(subject_id):
    """One page of a subject's questions. Page 0 also carries the topics and
    the published topic lessons."""
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import study, topic_notes as tn
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Subject not found.', 404, 'none')
    offset = max(0, request.args.get('offset', type=int) or 0)
    base = _objective(study.usable(subject_id))
    total = base.count()
    if not total:
        return api_error('No questions in this subject yet.', 404, 'empty')
    qs = base.order_by(Q.id).offset(offset).limit(PAGE).all()
    out = {'subject': subject.name, 'subject_id': subject.id, 'total': total, 'offset': offset,
           'next': offset + PAGE if offset + PAGE < total else None,
           'items': _serialize(qs), 'server_time': _ms(_now())}
    if offset == 0:
        topics = tn.topic_counts(subject_id)
        notes = tn.notes_by_topic(subject_id)
        out['topics'] = [t for t, _n in topics]
        out['lessons'] = {t: str(tn.render(n.body)) for t, n in notes.items()
                          if n.status == 'published' and n.body}
        out['years'] = sorted({y for (y,) in base.with_entities(Q.exam_year).distinct().all() if y}, reverse=True)
    return jsonify(out)


@api_v1_bp.route('/study/offline/ahead')
@student_required
def study_offline_ahead():
    """The Daily mixes for today and the next days, made now so the phone has
    them with no data. Each is the day's real mix: opened online later, it is
    the same set."""
    from utils import study
    st = g.api_student
    today = _now().date()
    days = max(1, min(request.args.get('days', type=int) or AHEAD_DAYS, AHEAD_DAYS))
    out, want = [], []
    for k in range(days):
        day = today + timedelta(days=k)
        row = study.daily(st, today=day)
        if row is None:
            continue
        qs = study.daily_questions(row)
        ids = [q.id for q in qs]
        want += [q for q in qs if q.id not in {w.id for w in want}]
        out.append({'day': day.isoformat(), 'ids': ids, 'done': bool(row.completed_at),
                    'correct': row.correct})
    return jsonify(days=out, items=_serialize(want), streak=study.daily_streak(st),
                   server_time=_ms(_now()))


def _when(at, skew, now):
    try:
        t = _from_ms(int(at) + skew)
    except (TypeError, ValueError, OverflowError):
        return now
    if t > now or t < now - timedelta(days=KEEP_DAYS):
        return now if t > now else None
    return t


@api_v1_bp.route('/study/offline/sync', methods=['POST'])
@student_required
def study_offline_sync():
    """Answers, question reports and finished Daily mixes from the phone, and
    which downloaded questions to drop.

    Body: ``{sent_at, answers:[{qid, selected, at, mode?}], reports:[{qid,
    reason, note}], daily:[{day, correct, at}], have:{subject_id:[qid…]}}``.
    Sending again after a dropped connection does no harm: an answer already
    saved at the same second is not saved twice."""
    from datetime import date
    from models import db, StudyAnswer, StudyDaily, QuestionReport, MockJAMBQuestion as Q
    from utils import study, study_work, study_remind
    st = g.api_student
    d = body()
    now = _now().replace(microsecond=0)
    try:
        skew = _ms(now) - int(d.get('sent_at'))
    except (TypeError, ValueError):
        skew = 0
    saved = dup = 0
    for row in (d.get('answers') or [])[:1000]:
        if not isinstance(row, dict):
            continue
        q = _bank_question(row.get('qid'))
        if q is None or q.question_type == 'theory':
            continue
        at = _when(row.get('at'), skew, now)
        if at is None:
            continue
        at = at.replace(microsecond=0)
        if StudyAnswer.query.filter_by(student_id=st.id, question_id=q.id, created_at=at).first():
            dup += 1
            continue
        mode = row.get('mode') if row.get('mode') in ('daily', 'quiz', 'drill', 'practice') else 'offline'
        study.record(st, q, selected=row.get('selected'), mode=mode)
        db.session.flush()
        last = (StudyAnswer.query.filter_by(student_id=st.id, question_id=q.id)
                .order_by(StudyAnswer.id.desc()).first())
        if last is not None:
            last.created_at = at
        saved += 1
    reports = 0
    for row in (d.get('reports') or [])[:200]:
        if not isinstance(row, dict):
            continue
        q = _bank_question(row.get('qid'))
        reason = (row.get('reason') or '').strip()
        if q is None or reason not in dict(QuestionReport.REASONS):
            continue
        study_work.report(st, q, reason, str(row.get('note') or '')[:500])
        reports += 1
    days_done = 0
    for row in (d.get('daily') or [])[:30]:
        if not isinstance(row, dict):
            continue
        try:
            day = date.fromisoformat(str(row.get('day') or '')[:10])
        except ValueError:
            continue
        r = StudyDaily.query.filter_by(student_id=st.id, day=day).first()
        if r is None or day > now.date():
            continue
        try:
            r.correct = max(0, min(int(row.get('correct') or 0), r.total or 0))
        except (TypeError, ValueError):
            pass
        if r.completed_at is None:
            r.completed_at = _when(row.get('at'), skew, now) or now
        days_done += 1
    db.session.commit()

    removed = {}
    have = d.get('have') or {}
    if isinstance(have, dict):
        for sid, ids in list(have.items())[:30]:
            try:
                sid = int(sid)
                ids = [int(i) for i in (ids or [])][:20000]
            except (TypeError, ValueError):
                continue
            if not ids:
                continue
            ok = set()
            for k in range(0, len(ids), 900):
                part = ids[k:k + 900]
                ok |= {i for (i,) in _objective(study.usable(sid)).filter(Q.id.in_(part))
                       .with_entities(Q.id).all()}
            gone = [i for i in ids if i not in ok]
            if gone:
                removed[str(sid)] = gone
    done_days = sorted(d.isoformat() for (d,) in StudyDaily.query.with_entities(StudyDaily.day).filter(
        StudyDaily.student_id == st.id, StudyDaily.completed_at.isnot(None),
        StudyDaily.day >= now.date() - timedelta(days=400)).all())
    return jsonify(ok=True, saved=saved, already=dup, reports=reports, daily=days_done, removed=removed,
                   streak=study.daily_streak(st), done_days=done_days, usual=study_remind.usual_time(st),
                   overview=plain(study.overview(st)), server_time=_ms(_now()))


@api_v1_bp.route('/study/rhythm')
@student_required
def study_rhythm():
    """When this student usually studies, and whether today's mix is done —
    the phone sets its own reminder from this."""
    from utils import study, study_remind
    st = g.api_student
    row = study.daily(st, create=False)
    prefs = study_remind.prefs_for(st)
    return jsonify(usual=study_remind.usual_time(st), done=bool(row and row.completed_at),
                   studied_today=study_remind.studied_today(st),
                   chosen=(prefs.remind_at if prefs is not None and prefs.remind else None),
                   streak=study.daily_streak(st))
