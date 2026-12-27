"""Online Mock JAMB sitting — which subjects a candidate sits, which questions
(randomised per candidate) they get, and grading into MockJAMBResult (so all the
current Mock JAMB analytics keep working).

Anti-cheat randomisation, stable per attempt (so a resume shows the same paper):
* Each candidate gets the questions in a shuffled order, and the four options of
  every question in a shuffled order — seeded by the attempt id, so no two
  candidates see the same layout, yet a reload is identical.
* If the exam sets ``questions_per_subject``, each candidate is served a random
  subset of that size per subject (comprehension passages are always kept whole),
  so candidates get genuinely different question sets from a larger bank.
* The stored answer is always the ORIGINAL option letter, so grading is unaffected
  by the display shuffle and each subject still scales to /100, total /400.

A candidate sits the subjects they registered for (``Student.jamb_subject_list``)
that have questions; English is placed first and the set is capped at 4.
"""
from __future__ import annotations
from utils import timeutil
import random
import threading
from contextlib import contextmanager


def _norm(name):
    import re
    return re.sub(r'[^a-z0-9]', '', (name or '').lower())


def _is_english(name):
    return 'english' in (name or '').lower()


# Subjects whose papers involve calculation — the on-screen JAMB-style basic
# calculator is offered when a candidate sits any of these.
_CALC_SUBJECTS = {
    'mathematics', 'furthermathematics', 'physics', 'chemistry', 'economics',
    'accounting', 'accounts', 'principlesofaccounts', 'financialaccounting',
    'geography',
}


def is_calculation_subject(name):
    return _norm(name) in _CALC_SUBJECTS


def _exam_owns_questions(exam):
    """True if this mock has its own authored questions (a legacy mock). Such a
    mock serves ONLY its own questions; a mock with none draws from the bank.
    Depends only on ``exam`` (not the subject), but _pool_condition() calls it
    twice per subject (once for passages, once for questions) — cache the result
    on the exam instance so a multi-subject sitting doesn't re-run this query
    for every subject."""
    cached = getattr(exam, '_owns_questions_cache', None)
    if cached is not None:
        return cached
    from models import db, MockJAMBQuestion
    result = db.session.query(MockJAMBQuestion.id).filter(
        MockJAMBQuestion.mock_exam_id == exam.id).first() is not None
    try:
        exam._owns_questions_cache = result
    except Exception:
        pass
    return result


# School-exam question banks (WAEC, NECO) live in the same bank but are kept
# out of a JAMB mock unless the mock names them in ``extra_bodies``.
SCHOOL_EXAM_BODIES = ('WAEC', 'NECO')


def extra_bodies(exam):
    """The other exams (upper-case) whose objective questions this mock may use."""
    raw = (getattr(exam, 'extra_bodies', None) or '') if exam is not None else ''
    return {b.strip().upper() for b in raw.split(',') if b.strip()}


def jamb_usable(model, exam=None):
    """Bank questions a JAMB paper may draw: never theory (it has no options to
    answer on a CBT), and never WAEC / NECO questions unless ``exam`` opts in."""
    from sqlalchemy import and_, func, or_
    allowed_extra = extra_bodies(exam)
    blocked = [b for b in SCHOOL_EXAM_BODIES if b not in allowed_extra]
    conds = [or_(model.question_type.is_(None), model.question_type != 'theory')]
    if blocked:
        conds.append(or_(model.exam_body.is_(None),
                         func.upper(model.exam_body).notin_(blocked)))
    return and_(*conds)


def _pool_condition(model, exam):
    """Rows visible to this mock: its own authored rows if it is a legacy mock,
    otherwise the shared bank (mock_exam_id NULL). The two are never mixed, so a
    legacy mock is unaffected by the bank and vice-versa. From the bank, a mock
    only sees JAMB-usable questions (see ``jamb_usable``)."""
    if _exam_owns_questions(exam):
        return model.mock_exam_id == exam.id
    if hasattr(model, 'question_type'):
        from sqlalchemy import and_
        return and_(model.mock_exam_id.is_(None), jamb_usable(model, exam))
    return model.mock_exam_id.is_(None)


