"""A student's study history by topic, and clearing chosen topics from it.

Used for the test student (an admin checking topics shouldn't get them back
for review) and, by admins, for any student. Reads go through
test_student.everywhere so the test student's own rows are seen too.
"""
from utils.test_student import everywhere


class NothingPicked(ValueError):
    pass

def topics(st):
    """The topics this student has answered questions in, as the student
    sees them: [{'key', 'subject_id', 'subject', 'topic', 'answers', 'questions', 'last'}],
    by subject then topic. 'key' is what clear_topics takes."""
    from models import db, StudyAnswer, MockJAMBQuestion as Q, Subject
    from utils.coded_topics import label_maps
    from utils.study import _topic_of
    rows = everywhere(db.session.query(StudyAnswer.question_id, db.func.count(StudyAnswer.id),
                                       db.func.max(StudyAnswer.created_at))
                      .filter(StudyAnswer.student_id == st.id).group_by(StudyAnswer.question_id)).all()
    if not rows:
        return []
    qs = {q.id: q for q in Q.query.filter(Q.id.in_([r[0] for r in rows])).all()}
    maps, coded = label_maps({q.subject_id for q in qs.values()})
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_({q.subject_id for q in qs.values()})).all()}
    out = {}
    for qid, n, last in rows:
        q = qs.get(qid)
        if q is None:
            continue
        topic = _topic_of(q, maps, coded) or 'No topic'
        k = '%d|%s' % (q.subject_id, topic)
        t = out.setdefault(k, {'key': k, 'subject_id': q.subject_id, 'subject': names.get(q.subject_id, ''),
                               'topic': topic, 'answers': 0, 'questions': 0, 'last': None, 'ids': []})
        t['answers'] += n
        t['questions'] += 1
        t['ids'].append(qid)
        t['last'] = max(filter(None, (t['last'], last)), default=None)
    return sorted(out.values(), key=lambda t: (t['subject'].lower(), t['topic'].lower()))


def clear(st, keys):
    """Remove this student's study history in these topics: its answers
    (so nothing comes back for review or counts as seen), the answers on new
    numbers, its flashcards from them, and today's mix / this week's review if
    they hold those questions (they are picked again). Returns how many answers went."""
    import json
    from models import (db, StudyAnswer, StudyCard, StudyDaily, StudyWeekly, QuestionVariantAnswer)
    keys = set(keys or [])
    picked = [t for t in topics(st) if t['key'] in keys]
    if not picked:
        raise NothingPicked('Tick the topics to remove.')
    ids = {i for t in picked for i in t['ids']}
    names = {(t["subject_id"], t["topic"]) for t in picked}
    ans = [a for (a,) in everywhere(db.session.query(StudyAnswer.id).filter(
        StudyAnswer.student_id == st.id, StudyAnswer.question_id.in_(ids))).all()]
    try:
        QuestionVariantAnswer.query.filter(QuestionVariantAnswer.student_id == st.id,
                                           QuestionVariantAnswer.question_id.in_(ids)).delete(synchronize_session=False)
    except Exception:
        db.session.rollback()            # the new-numbers table isn't there yet: nothing to remove
    n = StudyAnswer.query.filter(StudyAnswer.id.in_(ans)).delete(synchronize_session=False) if ans else 0
    for c in everywhere(StudyCard.query.filter(StudyCard.student_id == st.id)).all():
        if c.question_id in ids or (c.subject_id, c.topic) in names:
            db.session.delete(c)
    for M in (StudyDaily, StudyWeekly):
        for r in everywhere(M.query.filter(M.student_id == st.id, M.completed_at.is_(None))).all():
            try:
                held = set(json.loads(r.question_ids or '[]'))
            except ValueError:
                held = set()
            if held & ids:
                db.session.delete(r)
    db.session.commit()
    return n
