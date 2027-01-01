"""The rest of the study area for the app: practice papers, the JAMB novel,
topic notes, the weekly plan, the class leaderboard, study work a teacher set,
the English sprint, repeated questions, "fix your mock", offline packs and
the per-question tools (own note, "why?", report a problem).

Everything reuses the website's helpers (utils.study, study_paper,
study_work, study_coach, novels, topic_notes, question_repeats), so the app
and the website always agree.
"""
import re
from datetime import datetime, timedelta

from flask import g, jsonify, request, send_file

from routes.api_v1 import api_v1_bp, api_error, body, student_required
from routes.api_v1.study import jamb_only  # noqa: E402
from routes.api_v1.study import _abs_items, _bank_question, plain


def _abs(url):
    if url and str(url).startswith('/'):
        return request.host_url.rstrip('/') + url
    return url or ''


def _items_for(qs, shuffle_options=True, variants=True, **extra):
    from utils import study
    from routes.api_v1.study import variants_ok
    out = {'items': plain(_abs_items(study.serialize(qs, g.api_student, shuffle_options=shuffle_options,
                                                     variants=variants and variants_ok())))}
    out.update(extra)
    return jsonify(out)


def _by_ids(ids):
    from models import MockJAMBQuestion
    got = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids or [-1])).all()}
    return [got[i] for i in ids if i in got]


# ---- the study home's extras -------------------------------------------------
def home_extras(st):
    """What the website's study home shows besides the basics."""
    from models import db, QuestionReport
    from utils import study, study_paper as sp, study_work
    out = {'report_reasons': [list(r) for r in QuestionReport.REASONS], 'ai_explain': study_work.ai_on()}
    try:
        f = sp.mock_fix(st)
        out['fix'] = {'name': f['name'], 'total': f['total'], 'left': len(f['left'])} if f else None
    except Exception:
        db.session.rollback()
        out['fix'] = None
    cur = sp.in_progress(st)
    out['paper_open'] = cur.id if cur is not None else None
    out['past_papers'] = [_paper_row(p) for p in sp.history(st, 3)]
    out['sprint'] = study.english_subject() is not None
    out['novel'] = study.novel_for_students()
    out['work'] = [_work_row(w) for w in study_work.work_for(st)]
    out['fixed'] = study_work.fixed_for(st)
    out['leaderboard'] = None
    if study_work.leaderboard_on():
        b = study_work.leaderboard(st)
        if b:
            out['leaderboard'] = {'me': b['me'], 'size': b['size']}
    out['challenges'] = None
    try:
        from utils import study_challenge as sc
        if sc.enabled():
            out['challenges'] = {'waiting': len(sc.waiting_for(st))}
    except Exception:
        pass
    out['friends'] = None
    try:
        from utils import study_buddy as sb
        if sb.enabled():
            sb.ensure_table()
            out['friends'] = {'waiting': sb.waiting(st)}
    except Exception:
        from models import db
        db.session.rollback()
    return out


def _paper_row(p):
    from utils import study_paper as sp
    per = sp.scores_of(p)
    lk = sp.look(p)
    return {'id': p.id, 'total': p.total_score, 'out_of': 100 * len(per),
            'subjects': [x['name'] for x in per], 'quick': sp.is_quick(p), 'kind': sp.kind_of(p), 'minutes': p.duration_minutes,
            'look': {k: lk[k] for k in ('kind', 'name', 'tag', 'color', 'ion')},
            'scores': [{'name': x['name'], 'score': x['score']} for x in per],
            'submitted_at': p.submitted_at.isoformat() if p.submitted_at else None}


def _work_row(w):
    a, r = w['a'], w['result']
    return {'id': a.id, 'title': a.title, 'subject': a.subject.name if a.subject else '',
            'total': a.total, 'note': a.note or '', 'due': a.due_date.isoformat() if a.due_date else None,
            'done': w['done'], 'overdue': w['overdue'], 'days_left': w['days_left'],
            'best': r.correct if r else None}


