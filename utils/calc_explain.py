"""Rewrite "Why the answer is correct" for the Mock JAMB bank in fixed layouts.
The AI decides per question which one fits.

Calculation questions:

    Formula:   v = u + at
    Where:     • v = final velocity (m/s) • u = initial velocity ...
    Given:     • u = 5 m/s • a = 2 m/s² • t = 4 s
    Find:      v
    Solution:  v = 5 + 2 × 4
               v = 13 m/s
    Answer:    13 m/s

(a worked answer that needs two formulas gets one such block per formula,
"Step 1", "Step 2", in order).

Every other question (a fact, a concept, a rule to apply):

    Key idea:                  (or "Rule:" when a rule is applied, e.g. grammar)
    Why the answer is right:   • ...   (or "Applying it:", step by step)
    Why the others are wrong:  • wrong option: why   (only where it helps)
    Answer:                    the answer itself
    Remember:                  a memory aid (only when there's a useful one)
    Watch out:                 the common mistake (optional)

Which questions: objective bank questions (any subject; not novel ones)
with no open report and not marked "AI unsure" by the answer check. For those
the marked answer is taken as correct: the AI is given it and writes the
explanation that reaches it. One rewritten in either layout already is not
sent again.

The explanation is replaced (whoever wrote the old one) only when the AI's
working reaches the marked answer; if it can't, nothing changes. Option
letters are never written: students see the options shuffled.

Runs in the background through Anthropic's Message Batches API (half price,
results usually within the hour), one run per subject at a time, driven by
the jobs worker. Only question content is sent: no student or staff data.
"""
from __future__ import annotations

import json
import logging
import re

MAX_QUESTIONS = 5000
_ACTIVE = ('queued', 'writing', 'saving')
_MAX_POLLS = 2000
QUICK_MAX = 20        # up to this many go straight to Claude (normal price, minutes) instead of the batch queue
_QUICK_WORKERS = 5
_SUBJECTS = re.compile(r'physics|math|chemistry|economics|account', re.I)
MARK = '[b]Find:[/b]'          # every calculation explanation has it (see render)
CMARKS = ('[b]Key idea:[/b]', '[b]Rule:[/b]')     # every other one has one of these (see render_concept)
DONE = (MARK,) + CMARKS


def done(text):
    """Already in one of the layouts."""
    return any(m in (text or '') for m in DONE)


# ---- which questions --------------------------------------------------------
def subject_ok(subject):
    """Every subject: calculations get the calculation layout, the rest the other one."""
    return subject is not None


def calc_subject(subject):
    return bool(subject is not None and _SUBJECTS.search(subject.name or ''))


def _skip_key(subject_id):
    return f'mock_calc_explain_not_calc_{int(subject_id)}'


def not_calc_ids(subject_id):
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(_skip_key(subject_id))
    except Exception:
        return set()
    return {int(x) for x in v} if isinstance(v, list) else set()


def _remember_not_calc(subject_id, ids):
    from models import SchoolSettings
    if not ids:
        return
    have = not_calc_ids(subject_id) | {int(i) for i in ids}
    SchoolSettings.set(_skip_key(subject_id), sorted(have), 'json',
                       'Bank questions the AI found are not calculations (skipped by the explanation rewrite)')


def _unreached_key(subject_id):
    return f'mock_calc_explain_unreached_{int(subject_id)}'


def unreached_ids(subject_id):
    """Questions whose marked answer the AI couldn't work its way to: not
    counted as waiting (sending them again changes nothing); Redo all and
    Try still send them."""
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(_unreached_key(subject_id))
    except Exception:
        return set()
    return {int(x) for x in v} if isinstance(v, list) else set()


def _remember_unreached(subject_id, ids, drop=()):
    from models import SchoolSettings
    have = (unreached_ids(subject_id) | {int(i) for i in ids}) - {int(i) for i in drop}
    SchoolSettings.set(_unreached_key(subject_id), sorted(have), 'json',
                       "Bank questions whose marked answer the AI couldn't work out (explanation rewrite)")


ASIDE_AFTER = 3     # runs in a row a question must come back lost before it is set aside


def _aside_key(subject_id):
    return f'mock_calc_explain_lost_{int(subject_id)}'


def _lost_counts(subject_id):
    """{question id: runs in a row it came back lost (incomplete or not at
    all, even after the in-run retry)}."""
    from models import SchoolSettings
    try:
        v = SchoolSettings.get(_aside_key(subject_id))
    except Exception:
        return {}
    return {int(k): int(n) for k, n in v.items()} if isinstance(v, dict) else {}


def aside_ids(subject_id):
    """Questions lost in ASIDE_AFTER runs in a row: not counted as waiting,
    so the count can reach 0 ("Send the set-aside ones again", Redo all and
    Try still send them). Ones lost fewer times stay waiting, so an ordinary
    rerun picks them up as before."""
    return {i for i, n in _lost_counts(subject_id).items() if n >= ASIDE_AFTER}


