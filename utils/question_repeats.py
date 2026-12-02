"""Find past questions that were asked more than once — word for word or
reworded — and group them, so students can see (and practise) what examiners
keep coming back to.

How two questions are judged "the same", within one subject and only across
different papers (exam body + year):

* their important words match closely (TF-IDF cosine over the question text,
  common words removed; numbers kept, because they matter in maths), and
* either the wording is nearly identical, or the correct answer is the same
  text, or most of the options are the same (often in a different order).

Matches are joined into groups (a question that matches one that matches a
third makes one group of three). Each question in a group gets the same
``repeat_group`` (the group's smallest question id) and ``repeat_count`` (how
many different papers asked it). Passage-based and novel questions are left
out — their wording depends on a text that changes every year.

Pure Python with an inverted index, so a subject with several thousand
questions takes seconds; run per subject from the Study area page (a
background job) or :func:`rebuild` directly.
"""
from __future__ import annotations

import math
import re
from collections import defaultdict

STOP = set("""a an the of to in on at for by with from and or but is are was were be been being it its this that these
those which who whom whose what when where why how as than then there their they them his her he she we you your our
not no do does did can could will would shall should may might must if into onto about over under between among
following correct statement statements true false best option options above below each any all most least one two
given find calculate determine value values what's whats following:""".split())
_MARK = re.compile(r"\[br\]|\[(/?)(b|u)\]|\[img:[^\]]*\]|\\\(|\\\)|\\\[|\\\]|\$")
_TOKEN = re.compile(r"[a-z]+|\d+(?:\.\d+)?")
_TRIVIAL_ANSWERS = {'all of the above', 'none of the above', 'a and b', 'b and c', 'a and c', 'i and ii',
                    'i ii and iii', 'ii and iii', 'i and iii', 'true', 'false', 'yes', 'no'}

NEAR_SAME = 0.82        # wording nearly identical
WITH_ANSWER = 0.35      # similar wording + same correct answer + some shared options
SAME_CHOICES = 0.20     # same answer and nearly the same options: wording may differ a lot
WITH_OPTIONS = 0.55     # similar wording + mostly the same options
THEORY = 0.60
NUMERIC_WITH_ANSWER = 0.55   # number-only options: wording must be close
NUMERIC_WITH_OPTIONS = 0.70
CANDIDATE = 0.18        # partial score before a pair is looked at closely
MAX_POSTING = 400       # ignore words in more questions than this when finding candidates


def _norm_text(s):
    s = _MARK.sub(' ', str(s or '').lower())
    s = re.sub(r"\\[a-z]+", lambda m: ' ' + m.group(0)[1:] + ' ', s)      # \frac -> frac
    return s


# Same meaning, different words (common in reworded science questions).
_EQUIV = {
    'hcl': 'hydrochloric acid', 'h2so4': 'sulphuric acid', 'sulfuric': 'sulphuric', 'hno3': 'nitric acid',
    'naoh': 'sodium hydroxide', 'koh': 'potassium hydroxide', 'nacl': 'sodium chloride', 'h2o': 'water',
    'co2': 'carbon dioxide', 'caco3': 'calcium carbonate', 'nh3': 'ammonia', 'o2': 'oxygen', 'h2': 'hydrogen',
    'n2': 'nitrogen', 'cl2': 'chlorine', 'so2': 'sulphur dioxide', 'sulfur': 'sulphur',
    'evolved': 'produce', 'liberated': 'produce', 'released': 'produce', 'produced': 'produce',
    'formed': 'produce', 'given': 'produce', 'gives': 'produce', 'off': '', 'react': 'treat', 'reacts': 'treat',
    'reacted': 'treat', 'treated': 'treat', 'added': 'treat', 'granule': '', 'granules': '',
    'factorise': 'factor', 'factorize': 'factor', 'factors': 'factor', 'factorisation': 'factor',
    'factorization': 'factor', 'evaluate': 'find', 'compute': 'find', 'obtain': 'find', 'simplify': 'simplify',
    'colour': 'color', 'centre': 'center', 'metre': 'meter', 'litre': 'liter',
}


