"""Learn in steps: one topic's notes taken a small piece at a time.

A note is cut into steps (a rule or two each). After reading a step the
student answers real past questions on just that step; once they get most of
them right (MASTER_RIGHT of the last MASTER_OF tries), the next step opens.
The last step, "Put it all together", mixes every question on the topic.

Where the steps come from:
- lines like ``=== Step: Rules 1 and 2 ===`` in the note (in its "Easy ways
  to remember" part, or else in the notes themselves); teachers can add, move
  or rename them;
- otherwise the note's own ``##`` sections (or the ``###`` sub-topics of a
  single "Key ideas" section, as AI-written notes have).

Which questions go with which step: a teacher's choice, else Claude's match
(run once per question, see ``ai_match``), else, for the ready-made English
notes, the word patterns in ``english_notes.STEP_RULES``. Questions that fit
no step only come up in the final step. Progress is worked out from the
student's saved answers, so practising anywhere counts.
"""
from __future__ import annotations

import json
import random
import re

MASTER_OF = 10         # look at the last 10 tries on a step's questions...
MASTER_RIGHT = 8       # ...and want 8 of them right (a step with fewer: 80%, rounded up)
ROUND = 10             # questions in one round (all of them when a step has fewer)
REVIEW_SHARE = 0.3     # of a full round: questions answered twice already (missed ones first),
                       # practice that counts neither for nor against the step
# Steps were 4 of the last 5 before; a step mastered that way stays mastered.
OLD_OF, OLD_RIGHT = 5, 4
OLD_FINAL_OF, OLD_FINAL_RIGHT = 10, 8
SINCE_KEY = 'topic_steps_round10_after_answer'
FINAL_OF, FINAL_RIGHT = 20, 16     # 'Put it all together': 16 of the last 20
FINAL_KEY = 'all'
FINAL_TITLE = 'Put it all together'

STEP_LINE = re.compile(r"^[ \t]*=+[ \t]*step[ \t]*:[ \t]*(.+?)[ \t]*=+[ \t]*$", re.I | re.M)
_H2 = re.compile(r"(?m)^##(?!#)[ \t]+(.+?)[ \t]*$")
_H3 = re.compile(r"(?m)^###(?!#)[ \t]+(.+?)[ \t]*$")
_INTRO = ('in one minute', 'what ', 'introduction', 'overview')
_REVIEW = ('try these', 'answers', 'quick summary', 'summary', 'quick revision', 'worked examples',
           'practice', 'how jamb asks')
_SUMMARY = ('quick summary', 'summary', 'quick revision')


def slug(title):
    s = re.sub(r"[^a-z0-9]+", '-', re.sub(r"[*_`]", '', str(title or '')).lower()).strip('-')
    return s[:60] or 'step'


def _clean_title(t):
    return re.sub(r"\s+", ' ', re.sub(r"[*_`#]|🧠", '', t or '')).strip(' :-')


def _sections(md, rx=_H2):
    """[(heading or None, text)] — text includes its own heading line."""
    out, last, head = [], 0, None
    for m in rx.finditer(md):
        if m.start() > last or head is not None:
            out.append((head, md[last:m.start()]))
        head, last = m.group(1), m.start()
    out.append((head, md[last:]))
    return [(h, t) for h, t in out if t.strip()]


def _is(head, words):
    h = _clean_title(head).lower()
    return any(h.startswith(w) for w in words)