def eligible_class_ids(exam):
    """SchoolClass ids allowed to sit this mock online. An empty
    ``exam.eligible_levels`` means the graduating SSS3 class only (the JAMB
    cohort) — the default. Returns an empty set only when the target class(es)
    can't be resolved, in which case the caller should not lock anyone out."""
    from models import SchoolClass
    raw = (getattr(exam, 'eligible_levels', None) or '').strip()
    if raw:
        wanted = {n.strip().lower() for n in raw.split(',') if n.strip()}
        return {c.id for c in SchoolClass.query.all()
                if (c.name or '').strip().lower() in wanted}
    from utils.helpers import get_sss3_class
    c = get_sss3_class()
    return {c.id} if c else set()


def student_eligible(exam, student):
    """True if the student's current class is allowed to sit this mock. Unknown
    placements (no active enrolment) are allowed so a mis-configured term never
    silently locks every student out — the branch guard still applies."""
    if not student:
        return False
    ids = eligible_class_ids(exam)
    if not ids:
        return True
    try:
        from routes.cbt import _student_placement
        from utils.helpers import get_active_term
        class_id, _arm = _student_placement(student.id, get_active_term())
    except Exception:
        return True
    if class_id is None:
        return True
    return class_id in ids


def exam_subject_pool(exam):
    """(subj_ids, {id: Subject}) for the question pool this mock draws from —
    the exam-level part of candidate_subject_ids(), which does NOT depend on
    the student. A caller resolving subjects for MANY candidates of the same
    exam (e.g. item analysis over a whole cohort) should compute this once
    and pass it to candidate_subject_ids_from_pool() for each candidate,
    instead of calling candidate_subject_ids() per candidate — that would
    otherwise re-run this exact same exam-wide query once per candidate."""
    from models import db, MockJAMBQuestion, Subject
    subj_ids = [s for (s,) in db.session.query(MockJAMBQuestion.subject_id)
                .filter(_pool_condition(MockJAMBQuestion, exam)).distinct().all()]
    if not subj_ids:
        return [], {}
    subjects = {s.id: s for s in Subject.query.filter(Subject.id.in_(subj_ids)).all()}
    return subj_ids, subjects


def candidate_subject_ids_from_pool(subj_ids, subjects, student):
    """Same selection as candidate_subject_ids(), given an already-computed
    exam-level pool (see exam_subject_pool) — no query."""
    if not subj_ids:
        return []
    registered = {_norm(n) for n in (student.jamb_subject_list or [])} if student else set()
    if registered:
        chosen = [sid for sid in subj_ids if _norm(subjects[sid].name) in registered]
        if not chosen:
            chosen = list(subj_ids)
    else:
        chosen = list(subj_ids)

    chosen.sort(key=lambda sid: (not _is_english(subjects[sid].name), subjects[sid].name.lower()))
    return chosen[:4]


def candidate_subject_ids(exam, student):
    """Ordered subject ids the student sits for this mock (English first, ≤ 4).

    Subjects are those with questions in the pool the mock draws from — the
    shared bank plus any legacy in-exam questions — intersected with the
    student's registered JAMB subjects."""
    subj_ids, subjects = exam_subject_pool(exam)
    return candidate_subject_ids_from_pool(subj_ids, subjects, student)


def subject_ids_for_attempt(exam, student, attempt):
    """The candidate's subject ids for this attempt: read straight from the
    cached paper (its keys ARE the subject ids resolved when the paper was
    first drawn) instead of re-running candidate_subject_ids() -- which does
    an exam-wide, student-independent pool scan (exam_subject_pool()) that
    doesn't need repeating on every reload/resume or at every submission.
    Under a mass simultaneous start (every reload hitting portal_sit) or a mass
    submit at the timer deadline (every grade_attempt call), that scan would
    otherwise re-run per request instead of once per candidate. Falls back to
    the real query only for a genuinely fresh (not-yet-drawn) attempt."""
    paper = _load_paper(attempt) if attempt else {}
    if paper:
        try:
            return [int(k) for k in paper.keys()]
        except (TypeError, ValueError):
            pass
    return candidate_subject_ids(exam, student)


