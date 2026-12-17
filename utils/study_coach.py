"""Study coaching for the student portal: confidence check, speed coach,
flashcards (spaced repetition) and the weekly plan.

* Confidence — each answer may carry "sure" / "guessing". Right-but-guessed
  ("lucky") and sure-but-wrong ("misconceptions") are the two groups worth a
  student's attention; a lucky guess also comes back for review sooner.
* Speed — time spent per question against JAMB's pace (180 questions in two
  hours ≈ 40 seconds each), by subject, and the slowest topics.
* Flashcards — missed questions to recall without options, English vocabulary
  items and cloze cards made from published topic notes; Leitner boxes bring a
  card back after 1, 3, 7 then 14 days, and a card past the last box is mastered.
* Weekly plan — one subject/topic block a day (two when the exam is close),
  weakest topics first, ticked off automatically from what the student practises.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import timedelta

JAMB_PACE = 40                 # seconds per question (120 minutes / 180 questions)
LOOKBACK_DAYS = 60
LEITNER = (1, 3, 7, 14)        # days after a "knew it" from box 1, 2, 3, 4
MASTERED_BOX = len(LEITNER) + 1
NEW_PER_DAY = 10
DECK_MAX = 40
PLAN_BLOCK = 20                # questions in one plan block


class _Sub:
    __slots__ = ('id', 'name')

    def __init__(self, d):
        self.id, self.name = d['id'], d['name']


def my_subjects(student):
    """The student's JAMB subjects (Use of English always among them) that have
    questions, as objects with .id / .name — never their WAEC-only subjects.
    None when the school hasn't recorded their JAMB subjects: the plan then
    asks for them rather than guessing."""
    from utils import study
    return [_Sub(r) for r in study.jamb_subject_rows(student)]


def _today():
    from models import local_now
    return local_now().date()


def _since(days=LOOKBACK_DAYS):
    from models import local_now
    return local_now() - timedelta(days=days)


# --------------------------------------------------------------------------- #
# 1. Confidence
# --------------------------------------------------------------------------- #
def confidence(student, days=LOOKBACK_DAYS):
    """Counts of sure/guessing × right/wrong for answers where the student said
    which, plus the questions they were sure of but got wrong (still wrong)."""
    from models import db, StudyAnswer
    rows = (db.session.query(StudyAnswer.question_id, StudyAnswer.confident, StudyAnswer.is_correct)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= _since(days),
                    StudyAnswer.confident.isnot(None))
            .order_by(StudyAnswer.id).all())
    out = {'sure_right': 0, 'lucky': 0, 'sure_wrong': 0, 'guess_wrong': 0}
    latest = {}
    for qid, sure, ok in rows:
        key = ('sure_right' if ok else 'sure_wrong') if sure else ('lucky' if ok else 'guess_wrong')
        out[key] += 1
        latest[qid] = (sure, ok)
    out['said'] = len(rows)
    out['misconception_ids'] = [q for q, (sure, ok) in latest.items() if sure and not ok]
    out['lucky_ids'] = [q for q, (sure, ok) in latest.items() if (sure is False) and ok]
    sure_total = out['sure_right'] + out['sure_wrong']
    out['sure_accuracy'] = round(100 * out['sure_right'] / sure_total) if sure_total else None
    return out


# --------------------------------------------------------------------------- #
# 2. Speed
# --------------------------------------------------------------------------- #
def _median(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def speed(student, days=LOOKBACK_DAYS):
    """Per subject: answers timed, median seconds, share within JAMB pace; and
    the slowest topics (at least 5 timed answers)."""
    from models import db, StudyAnswer, Subject, MockJAMBQuestion as Q
    from utils.coded_topics import label_maps
    from utils.study import _topic_of
    rows = (db.session.query(StudyAnswer.subject_id, StudyAnswer.seconds, StudyAnswer.question_id)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.created_at >= _since(days),
                    StudyAnswer.seconds.isnot(None), StudyAnswer.seconds > 0, StudyAnswer.mode != 'theory')
            .order_by(StudyAnswer.id.desc()).limit(1500).all())
    if not rows:
        return {'subjects': [], 'slow_topics': [], 'timed': 0, 'pace': JAMB_PACE}
    names = {s.id: s.name for s in Subject.query.filter(Subject.id.in_({r[0] for r in rows} or {-1})).all()}
    by_sub = {}
    for sid, sec, _q in rows:
        by_sub.setdefault(sid, []).append(min(int(sec), 600))
    subjects = []
    for sid, xs in by_sub.items():
        if len(xs) < 5:
            continue
        med = _median(xs)
        subjects.append({'subject_id': sid, 'name': names.get(sid, 'Subject'), 'timed': len(xs),
                         'median': int(round(med)), 'within': round(100 * sum(1 for x in xs if x <= JAMB_PACE) / len(xs)),
                         'over': int(round(med - JAMB_PACE))})
    subjects.sort(key=lambda r: -r['median'])
    # slowest topics
    qids = {q for _s, _x, q in rows}
    qs = {q.id: q for q in Q.query.filter(Q.id.in_(qids or {-1})).all()}
    maps, coded = label_maps({q.subject_id for q in qs.values()})
    tops = {}
    for sid, sec, qid in rows:
        q = qs.get(qid)
        t = _topic_of(q, maps, coded) if q is not None else None
        if t:
            tops.setdefault((sid, t), []).append(min(int(sec), 600))
    slow = [{'subject_id': sid, 'subject': names.get(sid, ''), 'topic': t, 'timed': len(xs),
             'median': int(round(_median(xs)))}
            for (sid, t), xs in tops.items() if len(xs) >= 5 and _median(xs) > JAMB_PACE]
    slow.sort(key=lambda r: -r['median'])
    return {'subjects': subjects, 'slow_topics': slow[:4], 'timed': len(rows), 'pace': JAMB_PACE}


# --------------------------------------------------------------------------- #
# 5. Flashcards
# --------------------------------------------------------------------------- #
_FACT_LINE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*\*\*[^*]+\*\*.*)$")


def _fact_cards(subject_id, topic, body):
    """Cloze cards from a note's bullet lines that have a **bold** term."""
    out = []
    for line in (body or '').splitlines():
        m = _FACT_LINE.match(line)
        if not m:
            continue
        text = m.group(1).strip()
        terms = re.findall(r"\*\*([^*]+)\*\*", text)
        if not terms or len(text) > 400:
            continue
        term = terms[0]
        front = text.replace('**' + term + '**', '[b]_____[/b]', 1).replace('**', '')
        back = re.sub(r"\*\*([^*]+)\*\*", r"[b]\1[/b]", text)
        key = hashlib.sha1(('%s|%s|%s' % (subject_id, topic, text)).encode('utf-8')).hexdigest()
        out.append({'key': key, 'front': front, 'back': back, 'answer': term})
    return out