def parse(body):
    """The note as {'intro': md, 'steps': [{'key','title','md'}], 'review': md},
    or None when it can't be cut into at least two steps."""
    from utils.topic_notes import split
    full, tricks = split(body)
    src = next((x for x in (tricks, full) if x and STEP_LINE.search(x)), None)
    intro, steps, review = '', [], []
    if src:
        parts = STEP_LINE.split(src)
        intro = parts[0].strip()
        for i in range(1, len(parts) - 1, 2):
            steps.append({'title': _clean_title(parts[i]), 'md': parts[i + 1].strip()})
        if steps:                         # self-check / summary sections at the end go to the last step
            keep = []
            for head, text in _sections(steps[-1]['md']):
                if head and _is(head, _REVIEW):
                    if _is(head, _SUMMARY):
                        review.append(text)
                else:
                    keep.append(text)
            steps[-1]['md'] = ''.join(keep).strip()
            if src is tricks and full and not _english_builtin(steps):
                review.extend(_attach_full(steps, full))
    else:
        text = tricks or full
        teach = []
        for head, sec in _sections(text):
            if head is None or _is(head, _INTRO):
                intro += sec
            elif _is(head, _REVIEW) or _is(head, ('common traps',)):
                if _is(head, _SUMMARY + ('common traps',)):
                    review.append(sec)
            else:
                teach.append((head, sec))
        if len(teach) == 1:               # AI layout: one "Key ideas" with ### sub-topics
            subs = [(h, t) for h, t in _sections(teach[0][1], _H3) if h]
            if len(subs) >= 2:
                teach = subs
        if len(teach) > 6:                # too many small sections: two at a time
            teach = [(teach[i][0] + (' and ' + teach[i + 1][0] if i + 1 < len(teach) else ''),
                      teach[i][1] + (teach[i + 1][1] if i + 1 < len(teach) else ''))
                     for i in range(0, len(teach), 2)]
        steps = [{'title': _clean_title(h), 'md': t.strip()} for h, t in teach]
    steps = [s for s in steps if s['title'] and s['md']]
    if len(steps) < 2:
        return None
    seen = set()
    for s in steps:
        k = slug(s['title'])
        while k in seen or k == FINAL_KEY:
            k += '-2'
        seen.add(k)
        s['key'] = k
    return {'intro': intro.strip(), 'steps': steps, 'review': ''.join(review).strip()}


def _english_builtin(steps):
    """The ready-made English notes' own steps: each already teaches its rule in
    full, and they are kept small."""
    from utils import english_notes
    known = getattr(english_notes, 'STEP_KEYS', None)
    if known is None:             # the English notes are being loaded: these are theirs
        return True
    keys = []
    for st in steps:
        k = slug(_clean_title(st['title']))
        while k in keys:
            k += '-2'
        keys.append(k)
    return keys in list(known.values())


_HEAD_STOP = {'and', 'of', 'the', 'in', 'to', 'its', 'their', 'a', 'on', 'for', 'with', 'by'}


def _attach_full(steps, full):
    """Steps written as memory tricks get the full notes they stand for: each
    ``##`` section of the notes goes, in order, to the step whose words it
    shares most, so a step teaches everything its questions ask before its
    tricks. Returns the notes' "Common traps" sections for the final step."""
    secs, traps = [], []
    for head, text in _sections(full):
        if head is None or _is(head, _INTRO):
            continue
        if _is(head, ('common traps',)):
            traps.append(text)
        elif not _is(head, _REVIEW):
            secs.append(text)
    k = len(steps)
    if not secs or k < 1:
        return traps
    for st in steps:
        st['trick'] = st['md']
    weights = _step_terms({'steps': steps})
    words = [_words(t) for t in secs]
    score = [[sum(w.get(t, 0) for t in ws) for w in weights] for ws in words]
    # a section whose heading shares a word with a step's title (even short ones like "pH") belongs there
    tok = lambda t: {_stem(w) for w in re.findall(r"[a-z0-9]{2,}", (t or '').lower())} - _HEAD_STOP
    titles = [tok(st['title']) | tok((re.match(r"\s*##\s*([^\n🧠]*)", st['trick']) or [None, ''])[1])
              for st in steps]
    for i, sec in enumerate(secs):
        head = tok((re.match(r"\s*##\s*(.*)", sec) or [None, ''])[1])
        for j, tt in enumerate(titles):
            score[i][j] += 6 * len(head & tt)
    n = len(secs)
    if n < k:                     # fewer sections than steps: each step gets its best section
        groups = [[max(range(n), key=lambda i: score[i][j])] for j in range(k)]
        for i in range(n):        # and every section is in some step
            if not any(i in g for g in groups):
                j = max(range(k), key=lambda j: score[i][j])
                groups[j] = sorted(groups[j] + [i])
    else:                         # n >= k: split in order, every step gets at least one
        NEG = float('-inf')
        best = [[NEG] * (k + 1) for _ in range(n + 1)]
        back = [[0] * (k + 1) for _ in range(n + 1)]
        best[0][0] = 0.0
        for i in range(1, n + 1):
            for j in range(1, min(i, k) + 1):
                for c in ((j - 1, j) if i > 1 else (j - 1,)):     # section i-1 starts step j-1, or continues it
                    if c == j and best[i - 1][j] == NEG or c == j - 1 and best[i - 1][j - 1] == NEG:
                        continue
                    v = best[i - 1][c] + score[i - 1][j - 1]
                    if v > best[i][j]:
                        best[i][j], back[i][j] = v, c
        groups = [[] for _ in range(k)]
        i, j = n, k
        while i > 0:
            groups[j - 1].insert(0, i - 1)
            j = back[i][j]
            i -= 1
    for st, g in zip(steps, groups):
        if g:
            st['md'] = (''.join(secs[i] for i in g).strip() + '\n\n' + st['trick']).strip()
    return traps