def _seed(attempt, *parts):
    """A stable seed for this attempt (and optional sub-key), so a candidate's
    paper is identical on every reload but differs between candidates."""
    return hash((int(getattr(attempt, 'id', 0) or 0), *parts)) & 0x7fffffff


def _blueprint_override(exam, subject_name):
    """Per-mock section-count override for one subject, parsed from the exam's
    ``blueprint`` JSON ``{subject_key: {section: count}}``; else None."""
    import json
    from utils.jamb_blueprint import norm_subject
    raw = getattr(exam, 'blueprint', None)
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    ov = data.get(norm_subject(subject_name))
    return ov if isinstance(ov, dict) else None


def _default_novel(novel_questions):
    """When a mock doesn't name a novel, pick ONE recommended text so a paper never
    mixes novels: the title (question ``topic``) with the most recent ``exam_year``,
    tie-broken by how many questions carry it."""
    from utils.myschool import novel_key, is_generic_novel_tag
    agg, names = {}, {}
    for q in novel_questions:
        raw = (q.topic or '').strip()
        if not raw or is_generic_novel_tag(raw):
            continue
        title = names.setdefault(novel_key(raw), raw)    # one entry per book, however spelt
        y = str(q.exam_year or '').strip()[:4]
        yr = int(y) if y.isdigit() else 0
        a = agg.setdefault(title, {'max_year': 0, 'count': 0})
        a['max_year'] = max(a['max_year'], yr)
        a['count'] += 1
    if not agg:
        return None
    return max(agg.items(), key=lambda kv: (kv[1]['max_year'], kv[1]['count']))[0]


def paper_novel(exam, qrows):
    """The one novel a Use of English paper tests: the mock's own choice, else
    the novel students are studying now (staff's pick, else JAMB's text for the
    coming UTME), else the most recent text in the pool."""
    t = (getattr(exam, 'novel_title', None) or '').strip()
    if t:
        return t
    try:
        from utils import study
        t = (study.current_novel() or '').strip()
    except Exception:
        t = ''
    return t or (_default_novel([q for q in qrows if (q.section or '') == 'novel']) or '').strip()


def _current_novel_only(exam, qrows):
    """Drop stand-alone questions on any other novel than the paper's — Novel
    section or filed elsewhere (named in their tag or wording). Passage
    questions stay with their passage."""
    novel = paper_novel(exam, qrows)
    if not novel:
        return qrows
    from utils.novels import fits_novel
    return [q for q in qrows if q.passage_id or fits_novel(q, novel)]


# Drawing many papers in one go (the offline package draws one per student)
# would reload each subject's whole bank per student. Inside ``shared_pools()``
# the pool and the coded-topic map are read once per subject for the thread.
_memo = threading.local()


@contextmanager
def shared_pools():
    _memo.d = {}
    try:
        yield
    finally:
        _memo.d = None


def _memo_get(key, make):
    d = getattr(_memo, 'd', None)
    if d is None:
        return make()
    if key not in d:
        d[key] = make()
    return d[key]


def _subject_pool(exam, subject_id):
    """(passages, questions) available to this mock for one subject — the shared
    bank plus any legacy in-exam rows — ordered deterministically."""
    passages, qrows = _memo_get(('pool', getattr(exam, 'id', None), subject_id),
                                lambda: _load_subject_pool(exam, subject_id))
    return list(passages), list(qrows)


def _load_subject_pool(exam, subject_id):
    from models import MockJAMBPassage, MockJAMBQuestion
    passages = (MockJAMBPassage.query
                .filter(MockJAMBPassage.subject_id == subject_id,
                        _pool_condition(MockJAMBPassage, exam))
                .order_by(MockJAMBPassage.order, MockJAMBPassage.id).all())
    q = (MockJAMBQuestion.query
         .filter(MockJAMBQuestion.subject_id == subject_id,
                 _pool_condition(MockJAMBQuestion, exam),
                 MockJAMBQuestion.needs_image.isnot(True)))   # hold out figure-less questions
    # ...and questions someone reported, until staff fix or dismiss the report
    # (a paper already drawn for a sitting keeps its questions).
    from utils.study import not_reported
    held = not_reported(MockJAMBQuestion)
    if held is not None:
        q = q.filter(held)
    qrows = q.order_by(MockJAMBQuestion.order, MockJAMBQuestion.id).all()
    return passages, qrows


