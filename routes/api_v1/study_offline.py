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
from routes.api_v1.study import jamb_only  # noqa: E402
from routes.api_v1.staff_offline import _from_ms, _ms, _now
from routes.api_v1.study import _abs_items, _bank_question, plain

PAGE = 300               # questions per download page
AHEAD_DAYS = 7
KEEP_DAYS = 60           # answers older than this are recorded as "now" (as /study/sync)


def _objective(q):
    from models import MockJAMBQuestion as Q
    return q.filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))


_FP_COLS = ('passage_id', 'exam_year', 'topic', 'question_text', 'image_url', 'option_a', 'option_b', 'option_c',
            'option_d', 'option_e', 'correct_option', 'explanation', 'repeat_count', 'question_type')


def _fingerprints(qs):
    """{id: short hash of what the student sees}. Questions have no "edited
    at" time, so the phone compares these to find new and changed questions."""
    import hashlib
    from models import MockJAMBPassage as P
    pids = {q.passage_id for q in qs if q.passage_id}
    passages = {p.id: (p.title or '', p.body or '') for p in P.query.filter(P.id.in_(pids)).all()} if pids else {}
    out = {}
    for q in qs:
        parts = [str(getattr(q, c) or '') for c in _FP_COLS]
        parts.extend(passages.get(q.passage_id, ('', '')))
        out[q.id] = hashlib.sha1('\x1f'.join(parts).encode('utf-8', 'replace')).hexdigest()[:12]
    return out


def _serialize(qs):
    from utils import study
    items = _abs_items(study.serialize(qs, g.api_student))
    fp = _fingerprints(qs)
    for it in items:            # the phone keeps only what it needs
        for k in ('bookmarked', 'theory', 'answer'):
            it.pop(k, None)
        it['v'] = fp.get(it.get('id'), '')
    return plain(items)


def _subject_meta(subject_id, base):
    from models import MockJAMBQuestion as Q
    from utils import topic_notes as tn
    topics = tn.topic_counts(subject_id)
    notes = tn.notes_by_topic(subject_id)
    from utils import fact_sheets
    lessons = {t: str(tn.render_checked(n.body, n.subject_id, t)) for t, n in notes.items() if n.status == 'published' and n.body}
    try:                                                   # their own "Explain this" answers ride along too
        from flask import g
        from utils import note_saved as ns
        st = getattr(g, 'api_student', None)
        if st is not None:
            for t in list(lessons):
                saved = ns.for_topic(st, subject_id, t)
                if saved:
                    lessons[t] = str(ns.add(lessons[t], saved))
    except Exception:
        pass
    sheet = fact_sheets.sheet_html(subject_id)
    if sheet:
        lessons[fact_sheets.OFFLINE_KEY] = sheet          # the formula sheet rides along with the lessons
    return {'topics': [t for t, _n in topics],
            'lessons': lessons,
            'years': sorted({y for (y,) in base.with_entities(Q.exam_year).distinct().all() if y}, reverse=True)}


