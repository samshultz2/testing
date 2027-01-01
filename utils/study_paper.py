"""Full JAMB-style practice papers students sit on their own from the study
page ("Practice paper"), plus "Fix your mock" from a school mock.

Kept apart from school mocks on purpose: a practice paper lives in
``study_papers`` and its answers go to ``study_answers`` (mode 'paper'), which
no school page reads. The paper is drawn with the same JAMB blueprint as a
school mock (same sections, English 60, one recommended novel), using a
stand-in exam that has no school settings. School mock results are only ever
READ here (Fix your mock), never written.
"""
import json
import random
from types import SimpleNamespace

MINUTES_PER_SUBJECT = 30          # a short paper (fewer than four subjects): 30 minutes each
PAPER_SUBJECTS = 4                # the UTME: Use of English plus three subjects ...
FULL_MINUTES = 120                # ... in 2 hours, all on one clock
PACE_SECONDS = 40                 # 180 questions in 2 hours: 40 seconds a question
SLOW_SECONDS = 60                 # a topic averaging this long is "slow"
# Shorter papers: the same four subjects, still out of 400 (each subject out
# of 100), drawn from topics the student has studied, never-seen questions
# first. The full paper is unchanged.
#   quick: 35 minutes, 56 questions (Use of English 20, 12 each other subject)
#   half:  1 hour, 90 questions (Use of English 30, 20 each), JAMB's own pace
SHORT_PAPERS = {
    'quick': {'minutes': 35, 'english': 20, 'other': 12, 'use': 'A quick daily check'},
    'half': {'minutes': 60, 'english': 30, 'other': 20, 'use': 'A steadier check, about once a week'},
}
QUICK_KIND = 'quick'
QUICK_MINUTES = SHORT_PAPERS['quick']['minutes']
QUICK_ENGLISH = SHORT_PAPERS['quick']['english']
QUICK_OTHER = SHORT_PAPERS['quick']['other']


# Each kind of paper looks different everywhere it appears (start page,
# the sitting screen, results, history), so a student can't sit the wrong one.
LOOK = {
    'full': {'name': 'Full UTME paper', 'color': '#4f46e5', 'fa': 'fa-graduation-cap', 'ion': 'school-outline'},
    'half': {'name': '1-hour paper', 'color': '#0d9488', 'fa': 'fa-hourglass-half', 'ion': 'hourglass-outline'},
    'quick': {'name': '35-minute paper', 'color': '#d97706', 'fa': 'fa-stopwatch', 'ion': 'stopwatch-outline'},
}
WEAK_PCT = 50          # a topic under this share right is one to work on


def look(paper):
    """{kind, name, color, fa, ion, tag} for a paper."""
    k = kind_of(paper) or 'full'
    out = dict(LOOK[k], kind=k)
    n = len(subject_id_list(paper))
    if k == 'full':
        if n < PAPER_SUBJECTS:
            out['name'] = 'Practice paper · %d subject%s' % (n, '' if n == 1 else 's')
        mins = paper.duration_minutes or FULL_MINUTES
        out['tag'] = '%s · %s' % ('2 hours' if mins == 120 else '%d min' % mins,
                                  '180 questions' if n >= PAPER_SUBJECTS else 'JAMB sections')
    else:
        sz = SHORT_PAPERS[k]
        out['tag'] = '%s · %d questions' % ('1 hour' if sz['minutes'] == 60 else '%d min' % sz['minutes'],
                                             sz['english'] + 3 * sz['other'])
    return out


def short_papers():
    """The short papers for the start page, shortest first."""
    return [dict(v, kind=k, questions=v['english'] + 3 * v['other'], **{x: LOOK[k][x] for x in ('name', 'color', 'fa', 'ion')})
            for k, v in
            sorted(SHORT_PAPERS.items(), key=lambda kv: kv[1]['minutes'])]


def minutes_for(n_subjects):
    """The UTME's timing: four subjects share 2 hours; a shorter practice
    paper keeps the same pace (30 minutes a subject)."""
    return FULL_MINUTES if n_subjects >= PAPER_SUBJECTS else MINUTES_PER_SUBJECT * n_subjects


def english_id(subjects):
    """The Use of English subject among ``subjects`` (dicts with id and name), or None."""
    from utils.jamb_blueprint import norm_subject
    for s in subjects:
        if norm_subject(s.get('name') or '') == 'english language':
            return s['id']
    return None


def _stand_in_exam():
    """What the shared paper draw needs from an exam: the bank (no own
    questions), JAMB questions only, JAMB's default section counts, and the
    novel students are studying now (the one on their study page: staff's
    choice, else JAMB's text for the coming UTME), so the reading-text
    questions come from that book, including the school's own practice
    questions on it."""
    try:
        from utils import study
        novel = study.current_novel() or None
    except Exception:
        novel = None
    return SimpleNamespace(id=0, blueprint=None, novel_title=novel, extra_bodies=None,
                           questions_per_subject=None, _owns_questions_cache=False)