def _load_paper(attempt):
    """The cached paper map ``{subject_id(str): [entries]}`` for this attempt, or {}."""
    import json
    raw = getattr(attempt, 'paper', None)
    if not raw:
        return {}
    try:
        d = json.loads(raw)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _store_paper_subject(attempt, subject_id, items):
    """Record the drawn paper for one subject on the attempt so reloads/resume/
    grading reuse it instead of re-drawing the pool. Sets the attribute only — the
    caller's own commit (portal_sit after rendering, grade_attempt at the end)
    persists it, so this never commits as a side effect of a read (which would
    break request/transaction boundaries). No-op if the ``paper`` column isn't
    present yet or the attempt is unsaved."""
    if not hasattr(attempt, 'paper') or not getattr(attempt, 'id', None):
        return
    import json
    enc = []
    for it in items:
        if it['kind'] == 'passage':
            enc.append({'p': it['passage'].id, 'q': [q.id for q in it['questions']]})
        else:
            e = {'q': it['q'].id}
            if it.get('was'):       # swapped in for a reported question (utils.mock_running)
                e['was'] = it['was']
            enc.append(e)
    data = _load_paper(attempt)
    data[str(subject_id)] = enc
    try:
        attempt.paper = json.dumps(data)
    except Exception:
        pass


def _rebuild_from_paper(attempt, subject_id):
    """Rebuild ``(items, served)`` for a subject from the cached paper using cheap
    primary-key lookups (no pool scan). Returns None if nothing is cached, or if
    the cache no longer resolves to any live question (bank edited) so the caller
    re-draws. Silently drops questions/passages that were since deleted."""
    enc = _load_paper(attempt).get(str(subject_id))
    if not enc:
        return None
    from models import MockJAMBQuestion, MockJAMBPassage
    qids, pids = set(), set()
    for e in enc:
        if 'p' in e:
            pids.add(e['p']); qids.update(e.get('q') or [])
        elif 'q' in e:
            qids.add(e['q'])
    qmap = {q.id: q for q in MockJAMBQuestion.query.filter(
        MockJAMBQuestion.id.in_(qids)).all()} if qids else {}
    pmap = {p.id: p for p in MockJAMBPassage.query.filter(
        MockJAMBPassage.id.in_(pids)).all()} if pids else {}
    items, served = [], set()
    for e in enc:
        if 'p' in e:
            p = pmap.get(e['p'])
            qs = [qmap[qid] for qid in (e.get('q') or []) if qid in qmap]
            if p and qs:
                items.append({'kind': 'passage', 'passage': p, 'questions': qs})
                served.update(q.id for q in qs)
        elif 'q' in e:
            q = qmap.get(e['q'])
            if q:
                items.append({'kind': 'question', 'q': q, **({'was': e['was']} if e.get('was') else {})})
                served.add(q.id)
    if not served:
        return None
    return items, served


def subject_items(exam, subject_id, attempt, subject=None):
    """Deterministic served paper for one subject: an ordered list of items, each
    a passage-group (passage + its questions) or a stand-alone question.

    The paper is drawn ONCE per candidate (first render) and cached on the attempt
    (``paper`` JSON); every later reload/resume and grading rebuilds it from that
    cache with cheap primary-key lookups — so a mass simultaneous start doesn't
    re-scan the whole question bank on every page load. ``subject``, if the
    caller already has it (e.g. sitting several subjects in one request),
    avoids a redundant per-subject lookup on a fresh (uncached) draw. Returns
    (items, served)."""
    cached = _rebuild_from_paper(attempt, subject_id)
    if cached is not None:
        # A Use of English paper cached short (drawn before the 60-question rule
        # was enforced, or from a thin pool) is topped up — never trimmed, so any
        # answers already given stay valid — while the attempt is still open.
        if getattr(attempt, 'status', None) != 'Submitted' and len(cached[1]) < ENGLISH_TOTAL \
                and _english_subject(exam, subject_id, subject):
            items, served = _fit_english(exam, subject_id, attempt, cached[0], cached[1], subject)
            if len(served) > len(cached[1]):
                _store_paper_subject(attempt, subject_id, items)
            return items, served
        return cached
    items, served = _draw_subject_items(exam, subject_id, attempt, subject=subject)
    if served and _english_subject(exam, subject_id, subject):
        items, served = _fit_english(exam, subject_id, attempt, items, served, subject)
    if served:
        _store_paper_subject(attempt, subject_id, items)
    return items, served