# ---- which questions go with which step ------------------------------------
def pool(subject_id, topic):
    """The topic's objective past questions (same set as its notes page)."""
    from utils.topic_notes import topic_questions
    return [q for q in topic_questions(subject_id, topic) if q.correct_option]


def _plain(q):
    """Question || option | option ... in lower case, underline marks kept."""
    opts = ' | '.join((getattr(q, 'option_%s' % c) or '') for c in 'abcde' if getattr(q, 'option_%s' % c))
    return ('%s || %s' % (q.question_text or '', opts)).lower()


def _rules(topic, keys):
    """The built-in word patterns, when the note still has the built-in steps."""
    from utils import english_notes
    rules = english_notes.STEP_RULES.get(topic)
    want = english_notes.STEP_KEYS.get(topic)
    if not rules or not want or list(keys) != list(want):
        return None
    return rules


# ---- matching by shared words (any subject, no AI) ---------------------------
_STOP = set("""about above after again against also among answer because been before being below between both
called cannot could does doing down during each either every following from further given have having here
into itself just less made make many more most much must never only other over same should since some such
than that their them then there these they this those through under until upon very want were what when where
which while whose will with within without would your yours correct option options question questions true
false following statement statements best which shown figure value values find calculate number given used
use using unit units""".split())


def _stem(w):
    for end in ('ations', 'ation', 'ings', 'ing', 'ies', 'ied', 'es', 'ed', 'ly', 's'):
        if len(w) - len(end) >= 4 and w.endswith(end):
            return w[:-len(end)] + ('y' if end in ('ies', 'ied') else '')
    return w


def _words(text):
    return {_stem(w) for w in re.findall(r"[a-z][a-z\-]{3,}", (text or '').lower()) if w not in _STOP}


def _step_terms(parsed):
    """Per step {term: weight}: words used in that step, rarer across steps =
    heavier; words in its title or in bold count double."""
    import math
    raw = []
    for st in parsed['steps']:
        md = st['md'] or ''
        marked = re.findall(r"\*\*(.+?)\*\*", md) + re.findall(r"^#+\s*(.+)$", md, re.M)
        strong = _words(st['title']) | _words(' '.join(marked))
        raw.append((_words(md) | strong, strong))
    n = len(raw)
    df = {}
    for terms, _st in raw:
        for t in terms:
            df[t] = df.get(t, 0) + 1
    out = []
    for terms, strong in raw:
        out.append({t: math.log(1 + n / df[t]) * (2 if t in strong else 1) for t in terms if df[t] < n or n == 1})
    return out


