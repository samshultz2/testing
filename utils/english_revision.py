"""Use of English in the revision features: each part JAMB always sets is a
topic of its own, and the oral forms get a "weakest sound" focus.

**Section topics.** The coded English syllabus has only three broad topics
(Comprehension and Summary, Lexis and Structure, Oral Forms), which hides
what a student actually needs to revise. Wherever the study area reports or
picks by topic (the subject page, Due for revision, the weekend review, the
weekly plan and the Daily mix), an English question is put under its
section: Vowels, Consonants, Rhymes, Word Stress, Emphatic Stress, Synonyms,
Antonyms, Sentence Interpretation, Basic Grammar, Cloze, Comprehension,
Summary, and the novel by chapter ("Novel · Chapter 3", or just "Novel").
Questions saved under the built-in "oral" section are sorted into the five
oral forms from their wording (``english_sections.rule_section``).

**Weakest sound.** Each oral-forms note is taught in steps (short vowels,
long vowels, diphthongs; stress on the first syllable, noun/verb pairs …;
see ``topic_steps``). ``weakest_sound`` finds the step whose questions the
student gets wrong most (at least 3 tries), else the oral form they do worst
in. The English sprint and the Daily mix lean on it, and the pages link to
that step of the note.
"""
from __future__ import annotations

import random

SECTION_TOPIC = {
    'vowels': 'Vowels', 'consonants': 'Consonants', 'rhymes': 'Rhymes', 'word_stress': 'Word Stress',
    'emphatic_stress': 'Emphatic Stress', 'synonyms': 'Synonyms', 'antonyms': 'Antonyms',
    'sentence_interpretation': 'Sentence Interpretation', 'basic_grammar': 'Basic Grammar',
    'lexis_structure': 'Basic Grammar', 'cloze': 'Cloze', 'comprehension': 'Comprehension',
    'summary': 'Summary', 'novel': 'Novel', 'reading_text': 'Novel',
}
ORAL_KEYS = ('vowels', 'consonants', 'rhymes', 'word_stress', 'emphatic_stress')
ORAL_TOPICS = tuple(SECTION_TOPIC[k] for k in ORAL_KEYS)
ORAL_ALL = 'Oral Forms'
NOVEL = 'Novel'
CHAPTER_SEP = ' · Chapter '
MIN_TRIES = 3              # a step needs this many tries before it can be "weakest"


def _memo(name, key, fn):
    from utils import study
    return study._req_memo(name, key, fn)


def english_ids(store=None):
    # one frozen set per request (this is asked once per answer row, thousands
    # of times on the study home: copying it each time was most of the cost)
    from utils import study
    if store is None:
        store = study._req_store()
    if store is None:
        return frozenset(study._english_ids())
    v = store.get(('english_ids_f', None))
    if v is None:
        v = store[('english_ids_f', None)] = frozenset(study._req_memo('english_ids', None, study._english_ids))
    return v


def is_english(subject_id, store=None):
    return bool(subject_id) and subject_id in english_ids(store)


def novel_topic(chapter):
    return (NOVEL + CHAPTER_SEP + str(chapter)) if chapter else NOVEL


def _oral_kind(text):
    """vowels / consonants / … for a question saved under the built-in 'oral'
    section, from its wording; None when it isn't clear."""
    from utils.english_sections import rule_section
    k = rule_section(text or '')
    return k if k in ORAL_KEYS else None


def topic_for(section, text, subtopic):
    """The topic an English question is revised under, or None (no section)."""
    from utils.novels import chapter_of
    sec = (section or '').strip()
    if sec == 'oral':
        k = _oral_kind(text)
        return SECTION_TOPIC[k] if k else ORAL_ALL
    if sec in ('novel', 'reading_text'):
        return novel_topic(chapter_of(subtopic))
    return SECTION_TOPIC.get(sec)


def label(subject_id, code, topic, subtopic, section, text, maps, coded, store=None):
    """As coded_topics.label (the topic only), with English put under its section.
    ``store``: the request memo, when the caller already has it (saves a lookup
    per row on pages that label thousands of answers)."""
    from utils.coded_topics import label as coded_label
    from utils import study
    if store is None:
        store = study._req_store()
    if is_english(subject_id, store):
        # the same question is labelled many times a request (once per try):
        # reading its wording for the section is the slow part, so remember it
        memo = store.setdefault(('en_labels', None), {}) if store is not None else {}
        k = (subject_id, code, topic, subtopic, section, text)
        if k not in memo:
            t = topic_for(section, text, subtopic)
            memo[k] = t if t else coded_label(subject_id, code, topic, subtopic, maps, coded)[0]
        return memo[k]
    t, _s = coded_label(subject_id, code, topic, subtopic, maps, coded)
    return t


