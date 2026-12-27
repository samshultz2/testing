"""Versions of bank questions written by Claude, for students who have met a
question before (so they can't just remember the letter).

Only question content goes to the AI: the question, its options, the marked
answer and the worked solution. Never student or staff data.

Nothing it writes is trusted. A version is kept only when it passes all of:
  1. plain checks: four different options, one of them marked, no $ signs, no
     pictures, not the same as the original;
  2. two separate solves: Claude answers the version twice, in two calls that
     don't see the marked answer or each other (the second with the options in
     another order); both must pick the marked option;
  3. the formula check, when the question has a formula on the New numbers
     page and the version is a calculation: the formula, with the version's
     own numbers, must give the marked option.
Kept versions wait for a teacher to approve them. Students never get a version
written on the spot: only approved ones, made ahead of time. With the AI
switched off (or no tokens) nothing here runs and students get the formula's
new numbers or the question as it is.
"""
from __future__ import annotations

import json
import random
import re

PER_QUESTION = 3                 # versions asked for in one go
CALLS_PER_QUESTION = 1 + 2 * PER_QUESTION
STOP_AFTER_ERRORS = 3
WATCH_MIN = 8                    # tries on one version before its results count
_TAGS = re.compile(r'<[^>]+>')
LETTERS = 'ABCD'


def _plain(t, cap=3000):
    t = _TAGS.sub(' ', t or '')
    return re.sub(r'[ \t]+', ' ', t).strip()[:cap]


WRITE = """You write new versions of a {subject} multiple-choice question for
Nigerian JAMB / WAEC students who have seen the original before, so they must
think again instead of remembering the letter.

Write {n} versions. Each must test exactly the same skill at the same
difficulty, have exactly one correct option, and be fully correct.
- A calculation: change the numbers (and, if natural, the situation), work the
  answer out carefully, and make the three wrong options the answers to
  common mistakes, written in the same style as the original options.
  {formula_rule}
- Not a calculation: ask the same point in new words, or a close case of the
  same fact. Never change the fact being tested, never invent facts, and keep
  names, dates and quotations exactly as the original has them.
Formatting:
- Maths in LaTeX inside \\( \\) or \\[ \\], never $. Money in naira as N
  (e.g. N500); dollars as USD. Tables as LaTeX tabular inside \\[ \\].
- No pictures; don't refer to a diagram, graph or passage.
- "explanation": a short worked solution in the style:
  [b]Formula:[/b] ... [b]Given:[/b] ... [b]Solution:[/b] ... [b]Answer:[/b] ...
  for calculations; one or two sentences otherwise.
Reply with ONLY a JSON array, one object per version:
[{{"kind": "numbers" or "reword", "question": "...", "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
  "answer": "A".."D", "explanation": "..."{givens_key}}}]"""

FORMULA_RULE = ('This question has a checked formula: {formula} (find {find}). For each calculation '
                'version also give "givens": a list of "symbol = value unit" lines with the version\'s '
                'own numbers, written exactly as the version prints them, so the server can check it.')

SOLVE = """Answer this {subject} multiple-choice question. Work it out carefully.
Reply with ONLY JSON: {{"answer": "A".."D"}}

{question}

{options}"""


def _ai_ready():
    from utils import formula_ai
    from utils.answer_ai import config
    if not formula_ai.enabled():
        return False, 'AI help is switched off (New numbers page)'
    ok, cfg = config()
    return (True, cfg) if ok else (False, cfg)


def _call(cfg, prompt, effort='medium', max_tokens=4000):
    import anthropic
    from utils.ai_tag_params import thinks
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=120, max_retries=1)
    kw = {}
    if thinks(cfg['model']):
        max_tokens = max(max_tokens, 16000)
        kw['extra_body'] = {'output_config': {'effort': effort}}
    resp = client.messages.create(model=cfg['model'], max_tokens=max_tokens,
                                  messages=[{'role': 'user', 'content': prompt}], **kw)
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return ''
    return ''.join(getattr(b, 'text', '') or '' for b in (resp.content or []))