def word_match(parsed, qs, min_score=1.6, margin=1.3):
    """{question_id: step_key} for questions whose words clearly point to one
    step (best score at least ``min_score`` and ``margin`` times the next)."""
    weights = _step_terms(parsed)
    keys = [st['key'] for st in parsed['steps']]
    out = {}
    for q in qs:
        words = _words(_plain(q) + ' ' + (getattr(q, 'explanation', '') or ''))
        scores = sorted(((sum(w.get(t, 0) for t in words), i) for i, w in enumerate(weights)), reverse=True)
        if not scores:
            continue
        best, i = scores[0]
        nxt = scores[1][0] if len(scores) > 1 else 0
        if best >= min_score and best >= margin * nxt:
            out[q.id] = keys[i]
    return out


def step_map(subject_id, topic, parsed, qs=None):
    """{question_id: step_key or ''} for the topic's questions."""
    from models import TopicStepTag
    keys = [s['key'] for s in parsed['steps']]
    qs = pool(subject_id, topic) if qs is None else qs
    tags = {}
    for t in TopicStepTag.query.filter_by(subject_id=subject_id, topic=topic).all():
        if t.step_key == '' or t.step_key in keys:
            if t.question_id not in tags or t.source == 'staff':
                tags[t.question_id] = t.step_key
    rules = _rules(topic, keys)
    out, rest = {}, []
    for q in qs:
        if q.id in tags:
            out[q.id] = tags[q.id]
            continue
        k = ''
        if rules:
            text = _plain(q)
            for n, rx in rules:
                if (rx(text) if callable(rx) else rx.search(text)):
                    k = keys[n - 1]
                    break
        out[q.id] = k
        if not k and not rules:
            rest.append(q)
    if rest:                                     # no teacher, Claude or built-in rule: shared words
        out.update(word_match(parsed, rest))
    return out


def untagged(subject_id, topic, parsed, qs=None):
    """Questions Claude hasn't matched to these steps yet."""
    from models import TopicStepTag
    keys = set(s['key'] for s in parsed['steps'])
    done = {t.question_id for t in TopicStepTag.query.filter_by(subject_id=subject_id, topic=topic).all()
            if t.step_key == '' or t.step_key in keys}
    return [q for q in (pool(subject_id, topic) if qs is None else qs) if q.id not in done]


# ---- progress ---------------------------------------------------------------
def _latest(student, qids):
    """Every try on these questions, newest first: [(question_id, right)]."""
    from models import StudyAnswer
    if not qids:
        return []
    rows = (StudyAnswer.query.with_entities(StudyAnswer.question_id, StudyAnswer.is_correct)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(list(qids)),
                    StudyAnswer.mode != 'theory')
            .order_by(StudyAnswer.id.desc()).limit(200).all())
    return [(a, bool(b)) for a, b in rows]


def _latest_ids(student, qids):
    """As _latest, with each answer's id, whether it was right as marked and
    whether it counts: [(question_id, counts_as_right, answer_id, right, counts)].

    Only the first two tries at a question count towards mastering a step: a
    3rd or later try is review (a right answer may be remembered), left out of
    the step's last tries either way (see _verdict). It counts when it was on
    new numbers (a variant) or every question in the step has already been
    answered at least twice (nothing fresh is left)."""
    from models import StudyAnswer
    from utils import study_fresh as sf
    if not qids:
        return []
    rows = (StudyAnswer.query.with_entities(StudyAnswer.question_id, StudyAnswer.is_correct, StudyAnswer.id)
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(list(qids)),
                    StudyAnswer.mode != 'theory')
            .order_by(StudyAnswer.id).limit(2000).all())
    count = {}
    for a, _b, _c in rows:
        count[a] = count.get(a, 0) + 1
    exhausted = _fresh_left(count, qids) == 0
    variants = sf.variant_ids(student) if not exhausted and any(v >= 3 for v in count.values()) else set()
    nth, out = {}, []
    for a, b, c in rows:
        nth[a] = nth.get(a, 0) + 1
        counts = nth[a] <= 2 or exhausted or c in variants
        out.append((a, bool(b) and counts, c, bool(b), counts))
    out.reverse()
    return out[:200]


