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


_BULLET = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*)$")
_OPTS = re.compile(r"\bOptions?\s*:\s*(.+?)\s*\.?\s*$", re.I)
_ANS = re.compile(r"^\s*(?:\*\*)?\s*Ans(?:wer)?\s*[:.\-]\s*(.+?)\s*$", re.I)


def _question_cards(subject_id, topic, lines):
    """A note's worked examples as one card each: a question line with its
    options ("Q18: ... ______. Options: a, b, c, d") and the answer line after
    it ("Answer: c (C)"). Front: the question, with the options to pick from."""
    out, used = [], set()
    for k, line in enumerate(lines):
        m = _BULLET.match(line)
        if not m:
            continue
        text = m.group(1).replace('**', '').strip()
        om = _OPTS.search(text)
        if not om:
            continue
        opts = [o.strip(' .') for o in re.split(r",|;|\bor\b", om.group(1)) if o.strip(' .')]
        stem = _LABEL.sub('', text[:om.start()], count=1).strip()
        ans = None
        for j in range(k + 1, min(k + 3, len(lines))):       # the answer line right after
            am = _BULLET.match(lines[j]) or re.match(r"^(.*)$", lines[j])
            a = _ANS.match(am.group(1).replace('**', '')) if am else None
            if a:
                ans, aline = a.group(1), j
                break
        if not ans or len(opts) < 2 or len(opts) > 6 or not stem:
            continue
        word = re.sub(r"\s*\([A-F]\)\s*\.?$", '', ans).strip(' .')
        letter = re.search(r"\(([A-F])\)", ans) or re.fullmatch(r"\(?([A-F])\)?", word)
        pick = next((o for o in opts if o.lower() == word.lower()), None)
        if pick is None and letter and ord(letter.group(1)) - 65 < len(opts):
            pick = opts[ord(letter.group(1)) - 65]
        if pick is None:
            continue
        used.update((k, aline))
        key = hashlib.sha1(('%s|%s|q|%s' % (subject_id, topic, stem)).encode('utf-8')).hexdigest()
        out.append({'key': key, 'front': stem + '\nOptions: ' + ' | '.join(opts), 'back': '[b]' + pick + '[/b]',
                    'answer': pick})
    return out, used


def _card_options(c):
    """(question, options [[letter, text]], correct letter) for a note's worked-example card."""
    front = c.front or ''
    if '\nOptions: ' not in front:
        return None
    stem, rest = front.split('\nOptions: ', 1)
    opts = [o.strip() for o in rest.split(' | ') if o.strip()]
    ans = re.sub(r"\[/?b\]", '', c.back or '').strip()
    rows = [['ABCDEF'[n], o] for n, o in enumerate(opts[:6])]
    correct = next((L for L, o in rows if o.lower() == ans.lower()), '')
    return stem, rows, correct


def _fact_cards(subject_id, topic, body):
    """Cloze cards from a note's bullet lines that have a **bold** term, and one
    card per worked example (question line + answer line)."""
    lines = (body or '').splitlines()
    out, used = _question_cards(subject_id, topic, lines)
    for n, line in enumerate(lines):
        if n in used:
            continue
        m = _FACT_LINE.match(line)
        if not m:
            continue
        text = m.group(1).strip()
        terms = re.findall(r"\*\*([^*]+)\*\*", text)
        if not terms or len(text) > 400:
            continue
        term = terms[0]
        if not _usable_fact(text, term):
            continue
        front = text.replace('**' + term + '**', '[b]_____[/b]', 1).replace('**', '')
        back = re.sub(r"\*\*([^*]+)\*\*", r"[b]\1[/b]", text)
        key = hashlib.sha1(('%s|%s|%s' % (subject_id, topic, text)).encode('utf-8')).hexdigest()
        out.append({'key': key, 'front': front, 'back': back, 'answer': term})
    return out


_LABEL = re.compile(r"^\s*(?:Q(?:uestion)?|Ans(?:wer)?|Examples?|E\.?g|Note|Tip|Hint|Step|Solution|Exercise|"
                    r"Practice|Options?|Key|Remember|Rule)(?![a-z])\s*\d*\s*[:.)\-]?", re.I)