def choosable_subjects(student):
    """Subjects with JAMB-usable questions, the student's JAMB subjects first."""
    from utils import study
    return study.subjects_for(student)


def default_subject_ids(student):
    from utils import study
    ids = [s['id'] for s in study.daily_subjects(student)]
    return _english_first(ids, english_id(choosable_subjects(student)))[:PAPER_SUBJECTS]


def _english_first(ids, eng):
    """Use of English is compulsory in the UTME: always in, always first."""
    if not eng:
        return list(ids)
    return [eng] + [i for i in ids if i != eng]


def in_progress(student):
    from models import StudyPaper
    return (StudyPaper.query.filter_by(student_id=student.id, status='In progress')
            .order_by(StudyPaper.id.desc()).first())


def history(student, limit=10, scored=False):
    """Marked papers, newest first; every paper is kept (limit=None for all).
    scored=True leaves out papers that scored nothing at all (left empty), for
    the staff activity page."""
    from models import StudyPaper
    q = StudyPaper.query.filter_by(student_id=student.id, status='Submitted')
    if scored:
        q = q.filter(StudyPaper.total_score > 0)
    q = q.order_by(StudyPaper.submitted_at.desc())
    return q.limit(limit).all() if limit else q.all()


def subject_id_list(paper):
    return [int(x) for x in (paper.subject_ids or '').split(',') if x.strip().isdigit()]


def kind_of(paper):
    """'quick' or 'half' for a short paper, '' for the full one."""
    from utils.mock_jamb_sitting import _load_paper
    k = _load_paper(paper).get('_kind')
    return k if k in SHORT_PAPERS else ''


def is_quick(paper):
    """Any short paper (drawn by these rules, never as a full paper)."""
    return bool(kind_of(paper))


def short_minutes(paper):
    k = kind_of(paper)
    return SHORT_PAPERS[k]['minutes'] if k else None


def quick_count(sid, eng, kind=QUICK_KIND):
    size = SHORT_PAPERS[kind]
    return size['english'] if sid == eng else size['other']


def _seen_history(student, subject_id):
    """{question_id: (times answered, times right, last answered, right last time)}
    over all time, plus questions served in earlier papers and school mocks
    (seen even if left blank)."""
    from models import db, StudyAnswer, StudyPaper, MockJAMBAttempt, MockJAMBAnswer
    from utils.mock_jamb_sitting import _load_paper
    out = {}
    rows = (db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id == subject_id)
            .order_by(StudyAnswer.id).all())
    for qid, ok, at in rows:
        n, r, _last, _ok = out.get(qid, (0, 0, None, False))
        out[qid] = (n + 1, r + (1 if ok else 0), at, bool(ok))
    for p in StudyPaper.query.filter_by(student_id=student.id).with_entities(StudyPaper.paper, StudyPaper.started_at).all():
        for e in (_load_paper(p).get(str(subject_id)) or []):
            for qid in ([e['q']] if isinstance(e.get('q'), int) else (e.get('q') or [])):
                out.setdefault(qid, (1, 0, p.started_at, False))
    try:
        for qid, ok, at in (db.session.query(MockJAMBAnswer.question_id, MockJAMBAnswer.is_correct, MockJAMBAttempt.started_at)
                            .join(MockJAMBAttempt, MockJAMBAttempt.id == MockJAMBAnswer.attempt_id)
                            .filter(MockJAMBAttempt.student_id == student.id).all()):
            if qid not in out:
                out[qid] = (1, 1 if ok else 0, at, bool(ok))
    except Exception:
        db.session.rollback()
    return out


def _spread(rows, rng):
    """Shuffle, then take topics in turn so one topic can't fill the paper."""
    by = {}
    for q in rows:
        by.setdefault(q.syllabus_item_code or (q.topic or '').strip().lower(), []).append(q)
    groups = list(by.values())
    for g in groups:
        rng.shuffle(g)
    rng.shuffle(groups)
    out = []
    while any(groups):
        for g in groups:
            if g:
                out.append(g.pop())
    return out


def _seen_key(seen, rng):
    """Seen questions, least likely to be remembered first: got wrong last
    time, fewest times right, fewest tries, longest ago."""
    def key(q):
        t, right, last, ok_last = seen[q.id]
        return (ok_last, right, t, last.timestamp() if last else 0, rng.random())
    return key


def _fresh_order(qs, studied, seen, rng):
    """Order for picking: never seen from studied topics (topics in turn), then
    seen ones from studied topics, then never seen from other topics, then the
    rest seen."""
    out = []
    for inside in (True, False):
        part = [q for q in qs if (q.id in studied) == inside]
        out += _spread([q for q in part if q.id not in seen], rng)
        out += sorted([q for q in part if q.id in seen], key=_seen_key(seen, rng))
    return out


def _quick_pool(subject_id, passages=False):
    from models import MockJAMBQuestion as Q
    from utils import study
    q = study.usable(subject_id).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'),
                                        Q.option_a.isnot(None), Q.option_b.isnot(None))
    if not passages:
        q = q.filter(Q.passage_id.is_(None))
    return q.all()