ENGLISH_TOTAL = 60   # Use of English is always 60 questions in the UTME


def _english_subject(exam, subject_id, subject=None):
    from models import db, Subject
    from utils.jamb_blueprint import norm_subject
    if subject is None:
        subject = db.session.get(Subject, subject_id)
    return bool(subject) and norm_subject(subject.name) == 'english language'


def _fit_english(exam, subject_id, attempt, items, served, subject=None):
    """Make a Use of English paper exactly 60 questions (or as many as the pool
    holds). Short → top up from the subject's unused questions: tagged
    stand-alone questions first (never another year's novel), then untagged,
    then unused passages (kept together, trimmed to the need). Long → trim
    stand-alone questions from the end, then the last passage."""
    items = list(items)
    served = set(served)
    if len(served) > ENGLISH_TOTAL:
        extra = len(served) - ENGLISH_TOTAL
        for i in range(len(items) - 1, -1, -1):
            if not extra:
                break
            it = items[i]
            if it['kind'] == 'question':
                served.discard(it['q'].id); items.pop(i); extra -= 1
        for i in range(len(items) - 1, -1, -1):
            if not extra:
                break
            it = items[i]
            if it['kind'] == 'passage':
                keep = max(0, len(it['questions']) - extra)
                for q in it['questions'][keep:]:
                    served.discard(q.id)
                extra -= len(it['questions']) - keep
                if keep:
                    items[i] = {**it, 'questions': it['questions'][:keep]}
                else:
                    items.pop(i)
        return items, served
    need = ENGLISH_TOTAL - len(served)
    if need <= 0:
        return items, served
    passages, qrows = _subject_pool(exam, subject_id)
    rng = random.Random(_seed(attempt, subject_id, 'topup'))
    novel = paper_novel(exam, qrows)

    def ok_novel(q):
        from utils.novels import fits_novel, book_of
        if not novel:
            return book_of(q) is None
        return fits_novel(q, novel)

    loose = [q for q in qrows if not q.passage_id and q.id not in served and ok_novel(q)]
    tagged = [q for q in loose if (q.section or '').strip()]
    untagged = [q for q in loose if not (q.section or '').strip()]
    rng.shuffle(tagged); rng.shuffle(untagged)
    for q in tagged + untagged:
        if need <= 0:
            break
        items.append({'kind': 'question', 'q': q}); served.add(q.id); need -= 1
    if need > 0:
        by_p = {}
        for q in qrows:
            if q.passage_id and q.id not in served:
                by_p.setdefault(q.passage_id, []).append(q)
        used_p = {it['passage'].id for it in items if it['kind'] == 'passage'}
        groups = [p for p in passages if p.id in by_p and p.id not in used_p]
        rng.shuffle(groups)
        for p in groups:
            if need <= 0:
                break
            qs = by_p[p.id][:need]
            items.append({'kind': 'passage', 'passage': p, 'questions': qs})
            served.update(q.id for q in qs); need -= len(qs)
    return items, served


def _coded_item_topic_map(subject_id):
    return dict(_memo_get(('topics', subject_id), lambda: _load_coded_item_topic_map(subject_id)))