def _json(text, want=list):
    text = (text or '').strip()
    for a, b in (('[', ']'), ('{', '}')):
        i, j = text.find(a), text.rfind(b)
        if i >= 0 and j > i:
            try:
                v = json.loads(text[i:j + 1])
            except ValueError:
                continue
            if isinstance(v, want):
                return v
    return None


def fits(q):
    """Can the AI write versions of this question? (It can't see pictures
    or passages, and theory has no options to check.)"""
    if (q.question_type or '') == 'theory' or (q.image_url or '').strip() or q.passage_id:
        return False
    if '[img:' in (q.question_text or ''):
        return False
    opts = [t for _L, t in q.options if (t or '').strip()]
    return len(opts) == 4 and (q.correct_option or '').upper() in LETTERS


def _formula(q):
    """(formula, find) of the question's template when it has one in use or waiting."""
    from models import QuestionTemplate
    from utils import question_variants as qv
    row = QuestionTemplate.query.filter_by(question_id=q.id).first()
    if row is None or row.status == 'off' or not row.data:
        return None
    p = qv.parts(qv._data(row))
    return (p['formula'], p['find']) if p['formula'] and p['find'] else None


def check_plain(v, original):
    """'' or why this version can't be used."""
    text = (v.get('question') or '').strip()
    opts = v.get('options') if isinstance(v.get('options'), dict) else {}
    ans = str(v.get('answer') or '').strip().upper()[:1]
    vals = [str(opts.get(L) or '').strip() for L in LETTERS]
    if not text or not all(vals):
        return 'it is missing the question or an option'
    if len({re.sub(r'\s+', '', x).lower() for x in vals}) < 4:
        return 'two options are the same'
    if ans not in LETTERS:
        return 'no option is marked as the answer'
    blob = text + ' '.join(vals) + (v.get('explanation') or '')
    if '$' in blob:
        return 'it uses $ (LaTeX must use \\( \\); dollars are USD)'
    if '[img:' in blob or re.search(r'\b(diagram|figure|graph) (above|below)\b', text, re.I):
        return 'it refers to a picture'
    if re.sub(r'\s+', ' ', _plain(text)).lower() == re.sub(r'\s+', ' ', _plain(original)).lower():
        return 'it is the same as the original'
    if len(text) > 3 * len(original or '') + 600:
        return 'it is far longer than the original'
    return ''


def check_formula(q, v, formula, find):
    """'' when the formula, with this version's numbers, gives its marked option."""
    from utils import question_variants as qv
    givens = v.get('givens')
    if isinstance(givens, list):
        givens = '\n'.join(str(g) for g in givens)
    if not givens:
        return 'it gave no values for the formula check'

    class _V:
        pass
    p = _V()
    p.id, p.question_type, p.image_url, p.passage_id = q.id, q.question_type, None, None
    p.question_text = v['question']
    p.options = [(L, v['options'][L]) for L in LETTERS]
    p.correct_option = v['answer']
    tpl, why = qv.build_from_parts(p, formula, givens, find)
    return '' if tpl else 'the formula check failed (%s)' % (why or 'it does not give the marked option')


def solve(cfg_or_ask, subject, v, order):
    """The letter Claude picks for the version shown with the options in this
    order (a list of the version's letters), mapped back to the version's own letters."""
    shown = '\n'.join('%s. %s' % (LETTERS[i], _plain(v['options'][L], 600)) for i, L in enumerate(order))
    prompt = SOLVE.format(subject=subject or 'school', question=_plain(v['question']), options=shown)
    out = cfg_or_ask(prompt, 'solve')
    got = _json(out, dict) or {}
    a = str(got.get('answer') or '').strip().upper()[:1]
    return order[LETTERS.index(a)] if a in LETTERS else ''