def tokens(text):
    out = []
    raw = []
    for t in _TOKEN.findall(_norm_text(text)):
        e = _EQUIV.get(t)
        raw.extend(e.split() if e is not None else [t])
    for t in raw:
        if t in STOP or t in ('i', 'a'):
            continue
        t = re.sub(r'(?<=\w{3})(iz|yz)(e|es|ed|ing|ation)$', lambda m: ('is' if m.group(1) == 'iz' else 'ys') + m.group(2), t)
        if len(t) > 4 and t.endswith('s') and not t.endswith('ss'):
            t = t[:-1]
        out.append(t)
    return out


def _opt_key(s):
    return ' '.join(_TOKEN.findall(_norm_text(s)))


def _load(subject_id):
    from models import MockJAMBQuestion as Q
    from utils.study import usable
    rows = (usable(subject_id)
            .filter(Q.passage_id.is_(None), (Q.section.is_(None)) | (Q.section != 'novel'))
            .with_entities(Q.id, Q.question_text, Q.option_a, Q.option_b, Q.option_c, Q.option_d, Q.option_e,
                           Q.correct_option, Q.exam_body, Q.exam_year, Q.question_type, Q.answer_text).all())
    items = []
    for qid, text, a, b, c, d, e, key, body, year, qtype, ans in rows:
        opts = {L: v for L, v in zip('ABCDE', (a, b, c, d, e)) if v and str(v).strip()}
        theory = qtype == 'theory'
        right = _opt_key(opts.get((key or '').upper(), '')) if not theory else ''
        items.append({'id': qid, 'tok': tokens(text), 'paper': ((body or '').upper(), str(year or '').strip()),
                      'theory': theory, 'opts': {_opt_key(v) for v in opts.values()} - {''},
                      'right': right if right not in _TRIVIAL_ANSWERS else ''})
    return items