def _remember_aside(subject_id, ids, drop=()):
    from models import SchoolSettings
    have = _lost_counts(subject_id)
    for i in ids:
        have[int(i)] = have.get(int(i), 0) + 1
    for i in drop:
        have.pop(int(i), None)
    SchoolSettings.set(_aside_key(subject_id), {str(k): v for k, v in sorted(have.items())}, 'json',
                       'Bank questions whose AI explanation came back lost, runs in a row (explanation rewrite)')


def _settle_lost(questions, lost_ids):
    """After the last try in a run: count one more lost run for each."""
    lost = {int(i) for i in lost_ids}
    by = {}
    for q in questions:
        if q.id in lost:
            by.setdefault(q.subject_id, []).append(q.id)
    for sid, ids in by.items():
        _remember_aside(sid, ids)


def eligible_query(subject_id, redo=False):
    """Bank questions of the subject the rewrite would send. ``redo`` also
    takes ones already in either layout."""
    from models import db, MockJAMBQuestion, QuestionReport
    open_reported = db.session.query(QuestionReport.question_id).filter(QuestionReport.status == 'open')
    q = MockJAMBQuestion.query.filter(
        MockJAMBQuestion.subject_id == subject_id,
        MockJAMBQuestion.mock_exam_id.is_(None),
        (MockJAMBQuestion.question_type.is_(None)) | (MockJAMBQuestion.question_type == 'objective'),
        (MockJAMBQuestion.section.is_(None)) | (MockJAMBQuestion.section != 'novel'),
        (MockJAMBQuestion.ai_answer_check.is_(None)) | (MockJAMBQuestion.ai_answer_check != 'unsure'),
        ~MockJAMBQuestion.id.in_(open_reported))
    if not redo:
        q = q.filter((MockJAMBQuestion.explanation.is_(None))
                     | db.and_(*[~MockJAMBQuestion.explanation.contains(m) for m in DONE]))
        skip = unreached_ids(subject_id) | aside_ids(subject_id)
        if skip:
            q = q.filter(~MockJAMBQuestion.id.in_(list(skip)))
    return q


def eligible_ids(subject_id, redo=False, only=None, aside=False):
    """``only``: just these question ids (a trial on picked questions; they go
    even if done before, but never reported or "AI unsure" ones). ``aside``:
    the ones set aside after two lost tries."""
    from models import MockJAMBQuestion
    from utils.answer_ai import skip_reason
    if aside:
        only = list(aside_ids(subject_id)) if only is None else list(set(only) & aside_ids(subject_id))
    q = eligible_query(subject_id, redo or only is not None)
    if only is not None:
        q = q.filter(MockJAMBQuestion.id.in_(list(only) or [-1]))
    rows = q.order_by(MockJAMBQuestion.id).all()
    return [q.id for q in rows if not skip_reason(q)]


_COUNTS = {}
COUNTS_TTL = 120          # seconds


def counts(subject_id, fresh=False):
    """For the card: what a run would send ("waiting"), and what it can't
    send or has set aside, so the waiting count can reach 0.

    Reading and checking every calculation question of a subject takes a
    noticeable part of a second on a big bank, and the bank page shows this
    on every visit, so it is remembered for two minutes per school database
    (a finished run clears it)."""
    import time as _t
    from models import db
    key = (str(db.engine.url), subject_id)
    from flask import current_app
    fresh = fresh or current_app.testing
    hit = _COUNTS.get(key)
    if not fresh and hit and _t.monotonic() - hit[0] < COUNTS_TTL:
        return dict(hit[1])
    out = _counts(subject_id)
    if len(_COUNTS) > 500:
        _COUNTS.clear()
    _COUNTS[key] = (_t.monotonic(), out)
    return dict(out)


def forget_counts():
    _COUNTS.clear()


def _counts(subject_id):
    from models import MockJAMBQuestion
    from utils.answer_ai import skip_reason
    rows = eligible_query(subject_id).with_entities(MockJAMBQuestion).all()
    blocked = [q for q in rows if skip_reason(q)]
    aside = [i for i in eligible_ids(subject_id, aside=True)]
    return {'pending': len(rows) - len(blocked), 'picture': sum(1 for q in blocked if skip_reason(q) == 'needs a picture'),
            'aside': len(aside)}


