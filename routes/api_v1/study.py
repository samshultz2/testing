"""Study area for the app: Daily mix, practice by subject, flashcards and
progress — the same utils.study / study_coach logic as the website."""
import datetime as _dt

from flask import current_app, g, jsonify, request

from routes.api_v1 import api_v1_bp, api_error, body, student_required



def variants_ok():
    """Number variants only for app versions that send back which numbers
    they showed (older ones would be marked against the original answer)."""
    from flask import request
    return request.headers.get('X-Study-Variants') == '1'


def plain(v):
    """Make helper output JSON-safe (dates, model rows, tuples, sets)."""
    if isinstance(v, dict):
        return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [plain(x) for x in v]
    if isinstance(v, (_dt.date, _dt.datetime)):
        return v.isoformat()
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if hasattr(v, 'id') and hasattr(v, 'name'):
        return {'id': v.id, 'name': v.name}
    return str(v)


def _abs_items(items):
    """Make image links absolute, and mark questions from subjects that get the
    JAMB calculator (Maths, Physics, Chemistry …) so the app can offer it."""
    from utils.mock_jamb_sitting import is_calculation_subject
    from utils.phone_pics import phone_html, phone_url
    host = request.host_url.rstrip('/')
    for it in items:
        # pictures come as phone-sized copies (smaller downloads)
        if it.get('image'):
            it['image'] = phone_url(str(it['image']), host)
        if it.get('image') and str(it['image']).startswith('/'):
            it['image'] = host + it['image']
        for k, v in list(it.items()):
            if isinstance(v, str) and 'static/uploads/' in v and k != 'image':
                it[k] = phone_html(v, host)
            elif k == 'options' and isinstance(v, (list, dict)):
                vals = v.items() if isinstance(v, dict) else enumerate(v)
                for i, o in list(vals):
                    if isinstance(o, str):
                        v[i] = phone_html(o, host)
                    elif isinstance(o, dict):
                        for kk, vv in o.items():
                            if isinstance(vv, str):
                                o[kk] = phone_html(vv, host)
        it['calc'] = bool(it.get('subject') and is_calculation_subject(it['subject']))
    return items


@api_v1_bp.route('/study')
@student_required
def study_home():
    """The study home. ``?part=1`` leaves out the slower cards (revision,
    English, badges) for the app to fetch from /study/more alongside."""
    from flask import request
    from models import db
    from utils import study, study_coach as sc
    st = g.api_student
    first = request.args.get('part') == '1'
    row = study.daily(st, create=False)
    dsubs = study.daily_subjects(st)
    proj = study.projection(st)
    study.record_progress(st, proj)
    try:
        plan_today = sc.plan_view(st, only_today=True)['today'] if sc.my_subjects(st) else []
    except Exception:
        db.session.rollback()
        plan_today = []
    from routes.api_v1.study_more import home_extras
    from utils import word_of_day as wd
    try:
        word = wd.today()
    except Exception:
        db.session.rollback()
        word = None
    out = {
        **home_extras(st), 'word': word,
        'subjects': study.subjects_for(st), 'overview': study.overview(st),
        'daily': {'done': bool(row and row.completed_at), 'correct': row.correct if row else None,
                  'size': row.total if row else study.daily_per_subject() * len(dsubs),
                  'subjects': dsubs, 'streak': study.daily_streak(st)},
        'cards': sc.deck_counts(st), 'projection': proj, 'countdown': study.countdown(st),
        'target': study.target_info(st), 'plan_today': plan_today,
        'jamb_focus': study.jamb_focus(st),
        'week_goal': sc.week_goal(st), 'final_month': sc._final_safe(st, None),
    }
    if first:
        out['more'] = '/study/more'
    else:
        out.update(_home_more(st))
    return jsonify(plain(out))


@api_v1_bp.route('/study/more')
@student_required
def study_home_more():
    """The study home's slower cards: due for revision, English, badges."""
    return jsonify(plain(_home_more(g.api_student)))