_ASK = re.compile(r"^\s*(?:Solve|Find|Calculate|Evaluate|Simplify|Determine|Factori[sz]e|Expand|Prove|Show|"
                  r"Express|Convert|Work out|Compute|Differentiate|Integrate|Explain|Describe|State|List|Name|"
                  r"Define|Give|Mention|Outline|Discuss|Which|What|Who|Whom|Whose|When|Where|Why|How)\b", re.I)


_QREF = re.compile(r"\bQ\d+\b|\bquestions?\s+\d+\b|\b(?:above|previous|this|that|the same)\s+(?:question|example|problem)\b", re.I)
_TIP_TERM = re.compile(r"^\s*(?:common\s+)?(?:mistakes?|errors?|pitfalls?|traps?|misconceptions?|wrong|incorrect|"
                       r"watch\s*out|warning|caution|careful|beware|tip|hint|note|nb|important|remember|why|why\s+not|"
                       r"don'?t|do\s+not|avoid|never|key\s+(?:idea|point)|summary|in\s+short|trick|shortcut)\b", re.I)
_MISTAKE = re.compile(r"\b(?:is|are)\s+(?:wrong|incorrect)\b|\bwrong\s+because\b|\bcommon\s+(?:mistake|error)\b|"
                      r"\bstudents\s+(?:often|usually|sometimes|tend)\b", re.I)


def _usable_fact(text, term):
    """Only real facts make cards: not a note's practice questions ("Q18: ...
    Options: ..."), their answer lines ("Answer: infallible (C)"), labels in
    bold ("Q18:", "Example:"), or lines where the blank would be the whole thing."""
    plain = re.sub(r"\*\*", '', text).strip()
    t = term.strip()
    if re.search(r"\boptions?\b", plain, re.I) or '___' in plain or re.search(r"\([A-E]\)", plain):
        return False                                   # a question, or an answer by its letter
    if '?' in t or _ASK.match(t) or _ASK.match(plain):
        return False                                   # an exercise ("Solve ...", "Find ...", "Which ...?")
    if t.endswith(':') or _LABEL.match(t) or _LABEL.match(plain):
        return False                                   # a label, or a Q / Answer / Example line
    if _QREF.search(plain):
        return False                                   # about a particular question ("In Q58 ..."): no sense on its own
    if _TIP_TERM.match(t) or _MISTAKE.search(plain):
        return False                                   # a "common mistake" / "watch out" tip, not a fact to recall
    rest = plain.replace(t, ' ', 1)
    return len(re.findall(r"[A-Za-z0-9]+", rest)) >= 2   # some sentence left to give a clue


def _fact_ok(c):
    """A saved fact card still passes (cards made before the check get dropped)."""
    if c.kind != 'fact' or _card_options(c):
        return True
    text = re.sub(r"\[b\](.*?)\[/b\]", r"**\1**", c.back or '')
    terms = re.findall(r"\*\*([^*]+)\*\*", text)
    return not terms or _usable_fact(text, terms[0])


def _shows_why(q):
    """Explanations show on cards as they do in practice: AI-written ones too
    (marked), except on set-novel questions, which the AI hasn't read."""
    if not q.explanation:
        return False
    return not (q.explanation_source == 'ai' and (q.section or '') == 'novel')


def _q_back(q):
    """The answer side of a question card: the correct option (and why)."""
    L = (q.correct_option or '').upper()
    opt = dict(q.options).get(L, '') if L else ''
    back = ('[b]%s.[/b] %s' % (L, opt)) if L else (q.answer_text or '')
    if _shows_why(q):
        back += '\n\n' + q.explanation
    return back