# ---- asking -----------------------------------------------------------------
# How calculation working is laid out (shared with utils.theory_answer, whose
# calculation parts use the same layout).
STEP_RULES = (
    "For a calculation, lay the working out as one or more PARTS, one per formula, in the order "
    "they are used (most questions need one part; use two or more only when a first result feeds a "
    "second formula, and then list that result under \"given\" of the later part). Each part has:\n"
    "- \"name\": the formula's usual name in a few words (e.g. \"Equation of motion\", \"Ohm's law\"), "
    "or \"\".\n"
    "- \"formula\": the formula in symbols, BEFORE any numbers are put in (e.g. v = u + at). If no "
    "standard formula applies (plain arithmetic), \"\".\n"
    "- \"where\": EVERY symbol in the formula with what it stands for and its usual unit (\"\" if "
    "none), e.g. {\"symbol\": \"v\", \"meaning\": \"final velocity\", \"unit\": \"m/s\"}. Empty when "
    "there is no formula.\n"
    "- \"given\": the value of each known quantity, from the question (or a standard constant, "
    "saying so in \"note\", e.g. g = 10 m/s², \"standard value\"), with its unit, e.g. "
    "{\"symbol\": \"u\", \"value\": \"5\\\\ \\\\text{m/s}\", \"note\": \"\"}. Convert units first "
    "where needed and show the converted value.\n"
    "- \"find\": the symbol of the quantity being worked out in this part (e.g. \"v\").\n"
    "- \"working\": the full working, one step per line, with NO step skipped. Each line is EITHER a "
    "line of maths (a LaTeX string) OR a sentence saying what is done next, written as "
    "{\"say\": \"...\"} in plain words (symbols in it inside \\\\( \\\\)). The order:\n"
    "  1. If the unknown is not already alone on one side, SAY so before rearranging, naming it, "
    "e.g. {\"say\": \"Make \\\\(a\\\\) the subject of the formula.\"}. Then rearrange ONE operation at a "
    "time, each with its own say line first (e.g. {\"say\": \"Subtract \\\\(u\\\\) from both sides:\"}, "
    "\"v - u = at\", {\"say\": \"Divide both sides by \\\\(t\\\\):\"}, \"a = \\\\frac{v - u}{t}\"). Never jump "
    "from the formula to the rearranged form in one line.\n"
    "  2. SAY that the values are put in ({\"say\": \"Substitute the given values:\"}), then the line "
    "with the numbers in place.\n"
    "  3. Each arithmetic step on its own line (one operation at a time: multiply, then add, and so "
    "on), with a say line wherever the step isn't obvious (e.g. squaring, taking a square root, "
    "converting units, cancelling).\n"
    "  4. End with the unknown = the result and its unit.\n"
    "Write for a student seeing this for the first time: nothing should appear without the line "
    "before it explaining how it came about."
)
LATEX_RULE = (
    "Write formula, symbols, values and the maths lines of the working as LaTeX WITHOUT any delimiters (no \\( \\) "
    "and no $): e.g. \"v = u + at\", \"\\\\frac{1}{2}mv^{2}\", \"9.8\\\\ \\\\text{m/s}^{2}\". Use "
    "\\\\times for multiplication. Meanings, notes and say lines are plain words."
)


def instructions(subject, body):
    return '\n\n'.join([
        f"You are writing worked solutions for a {body} {subject} past-question bank used by Nigerian "
        "secondary-school students. You get ONE objective question with its options.",
        "First decide whether it is a CALCULATION question: one whose answer has to be worked out with "
        "numbers or algebra (using a formula, an equation or arithmetic). Questions answered by recalling "
        "a fact, a definition, a law in words or reading a statement are NOT calculations.",
        "The question comes with its CORRECT answer (\"correct_answer\"): it has been checked, so take it "
        "as right and write the working that reaches it. If you genuinely cannot reach that answer from the "
        "question (something is missing, such as a figure you can't see), set \"reached\" to false and "
        "leave \"parts\" empty; otherwise \"reached\" is true.",
        STEP_RULES,
        LATEX_RULE,
        "\"answer_text\": the final answer itself as the student would see it among the options (e.g. "
        "\"13 m/s\"), LaTeX allowed inside \\\\( \\\\). \"mistake\": optionally one short sentence on the "
        "slip behind the most tempting wrong option, by its value, else \"\".",
        "Students see the options in a shuffled order, so NEVER mention an option letter (no \"A\", "
        "\"option C\", \"(b)\") anywhere.",
        "For a question that is NOT a calculation, set \"calculation\" to false, leave \"parts\" empty "
        "and fill these instead:\n"
        "- \"kind\": \"rule\" when the answer comes from applying a rule to this case (a grammar or usage "
        "rule, a law or principle applied), otherwise \"concept\".\n"
        "- \"idea\": ONE sentence: the key idea behind the question, or the rule itself.\n"
        "- \"reasons\": 1 to 4 short points showing why the correct answer is right. For a rule, apply it "
        "to this question one step at a time, no step skipped (e.g. find the noun closest to the verb; it "
        "is plural; so the verb is plural).\n"
        "- \"others\": for each WRONG option worth explaining, {\"option\": its wording as shown, "
        "\"why\": one short sentence on why it is wrong}. Leave out ones that are plainly wrong; [] if "
        "none helps.\n"
        "- \"remember\": a short memory aid ONLY if a genuinely useful one exists, else \"\".\n"
        "- \"answer_text\" and \"mistake\" as above.\n"
        "Plain, simple sentences a secondary-school student understands; about one phone screen in all. "
        "Text marked [u]...[/u] in the question is underlined in the original. If the answer depends on a "
        "text, passage or figure you were not given and can't recall with certainty, set \"reached\" to "
        "false.",
        'Reply with ONLY one JSON object: {"id": <id>, "calculation": true or false, "reached": true or false, '
        '"parts": [{"name": "", "formula": "", "where": [], "given": [], "find": "", '
        '"working": [{"say": ""}, "<maths>", ...]}], '
        '"kind": "concept or rule", "idea": "", "reasons": [""], "others": [{"option": "", "why": ""}], '
        '"remember": "", "answer_text": "", "mistake": ""}',
    ])