def _home_more(st):
    from models import db
    from utils import badges as _bd, english_revision as er
    try:
        badge_sum = _bd.summary(st)
    except Exception:
        db.session.rollback()
        badge_sum = None
    try:
        english = er.card(st)
    except Exception:
        db.session.rollback()
        english = None
    return {'revise': _revise_summary(st), 'english': english, 'badges': badge_sum}


def _revise_summary(st):
    from models import db
    from utils import study_review as sr
    try:
        return sr.summary(st)
    except Exception:
        db.session.rollback()
        return None


@api_v1_bp.route('/study/revise')
@student_required
def study_revise():
    """Every topic studied, with when it's due for revision, and this
    week's weekend review."""
    from utils import study_review as sr
    st = g.api_student
    rows = sr.schedule(st)
    nl, nl_total = sr.not_learnt(st)
    return jsonify(plain({'topics': rows, 'due': sum(1 for r in rows if r['status'] == 'due'),
                          'not_learnt': nl, 'not_learnt_total': nl_total, 'studied_min': sr.STUDIED_MIN,
                          'review': sr.review_state(st, sched=rows), 'gaps': list(sr.GAPS),
                          'final_month': __import__('utils.study_coach', fromlist=['x'])._final_safe(st, None)}))


@api_v1_bp.route('/study/review')
@student_required
def study_review():
    """The weekend review set (Saturday and Sunday)."""
    from utils import study, study_review as sr
    st = g.api_student
    day = sr.review_day(st)
    if not sr.is_open(day):
        return api_error('Your weekend review opens on Saturday. Every topic you practise this week goes into it.',
                         404, 'closed')
    row = sr.review(st, day)
    qs = sr.questions(row) if row else []
    if not qs:
        return api_error('Nothing to review yet: practise a few topics this week and they come back at the weekend.',
                         404, 'empty')
    items = study.serialize(qs, st, variants=variants_ok())
    for it in items:
        it['why'] = 'review'
    return jsonify(items=plain(_abs_items(items)), done=bool(row.completed_at), title='Weekend review')


@api_v1_bp.route('/study/review/done', methods=['POST'])
@student_required
def study_review_done():
    from utils import study_review as sr
    row = sr.review(g.api_student, sr.review_day(g.api_student), create=False)
    if row is None:
        return api_error('No weekend review this week.', 404, 'none')
    sr.mark_done(row, body().get('correct'))
    return jsonify(ok=True, correct=row.correct, total=row.total)


@api_v1_bp.route('/study/daily')
@student_required
def study_daily():
    from utils import study
    from utils.study_paper import mock_wrong_ids
    st = g.api_student
    row = study.daily(st)
    qs = study.daily_questions(row) if row else []
    if not qs:
        return api_error('No questions for a Daily mix yet — ask your school to add past '
                         'questions for your subjects.', 404, 'empty')
    items = study.serialize(qs, st, variants=variants_ok())
    sched = study.review_schedule(st)
    missed = set(mock_wrong_ids(st))
    for it in items:
        it['why'] = 'review' if (it['id'] in sched or it['id'] in missed) else 'new'
    return jsonify(items=plain(_abs_items(items)), done=bool(row.completed_at))


@api_v1_bp.route('/study/daily/done', methods=['POST'])
@student_required
def study_daily_done():
    from models import db, local_now
    from utils import study
    st = g.api_student
    row = study.daily(st, create=False)
    if row is None:
        return api_error('No Daily mix today.', 404, 'none')
    try:
        row.correct = max(0, min(int(body().get('correct') or 0), row.total or 0))
    except (TypeError, ValueError):
        row.correct = 0
    if row.completed_at is None:
        row.completed_at = local_now()
    db.session.commit()
    return jsonify(ok=True, streak=study.daily_streak(st))



def _with_revise(st, subject_id, topics):
    """Each topic row gets its revision tag ('due' | 'soon' | 'fresh') and due date."""
    from models import db
    from utils import study_review as sr
    try:
        tags = sr.by_topic(st, subject_id)
    except Exception:
        db.session.rollback()
        tags = {}
    for t in topics:
        r = tags.get(t.get('topic'))
        t['revise'] = r['status'] if r else None
        t['revise_due'] = r['due'] if r else None
    return topics