def _add_new_cards(student, subjects, today):
    """Make today's new cards (up to NEW_PER_DAY a day): recent mistakes first,
    then facts from published notes (weak topics first), then English vocab.
    Topics the student has studied on purpose (study_review) come first; the
    rest is filled as before, so a student who hasn't studied much still gets
    cards."""
    from utils import study_review as sr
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
        recent.sort(key=lambda qid: not sr.studied(student, qid))      # studied topics first (stable)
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
        learnt = sr.studied_labels(student, sub_ids)
        weak = set()
        for sid in sub_ids:
            weak |= {(sid, r['topic']) for r in study.topic_stats(student, sid) if r['weak']}
        notes.sort(key=lambda n: ((n.topic or '').strip().lower() not in learnt.get(n.subject_id, ()),
                                  (n.subject_id, n.topic) not in weak, n.subject_id, n.topic))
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
        base = study.usable(eng.id).filter(Q.section.in_(('synonyms', 'antonyms')), Q.question_type != 'theory',
                                           Q.passage_id.is_(None), ~Q.id.in_(list(have_q) or [-1]))
        mine = sr.studied_query(student, eng.id, base)
        pool = mine.order_by(db.func.random()).limit(room - len(new)).all() if mine is not None else []
        if len(pool) < room - len(new):                    # Synonyms/Antonyms not studied enough: any
            got = {q.id for q in pool}
            pool += [q for q in base.order_by(db.func.random()).limit(room - len(new)).all()
                     if q.id not in got][:room - len(new) - len(pool)]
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
    keep = _focus_ids(student)
    if keep is not None:                        # until JAMB is over: JAMB subjects only
        q = q.filter(StudyCard.subject_id.in_(keep or [-1]))
    cards = q.order_by(StudyCard.box, StudyCard.due, StudyCard.id).limit(DECK_MAX * 4).all()
    cards.sort(key=lambda c: not _learnt(student, c))      # studied topics first, then the rest as before
    cards = cards[:DECK_MAX]
    bad = [c for c in cards if not _fact_ok(c)]
    if bad:                                     # practice-question / answer lines from notes: not facts
        from models import db
        for c in bad:
            db.session.delete(c)
        db.session.commit()
        cards = [c for c in cards if c not in bad]
    return cards


def _learnt(student, card):
    """A card from a topic the student has studied on purpose."""
    from utils import study_review as sr
    if card.question_id:
        return card.question_id in sr.studied_ids(student, card.subject_id)
    return (card.topic or '').strip().lower() in sr.studied_labels(student).get(card.subject_id, ())


def _focus_ids(student):
    """The JAMB subject ids while study keeps to them, else None (no limit)."""
    from utils import study
    if not study.jamb_focus(student):
        return None
    ids = [r['id'] for r in study.jamb_subject_rows(student)]
    return ids or None


def deck_counts(student, today=None):
    """{'due': n, 'total': n, 'mastered': n} without creating cards."""
    from models import StudyCard
    today = today or _today()
    base = StudyCard.query.filter(StudyCard.student_id == student.id)
    keep = _focus_ids(student)
    if keep is not None:
        base = base.filter(StudyCard.subject_id.in_(keep))
    return {'due': base.filter(StudyCard.due.isnot(None), StudyCard.due <= today).count(),
            'total': base.count(), 'mastered': base.filter(StudyCard.box >= MASTERED_BOX).count()}


_REVIEW_READY = set()


def _log_review(card, knew):
    """Keep one row per flashcard answer (the student activity page shows how a
    session went). Never stops the grading: a school whose database can't take
    the row just loses the history."""
    from models import db, StudyCardReview
    try:
        key = str(db.engine.url)
        if key not in _REVIEW_READY:
            StudyCardReview.__table__.create(bind=db.engine, checkfirst=True)
            _REVIEW_READY.add(key)
        db.session.add(StudyCardReview(student_id=card.student_id, card_id=card.id, subject_id=card.subject_id,
                                       topic=(card.topic or '')[:150] or None, knew=bool(knew),
                                       created_at=card.last_at))
    except Exception:
        pass