def _quick_draw(student, subject_id, n, rng):
    """n stand-alone objective questions for one subject:
    1. never seen, from topics the student has studied (topics in turn);
    2. if short, questions seen before from those topics: ones they got wrong
       before ones they got right, fewest tries and longest ago first (a
       remembered answer mustn't lift the score);
    3. only if those topics are still too small, never-seen questions from the
       rest of the subject, then the rest of the subject's seen questions."""
    from utils import study_review
    rows = _quick_pool(subject_id)
    order = _fresh_order(rows, study_review.studied_ids(student, subject_id),
                         _seen_history(student, subject_id), rng)
    pick = order[:n]
    rng.shuffle(pick)
    return [{'kind': 'question', 'q': q} for q in pick]


def _scaled(sections, n, rng):
    """{section: count} for an n-question paper with the same share of each
    section as the full one (largest remainder; ties go either way)."""
    full = sum(x['count'] for x in sections) or 1
    raw = [(x['section'], x['count'] * n / full) for x in sections if x['count']]
    out = {k: int(v) for k, v in raw}
    left = n - sum(out.values())
    for k, _v in sorted(raw, key=lambda kv: (-(kv[1] - int(kv[1])), rng.random()))[:left]:
        out[k] += 1
    return out


def _quick_english(student, subject_id, n, rng):
    """Use of English drawn the way JAMB sets it, smaller: each section keeps its
    share of the 60, in JAMB's order. At 20: a comprehension passage with 2 of
    its questions, 3 blanks of a cloze passage, 3 on the reading text, 2 each
    of sentence interpretation, antonyms and synonyms, 3 grammar, 3 oral forms.
    At 30: 5 cloze blanks, 5 reading text, 5 grammar, one of each oral form,
    2 or 3 of the rest. Within each
    section the same rule as the other subjects: never-seen questions from
    studied topics first."""
    from models import MockJAMBPassage
    from utils import study_review
    from utils.jamb_blueprint import blueprint_for, canon_section
    from utils.mock_jamb_sitting import _current_novel_only
    from models import Subject, db
    subject = db.session.get(Subject, subject_id)
    bp = blueprint_for(subject.name if subject else 'English Language')['sections']
    want = _scaled(bp, n, rng)
    rows = _current_novel_only(_stand_in_exam(), _quick_pool(subject_id, passages=True))
    studied = study_review.studied_ids(student, subject_id)
    seen = _seen_history(student, subject_id)
    by_passage, by_section = {}, {}
    for q in rows:
        if q.passage_id:
            by_passage.setdefault(q.passage_id, []).append(q)
        else:
            by_section.setdefault(canon_section(q.section or ''), []).append(q)
    pmap = {p.id: p for p in MockJAMBPassage.query.filter(MockJAMBPassage.id.in_(list(by_passage) or [-1])).all()}
    used, items = set(), []

    def fresh_score(qs):                      # a passage: how new it is to the student
        return (sum(1 for q in qs if q.id not in seen), sum(1 for q in qs if q.id in studied), rng.random())

    for sec in bp:
        k = want.get(sec['section'], 0)
        if not k:
            continue
        if sec['passage']:
            groups = [(pmap[pid], sorted(qs, key=lambda q: q.id)) for pid, qs in by_passage.items()
                      if pid in pmap and canon_section(pmap[pid].section or '') == sec['section'] and pid not in used]
            if not groups:
                continue
            p, qs = max(groups, key=lambda g: fresh_score(g[1]))
            used.add(p.id)
            if sec['section'] == 'cloze':
                take = qs[:k]                 # the first blanks, in order
            else:
                take = sorted(_fresh_order(qs, studied, seen, rng)[:k], key=lambda q: q.id)
            items.append({'kind': 'passage', 'passage': p, 'questions': take})
        else:
            pool = [q for q in by_section.get(sec['section'], []) if q.id not in used]
            for q in _fresh_order(pool, studied, seen, rng)[:k]:
                used.add(q.id)
                items.append({'kind': 'question', 'q': q})
    have = sum(len(it['questions']) if it['kind'] == 'passage' else 1 for it in items)
    if have < n:                              # a thin section: top up from the other stand-alone questions
        rest = [q for qs in by_section.values() for q in qs if q.id not in used]
        for q in _fresh_order(rest, studied, seen, rng)[:n - have]:
            items.append({'kind': 'question', 'q': q})
    return items