def _fresh_left(count, qids):
    """Questions a right answer still fully counts on: answered under twice."""
    return sum(1 for q in set(qids) if count.get(q, 0) < 2)


def _tries_per_question(student, qids):
    from models import db, StudyAnswer
    if not qids:
        return {}
    rows = (db.session.query(StudyAnswer.question_id, db.func.count(StudyAnswer.id))
            .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(list(qids)),
                    StudyAnswer.mode != 'theory')
            .group_by(StudyAnswer.question_id).all())
    return {a: int(n) for a, n in rows}


def _changed_after():
    """The last answer saved under the old 4-of-5 rule (fixed the first time
    the new rule runs). Answers up to it can still have mastered a step."""
    from models import db, SchoolSettings, StudyAnswer
    try:
        v = SchoolSettings.get(SINCE_KEY)
        if v not in (None, ''):
            return int(v)
        top = db.session.query(db.func.max(StudyAnswer.id)).scalar() or 0
        SchoolSettings.set(SINCE_KEY, str(top), 'string', 'Learn in steps moved to 8 of 10 after this answer')
        db.session.commit()
        return top
    except Exception:
        return 0


def _want(need, of, right):
    """How many of ``need`` must be right: ``right`` of a full round, else 80%."""
    import math
    return right if need >= of else max(1, math.ceil(need * right / of))


def _verdict(tries, size, of, right):
    need = min(of, size)
    if size == 0:
        return {'done': True, 'right': 0, 'of': 0, 'tried': 0}
    # review tries (3rd and later at a question) are skipped: neither right nor a miss
    last = [t for t in tries if len(t) < 5 or t[4]][:need]
    got = sum(1 for t in last if t[1])
    want = _want(need, of, right)
    return {'done': len(last) >= need and got >= want, 'right': got, 'of': len(last), 'tried': len(tries),
            'need': need, 'want': want}


def progress(student, subject_id, topic, note=None):
    """The steps with each one's state, for the student pages. None when the
    note can't be taught in steps."""
    from utils import topic_notes as tn
    note = note or tn.note_for(subject_id, topic, published_only=True)
    parsed = parse(note.body) if note is not None else None
    if not parsed:
        return None
    qs = pool(subject_id, topic)
    smap = step_map(subject_id, topic, parsed, qs)
    out, open_seen, cut = [], False, None
    for i, s in enumerate(parsed['steps']):
        ids = [q for q, k in smap.items() if k == s['key']]
        tries = _latest_ids(student, ids)
        v = _verdict(tries, len(ids), MASTER_OF, MASTER_RIGHT)
        if not v['done'] and ids and tries and tries[-1][2] <= (cut if cut is not None else (cut := _changed_after())):
            if _verdict([t for t in tries if t[2] <= cut], len(ids), OLD_OF, OLD_RIGHT)['done']:
                v['done'] = True                          # mastered under the old rule
        state = 'done' if v['done'] and ids else ('open' if not open_seen else 'locked')
        if not ids and not open_seen:
            state = 'read'                # nothing to answer: read it and go on
        if state in ('open',):
            open_seen = True
        md = (parsed['intro'] + '\n\n' + s['md']) if i == 0 and parsed['intro'] else s['md']
        out.append({'key': s['key'], 'title': s['title'], 'n': len(ids), 'state': state, 'html': str(tn.render(md)),
                    'right': v['right'], 'of': v['of'], 'tried': v['tried'], 'need': v.get('need', 0),
                    'want': v.get('want', 0), 'num': i + 1})
    all_ids = list(smap)
    tries = _latest_ids(student, all_ids)
    v = _verdict(tries, len(all_ids), FINAL_OF, FINAL_RIGHT)
    if not v['done'] and all_ids and tries and tries[-1][2] <= (cut if cut is not None else (cut := _changed_after())):
        if _verdict([t for t in tries if t[2] <= cut], len(all_ids), OLD_FINAL_OF, OLD_FINAL_RIGHT)['done']:
            v['done'] = True                              # mastered under the old 8-of-10 rule
    final = {'key': FINAL_KEY, 'title': FINAL_TITLE, 'n': len(all_ids), 'num': len(out) + 1,
             'state': ('locked' if open_seen else 'done' if v['done'] and all_ids else 'open'),
             'html': str(tn.render(parsed['review'])) if parsed['review'] else '',
             'right': v['right'], 'of': v['of'], 'tried': v['tried'], 'need': v.get('need', 0),
             'want': v.get('want', 0)}
    if not all_ids:
        final['state'] = 'read' if not open_seen else 'locked'
    out.append(final)
    done = sum(1 for s in out if s['state'] in ('done',))
    current = next((s['key'] for s in out if s['state'] in ('open', 'read')), None)
    return {'topic': topic, 'steps': out, 'current': current, 'done': done, 'total': len(out),
            'mastered': all(s['state'] == 'done' or (s['n'] == 0 and s['state'] != 'locked') for s in out),
            'untagged': len(untagged(subject_id, topic, parsed, qs)), 'questions': len(qs)}