def handles(subject_id, topic):
    """True when ``topic`` is one of the English section topics of an English subject."""
    if not topic or not is_english(subject_id):
        return False
    return topic in SECTION_TOPIC.values() or topic == ORAL_ALL or topic.startswith(NOVEL + CHAPTER_SEP)


def _oral_ids(subject_id, kind):
    """Ids of questions under the built-in 'oral' section that are of this kind."""
    def build():
        from models import MockJAMBQuestion as Q
        out = {}
        for qid, text in (Q.query.filter(Q.subject_id == subject_id, Q.section == 'oral')
                          .with_entities(Q.id, Q.question_text).all()):
            k = _oral_kind(text)
            if k:
                out.setdefault(k, []).append(qid)
        return out
    return _memo('english_oral_ids', subject_id, build).get(kind, [])


def _chapter_ids(subject_id, chapter):
    def build():
        from models import MockJAMBQuestion as Q
        from utils.novels import chapter_of
        out = {}
        for qid, sub in (Q.query.filter(Q.subject_id == subject_id, Q.section.in_(('novel', 'reading_text')))
                         .with_entities(Q.id, Q.subtopic).all()):
            n = chapter_of(sub)
            if n:
                out.setdefault(n, []).append(qid)
        return out
    return _memo('english_chapter_ids', subject_id, build).get(chapter, [])


def filter_query(subject_id, topic, query):
    """Narrow a bank query to one English section topic."""
    from sqlalchemy import or_
    from models import MockJAMBQuestion as Q
    if topic == ORAL_ALL:
        return query.filter(Q.section.in_(ORAL_KEYS + ('oral',)))
    if topic.startswith(NOVEL + CHAPTER_SEP):
        try:
            ch = int(topic[len(NOVEL + CHAPTER_SEP):])
        except ValueError:
            return query.filter(Q.id == -1)
        return query.filter(Q.id.in_(_chapter_ids(subject_id, ch) or [-1]))
    if topic == NOVEL:
        return query.filter(Q.section.in_(('novel', 'reading_text')))
    secs = [k for k, v in SECTION_TOPIC.items() if v == topic]
    oral = [k for k in secs if k in ORAL_KEYS]
    if oral:
        return query.filter(or_(Q.section.in_(secs), Q.id.in_(_oral_ids(subject_id, oral[0]) or [-1])))
    return query.filter(Q.section.in_(secs))


# ---- the weakest sound -----------------------------------------------------------
def _steps_for(subject_id, topic):
    """(parsed steps, {question_id: step_key}) of a published oral-forms note."""
    from utils import topic_notes as tn, topic_steps as ts
    note = tn.note_for(subject_id, topic, published_only=True)
    parsed = ts.parse(note.body) if note is not None else None
    if not parsed:
        return None, {}
    return parsed, ts.step_map(subject_id, topic, parsed)


def weakest_sound(student, subject_id=None):
    """The oral-forms area this student misses most, or None:
    {subject_id, topic, step_key, step, num, accuracy, tried, ids, why}.
    ``step_key`` is None when it's a whole oral form (no step with enough tries)."""
    from utils import study
    if subject_id is None:
        eng = study.english_subject()
        subject_id = eng.id if eng is not None else None
    if not subject_id:
        return None
    return _memo('weakest_sound', (student.id, subject_id), lambda: _weakest(student, subject_id))


def _weakest(student, subject_id):
    from models import db, StudyAnswer
    try:
        tries = {}
        for qid, ok in (db.session.query(StudyAnswer.question_id, StudyAnswer.is_correct)
                        .filter(StudyAnswer.student_id == student.id, StudyAnswer.subject_id == subject_id,
                                StudyAnswer.mode != 'theory').all()):
            a = tries.setdefault(qid, [0, 0])
            a[0] += 1 if ok else 0
            a[1] += 1
        if not tries:
            return None
        best, whole = None, None
        for topic in ORAL_TOPICS:
            parsed, smap = _steps_for(subject_id, topic)
            if parsed:
                for i, s in enumerate(parsed['steps']):
                    ids = [q for q, k in smap.items() if k == s['key']]
                    r = sum(tries[q][0] for q in ids if q in tries)
                    n = sum(tries[q][1] for q in ids if q in tries)
                    if n >= MIN_TRIES:
                        pct = round(100 * r / n)
                        cand = (pct, -n, {'subject_id': subject_id, 'topic': topic, 'step_key': s['key'],
                                          'step': s['title'], 'num': i + 1, 'accuracy': pct, 'tried': n, 'ids': ids})
                        best = cand if best is None or cand[:2] < best[:2] else best
            ids = [i for (i,) in filter_query(subject_id, topic, study_usable(subject_id)).with_entities(_qid()).all()]
            r = sum(tries[q][0] for q in ids if q in tries)
            n = sum(tries[q][1] for q in ids if q in tries)
            if n >= MIN_TRIES:
                pct = round(100 * r / n)
                cand = (pct, -n, {'subject_id': subject_id, 'topic': topic, 'step_key': None, 'step': None,
                                  'num': None, 'accuracy': pct, 'tried': n, 'ids': ids})
                whole = cand if whole is None or cand[:2] < whole[:2] else whole
        pick = best if best is not None and best[0] < 75 else whole
        if pick is None or pick[0] >= 85:
            return None                          # doing well at every sound: nothing to single out
        out = pick[2]
        out['why'] = ('Your weakest sound: %s (%s, %d%% right)' % (out['step'], out['topic'], out['accuracy'])
                      if out['step'] else 'Your weakest oral form: %s (%d%% right)' % (out['topic'], out['accuracy']))
        return out
    except Exception:
        db.session.rollback()
        return None


