"""Challenge a friend.

A student picks a classmate (same class, any arm, this term) and a subject;
both answer the same 10 past questions, each once. Scores are worked out on
the school's server, so the right answers are only sent after a student has
finished. Answers also count as study (leaderboard, weak topics). A
challenge stays open for 7 days. Names show as first name and initial.
"""
import json
import random
from datetime import timedelta

N_QUESTIONS = 10
DAYS_OPEN = 7
MAX_OPEN_SENT = 10           # open challenges a student may have sent at once


class ChallengeError(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


def enabled():
    from utils.study import setting, SETTING_CHALLENGES
    return bool(setting(SETTING_CHALLENGES, True))


def ensure_tables():
    from models import db, StudyChallenge, StudyChallengeEntry
    for m in (StudyChallenge, StudyChallengeEntry):
        try:
            m.__table__.create(bind=db.engine, checkfirst=True)
        except Exception:
            db.session.rollback()


def short_name(s):
    return ('%s %s.' % (s.first_name or '', (s.surname or ' ')[:1])).strip() if s else 'A classmate'


def classmates(student):
    """Other active students in the student's class this term (every arm)."""
    if getattr(student, 'is_test', False):
        return []                        # the test student never reaches real students
    from utils import study_work
    cid, _aid = study_work.placement(student)
    if not cid:
        return []
    return sorted([s for s in study_work.class_students(cid) if s.id != student.id],
                  key=lambda s: ((s.first_name or '').lower(), (s.surname or '').lower()))


def _qids(ch):
    try:
        return [int(x) for x in json.loads(ch.question_ids or '[]')]
    except (TypeError, ValueError):
        return []


def create(student, friend_id, subject_id, rng=None):
    from models import db, local_now, Subject, StudyChallenge, MockJAMBQuestion as Q
    from utils import study
    ensure_tables()
    if not enabled():
        raise ChallengeError('Your school has turned challenges off.', 'off')
    friend = next((s for s in classmates(student) if s.id == friend_id), None)
    if friend is None:
        raise ChallengeError('You can only challenge a classmate.', 'not_classmate')
    if db.session.get(Subject, subject_id) is None:
        raise ChallengeError('Subject not found.', 'none')
    if not study.subject_allowed(student, subject_id):
        raise ChallengeError('Until JAMB is over, challenges are in your JAMB subjects.', 'jamb_only')
    now = local_now()
    open_sent = StudyChallenge.query.filter(StudyChallenge.created_by == student.id,
                                            StudyChallenge.expires_at > now).count()
    if open_sent >= MAX_OPEN_SENT:
        raise ChallengeError('You have %d challenges waiting. Wait for some to finish first.' % open_sent, 'too_many')
    pool = [i for (i,) in study.usable(subject_id).filter(
        (Q.question_type.is_(None)) | (Q.question_type != 'theory'), Q.correct_option.isnot(None))
        .with_entities(Q.id).all()]
    if len(pool) < N_QUESTIONS:
        raise ChallengeError('Not enough questions in this subject yet.', 'empty')
    ids = (rng or random).sample(pool, N_QUESTIONS)
    ch = StudyChallenge(subject_id=subject_id, created_by=student.id, friend_id=friend.id,
                        question_ids=json.dumps(ids), created_at=now, expires_at=now + timedelta(days=DAYS_OPEN))
    db.session.add(ch)
    db.session.commit()
    return ch


def get_for(student, challenge_id):
    from models import db, StudyChallenge
    ensure_tables()
    ch = db.session.get(StudyChallenge, challenge_id)
    if ch is None or student.id not in (ch.created_by, ch.friend_id):
        return None
    return ch


def _entries(ch):
    from models import StudyChallengeEntry
    return {e.student_id: e for e in StudyChallengeEntry.query.filter_by(challenge_id=ch.id).all()}


def _questions(ch):
    from models import MockJAMBQuestion as Q
    ids = _qids(ch)
    by = {q.id: q for q in Q.query.filter(Q.id.in_(ids or [-1])).all()}
    return [by[i] for i in ids if i in by]


def state(student, ch, now=None):
    """What a student sees of a challenge (no answers until they've played)."""
    from models import db, local_now, Student, Subject
    now = now or local_now()
    ents = _entries(ch)
    other_id = ch.friend_id if student.id == ch.created_by else ch.created_by
    other = db.session.get(Student, other_id)
    mine, theirs = ents.get(student.id), ents.get(other_id)
    expired = bool(ch.expires_at and ch.expires_at <= now)
    status = ('declined' if ch.declined_at else 'done' if mine and theirs
              else 'expired' if expired else 'your_turn' if not mine else 'waiting')
    subj = db.session.get(Subject, ch.subject_id)
    out = {'id': ch.id, 'subject': subj.name if subj else '', 'subject_id': ch.subject_id,
           'sent_by_me': student.id == ch.created_by, 'friend': short_name(other),
           'status': status, 'questions': len(_qids(ch)),
           'created_at': ch.created_at, 'expires_at': ch.expires_at,
           'my_score': mine.score if mine else None, 'my_seconds': mine.seconds if mine else None,
           # the friend's score only once I've played, so it can't steer my answers
           'friend_score': theirs.score if (theirs and mine) else None,
           'friend_seconds': theirs.seconds if (theirs and mine) else None,
           'friend_done': theirs is not None}
    if mine and theirs:
        out['result'] = ('win' if mine.score > theirs.score else 'lose' if mine.score < theirs.score
                         else ('win' if (mine.seconds or 9e9) < (theirs.seconds or 9e9) else
                               'lose' if (mine.seconds or 9e9) > (theirs.seconds or 9e9) else 'draw'))
    return out


def items_to_play(student, ch):
    """The questions without their answers or explanations."""
    from utils import study
    items = study.serialize(_questions(ch), student)
    for it in items:
        for k in ('correct', 'explain', 'explain_ai', 'answer', 'note', 'bookmarked', 'theory', 'repeat'):
            it.pop(k, None)
    return items


def submit(student, ch, answers, seconds=None):
    """Mark the student's answers (once). Returns the review: each question with
    the student's answer, the friend's (if they've played) and the right one."""
    from models import db, local_now, StudyChallengeEntry
    from utils import study
    if ch.declined_at:
        raise ChallengeError('This challenge was turned down.', 'declined')
    ents = _entries(ch)
    if student.id in ents:
        raise ChallengeError('You have already played this challenge.', 'played')
    now = local_now()
    if ch.expires_at and ch.expires_at <= now:
        raise ChallengeError('This challenge has ended.', 'expired')
    answers = {str(k): str(v or '').strip().upper()[:1] for k, v in (answers or {}).items()}
    qs = _questions(ch)
    score = 0
    for q in qs:
        sel = answers.get(str(q.id)) or None
        if study.record(student, q, selected=sel, mode='challenge'):
            score += 1
    secs = study._seconds(seconds)
    db.session.add(StudyChallengeEntry(challenge_id=ch.id, student_id=student.id, score=score,
                                       seconds=secs, answers=json.dumps(answers), finished_at=now))
    db.session.commit()
    return review(student, ch)


def review(student, ch):
    from utils import study
    ents = _entries(ch)
    mine = ents.get(student.id)
    if mine is None:
        return None
    other_id = ch.friend_id if student.id == ch.created_by else ch.created_by
    theirs = ents.get(other_id)
    my_ans = json.loads(mine.answers or '{}')
    their_ans = json.loads(theirs.answers or '{}') if theirs else {}
    items = study.serialize(_questions(ch), student)
    for it in items:
        it['mine'] = my_ans.get(str(it['id'])) or None
        it['friend'] = (their_ans.get(str(it['id'])) or None) if theirs else None
        for k in ('note', 'bookmarked', 'theory', 'answer'):
            it.pop(k, None)
    return {'challenge': state(student, ch), 'items': items}


def decline(student, ch):
    from models import db, local_now
    if student.id != ch.friend_id or ch.declined_at or student.id in _entries(ch):
        raise ChallengeError('You can only turn down a challenge sent to you that you have not played.', 'no')
    ch.declined_at = local_now()
    db.session.commit()


def list_for(student, limit=30):
    from models import StudyChallenge
    ensure_tables()
    rows = (StudyChallenge.query.filter((StudyChallenge.created_by == student.id) | (StudyChallenge.friend_id == student.id))
            .order_by(StudyChallenge.created_at.desc()).limit(limit).all())
    return [state(student, c) for c in rows]


def waiting_for(student):
    """Challenges sent to the student that they haven't played yet (for notifications)."""
    from models import local_now, StudyChallenge, StudyChallengeEntry
    ensure_tables()
    now = local_now()
    played = {cid for (cid,) in StudyChallengeEntry.query.with_entities(StudyChallengeEntry.challenge_id)
              .filter(StudyChallengeEntry.student_id == student.id).all()}
    return [c for c in StudyChallenge.query.filter(StudyChallenge.friend_id == student.id,
                                                   StudyChallenge.declined_at.is_(None),
                                                   StudyChallenge.expires_at > now)
            .order_by(StudyChallenge.created_at.desc()).limit(10).all() if c.id not in played]


def record_wins(student, weeks_since=None):
    """(wins, played) over finished challenges."""
    w = p = 0
    for s in list_for(student, 200):
        if s['status'] == 'done':
            p += 1
            w += s.get('result') == 'win'
    return w, p