def round_set(student, subject_id, topic, key, n=ROUND, rng=None):
    """Questions for one round of a step. A full round mixes counting
    questions (answered under twice: missed last time, then never tried, then
    right once) with about 30% review (answered twice already: missed ones
    first, then the longest ago), so hard questions keep coming back. When one
    kind runs short, the other fills the round; see review_ids for which is
    which."""
    from utils import topic_notes as tn
    rng = rng or random.Random()
    note = tn.note_for(subject_id, topic, published_only=True)
    parsed = parse(note.body) if note is not None else None
    if not parsed:
        return []
    qs = pool(subject_id, topic)
    smap = step_map(subject_id, topic, parsed, qs)
    ids = list(smap) if key == FINAL_KEY else [q for q, k in smap.items() if k == key]
    if not ids:
        return []
    last = {}
    for qid, ok in _latest(student, ids):     # newest first: keep the newest try per question
        last.setdefault(qid, ok)
    order = {qid: i for i, (qid, _ok) in enumerate(_latest(student, ids))}
    tries = _tries_per_question(student, ids)
    counts = [q for q in ids if tries.get(q, 0) < 2]
    wrong = [q for q in counts if last.get(q) is False]
    fresh = [q for q in counts if q not in last]
    once = [q for q in counts if last.get(q) is True]
    rep_wrong = [q for q in ids if q not in counts and last.get(q) is False]
    old = sorted([q for q in ids if q not in counts and last.get(q) is not False], key=lambda q: -order.get(q, 0))
    for part in (wrong, fresh, once, rep_wrong):
        rng.shuffle(part)
    size = (FINAL_OF if key == FINAL_KEY else n)
    counting, review = wrong + fresh + once, rep_wrong + old
    n_review = int(round(size * REVIEW_SHARE)) if len(ids) >= size else 0
    n_review = max(n_review, size - len(counting))
    pick = (counting[:size - min(n_review, len(review))] + review)[:size]
    rng.shuffle(pick)
    by = {q.id: q for q in qs}
    return [by[i] for i in pick if i in by]


def step_info(student, subject_id, topic, key):
    """One step as the question round needs it: label, lesson HTML and how many
    of the round must be right. None when there's no such step."""
    pr = progress(student, subject_id, topic)
    for s in (pr or {}).get('steps', []):
        if s['key'] == key:
            of, right = (FINAL_OF, FINAL_RIGHT) if key == FINAL_KEY else (MASTER_OF, MASTER_RIGHT)
            need = min(of, s['n'])
            want = _want(need, of, right)
            label = s['title'] if key == FINAL_KEY else 'Step %d: %s' % (s['num'], s['title'])
            return {'key': key, 'label': label, 'title': s['title'], 'num': s['num'], 'html': s['html'],
                    'need': need, 'want': want, 'last': key == pr['steps'][-1]['key'],
                    'total': pr['total']}
    return None