def jamb_only(subject_id):
    """Until JAMB is over a student studies only their JAMB subjects: refuse
    any other subject (a link from before, an old offline pack)."""
    from models import db, Subject
    from utils import study
    st = getattr(g, 'api_student', None)
    if st is None or db.session.get(Subject, subject_id) is None:
        return None                     # the route itself answers "not found"
    if not study.subject_allowed(st, subject_id):
        return api_error('Until JAMB is over, study keeps to your four JAMB subjects.', 403, 'jamb_only')
    return None


@api_v1_bp.route('/study/subjects/<int:subject_id>')
@student_required
def study_subject(subject_id):
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import study
    st = g.api_student
    subject = db.session.get(Subject, subject_id)
    if subject is None or not study.usable(subject_id).first():
        return api_error('There are no past questions for this subject yet.', 404, 'empty')
    from routes.mock_jamb import _published_note_topics, _study_bookmark_count
    from utils.question_repeats import counts_by_subject
    from utils import fact_sheets
    from utils.topic_groups import groups as _groups
    noted = sorted(_published_note_topics(subject_id))
    from utils import note_places as _np
    reading = _np.last(st, subject_id)
    if reading and reading['topic'] not in noted:
        reading = None                                  # that note is gone
    return jsonify(plain({'subject': {'id': subject.id, 'name': subject.name}, 'reading': reading,
                          'sheet': fact_sheets.has_sheet(subject_id),
                          'bookmarks': _study_bookmark_count(st, subject_id),
                          'noted': noted,
                          'noted_groups': _groups(subject, noted),
                          'repeats': counts_by_subject([subject_id]).get(subject_id, 0),
                          'total': study.usable(subject_id).count(),
                          'due': len(study.due_ids(st, subject_id)),
                          'mistakes': len(study.mistake_ids(st, subject_id)),
                          'topics': _with_revise(st, subject_id, study.topic_stats(st, subject_id)),
                          'filters': study.filter_options(subject_id),
                          'modes': list(study.MODES), 'picks': list(study.PICKS),
                          'sizes': list(study.SIZES),
                          'rounds': study.recent_rounds(st, subject_id, limit=8)}))


@api_v1_bp.route('/study/subjects/<int:subject_id>/questions')
@student_required
def study_questions(subject_id):
    """A practice set. mode: practice (instant feedback) | quiz (timed, marked
    at the end) | drill; pick: all/new/due/mistakes/bookmarks/weak/repeats."""
    _off = jamb_only(subject_id)
    if _off is not None:
        return _off
    from models import db, Subject
    from utils import study
    from utils.mock_jamb_sitting import is_calculation_subject
    st = g.api_student
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return api_error('Subject not found.', 404, 'none')
    a = request.args
    mode = a.get('mode') if a.get('mode') in study.MODES else 'practice'
    pick = a.get('pick') if a.get('pick') in study.PICKS else 'all'
    n = min(a.get('n', type=int) or (10 if mode == 'drill' else 20), 60)
    qtype = a.get('qtype') if a.get('qtype') in ('objective', 'theory') else None
    step = None
    if a.get('step') and a.get('topic'):          # Learn in steps: one round on one step
        from utils import topic_steps as ts
        step = ts.step_info(st, subject_id, a.get('topic'), a.get('step'))
        if step is None:
            return api_error('That step is gone — open the steps again.', 404, 'none')
        mode = 'practice'
        qs = ts.round_set(st, subject_id, a.get('topic'), a.get('step'))
    elif a.get('word', type=int):                 # Word of the day: its question, then a few like it
        from models import MockJAMBQuestion
        from utils import word_of_day as wd
        wq = db.session.get(MockJAMBQuestion, a.get('word', type=int))
        mode = 'practice'
        qs = wd.more_like(st, wq) if wq is not None and wq.mock_exam_id is None and wq.subject_id == subject_id else []
    else:
        qs = study.build_set(st, subject_id, mode='quiz' if mode == 'drill' else mode, n=n,
                             year=(a.get('year') or None), body=(a.get('exam_body') or None),
                             topic=(a.get('topic') or None), qtype=qtype, pick=pick)
    if not qs:
        return api_error('No questions match that choice — try fewer filters.', 404, 'empty')
    items = study.serialize(qs, st, variants=variants_ok())
    if step:
        ts.mark_review(st, subject_id, a.get('topic'), a.get('step'), items)
    if mode == 'quiz':                         # marked on hand-in: don't ship the key
        for it in items:
            it['correct'] = None
            it['explain'] = ''
    minutes = max(5, round(len(qs) * 0.9)) if mode == 'quiz' else None
    lesson = ''
    if a.get('topic') and mode != 'quiz':        # the topic's lesson, to look back at mid-practice
        from utils import topic_notes as tn
        note = tn.note_for(subject_id, a.get('topic'), published_only=True)
        lesson = str(tn.render(note.body)) if note else ''
    if step:
        lesson = step['html'] or ''
        step = {k: step[k] for k in ('key', 'label', 'want', 'need', 'last')}
    from utils import fact_sheets
    sids_ = {q.subject_id for q in qs}
    sheet = len(sids_) == 1 and mode not in ('quiz', 'drill') and fact_sheets.has_sheet(subject_id)
    return jsonify(items=plain(_abs_items(items)), mode=mode, minutes=minutes, sheet=bool(sheet),
                   calculator=is_calculation_subject(subject.name), lesson=lesson,
                   lesson_topic=(step['label'] if step else a.get('topic')) if lesson else '', step=step,
                   subject_id=subject_id, topic=a.get('topic') or '')