def _plain_opt(q, letter):
    from utils.answer_ai import _plain
    for L, v in q.options:
        if L == letter:
            return _plain(v, 400)
    return ''


def build_requests(questions, subject, body, model):
    from utils.ai_tag_params import thinks
    from utils.answer_ai import _item
    from utils.study_work import _image_block
    system = [{'type': 'text', 'text': instructions(subject, body), 'cache_control': {'type': 'ephemeral'}}]
    reqs = []
    for q in questions:
        content = []
        img = _image_block(q.image_url or (q.passage.image_url if q.passage is not None else None))
        if img:
            content.append({'type': 'text', 'text': f'Figure for question id {q.id}:'})
            content.append(img)
        item = _item(q)
        key = (q.correct_option or '').strip().upper()[:1]
        item['correct_answer'] = _plain_opt(q, key)
        content.append({'type': 'text', 'text': 'Question:\n' + json.dumps(item, ensure_ascii=False)})
        params = {'model': model, 'max_tokens': 4000, 'system': system,
                  'messages': [{'role': 'user', 'content': content}]}
        if thinks(model):
            # the answer is given, so it only has to lay out the working: medium
            # effort (as the answer check uses) is enough and much quicker than high
            # the thinking and the reply share this: too little and the reply is
            # cut off mid-way and lost, so leave plenty (it's only billed as used)
            params['max_tokens'] = 20000
            params['output_config'] = {'effort': 'medium'}
        reqs.append({'custom_id': f'q{q.id}', 'params': params})
    return reqs


def parse(text):
    """The reply object from a model's text, or None."""
    m = re.search(r'\{.*\}', text or '', re.S)
    if not m:
        return None
    try:
        x = json.loads(m.group(0))
    except ValueError:
        return None
    return x if isinstance(x, dict) else None


# ---- the layout ---------------------------------------------------------------
_DELIMS = re.compile(r'\\\(|\\\)|\\\[|\\\]|\$')
_MARKS = re.compile(r'\[/?(?:b|u|i|ul|ol|br|\*)\]')


def _tex(s):
    """A LaTeX piece for \\( … \\): no delimiters or bank marks of its own."""
    s = _MARKS.sub('', _DELIMS.sub('', str(s or ''))).strip()
    return s


def _words(s):
    return _MARKS.sub('', str(s or '')).replace('\n', ' ').strip()


def _m(s):
    t = _tex(s)
    return f'\\({t}\\)' if t else ''


def _line(w):
    """A working line: a sentence ({"say": ...}, shown in words, maths inside
    \\( \\) kept) or a line of maths."""
    if isinstance(w, dict):
        t = str(w.get('say') or '').replace('\n', ' ')
        t = _MARKS.sub('', t).strip()
        return t
    return _m(w)


def render(r):
    """The explanation text in the bank's marks ([b], [ul][*], [br], \\( \\)),
    or '' when the reply can't fill the layout."""
    parts = [p for p in (r.get('parts') or []) if isinstance(p, dict)]
    parts = [p for p in parts if [w for w in (p.get('working') or []) if not isinstance(w, dict) and _tex(w)]
             and _tex(p.get('find'))]
    if not parts:
        return ''
    out = []
    many = len(parts) > 1
    for i, p in enumerate(parts, 1):
        name = _words(p.get('name'))
        if many:
            out.append(f"[b]Step {i}{': ' + name if name else ''}[/b]")
        formula = _tex(p.get('formula'))
        if formula:
            out.append(f"[b]Formula{' (' + name + ')' if name and not many else ''}:[/b] {_m(formula)}")
            where = []
            for w in p.get('where') or []:
                if isinstance(w, dict) and _tex(w.get('symbol')) and _words(w.get('meaning')):
                    unit = _words(w.get('unit'))
                    where.append(f"[*]{_m(w['symbol'])} = {_words(w['meaning'])}{f' (in {unit})' if unit else ''}")
            if where:
                out.append('[b]Where:[/b][ul]' + ''.join(where) + '[/ul]')
        given = []
        for g in p.get('given') or []:
            if isinstance(g, dict) and _tex(g.get('symbol')) and _tex(g.get('value')):
                note = _words(g.get('note'))
                given.append(f"[*]{_m(_tex(g['symbol']) + ' = ' + _tex(g['value']))}{f' ({note})' if note else ''}")
        if given:
            out.append('[b]Given:[/b][ul]' + ''.join(given) + '[/ul]')
        out.append(f"{MARK} {_m(p.get('find'))}")
        lines = [_line(w) for w in p.get('working') or []]
        lines = [x for x in lines if x]
        out.append('[b]Solution:[/b][br]' + '[br]'.join(lines))
    ans = str(r.get('answer_text') or '').strip()
    ans = _MARKS.sub('', ans)
    if not ans:
        return ''
    out.append(f'[b]Answer:[/b] {ans}')
    mistake = _words(r.get('mistake'))
    if mistake:
        out.append(f'[b]Watch out:[/b] {mistake}')
    text = ''
    for piece in out:              # a list is a block of its own: no extra break after it
        if text and not text.endswith('[/ul]'):
            text += '[br]'
        text += piece
    from utils.mathtext import wrap_bare_marked
    return wrap_bare_marked(text)[:6000]