def find_pairs(items):
    """[(i, j, cosine)] for questions judged the same (indexes into items)."""
    n = len(items)
    if n < 2:
        return []
    df = defaultdict(int)
    for it in items:
        for t in set(it['tok']):
            df[t] += 1
    vecs = []
    for it in items:
        tf = defaultdict(int)
        for t in it['tok']:
            tf[t] += 1
        v = {t: (1 + math.log(c)) * math.log(1 + n / df[t]) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({t: x / norm for t, x in v.items()})
    post = defaultdict(list)
    for i, v in enumerate(vecs):
        for t, w in v.items():
            if df[t] <= MAX_POSTING:
                post[t].append((i, w))
    # candidates: pairs sharing distinctive words, or the same (non-trivial) answer
    cand = defaultdict(float)
    for i, v in enumerate(vecs):
        for t, w in v.items():
            if df[t] > MAX_POSTING:
                continue
            for j, w2 in post[t]:
                if j > i:
                    cand[(i, j)] += w * w2
    by_answer = defaultdict(list)
    for i, it in enumerate(items):
        if it['right'] and not it['theory']:
            by_answer[it['right']].append(i)
    for idx in by_answer.values():
        if 2 <= len(idx) <= 80:
            for x in range(len(idx)):
                for y in range(x + 1, len(idx)):
                    cand.setdefault((idx[x], idx[y]), 0.0)
    out = []
    for (i, j), partial in cand.items():
        a, b = items[i], items[j]
        if a['paper'] == b['paper'] or a['theory'] != b['theory']:
            continue
        same_answer = bool(a['right']) and a['right'] == b['right']
        if partial < CANDIDATE and not same_answer:
            continue
        cos = sum(w * vecs[j].get(t, 0.0) for t, w in vecs[i].items())
        if judge(a, b, cos):
            out.append((i, j, cos))
    return out


def judge(a, b, cos):
    """Are two (already tokenised) questions the same question?"""
    if a['theory']:
        return cos >= THEORY
    if cos >= NEAR_SAME:
        return True
    shared = len(a['opts'] & b['opts'])
    jac = shared / max(1, len(a['opts'] | b['opts']))
    same_answer = bool(a['right']) and a['right'] == b['right']
    if _numeric(a) or _numeric(b):
        # Number-only options (2, 3, 4, 5 / 0.1, 0.2 …) are shared by many
        # unrelated sums, so they prove little: the wording must match closely.
        if same_answer and cos >= NUMERIC_WITH_ANSWER and shared >= 2:
            return True
        return cos >= NUMERIC_WITH_OPTIONS and shared >= 3 and jac >= 0.6
    if same_answer and cos >= WITH_ANSWER and shared >= 2:
        return True
    if same_answer and cos >= SAME_CHOICES and shared >= 3 and jac >= 0.6:
        return True
    return cos >= WITH_OPTIONS and shared >= 2 and jac >= 0.5


_NUM_OPT = re.compile(r"^[\d.\s/]+$")


def _numeric(it):
    """All options are bare numbers (after normalising)."""
    return bool(it['opts']) and all(_NUM_OPT.match(o) for o in it['opts'])


def groups_for(items):
    """Union the matched pairs into groups; keep groups spanning 2+ papers."""
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j, _c in find_pairs(items):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[max(ri, rj)] = min(ri, rj)
    members = defaultdict(list)
    for i in range(len(items)):
        members[find(i)].append(i)
    out = []
    for idx in members.values():
        if len(idx) < 2:
            continue
        papers = {items[i]['paper'] for i in idx}
        if len(papers) < 2:
            continue
        out.append({'ids': sorted(items[i]['id'] for i in idx), 'papers': len(papers)})
    return out


def rebuild_subject(subject_id):
    """Recompute the repeat groups of one subject. Returns the number of groups."""
    from models import db, MockJAMBQuestion as Q
    items = _load(subject_id)
    groups = groups_for(items)
    (Q.query.filter(Q.subject_id == subject_id, Q.repeat_group.isnot(None))
     .update({Q.repeat_group: None, Q.repeat_count: None}, synchronize_session=False))
    for g in groups:
        (Q.query.filter(Q.id.in_(g['ids']))
         .update({Q.repeat_group: g['ids'][0], Q.repeat_count: min(g['papers'], 32000)}, synchronize_session=False))
    db.session.commit()
    return len(groups)


def rebuild(subject_ids=None, job=None):
    """All subjects with questions (or the given ones). Returns {subject_id: groups}."""
    from models import db, MockJAMBQuestion as Q
    from utils.study import usable
    if not subject_ids:
        subject_ids = [s for (s,) in usable().with_entities(Q.subject_id).distinct().all() if s]
    out = {}
    for k, sid in enumerate(subject_ids, 1):
        if job is not None:
            job.message = 'Subject %d of %d…' % (k, len(subject_ids))
            db.session.commit()
        out[sid] = rebuild_subject(sid)
    return out


def subject_groups(subject_id, topic=None, limit=None):
    """Groups for a subject, most-repeated first: [{'group', 'count', 'questions': [Q…], 'topic'}]."""
    from models import MockJAMBQuestion as Q
    from utils.study import usable
    q = usable(subject_id).filter(Q.repeat_group.isnot(None))
    rows = q.order_by(Q.repeat_group, Q.exam_year.desc()).all()
    by = defaultdict(list)
    for r in rows:
        by[r.repeat_group].append(r)
    out = []
    for gid, qs in by.items():
        qs.sort(key=lambda r: (str(r.exam_year or ''), r.id), reverse=True)
        out.append({'group': gid, 'count': max((r.repeat_count or 0) for r in qs), 'questions': qs})
    out.sort(key=lambda g: (-g['count'], -len(g['questions']), g['group']))
    return out[:limit] if limit else out


def counts_by_subject(subject_ids):
    """{subject_id: number of repeat groups}."""
    from models import db, MockJAMBQuestion as Q
    q = (db.session.query(Q.subject_id, db.func.count(db.distinct(Q.repeat_group)))
         .filter(Q.repeat_group.isnot(None), Q.mock_exam_id.is_(None)))
    if subject_ids is not None:
        if not subject_ids:
            return {}
        q = q.filter(Q.subject_id.in_(subject_ids))
    return dict(q.group_by(Q.subject_id).all())