def grade(card, knew, today=None):
    """Leitner step: knew it → next box (back in 1, 3, 7, 14 days; then
    mastered); didn't → box 1, back tomorrow."""
    from models import local_now
    today = today or _today()
    card.reps = (card.reps or 0) + 1
    card.last_at = local_now()
    _log_review(card, knew)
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
    qa = _card_options(c) if c.kind == 'fact' else None
    if qa:                                      # a note's worked example: pick an option, then see the answer
        stem, rows, correct = qa
        out['front'] = str(render(normalize(stem)))
        out['options'] = [[L, str(render(normalize(o)))] for L, o in rows]
        out['correct'] = correct
        out['back'] = str(render(normalize(c.back or '')))
    q = db.session.get(MockJAMBQuestion, c.question_id) if c.question_id else None
    if q is not None and q.question_type != 'theory':
        out['front'] = str(render(normalize(q.question_text or '')))
        out['options'] = [[L, str(render(normalize(v)))] for L, v in q.options if v and str(v).strip()]
        out['correct'] = (q.correct_option or '').upper()
        if _shows_why(q):
            out['why'] = str(render(normalize(q.explanation)))      # line breaks kept by CSS (pre-line), so \[ … \] stays intact
            out['why_ai'] = q.explanation_source == 'ai'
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


PLAN_VERSION = 3                # 3: weekly oral-forms and novel blocks for English
CATCH_UP_MAX = 3               # missed blocks carried into the next week

# Phases of the countdown to JAMB, by days left at the start of the week.
PHASES = (
    # (key, label, from days left (inclusive), topic blocks a day, paper days (0 = Monday), what it's for)
    ('build', 'Cover every topic', 91, 1, (6,), 'One topic a day, weakest first, so every topic gets covered.'),
    ('strengthen', 'Strengthen weak subjects', 31, 1, (6,), 'Weaker subjects get more days. A practice paper on Sundays.'),
    ('practice', 'Exam practice', 8, 2, (2, 6), 'Every topic you have studied comes back for revision, '
     'weakest first, with practice papers on Wednesday and Sunday.'),
    ('final', 'Final week', 0, 1, (2,), 'Light revision: one topic you haven\'t revised yet a day, flashcards, '
     'your mistakes and one last paper. Rest the day before.'),
)

# The final month: every topic the student has studied gets revised once
# before JAMB (see final_month), most-forgotten first.
FINAL_MONTH = 30               # days before JAMB
REVISE_BLOCK = 10              # questions in a "Revise for JAMB" block
MAX_PER_DAY = 4                # topic blocks a day when there's a lot left to revise


def phase_for(days_left):
    """The countdown phase for a number of days left, or None with no exam date."""
    if days_left is None or days_left < 0:
        return None
    for p in PHASES:
        if days_left >= p[2]:
            return p
    return PHASES[-1]


def phase_info(days_left):
    p = phase_for(days_left)
    return {'key': p[0], 'label': p[1], 'about': p[5]} if p else None


def subject_weights(student, subjects):
    """({subject id: weight}, {subject id: score}) — weaker subjects weigh more
    (from the projected score, or recent accuracy when there isn't one yet).
    Untried subjects count as weak."""
    from sqlalchemy import func
    from models import db, StudyAnswer
    from utils import study
    scores = {}
    try:
        pr = study.projection(student)
        for r in (pr or {}).get('subjects', []):
            if r.get('score') is not None and r.get('answered'):
                scores[r['id']] = r['score']
    except Exception:
        pass
    for sub in subjects:
        if sub.id in scores:
            continue
        n, c = (db.session.query(func.count(StudyAnswer.id), func.sum(func.cast(StudyAnswer.is_correct, db.Integer)))
                .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id == sub.id,
                        StudyAnswer.created_at >= _since()).one())
        scores[sub.id] = round(100 * (c or 0) / n) if n else 40
    scores = {sub.id: scores[sub.id] for sub in subjects}
    # 40% → 3.0, 60% → 2.0, 80% → 1.0, 90%+ → 0.5
    return {sid: max(0.5, (100 - min(sc, 100)) / 20.0) for sid, sc in scores.items()}, scores