# ---- per-question tools ------------------------------------------------------
@api_v1_bp.route('/study/note', methods=['POST'])
@student_required
def study_note():
    from models import db
    from utils import study
    d = body()
    q = _bank_question(d.get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    text = study.save_note(g.api_student, q.id, d.get('text'))
    db.session.commit()
    return jsonify(ok=True, note=text or '')


@api_v1_bp.route('/study/reports')
@student_required
def study_my_reports():
    """The questions I reported: fixed and checked ones in full, open ones as
    "being checked". Opening the list counts as seeing the "fixed" note."""
    from utils import study_work
    items = study_work.my_reports(g.api_student)
    _abs_items([x['q'] for x in items if x['q'] and 'options' in x['q']])
    out = plain(items)
    study_work.mark_fixed_seen(g.api_student)
    return jsonify(items=out, fixed=sum(1 for x in items if x['status'] == 'fixed'))


@api_v1_bp.route('/study/reports/practice')
@student_required
def study_reports_practice():
    """Answer the fixed questions I reported, as a practice set."""
    from utils import study_work
    ids = [x['question_id'] for x in study_work.my_reports(g.api_student) if x['status'] == 'fixed']
    one = request.args.get('qid', type=int)
    if one:                             # just the one question a notification was about
        ids = [i for i in ids if i == one]
    qs = [q for q in _by_ids(ids[:40]) if q.question_type != 'theory']
    if not qs:
        return api_error('None of the questions you reported has been fixed yet.', 404, 'empty')
    return _items_for(qs, title='Questions you reported')


@api_v1_bp.route('/study/reports/seen', methods=['POST'])
@student_required
def study_reports_seen():
    from utils import study_work
    return jsonify(ok=True, cleared=study_work.mark_fixed_seen(g.api_student))


@api_v1_bp.route('/study/report', methods=['POST'])
@student_required
def study_report():
    from models import db, QuestionReport
    from utils import study_work
    d = body()
    q = _bank_question(d.get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    reason = (d.get('reason') or '').strip()
    if reason not in dict(QuestionReport.REASONS):
        return api_error('Choose what is wrong with the question.', 400, 'reason')
    study_work.report(g.api_student, q, reason, str(d.get('note') or '')[:500], d.get('variant'))
    db.session.commit()
    return jsonify(ok=True)


@api_v1_bp.route('/study/format-fix', methods=['POST'])
@student_required
def study_format_fix():
    """"Fix the formatting": {action: propose|accept|reject, qid, fix_id, note}."""
    from utils import question_format as qf
    d = body()
    action = d.get('action') or 'propose'
    if action not in ('propose', 'accept', 'reject'):
        return api_error('Unknown action.', 400, 'action')
    q = _bank_question(d.get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    return jsonify(ok=True, **qf.respond(g.api_student, q, action, d.get('fix_id'), str(d.get('note') or '')[:400],
                                    reason=str(d.get('reason') or 'broken_text')))


@api_v1_bp.route('/study/picture-fix', methods=['POST'])
@student_required
def study_picture_fix():
    """"Fix the picture": {action: propose|accept|reject, qid, fix_id, choice, note}."""
    from utils import picture_fix as pf
    d = body()
    action = d.get('action') or 'propose'
    if action not in ('propose', 'accept', 'reject'):
        return api_error('Unknown action.', 400, 'action')
    q = _bank_question(d.get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    return jsonify(ok=True, **pf.respond(g.api_student, q, action, d.get('fix_id'), d.get('choice'),
                                         str(d.get('note') or '')[:400]))


_EXPLAIN_ERRORS = {
    'theory': 'There is no single answer to explain for a theory question.',
    'novel': 'No explanation for novel questions — read the chapter again.',
    'off': 'Explanations are not turned on by your school.',
    'limit': 'You have asked for many explanations today. Try again tomorrow.',
    'needs_text': 'This question needs its picture to explain it.',
    'disputed': 'This answer is being checked by your teachers. Thanks for your patience.',
    'failed': 'Could not get an explanation right now. Try again later.',
}


@api_v1_bp.route('/study/explain', methods=['POST'])
@student_required
def study_explain():
    from utils import study_work
    q = _bank_question(body().get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    r = study_work.explain(q, g.api_student)
    if r.get('error'):
        return api_error(_EXPLAIN_ERRORS.get(r['error'], _EXPLAIN_ERRORS['failed']), 409, r['error'])
    return jsonify(ok=True, html=r['html'], ai=bool(r.get('ai')))


# ---- leaderboard -------------------------------------------------------------
@api_v1_bp.route('/study/leaderboard')
@student_required
def study_leaderboard():
    from utils import study_work
    if not study_work.leaderboard_on():
        return api_error('Your school has not turned on the class leaderboard.', 404, 'off')
    b = study_work.leaderboard(g.api_student, top=30)
    if b is None:
        return api_error('You are not in a class yet.', 404, 'no_class')
    return jsonify(plain(b))


# ---- study work a teacher set -----------------------------------------------
def _own_work(work_id):
    from models import db, StudyAssignment
    from utils import study_work
    a = db.session.get(StudyAssignment, work_id)
    if a is None or not study_work.student_can_do(g.api_student, a):
        return None
    return a


@api_v1_bp.route('/study/work')
@student_required
def study_work_list():
    from utils import study_work
    return jsonify(work=[_work_row(w) for w in study_work.work_for(g.api_student)])


@api_v1_bp.route('/study/work/<int:work_id>')
@student_required
def study_work_questions(work_id):
    from utils import study_work
    a = _own_work(work_id)
    if a is None:
        return api_error('That study work is for another class.', 404, 'none')
    qs = study_work.work_questions(a)
    if not qs:
        return api_error('That study work has no questions left in the bank — tell your teacher.', 404, 'empty')
    return _items_for(qs, title=a.title, note=a.note or '')


@api_v1_bp.route('/study/work/<int:work_id>/done', methods=['POST'])
@student_required
def study_work_done(work_id):
    from utils import study_work
    a = _own_work(work_id)
    if a is None:
        return api_error('That study work is for another class.', 403, 'none')
    try:
        correct = int(body().get('correct') or 0)
    except (TypeError, ValueError):
        correct = 0
    r = study_work.finish_work(g.api_student, a, correct)
    return jsonify(ok=True, best=r.correct, total=r.total)


# ---- fix your mock / sure-but-wrong -------------------------------------------
@api_v1_bp.route('/study/fix')
@student_required
def study_fix():
    from utils import study_paper as sp
    f = sp.mock_fix(g.api_student)
    qs = _by_ids((f['left'] if f else [])[:40])
    if not qs:
        return api_error('Nothing left to fix from your last mock.', 404, 'empty')
    return _items_for(qs, title='Fix your mock: ' + f['name'])


@api_v1_bp.route('/study/surewrong')
@student_required
def study_surewrong():
    from utils import study_coach
    ids = study_coach.confidence(g.api_student)['misconception_ids'][-40:]
    qs = _by_ids(ids)
    if not qs:
        return api_error('Nothing to fix — no "sure but wrong" answers right now.', 404, 'empty')
    return _items_for(qs, title='Sure, but wrong')


# ---- English sprint ----------------------------------------------------------
@api_v1_bp.route('/study/sprint')
@student_required
def study_sprint():
    from utils import study
    eng = study.english_subject()
    if eng is None:
        return api_error('No English questions to practise yet.', 404, 'empty')
    a = request.args
    if 'section' not in a:
        from utils import english_revision as er
        return jsonify(sections=study.sprint_sections(eng.id), sizes=list(study.NOVEL_SIZES),
                       size=study.SPRINT_SIZE, sound=er.public(er.weakest_sound(g.api_student, eng.id)))
    section = a.get('section') or None
    n = max(5, min(a.get('n', type=int) or study.SPRINT_SIZE, 60))
    qs = study.sprint_set(g.api_student, eng.id, section=section, n=n)
    if not qs:
        return api_error('No questions in that part yet — try another.', 404, 'empty')
    return _items_for(qs, title='English sprint · ' + study.sprint_label(section))


# ---- the JAMB novel ------------------------------------------------------------
def _novel():
    from utils import novels, study
    title = study.novel_for_students()
    return (title, novels.get(title)) if title else (None, None)


@api_v1_bp.route('/study/novel')
@student_required
def study_novel():
    from models import JambNovelChapter
    from utils import novels, study
    title, row = _novel()
    if not title:
        return api_error('No novel to study yet.', 404, 'none')
    eng = study.english_subject()
    prog = (study.novel_progress(g.api_student, eng.id, title) if eng is not None
            else {'questions': 0, 'tried': 0, 'accuracy': None})
    counts = study.novel_chapter_counts(eng.id, title) if eng is not None else {}
    chapters = []
    from utils import novel_reading
    wpm = novel_reading.student_pace(g.api_student.id, row) if row is not None else novel_reading.DEFAULT_WPM
    if row is not None:
        for c in row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all():
            chapters.append({'number': c.number, 'title': c.title or '', 'minutes': novels.read_minutes(c.words, wpm), 'words': c.words or 0,
                             'questions': counts.get(c.number, 0), 'has_summary': bool((c.summary or '').strip())})
    has_pdf = bool(row is not None and row.pdf_downloadable is not False and novels.pdf_path(row))
    sizes = study.novel_sizes(prog['questions'])
    from utils import novel_plan
    nplan = novel_plan.plan(g.api_student)
    return jsonify(title=title, short=title.split(' — ')[0], progress=prog, sizes=sizes,
                   default=(study.NOVEL_SIZE if study.NOVEL_SIZE in sizes else (sizes[-1] if sizes else 0)),
                   chapters=chapters, wpm=wpm, pdf=has_pdf, plan=nplan, plan_line=novel_plan.line(nplan))


@api_v1_bp.route('/study/novel/questions')
@student_required
def study_novel_questions():
    from utils import study
    title, _row = _novel()
    eng = study.english_subject()
    if not title or eng is None:
        return api_error('No novel to study yet.', 404, 'none')
    ch = request.args.get('ch', type=int)
    n = request.args.get('n', type=int) or study.NOVEL_SIZE
    qs = study.novel_set(g.api_student, eng.id, title, n=max(1 if ch else 5, min(n, 60)), chapter=ch)
    if not qs:
        return api_error(('No questions on chapter %d yet.' % ch) if ch else
                         ('No questions on %s yet.' % title.split(' — ')[0]), 404, 'empty')
    # Options in a new order each time, for app versions that label them by
    # position (they ask with shuffle=1); older ones show each option's letter.
    return _items_for(qs, shuffle_options=request.args.get('shuffle') == '1',
                      title='Novel · ' + (('Chapter %d' % ch) if ch else title.split(' — ')[0]))


@api_v1_bp.route('/study/novel/chapters/<int:number>')
@student_required
def study_novel_chapter(number):
    from models import JambNovelChapter
    from utils import novel_marks, novels, study
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    chs = row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
    ch = next((c for c in chs if c.number == number), None)
    if ch is None:
        return api_error('Chapter not found.', 404, 'none')
    i = chs.index(ch)
    eng = study.english_subject()
    summary = (ch.summary or '').strip()
    from utils import novel_reading
    wpm = novel_reading.student_pace(g.api_student.id, row)
    return jsonify(title=title, number=ch.number, chapter_title=ch.title or '', wpm=wpm, words=ch.words or 0,
                   html=str(novels.chapter_html(ch.body)), minutes=novels.read_minutes(ch.words, wpm),
                   summary_html=str(novels.summary_html(summary)) if summary else '',
                   summary_minutes=novels.read_minutes(novels.word_count(summary), wpm) if summary else 0,
                   prev=chs[i - 1].number if i else None, next=chs[i + 1].number if i + 1 < len(chs) else None,
                   questions=len(study.novel_ids(eng.id, title, ch.number)) if eng is not None else 0,
                   marks=novel_marks.marks_for(g.api_student.id, row.id, ch.number))


@api_v1_bp.route('/study/novel/marks', methods=['GET', 'POST'])
@student_required
def study_novel_marks():
    """The student's highlights and notes on the novel (all chapters), or
    POST one to add or change it."""
    from utils import novel_marks
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    st = g.api_student
    if request.method == 'POST':
        m, err = novel_marks.save(st.id, row.id, request.get_json(silent=True) or {})
        return jsonify(ok=True, mark=m) if m else api_error(err, 400, 'invalid')
    return jsonify(marks=novel_marks.marks_for(st.id, row.id), colors=novel_marks.COLORS)


@api_v1_bp.route('/study/novel/reading', methods=['GET', 'POST'])
@student_required
def study_novel_reading():
    """Where the student is in the novel (shared with the website). POST what
    this phone has ({chapters: {n: {para, pct, at, done}}, last: {...}}); the
    newer entry wins. Both return the result."""
    from utils import novel_reading
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    st = g.api_student
    if request.method == 'POST':
        return jsonify(reading=novel_reading.merge(st.id, row.id, request.get_json(silent=True) or {}), book=title)
    return jsonify(reading=novel_reading.get(st.id, row.id), book=title)


@api_v1_bp.route('/study/novel/define', methods=['POST'])
@student_required
def study_novel_define():
    """The meaning of a word as used in its sentence (looked up once, then
    shared); says whether it is already in the student's words."""
    from utils import novel_reading
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    d = request.get_json(silent=True) or {}
    res, err = novel_reading.define(g.api_student.id, row.id, title, d.get('word'), d.get('sentence'))
    if err:
        return api_error(err, 400, 'invalid')
    w = novel_reading.clean_word(d.get('word')).lower()
    saved = any(x['word'].lower() == w for x in novel_reading.get(g.api_student.id, row.id)['words'])
    return jsonify(word=novel_reading.clean_word(d.get('word')), meaning=res['meaning'], source=res['source'],
                   note=res['note'], pending=res['source'] == 'pending', saved=saved)


@api_v1_bp.route('/study/novel/characters')
@student_required
def study_novel_characters():
    from models import JambNovelChapter
    from utils import novel_reading
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    chs = row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
    return jsonify(characters=novel_reading.characters(chs), book=title)


@api_v1_bp.route('/study/novel/marks/<int:mid>/delete', methods=['POST'])
@student_required
def study_novel_mark_delete(mid):
    from utils import novel_marks
    title, row = _novel()
    if row is None:
        return api_error('No novel to read yet.', 404, 'none')
    return jsonify(ok=bool(novel_marks.remove(g.api_student.id, row.id, mid)))


@api_v1_bp.route('/study/novel/pdf')
@student_required
def study_novel_pdf():
    from utils import novels
    title, row = _novel()
    p = novels.pdf_path(row) if row is not None and row.pdf_downloadable is not False else None
    if not p:
        return api_error('No PDF for this novel.', 404, 'none')
    name = re.sub(r'[^A-Za-z0-9 _-]+', '', title.split(' — ')[0]).strip() or 'novel'
    resp = send_file(p, mimetype='application/pdf', as_attachment=True, download_name=name + '.pdf', max_age=0)
    resp.headers['Cache-Control'] = 'private, no-store'
    return resp


# ---- topic notes and repeated questions ---------------------------------------
@api_v1_bp.route('/study/subjects/<int:subject_id>/notes')
@student_required
def study_topic_notes(subject_id):
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import topic_notes as tn
    subject = db.session.get(Subject, subject_id)
    topic = (request.args.get('topic') or '').strip()
    # ?q=<question>: a question they got wrong; open its topic at the line that answers it
    from utils import note_jump as nj
    jq = None
    qid = request.args.get('q', type=int)
    if qid:
        from models import MockJAMBQuestion
        jq = db.session.get(MockJAMBQuestion, qid)
        if jq is None or jq.mock_exam_id is not None or jq.subject_id != subject_id:
            jq = None
        elif not topic:
            topic = nj.topic_of(jq)
    if subject is None or not topic:
        return api_error('Choose a topic.', 404, 'none')
    note = tn.note_for(subject_id, topic, published_only=True)
    items = tn.facts(subject_id, topic)
    if note is not None:
        try:
            from utils import study_coach as sc
            sc.mark_note_read(g.api_student, subject_id, topic)   # "read the note" ticked on the plan
        except Exception:
            db.session.rollback()
    for it in items:
        it['image'] = _abs(it.get('image'))
    steps = None
    if note is not None:
        from utils import topic_steps as ts
        pr = ts.progress(g.api_student, subject_id, topic, note=note)
        if pr:
            steps = {'done': pr['done'], 'total': pr['total'], 'mastered': pr['mastered']}
    from utils import ready_notes as rn
    fast = rn.shortcuts_for(subject, topic)                   # their own "Shortcuts" tab in the app
    from utils import note_places as np_
    from utils import study_work
    lesson, jump = (tn.render_checked(note.body, subject_id, topic) if note else ''), False
    if lesson and jq is not None:
        lesson, jump = nj.mark(lesson, jq)
    if lesson:                                       # their own "Explain this" answers, under their lines
        from utils import note_saved as ns
        lesson = ns.add(lesson, ns.for_topic(g.api_student, subject_id, topic))
    return jsonify(subject=subject.name, topic=topic, lesson=str(lesson), jump=jump,
                   place=None if jump else np_.get(g.api_student, subject_id, topic),
                   size=np_.size_of(g.api_student),
                   shortcuts=str(tn.render(fast)) if fast else '',
                   facts=plain(items), total=len(tn.topic_questions(subject_id, topic)), steps=steps,
                   ai_explain=bool(note is not None and study_work.ai_on()))


@api_v1_bp.route('/study/subjects/<int:subject_id>/notes/explain', methods=['POST'])
@student_required
def study_note_explain(subject_id):
    """'Explain this': the AI explains a highlighted line of the topic's notes."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import note_explain as ne
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Not found.', 404, 'none')
    d = body()
    r = ne.explain(g.api_student, subject, str(d.get('topic') or ''), str(d.get('text') or ''), str(d.get('context') or ''))
    if r['status'] == 'ok':                      # kept in their notes, under this line
        from utils import note_saved as ns
        r['saved'] = ns.save(g.api_student, r.pop('id', None), subject_id, ne._norm(str(d.get('topic') or ''))[:200])
    r.pop('id', None)
    return jsonify(ok=r['status'] == 'ok', **r)


@api_v1_bp.route('/study/subjects/<int:subject_id>/notes/unsave', methods=['POST'])
@student_required
def study_note_unsave(subject_id):
    """Remove an 'Explain this' answer from the student's notes."""
    from utils import note_saved as ns
    return jsonify(ok=ns.remove(g.api_student, body().get('id')))


@api_v1_bp.route('/study/notes/size', methods=['POST'])
@student_required
def study_note_size():
    """The student's notes text size (kept for every topic, in the app and on the website)."""
    from utils import note_places as np_
    v = np_.set_size(g.api_student, body().get('size'))
    return jsonify(ok=v is not None, size=v)


@api_v1_bp.route('/study/subjects/<int:subject_id>/notes/place', methods=['POST'])
@student_required
def study_note_place(subject_id):
    """Remember where the student stopped reading this topic's notes."""
    from utils import note_places as np_
    d = body()
    return jsonify(ok=np_.save(g.api_student, subject_id, d.get('topic'), d))


@api_v1_bp.route('/study/subjects/<int:subject_id>/steps')
@student_required
def study_topic_steps(subject_id):
    """Learn in steps: the topic's steps, each with its lesson and state
    (done / open / read / locked), from the student's own answers."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from utils import topic_steps as ts
    topic = (request.args.get('topic') or '').strip()
    pr = ts.progress(g.api_student, subject_id, topic) if topic else None
    if pr is None:
        return api_error('These notes have no steps.', 404, 'none')
    if pr['untagged']:
        ts.maybe_queue_ai(subject_id, topic)
    pr.pop('untagged', None)
    return jsonify(dict(pr, final_key=ts.FINAL_KEY, master_of=ts.MASTER_OF, master_right=ts.MASTER_RIGHT))


@api_v1_bp.route('/study/subjects/<int:subject_id>/repeats')
@student_required
def study_repeats(subject_id):
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import question_repeats as qr
    from utils.latex_wrap import normalize
    from utils.mathtext import question_html
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Subject not found.', 404, 'none')
    groups = qr.subject_groups(subject_id)
    page = max(1, request.args.get('page', type=int) or 1)
    per = 25
    view = []
    for grp in groups[(page - 1) * per: page * per]:
        qs = []
        for q in grp['questions']:
            key = (q.correct_option or '').upper()
            qs.append({'id': q.id,
                       'paper': ' '.join(x for x in ((q.exam_body or '').upper(), str(q.exam_year or '')) if x),
                       'html': str(question_html(normalize(q.question_text))),
                       'theory': q.question_type == 'theory',
                       'answer': ({'letter': key, 'html': str(question_html(normalize(dict(q.options).get(key, ''))))}
                                  if key else None),
                       'model': (str(question_html(q.answer_text))
                                 if q.question_type == 'theory' and q.answer_text else ''),
                       'image': _abs(q.image_url)})
        view.append({'count': grp['count'], 'papers': [x['paper'] for x in qs], 'main': qs[0], 'others': qs[1:],
                     'topic': grp['questions'][0].topic or ''})
    return jsonify(subject=subject.name, groups=view, total=len(groups), page=page, per=per)


# ---- the weekly plan -----------------------------------------------------------
def _plan_json(st):
    from utils import study, study_coach as sc
    pv = sc.plan_view(st)
    return plain({'week': pv['week'], 'done': pv['done'], 'total': pv['total'],
                  'days': [{'date': d['iso'], 'is_today': d['is_today'], 'blocks': d['blocks']} for d in pv['days']],
                  'countdown': study.countdown(st), 'has_subjects': bool(sc.my_subjects(st)),
                  'phase': pv['phase'], 'road': pv['road'], 'catchup': pv['catchup'], 'final': pv['final'],
                  'focus': _plan_focus(pv)})


def _plan_focus(pv):
    """Topic blocks per subject this week, most first (where the time goes)."""
    n = {}
    for it in pv['items']:
        if it['kind'] == 'topic' and it.get('subject'):
            n[it['subject']] = n.get(it['subject'], 0) + 1
    return [{'subject': k, 'blocks': v} for k, v in sorted(n.items(), key=lambda kv: -kv[1])]


@api_v1_bp.route('/study/plan')
@student_required
def study_plan():
    return jsonify(_plan_json(g.api_student))


@api_v1_bp.route('/study/plan/rebuild', methods=['POST'])
@student_required
def study_plan_rebuild():
    from utils import study_coach as sc
    sc.plan(g.api_student, rebuild=True)
    return jsonify(_plan_json(g.api_student))


@api_v1_bp.route('/study/badges')
@student_required
def study_badges():
    """Badges and milestones; looking marks the new ones as seen."""
    from utils import badges
    return jsonify(plain(badges.view(g.api_student, mark_seen=True)))


@api_v1_bp.route('/study/subjects/<int:subject_id>/sheet')
@student_required
def study_sheet(subject_id):
    """A subject's formula / fact sheet (HTML for the app's WebView)."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import fact_sheets
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Subject not found.', 404, 'none')
    html = fact_sheets.sheet_html(subject_id)
    if not html:
        return api_error('There is no formula sheet for this subject yet.', 404, 'none')
    return jsonify(subject={'id': subject.id, 'name': subject.name}, html=html)


# ---- practice papers (a full timed JAMB-style paper on your own) ---------------
def _own_paper(paper_id):
    from models import db, StudyPaper
    p = db.session.get(StudyPaper, paper_id)
    return p if (p is not None and p.student_id == g.api_student.id) else None


@api_v1_bp.route('/study/papers')
@student_required
def study_papers():
    from utils import study_paper as sp
    st = g.api_student
    cur = sp.in_progress(st)
    return jsonify(plain({'subjects': sp.choosable_subjects(st), 'chosen': sp.default_subject_ids(st),
                          'current': cur.id if cur is not None else None,
                          'past': [_paper_row(p) for p in sp.history(st, limit=200)],
                          'minutes_per_subject': sp.MINUTES_PER_SUBJECT, 'max_subjects': sp.PAPER_SUBJECTS,
                          'full_minutes': sp.FULL_MINUTES,
                          'quick': {'minutes': sp.QUICK_MINUTES, 'english': sp.QUICK_ENGLISH, 'other': sp.QUICK_OTHER},
                          'short': sp.short_papers(),
                          'trend': sp.trend(st),
                          'downloaded': [_paper_row(p) for p in sp.downloaded(st)],
                          'max_downloaded': sp.MAX_DOWNLOADED,
                          'english_id': sp.english_id(sp.choosable_subjects(st))}))


@api_v1_bp.route('/study/papers', methods=['POST'])
@student_required
def study_paper_start():
    from utils import study_paper as sp
    raw = body().get('subject_ids') or []
    sids = [int(x) for x in raw if str(x).isdigit()] if isinstance(raw, list) else []
    kind = str(body().get('kind') or ('quick' if body().get('quick') else ''))
    if kind and kind not in sp.SHORT_PAPERS:
        return api_error('Unknown paper.', 400, 'kind')
    if kind and len(set(sids)) != sp.PAPER_SUBJECTS:
        return api_error('A shorter paper needs your four UTME subjects.', 400, 'subjects')
    if body().get('offline'):                     # drawn now, sat later on the phone with no data
        if len(sp.downloaded(g.api_student)) >= sp.MAX_DOWNLOADED:
            return api_error('You already have %d papers saved to sit offline. Sit one first.' % sp.MAX_DOWNLOADED, 400, 'full')
        paper = sp.download(g.api_student, sids, kind)
    else:
        paper = sp.start_quick(g.api_student, sids, kind) if kind else sp.start(g.api_student, sids)
    if paper is None:
        return api_error('Choose up to four subjects that have questions (Use of English is always in).', 400, 'subjects')
    return jsonify(ok=True, id=paper.id, status=paper.status)


@api_v1_bp.route('/study/papers/<int:paper_id>')
@student_required
def study_paper(paper_id):
    from models import db
    from utils import study_paper as sp
    paper = _own_paper(paper_id)
    if paper is None:
        return api_error('Paper not found.', 404, 'none')
    if paper.status == 'In progress' and sp.seconds_left(paper) <= 0:
        sp.submit(paper)                          # time ran out while away
    part = request.args.get('part', '')           # 'score' (small, first) or 'review'; none = both
    if paper.status == 'Submitted':
        out = {'status': 'submitted', 'id': paper.id}
        if part != 'review':
            per = sp.topic_scores(paper)
            lk = sp.look(paper)
            hb = sp.habits(paper)
            out.update({'total': paper.total_score, 'weak_pct': sp.WEAK_PCT,
                        'habits': {'counts': hb['counts'], 'tracked': hb['tracked']},
                        'weak_n': len(sp.weak_topics(paper)),
                        'look': {k: lk[k] for k in ('kind', 'name', 'tag', 'color', 'ion')},
                        'out_of': 100 * len(per), 'subjects': per,
                        'wrong': sum(max(0, (x.get('total') or 0) - (x.get('correct') or 0)) for x in per),
                        'timing': sp.timing(paper)})
        if part != 'score':
            review = sp.review(paper)
            for s in review:
                for r in s['rows']:
                    r['image'] = _abs(r.get('image'))
            out['review'] = review
            if part == '':
                out['wrong'] = len(sp.wrong_ids(paper))
        return jsonify(plain(out))
    if part:                                      # still being sat: no questions in a result call
        return jsonify(status='downloaded' if paper.status == sp.DOWNLOADED else 'in_progress', id=paper.id)
    data = sp.payload(paper)
    db.session.commit()                           # a re-drawn subject is kept
    for s in data:
        for grp in s['groups']:
            if grp.get('passage'):
                grp['passage']['image'] = _abs(grp['passage'].get('image'))
            for q in grp['questions']:
                q['image'] = _abs(q.get('image'))
    lk = sp.look(paper)
    return jsonify(plain({'status': 'downloaded' if paper.status == sp.DOWNLOADED else 'in_progress',
                          'id': paper.id, 'subjects': data, 'minutes': paper.duration_minutes,
                          'look': {k: lk[k] for k in ('kind', 'name', 'tag', 'color', 'ion')},
                          'answers': {str(k): v for k, v in sp.answers_of(paper).items()},
                          'remaining': sp.seconds_left(paper)}))


@api_v1_bp.route('/study/papers/<int:paper_id>/answers', methods=['POST'])
@student_required
def study_paper_save(paper_id):
    from models import db
    from utils import study_paper as sp
    paper = _own_paper(paper_id)
    if paper is None:
        return api_error('Paper not found.', 404, 'none')
    sp.lock(paper)
    if paper.status != 'In progress':
        return api_error('This paper has been marked.', 409, 'submitted')
    got = sp.save_answers(paper, body().get('answers') or {})
    sp.save_times(paper, body().get('times') or {})
    sp.save_marks(paper, body().get('flags'), body().get('first'), body().get('answers'))
    db.session.commit()
    return jsonify(ok=True, saved=len(got), remaining=sp.seconds_left(paper))


@api_v1_bp.route('/study/papers/<int:paper_id>/submit', methods=['POST'])
@student_required
def study_paper_submit(paper_id):
    from utils import study_paper as sp
    paper = _own_paper(paper_id)
    if paper is None:
        return api_error('Paper not found.', 404, 'none')
    sp.lock(paper)
    if paper.status == sp.DOWNLOADED:             # sat on the phone with no data
        sp.begin_offline(paper, body().get('seconds_used'))
    if paper.status == 'In progress':
        sp.save_answers(paper, body().get('answers') or {})
        sp.save_times(paper, body().get('times') or {})
        sp.save_marks(paper, body().get('flags'), body().get('first'), body().get('answers'))
        sp.submit(paper)
    return jsonify(ok=True, id=paper.id)


@api_v1_bp.route('/study/papers/<int:paper_id>/weak')
@student_required
def study_paper_weak(paper_id):
    """Fresh questions from the paper's weak topics (not the paper's own)."""
    from utils import study_paper as sp
    paper = _own_paper(paper_id)
    if paper is None or paper.status != 'Submitted':
        return api_error('Paper not found.', 404, 'none')
    qs = sp.weak_set(paper, g.api_student)
    if not qs:
        if sp.weak_topics(paper):
            return api_error("No new questions left in those topics yet — read each topic's key points, or practise what you missed.", 404, 'empty')
        return api_error('No weak topics on that paper — well done.', 404, 'empty')
    return _items_for(qs, title='Weak topics from your paper')


@api_v1_bp.route('/study/papers/<int:paper_id>/mistakes')
@student_required
def study_paper_mistakes(paper_id):
    from utils import study_paper as sp
    paper = _own_paper(paper_id)
    if paper is None:
        return api_error('Paper not found.', 404, 'none')
    qs = _by_ids(sp.wrong_ids(paper)[:60])
    if not qs:
        return api_error('Nothing to fix on that paper — well done.', 404, 'empty')
    return _items_for(qs, title='Practice paper mistakes')


# ---- offline packs: a set kept on the phone, answers sent when back online ------
@api_v1_bp.route('/study/subjects/<int:subject_id>/pack')
@student_required
def study_pack(subject_id):
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject, local_now
    from utils import study
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Subject not found.', 404, 'none')
    a = request.args
    pick = a.get('pick') if a.get('pick') in study.PICKS else 'all'
    n = max(5, min(a.get('n', type=int) or 40, 60))
    qs = study.build_set(g.api_student, subject_id, mode='practice', n=n, topic=(a.get('topic') or None),
                         year=(a.get('year') or None), pick=pick, qtype='objective')
    if not qs:
        return api_error('No questions match that choice — try fewer filters.', 404, 'empty')
    return _items_for(qs, subject=subject.name, subject_id=subject.id, pick=pick, topic=a.get('topic') or '',
                      saved_at=local_now().isoformat())


@api_v1_bp.route('/study/sync', methods=['POST'])
@student_required
def study_sync():
    """Answers given offline. Same rules as the website: each recorded once,
    with the time it was given (kept within the last 60 days)."""
    from models import db, StudyAnswer, local_now
    from utils import study
    st = g.api_student
    now = local_now()
    saved = 0
    for row in (body().get('answers') or [])[:500]:
        if not isinstance(row, dict):
            continue
        q = _bank_question(row.get('qid'))
        if q is None or q.question_type == 'theory':
            continue
        try:
            at = datetime.fromisoformat(str(row.get('at') or '')[:19])
        except ValueError:
            at = None
        if at is None or at > now or at < now - timedelta(days=60):
            at = now
        study.record(st, q, selected=row.get('selected'), mode='offline', variant=row.get('variant'))
        db.session.flush()
        last = (StudyAnswer.query.filter_by(student_id=st.id, question_id=q.id)
                .order_by(StudyAnswer.id.desc()).first())
        if last is not None:
            last.created_at = at
        saved += 1
    db.session.commit()
    return jsonify(ok=True, saved=saved)


@api_v1_bp.route("/study/admission")
@student_required
def study_admission():
    """My admission target (see utils.admission_calc.page): only the
    choices on the student's profile."""
    from utils import admission_calc as ac
    from utils.helpers import get_active_session
    sess = get_active_session()
    data = ac.page(g.api_student, request.args, sess.id if sess else None)
    return jsonify(data)