def render_concept(r):
    """A non-calculation explanation in the bank's marks, or '' when the reply
    can't fill the layout."""
    def keep(t):                                 # words, with maths in \( \) kept
        return _MARKS.sub('', str(t or '')).replace('\n', ' ').strip()
    idea = keep(r.get('idea'))
    reasons = [keep(x) for x in (r.get('reasons') or []) if keep(x)]
    ans = keep(r.get('answer_text'))
    if not idea or not reasons or not ans:
        return ''
    rule = str(r.get('kind') or '').lower() == 'rule'
    out = [f"{CMARKS[1] if rule else CMARKS[0]} {idea}",
           ('[b]Applying it:[/b]' if rule else '[b]Why the answer is right:[/b]')
           + '[ul]' + ''.join(f'[*]{x}' for x in reasons[:6]) + '[/ul]']
    others = []
    for o in r.get('others') or []:
        if isinstance(o, dict) and keep(o.get('option')) and keep(o.get('why')):
            others.append(f"[*]{keep(o['option'])}: {keep(o['why'])}")
    if others:
        out.append('[b]Why the others are wrong:[/b][ul]' + ''.join(others[:5]) + '[/ul]')
    out.append(f'[b]Answer:[/b] {ans}')
    if keep(r.get('remember')):
        out.append(f"[b]Remember:[/b] {keep(r['remember'])}")
    if keep(r.get('mistake')):
        out.append(f"[b]Watch out:[/b] {keep(r['mistake'])}")
    text = ''
    for piece in out:
        if text and not text.endswith('[/ul]'):
            text += '[br]'
        text += piece
    from utils.mathtext import wrap_bare_marked
    return wrap_bare_marked(text)[:6000]


_LETTER = re.compile(r'\b[Oo]ptions?\s+\(?[A-E]\b|\b[Aa]nswer is\s+\(?[A-E]\)?(?:[.,;]|$)|\b[A-E]\s+is (?:the )?correct')
_MATH = re.compile(r'\\\(.*?\\\)', re.S)


def apply(questions, replies, res, retry=None):
    """Settle each question from its reply (see the module docstring).
    ``retry`` (a list) collects ids worth sending once more: no usable reply,
    or a reply that didn't fill the layout."""
    from models import db
    not_calc, unreached, reached = {}, {}, {}
    for q in questions:
        r = replies.get(q.id)
        if not r:
            res['failed'] += 1
            if retry is not None:
                retry.append(q.id)
            continue
        if r.get('reached') is False:
            unreached.setdefault(q.subject_id, []).append(q.id)
            res['unreached'] = res.get('unreached', 0) + 1
            continue
        calc = r.get('calculation') is True
        text = render(r) if calc else render_concept(r) if r.get('calculation') is False else ''
        if not text or _LETTER.search(_MATH.sub(' ', text)):
            res['left'] += 1
            if retry is not None:
                retry.append(q.id)
            continue
        from utils.mathtext import keep_pictures
        q.explanation, q.explanation_source = keep_pictures(q.explanation, text), 'ai'     # the answer check's own fields are not touched
        reached.setdefault(q.subject_id, []).append(q.id)
        res['rewritten'] += 1
        if not calc:
            res['concept'] = res.get('concept', 0) + 1
    for sid, ids in not_calc.items():
        _remember_not_calc(sid, ids)
    for sid in set(unreached) | set(reached):
        if unreached.get(sid) or (reached.get(sid) and set(reached[sid]) & unreached_ids(sid)):
            _remember_unreached(sid, unreached.get(sid, []), drop=reached.get(sid, []))
        settled = set(reached.get(sid, [])) | set(unreached.get(sid, []))
        if settled & set(_lost_counts(sid)):
            _remember_aside(sid, [], drop=settled)
    db.session.flush()
    return res


# ---- the background run --------------------------------------------------------
def _key(subject_id):
    return f'mock_calc_explain_run_{int(subject_id)}'


def state(subject_id):
    from models import SchoolSettings
    try:
        st = SchoolSettings.get(_key(subject_id))
    except Exception:
        return None
    return st if isinstance(st, dict) else None


def _save(subject_id, st):
    from models import SchoolSettings, local_now
    st['updated_at'] = local_now().isoformat(timespec='seconds')
    SchoolSettings.set(_key(subject_id), st, 'json', 'Calculation explanations being rewritten in the background')


def running(subject_id):
    st = state(subject_id)
    return bool(st and st.get('stage') in _ACTIVE)