def start_quick(student, subject_ids, kind=QUICK_KIND, status='In progress'):
    """Open a short paper (SHORT_PAPERS[kind]): four subjects, English and
    each other subject at that paper's size."""
    if kind not in SHORT_PAPERS:
        return None
    from models import db, StudyPaper, Subject, local_now
    from utils.mock_jamb_sitting import _store_paper_subject
    cur = in_progress(student) if status == 'In progress' else None
    if cur is not None:
        return cur
    ok = {s.id for s in Subject.query.filter(Subject.id.in_(subject_ids or [-1])).all()}
    sids = []
    for sid in subject_ids:
        if sid in ok and sid not in sids:
            sids.append(sid)
    eng = english_id(choosable_subjects(student))
    if eng and eng in ok:
        sids = _english_first(sids, eng)
    sids = sids[:PAPER_SUBJECTS]
    if not sids:
        return None
    paper = StudyPaper(student_id=student.id, subject_ids=','.join(map(str, sids)),
                       duration_minutes=SHORT_PAPERS[kind]['minutes'], status=status, answers='{}',
                       started_at=local_now(), paper=json.dumps({'_kind': kind}))
    db.session.add(paper)
    db.session.flush()
    rng = random.Random('quick-%s' % paper.id)
    served_any = False
    for sid in sids:
        draw = _quick_english if sid == eng else _quick_draw
        items = draw(student, sid, quick_count(sid, eng, kind), rng)
        if items:
            _store_paper_subject(paper, sid, items)
            served_any = True
    if not served_any:
        db.session.rollback()
        return None
    db.session.commit()
    return paper


def start(student, subject_ids, status='In progress'):
    """Open a new practice paper (or return the one still in progress)."""
    from models import db, StudyPaper, Subject, local_now
    from utils.mock_jamb_sitting import subject_items
    cur = in_progress(student) if status == 'In progress' else None
    if cur is not None:
        return cur
    ok = {s.id for s in Subject.query.filter(Subject.id.in_(subject_ids or [-1])).all()}
    sids = []
    for sid in subject_ids:
        if sid in ok and sid not in sids:
            sids.append(sid)
    eng = english_id(choosable_subjects(student))
    if eng and eng in ok:
        sids = _english_first(sids, eng)
    sids = sids[:PAPER_SUBJECTS]
    if not sids:
        return None
    paper = StudyPaper(student_id=student.id, subject_ids=','.join(map(str, sids)),
                       duration_minutes=minutes_for(len(sids)), status=status, answers='{}',
                       started_at=local_now())
    db.session.add(paper)
    db.session.flush()                       # an id to seed the draw
    exam = _stand_in_exam()
    served_any = False
    for sid in sids:
        _items, served = subject_items(exam, sid, paper)
        served_any = served_any or bool(served)
    if not served_any:
        db.session.rollback()
        return None
    db.session.commit()
    return paper


def _items(paper, sid):
    from utils.mock_jamb_sitting import subject_items, _rebuild_from_paper
    if is_quick(paper):                  # never topped up or re-drawn as a full paper
        return _rebuild_from_paper(paper, sid) or ([], set())
    return subject_items(_stand_in_exam(), sid, paper)


def answers_of(paper):
    try:
        d = json.loads(paper.answers or '{}')
        return {int(k): v for k, v in d.items() if v} if isinstance(d, dict) else {}
    except (ValueError, TypeError):
        return {}


def served_ids(paper):
    out = set()
    for sid in subject_id_list(paper):
        out |= _items(paper, sid)[1]
    return out


def seconds_left(paper, now=None):
    from models import local_now
    if paper.status == DOWNLOADED:              # its clock starts when it is sat
        return (paper.duration_minutes or 120) * 60
    now = now or local_now()
    end = paper.started_at.timestamp() + (paper.duration_minutes or 120) * 60
    return max(0, int(end - now.timestamp()))


def payload(paper):
    """The paper as the sitting page needs it, per subject (no answer keys)."""
    from models import Subject
    from utils.mathtext import question_html
    from utils.jamb_blueprint import is_cloze
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(subject_id_list(paper) or [-1])).all()}
    out = []
    for sid in subject_id_list(paper):
        items, _served = _items(paper, sid)
        rng = random.Random('%s-%s' % (paper.id, sid))
        groups = []
        for it in items:
            qs = it['questions'] if it['kind'] == 'passage' else [it['q']]
            g = {'questions': []}
            if it['kind'] == 'passage':
                p = it['passage']
                g['passage'] = {'title': p.title or p.kind_label, 'html': str(question_html(p.body)),
                                'image': p.image_url or ''}
            for q in qs:
                opts = [[L, str(question_html(v))] for L, v in q.options if v]
                if not is_cloze(q):          # cloze options stay A, B, C, D as set
                    rng.shuffle(opts)
                g['questions'].append({'id': q.id, 'html': str(question_html(q.question_text)),
                                       'image': q.image_url or '', 'options': opts})
            groups.append(g)
        out.append({'id': sid, 'name': names.get(sid, ''), 'groups': groups,
                    'count': sum(len(g['questions']) for g in groups)})
    return out


def save_answers(paper, given):
    """Merge answers from the sitting page (only for questions on this paper)."""
    if paper.status != 'In progress' or not isinstance(given, dict):
        return answers_of(paper)
    served = served_ids(paper)
    cur = answers_of(paper)
    for k, v in given.items():
        try:
            qid = int(k)
        except (TypeError, ValueError):
            continue
        if qid not in served:
            continue
        letter = (str(v or '').strip().upper()[:1]) or None
        if letter and letter in 'ABCDE':
            cur[qid] = letter
        else:
            cur.pop(qid, None)
    paper.answers = json.dumps({str(k): v for k, v in cur.items()})
    return cur