def _load_coded_item_topic_map(subject_id):
    """``{syllabus_item_code: topic_code}`` from a subject's imported coded
    syllabus (see MockJAMBSyllabus/MockJAMBSyllabusNode), or ``{}`` if the
    subject has no coded syllabus imported yet. One query per subject per
    fresh draw — draw_paper() uses this to spread the draw evenly across
    coded topics instead of a flat random sample, backfilling from
    not-yet-coded questions so an incompletely tagged subject still fills
    its blueprint (never a smaller paper than before coding started)."""
    from models import MockJAMBSyllabus, MockJAMBSyllabusNode
    syll = MockJAMBSyllabus.query.filter_by(subject_id=subject_id).first()
    if not syll:
        return {}
    nodes = MockJAMBSyllabusNode.query.filter_by(syllabus_id=syll.id).all()
    by_id = {n.id: n for n in nodes}
    out = {}
    for n in nodes:
        if n.kind == 'item':
            parent = by_id.get(n.parent_id)
            if parent:
                out[n.code] = parent.code
    return out


def _draw_subject_items(exam, subject_id, attempt, subject=None):
    """Draw a fresh JAMB-shaped, per-candidate random paper from the subject's pool:
    for a subject with a JAMB blueprint whose questions are section-tagged, it
    samples each section to the blueprint counts (comprehension/cloze passages kept
    whole). Untagged pools or non-JAMB subjects fall back to the legacy behaviour
    (per-subject / blueprint-total cap + shuffle). Returns (items, served)."""
    from models import db, Subject
    from utils.jamb_blueprint import blueprint_for, draw_paper, JAMB_BLUEPRINT, norm_subject
    passages, qrows = _subject_pool(exam, subject_id)
    if not qrows:
        return [], set()
    if subject is None:
        subject = db.session.get(Subject, subject_id)
    if _english_subject(exam, subject_id, subject):
        qrows = _current_novel_only(exam, qrows)

    by_passage, standalone = {}, []
    for q in qrows:
        if q.passage_id:
            by_passage.setdefault(q.passage_id, []).append(q)
        else:
            standalone.append(q)

    rng = random.Random(_seed(attempt, subject_id, 'order'))

    subj_name = subject.name if subject else ''
    has_sections = any((q.section or '').strip() for q in qrows)
    item_topic_map = _coded_item_topic_map(subject_id)

    # Structured JAMB draw when the subject has a blueprint AND tagged questions.
    from utils.jamb_blueprint import imported_blueprint
    if (norm_subject(subj_name) in JAMB_BLUEPRINT or imported_blueprint(subj_name)) and has_sections:
        bp = blueprint_for(subj_name, _blueprint_override(exam, subj_name))
        passages_by_section = {}
        for p in passages:
            qs = by_passage.get(p.id)
            if qs:
                passages_by_section.setdefault(p.section or '', []).append(
                    {'passage': p, 'questions': qs})
        questions_by_section = {}
        for q in standalone:
            questions_by_section.setdefault(q.section or '', []).append(q)
        # Novel section: serve only questions from THIS mock's approved novel, so
        # each year's paper tests the correct JAMB-recommended text. Questions are
        # tagged with the novel in their ``topic``. If the mock names no novel, any
        # novel question is eligible.
        nq = questions_by_section.get('novel')
        # never mix novels from several years: the mock's named novel, else the
        # one students study now, else the most recent text in the pool.
        novel = paper_novel(exam, qrows).lower() if nq else ''
        if novel and nq:
            def _novel_match(q):
                # tolerant match: the mock's title and the question's novel tag
                # line up if either contains the other (so "The Life Changer"
                # matches "The Life Changer — Khadija Abubakar Jalli").
                from utils.myschool import same_novel
                from utils.novels import allowed
                return same_novel(novel, q.topic or '') and allowed(q, novel)
            questions_by_section['novel'] = [
                q for q in questions_by_section['novel'] if _novel_match(q)]
        items, served = draw_paper(bp, passages_by_section, questions_by_section, rng,
                                   arrange=_is_english(subj_name), item_topic_map=item_topic_map)
        if served:
            return items, served
        # blueprint drew nothing (mis-tagged) → fall through to legacy

    # Legacy fallback: passages kept whole; cap trims stand-alone. The cap is the
    # mock's own per-subject cap when set, else the subject's JAMB paper size —
    # blueprint_for() returns the subject's own total (English 60, Literature 50)
    # or the DEFAULT_BLUEPRINT (40) for every other JAMB subject that has no
    # bespoke blueprint (Commerce, Government, Economics, ...). This guarantees an
    # untagged pool never dumps the ENTIRE bank on the student.
    from utils.jamb_blueprint import blueprint_for, _draw_balanced
    passage_groups = [{'passage': p, 'questions': by_passage[p.id]}
                      for p in passages if by_passage.get(p.id)]
    cap = exam.questions_per_subject or blueprint_for(subj_name)['total'] or 0
    if norm_subject(subj_name) == 'english language':
        cap = ENGLISH_TOTAL   # never the mock's generic per-subject cap
    if cap:
        passage_q = sum(len(g['questions']) for g in passage_groups)
        rem = max(0, cap - passage_q)
        standalone = _draw_balanced(standalone, rem, rng, item_topic_map)

    items = [{'kind': 'passage', **g} for g in passage_groups] + \
            [{'kind': 'question', 'q': q} for q in standalone]
    rng.shuffle(items)
    served = set()
    for it in items:
        if it['kind'] == 'passage':
            for q in it['questions']:
                served.add(q.id)
        else:
            served.add(it['q'].id)
    return items, served