def write(q, subject_name='', ask=None, n=PER_QUESTION):
    """([version dicts that passed every check], [why others were refused], error).
    ``ask(prompt, what)`` replaces the AI calls in tests (what: 'write' or 'solve')."""
    if ask is None:
        ok, cfg = _ai_ready()
        if not ok:
            return [], [], cfg

        def ask(prompt, what):
            return _call(cfg, prompt, effort='low' if what == 'solve' else 'medium')
    if not fits(q):
        return [], [], "the AI can't see pictures or passages, so it doesn't write versions of this question"
    f = _formula(q)
    prompt = WRITE.format(subject=subject_name or 'school', n=n,
                          formula_rule=FORMULA_RULE.format(formula=f[0], find=f[1]) if f else '',
                          givens_key=', "givens": ["..."]' if f else '')
    prompt += '\n\nThe original question:\n' + json.dumps({
        'question': _plain(q.question_text),
        'options': {L: _plain(t, 600) for L, t in q.options},
        'marked_answer': (q.correct_option or '').upper(),
        'worked_solution': _plain(q.explanation or '', 2000),
    }, ensure_ascii=False)
    try:
        raw = ask(prompt, 'write')
    except Exception as e:
        return [], [], 'the AI could not be reached (%s)' % type(e).__name__
    got = _json(raw, list)
    if not got:
        return [], ['the AI did not answer in the expected form'], ''
    kept, refused = [], []
    rng = random.Random(q.id)
    for v in got[:n]:
        if not isinstance(v, dict):
            continue
        v['answer'] = str(v.get('answer') or '').strip().upper()[:1]
        why = check_plain(v, q.question_text)
        kind = 'reword' if str(v.get('kind')) == 'reword' else 'numbers'
        if not why and f and kind == 'numbers':
            why = check_formula(q, v, *f)
        if not why:
            try:
                first = solve(ask, subject_name, v, list(LETTERS))
                order = list(LETTERS)
                while order == list(LETTERS):
                    rng.shuffle(order)
                second = solve(ask, subject_name, v, order)
            except Exception as e:
                return kept, refused, 'the AI could not be reached (%s)' % type(e).__name__
            if first != v['answer'] or second != v['answer']:
                why = 'the two separate solves did not both pick the marked answer (%s, %s)' % (first or '?', second or '?')
        if why:
            refused.append(why)
            continue
        kept.append({'kind': kind, 'text': v['question'].strip(),
                     'options': [[L, v['options'][L].strip()] for L in LETTERS], 'correct': v['answer'],
                     'explain': (v.get('explanation') or '').strip(),
                     'checks': ['plain', 'two solves'] + (['formula'] if f and kind == 'numbers' else [])})
    return kept, refused, ''


def save(q, versions):
    from models import db, QuestionAIVersion, local_now
    from utils import question_variants as qv
    qv.ensure_table()
    for v in versions:
        db.session.add(QuestionAIVersion(question_id=q.id, subject_id=q.subject_id, kind=v.pop('kind'),
                                         data=json.dumps(v), status='pending', created_at=local_now(),
                                         updated_at=local_now()))
    return len(versions)


def candidates(subject_id, limit=3000):
    """Questions to write versions for: ones the AI can read and that have no
    versions yet. Questions students have already answered come first, since
    only students who have met a question get its versions."""
    from models import db, MockJAMBQuestion as Q, QuestionAIVersion, StudyAnswer
    from utils import question_variants as qv
    qv.ensure_table()
    have = {r[0] for r in db.session.query(QuestionAIVersion.question_id)
            .filter(QuestionAIVersion.subject_id == subject_id).distinct().all()}
    rows = (Q.query.filter(Q.subject_id == subject_id, Q.mock_exam_id.is_(None)).order_by(Q.id).all())
    seen = {r[0] for r in db.session.query(StudyAnswer.question_id)
            .filter(StudyAnswer.subject_id == subject_id).distinct().all()}
    out = [q.id for q in rows if q.id not in have and fits(q)]
    out.sort(key=lambda i: (i not in seen, i))
    return out[:limit]