def review_ids(student, qids):
    """Of these step questions, the ones a try doesn't count on (answered twice
    already while fresh ones are left): shown as "Review" in a round."""
    tries = _tries_per_question(student, qids)
    if _fresh_left(tries, qids) == 0:
        return set()
    return {q for q in qids if tries.get(q, 0) >= 2}


def _step_ids(subject_id, topic, key):
    from utils import topic_notes as tn
    note = tn.note_for(subject_id, topic, published_only=True)
    parsed = parse(note.body) if note is not None else None
    smap = step_map(subject_id, topic, parsed, pool(subject_id, topic)) if parsed else {}
    return list(smap) if key == FINAL_KEY else [q for q, k in smap.items() if k == key]


def mark_review(student, subject_id, topic, key, items):
    """Tag a round's served questions that are review (see review_ids)."""
    rev = review_ids(student, _step_ids(subject_id, topic, key)) if items else set()
    for it in items:
        it['review'] = it.get('id') in rev
    return items


def round_result(student, subject_id, topic, key, qids=None):
    """After a round: is the step mastered now, how many of the latest tries
    count, and how many right answers in this round were repeats that didn't
    count (so the score screen can say why 9 of 10 may not open the next step).
    None when there's no such step."""
    pr = progress(student, subject_id, topic)
    s = next((x for x in (pr or {}).get('steps', []) if x['key'] == key), None)
    if s is None:
        return None
    ids = _step_ids(subject_id, topic, key)
    mine = set()
    for v in (qids or []):
        try:
            mine.add(int(v))
        except (TypeError, ValueError):
            pass
    repeats, seen = 0, set()
    cr = co = rr = ro = 0
    for qid, _ok, _aid, right, counts in _latest_ids(student, ids):    # newest first
        if qid in mine and qid not in seen:
            seen.add(qid)
            if counts:
                co += 1
                cr += right
            else:
                ro += 1
                rr += right
                repeats += right
    nxt = next((x for x in pr['steps'] if x['num'] == s['num'] + 1), None)
    return {'key': key, 'done': s['state'] == 'done', 'right': s['right'], 'of': s['of'],
            'want': s['want'], 'need': s['need'], 'repeats': repeats,
            'counting_right': cr, 'counting_of': co, 'review_right': rr, 'review_of': ro,
            'fresh_left': _fresh_left(_tries_per_question(student, ids), ids),
            'next_open': bool(nxt and nxt['state'] != 'locked'), 'last': nxt is None}


def step_title(subject_id, topic, key):
    from utils import topic_notes as tn
    if key == FINAL_KEY:
        return FINAL_TITLE
    note = tn.note_for(subject_id, topic, published_only=True)
    parsed = parse(note.body) if note is not None else None
    for i, s in enumerate((parsed or {}).get('steps', [])):
        if s['key'] == key:
            return 'Step %d: %s' % (i + 1, s['title'])
    return ''


# ---- matching questions to steps with Claude -------------------------------
BATCH = 25


def _ai_prompt(subject_name, topic, parsed, qs):
    from utils.mathtext import strip_underline
    steps = []
    for i, s in enumerate(parsed['steps'], 1):
        gist = re.sub(r"\s+", ' ', strip_underline(re.sub(r"[#*`]", '', s.get('trick', '') + ' ' + s['md'])))[:900]
        steps.append('Step %d: %s\n   What it teaches: %s' % (i, s['title'], gist))
    lines = []
    for k, q in enumerate(qs, 1):
        opts = ' | '.join('%s. %s' % (c.upper(), strip_underline(getattr(q, 'option_%s' % c) or ''))
                          for c in 'abcde' if getattr(q, 'option_%s' % c))
        lines.append('Q%d: %s\n   Options: %s\n   Answer: %s' % (
            k, strip_underline(q.question_text or '')[:500], opts[:400], (q.correct_option or '').upper()))
    return (
        "A %(subject)s topic, \"%(topic)s\", is taught to students in small steps:\n\n%(steps)s\n\n"
        "For each past exam question below, decide which ONE step a student needs to answer it. "
        "Use 0 when it needs none of them or needs several.\n"
        "Reply with only JSON, like {\"Q1\": 2, \"Q2\": 0}.\n\nQuestions:\n%(qs)s" % {
            'subject': subject_name, 'topic': topic, 'steps': '\n'.join(steps), 'qs': '\n'.join(lines)})