def _shuffled_options(attempt, q):
    """The four non-empty options in a per-candidate shuffled order, each as
    ``(original_letter, text)`` — the radio value stays the original letter so
    grading is unaffected by the display order."""
    opts = [(letter, text) for letter, text in q.options if text]
    from utils.jamb_blueprint import is_cloze
    if not is_cloze(q):                  # cloze options stay A, B, C, D as set
        random.Random(_seed(attempt, q.id, 'opt')).shuffle(opts)
    return opts


def sitting_payload(exam, subject_ids, attempt):
    """What the student sees, per subject: passages with their questions and
    stand-alone questions, in the candidate's shuffled order, with shuffled
    options. Correct answers are NOT included."""
    from models import db, Subject
    subjects_by_id = {s.id: s for s in Subject.query.filter(Subject.id.in_(subject_ids)).all()}
    out = []
    for sid in subject_ids:
        subject = subjects_by_id.get(sid)
        items, served = subject_items(exam, sid, attempt, subject=subject)
        groups, standalone = [], []
        for it in items:
            if it['kind'] == 'passage':
                groups.append({'passage': it['passage'],
                               'questions': [{'q': q, 'options': _shuffled_options(attempt, q)}
                                             for q in it['questions']]})
            else:
                standalone.append({'q': it['q'], 'options': _shuffled_options(attempt, it['q'])})
        out.append({'subject': subject, 'groups': groups, 'standalone': standalone,
                    'count': len(served)})
    return out


# Server-side grace after the timer before the safety net force-submits, so a
# candidate whose client is mid-flush (or briefly offline at the buzzer) still lands
# their own submission first. The client auto-submits at 0; this only catches the
# "tab was closed and never came back" case.
AUTO_SUBMIT_GRACE_SECONDS = 120


def attempt_expired(attempt, grace_seconds=AUTO_SUBMIT_GRACE_SECONDS):
    """True if this in-progress attempt is past its deadline
    (started_at + duration + grace)."""
    from datetime import datetime, timedelta
    if not attempt or attempt.submitted_at or not attempt.started_at:
        return False
    dur = attempt.duration_minutes or 120
    deadline = attempt.started_at + timedelta(minutes=dur, seconds=grace_seconds)
    # Same clock that wrote started_at (the model default is the server's
    # datetime.now) and that the sitting page's timer is computed from. The
    # school-timezone clock (timeutil.now) runs an hour ahead of a UTC server
    # in Lagos, which ended papers an hour early.
    from utils.timeutil import server_now
    return server_now() >= deadline