def start(subject, ids, created_by=None):
    forget_counts()
    from models import local_now
    from utils import jobs
    ids = list(ids)[:MAX_QUESTIONS]
    st = {'stage': 'queued', 'subject_id': subject.id, 'subject': subject.name, 'total': len(ids),
          'done': 0, 'batch_total': 0, 'rewritten': 0, 'concept': 0, 'reported': 0, 'left': 0, 'failed': 0,
          'batch_id': None, 'message': 'Waiting for the background worker…',
          'started_at': local_now().isoformat(timespec='seconds'), 'by': created_by or ''}
    _save(subject.id, st)
    quick = len(ids) <= QUICK_MAX
    if quick:
        st['message'] = 'Waiting for the background worker… (a small run: straight to Claude, a few minutes)'
        _save(subject.id, st)
    jobs.enqueue('bank_calc_explain', {'subject_id': subject.id, 'ids': ids, 'phase': 'quick' if quick else 'submit'})
    return state(subject.id)


def cancel(subject_id):
    st = state(subject_id)
    if not st or st.get('stage') not in _ACTIVE:
        return st
    bid = st.get('batch_id')
    if bid:
        try:
            from utils.answer_ai import config
            ok, cfg = config()
            if ok:
                import anthropic
                anthropic.Anthropic(api_key=cfg['key']).messages.batches.cancel(bid)
        except Exception:
            pass
    st.update(stage='cancelled', message='Stopped. Explanations already rewritten stay.')
    _save(subject_id, st)
    return state(subject_id)


def _why(why, k):
    if why is not None:
        why[k] = why.get(k, 0) + 1


def read_results(client, batch_id, why=None):
    """{question id: reply}; ``why`` counts the ones lost, by reason (no content)."""
    out = {}
    for entry in client.messages.batches.results(batch_id):
        cid = getattr(entry, 'custom_id', '') or ''
        result = getattr(entry, 'result', None)
        if not cid.startswith('q'):
            continue
        try:
            qid = int(cid[1:])
        except ValueError:
            continue
        kind = getattr(result, 'type', None)
        if kind != 'succeeded':
            _why(why, 'expired' if kind == 'expired' else 'error')
            continue
        msg = getattr(result, 'message', None)
        x = _reply_of(msg, why)
        if x is not None:
            out[qid] = x
    return out


def _reply_of(msg, why=None):
    stop = getattr(msg, 'stop_reason', '')
    if stop == 'refusal':
        _why(why, 'refused')
        return None
    x = parse(''.join(getattr(b, 'text', '') or '' for b in (getattr(msg, 'content', None) or [])))
    if x is None:
        _why(why, 'cut_off' if stop == 'max_tokens' else 'unreadable')
    return x


def run_job(job, subject_id=None, ids=(), phase='submit', batch_id=None, attempt=0, round=0, **_):
    """One step: submit -> poll ... -> save. Re-enqueues the next step."""
    from models import db, Subject, MockJAMBQuestion
    from utils import jobs
    from utils import answer_ai
    from utils.answer_ai_batch import _body, _progress
    st = state(subject_id)
    if not st or st.get('stage') == 'cancelled':
        return {'phase': 'cancelled'}
    subject = db.session.get(Subject, subject_id)
    ok, cfg = answer_ai.config()
    if not ok or subject is None:
        st.update(stage='failed', message=cfg if not ok else 'Subject not found.')
        _save(subject_id, st)
        return {'error': st['message']}
    import anthropic
    client = anthropic.Anthropic(api_key=cfg['key'], max_retries=2)
    params = {'subject_id': subject_id, 'ids': list(ids), 'round': round}

    if phase == 'quick':
        return _run_quick(subject, st, ids, cfg)

    if phase == 'submit':
        rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).order_by(MockJAMBQuestion.id).all()
        send = [q for q in rows if not answer_ai.skip_reason(q)]
        if not send:
            st.update(stage='done', message='Nothing to rewrite.')
            _save(subject_id, st)
            return {'phase': 'done'}
        try:
            bid = client.messages.batches.create(
                requests=build_requests(send, subject.name, _body(send), cfg['model'])).id
        except Exception as exc:
            st.update(stage='failed', message=answer_ai._friendly(exc))
            _save(subject_id, st)
            return {'error': st['message']}
        st.update(stage='writing', batch_id=bid, done=0, batch_total=len(send),
                  message=f'Sent {len(send)} question(s) to Claude. Results usually come back within the hour.')
        _save(subject_id, st)
        jobs.enqueue('bank_calc_explain', {**params, 'ids': [q.id for q in send], 'phase': 'poll',
                                           'batch_id': bid, 'attempt': 0}, branch_id=job.branch_id)
        return {'phase': 'submitted', 'batch_id': bid, 'requests': len(send)}

    try:
        status, done, total = _progress(client, batch_id)
    except Exception as exc:
        status, done, total = None, st.get('done', 0), st.get('batch_total', 0)
        if attempt >= _MAX_POLLS:
            st.update(stage='failed', message=answer_ai._friendly(exc))
            _save(subject_id, st)
            return {'error': st['message']}
    st.update(done=done, batch_total=total or st.get('batch_total', 0))
    if status != 'ended':
        if attempt >= _MAX_POLLS:
            st.update(stage='failed', message='Claude took too long. Start it again; finished questions are kept.')
            _save(subject_id, st)
            return {'phase': 'timeout'}
        _save(subject_id, st)
        jobs.enqueue('bank_calc_explain', {**params, 'phase': 'poll', 'batch_id': batch_id,
                                           'attempt': attempt + 1}, branch_id=job.branch_id)
        return {'phase': 'processing', 'done': done, 'total': total}

    st.update(stage='saving', message='Saving the explanations…')
    _save(subject_id, st)
    why = {}
    replies = read_results(client, batch_id, why)
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).all()
    res = {'rewritten': 0, 'concept': 0, 'unreached': 0, 'left': 0, 'failed': 0}
    retry = []
    apply(rows, replies, res, retry)
    db.session.commit()
    again = bool(retry) and round == 0 and (state(subject_id) or {}).get('stage') != 'cancelled'
    if again:                       # their turn comes in the second round
        res['failed'] = res['left'] = 0
    for k, v in res.items():
        st[k] = st.get(k, 0) + v
    if again:
        st.update(stage='queued', message=f"{len(retry)} didn't come back or came back incomplete; sending them once more…")
        _save(subject_id, st)
        jobs.enqueue('bank_calc_explain', {**params, 'ids': retry, 'phase': 'submit', 'round': 1}, branch_id=job.branch_id)
        return {'phase': 'retrying', 'retry': len(retry), **res}
    if retry:                       # lost twice: set aside, not counted as waiting
        _settle_lost(rows, retry)
        db.session.commit()
    st['why'] = why
    st.update(stage='done', message=summary(st))
    forget_counts()
    _save(subject_id, st)
    return {'phase': 'done', **res}