def focus_subject(student, today=None):
    """The JAMB subject that needs the most work right now, for the weekly
    nudge: {'name', 'score', 'days_left', 'phase'} or None (no JAMB subjects,
    or JAMB is over)."""
    from utils import study
    if not study.jamb_focus(student, today):
        return None
    subs = my_subjects(student)
    if not subs:
        return None
    weights, scores = subject_weights(student, subs)
    best = max(subs, key=lambda x: (weights.get(x.id, 0), -scores.get(x.id, 0)))
    left = study.days_to_exam(today)
    ph = phase_for(left)
    return {'id': best.id, 'name': best.name, 'score': scores.get(best.id), 'days_left': left,
            'phase': ph[1] if ph else None}


def focus_line(f):
    """One sentence for the weekly nudge, e.g. "Physics needs you most (42%)."."""
    if not f:
        return ''
    out = '%s needs you most this week (%d%%).' % (f['name'], f['score'] or 0)
    if f['days_left'] is not None and f['days_left'] >= 0:
        out += ' %d day%s to JAMB%s.' % (f['days_left'], '' if f['days_left'] == 1 else 's',
                                       ' · ' + f['phase'] if f.get('phase') else '')
    return out


def _share_slots(weights, slots):
    """Split ``slots`` between subjects by weight (each gets at least one when
    there are enough), ordered so the same subject isn't twice running."""
    ids = list(weights)
    if not ids or slots <= 0:
        return []
    base = {i: (1 if slots >= len(ids) else 0) for i in ids}
    left = slots - sum(base.values())
    tot = sum(weights.values()) or 1
    raw = {i: left * weights[i] / tot for i in ids}
    for i in ids:
        base[i] += int(raw[i])
    rem = slots - sum(base.values())
    for i in sorted(ids, key=lambda i: (-(raw[i] - int(raw[i])), -weights[i]))[:rem]:
        base[i] += 1
    out, last = [], None
    pool = dict(base)
    while sum(pool.values()):
        choices = sorted([i for i in ids if pool[i] > 0], key=lambda i: (-pool[i], -weights[i]))
        pick = next((i for i in choices if i != last), choices[0])
        out.append(pick)
        pool[pick] -= 1
        last = pick
    return out


def _missed_last_week(student, week):
    """Topic blocks from last week's plan that weren't finished (latest first)."""
    from models import StudyPlan
    prev = StudyPlan.query.filter_by(student_id=student.id, week=week - timedelta(days=7)).first()
    if prev is None:
        return []
    try:
        items = json.loads(prev.items or '[]')
    except ValueError:
        return []
    out = []
    for it in reversed(items):
        if it.get('kind') != 'topic' or it.get('catchup') or not it.get('subject_id'):
            continue
        if _done_count(student, it) < (it.get('n') or 1):
            out.append(it)
        if len(out) >= CATCH_UP_MAX:
            break
    return out


def final_month(student, today=None):
    """Progress of the final-month revision, or None outside the last
    FINAL_MONTH days before JAMB (or with no JAMB date):
    {days_left, start, studied, revised, left, pct, next: [{subject_id, subject, topic}]}.
    A topic counts as revised once it's been practised since the month began."""
    from utils import study, study_review
    today = today or _today()
    exam = study.exam_date()
    if not exam or not (0 <= (exam - today).days <= FINAL_MONTH):
        return None
    start = exam - timedelta(days=FINAL_MONTH)
    rows = study_review.schedule(student, today)
    todo = _to_revise(rows, start)
    done = len(rows) - len(todo)
    return {'days_left': (exam - today).days, 'start': start.isoformat(), 'studied': len(rows), 'revised': done,
            'left': len(todo), 'pct': round(100 * done / len(rows)) if rows else 0,
            'next': [{'subject_id': r['subject_id'], 'subject': r['subject'], 'topic': r['topic']} for r in todo[:5]]}


def _to_revise(rows, start):
    """Schedule rows not practised since ``start``, most forgotten first, the
    same subject not twice running."""
    todo = sorted([r for r in rows if r['last'] < start.isoformat()],
                  key=lambda r: (r['memory'], r['accuracy'] if r['accuracy'] is not None else 0, r['topic'].lower()))
    out = []
    while todo:
        last = out[-1]['subject_id'] if out else None
        pick = next((r for r in todo if r['subject_id'] != last), todo[0])
        todo.remove(pick)
        out.append(pick)
    return out