@api_v1_bp.route('/study/offline/pack/<int:subject_id>')
@student_required
def study_offline_pack(subject_id):
    """One page of a subject's questions. Page 0 also carries the topics and
    the published topic lessons."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import study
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
        out.update(_subject_meta(subject_id, base))
    return jsonify(out)


_PIC_REF = __import__('re').compile(r"/static/uploads/([^\"'?#\s]+\.(?:png|jpe?g|gif|webp))", __import__('re').I)


def _pack_size(subject_id):
    """(questions, pictures, text bytes, picture bytes) of a subject saved for
    offline, pictures counted as their phone-sized copies (a copy not made yet
    is estimated from the original). Kept for 10 minutes."""
    import json
    import os
    import time
    from flask import current_app
    from models import db, MockJAMBQuestion as Q, MockJAMBPassage as Passage
    from utils import study, phone_pics
    key = (subject_id, current_app.config.get('SQLALCHEMY_DATABASE_URI'))
    hit = _size_cache.get(key)
    if hit and time.time() - hit[0] < 600:
        return hit[1]
    base = _objective(study.usable(subject_id))
    total = base.count()
    sample = base.order_by(Q.id).limit(60).all()
    per = len(json.dumps(_serialize(sample))) / max(1, len(sample)) if sample else 0
    refs = set()
    cols = (Q.image_url, Q.question_text, Q.explanation, Q.option_a, Q.option_b, Q.option_c, Q.option_d)
    for row in base.with_entities(*cols).all():
        for v in row:
            if v and 'static/uploads/' in v:
                refs.update(m.group(1) for m in _PIC_REF.finditer(v))
    try:
        for (pid,) in base.with_entities(Q.passage_id).filter(Q.passage_id.isnot(None)).distinct().all():
            ps = db.session.get(Passage, pid)
            for v in (getattr(ps, 'image_url', None), getattr(ps, 'body', None)):
                if v and 'static/uploads/' in v:
                    refs.update(m.group(1) for m in _PIC_REF.finditer(v))
    except Exception:
        pass
    pic_bytes = 0
    for rel in refs:
        src = phone_pics.source_path(current_app, rel)
        if not src:
            continue
        try:
            got = phone_pics.phone_copy(current_app, rel) if len(refs) <= 150 else None
            pic_bytes += os.path.getsize(got[0]) if got else min(os.path.getsize(src), 90_000)
        except Exception:
            pic_bytes += min(os.path.getsize(src), 90_000)
    out = (total, len(refs), int(per * total * 1.15), int(pic_bytes * 1.37))     # stored base64 on the phone
    _size_cache[key] = (time.time(), out)
    return out


_size_cache = {}


@api_v1_bp.route('/study/offline/size/<int:subject_id>')
@student_required
def study_offline_size(subject_id):
    """How much a subject takes to save for offline, with and without pictures,
    so the phone can say so before downloading."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    if db.session.get(Subject, subject_id) is None:
        return api_error('Subject not found.', 404, 'none')
    n, pics, text_b, pic_b = _pack_size(subject_id)
    mb = lambda b: round(b / 1048576, 2)
    return jsonify(questions=n, pictures=pics, text_mb=mb(text_b), pictures_mb=mb(pic_b),
                   total_mb=mb(text_b + pic_b))


@api_v1_bp.route('/study/offline/versions/<int:subject_id>')
@student_required
def study_offline_versions(subject_id):
    """Every usable question of a saved subject with its fingerprint, so the
    phone can fetch only what is new or changed (and drop what is gone)."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import study
    if db.session.get(Subject, subject_id) is None:
        return api_error('Subject not found.', 404, 'none')
    qs = _objective(study.usable(subject_id)).order_by(Q.id).all()
    fp = _fingerprints(qs)
    return jsonify(subject_id=subject_id, versions=[[q.id, fp[q.id]] for q in qs], server_time=_ms(_now()))


@api_v1_bp.route('/study/offline/items/<int:subject_id>', methods=['POST'])
@student_required
def study_offline_items(subject_id):
    """Chosen questions of a subject (new or changed ones), with the topics,
    lessons and years again."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject, MockJAMBQuestion as Q
    from utils import study
    if db.session.get(Subject, subject_id) is None:
        return api_error('Subject not found.', 404, 'none')
    ids = [int(i) for i in (body().get('ids') or []) if str(i).isdigit()][:PAGE]
    base = _objective(study.usable(subject_id))
    qs = base.filter(Q.id.in_(ids or [-1])).order_by(Q.id).all()
    out = {'subject_id': subject_id, 'items': _serialize(qs), 'server_time': _ms(_now())}
    out.update(_subject_meta(subject_id, base))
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
        # the phone's clock is re-read on every send, so a resend can land a
        # second either side: the same answer within 2 seconds is the same answer
        if StudyAnswer.query.filter(StudyAnswer.student_id == st.id, StudyAnswer.question_id == q.id,
                                    StudyAnswer.created_at.between(at - timedelta(seconds=2), at + timedelta(seconds=2))).first():
            dup += 1
            continue
        mode = row.get('mode') if row.get('mode') in ('daily', 'quiz', 'drill', 'practice') else 'offline'
        study.record(st, q, selected=row.get('selected'), mode=mode, variant=row.get('variant'))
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
        study_work.report(st, q, reason, str(row.get('note') or '')[:500], row.get('variant'))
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
    from utils import study, study_remind, study_nudge
    st = g.api_student
    row = study.daily(st, create=False)
    prefs = study_remind.prefs_for(st)
    return jsonify(usual=study_remind.usual_time(st), done=bool(row and row.completed_at),
                   studied_today=study_remind.studied_today(st),
                   chosen=(prefs.remind_at if prefs is not None and prefs.remind and prefs.remind_at != 'auto' else None),
                   streak=study.daily_streak(st), reminders=study_nudge.enabled(st),
                   plan=study_nudge.daily_plan(st))


@api_v1_bp.route('/study/reminders', methods=['POST'])
@student_required
def study_reminders_switch():
    """The app's study reminders and nudges on or off ({on})."""
    from utils import study_nudge
    return jsonify(ok=True, on=study_nudge.set_enabled(g.api_student, bool(body().get('on'))))