def _ask_one(cfg, params, why=None):
    """One question straight to Claude (same request as in a batch)."""
    import anthropic
    p = dict(params)
    kw = {}
    if 'output_config' in p:
        kw['extra_body'] = {'output_config': p.pop('output_config')}
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=300, max_retries=2)
    msg = client.messages.create(**p, **kw)
    return _reply_of(msg, why)


def _run_quick(subject, st, ids, cfg):
    """A small run: each question straight to Claude, a few at a time, saving
    as they come back. Stop is honoured between questions."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from models import db, MockJAMBQuestion
    from utils import answer_ai
    from utils.answer_ai_batch import _body
    sid = subject.id
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).order_by(MockJAMBQuestion.id).all()
    send = [q for q in rows if not answer_ai.skip_reason(q)]
    if not send:
        st.update(stage='done', message='Nothing to rewrite.')
        _save(sid, st)
        return {'phase': 'done'}
    reqs = {int(r['custom_id'][1:]): r['params'] for r in build_requests(send, subject.name, _body(send), cfg['model'])}
    by_id = {q.id: q for q in send}
    st.update(stage='writing', done=0, batch_total=len(send),
              message=f'Claude is working through {len(send)} question(s) now; usually a few minutes.')
    _save(sid, st)
    res = {'rewritten': 0, 'concept': 0, 'unreached': 0, 'left': 0, 'failed': 0}
    errors, why = [], {}
    todo = list(reqs)
    for rnd in (0, 1):                       # the lost ones get one more go
        retry = []
        with ThreadPoolExecutor(max_workers=_QUICK_WORKERS) as pool:
            futs = {}
            for qid in todo:
                w = {}
                futs[pool.submit(_ask_one, cfg, reqs[qid], w)] = (qid, w)
            for fut in as_completed(futs):
                qid, w = futs[fut]
                try:
                    reply = fut.result()
                except Exception as exc:
                    reply = None
                    errors.append(exc)
                    w = {'error': 1}
                    logging.getLogger(__name__).warning('calc explanation request failed: %s', type(exc).__name__)
                now = state(sid) or {}
                if now.get('stage') == 'cancelled':
                    for f in futs:
                        f.cancel()
                    db.session.commit()
                    return {'phase': 'cancelled', **res}
                last = rnd == 1
                lost = []
                apply([by_id[qid]], {qid: reply} if reply else {}, res, lost)
                if lost and not last:        # not counted yet: it goes again
                    retry.append(qid)
                    res['failed'] -= 1 if not reply else 0
                    res['left'] -= 1 if reply else 0
                elif lost:
                    for k, v in w.items():
                        why[k] = why.get(k, 0) + v
                    _settle_lost([by_id[qid]], [qid])
                db.session.commit()
                if not lost or last:
                    st['done'] = st.get('done', 0) + 1
                st.update(**res)
                _save(sid, st)
        if not retry:
            break
        todo = retry
        st['message'] = f"{len(retry)} didn't come back or came back incomplete; trying them once more…"
        _save(sid, st)
    st['why'] = why
    if errors and len(errors) >= 2 * len(send) - st.get('rewritten', 0) and not st.get('rewritten'):
        st.update(stage='failed', message=answer_ai._friendly(errors[0]))
    else:
        st.update(stage='done', message=summary(st))
    forget_counts()
    _save(sid, st)
    return {'phase': 'done', **res}


def summary(st):
    n, c = st.get('rewritten', 0), st.get('concept', 0)
    bits = [f"{n} explanation(s) rewritten" + (f" ({n - c} calculation{'' if n - c == 1 else 's'}, {c} other)" if c else '')]
    if st.get('unreached'):
        bits.append(f"{st['unreached']} where the AI couldn't work its way to the marked answer (left as they were; "
                    "these aren't sent again unless you press Redo all, and may have a wrong key or a missing figure)")
    if st.get('left'):
        bits.append(f"{st['left']} came back incomplete twice (left as they were)")
    if st.get('failed'):
        why = st.get('why') or {}
        names = {'cut_off': 'cut off', 'unreadable': 'unreadable', 'refused': 'declined', 'error': 'errors', 'expired': 'expired'}
        detail = ', '.join(f"{names.get(k, k)}: {v}" for k, v in sorted(why.items()) if v)
        bits.append(f"{st['failed']} didn't come back even after a second try{f' ({detail})' if detail else ''}")
    text = 'Done: ' + ', '.join(bits) + '.'
    if st.get('left') or st.get('failed'):
        text += (' These still count as waiting, so running it again sends them. One that fails in {} runs in a row '
                 'is set aside (not counted as waiting) with its own "Send the set-aside ones again" button.'.format(ASIDE_AFTER))
    return text


# ---- follow-up: new explanations in the calculation layout ---------------------
# The normal answer check, accepting a key on a reported / "AI unsure" question,
# and a student's "Why is that the answer?" still write a quick explanation
# first; for questions in a calculation subject this then rewrites it in the
# calculation layout in the background (one job, no run card, nothing on the
# bank page's own rewrite run). Questions found not to be calculations keep the
# quick explanation.
FOLLOW_MAX = 200


def follow_up(questions):
    """Queue the calculation layout for these questions (needs the background worker)."""
    from models import db, Subject
    from utils import jobs
    if not questions or not jobs.async_enabled():
        return 0
    subs = {s.id: s for s in Subject.query.filter(
        Subject.id.in_({q.subject_id for q in questions} or {-1})).all()}
    skip = {}
    ids = []
    for q in questions:
        if not subject_ok(subs.get(q.subject_id)) or done(q.explanation):
            continue
        if q.question_type == 'theory' or (q.section or '') == 'novel' or not (q.correct_option or '').strip():
            continue
        if q.subject_id not in skip:
            skip[q.subject_id] = unreached_ids(q.subject_id)
        if q.id in skip[q.subject_id]:
            continue
        ids.append(q.id)
    if not ids:
        return 0
    db.session.flush()
    for k in range(0, len(ids), FOLLOW_MAX):
        jobs.enqueue('calc_explain_follow', {'ids': ids[k:k + FOLLOW_MAX]})
    return len(ids)


def run_follow(job=None, ids=(), **_):
    """The follow-up job: each question straight to Claude (a few at a time),
    saved as it comes back; the ones lost get one more go."""
    from concurrent.futures import ThreadPoolExecutor
    from models import db, MockJAMBQuestion, Subject
    from utils import answer_ai
    from utils.answer_ai_batch import _body
    ok, cfg = answer_ai.config()
    if not ok:
        return {'phase': 'done', 'rewritten': 0, 'message': cfg}
    rows = MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(list(ids) or [-1])).all()
    res = {'rewritten': 0, 'concept': 0, 'unreached': 0, 'left': 0, 'failed': 0}
    by_sub = {}
    for q in rows:
        by_sub.setdefault(q.subject_id, []).append(q)
    for sid, qs in by_sub.items():
        subject = db.session.get(Subject, sid)
        allowed = set(eligible_ids(sid, only=[q.id for q in qs]))      # still not reported / "AI unsure"
        send = [q for q in qs if q.id in allowed and not done(q.explanation)]
        if not send:
            continue
        reqs = {int(r['custom_id'][1:]): r['params'] for r in build_requests(send, subject.name, _body(send), cfg['model'])}
        by_id = {q.id: q for q in send}
        todo = list(reqs)
        for rnd in (0, 1):
            with ThreadPoolExecutor(max_workers=_QUICK_WORKERS) as pool:
                replies = dict(zip(todo, pool.map(lambda i: _safe_ask(cfg, reqs[i]), todo)))
            retry = []
            for qid in todo:
                lost = []
                r = replies.get(qid)
                apply([by_id[qid]], {qid: r} if r else {}, res, lost if rnd == 0 else None)
                if lost:
                    retry.append(qid)
                    res['failed' if not r else 'left'] -= 1
            db.session.commit()
            if not retry:
                break
            todo = retry
    return {'phase': 'done', **res}


def _safe_ask(cfg, params):
    try:
        return _ask_one(cfg, params)
    except Exception as exc:
        logging.getLogger(__name__).warning('calc explanation follow-up failed: %s', type(exc).__name__)
        return None