def _slots_ahead(exam, frm):
    """Topic blocks the plan has room for from ``frm`` to the day before the
    rest day: topic days at each week's usual rate, one a day in the final week."""
    n, day = 0, frm
    while day < exam - timedelta(days=1):
        ph = phase_for((exam - week_start(day)).days)
        if ph[0] == 'final':
            n += 0 if day.weekday() in ph[4] else 1
        elif day.weekday() not in ph[4]:
            n += ph[3]
        day += timedelta(days=1)
    return n


def build_plan(student, week=None):
    """The week's blocks, counting down to the JAMB date when the school has set
    one (see PHASES): weaker subjects get more days, weakest topics first, and
    blocks missed last week come first. Without a date: one block a day."""
    from utils import study
    week = week or week_start()
    subjects = my_subjects(student)
    exam = study.exam_date()
    days_left = (exam - week).days if exam else None
    if days_left is not None and days_left < 0:
        exam, days_left = None, None
    ph = phase_for(days_left)
    per_day = ph[3] if ph else 1
    paper_days = set(ph[4]) if ph else {6}
    papers_ok = len(subjects) >= 2 and days_left is not None and days_left <= 60
    weights, _scores = subject_weights(student, subjects) if subjects else ({}, {})
    by_id = {sub.id: sub for sub in subjects}
    queues = {sub.id: _topic_queue(student, sub.id) for sub in subjects}
    used = {sub.id: 0 for sub in subjects}
    today = _today()
    final = exam is not None and days_left <= FINAL_MONTH
    revise = []
    if final and subjects:              # the final month: revise every topic studied, most forgotten first
        from utils import study_review
        start = exam - timedelta(days=FINAL_MONTH)
        revise = [r for r in _to_revise(study_review.schedule(student, max(today, week)), start) if r['subject_id'] in by_id]
        ahead = _slots_ahead(exam, max(today, week))
        if ph[0] != 'final' and ahead and len(revise) > ahead:
            per_day = min(MAX_PER_DAY, -(-per_day * len(revise) // ahead))      # more a day to fit them all in
    days = []
    for d in range(7):
        day = week + timedelta(days=d)
        if exam and day > exam:
            break
        if week == week_start(today) and day < today:
            continue            # made mid-week (a rebuild): plan from today on, nothing on days already gone
        if exam and day == exam:
            days.append((day, 'exam'))
        elif exam and day == exam - timedelta(days=1):
            days.append((day, 'rest'))
        elif d in paper_days:
            days.append((day, 'paper' if papers_ok else ('review' if d == 6 else 'topic')))
        elif ph and ph[0] == 'final':
            days.append((day, 'review'))
        else:
            days.append((day, 'topic'))
    room = sum(per_day for _day, kind in days if kind == 'topic')
    light = sum(1 for _day, kind in days if kind == 'review') if final and ph[0] == 'final' else 0
    catch = [c for c in (_missed_last_week(student, week) if subjects else []) if c.get('subject_id') in by_id]
    catch = catch[:max(0, min(CATCH_UP_MAX, room - len(subjects)))] if room > len(subjects) else []
    rv = [{'kind': 'topic', 'subject_id': r['subject_id'], 'subject': r['subject'], 'topic': r['topic'],
           'n': REVISE_BLOCK, 'revise': True, 'why': 'Revise for JAMB'} for r in revise[:room + light - len(catch)]]
    order = _share_slots(weights, max(0, room - len(catch) - len(rv)))
    weakest = max(weights, key=weights.get) if len(weights) > 1 else None
    blocks = [{'kind': 'topic', 'subject_id': c['subject_id'], 'subject': c.get('subject'), 'topic': c.get('topic'),
               'n': c.get('n') or PLAN_BLOCK, 'catchup': True, 'why': 'Missed last week'} for c in catch]
    blocks += rv
    for sid in order:
        q = queues.get(sid) or []
        topic = q[used[sid] % len(q)] if q else None
        used[sid] += 1
        blocks.append({'kind': 'topic', 'subject_id': sid, 'subject': by_id[sid].name, 'topic': topic, 'n': PLAN_BLOCK,
                       'why': 'Your weakest subject' if sid == weakest else ''})
    _english_blocks(student, blocks, by_id)
    items, k = [], 0
    for day, kind in days:
        iso = day.isoformat()
        if kind == 'topic':
            for _ in range(per_day):
                if k < len(blocks):
                    items.append(dict(blocks[k], day=iso))
                    k += 1
        elif kind == 'paper':
            items.append({'day': iso, 'kind': 'paper', 'subject': 'Practice paper', 'topic': None, 'n': 0})
        elif kind == 'review':
            items.append({'day': iso, 'kind': 'review', 'subject': 'Review', 'topic': 'Flashcards and mistakes', 'n': 0})
            if light and k < len(blocks) and blocks[k].get('revise'):     # final week: one topic a day
                items.append(dict(blocks[k], day=iso))
                k += 1
        elif kind == 'rest':
            items.append({'day': iso, 'kind': 'rest', 'subject': 'Rest day', 'topic': 'Rest, pack your things and sleep early', 'n': 0})
        else:
            items.append({'day': iso, 'kind': 'exam', 'subject': 'JAMB day', 'topic': 'Good luck! You have prepared for this.', 'n': 0})
    for it in items:
        it['v'] = PLAN_VERSION
        if final:
            it['fm'] = True             # made for the final month (see _stale)
    return items


def _english_blocks(student, blocks, by_id):
    """Every week: one oral-forms block (the weakest sound's oral form) and one
    novel block (this week's chapters), in place of two ordinary English
    blocks. Revision and catch-up blocks are left alone."""
    from utils import english_revision as er
    try:
        eng = [sid for sid in by_id if er.is_english(sid)]
        if not eng:
            return
        sid = eng[0]
        slots = [i for i, b in enumerate(blocks) if b.get('subject_id') == sid
                 and not b.get('revise') and not b.get('catchup')]
        want = []
        focus = er.weakest_sound(student, sid)
        oral = focus['topic'] if focus else er.ORAL_ALL
        if not any(b.get('topic') in er.ORAL_TOPICS + (er.ORAL_ALL,) for b in blocks):
            want.append({'topic': oral, 'why': (focus['why'] if focus else 'Oral forms: 10 marks in every JAMB'),
                         'oral': True})
        from utils import novel_plan
        p = novel_plan.plan(student)
        if p and not any((b.get('topic') or '').startswith(er.NOVEL) for b in blocks):
            nums = [c['number'] for c in p['this_week']]
            topic = er.novel_topic(nums[0]) if nums and len(nums) == 1 else er.NOVEL
            want.append({'topic': topic, 'why': novel_plan.line(p) if not p['finished'] else 'The novel: 10 marks in every JAMB',
                         'novel': True})
        for w in want:
            b = {'kind': 'topic', 'subject_id': sid, 'subject': by_id[sid].name, 'n': PLAN_BLOCK}
            b.update(w)
            if slots:
                blocks[slots.pop()] = b
            else:
                blocks.insert(0, b)
    except Exception:
        from models import db
        db.session.rollback()


def road(student, today=None):
    """Week by week from now to the JAMB date, one line per phase: what each
    stretch is for, how many weeks it lasts, and which one is now."""
    from utils import study
    exam = study.exam_date()
    today = today or _today()
    if not exam or exam < today:
        return []
    now = week_start(today)
    weeks, wk = [], now
    while wk <= exam and len(weeks) < 80:
        weeks.append((wk, phase_for((exam - wk).days)))
        wk += timedelta(days=7)
    out = []
    for wk, ph in weeks:
        if out and out[-1]['phase'] == ph[0]:
            out[-1]['weeks'] += 1
            out[-1]['is_now'] = out[-1]['is_now'] or wk == now
            continue
        out.append({'phase': ph[0], 'label': ph[1], 'about': ph[5], 'from': wk, 'weeks': 1, 'is_now': wk == now})
    return out


def _in_final_month(items):
    from utils import study
    exam = study.exam_date()
    if not exam:
        return False
    try:
        from datetime import date
        week = week_start(date.fromisoformat(items[0]['day']))
    except (KeyError, ValueError, TypeError):
        return False
    return 0 <= (exam - week).days <= FINAL_MONTH


def _stale(items, student):
    """A saved week made by an older planner, or one that plans a subject the
    student no longer takes for JAMB (or topics when they have no JAMB subjects)."""
    if items and any(it.get('v') != PLAN_VERSION for it in items):
        return True
    if items and not items[0].get('fm') and _in_final_month(items):
        return True                     # made before the final month began: make it again with revision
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


def _final_safe(student, today):
    from models import db
    try:
        return final_month(student, today)
    except Exception:
        db.session.rollback()
        return None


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
        if it['kind'] in ('rest', 'exam'):          # nothing to tick off
            out.append(dict(it, done=0, need=0, complete=False, note=False, note_read=False, read_first=False,
                            state=it['kind']))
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
    from utils import study
    exam = study.exam_date()
    left = (exam - today).days if exam else None
    ticks = [x for x in out if x['kind'] not in ('rest', 'exam')]
    return {'week': row.week, 'days': days, 'items': out,
            'done': sum(1 for x in ticks if x['complete']), 'total': len(ticks),
            'phase': phase_info(left), 'road': road(student, today),
            'catchup': sum(1 for x in out if x.get('catchup')),
            'final': _final_safe(student, today),
            'today': [x for x in out if x['day'] == today.isoformat()]}


# ---- weekly goal -----------------------------------------------------------------
def _goal_target(score):
    """Questions for the week: more when the subject is weak."""
    if score is None or score < 40:
        return 80
    if score < 60:
        return 60
    return 40


def week_goal(student, today=None):
    """This week's goal in the focus JAMB subject: {subject_id, subject, target,
    done, pct, met, just_met, days_left, line} or None (JAMB over, or no JAMB
    subjects). ``done`` counts different questions answered this week."""
    from datetime import datetime, timedelta
    from models import db, local_now, Subject, StudyAnswer, StudyWeekGoal
    now = local_now()
    today = today or now.date()
    monday = today - timedelta(days=today.weekday())
    try:
        StudyWeekGoal.__table__.create(bind=db.engine, checkfirst=True)
        g = StudyWeekGoal.query.filter_by(student_id=student.id, week_start=monday).first()
        if g is None:
            f = focus_subject(student, today)
            if not f:
                return None
            g = StudyWeekGoal(student_id=student.id, week_start=monday, subject_id=f['id'],
                              target=_goal_target(f.get('score')))
            db.session.add(g)
            db.session.commit()
    except Exception:
        db.session.rollback()
        return None
    from utils import study
    if not study.jamb_focus(student, today):
        return None
    sub = db.session.get(Subject, g.subject_id)
    start = datetime.combine(monday, datetime.min.time())
    done = (db.session.query(db.func.count(db.distinct(StudyAnswer.question_id)))
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id == g.subject_id,
                    StudyAnswer.created_at >= start, StudyAnswer.created_at < start + timedelta(days=7))
            .scalar() or 0)
    met = done >= g.target
    just_met = False
    if met and g.met_at is None:
        g.met_at = now
        just_met = True
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
    name = sub.name if sub else 'your focus subject'
    left = 6 - today.weekday()
    if met:
        line = 'Well done! You hit your %s goal for this week. 🎉' % name
    else:
        more = g.target - done
        line = '%d more %s question%s this week%s.' % (
            more, name, '' if more == 1 else 's',
            '' if left <= 0 else ' · %d day%s left' % (left, '' if left == 1 else 's'))
    return {'subject_id': g.subject_id, 'subject': name, 'target': g.target, 'done': min(done, g.target),
            'answered': done, 'pct': min(100, round(100 * done / g.target)) if g.target else 0,
            'met': met, 'just_met': just_met, 'days_left': left, 'line': line}