def times_of(paper):
    from models import db, StudyPaperTime
    row = db.session.get(StudyPaperTime, paper.id)
    try:
        d = json.loads(row.data) if row is not None else {}
        return {int(k): int(v) for k, v in d.items() if not str(k).startswith('_')} if isinstance(d, dict) else {}
    except (ValueError, TypeError):
        return {}


def save_times(paper, given):
    """Merge seconds-per-question from the sitting page. The page sends its
    running totals, so the larger figure wins (a resend never adds twice)."""
    from models import db, StudyPaperTime
    if paper.status != 'In progress' or not isinstance(given, dict) or not given:
        return
    served = served_ids(paper)
    cur = times_of(paper)
    for k, v in given.items():
        try:
            qid, sec = int(k), int(float(v))
        except (TypeError, ValueError):
            continue
        if qid in served and 0 < sec <= 3 * 3600:
            cur[qid] = max(cur.get(qid, 0), sec)
    row, d = _time_row(paper)
    d.update({str(k): v for k, v in cur.items()})
    row.data = json.dumps(d)


def timing(paper):
    """Where the time went: per subject and per topic, seconds a question
    against JAMB's pace (40 s), the slowest topics and the slowest
    questions. None when no times were recorded (an older paper)."""
    from models import Subject, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps, label, NOT_CODED
    from utils.mathtext import strip_underline
    secs = times_of(paper)
    if not secs:
        return None
    ans = answers_of(paper)
    sids = subject_id_list(paper)
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(sids or [-1])).all()}
    maps, coded = label_maps(set(sids))
    qs = Q.query.filter(Q.id.in_(list(secs) or [-1])).all()
    subj, topics, slow_q = {}, {}, []
    for q in qs:
        t = secs.get(q.id, 0)
        ok = ans.get(q.id) == (q.correct_option or '').upper()
        a = subj.setdefault(q.subject_id, [0, 0])
        a[0] += t; a[1] += 1
        top, _s = label(q.subject_id, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
        if not top or top == NOT_CODED:
            top = (q.section or '').replace('_', ' ').capitalize() or 'Other'
        b = topics.setdefault((q.subject_id, top), [0, 0, 0])
        b[0] += t; b[1] += 1; b[2] += 1 if ok else 0
        slow_q.append({'id': q.id, 'subject': names.get(q.subject_id, ''), 'seconds': t, 'ok': ok,
                       'text': strip_underline(q.question_text or '')[:140]})
    per = []
    for sid in sids:
        if sid in subj:
            tot, n = subj[sid]
            per.append({'subject_id': sid, 'name': names.get(sid, ''), 'seconds': tot, 'questions': n,
                        'average': round(tot / n) if n else 0})
    tops = [{'subject_id': sid, 'subject': names.get(sid, ''), 'topic': top, 'average': round(t / n), 'questions': n, 'right': r}
            for (sid, top), (t, n, r) in topics.items() if n >= 2]
    slow = sorted([x for x in tops if x['average'] >= SLOW_SECONDS], key=lambda x: -x['average'])[:6]
    total = sum(x['seconds'] for x in per)
    n_all = sum(x['questions'] for x in per)
    return {'subjects': per, 'slow_topics': slow, 'pace': PACE_SECONDS,
            'average': round(total / n_all) if n_all else 0, 'seconds': total,
            'slow_questions': sorted(slow_q, key=lambda x: -x['seconds'])[:5]}


def submit(paper):
    """Mark the paper: each subject out of 100 (blanks are wrong), total out of
    100 per subject taken. Answered questions also count as study answers
    (they feed weak topics, reviews and the projected score)."""
    from models import db, MockJAMBQuestion as Q, StudyAnswer, local_now
    if paper.status == 'Submitted':
        return json.loads(paper.scores or '[]')
    ans = answers_of(paper)
    from models import Subject
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(subject_id_list(paper) or [-1])).all()}
    per = []
    now = local_now()
    for sid in subject_id_list(paper):
        _items_, served = _items(paper, sid)
        qs = Q.query.filter(Q.id.in_(served or {-1})).all()
        right = 0
        for q in qs:
            sel = ans.get(q.id)
            ok = bool(sel) and sel == (q.correct_option or '').upper()
            right += 1 if ok else 0
            if sel:
                db.session.add(StudyAnswer(student_id=paper.student_id, question_id=q.id, subject_id=sid,
                                           selected=sel, is_correct=ok, mode='paper', created_at=now))
        total = len(qs)
        per.append({'subject_id': sid, 'name': names.get(sid, ''), 'correct': right, 'total': total,
                    'answered': sum(1 for q in qs if ans.get(q.id)),
                    'score': round(100 * right / total) if total else 0,
                    'topics': _topic_scores(sid, qs, ans)})
    paper.scores = json.dumps(per)
    paper.total_score = sum(p['score'] for p in per)
    paper.status = 'Submitted'
    paper.submitted_at = now
    db.session.commit()
    return per


