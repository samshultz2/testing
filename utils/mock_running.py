"""Reported questions and Mock JAMB sittings that are already running.

A question that was reported is held out of every NEW paper until staff fix
or dismiss it, but students who were already sitting a mock keep the paper
they drew. Two things help them:

* ``swap_out(question)`` swaps the question, in the papers of students still
  sitting who haven't answered it yet, for a clean question on the same
  topic (same syllabus item, else topic, else section, else subject). Their
  paper on the server changes at once; a page that is already open shows the
  new question the next time it loads. If the student answers the old one
  from a page that was open before the swap, marking counts that answer in
  the new question's place (see ``answer_for``), so nothing they did is lost.

* ``remark(question)`` marks every saved answer to the question again
  against its current key (after a wrong key was fixed) and re-marks the
  submitted sittings whose score changes.

Papers already built for an offline sitting (Exam Kit) are on the teacher's
phone and are never changed here; ``running_use`` counts them so staff know
to rebuild the package if it hasn't been used yet.
"""
import json

from models import db


def _open_attempts(question_id):
    """In-progress sittings of open mocks whose paper holds the question, with
    the subject it sits under: [(attempt, subject_id, entry_index, standalone)]."""
    from models import MockJAMBAttempt, MockJAMBExam
    rows = (MockJAMBAttempt.query.join(MockJAMBExam, MockJAMBAttempt.mock_exam_id == MockJAMBExam.id)
            .filter(MockJAMBAttempt.status != 'Submitted', MockJAMBAttempt.submitted_at.is_(None),
                    MockJAMBAttempt.paper.isnot(None), MockJAMBAttempt.paper.like(f'%{question_id}%'),
                    MockJAMBExam.is_completed.isnot(True)).all())
    out = []
    for att in rows:
        try:
            paper = json.loads(att.paper or '{}')
        except ValueError:
            continue
        for sid, entries in paper.items():
            for i, e in enumerate(entries or []):
                if 'p' in e and question_id in (e.get('q') or []):
                    out.append((att, sid, i, False))
                elif e.get('q') == question_id:
                    out.append((att, sid, i, True))
    return out


def running_use(question_id):
    """How the question sits in mocks that are running now:
    ``{'can_swap': n, 'answered': n, 'in_passage': n, 'offline_papers': n}``."""
    from models import MockJAMBAnswer, MockJAMBOfflinePackage
    use = {'can_swap': 0, 'answered': 0, 'in_passage': 0, 'offline_papers': 0}
    hits = _open_attempts(question_id)
    answered = {a for (a,) in db.session.query(MockJAMBAnswer.attempt_id).filter(
        MockJAMBAnswer.question_id == question_id,
        MockJAMBAnswer.attempt_id.in_([h[0].id for h in hits] or [-1])).all()}
    for att, _sid, _i, standalone in hits:
        if att.id in answered:
            use['answered'] += 1
        elif not standalone:
            use['in_passage'] += 1
        else:
            use['can_swap'] += 1
    for pkg in MockJAMBOfflinePackage.query.filter(MockJAMBOfflinePackage.uploaded == 0,
                                                   MockJAMBOfflinePackage.papers.like(f'%{question_id}%')).all():
        try:
            papers = json.loads(pkg.papers or '{}')
        except ValueError:
            continue
        for paper in papers.values():
            if any(question_id == e.get('q') or question_id in (e.get('q') if isinstance(e.get('q'), list) else [])
                   for entries in paper.values() for e in entries):
                use['offline_papers'] += 1
    return use


def running_use_many(question_ids):
    """``running_use`` for many questions at once, in three queries in all
    (not three per question): {question id: use}."""
    from sqlalchemy import or_
    from models import MockJAMBAnswer, MockJAMBOfflinePackage, MockJAMBAttempt, MockJAMBExam
    ids = [int(i) for i in dict.fromkeys(question_ids or [])]
    out = {i: {'can_swap': 0, 'answered': 0, 'in_passage': 0, 'offline_papers': 0} for i in ids}
    if not ids:
        return out
    want = set(ids)
    rows = (MockJAMBAttempt.query.join(MockJAMBExam, MockJAMBAttempt.mock_exam_id == MockJAMBExam.id)
            .filter(MockJAMBAttempt.status != 'Submitted', MockJAMBAttempt.submitted_at.is_(None),
                    MockJAMBAttempt.paper.isnot(None), MockJAMBExam.is_completed.isnot(True),
                    or_(*[MockJAMBAttempt.paper.like(f'%{i}%') for i in ids])).all())
    hits = []                                    # (question id, attempt id, standalone)
    for att in rows:
        try:
            paper = json.loads(att.paper or '{}')
        except ValueError:
            continue
        for entries in paper.values():
            for e in entries or []:
                q = e.get('q')
                if 'p' in e and isinstance(q, list):
                    hits += [(x, att.id, False) for x in q if x in want]
                elif q in want:
                    hits.append((q, att.id, True))
    answered = set()
    if hits:
        answered = set(db.session.query(MockJAMBAnswer.question_id, MockJAMBAnswer.attempt_id).filter(
            MockJAMBAnswer.question_id.in_({h[0] for h in hits}),
            MockJAMBAnswer.attempt_id.in_({h[1] for h in hits})).all())
    for qid, aid, standalone in hits:
        use = out[qid]
        if (qid, aid) in answered:
            use['answered'] += 1
        elif not standalone:
            use['in_passage'] += 1
        else:
            use['can_swap'] += 1
    for pkg in MockJAMBOfflinePackage.query.filter(MockJAMBOfflinePackage.uploaded == 0, or_(
            *[MockJAMBOfflinePackage.papers.like(f'%{i}%') for i in ids])).all():
        try:
            papers = json.loads(pkg.papers or '{}')
        except ValueError:
            continue
        for paper in papers.values():
            seen = set()
            for entries in paper.values():
                for e in entries:
                    q = e.get('q')
                    seen.update(x for x in (q if isinstance(q, list) else [q]) if x in want)
            for qid in seen:
                out[qid]['offline_papers'] += 1
    return out