def study_usable(subject_id):
    from utils import study
    from models import MockJAMBQuestion as Q
    return study.usable(subject_id).filter((Q.question_type.is_(None)) | (Q.question_type != 'theory'))


def _qid():
    from models import MockJAMBQuestion as Q
    return Q.id


def lean_on(student, ids, n, rng=None):
    """Up to ``n`` of the focus questions: ones missed last time first, then
    new, then the rest."""
    from utils import study
    rng = rng or random.Random()
    if not ids or n <= 0:
        return []
    sched = study.review_schedule(student)
    wrong = [i for i in ids if i in sched and sched[i][1] == 0]
    new = [i for i in ids if i not in sched]
    rest = [i for i in ids if i in sched and sched[i][1] > 0]
    for lst in (wrong, new, rest):
        rng.shuffle(lst)
    return (wrong + new + rest)[:n]


def daily_picks(student, subject_id, pool_ids, rng):
    """The English share of the Daily mix: one oral-forms question (the
    weakest sound, else the weakest oral form, else any) and one on the novel
    (this week's chapters first). ``pool_ids`` limits them to usable questions."""
    from utils import study
    from models import MockJAMBQuestion as Q
    out = []
    focus = weakest_sound(student, subject_id)
    oral = [i for i in (focus or {}).get('ids', []) if i in pool_ids]
    if not oral:
        oral = [i for (i,) in filter_query(subject_id, ORAL_ALL, study_usable(subject_id)).with_entities(Q.id).all()]
    out += lean_on(student, oral, 1, rng)
    novel = []
    try:
        from utils import novel_plan
        for ch in novel_plan.week_chapters(student):
            novel += [i for i in _chapter_ids(subject_id, ch) if i in pool_ids]
    except Exception:
        novel = []
    if not novel:
        title = study.current_novel()
        novel = [i for i in study.novel_ids(subject_id, title) if i in pool_ids] if title else []
    out += [i for i in lean_on(student, novel, 1, rng) if i not in out]
    return out


def sprint_share(student, subject_id, section, n, rng):
    """Questions from the weakest sound for an English sprint: 40% of an
    oral-forms sprint on that form (or on all oral forms), 20% of a mixed one,
    none of a sprint on another section."""
    focus = weakest_sound(student, subject_id)
    if not focus:
        return []
    key = next((k for k in ORAL_KEYS if SECTION_TOPIC[k] == focus['topic']), None)
    if section in ('oral_all', 'oral', key):
        share = 0.4
    elif not section:
        share = 0.2
    else:
        return []
    return lean_on(student, focus['ids'], max(1, round(n * share)), rng)


def practised_today(student, focus):
    """Answered a question on the weakest sound today (it then leaves Today)."""
    from datetime import datetime
    from models import db, StudyAnswer, local_now
    ids = (focus or {}).get('ids') or []
    if not ids:
        return False
    start = datetime.combine(local_now().date(), datetime.min.time())
    try:
        return StudyAnswer.query.filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(ids),
                                        StudyAnswer.created_at >= start).first() is not None
    except Exception:
        db.session.rollback()
        return False


def public(focus):
    """The weakest sound for pages and the app (no question ids)."""
    if not focus:
        return None
    return {k: focus[k] for k in ('subject_id', 'topic', 'step_key', 'step', 'num', 'accuracy', 'tried', 'why')}


def card(student):
    """Study home: this week's novel reading and the weakest sound."""
    from models import db
    from utils import novel_plan
    try:
        p = novel_plan.plan(student)
        focus = weakest_sound(student)
        snd = public(focus)
        if snd is not None:
            snd['done_today'] = practised_today(student, focus)
        return {'novel': p, 'novel_line': novel_plan.line(p), 'sound': snd}
    except Exception:
        db.session.rollback()
        return None