def _topic_scores(sid, qs, ans):
    """[{topic, right, total, pct}] for one subject of a paper, weakest first
    (a blank counts as wrong). Topics are named as the student sees them."""
    from utils.coded_topics import label_maps, label, NOT_CODED
    maps, coded = label_maps({sid})
    tops = {}
    for q in qs:
        try:
            t, _s = label(sid, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
        except Exception:
            t = q.topic
        if not t or t == NOT_CODED:
            t = (q.section or '').replace('_', ' ').capitalize() or (q.topic or 'Other')
        r = tops.setdefault(t, [0, 0])
        r[0] += 1 if ans.get(q.id) and ans.get(q.id) == (q.correct_option or '').upper() else 0
        r[1] += 1
    rows = [{'topic': t, 'right': r, 'total': n, 'pct': round(100 * r / n)} for t, (r, n) in tops.items()]
    return sorted(rows, key=lambda x: (x['pct'], -x['total'], x['topic'].lower()))


def topic_scores(paper):
    """Per subject topic scores for a marked paper; older papers (marked
    before topic scores were kept) are worked out once and saved."""
    from models import db, MockJAMBQuestion as Q
    per = scores_of(paper)
    if per and all('topics' in x for x in per):
        return per
    ans = answers_of(paper)
    for x in per:
        _i, served = _items(paper, x['subject_id'])
        x['topics'] = _topic_scores(x['subject_id'], Q.query.filter(Q.id.in_(served or {-1})).all(), ans)
    try:
        paper.scores = json.dumps(per)
        db.session.commit()
    except Exception:
        db.session.rollback()
    return per


def summary(paper, weak_limit=5):
    """A marked paper for history lists and the staff activity page: its look,
    total, each subject's score and the topics to work on."""
    per = topic_scores(paper)
    lk = look(paper)
    return {'id': paper.id, 'kind': lk['kind'], 'name': lk['name'], 'tag': lk['tag'], 'color': lk['color'],
            'fa': lk['fa'], 'ion': lk['ion'], 'total': paper.total_score, 'out_of': 100 * len(per),
            'submitted_at': paper.submitted_at,
            'subjects': [{'name': x['name'], 'score': x['score'], 'correct': x['correct'], 'total': x['total'],
                          'weak': [t for t in x.get('topics') or [] if t['pct'] < WEAK_PCT][:weak_limit]}
                         for x in per]}


def scores_of(paper):
    try:
        return json.loads(paper.scores or '[]')
    except ValueError:
        return []


def review(paper):
    """Per subject: every question with the student's answer, the key and any
    explanation (for the results page)."""
    from models import Subject
    from utils.mathtext import question_html
    ans = answers_of(paper)
    flags, first = marks_of(paper)
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_(subject_id_list(paper) or [-1])).all()}
    out = []
    for sid in subject_id_list(paper):
        items, _served = _items(paper, sid)
        rows = []
        for it in items:
            for q in (it['questions'] if it['kind'] == 'passage' else [it['q']]):
                key = (q.correct_option or '').upper()
                opts = {L: str(question_html(v)) for L, v in q.options if v}
                rows.append({'id': q.id, 'html': str(question_html(q.question_text)), 'image': q.image_url or '',
                             'mine': ans.get(q.id), 'key': key, 'ok': ans.get(q.id) == key,
                             'mine_text': opts.get(ans.get(q.id) or '', ''), 'key_text': opts.get(key, ''),
                             'passage': (it['passage'].title or it['passage'].kind_label) if it['kind'] == 'passage' else '',
                             'explain': str(question_html(q.explanation)) if q.explanation else '',
                             'unsure': q.id in flags, 'changed': _changed(first.get(q.id), ans.get(q.id), key),
                             '_q': q})
        from utils.note_jump import notes_topics
        nt = notes_topics([r.pop('_q') for r in rows])
        for r in rows:
            r['notes_topic'] = nt.get(r['id'], '')
            r['subject_id'] = sid
        out.append({'id': sid, 'name': names.get(sid, ''), 'rows': rows})
    return out


def wrong_ids(paper):
    ans = answers_of(paper)
    from models import MockJAMBQuestion as Q
    ids = served_ids(paper)
    return [q.id for q in Q.query.filter(Q.id.in_(ids or {-1})).order_by(Q.subject_id, Q.id).all()
            if ans.get(q.id) != (q.correct_option or '').upper()]


