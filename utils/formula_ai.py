"""'Work out the formula for me' on the New numbers page.

Claude reads one calculation question (its text, options and marked answer —
nothing else: no student or staff data) and suggests the formula, the given
values and what to find. Nothing it says is trusted: each suggestion goes
through the same checks as a formula typed by hand
(question_variants.build_from_parts — every given must be read from the
question, the formula must give the marked answer, the options must be
written alike, ...) and must make sensible new examples. A suggestion that
fails is sent back once with the reason, so it can correct itself. Nothing
is saved: the page shows it as a Preview for a person to check and save.
"""
from __future__ import annotations

import json
import re

ROUNDS = 2
_TAGS = re.compile(r'<[^>]+>')


def _plain(t, cap=2500):
    t = _TAGS.sub(' ', t or '')
    return re.sub(r'[ \t]+', ' ', t).strip()[:cap]


RULES = """You help a teacher make a {subject} multiple-choice calculation question
give new numbers each time a student sees it. Write the ONE equation that
answers the question, the given values and the symbol to find.

Rules (the server checks every one, and refuses a suggestion that breaks one):
- LaTeX without \\( \\) or $, e.g. "a = \\frac{{v - u}}{{t}}", "N_0(1 - f) = N_0(\\frac{{1}}{{2}})^{{\\frac{{t}}{{T}}}}".
  Use * or juxtaposition for multiplication, ^ for powers, \\sqrt{{}}, \\sin, \\log etc.
- Each given is "symbol = value unit", the value written EXACTLY as the question
  writes it (same form: 7/8 as \\frac{{7}}{{8}} if the question shows a fraction,
  3 \\times 10^{{8}}, 1,200 ...). Units as \\text{{...}}, e.g. "u = 20\\ \\text{{m/s}}".
- Only numbers printed in the question may be givens, plus 0 for words like
  "from rest" / "dropped", and constants the question states (g = 10, ...).
  NEVER give a value you worked out (e.g. the mass left after decay, a time
  you calculated, a fraction you derived): write the equation in terms of the
  printed numbers instead, so the working-out happens inside the equation.
- Every printed number the answer depends on must be a given. A printed number
  that does not affect the answer (a mass in a half-life time question) may be
  put on both sides so it cancels, which lets it change too.
- Multi-step questions: combine the steps into one equation (substitute).
- With the givens, the equation must give the marked answer (it is solved for
  the Find symbol numerically, so it may appear anywhere in the equation).
- If the question can't be done this way (no calculation, the answer is a word,
  options are expressions, it needs a figure), return an empty list.

Reply with ONLY a JSON array of up to 3 different suggestions, best first:
[{{"formula": "...", "givens": ["...", "..."], "find": "..."}}]"""


def _item(q):
    opts = {L: _plain(getattr(q, 'option_' + L.lower(), '') or '', 300) for L in 'ABCD'}
    return {'question': _plain(q.question_text),
            'options': {L: v for L, v in opts.items() if v},
            'marked_answer': (q.correct_option or '').strip().upper()[:1]}


def _extract(text):
    m = re.search(r'\[.*\]', text or '', re.S)
    if not m:
        return []
    try:
        arr = json.loads(m.group(0))
    except ValueError:
        return []
    out = []
    for x in arr if isinstance(arr, list) else []:
        if not isinstance(x, dict):
            continue
        g = x.get('givens')
        g = [str(s).strip() for s in g if str(s).strip()] if isinstance(g, list) else \
            [s.strip() for s in str(g or '').splitlines() if s.strip()]
        f, find = str(x.get('formula') or '').strip(), str(x.get('find') or '').strip()
        if f and find and g:
            out.append({'formula': f, 'givens': '\n'.join(g), 'find': find})
    return out[:3]


def _ask(cfg, messages):
    import anthropic
    from utils.ai_tag_params import thinks
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=90, max_retries=1)
    kw, max_tokens = {}, 1500
    if thinks(cfg['model']):
        max_tokens = 12000
        kw['extra_body'] = {'output_config': {'effort': 'medium'}}
    resp = client.messages.create(model=cfg['model'], max_tokens=max_tokens, messages=messages, **kw)
    if getattr(resp, 'stop_reason', '') == 'refusal':
        return ''
    return ''.join(getattr(b, 'text', '') or '' for b in (resp.content or []))


def try_parts(q, parts):
    """'' when these parts make a template with sensible examples, else why not."""
    from utils import question_variants as qv
    tpl, why = qv.build_from_parts(q, parts['formula'], parts['givens'], parts['find'])
    if not tpl:
        return why or 'it could not be used'
    if not any(qv.make(tpl, s) for s in qv.SAMPLE_SEEDS[:3]):
        return 'no sensible new numbers could be made from it'
    return ''


def suggest(q, subject_name, ask=None):
    """(parts, '') — parts = {'formula', 'givens', 'find'} that pass every
    check — or (None, why not). ``ask`` replaces the AI call in tests."""
    from utils.answer_ai import config
    if ask is None:
        ok, cfg = config()
        if not ok:
            return None, cfg
        ask = lambda msgs: _ask(cfg, msgs)  # noqa: E731
    if (getattr(q, 'image_url', None) or '').strip():
        note = '\n(The question has a figure you are not shown: return [] if the numbers you need are in it.)'
    else:
        note = ''
    msgs = [{'role': 'user', 'content': RULES.format(subject=subject_name or 'science') + note
             + '\n\nQuestion:\n' + json.dumps(_item(q), ensure_ascii=False)}]
    tried = []
    for _round in range(ROUNDS):
        try:
            text = ask(msgs)
        except Exception as e:                   # network, key, rate limit: say so plainly
            return None, 'the AI could not be reached (%s)' % type(e).__name__
        got = _extract(text)
        if not got:
            break
        fails = []
        for parts in got:
            why = try_parts(q, parts)
            if not why:
                return parts, ''
            fails.append((parts, why))
            tried.append(why)
        msgs += [{'role': 'assistant', 'content': text},
                 {'role': 'user', 'content': 'The server refused each of these:\n' + '\n'.join(
                     '- %s | %s | find %s: %s' % (p['formula'], '; '.join(p['givens'].splitlines()), p['find'], w)
                     for p, w in fails) + '\nFix the cause and reply with the JSON array again.'}]
    if tried:
        return None, 'no formula passed the checks (last reason: %s)' % tried[-1]
    return None, "this question doesn't look like one that can get new numbers (no single formula fits it)"