def _bank_question(qid):
    from models import db, MockJAMBQuestion
    try:
        q = db.session.get(MockJAMBQuestion, int(qid or 0))
    except (TypeError, ValueError):
        return None
    return q if (q is not None and q.mock_exam_id is None) else None


@api_v1_bp.route('/study/answer', methods=['POST'])
@student_required
def study_answer():
    from models import db
    from utils import study
    d = body()
    q = _bank_question(d.get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    raw = str(d.get('correct', '')).lower()
    ok = study.record(g.api_student, q, selected=d.get('selected'),
                      correct='partly' if raw == 'partly' else raw in ('1', 'true', 'yes'),
                      mode=d.get('mode') if d.get('mode') in ('daily', 'drill', 'review') else 'practice',
                      confident=d.get('sure'), seconds=d.get('seconds'), variant=d.get('variant'))
    db.session.commit()
    return jsonify(ok=True, correct=ok, key=study.variant_key(q, d.get('variant')))


@api_v1_bp.route('/study/round', methods=['POST'])
@student_required
def study_round():
    """The score for a finished practice set, timed quiz, quick drill or Learn
    in steps round."""
    from models import db
    from utils import study
    d = body()
    sid = d.get('subject_id')
    if sid:
        _off = jamb_only(int(sid) if str(sid).isdigit() else 0)
        if _off is not None:
            return _off
    row = study.record_round(g.api_student, sid, d.get('mode'), d.get('correct'), d.get('answered'), d.get('asked'),
                             topic=d.get('topic'), step=d.get('step'),
                             question_ids=d.get('qids') if isinstance(d.get('qids'), list) else None)
    if row is None:
        return jsonify(ok=False)
    db.session.commit()
    return jsonify(plain(dict(ok=True, id=row.id, rounds=study.recent_rounds(g.api_student, row.subject_id, limit=8),
                              step=_step_result(g.api_student, row.subject_id, d))))


def _step_result(student, subject_id, d):
    """Learn in steps: what the finished round did to the step (see
    topic_steps.round_result), so the score screen matches the steps page."""
    if not (d.get('step_key') and d.get('topic') and subject_id):
        return None
    from utils import topic_steps as ts
    try:
        return ts.round_result(student, subject_id, str(d.get('topic')), str(d.get('step_key')),
                               d.get('qids') if isinstance(d.get('qids'), list) else None)
    except Exception:
        current_app.logger.warning('step result failed', exc_info=True)
        return None


@api_v1_bp.route('/study/round/<int:round_id>')
@student_required
def study_round_review(round_id):
    """One of the recent scores again, question by question, while it is on
    the list (an hour after the set)."""
    from utils import study
    rv = study.round_review(g.api_student, round_id)
    if rv is None:
        return api_error('That set has left your recent scores (they show for an hour), so it can no longer be reviewed.',
                         404, 'gone')
    return jsonify(plain(rv))


@api_v1_bp.route('/study/submit', methods=['POST'])
@student_required
def study_submit():
    """A timed quiz handed in: mark every answer (blank = wrong)."""
    from models import db
    from utils import study
    from utils.mathtext import question_html
    out = {}
    for row in (body().get('answers') or [])[:100]:
        if not isinstance(row, dict):
            continue
        q = _bank_question(row.get('qid'))
        if q is None or q.question_type == 'theory':
            continue
        out[str(q.id)] = {'correct': study.record(g.api_student, q, selected=row.get('selected'), mode='quiz',
                                                  confident=row.get('sure'), seconds=row.get('seconds'),
                                                  variant=row.get('variant')),
                          'key': study.variant_key(q, row.get('variant')),
                          'explain': '' if row.get('variant') else (str(question_html(q.explanation))
                          if (q.explanation and q.explanation_source != 'ai') else '')}
    db.session.commit()
    return jsonify(ok=True, results=out)


@api_v1_bp.route('/study/bookmark', methods=['POST'])
@student_required
def study_bookmark():
    from models import db, StudyBookmark
    q = _bank_question(body().get('qid'))
    if q is None:
        return api_error('Question not found.', 404, 'none')
    st = g.api_student
    row = StudyBookmark.query.filter_by(student_id=st.id, question_id=q.id).first()
    if row is None:
        db.session.add(StudyBookmark(student_id=st.id, question_id=q.id))
        on = True
    else:
        db.session.delete(row)
        on = False
    db.session.commit()
    return jsonify(ok=True, bookmarked=on)


@api_v1_bp.route('/study/cards')
@student_required
def study_cards():
    from utils import study_coach as sc
    st = g.api_student
    cards = sc.deck(st, subject_id=request.args.get('subject_id', type=int))
    views = [sc.card_view(c) for c in cards]
    # Same rule as the website's cards page: offer the calculator when any card
    # comes from a calculation subject.
    from models import Subject
    from utils.mock_jamb_sitting import is_calculation_subject
    sids = {c.subject_id for c in cards if c.subject_id}
    calc = bool(sids) and any(is_calculation_subject(s.name) for s in Subject.query.filter(Subject.id.in_(sids)))
    return jsonify(plain({'cards': _abs_items(views), 'counts': sc.deck_counts(st),
                          'mastered_box': sc.MASTERED_BOX, 'calculator': calc}))


@api_v1_bp.route('/study/cards/<int:card_id>', methods=['POST'])
@student_required
def study_card_grade(card_id):
    from models import db, StudyCard
    from utils import study_coach as sc
    card = db.session.get(StudyCard, card_id)
    if card is None or card.student_id != g.api_student.id:
        return api_error('Card not found.', 404, 'none')
    sc.grade(card, str(body().get('knew', '')).lower() in ('1', 'true', 'yes'))
    db.session.commit()
    return jsonify(ok=True, box=card.box, due=card.due.isoformat() if card.due else None,
                   mastered=card.box >= sc.MASTERED_BOX)


@api_v1_bp.route('/study/progress')
@student_required
def study_progress():
    from utils import study, study_coach, study_work
    st = g.api_student
    proj = study.projection(st)
    study.record_progress(st, proj)
    week = None
    try:
        w = study_work.parent_summary(st)
        if w:
            week = {'days': w['days'], 'answered': w['answered'], 'accuracy': w['accuracy'],
                    'dailies': w['dailies'], 'weakest': w['weakest'], 'subjects': w['subjects'][:6],
                    'text': study_work.student_week_text(w)}
    except Exception:
        week = None
    return jsonify(plain({'projection': proj, 'series': study.progress_series(st), 'week': week,
                          'target': study.target_info(st), 'overview': study.overview(st),
                          'confidence': study_coach.confidence(st), 'speed': study_coach.speed(st)}))