# ---- Fix your mock (reads school mock answers; never writes them) ----------
def mock_fix(student):
    """The student's latest submitted school Mock JAMB: the bank questions they
    got wrong there and haven't since got right while studying."""
    from models import db, MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion as Q, StudyAnswer
    att = (MockJAMBAttempt.query.filter_by(student_id=student.id, status='Submitted')
           .order_by(MockJAMBAttempt.submitted_at.desc()).first())
    if att is None:
        return None
    from utils.study import not_reported
    held = not_reported(Q)
    wq = (db.session.query(MockJAMBAnswer.question_id)
          .join(Q, Q.id == MockJAMBAnswer.question_id)
          .filter(MockJAMBAnswer.attempt_id == att.id, MockJAMBAnswer.is_correct.isnot(True),
                  Q.mock_exam_id.is_(None), Q.needs_image.isnot(True)))
    wrong = [qid for (qid,) in (wq.filter(held) if held is not None else wq).all()]
    if not wrong:
        return {'attempt': att, 'name': att.exam.name if att.exam else 'School mock', 'total': 0, 'left': []}
    fixed = set()
    since = att.submitted_at
    latest = {}
    for qid, ok, at in (db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.created_at)
                        .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(wrong))
                        .order_by(StudyAnswer.id).all()):
        if since is None or (at and at >= since):
            latest[qid] = ok
    fixed = {q for q, ok in latest.items() if ok}
    left = [q for q in wrong if q not in fixed]
    return {'attempt': att, 'name': att.exam.name if att.exam else 'School mock', 'total': len(wrong), 'left': left}


def mock_wrong_ids(student, subject_id=None):
    """Bank questions still wrong from the latest school mock (for the Daily mix)."""
    f = mock_fix(student)
    if not f or not f['left']:
        return []
    if subject_id is None:
        return list(f['left'])
    from models import MockJAMBQuestion as Q
    return [i for (i,) in Q.query.with_entities(Q.id).filter(Q.id.in_(f['left']), Q.subject_id == subject_id).all()]


# ---- unsure flags and first answers ----------------------------------------
# Kept with the seconds per question (StudyPaperTime.data) under '_flag' (the
# questions flagged as unsure) and '_first' (the first answer given to each).
DOWNLOADED = 'Downloaded'          # drawn for the phone, not sat yet
MAX_DOWNLOADED = 3


def _time_row(paper):
    from models import db, StudyPaperTime
    row = db.session.get(StudyPaperTime, paper.id)
    if row is None:
        row = StudyPaperTime(paper_id=paper.id, data='{}')
        db.session.add(row)
    try:
        d = json.loads(row.data or '{}')
    except ValueError:
        d = {}
    return row, d if isinstance(d, dict) else {}


def marks_of(paper):
    """(set of flagged question ids, {question id: first answer})."""
    from models import db, StudyPaperTime
    row = db.session.get(StudyPaperTime, paper.id)
    try:
        d = json.loads(row.data) if row is not None else {}
    except ValueError:
        d = {}
    flags, first = set(), {}
    for x in (d.get('_flag') or []) if isinstance(d, dict) else []:
        try:
            flags.add(int(x))
        except (TypeError, ValueError):
            pass
    for k, v in ((d.get('_first') or {}) if isinstance(d, dict) else {}).items():
        try:
            first[int(k)] = str(v)[:1]
        except (TypeError, ValueError):
            pass
    return flags, first


def save_marks(paper, flags=None, first=None, answers=None):
    """Merge the sitting page's unsure flags (its whole set: dict id -> bool)
    and first answers (first one kept). Answers sent without a first answer
    count as first if none is known yet (older apps)."""
    if paper.status != 'In progress':
        return
    if not isinstance(flags, dict) and not first and not answers:
        return
    served = served_ids(paper)
    row, d = _time_row(paper)
    if isinstance(flags, dict):
        keep = set()
        for k, v in flags.items():
            try:
                qid = int(k)
            except (TypeError, ValueError):
                continue
            if v and qid in served:
                keep.add(qid)
        d['_flag'] = sorted(keep)
    cur = dict(d.get('_first') or {})
    for src in (first, answers):
        for k, v in (src or {}).items() if isinstance(src, dict) else []:
            try:
                qid = int(k)
            except (TypeError, ValueError):
                continue
            letter = str(v or '').strip().upper()[:1]
            if qid in served and letter and letter in 'ABCDE' and str(qid) not in cur:
                cur[str(qid)] = letter
    d['_first'] = cur
    row.data = json.dumps(d)


def _changed(first, final, key):
    """'rw' right changed to wrong, 'wr' wrong changed to right, else None."""
    if not first or not final or first == final or not key:
        return None
    if first == key:
        return 'rw'
    if final == key:
        return 'wr'
    return None


def habits(paper):
    """Right but unsure (lucky guesses: tomorrow's mistakes), wrong and
    unsure, and changed answers, for a marked paper."""
    from models import MockJAMBQuestion as Q
    flags, first = marks_of(paper)
    ans = answers_of(paper)
    out = {'unsure_right': [], 'unsure_wrong': [], 'right_to_wrong': [], 'wrong_to_right': []}
    ids = served_ids(paper)
    for q in Q.query.filter(Q.id.in_(ids or {-1})).order_by(Q.subject_id, Q.id).all():
        key = (q.correct_option or '').upper()
        ok = ans.get(q.id) == key
        if q.id in flags:
            out['unsure_right' if ok else 'unsure_wrong'].append(q.id)
        c = _changed(first.get(q.id), ans.get(q.id), key)
        if c == 'rw':
            out['right_to_wrong'].append(q.id)
        elif c == 'wr':
            out['wrong_to_right'].append(q.id)
    out['counts'] = {k: len(v) for k, v in out.items()}
    out['tracked'] = bool(flags or first)
    return out