def ai_match(subject_id, topic, client=None, limit=200):
    """Ask Claude which step each not-yet-matched question tests and save it.
    Only the questions and the notes go to Claude. Returns (matched, error)."""
    from models import db, Subject, TopicStepTag
    from utils import topic_notes as tn
    from utils.study_work import _ai_cfg
    note = tn.note_for(subject_id, topic)
    parsed = parse(note.body) if note is not None else None
    if not parsed:
        return 0, 'These notes have no steps.'
    todo = untagged(subject_id, topic, parsed)[:limit]
    if not todo:
        return 0, None
    cfg = _ai_cfg()
    if client is None:
        if not (cfg['installed'] and cfg['has_key']):
            return 0, 'No Anthropic API key — add it in Settings first.'
        import anthropic
        client = anthropic.Anthropic(api_key=cfg['key'])
    subject = db.session.get(Subject, subject_id)
    keys = [s['key'] for s in parsed['steps']]
    done = 0
    from utils.ai_tag_params import create
    for i in range(0, len(todo), BATCH):
        part = todo[i:i + BATCH]
        try:
            resp = create(client, cfg['model'], 1500, messages=[{
                'role': 'user', 'content': _ai_prompt(subject.name if subject else '', topic, parsed, part)}])
            text = ''.join(getattr(b, 'text', '') for b in (resp.content or []))
            m = re.search(r"\{.*\}", text, re.S)
            got = json.loads(m.group(0)) if m else {}
        except Exception as e:  # noqa: BLE001
            db.session.rollback()
            return done, ("Couldn't match the questions: %s" % e)[:300]
        for k, q in enumerate(part, 1):
            try:
                n = int(got.get('Q%d' % k, 0) or 0)
            except (TypeError, ValueError):
                n = 0
            key = keys[n - 1] if 1 <= n <= len(keys) else ''
            row = TopicStepTag.query.filter_by(subject_id=subject_id, topic=topic, question_id=q.id).first()
            if row is None:
                db.session.add(TopicStepTag(subject_id=subject_id, topic=topic, question_id=q.id,
                                            step_key=key, source='ai'))
            elif row.source != 'staff':
                row.step_key, row.source = key, 'ai'
            done += 1
        db.session.commit()
    return done, None


def set_step(subject_id, topic, question_id, key):
    """A teacher puts a question in a step ('' = none of them)."""
    from models import db, TopicStepTag
    row = TopicStepTag.query.filter_by(subject_id=subject_id, topic=topic, question_id=question_id).first()
    if row is None:
        row = TopicStepTag(subject_id=subject_id, topic=topic, question_id=question_id)
        db.session.add(row)
    row.step_key, row.source = key or '', 'staff'
    db.session.commit()


def maybe_queue_ai(subject_id, topic, parsed=None):
    """When there's a background worker and an API key, match new questions
    to the steps in the background (at most one job per topic at a time)."""
    try:
        from utils.jobs import async_enabled, enqueue
        from utils import topic_notes as tn
        if not (async_enabled() and tn.ai_ready()):
            return False
        from models import BackgroundJob
        for j in (BackgroundJob.query.filter(BackgroundJob.kind == 'topic_steps',
                                             BackgroundJob.status.in_(('queued', 'running'))).all()):
            p = json.loads(j.params or '{}')
            if p.get('subject_id') == subject_id and p.get('topic') == topic:
                return False
        enqueue('topic_steps', {'subject_id': subject_id, 'topic': topic}, created_by='study')
        return True
    except Exception:  # noqa: BLE001
        from models import db
        db.session.rollback()
        return False