def run_bulk(subject_id, ids, job=None, ask=None):
    """Write versions for each question in turn. Stops early when the AI keeps
    failing to answer (no credit left, no network) or is switched off.
    Returns {'tried', 'made', 'questions', 'refused', 'stopped'}."""
    from models import db, MockJAMBQuestion as Q, Subject
    from utils import formula_ai
    subject = db.session.get(Subject, subject_id)
    res = {'tried': 0, 'made': 0, 'questions': 0, 'refused': 0, 'stopped': ''}
    errors = 0
    if job is not None:
        job.total = len(ids)
        db.session.commit()
    for qid in ids:
        if not formula_ai.enabled():
            res['stopped'] = 'AI was switched off'
            break
        q = db.session.get(Q, qid)
        if q is None:
            continue
        res['tried'] += 1
        kept, refused, err = write(q, subject.name if subject else '', ask=ask)
        res['refused'] += len(refused)
        if kept:
            res['made'] += save(q, kept)
            res['questions'] += 1
        if err and ('could not be reached' in err or 'switched off' in err or 'No AI key' in err):
            errors += 1
            if errors >= STOP_AFTER_ERRORS or 'could not be reached' not in err:
                res['stopped'] = err
                db.session.commit()
                break
        elif not err:
            errors = 0
        if job is not None:
            job.progress = res['tried']
            job.message = '%d of %d questions: %d versions written (waiting for approval)' % (
                res['tried'], len(ids), res['made'])
        db.session.commit()
    db.session.commit()
    return res


# ---- serving, marking, watching -------------------------------------------------------
def _d(row):
    try:
        return json.loads(row.data or '{}')
    except ValueError:
        return {}


def approved_for(ids):
    """{question id: [approved versions]}."""
    from models import QuestionAIVersion
    ids = list(ids)
    if not ids:
        return {}
    out = {}
    for r in QuestionAIVersion.query.filter(QuestionAIVersion.question_id.in_(ids),
                                            QuestionAIVersion.status == 'ok').all():
        out.setdefault(r.question_id, []).append(r)
    return out


def shown(question, seed):
    """{'text', 'options', 'correct', 'explain', 'kind'} of version -seed of
    this question, or None. Still answers for a version switched off later, so
    an answer given on it is marked against what the student saw."""
    from models import db, QuestionAIVersion
    try:
        vid = -int(seed)
    except (TypeError, ValueError):
        return None
    if vid <= 0:
        return None
    r = db.session.get(QuestionAIVersion, vid)
    if r is None or r.question_id != question.id:
        return None
    d = _d(r)
    d['kind'], d['row'] = r.kind, r
    return d


def watch(version_id):
    """After a wrong answer on a version: one students get right far less often
    than the question with its own numbers is taken out of use."""
    from models import db, QuestionAIVersion, QuestionVariantAnswer, StudyAnswer
    r = db.session.get(QuestionAIVersion, version_id)
    if r is None or r.status != 'ok':
        return False
    v = [bool(x) for (x,) in db.session.query(StudyAnswer.is_correct).join(
        QuestionVariantAnswer, QuestionVariantAnswer.answer_id == StudyAnswer.id).filter(
        QuestionVariantAnswer.question_id == r.question_id, QuestionVariantAnswer.seed == -r.id).all()]
    if len(v) < WATCH_MIN:
        return False
    vids = db.session.query(QuestionVariantAnswer.answer_id).filter(QuestionVariantAnswer.question_id == r.question_id,
                                                                    QuestionVariantAnswer.answer_id.isnot(None))
    o = [bool(x) for (x,) in db.session.query(StudyAnswer.is_correct).filter(
        StudyAnswer.question_id == r.question_id, ~StudyAnswer.id.in_(vids)).all()]
    vp = round(100 * sum(v) / len(v))
    op = round(100 * sum(o) / len(o)) if len(o) >= 5 else None
    if vp <= (max(15, op - 40) if op is not None else 15):
        return put_aside(r, 'Students got this version right only %d%% of the time (%d tries)%s.' % (
            vp, len(v), '' if op is None else ', against %d%% on the original' % op))
    return False


def put_aside(r, why):
    from models import local_now
    if r is None or r.status not in ('ok', 'pending'):
        return False
    r.status, r.why, r.updated_at = 'check', why[:300], local_now()
    return True


def counts(subject_id):
    from models import db, QuestionAIVersion
    from utils import question_variants as qv
    qv.ensure_table()
    return dict(db.session.query(QuestionAIVersion.status, db.func.count(QuestionAIVersion.id))
                .filter(QuestionAIVersion.subject_id == subject_id).group_by(QuestionAIVersion.status).all())