# ---- practice the weak topics of a paper ------------------------------------
WEAK_SET = 20


def _topic_name(sid, q, maps, coded):
    from utils.coded_topics import label, NOT_CODED
    try:
        t, _s = label(sid, q.syllabus_item_code, q.topic, q.subtopic, maps, coded)
    except Exception:
        t = q.topic
    if not t or t == NOT_CODED:
        t = (q.section or '').replace('_', ' ').capitalize() or (q.topic or 'Other')
    return t


def weak_topics(paper):
    """[(subject_id, subject name, topic, pct)] under WEAK_PCT, weakest first."""
    out = []
    for x in topic_scores(paper):
        for t in x.get('topics') or []:
            if t['pct'] < WEAK_PCT:
                out.append((x['subject_id'], x['name'], t['topic'], t['pct']))
    return sorted(out, key=lambda r: r[3])


def weak_set(paper, student, limit=WEAK_SET):
    """Up to ``limit`` questions from the paper's weak topics, not on the
    paper: never-seen first, then the ones least likely to be remembered.
    Topics take turns, so each weak topic gets its share."""
    from utils.coded_topics import label_maps
    weak = weak_topics(paper)
    if not weak:
        return []
    own = served_ids(paper)
    rng = random.Random()
    lists = []
    by_sid = {}
    for sid, _n, topic, _p in weak:
        by_sid.setdefault(sid, []).append(topic)
    for sid, topics in by_sid.items():
        maps, coded = label_maps({sid})
        seen = _seen_history(student, sid)
        buckets = {t: [] for t in topics}
        for q in _quick_pool(sid):
            if q.id in own:
                continue
            t = _topic_name(sid, q, maps, coded)
            if t in buckets:
                buckets[t].append(q)
        for t in topics:
            qs = buckets[t]
            fresh = [q for q in qs if q.id not in seen]
            rng.shuffle(fresh)
            lists.append(fresh + sorted([q for q in qs if q.id in seen], key=_seen_key(seen, rng)))
    picked = []
    while len(picked) < limit and any(lists):
        for lst in lists:
            if lst and len(picked) < limit:
                picked.append(lst.pop(0))
    return picked


# ---- score trend -------------------------------------------------------------
def trend(student, limit=30, scored=False):
    """Marked papers, oldest first, for the trend chart: each paper's kind,
    colour, date, total and each subject's score (out of 100)."""
    rows = list(reversed(history(student, limit=limit, scored=scored)))
    out = []
    for p in rows:
        lk = look(p)
        out.append({'id': p.id, 'kind': lk['kind'], 'name': lk['name'], 'color': lk['color'],
                    'date': p.submitted_at.strftime('%Y-%m-%d') if p.submitted_at else '',
                    'label': p.submitted_at.strftime('%d %b') if p.submitted_at else '',
                    'total': p.total_score, 'out_of': 100 * len(scores_of(p)),
                    'subjects': {x['name']: x['score'] for x in scores_of(p)}})
    return out


# ---- papers saved to sit with no data -----------------------------------------
def downloaded(student):
    from models import StudyPaper
    return (StudyPaper.query.filter_by(student_id=student.id, status=DOWNLOADED)
            .order_by(StudyPaper.id).all())


def download(student, subject_ids, kind=''):
    """Draw a paper for the phone (its clock starts when it is sat). None when
    the student already has MAX_DOWNLOADED waiting."""
    if len(downloaded(student)) >= MAX_DOWNLOADED:
        return None
    if kind:
        return start_quick(student, subject_ids, kind, status=DOWNLOADED)
    return start(student, subject_ids, status=DOWNLOADED)


def begin_offline(paper, seconds_used):
    """A downloaded paper sat on the phone: its clock is set back by the time
    the phone says it took (never more than the paper's time)."""
    from models import local_now
    from datetime import timedelta
    if paper.status != DOWNLOADED:
        return
    try:
        used = int(float(seconds_used or 0))
    except (TypeError, ValueError):
        used = 0
    used = max(0, min(used, (paper.duration_minutes or 120) * 60))
    paper.started_at = local_now() - timedelta(seconds=used)
    paper.status = 'In progress'


def lock(paper):
    """Claim the paper's row before changing it or its timings. Saves for one
    paper (answers every few seconds, timings, flags, submit) can arrive
    together; taking the paper first makes them wait their turn, so they can't
    deadlock or overwrite each other's merged answers. (SQLite: no-op.)"""
    from models import db
    db.session.refresh(paper, with_for_update=True)
    return paper