def _q_back(q):
    """The answer side of a question card: the correct option (and why)."""
    L = (q.correct_option or '').upper()
    opt = dict(q.options).get(L, '') if L else ''
    back = ('[b]%s.[/b] %s' % (L, opt)) if L else (q.answer_text or '')
    if q.explanation and q.explanation_source != 'ai':
        back += '\n\n' + q.explanation
    return back


def _add_new_cards(student, subjects, today):
    """Make today's new cards (up to NEW_PER_DAY a day): recent mistakes first,
    then facts from published notes (weak topics first), then English vocab."""
    from models import db, StudyCard, StudyAnswer, TopicNote, MockJAMBQuestion as Q
    from utils import study
    from datetime import datetime, time
    lo = datetime.combine(today, time.min)            # a time range works the same on SQLite and Postgres
    made_today = StudyCard.query.filter(StudyCard.student_id == student.id, StudyCard.created_at >= lo,
                                        StudyCard.created_at < lo + timedelta(days=1)).count()
    room = NEW_PER_DAY - made_today
    if room <= 0:
        return 0
    sub_ids = [s.id for s in subjects]
    have_q = {q for (q,) in db.session.query(StudyCard.question_id).filter(
        StudyCard.student_id == student.id, StudyCard.question_id.isnot(None)).all()}
    have_f = {k for (k,) in db.session.query(StudyCard.fact_key).filter(
        StudyCard.student_id == student.id, StudyCard.fact_key.isnot(None)).all()}
    new = []
    # a) missed questions (objective only, not novel), most recent first
    wrong = study.mistake_ids(student)
    if wrong:
        recent = [q for (q,) in db.session.query(StudyAnswer.question_id).filter(
            StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(list(wrong)))
            .order_by(StudyAnswer.id.desc()).limit(200).all()]
        seen = set()
        for qid in recent:
            if qid in seen or qid in have_q:
                continue
            seen.add(qid)
            q = db.session.get(Q, qid)
            if q is None or q.question_type == 'theory' or (q.section or '') == 'novel' or q.passage_id:
                continue
            if not q.correct_option or q.image_url:
                continue
            new.append(StudyCard(student_id=student.id, subject_id=q.subject_id, kind='q', source='mistake',
                                 question_id=q.id, topic=q.topic, front=q.question_text, back=_q_back(q)))
            if len(new) >= max(1, room // 2):
                break
    # b) facts from published notes, weak topics first
    if len(new) < room and sub_ids:
        notes = TopicNote.query.filter(TopicNote.subject_id.in_(sub_ids), TopicNote.status == 'published').all()
        weak = set()
        for sid in sub_ids:
            weak |= {(sid, r['topic']) for r in study.topic_stats(student, sid) if r['weak']}
        notes.sort(key=lambda n: ((n.subject_id, n.topic) not in weak, n.subject_id, n.topic))
        for n in notes:
            for f in _fact_cards(n.subject_id, n.topic, n.body):
                if f['key'] in have_f:
                    continue
                have_f.add(f['key'])
                new.append(StudyCard(student_id=student.id, subject_id=n.subject_id, kind='fact', source='note',
                                     fact_key=f['key'], topic=n.topic, front=f['front'], back=f['back']))
                if len(new) >= room - 1:
                    break
            if len(new) >= room - 1:
                break
    # c) English vocabulary (synonyms / antonyms) not yet carded
    eng = study.english_subject()
    if len(new) < room and eng is not None and eng.id in sub_ids:
        pool = (study.usable(eng.id).filter(Q.section.in_(('synonyms', 'antonyms')), Q.question_type != 'theory',
                                            Q.passage_id.is_(None), ~Q.id.in_(list(have_q) or [-1]))
                .order_by(db.func.random()).limit(room - len(new)).all())
        for q in pool:
            if not q.correct_option:
                continue
            new.append(StudyCard(student_id=student.id, subject_id=q.subject_id, kind='q', source='vocab',
                                 question_id=q.id, topic='Vocabulary', front=q.question_text, back=_q_back(q)))
    for c in new:
        c.box, c.due, c.reps, c.lapses = 0, today, 0, 0
        db.session.add(c)
    if new:
        db.session.commit()
    return len(new)


def deck(student, subject_id=None, today=None, make_new=True):
    """Today's cards: everything due (oldest first), after adding new ones."""
    from models import StudyCard
    from utils import study
    today = today or _today()
    subjects = my_subjects(student)
    if make_new:
        _add_new_cards(student, subjects, today)
    q = StudyCard.query.filter(StudyCard.student_id == student.id, StudyCard.due.isnot(None),
                               StudyCard.due <= today)
    if subject_id:
        q = q.filter(StudyCard.subject_id == subject_id)
    return q.order_by(StudyCard.box, StudyCard.due, StudyCard.id).limit(DECK_MAX).all()


def deck_counts(student, today=None):
    """{'due': n, 'total': n, 'mastered': n} without creating cards."""
    from models import StudyCard
    today = today or _today()
    base = StudyCard.query.filter(StudyCard.student_id == student.id)
    return {'due': base.filter(StudyCard.due.isnot(None), StudyCard.due <= today).count(),
            'total': base.count(), 'mastered': base.filter(StudyCard.box >= MASTERED_BOX).count()}


def grade(card, knew, today=None):
    """Leitner step: knew it → next box (back in 1, 3, 7, 14 days; then
    mastered); didn't → box 1, back tomorrow."""
    from models import local_now
    today = today or _today()
    card.reps = (card.reps or 0) + 1
    card.last_at = local_now()
    if knew:
        card.box = min((card.box or 0) + 1, MASTERED_BOX)
        card.due = None if card.box >= MASTERED_BOX else today + timedelta(days=LEITNER[card.box - 1])
    else:
        card.lapses = (card.lapses or 0) + 1
        card.box = 1
        card.due = today + timedelta(days=LEITNER[0])
    return card


def card_view(c):
    """A card for the page. Question cards (missed questions, vocabulary) carry
    their options so the student can answer before flipping; fact cards are a
    cloze sentence on the front and the full fact on the back."""
    from models import db, MockJAMBQuestion
    from utils.mathtext import question_html as render
    from utils.latex_wrap import normalize
    out = {'id': c.id, 'kind': c.kind, 'source': c.source, 'topic': c.topic or '', 'box': c.box or 0,
           'front': str(render(normalize(c.front or ''))), 'back': str(render(normalize(c.back or ''))).replace('\n', '<br>'),
           'options': [], 'correct': '', 'why': ''}
    q = db.session.get(MockJAMBQuestion, c.question_id) if c.question_id else None
    if q is not None and q.question_type != 'theory':
        out['front'] = str(render(normalize(q.question_text or '')))
        out['options'] = [[L, str(render(normalize(v)))] for L, v in q.options if v and str(v).strip()]
        out['correct'] = (q.correct_option or '').upper()
        if q.explanation and q.explanation_source != 'ai':
            out['why'] = str(render(normalize(q.explanation)))      # line breaks kept by CSS (pre-line), so \[ … \] stays intact
        out['image'] = q.image_url or ''
    return out


# --------------------------------------------------------------------------- #
# 6. Weekly plan
# --------------------------------------------------------------------------- #
def week_start(day=None):
    day = day or _today()
    return day - timedelta(days=day.weekday())


def _topic_queue(student, subject_id):
    """Topics in study order: weak, then lowest accuracy, then least practised."""
    from utils.study import topic_stats
    rows = [r for r in topic_stats(student, subject_id) if not r['uncoded'] and r['questions'] >= 5]
    weak = [r for r in rows if r['weak']]
    tried = sorted([r for r in rows if not r['weak'] and r['tried']], key=lambda r: r['accuracy'])
    untried = sorted([r for r in rows if not r['tried']], key=lambda r: -r['questions'])
    low = [r for r in tried if r['accuracy'] is not None and r['accuracy'] < 70]
    rest = [r for r in tried if r not in low]
    return [r['topic'] for r in weak + low + untried + rest]


def build_plan(student, week=None):
    """Mon–Sat: one block a day (two in the last 30 days), rotating subjects,
    weakest topics first; Sunday: a practice paper or flashcards + mistakes."""
    from utils import study
    week = week or week_start()
    subjects = my_subjects(student)
    days_left = study.days_to_exam()
    per_day = 2 if (days_left is not None and days_left <= 30) else 1
    queues = {s.id: _topic_queue(student, s.id) for s in subjects}
    used = {s.id: 0 for s in subjects}
    items, k = [], 0
    for d in range(6):
        day = week + timedelta(days=d)
        for _ in range(per_day):
            if not subjects:
                break
            s = subjects[k % len(subjects)]
            k += 1
            q = queues.get(s.id) or []
            topic = q[used[s.id] % len(q)] if q else None
            used[s.id] += 1
            items.append({'day': day.isoformat(), 'kind': 'topic', 'subject_id': s.id, 'subject': s.name,
                          'topic': topic, 'n': PLAN_BLOCK})
    sunday = (week + timedelta(days=6)).isoformat()
    if days_left is not None and days_left <= 60 and len(subjects) >= 2:
        items.append({'day': sunday, 'kind': 'paper', 'subject': 'Practice paper', 'topic': None, 'n': 0})
    else:
        items.append({'day': sunday, 'kind': 'review', 'subject': 'Review', 'topic': 'Flashcards and mistakes', 'n': 0})
    return items


def _stale(items, student):
    """A saved week that plans a subject the student no longer takes for JAMB
    (or plans topics when they have no JAMB subjects recorded)."""
    ids = {s.id for s in my_subjects(student)}
    return any(it.get('kind') == 'topic' and it.get('subject_id') not in ids for it in items)


def plan(student, week=None, rebuild=False):
    from models import db, StudyPlan
    week = week or week_start()
    row = StudyPlan.query.filter_by(student_id=student.id, week=week).first()
    if row is not None and not rebuild:
        try:
            rebuild = _stale(json.loads(row.items or '[]'), student)
        except ValueError:
            rebuild = True
    if row is None or rebuild:
        items = build_plan(student, week)
        if row is None:
            row = StudyPlan(student_id=student.id, week=week)
            db.session.add(row)
        row.items = json.dumps(items)
        db.session.commit()
    try:
        return row, json.loads(row.items or '[]')
    except ValueError:
        return row, []


def _done_count(student, item):
    """How many questions of the item's subject/topic were answered that day."""
    from datetime import datetime, time
    from models import db, StudyAnswer, StudyPaper, MockJAMBQuestion as Q, StudyCard
    from routes.mock_jamb import _bank_query_filter
    from utils import study
    day = datetime.strptime(item['day'], '%Y-%m-%d').date()
    lo, hi = datetime.combine(day, time.min), datetime.combine(day + timedelta(days=1), time.min)
    if item['kind'] == 'paper':
        return StudyPaper.query.filter(StudyPaper.student_id == student.id, StudyPaper.status == 'Submitted',
                                       StudyPaper.submitted_at >= lo, StudyPaper.submitted_at < hi).count()
    if item['kind'] == 'review':
        cards = StudyCard.query.filter(StudyCard.student_id == student.id, StudyCard.last_at >= lo,
                                       StudyCard.last_at < hi).count()
        return cards
    q = db.session.query(db.func.count(db.distinct(StudyAnswer.question_id))).filter(
        StudyAnswer.student_id == student.id, StudyAnswer.created_at >= lo, StudyAnswer.created_at < hi,
        StudyAnswer.subject_id == item['subject_id'])
    if item.get('topic'):
        ids = _bank_query_filter(item['subject_id'], topic=item['topic'])(study.usable(item['subject_id'])).with_entities(Q.id)
        q = q.filter(StudyAnswer.question_id.in_(ids))
    return q.scalar() or 0


def _published_notes(items):
    """{(subject id, topic)} of the plan's topics that have a published lesson."""
    from models import TopicNote
    keys = {(it['subject_id'], it['topic']) for it in items if it.get('kind') == 'topic' and it.get('topic')}
    if not keys:
        return set()
    rows = (TopicNote.query.with_entities(TopicNote.subject_id, TopicNote.topic)
            .filter(TopicNote.status == 'published', TopicNote.subject_id.in_({k[0] for k in keys}),
                    TopicNote.topic.in_({k[1] for k in keys})).all())
    return {(a, b) for a, b in rows} & keys


def mark_note_read(student, subject_id, topic):
    """The student opened this topic's notes: tick "read the note" on this
    week's plan blocks for it. Returns True when a block was ticked."""
    from models import db, StudyPlan
    row = StudyPlan.query.filter_by(student_id=student.id, week=week_start()).first()
    if row is None or not topic:
        return False
    try:
        items = json.loads(row.items or '[]')
    except ValueError:
        return False
    hit = False
    for it in items:
        if it.get('kind') == 'topic' and it.get('subject_id') == subject_id and it.get('topic') == topic \
                and not it.get('note_read'):
            it['note_read'] = True
            hit = True
    if hit:
        row.items = json.dumps(items)
        db.session.commit()
    return hit


def plan_view(student, week=None, today=None, only_today=False):
    """The week with each block's progress and state (done / today / missed / later).
    ``only_today`` counts progress for today's blocks only (the study home)."""
    today = today or _today()
    row, items = plan(student, week)
    notes = _published_notes(items)
    out = []
    for it in items:
        if only_today and it['day'] != today.isoformat():
            continue
        done = _done_count(student, it)
        need = it['n'] or 1
        if it['kind'] == 'review':
            need = 10
        it = dict(it, done=min(done, need), need=need, complete=done >= need,
                  note=(it.get('subject_id'), it.get('topic')) in notes, note_read=bool(it.get('note_read')))
        # read first: the lesson before the questions, until it's opened (or the block is started)
        it['read_first'] = it['note'] and not it['note_read'] and not done
        day = it['day']
        it['state'] = ('done' if it['complete'] else 'today' if day == today.isoformat()
                       else 'missed' if day < today.isoformat() else 'later')
        out.append(it)
    days = []
    for d in range(7):
        day = (row.week + timedelta(days=d))
        days.append({'date': day, 'iso': day.isoformat(), 'blocks': [x for x in out if x['day'] == day.isoformat()],
                     'is_today': day == today})
    return {'week': row.week, 'days': days, 'items': out,
            'done': sum(1 for x in out if x['complete']), 'total': len(out),
            'today': [x for x in out if x['day'] == today.isoformat()]}