def _replacement(exam, question, taken):
    """A clean stand-alone question from the mock's own pool (which already
    leaves out reported questions and ones waiting for a picture), closest in
    topic, not already in the student's paper."""
    from utils.mock_jamb_sitting import _subject_pool
    _passages, pool = _subject_pool(exam, question.subject_id)
    pool = [q for q in pool if q.id != question.id and q.id not in taken and not q.passage_id]
    for same in (lambda q: question.syllabus_item_code and q.syllabus_item_code == question.syllabus_item_code,
                 lambda q: question.subtopic and (q.subtopic or '').lower() == question.subtopic.lower(),
                 lambda q: question.topic and (q.topic or '').lower() == question.topic.lower(),
                 lambda q: question.section and q.section == question.section,
                 lambda q: True):
        picks = [q for q in pool if same(q)]
        if picks:
            # The same student always gets the same pick (stable across retries).
            return picks
    return []


def swap_out(question):
    """Swap ``question`` out of running papers where it hasn't been answered.
    Returns ``{'swapped', 'answered', 'in_passage', 'no_match', 'offline_papers'}``."""
    from models import MockJAMBAnswer
    use = running_use(question.id)
    out = {'swapped': 0, 'answered': use['answered'], 'in_passage': use['in_passage'], 'no_match': 0,
           'offline_papers': use['offline_papers']}
    hits = _open_attempts(question.id)
    answered = {a for (a,) in db.session.query(MockJAMBAnswer.attempt_id).filter(
        MockJAMBAnswer.question_id == question.id,
        MockJAMBAnswer.attempt_id.in_([h[0].id for h in hits] or [-1])).all()}
    for att, sid, i, standalone in hits:
        if not standalone or att.id in answered:
            continue
        paper = json.loads(att.paper or '{}')
        taken = {q for entries in paper.values() for e in entries
                 for q in (e.get('q') if isinstance(e.get('q'), list) else [e.get('q')])}
        picks = _replacement(att.exam, question, taken)
        if not picks:
            out['no_match'] += 1
            continue
        new = picks[(att.id * 7919) % len(picks)]
        entry = paper[sid][i]
        paper[sid][i] = {'q': new.id, 'was': entry.get('was') or question.id}
        att.paper = json.dumps(paper)
        out['swapped'] += 1
    db.session.flush()
    return out


def answer_for(attempt, answers, question_id, was):
    """The answer that counts for ``question_id`` in this sitting: its own, or,
    when it replaced ``was`` and the student answered that one from a page
    opened before the swap, the answer to ``was`` (marked on its current key)."""
    a = answers.get(question_id)
    if a is not None or not was:
        return a
    return answers.get(was)


def remark(question):
    """Mark every saved answer to ``question`` again on its current key, and
    re-mark the submitted sittings whose score changes. Returns
    ``{'answers': changed answers, 'results': sittings re-marked}``."""
    from models import MockJAMBAnswer
    from utils.mock_jamb_sitting import grade_attempt
    key = (question.correct_option or '').upper()
    changed, touched = 0, set()
    for a in MockJAMBAnswer.query.filter_by(question_id=question.id).all():
        right = bool(key) and (a.selected_option or '').upper() == key
        if bool(a.is_correct) != right:
            a.is_correct = right
            changed += 1
            touched.add(a.attempt_id)
    regraded = 0
    if touched:
        from models import MockJAMBAttempt
        db.session.flush()
        for att in MockJAMBAttempt.query.filter(MockJAMBAttempt.id.in_(touched),
                                                MockJAMBAttempt.status == 'Submitted').all():
            when = att.submitted_at
            grade_attempt(att)            # commits
            att.submitted_at = when       # keep when they really handed in
            regraded += 1
        db.session.commit()
    return {'answers': changed, 'results': regraded}


def summary_text(res):
    """A short sentence for staff about what ``swap_out`` did."""
    bits = []
    if res['swapped']:
        bits.append(f"Swapped it in {res['swapped']} running paper{'s' if res['swapped'] != 1 else ''}.")
    if res['answered']:
        bits.append(f"{res['answered']} student{'s' if res['answered'] != 1 else ''} already answered it and keep it.")
    if res['in_passage']:
        bits.append(f"{res['in_passage']} paper{'s' if res['in_passage'] != 1 else ''} have it inside a passage, which stays whole.")
    if res['no_match']:
        bits.append(f"No clean question on the same subject for {res['no_match']}.")
    if res['offline_papers']:
        bits.append(f"{res['offline_papers']} offline (Exam Kit) paper{'s' if res['offline_papers'] != 1 else ''} already built "
                    "keep it; build the package again if it hasn't been used.")
    return ' '.join(bits) or 'No running paper has this question.'
