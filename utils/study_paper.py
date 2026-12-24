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


def history(student, limit=10):
    from models import StudyPaper
    return (StudyPaper.query.filter_by(student_id=student.id, status='Submitted')
            .order_by(StudyPaper.submitted_at.desc()).limit(limit).all())


def subject_id_list(paper):
    return [int(x) for x in (paper.subject_ids or '').split(',') if x.strip().isdigit()]


def start(student, subject_ids):
    """Open a new practice paper (or return the one still in progress)."""
    from models import db, StudyPaper, Subject, local_now
    from utils.mock_jamb_sitting import subject_items
    cur = in_progress(student)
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
                       duration_minutes=minutes_for(len(sids)), status='In progress', answers='{}',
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
    from utils.mock_jamb_sitting import subject_items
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
        return {int(k): int(v) for k, v in d.items()} if isinstance(d, dict) else {}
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
    row = db.session.get(StudyPaperTime, paper.id)
    if row is None:
        row = StudyPaperTime(paper_id=paper.id)
        db.session.add(row)
    row.data = json.dumps({str(k): v for k, v in cur.items()})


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
    tops = [{'subject': names.get(sid, ''), 'topic': top, 'average': round(t / n), 'questions': n, 'right': r}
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
                    'score': round(100 * right / total) if total else 0})
    paper.scores = json.dumps(per)
    paper.total_score = sum(p['score'] for p in per)
    paper.status = 'Submitted'
    paper.submitted_at = now
    db.session.commit()
    return per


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
                             'explain': str(question_html(q.explanation)) if q.explanation else ''})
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