def async_grading_enabled():
    """Queued grading only when explicitly enabled AND a real (Redis) queue
    backs it — otherwise callers grade inline (the correct, immediate default).
    Mirrors CBT's already-proven CBT_ASYNC_GRADING (routes/cbt.py,
    docs/CBT_SCALE.md): a whole cohort submitting -- or auto-expiring on a
    single admin page load -- at the timer deadline must not grade
    synchronously on the web workers, which is exactly the moment it matters
    most under a mass simultaneous sitting."""
    import os
    from utils import jobqueue
    flag = os.environ.get('MOCKJAMB_ASYNC_GRADING', '').strip().lower()
    return flag in ('1', 'true', 'yes', 'on') and jobqueue.backend_enabled()


def queue_grading(attempt):
    """Mark ``attempt`` as submitting and enqueue its grading, instead of
    grading inline. Commits. Caller has already established the attempt isn't
    already Submitted/Submitting."""
    from models import db
    from utils import jobqueue
    attempt.status = 'Submitting'
    attempt.submitted_at = timeutil.now()
    db.session.commit()
    jobqueue.enqueue('mockjamb_grade', {'attempt_id': attempt.id})


def auto_submit_expired(exam=None, student=None, grace_seconds=AUTO_SUBMIT_GRACE_SECONDS):
    """Server-side safety net: grade (or queue the grading of) any in-progress
    attempt whose time has fully elapsed but that was never submitted (e.g. the
    student closed the tab so the client-side auto-submit never fired). Scoped
    to one exam and/or one student when given. Idempotent — only touches
    attempts with no ``submitted_at`` that are past the deadline (queuing sets
    ``submitted_at`` immediately, so a queued attempt is never re-matched by a
    later call). Returns the number graded/queued. Never raises (best-effort)."""
    from models import db, MockJAMBAttempt
    q = MockJAMBAttempt.query.filter(MockJAMBAttempt.submitted_at.is_(None))
    if exam is not None:
        q = q.filter(MockJAMBAttempt.mock_exam_id == exam.id)
    if student is not None:
        q = q.filter(MockJAMBAttempt.student_id == student.id)
    async_on = async_grading_enabled()
    graded = 0
    for att in q.all():
        if not attempt_expired(att, grace_seconds):
            continue
        try:
            if async_on:
                queue_grading(att)
            else:
                grade_attempt(att)      # commits; marks submitted + writes the result
            graded += 1
        except Exception:
            db.session.rollback()
    return graded


def grade_attempt(attempt):
    """Grade a submitted attempt over the served subset only (blanks = 0): scale
    each subject to /100, total /400, and upsert the MockJAMBResult so analytics
    see it. Returns a list of ``(subject_name, scaled_score)``."""
    from datetime import datetime
    from models import db, MockJAMBQuestion, MockJAMBResult, Subject
    exam = attempt.exam
    student = attempt.student
    subject_ids = subject_ids_for_attempt(exam, student, attempt)

    from utils.mock_running import answer_for
    ans = {a.question_id: a for a in attempt.answers}
    per = []
    for sid in subject_ids:
        items, served = subject_items(exam, sid, attempt)
        # A question swapped in for a reported one: an answer to the old one,
        # given from a page opened before the swap, counts in its place.
        was = {it['q'].id: it.get('was') for it in items if it['kind'] == 'question' and it.get('was')}
        qs = (MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(served)).all()
              if served else [])
        total_marks = sum((q.marks or 1) for q in qs)
        earned = sum((q.marks or 1) for q in qs
                     if (a := answer_for(attempt, ans, q.id, was.get(q.id))) is not None and a.is_correct)
        scaled = round(earned / total_marks * 100) if total_marks else 0
        per.append((db.session.get(Subject, sid).name, scaled))

    total = min(400, sum(s for _n, s in per))

    result = MockJAMBResult.query.filter_by(
        student_id=student.id, mock_exam_id=exam.id).first()
    if not result:
        result = MockJAMBResult(student_id=student.id, mock_exam_id=exam.id, total_score=0)
        db.session.add(result)
    result.total_score = total
    for i in range(4):
        name, score = (per[i] if i < len(per) else (None, None))
        setattr(result, f'subject{i + 1}', name)
        setattr(result, f'subject{i + 1}_score', score)

    attempt.total_score = total
    attempt.status = 'Submitted'
    attempt.submitted_at = timeutil.now()
    db.session.commit()
    return per
