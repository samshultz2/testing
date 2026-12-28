"""Number variants: the same calculation with new numbers, so a student who
has seen a question before can't just remember its answer.

No AI is needed. A template is read from the question's worked solution,
which for calculation questions is laid out as

    Formula:  \\(a = \\frac{v - u}{t}\\)
    Given:    • \\(u = 10\\ \\text{m/s}\\)  • \\(v = 30\\ \\text{m/s}\\)  • \\(t = 5\\ \\text{s}\\)
    Find:     \\(a\\)

The formula becomes the answer rule; each given value that appears exactly
once in the question becomes a slot ({u}); given values not in the question
(g = 10, constants) stay fixed. A template is kept only if

* the formula, fed the original numbers, gives the original right answer;
* every option is a plain number (so new options can be written the same way);
* a few sample variants can be made (clean answers, four different options).

A variant: new numbers in a range around the originals (same decimals,
same roundness), the answer from the formula, three wrong options from
common slips (an operation flipped, a term dropped, the original options'
spread), shuffled; and a worked solution with the new numbers. The seed of
the random numbers goes with the question, so the server can mark the
answer itself (``letter_for``).

Questions with a picture, a passage, several steps, or numbers that can't be
matched one-to-one are left alone. Staff can switch a template off, or edit
it by hand (the same check runs before saving).
"""
from __future__ import annotations

import ast
import json
import math
import random
import re

VERSION = 4          # 4: numbers the formula doesn't use (with a unit) change too
                     # 2: every value the formula uses is printed in the question (or a constant)
                     # 3: a letter is a constant only with the constant's value (h = 80 m changes)
SAMPLE_SEEDS = (11, 23, 37, 41, 53, 67)
NEED_SAMPLES = 4
TRIES = 150

_READY = set()


def ensure_table():
    from models import db, QuestionTemplate, QuestionVariantAnswer, QuestionReportVariant, QuestionAIVersion
    if 'ok' in _READY:
        return
    for M in (QuestionTemplate, QuestionVariantAnswer, QuestionReportVariant, QuestionAIVersion):
        try:
            M.__table__.create(bind=db.engine, checkfirst=True)
        except Exception:
            db.session.rollback()
    _READY.add('ok')


# ---- reading LaTeX ---------------------------------------------------------------
_FUNCS = ('sqrt', 'sin', 'cos', 'tan', 'log', 'ln', 'pi')


def norm_sym(tex):
    """'v_{0}' -> 'v_0', '\\theta' -> 'theta', 'V_1' -> 'V_1'."""
    s = re.sub(r'\\(mathrm|mathit|text)\{([^{}]*)\}', r'\2', str(tex or ''))
    s = s.replace('\\', '').replace('{', '').replace('}', '').replace(' ', '')
    return s


def _braced(s, i):
    """The {...} group starting at s[i] == '{': (inside, index after)."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    raise ValueError('unbalanced braces')


def _unlatex(s):
    """LaTeX maths -> a plain expression with (), *, /, ** and function names."""
    s = re.sub(r'\\(left|right|displaystyle|,|;|!|:|quad)', ' ', s)
    s = s.replace('\\ ', ' ').replace('\\times', '*').replace('\\cdot', '*').replace('\\div', '/')
    s = s.replace('×', '*').replace('÷', '/').replace('−', '-')
    out, i = [], 0
    while i < len(s):
        if s.startswith('\\frac', i) or s.startswith('\\dfrac', i) or s.startswith('\\tfrac', i):
            i = s.index('{', i)
            a, i = _braced(s, i)
            while i < len(s) and s[i] == ' ':
                i += 1
            b, i = _braced(s, i)
            out.append('((%s)/(%s))' % (_unlatex(a), _unlatex(b)))
        elif s.startswith('\\sqrt', i):
            i += 5
            root = None
            if i < len(s) and s[i] == '[':
                k = s.index(']', i)
                root, i = s[i + 1:k], k + 1
            a, i = _braced(s, i)
            out.append(('sqrt(%s)' % _unlatex(a)) if root is None else '((%s)**(1/(%s)))' % (_unlatex(a), _unlatex(root)))
        elif s[i] == '^':
            i += 1
            if i < len(s) and s[i] == '{':
                a, i = _braced(s, i)
                if a.strip() in ('\\circ', 'o'):
                    continue                     # degrees mark
                out.append('**(%s)' % _unlatex(a))
            else:
                out.append('**' + s[i])
                i += 1
        elif s[i] == '\\':
            m = re.match(r'\\([A-Za-z]+)', s[i:])
            name = m.group(1) if m else ''
            i += 1 + len(name)
            if name == 'circ':
                continue
            out.append(' %s ' % name)
        elif s[i] in '{}':
            out.append('(' if s[i] == '{' else ')')
            i += 1
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


def to_expr(tex, symbols):
    """Python expression over s0, s1 … for a LaTeX right-hand side, or None.
    ``symbols``: {normalised symbol: identifier}. Implicit products
    ("at", "2\\pi r") are made explicit; any other letters mean we can't read it."""
    try:
        plain = _unlatex(tex)
    except (ValueError, IndexError):
        return None
    plain = re.sub(r'([A-Za-z]+)_\(([^()]*)\)', r'\1_\2', plain)     # v_(0) -> v_0
    plain = plain.replace('\\', '')
    names = sorted(symbols, key=len, reverse=True)
    toks, i = [], 0
    while i < len(plain):
        c = plain[i]
        if c.isspace():
            i += 1
            continue
        m = re.match(r'\d+(?:\.\d+)?', plain[i:])
        if m:
            toks.append(('n', m.group(0)))
            i += len(m.group(0))
            continue
        if plain.startswith('**', i):
            toks.append(('o', '**'))
            i += 2
            continue
        if c in '+-*/':
            toks.append(('o', c))
            i += 1
            continue
        if c in '()':
            toks.append(('p', c))
            i += 1
            continue
        hit = next((nm for nm in names if plain.startswith(nm, i)), None)
        fn = next((f for f in _FUNCS if plain.startswith(f, i)), None)
        if hit and (not fn or len(hit) >= len(fn)):
            toks.append(('n', symbols[hit]))
            i += len(hit)
            continue
        if fn:
            toks.append(('f' if fn != 'pi' else 'n', fn))
            i += len(fn)
            continue
        return None                              # a letter we don't know
    out = []
    for k, (kind, v) in enumerate(toks):
        if out:
            pk, pv = toks[k - 1]
            if (pk == 'n' or (pk == 'p' and pv == ')')) and (kind in ('n', 'f') or (kind == 'p' and v == '(')):
                out.append('*')
        out.append(v)
    expr = ''.join(out)
    try:
        _check(ast.parse(expr, mode='eval'))
    except (SyntaxError, ValueError):
        return None
    return expr


_OK_NODES = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load, ast.Call,
             ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)


def _check(tree):
    for node in ast.walk(tree):
        if not isinstance(node, _OK_NODES):
            raise ValueError('not allowed')
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in _FUNCS):
            raise ValueError('function')


class _Floats(ast.NodeTransformer):
    def visit_Constant(self, node):
        return ast.copy_location(ast.Constant(float(node.value)), node) if isinstance(node.value, (int, float)) else node


_CODE = {}


def _compiled(expr):
    """The checked formula, compiled once. Only + - * / **, numbers, names
    and the few maths functions pass _check, and numbers are made floats
    (so a huge power overflows at once instead of running on)."""
    code = _CODE.get(expr)
    if code is None:
        tree = ast.parse(expr, mode='eval')
        _check(tree)
        tree = ast.fix_missing_locations(_Floats().visit(tree))
        code = compile(tree, '<formula>', 'eval')
        if len(_CODE) > 5000:
            _CODE.clear()
        _CODE[expr] = code
    return code


def _env(deg):
    def trig(f):
        return (lambda x: f(math.radians(x))) if deg else f
    return {'__builtins__': {}, 'sqrt': math.sqrt, 'sin': trig(math.sin), 'cos': trig(math.cos),
            'tan': trig(math.tan), 'log': math.log10, 'ln': math.log, 'pi': math.pi}


_ENVS = {True: _env(True), False: _env(False)}


def evaluate(expr, values, deg=True):
    """The value of ``expr`` with these values; None if it can't be worked out."""
    try:
        code = _compiled(expr)
        env = dict(_ENVS[bool(deg)])
        env.update(values)
        v = eval(code, env)                     # noqa: S307 - checked above: arithmetic only
        v = float(v)
    except Exception:
        return None
    return v if not isinstance(v, complex) and math.isfinite(v) else None


def _eval(n, env):
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.UnaryOp):
        v = _eval(n.operand, env)
        return -v if isinstance(n.op, ast.USub) else v
    if isinstance(n, ast.Call):
        return env[n.func.id](*[_eval(a, env) for a in n.args])
    a, b = _eval(n.left, env), _eval(n.right, env)
    if isinstance(n.op, ast.Pow) and (abs(b) > 12 or abs(a) > 1e8):
        raise ValueError('too big')
    return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
            ast.Div: lambda: a / b, ast.Pow: lambda: a ** b}[type(n.op)]()


# ---- numbers in text -----------------------------------------------------------------
_NUM = re.compile(r'(?<![\d.])-?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d.])|(?<![\d.])-?\d+(?:\.\d+)?(?![\d.])')
_SCI = re.compile(r'\\times\s*10\^|×\s*10|x\s*10\^|e[+-]?\d', re.I)


def _plain(s):
    from utils.answer_ai import _plain as p
    return p(s, 600)


def option_read(text):
    """{'value', 'form', 'pre', 'suf'} for an option that is one number with
    words, a unit or a currency around it, in any form utils/num_forms reads
    (plain, 1,200, 3 \\times 10^{8}, \\frac{3}{4}, 2\\sqrt{3}, \\frac{\\pi}{4}, ...), else None."""
    from utils import num_forms as nf
    return nf.read_option(text)


def option_number(text):
    """(value, decimals, prefix, suffix) for an option that is one number
    with words or a unit around it ('N 400', '\\(4\\ \\text{m/s}^2\\)',
    '2.5 cm', '3 \\times 10^{8} m/s'), else None. Decimals stand for the
    precision (exact forms like fractions count as 9)."""
    from utils import num_forms as nf
    r = nf.read_option(text)
    if r is None:
        return None
    return r['value'], nf.precision(r['form']), r['pre'], r['suf']


def given_value(tex):
    """(value, decimals, unit LaTeX) from '10\\ \\text{m/s}', '3.0 \\times 10^{8}\\ \\text{m/s}'
    or '\\frac{1}{2}\\ \\text{kg}', else None (an expression is not a simple given)."""
    from utils import num_forms as nf
    r = nf.read_given(tex)
    if r is None:
        return None
    return r[0], nf.precision(r[1]), r[2]


def sval(s, v):
    """A symbol's value written the way the question writes it (or the
    worked solution, for a value the question doesn't show)."""
    from utils import num_forms as nf
    f = s.get('form') or s.get('gform')
    if f:
        return nf.write(v, f)
    return fmt_num(v, s['dec'])


def fmt_num(v, dec):
    s = ('%.' + str(dec) + 'f') % v
    if s.startswith('-0') and float(s) == 0:
        s = s[1:]
    return s


# ---- reading the worked solution -----------------------------------------------------
_FORMULA = re.compile(r'\[b\]Formula[^\[]*:\[/b\]\s*\\\((.+?)\\\)', re.S)
_FIND = re.compile(r'\[b\]Find:\[/b\]\s*\\\((.+?)\\\)', re.S)
_GIVEN = re.compile(r'\[b\]Given:\[/b\]\s*\[ul\](.*?)\[/ul\]', re.S)
_ITEM = re.compile(r'\[\*\]\s*\\\((.+?)\\\)')
_WATCH = re.compile(r'\[b\]Watch out:\[/b\]\s*(.+)$', re.S)


def calc_subject(name):
    return bool(re.search(r'math|physics|chemistry|account|further', name or '', re.I))


def build(q, subject_name=None):
    """(template dict, '') or (None, why not)."""
    from utils import num_forms as nf
    if (q.question_type or '') == 'theory':
        return None, 'theory'
    if q.image_url or q.passage_id:
        return None, 'has a picture or passage'
    ex = q.explanation or ''
    if '[b]Step ' in ex:
        return None, 'several steps'
    fm, fd, gv = _FORMULA.search(ex), _FIND.search(ex), _GIVEN.search(ex)
    if not (fm and fd and gv):
        return None, 'no Formula / Given / Find in the worked solution'
    formula = fm.group(1).strip()
    if formula.count('=') != 1:
        return None, 'formula not "x = ..."'
    lhs, rhs = [x.strip() for x in formula.split('=')]
    find = norm_sym(fd.group(1))
    find_tex = fd.group(1).strip()
    solve = norm_sym(lhs) != find               # the unknown is inside: solved numerically
    syms, ident = {}, {}
    for k, item in enumerate(_ITEM.findall(gv.group(1))):
        if item.count('=') != 1:
            return None, 'a given is not "x = value"'
        s, v = [x.strip() for x in item.split('=')]
        gvv = nf.read_given(v)
        if gvv is None:
            return None, 'a given value is not a plain number'
        name = norm_sym(s)
        if not name or name in ident:
            return None, 'given symbols unclear'
        sid = 's%d' % k
        ident[name] = sid
        syms[sid] = {'tex': s, 'value': gvv[0], 'dec': nf.precision(gvv[1]), 'unit': gvv[2], 'var': False,
                     'gform': gvv[1], 'gtex': gvv[3]}
    if not syms:
        return None, 'nothing given'
    if solve:
        if find in ident or not find:
            return None, 'formula does not give the thing to find'
        ident[find] = 'x'
        a, b = to_expr(lhs, ident), to_expr(rhs, ident)
        expr = '(%s) - (%s)' % (a, b) if a and b else None
        if expr is None or 'x' not in re.findall(r'\b[a-z]\w*', expr):
            # "Find" names a letter the formula doesn't have (M = ... with Find m_2):
            # when the right side reads fully from the givens and the left side
            # is one letter, that letter is what the formula works out. The
            # answer check below still has to pass, so a wrong guess can't get through.
            del ident[find]
            lone = norm_sym(lhs)
            if (lone and lone not in ident and to_expr(lhs, {lone: 'x'}) == 'x'
                    and to_expr(rhs, ident) is not None):
                find, find_tex, solve = lone, lhs, False
            elif to_expr(rhs, ident) is not None or (a is not None and b is None):
                return None, 'the thing to find (%s) is not in the formula' % find_tex
            else:
                return None, "can't read the formula"
    if not solve:
        expr = to_expr(rhs, ident)
    if expr is None:
        return None, "can't read the formula"
    used = set(re.findall(r's\d+', expr))
    syms = {k: v for k, v in syms.items() if k in used}
    text = q.question_text or ''
    deg = '\\circ' in ex or '°' in text
    # each given that appears once in the question becomes a slot
    spans = []
    values = [round(s['value'], 9) for s in syms.values()]
    brackets = [(m.start(), m.end()) for m in re.finditer(r'\[[^\]]*\]|\((?:take|use|given)[^)]*\)', text, re.I)]
    # the numbers of the question, each read with how it is written (powers,
    # subscripts and labels like P1 are not numbers; unreadable ones are left out)
    toks = [t for t in nf.scan(text) if t['ok']]
    for sid, s in syms.items():
        if is_constant(s):
            continue
        hits = [t for t in toks if nf.close(t['value'], s['value'])]
        if len(hits) == 1 and any(a <= hits[0]['start'] < b for a, b in brackets):
            continue                             # "[g = 10 m/s²]", "(take g = 10)": a stated constant
        if len(hits) == 1 and values.count(round(s['value'], 9)) == 1:
            s['var'] = True
            s['form'] = hits[0]['form']          # new values are written as the question writes this one
            s['qunit'] = _unit_after(text, hits[0]['end'])
            if hits[0]['form'].get('k') == 'dec':
                s['dec'] = hits[0]['form']['dec']
            spans.append((hits[0]['start'], hits[0]['end'], sid))
        elif len(hits) > 1:
            return None, 'a number appears more than once in the question'
    if not spans:
        return None, 'no given number found in the question'
    bad = unprinted(syms, text)
    if bad:
        return None, bad
    free = _free_numbers(text, toks, {a for a, _b, _sid in spans}, brackets)
    spans += [(f.pop('start'), f.pop('end'), f['id']) for f in free]
    spans.sort()
    if any(spans[i][1] > spans[i + 1][0] for i in range(len(spans) - 1)):
        return None, 'numbers overlap'
    tpl_text, last = '', 0
    for a, b, sid in spans:
        tpl_text += text[last:a].replace('{', '{{').replace('}', '}}') + '{' + sid + '}'
        last = b
    tpl_text += text[last:].replace('{', '{{').replace('}', '}}')
    # the options: each one number (any form num_forms reads), written alike
    reads = {L: option_read(v) for L, v in q.options if v}
    key = (q.correct_option or '').strip().upper()[:1]
    if len(reads) < 4 or key not in reads or any(v is None for v in reads.values()):
        return None, 'options are not all plain numbers'
    tform = dict(reads[key]['form'])
    kinds = {r['form'].get('k') for r in reads.values()}
    if kinds == {'dec'}:                         # 2 m and 2.5 m: written with one decimal
        tform['dec'] = max(r['form'].get('dec', 0) for r in reads.values())
        if len({r['form'].get('dec', 0) for r in reads.values()}) > 1:
            tform['trim'] = True                 # 45 m beside 4.5 m: no padding to 45.0 m
    elif kinds == {'sci'}:
        tform['mdec'] = max(r['form'].get('mdec', 0) for r in reads.values())
    # exact check: the template must write every one of the question's own
    # options back to the same value (anything misread is refused here)
    for L, r in reads.items():
        sh = nf.shown(r['value'], tform)
        if sh is None or not nf.close(sh[1], r['value']):
            return None, 'the options are not all written the same way'
    opts = {L: (r['value'], nf.precision(r['form']), r['pre'], r['suf']) for L, r in reads.items()}
    want, pre, suf = reads[key]['value'], reads[key]['pre'], reads[key]['suf']
    dec = nf.precision(tform)
    ans0 = _answer(expr, {k: s['value'] for k, s in syms.items()}, deg, solve, want)
    if ans0 is None or not _same(ans0, want, dec):
        return None, "the formula doesn't give the marked answer"
    ratios = [opts[L][0] / want for L in sorted(opts) if L != key and want]
    if any(_same(opts[L][0], want, dec) for L in opts if L != key):
        return None, 'two options are the same'
    m = _WATCH.search(ex)
    tpl = {'v': VERSION, 'text': tpl_text, 'expr': expr, 'solve': solve, 'syms': syms, 'find_tex': find_tex,
           'formula_tex': formula, 'deg': deg, 'opt': {'dec': dec, 'pre': pre, 'suf': suf, 'form': tform},
           'ratios': ratios, 'ans0': ans0, 'watch': (m.group(1).strip()[:400] if m else '')}
    # numbers that stay as written, with their unit: a changing number keeps its
    # side of each one ("released from 100 m": the fall stays under 100 m)
    taken = {a for a, _b, _sid in spans}
    tpl['fixed'] = [[t['value'], u] for t in toks if t['start'] not in taken
                    for u in [_unit_after(text, t['end'])] if u]
    tpl['free'] = free
    tpl['slips'] = match_slips(tpl, q)         # the mistakes the question's own wrong options come from
    why = verify(tpl, q)
    return (tpl, '') if not why else (None, why)


CONSTANTS = {'g', 'c', 'h', 'G', 'R', 'k', 'e', 'N_A', 'NA', 'epsilon_0', 'mu_0', 'sigma', 'pi', 'F', 'L_A'}
# the values each constant is written with in exam questions; the same letter
# with any other value is an ordinary quantity (h = 80 m is a height, F = 20 N
# a force, R = 5 ohm a resistance) and changes like the other numbers
CONSTANT_VALUES = {
    'g': (9.8, 9.81, 10), 'c': (3e8, 2.998e8), 'h': (6.6e-34, 6.63e-34, 6.626e-34),
    'G': (6.67e-11, 6.674e-11), 'R': (8.31, 8.314, 0.082, 0.0821, 8.3), 'k': (1.38e-23, 9e9, 8.99e9),
    'e': (1.6e-19, 1.602e-19, 2.718), 'N_A': (6.02e23, 6.022e23, 6e23), 'NA': (6.02e23, 6.022e23, 6e23),
    'L_A': (6.02e23, 6.022e23, 6e23), 'epsilon_0': (8.85e-12, 8.854e-12), 'mu_0': (1.2566e-6, 1.26e-6),
    'sigma': (5.67e-8,), 'pi': (3.14, 3.142, 3.1416, 22 / 7.0), 'F': (96500, 96485, 96000),
}


def is_constant(s):
    """A given that is a physical constant (stays the same): its letter AND its value."""
    vals = CONSTANT_VALUES.get(norm_sym(s['tex']))
    v = s.get('value')
    return bool(vals) and v is not None and any(abs(v - c) <= 0.03 * abs(c) for c in vals)

# a value printed in another unit: 200 g in the question, 0.2 kg in the working
_UNIT_SCALES = (1, 1000, 0.001, 100, 0.01, 60, 1 / 60.0, 3600, 1 / 3600.0, 1e6, 1e-6)


def _num_forms(x):
    out = set()
    for d in range(0, 7):
        s = ('%.' + str(d) + 'f') % x
        if abs(float(s) - x) <= 1e-9 * max(1.0, abs(x)):
            out.add(s)
            out.add(s.rstrip('0').rstrip('.') if '.' in s else s)
            break
    return {f for f in out if f and f not in ('0', '-0')}


def printed(value, text):
    """Is this value written in the question, as it is or in another unit?"""
    from utils import num_forms as nf
    toks = [t for t in nf.scan(text or '') if t['ok']]
    return any(nf.close(t['value'], value * k) for k in _UNIT_SCALES for t in toks)


# Values a word in the question fixes, whatever the other numbers: they stay as
# they are, like 0 for "from rest". (Equilateral: every angle 60 degrees.)
IMPLIED = ((re.compile(r'equilateral', re.I), (60,)),
           (re.compile(r'right[- ]angled?|perpendicular|at right angles', re.I), (90,)),
           (re.compile(r'straight (?:line|angle)|semi-?circle|opposite direction', re.I), (180,)),
           (re.compile(r'\b(?:a|one) full (?:turn|revolution|circle)|complete revolution', re.I), (360,)))


def implied(value, text):
    """True when a word in the question fixes this value (60 for equilateral, ...)."""
    return any(abs(value - v) < 1e-9 for rx, vals in IMPLIED if rx.search(text or '') for v in vals)


def unprinted(syms, text):
    """'' when every value that stays fixed is a constant or written in the
    question; else why not. A worked-out value the question doesn't print
    (the mass left after decay, worked out from the starting mass) would stay
    the same while the numbers it came from change, giving a wrong answer."""
    for s in syms.values():
        if s.get('var') or is_constant(s):
            continue
        if s['value'] == 0:
            continue                             # "from rest", "dropped": zero whatever the other numbers
        if implied(s['value'], text):
            continue                             # "equilateral": 60 degrees whatever the other numbers
        if not printed(s['value'], text):
            return ('%s = %s is not in the question, so it would not change with the other numbers. '
                    'If it never changes, write it inside the formula instead' % (
                        s['tex'], s.get('gtex') or fmt_num(s['value'], s['dec'])))
    return ''


def _answer(expr, vals, deg, solve=False, near=None):
    """The answer: the formula's value, or (solve) the one root of
    expr(x) = 0. With several roots: the one nearest ``near`` if given, else
    None (ambiguous)."""
    if not solve:
        return evaluate(expr, vals, deg)
    def f(x):
        v = dict(vals)
        v['x'] = x
        return evaluate(expr, v, deg)
    roots = []
    for sign in (1, -1):
        prev_x, prev_y = None, None
        for i in range(161):                   # 1e-6 .. 1e10, ten points a decade
            x = sign * 10 ** (-6 + i / 10.0)
            y = f(x)
            if y is None:
                prev_x = None
                continue
            if y == 0:
                roots.append(x)
            elif prev_x is not None and (y > 0) != (prev_y > 0):
                r = _bisect(f, prev_x, x, prev_y)
                if r is not None:
                    roots.append(r)
            prev_x, prev_y = x, y
    roots = sorted(set(round(r, 9) for r in roots))
    if not roots:
        return None
    if near is not None:
        return min(roots, key=lambda r: abs(r - near))
    return roots[0] if len(roots) == 1 else None


def _bisect(f, a, b, fa):
    for _ in range(200):
        m = (a + b) / 2
        fm = f(m)
        if fm is None:
            return None
        if fm == 0 or abs(b - a) <= 1e-12 * max(1.0, abs(m)):
            break
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    m = (a + b) / 2
    fm = f(m)
    # a sign change with a jump (an asymptote), not a root
    return m if fm is not None and abs(fm) < 1e-6 * max(1.0, abs(f(a) or 0), abs(f(b) or 0)) else None


def _same(a, b, dec):
    return abs(a - b) <= max(0.5 * 10 ** -dec, 0.005 * abs(b))


def verify(tpl, q=None):
    """'' when the template is safe to use, else why not."""
    try:
        syms = tpl['syms']
        if not any(s.get('var') for s in syms.values()):
            return 'no number to change'
        if q is not None:
            back = {k: sval(s, s['value']) or fmt_num(s['value'], s['dec']) for k, s in syms.items()}
            back.update({f['id']: f['raw'] for f in tpl.get('free') or []})
            orig = tpl['text'].format(**back)
            if orig != (q.question_text or ''):
                return "the template doesn't rebuild the question"
            opts = {L: option_number(v) for L, v in q.options if v}
            key = (q.correct_option or '').strip().upper()[:1]
            a0 = _answer(tpl['expr'], {k: s['value'] for k, s in syms.items()}, tpl.get('deg', True),
                         tpl.get('solve'), opts[key][0] if opts.get(key) else None)
            if key not in opts or opts[key] is None or a0 is None or not _same(a0, opts[key][0], tpl['opt']['dec']):
                return "the formula doesn't give the marked answer"
        ok = sum(1 for s in SAMPLE_SEEDS if make(tpl, s) is not None)
        return '' if ok >= NEED_SAMPLES else 'new numbers rarely give a clean answer'
    except Exception as exc:                    # noqa: BLE001 - any broken template is just not used
        return 'broken template (%s)' % type(exc).__name__


# ---- making a variant -----------------------------------------------------------------
PERCENTS = (-40, -30, -25, -20, -10, 10, 20, 25, 30, 40, 50, 60)


def _by_percent(s, pc):
    """The number increased or decreased by pc percent, rounded to the same
    kind of number: a whole number stays whole, 2.5 keeps one decimal."""
    v, dec = s['value'], s['dec']
    f = s.get('form')
    if f and f.get('k') != 'dec':                # 3 × 10^8, \\frac{1}{2}: same mantissa decimals / denominator
        from utils import num_forms as nf
        x = nf.snap(v * (1 + pc / 100.0), f)
        return v if x is None else x
    step = 10 ** -dec if dec else 1              # rounded to whole numbers (or the same decimals)
    x = v * (1 + pc / 100.0)
    x = round(round(x / step) * step, dec)
    if x == 0:
        x = step if v > 0 else -step
    return int(x) if dec == 0 else x


def _pick(rng, s):
    v, dec = s['value'], s['dec']
    f = s.get('form')
    if f and f.get('k') in ('frac', 'slash', 'vulgar'):   # a new fraction: \\frac{2}{3}, \\frac{3}{4}, ...
        d = rng.choice([f.get('d0') or 2, 2, 3, 4, 5, 6, 8])
        n = max(1, round(abs(v) * rng.uniform(0.4, 1.6) * d))
        return (-n if v < 0 else n) / d
    if f and f.get('k') != 'dec':
        from utils import num_forms as nf
        x = nf.snap(v * rng.uniform(0.4, 1.6), f)
        return v if x is None else x
    mag = abs(v)
    if dec == 0 and mag >= 10:
        z = len(str(int(mag))) - len(str(int(mag)).rstrip('0'))
        step = 10 ** min(z, len(str(int(mag))) - 1)
    else:
        step = 10 ** -dec if dec else 1
    lo, hi = max(step, mag * 0.4), mag * 1.6 + step
    n = rng.randint(int(round(lo / step)), max(int(round(lo / step)), int(round(hi / step))))
    x = round(n * step, dec)
    return -x if v < 0 else x


def _kind(s):
    u = (s.get('unit') or '').replace(' ', '')
    if '%' in u:
        return 'pct'
    if 'circ' in u or '°' in u or norm_sym(s['tex']) in ('theta', 'alpha', 'beta', 'phi', 'i', 'r'):
        return 'angle' if ('circ' in u or '°' in u) else ''
    return ''


_UNIT_WORD = re.compile(r'\s*(?:\\(?:text|mathrm)\{)?\s*([A-Za-z\u03a9\u00b0][A-Za-z/\u03a9\u00b0]*)')
_NOT_UNITS = {'is', 'of', 'and', 'or', 'to', 'the', 'a', 'an', 'in', 'on', 'at', 'from', 'by', 'for', 'with',
              'was', 'are', 'were', 'times', 'each', 'per', 'if', 'then', 'when', 'what', 'find', 'calculate'}


def _unit_after(text, end):
    """The unit written right after a number ('100 m above' -> 'm', '80m' -> 'm'), or ''."""
    m = _UNIT_WORD.match(text[end:end + 30])
    u = m.group(1) if m else ''
    return '' if u.lower() in _NOT_UNITS else u


FREE_FACTORS = (0.5, 0.6, 0.75, 0.8, 1.2, 1.25, 1.5, 1.6, 2)


def _free_numbers(text, toks, taken, brackets):
    """Numbers the question prints but the formula doesn't use, that still
    change so students can't learn "it's always 100 m": each has a unit (a
    count or a fraction without one may matter to the answer, so it stays),
    isn't a stated constant ("[g = 10 m/s²]", "take g = 10") and isn't 0."""
    out = []
    for t in toks:
        if t['start'] in taken or not t['value'] or any(a <= t['start'] < b for a, b in brackets):
            continue
        if re.search(r'[A-Za-z_}]\s*=\s*$', text[max(0, t['start'] - 12):t['start']]):
            continue                             # "g = 10" written out: a stated value
        u = _unit_after(text, t['end'])
        if not u:
            continue
        out.append({'id': 'f%d' % len(out), 'value': t['value'], 'form': t['form'], 'unit': u,
                    'raw': t['raw'], 'start': t['start'], 'end': t['end']})
    return out


def _free_values(rng, free):
    """New values for the unused numbers: one factor per unit, so their
    relations (512 g and 64 g: an eighth) hold; whole numbers stay whole."""
    from utils import num_forms as nf
    by_unit = {}
    for f in free:
        by_unit.setdefault(f['unit'], []).append(f)
    out = {}
    for _u, group in by_unit.items():
        for _try in range(8):
            k = rng.choice(FREE_FACTORS)
            new = {f['id']: f['value'] * k for f in group}
            if all(not float(f['value']).is_integer() or float(round(new[f['id']], 9)).is_integer() for f in group) \
                    and all(nf.write(round(new[f['id']], 9), f['form']) for f in group):
                out.update({i: round(v, 9) for i, v in new.items()})
                break
        else:
            out.update({f['id']: f['value'] for f in group})
    return out


def sensible(syms, vals, fixed=()):
    """Common sense the arithmetic can't see: numbers keep their order
    (a car "speeding up from 10 to 30" never gets 30 to 10), a percentage
    stays at most 100, an angle stays in its range (below 90, below 180, ...),
    and a number that was at most 1 (an efficiency, a fraction) stays so."""
    var = [k for k, s in syms.items() if s.get('var')]
    for i, a in enumerate(var):
        sa, va = syms[a], vals[a]
        for b in var[i + 1:]:
            sb = syms[b]
            if (sa.get('unit') or '') != (sb.get('unit') or ''):
                continue
            o, n = sa['value'] - sb['value'], va - vals[b]
            if (o > 0) != (n > 0) or (o == 0) != (n == 0):
                return False
        qu = sa.get('qunit')
        for fx in fixed if qu else ():
            fv, fu = fx[0], fx[1]
            nv = fx[2] if len(fx) > 2 else fv    # a number not in the formula, with its new value
            if fu == qu and fv != sa['value'] and (sa['value'] < fv) != (va < nv):
                return False                     # crossed a number that stays: 104 m fall from 100 m up
        k = _kind(sa)
        if k == 'pct' and va > 100:
            return False
        if k == 'angle':
            for top in (90, 180, 360):
                if sa['value'] < top:
                    if va >= top:
                        return False
                    break
        if 0 < abs(sa['value']) <= 1 and abs(va) > 1:
            return False
        f = sa.get('form') or {}
        if f.get('k') in ('frac', 'slash', 'vulgar') and not float(sa['value']).is_integer() and float(va).is_integer():
            return False                         # a fraction stays a fraction (not "Simplify 1 + ...")
    return True


_FLIP = {ast.Add: (ast.Sub, 'subtracting instead of adding'), ast.Sub: (ast.Add, 'adding instead of subtracting'),
         ast.Mult: (ast.Div, 'dividing instead of multiplying'), ast.Div: (ast.Mult, 'multiplying instead of dividing')}


def _names(syms):
    return {k: s['tex'] for k, s in syms.items()}


def _show(node, syms):
    """A part of the formula in LaTeX, with its symbols (for naming a mistake)."""
    names = {k: v['tex'] for k, v in syms.items()}
    if isinstance(node, ast.Name) and node.id in names:
        return '\\(%s\\)' % names[node.id]
    t = ast.unparse(node)
    t = re.sub(r'\bs\d+\b', lambda m: names.get(m.group(0), m.group(0)), t)
    t = re.sub(r'sqrt\(([^()]*)\)', r'\\sqrt{\1}', t)
    t = t.replace('**', '^').replace('*', ' \\times ')
    return '\\(%s\\)' % t


def slips(expr, syms=None):
    """Typical mistakes, each as (wrong formula, what the student did):
    an operation the wrong way round, a term or factor left out, forgetting
    to square / to take the square root, squaring when not needed, leaving
    out a 1/2, g = 9.8 for 10 (or back), a Celsius temperature not changed
    to kelvin, and a unit slip of 10, 100 or 1000."""
    syms = syms or {}
    out = []

    def variants(edit):
        t = ast.parse(expr, mode='eval')
        for k, node in enumerate([n for n in ast.walk(t) if isinstance(n, (ast.BinOp, ast.Call, ast.Name))]):
            t2 = ast.parse(expr, mode='eval')
            node2 = [n for n in ast.walk(t2) if isinstance(n, (ast.BinOp, ast.Call, ast.Name))][k]
            for new, label in edit(node2):
                t3 = _replace(t2, node2, new)
                out.append((ast.unparse(t3), label))
                t2 = ast.parse(expr, mode='eval')
                node2 = [n for n in ast.walk(t2) if isinstance(n, (ast.BinOp, ast.Call, ast.Name))][k]

    def edit(n):
        res = []
        if isinstance(n, ast.BinOp):
            if type(n.op) in _FLIP:
                op, label = _FLIP[type(n.op)]
                res.append((ast.BinOp(n.left, op(), n.right), label))
            if isinstance(n.op, ast.Pow):
                if isinstance(n.right, ast.Constant) and n.right.value == 2:
                    res.append((n.left, 'forgetting to square ' + _show(n.left, syms)))
                if isinstance(n.right, ast.Constant) and n.right.value == 0.5:
                    res.append((n.left, 'forgetting the square root'))
            elif isinstance(n.op, (ast.Mult, ast.Div)):
                for keep, drop in ((n.left, n.right), (n.right, n.left)):
                    if keep is n.right and isinstance(n.op, ast.Div):
                        continue
                    if isinstance(drop, ast.Constant) and drop.value in (2, 0.5):
                        res.append((keep, 'leaving out the %s' % ('\\(\\frac{1}{2}\\)' if
                                    (drop.value == 2) == isinstance(n.op, ast.Div) else 'factor 2')))
                    else:
                        res.append((keep, 'leaving out ' + _show(drop, syms)))
            elif isinstance(n.op, (ast.Add, ast.Sub)):
                res.append((n.left, 'leaving out ' + _show(n.right, syms)))
                res.append((n.right, 'leaving out ' + _show(n.left, syms)))
        elif isinstance(n, ast.Call) and n.func.id == 'sqrt':
            res.append((n.args[0], 'forgetting the square root'))
        elif isinstance(n, ast.Name) and n.id in syms:
            s = syms[n.id]
            name = norm_sym(s['tex'])
            if name == 'g' and s['value'] in (10, 9.8, 9.81):
                other = 9.8 if s['value'] == 10 else 10.0
                res.append((ast.Constant(other), 'using \\(g = %g\\)' % other))
            if 'K' in (s.get('unit') or '') and s['value'] > 273:
                res.append((ast.BinOp(n, ast.Sub(), ast.Constant(273.0)),
                            'using the Celsius temperature for ' + _show(n, syms) + ' instead of kelvin'))
            res.append((ast.BinOp(n, ast.Pow(), ast.Constant(2.0)), 'squaring ' + _show(n, syms)))
        return res

    variants(edit)
    for f in (10, 100, 1000):
        out.append(('(%s) * %d' % (expr, f), 'a unit slip (%d times too big)' % f))
        out.append(('(%s) / %d' % (expr, f), 'a unit slip (%d times too small)' % f))
    seen, res = set(), []
    for e, label in out:
        if e not in seen and e != expr:
            seen.add(e)
            res.append((e, label))
    return res


_SLIPS = {}


def _slips_cached(expr, syms):
    k = (expr, json.dumps(syms, sort_keys=True))
    if k not in _SLIPS:
        if len(_SLIPS) > 2000:
            _SLIPS.clear()
        _SLIPS[k] = slips(expr, syms)
    return _SLIPS[k]


def _replace(tree, old, new):
    if tree.body is old:
        tree.body = new
        return tree
    for parent in ast.walk(tree):
        for f, val in ast.iter_fields(parent):
            if val is old:
                setattr(parent, f, new)
            elif isinstance(val, list):
                for i, v in enumerate(val):
                    if v is old:
                        val[i] = new
    return tree


def _wrong_exprs(expr):
    return [e for e, _l in slips(expr)]


def _slip_value(tpl, e, vals, ans=None):
    if not tpl.get('solve'):
        return evaluate(e, vals, tpl.get('deg', True))
    if ans is None:
        ans = _answer(tpl['expr'], vals, tpl.get('deg', True), True)
    return _answer(e, vals, tpl.get('deg', True), True, ans)


def match_slips(tpl, q):
    """Which mistakes give the question's own wrong options (with its own
    numbers): [(wrong formula, label)], one for each option it explains."""
    opts = {L: option_number(v) for L, v in q.options if v}
    key = (q.correct_option or '').strip().upper()[:1]
    vals = {k: s['value'] for k, s in tpl['syms'].items()}
    dec = tpl['opt']['dec']
    found = []
    a0 = tpl.get('ans0')
    cands = [(e, l, _slip_value(tpl, e, vals, a0)) for e, l in slips(tpl['expr'], tpl['syms'])]
    for L, o in sorted(opts.items()):
        if L == key or o is None:
            continue
        hit = next(((e, l) for e, l, v in cands if v is not None and _same(v, o[0], max(dec, o[1]))
                    and (e, l) not in found), None)
        if hit:
            found.append(hit)
    return found


def make(tpl, seed):
    """{text, options: [[L, text]], correct, explain, values} or None."""
    from utils import num_forms as nf
    rng = random.Random('%s-%s' % (seed, tpl['expr']))
    syms, o = tpl['syms'], tpl['opt']
    dec, deg = o['dec'], tpl.get('deg', True)
    sign = 1 if tpl['ans0'] >= 0 else -1
    of = o.get('form')

    def otext(x):                                # (text, the value it shows) or None
        if of:
            return nf.shown(x, of)
        t = fmt_num(x, dec)
        return t, float(t)
    orig_ans = otext(tpl['ans0'])
    for attempt in range(TRIES):
        how = attempt % 3
        if how == 0:                             # every number by the same percentage
            pc = rng.choice(PERCENTS)
            vals = {k: (_by_percent(s, pc) if s.get('var') else s['value']) for k, s in syms.items()}
        elif how == 1:                           # each by its own (one up 20%, another down 10% ...)
            vals = {k: (_by_percent(s, rng.choice(PERCENTS)) if s.get('var') else s['value'])
                    for k, s in syms.items()}
        else:
            vals = {k: (_pick(rng, s) if s.get('var') else s['value']) for k, s in syms.items()}
        if all(vals[k] == s['value'] for k, s in syms.items() if s.get('var')):
            continue
        free = tpl.get('free') or []
        fvals = _free_values(rng, free) if free else {}
        fixed = [x for x in tpl.get('fixed', ()) if not any(x[0] == f['value'] and x[1] == f['unit'] for f in free)]
        fixed += [[f['value'], f['unit'], fvals[f['id']]] for f in free]
        if not sensible(syms, vals, fixed):
            continue
        ans = _answer(tpl['expr'], vals, deg, tpl.get('solve'))
        if ans is None or ans == 0 or (ans > 0) != (sign > 0):
            continue
        if not (abs(tpl['ans0']) / 50 <= abs(ans) <= abs(tpl['ans0']) * 50):
            continue                             # far from the original: numbers out of the question's world
        strict = attempt < TRIES * 2 // 3
        at = otext(ans)
        if at is None:
            continue                             # can't be written the question's way (not a nice fraction, ...)
        a_txt, a_val = at
        if strict and abs(ans - a_val) > 1e-9 * max(1.0, abs(ans)):
            continue
        if a_val == 0 or (orig_ans and nf.close(a_val, orig_ans[1])):
            continue                             # the same answer as the original could just be remembered
        wrong, why_wrong, shown_vals = [], [], []
        known = [tuple(x) for x in tpl.get('slips', [])]
        others = [x for x in _slips_cached(tpl['expr'], syms) if x not in known
                  and not x[1].startswith('squaring ')]   # only when the question itself has it
        def cands():                          # worked out only until three are found
            for e, l in known:
                yield _slip_value(tpl, e, vals, ans), l, True
            for e, l in others[:(12 if tpl.get('solve') else 40)]:
                yield _slip_value(tpl, e, vals, ans), l, False
            for r in tpl.get('ratios', []):
                yield ans * r, '', False
        for c, label, own in cands():              # the question's own kinds of mistake first
            if c is None or (c > 0) != (sign > 0):
                continue
            if not own and not (abs(ans) / 20 <= abs(c) <= abs(ans) * 20):
                continue
            ct = otext(c)
            if ct is None:
                continue
            t, tv = ct
            if tv == 0 or t == a_txt or t in wrong:
                continue
            if any(abs(tv - u) < 0.03 * max(abs(tv), abs(u)) for u in [a_val] + shown_vals):
                continue                         # too close to another option
            wrong.append(t)
            shown_vals.append(tv)
            why_wrong.append((t, label))
            if len(wrong) == 3:
                break
        if len(wrong) < 3:
            continue
        texts = [a_txt] + wrong
        order = list(range(4))
        rng.shuffle(order)
        letters = 'ABCD'
        options = [[letters[i], o['pre'] + texts[j] + o['suf']] for i, j in enumerate(order)]
        correct = letters[order.index(0)]
        written = {k: sval(syms[k], v) for k, v in vals.items()}
        written.update({f['id']: nf.write(fvals[f['id']], f['form']) for f in free})
        if any(w is None for w in written.values()):
            continue
        text = tpl['text'].format(**written)
        return {'text': text, 'options': options, 'correct': correct, 'values': vals,
                'explain': _explain(tpl, vals, a_txt, options[order.index(0)][1], why_wrong)}
    return None


def letter_for(tpl, seed):
    v = make(tpl, seed)
    return v['correct'] if v else None


# ---- the worked solution with the new numbers ------------------------------------------
_PREC = {ast.Add: 1, ast.Sub: 1, ast.Mult: 2, ast.Div: 3, ast.Pow: 4}


def _tex(n, vals, syms, deg):
    if isinstance(n, ast.Constant):
        return fmt_num(n.value, 0) if float(n.value).is_integer() else str(n.value)
    if isinstance(n, ast.Name):
        if n.id == 'pi':
            return '\\pi'
        v = vals[n.id]
        t = sval(syms[n.id], v) or fmt_num(v, syms[n.id]['dec'])
        return '(%s)' % t if v < 0 else t
    if isinstance(n, ast.UnaryOp):
        return '-' + _tex(n.operand, vals, syms, deg)
    if isinstance(n, ast.Call):
        a = _tex(n.args[0], vals, syms, deg)
        f = n.func.id
        if f == 'sqrt':
            return '\\sqrt{%s}' % a
        return '\\%s(%s%s)' % (f, a, '^\\circ' if deg and f in ('sin', 'cos', 'tan') else '')
    op = type(n.op)
    a, b = _tex(n.left, vals, syms, deg), _tex(n.right, vals, syms, deg)
    if op is ast.Div:
        return '\\frac{%s}{%s}' % (a, b)
    p = _PREC[op]

    def wrap(child, t, right=False):
        if isinstance(child, ast.BinOp) and type(child.op) is not ast.Div and (
                _PREC[type(child.op)] < p or (right and _PREC[type(child.op)] == p and op in (ast.Sub,))):
            return '(%s)' % t
        return t
    if op is ast.Pow:
        base = a if isinstance(n.left, (ast.Name, ast.Constant)) else '(%s)' % a
        return '%s^{%s}' % (base, b)
    sym = {ast.Add: ' + ', ast.Sub: ' - ', ast.Mult: ' \\times '}[op]
    return wrap(n.left, a) + sym + wrap(n.right, b, True)


def _sub_tex(side, syms, vals):
    """One side of the formula with each given symbol replaced by its value."""
    out = side.strip()
    for k, s in sorted(syms.items(), key=lambda kv: -len(kv[1]['tex'])):
        v = sval(s, vals[k]) or fmt_num(vals[k], s['dec'])
        tex = s['tex'].strip()
        pat = ((r'(?<![A-Za-z\\])' if tex[:1].isalpha() else '') + re.escape(tex)
               + (r'(?![A-Za-z_{])' if tex[-1:].isalpha() else r'(?![_{])'))
        out = re.sub(pat, lambda m: '(%s)' % v, out)
    return out


def _explain(tpl, vals, a_txt, answer_text, why_wrong=()):
    syms = tpl['syms']
    tree = ast.parse(tpl['expr'], mode='eval')
    given = ''.join('[*]\\(%s = %s%s\\)' % (s['tex'], sval(s, vals[k]) or fmt_num(vals[k], s['dec']),
                                           ('\\ ' + s['unit']) if s.get('unit') else '')
                    for k, s in syms.items())
    suf = tpl['opt']['suf']
    unit = '' if ('\\' in suf or '\\)' in suf) else _plain(suf).strip()
    if tpl.get('solve'):
        lhs, rhs = tpl['formula_tex'].split('=')
        lines = ['Put in the numbers, then make \\(%s\\) the subject:' % tpl['find_tex'],
                 '\\(%s = %s\\)' % (_sub_tex(lhs, syms, vals), _sub_tex(rhs, syms, vals)),
                 '\\(%s = %s\\)%s' % (tpl['find_tex'], a_txt, (' ' + unit) if unit else '')]
    else:
        lines = ['\\(%s = %s\\)' % (tpl['find_tex'], _tex(tree.body, vals, syms, tpl.get('deg', True))),
                 '\\(%s = %s\\)%s' % (tpl['find_tex'], a_txt, (' ' + unit) if unit else '')]
    out = ('[b]Formula:[/b] \\(%s\\)[br][b]Given:[/b][ul]%s[/ul][b]Find:[/b] \\(%s\\)[br]'
           '[b]Solution:[/b][br]%s[br][b]Answer:[/b] %s' % (tpl['formula_tex'], given, tpl['find_tex'],
                                                            '[br]'.join(lines), _plain(answer_text)))
    pre = tpl['opt']['pre']
    slipped = ['%s gives %s' % (label[:1].upper() + label[1:], pre + t + suf) for t, label in why_wrong if label]
    if slipped:                                   # each wrong option is a real mistake: name it
        out += '[br][b]Watch out:[/b][ul]' + ''.join('[*]' + x for x in slipped) + '[/ul]'
    elif tpl.get('watch') and not re.search(r'\d', tpl['watch']):   # one quoting the old numbers is left out
        out += '[br][b]Watch out:[/b] ' + tpl['watch']
    return out


# ---- stored templates --------------------------------------------------------------------
def template_for(question_id):
    """The working template for a question, or None."""
    return templates_for([question_id]).get(question_id)


_RECHECKED = set()


def recheck_saved():
    """Once per school database: templates saved before the "every value is
    printed in the question" rule are checked against it; those that break it
    are switched off (students get the question with its own numbers)."""
    from models import db, QuestionTemplate, MockJAMBQuestion as Q
    key = str(db.engine.url)
    if key in _RECHECKED:
        return 0
    _RECHECKED.add(key)
    off = 0
    try:
        rows = QuestionTemplate.query.all()
        texts = dict(db.session.query(Q.id, Q.question_text).filter(
            Q.id.in_([r.question_id for r in rows] or [-1])).all())
        for r in rows:
            try:
                tpl = json.loads(r.data or '{}')
            except ValueError:
                continue
            if tpl.get('v', 1) >= VERSION:
                continue
            if tpl.get('v', 1) < 2 and unprinted(tpl.get('syms', {}), texts.get(r.question_id, '')):
                if r.status != 'off':
                    r.status = 'off'
                    off += 1
            tpl['v'] = VERSION
            r.data = json.dumps(tpl)
            if r.status == 'pending' and any(not x.get('var') and norm_sym(x['tex']) in CONSTANTS and not is_constant(x)
                                             for x in tpl.get('syms', {}).values()):
                _rebuild_pending(r, tpl)         # a height h / force F was kept fixed as if a constant
        db.session.commit()
    except Exception:
        db.session.rollback()
        _RECHECKED.discard(key)
    return off


def upgrade_saved(log=None):
    """Run by scripts/fix_questions.py on deploy (not during a page load: it
    rebuilds every template). Each saved template is built again with today's
    rules the way it was made; the new one replaces it only when it uses the
    same formula (so the right answer is worked out the same way), and keeps
    its status. Returns how many changed."""
    from models import db, QuestionTemplate
    ensure_table()
    done = 0
    for r in QuestionTemplate.query.all():
        try:
            old = json.loads(r.data or '{}')
        except ValueError:
            continue
        if old.get('v', 1) >= VERSION and 'free' in old:
            continue
        new = _rebuilt(r, old)
        if new and new.get('expr') == old.get('expr'):
            r.data = json.dumps(new)
            done += 1
        else:
            old['v'] = VERSION
            old.setdefault('free', [])
            r.data = json.dumps(old)
    db.session.commit()
    if log:
        log('New numbers: %d saved template%s brought up to date' % (done, '' if done == 1 else 's'))
    return done


def _rebuilt(row, tpl):
    from models import db, MockJAMBQuestion as Q
    q = db.session.get(Q, row.question_id)
    if q is None:
        return None
    try:
        if row.source in ('staff', 'ai'):
            f = parts(tpl)
            return build_from_parts(q, f['formula'], f['givens'], f['find'])[0]
        return build(q)[0]
    except Exception:
        return None


def _rebuild_pending(row, tpl):
    """Build a not-yet-approved template again with today's rules, the same way
    it was made (from the worked solution, or a teacher's formula); kept as it
    was if the rebuild fails."""
    from models import db, MockJAMBQuestion as Q
    q = db.session.get(Q, row.question_id)
    if q is None:
        return
    try:
        if row.source in ('staff', 'ai'):
            f = parts(tpl)
            new, _why = build_from_parts(q, f['formula'], f['givens'], f['find'])
        else:
            new, _why = build(q)
    except Exception:
        new = None
    if new:
        row.data = json.dumps(new)


def templates_for(ids):
    from models import db, QuestionTemplate
    ids = [i for i in ids if i]
    if not ids:
        return {}
    ensure_table()
    recheck_saved()
    try:
        rows = QuestionTemplate.query.filter(QuestionTemplate.question_id.in_(ids),
                                             QuestionTemplate.status == 'ok').all()
    except Exception:
        db.session.rollback()
        return {}
    out = {}
    for r in rows:
        try:
            out[r.question_id] = json.loads(r.data)
        except ValueError:
            continue
    return out


def save(q, tpl, source='auto'):
    from models import db, QuestionTemplate, local_now
    ensure_table()
    row = QuestionTemplate.query.filter_by(question_id=q.id).first()
    if row is None:
        row = QuestionTemplate(question_id=q.id, subject_id=q.subject_id)
        db.session.add(row)
    elif row.source == 'staff' and source == 'auto':
        return row                               # a teacher's own template is kept
    data = json.dumps(tpl)
    if source == 'staff':
        row.status = 'ok'                        # a teacher wrote it and saw the examples
    elif row.data != data or row.status not in ('ok', 'off'):
        row.status = 'pending'                   # new or changed: a teacher approves it first
    row.data = data
    row.source = source
    row.updated_at = local_now()
    return row


def follow_edit(q, subject_name=None):
    """A bank question was edited: its new-numbers template is rebuilt from
    the new wording, options and worked solution, and waits for a teacher
    again (the old one would keep showing students the old wording). A
    teacher's own formula is kept and re-checked against the new question.
    When it no longer fits, new numbers are switched off for the question.
    Returns a short note for the teacher, or ''."""
    from models import db, QuestionTemplate, local_now
    ensure_table()
    row = QuestionTemplate.query.filter_by(question_id=q.id).first()
    if row is None:
        if not calc_subject(subject_name or ''):
            return ''
        try:
            new, _why = build(q, subject_name)
        except Exception:
            return ''
        if not new:
            return ''
        save(q, new, 'auto')
        db.session.commit()
        return 'It can now get new numbers: approve it on the New numbers page.'
    try:
        old = json.loads(row.data or '{}')
    except ValueError:
        old = {}
    try:
        if row.source in ('staff', 'ai'):
            p = parts(old)
            new, why = build_from_parts(q, p['formula'], p['givens'], p['find'])
        else:
            new, why = build(q, subject_name)
    except Exception as e:                       # never block saving the question
        new, why = None, str(e) or 'it could not be read'
    if not new:
        row.status = 'off'
        row.updated_at = local_now()
        db.session.commit()
        return 'New numbers are switched off for it (%s); open it on the New numbers page to fix the formula.' % why
    keep = ('check_why', 'watch_from', 'v')      # bookkeeping, not the template itself
    new = json.loads(json.dumps(new))           # tuples read back as lists, as saved
    both = (set(new) & set(old)) - set(keep)    # fields an older version didn't save don't count
    if {k: new[k] for k in both} == {k: old[k] for k in both}:
        return ''                                # nothing the template uses changed
    data = json.dumps(new)
    row.data = data
    row.status = 'pending'
    row.updated_at = local_now()
    db.session.commit()
    return 'Its new numbers were rebuilt from the new wording and wait for approval again.'


def approve(question_ids=None, subject_id=None):
    """A teacher has looked at the examples: waiting templates (and ones put
    aside for another look) go live."""
    from models import db, QuestionTemplate
    ensure_table()
    q = QuestionTemplate.query.filter(QuestionTemplate.status.in_(('pending', 'check')))
    if question_ids is not None:
        q = q.filter(QuestionTemplate.question_id.in_(list(question_ids) or [-1]))
    else:
        q = q.filter(QuestionTemplate.status == 'pending')   # "approve all": only the waiting ones
    if subject_id is not None:
        q = q.filter(QuestionTemplate.subject_id == subject_id)
    n = 0
    for row in q.all():
        set_live(row)
        n += 1
    db.session.commit()
    return n


# ---- safety nets after approval ---------------------------------------------------------
# 'check' = "Needs another look": taken out of use by a report or by results,
# with the reason kept in the template ('check_why'). Not used until a
# teacher approves it again (or switches it on).
WATCH_MIN = 8          # wrong answers on new numbers are judged after this many tries


def _data(row):
    try:
        return json.loads(row.data or '{}')
    except ValueError:
        return {}


def check_why(row):
    return _data(row).get('check_why', '') if row is not None and row.status == 'check' else ''


def set_live(row):
    """Back in use after a teacher looked: the reason goes and results are
    watched afresh from now."""
    from datetime import datetime as _dt
    d = _data(row)
    d.pop('check_why', None)
    d['watch_from'] = _dt.now().isoformat(timespec='seconds')   # the clock answers are saved with
    row.data = json.dumps(d)
    row.status = 'ok'


def put_aside(row, why):
    """Take a template out of use until a teacher looks at it again."""
    from models import local_now
    if row is None or row.status not in ('ok', 'pending'):
        return False
    d = _data(row)
    d['check_why'] = why[:300]
    row.data = json.dumps(d)
    row.status = 'check'
    row.updated_at = local_now()
    return True


def note_report(student, question, report, reason, seed=None):
    """A student reported this question. When the last thing they answered on
    it was a new-numbers version (or the app says which), that version is kept
    with the report. A "wrong answer" report takes the new numbers out of use
    straight away."""
    from datetime import timedelta, datetime as _d
    from models import db, QuestionTemplate, QuestionVariantAnswer, QuestionReportVariant, StudyAnswer
    _dtn = _d.now
    ensure_table()
    try:
        picked = None
        if seed in (None, '', 0, '0'):
            seed = None
            if student is not None:
                last = (StudyAnswer.query.filter_by(student_id=student.id, question_id=question.id)
                        .order_by(StudyAnswer.id.desc()).first())
                if last is not None and last.created_at and last.created_at >= _dtn() - timedelta(hours=12):
                    va = QuestionVariantAnswer.query.filter_by(answer_id=last.id).first()
                    if va is not None:
                        seed, picked = va.seed, last.selected
        row = QuestionTemplate.query.filter_by(question_id=question.id).first()
        on_variant = False
        if seed not in (None, '', 0, '0') and int(seed) < 0:           # a version written by AI
            from utils import ai_versions
            d = ai_versions.shown(question, seed)
            if d is not None:
                db.session.flush()
                if not QuestionReportVariant.query.filter_by(report_id=report.id).first():
                    db.session.add(QuestionReportVariant(report_id=report.id, question_id=question.id, seed=int(seed),
                                                         shown=json.dumps({'text': d['text'], 'options': d['options'],
                                                                           'correct': d['correct'], 'selected': picked})))
                if reason == 'wrong_answer':
                    ai_versions.put_aside(d['row'], 'A student reported the answer as wrong.')
            return
        if seed not in (None, '', 0, '0') and row is not None and row.data:
            v = make(_data(row), int(seed))
            if v is not None:
                on_variant = True
                db.session.flush()
                if not QuestionReportVariant.query.filter_by(report_id=report.id).first():
                    db.session.add(QuestionReportVariant(report_id=report.id, question_id=question.id, seed=int(seed),
                                                         shown=json.dumps({'text': v['text'], 'options': v['options'],
                                                                           'correct': v['correct'], 'selected': picked})))
        if reason == 'wrong_answer' and row is not None and row.status == 'ok':
            put_aside(row, 'A student reported the answer as wrong%s.' % (' on new numbers' if on_variant else ''))
    except Exception:
        pass


def shown_for_reports(report_ids):
    """{report id: what the student saw} for reports made on new numbers."""
    from models import QuestionReportVariant
    ensure_table()
    out = {}
    try:
        for r in QuestionReportVariant.query.filter(QuestionReportVariant.report_id.in_(list(report_ids) or [-1])).all():
            try:
                out[r.report_id] = json.loads(r.shown or '{}')
            except ValueError:
                continue
    except Exception:
        pass
    return out


def watch(question_id):
    """After a wrong answer on new numbers: when students get the new numbers
    wrong far more often than the question with its own numbers, they are
    taken out of use. Returns True when that happened."""
    from datetime import datetime as _dt
    from models import db, QuestionTemplate, QuestionVariantAnswer, StudyAnswer
    row = QuestionTemplate.query.filter_by(question_id=question_id).first()
    if row is None or row.status != 'ok':
        return False
    since = _data(row).get('watch_from')
    try:
        since = _dt.fromisoformat(since) if since else None
    except ValueError:
        since = None
    vq = (db.session.query(StudyAnswer.is_correct).join(QuestionVariantAnswer, QuestionVariantAnswer.answer_id == StudyAnswer.id)
          .filter(StudyAnswer.question_id == question_id, QuestionVariantAnswer.seed > 0))
    if since is not None:
        vq = vq.filter(StudyAnswer.created_at >= since)
    v = [bool(x) for (x,) in vq.all()]
    if len(v) < WATCH_MIN:
        return False
    vids = db.session.query(QuestionVariantAnswer.answer_id).filter(QuestionVariantAnswer.question_id == question_id,
                                                                    QuestionVariantAnswer.answer_id.isnot(None))
    o = [bool(x) for (x,) in db.session.query(StudyAnswer.is_correct).filter(
        StudyAnswer.question_id == question_id, ~StudyAnswer.id.in_(vids)).all()]
    vp = round(100 * sum(v) / len(v))
    op = round(100 * sum(o) / len(o)) if len(o) >= 5 else None
    # students seeing new numbers have met the question before, so they should
    # do at least as well; far worse means the new numbers' answers are suspect
    if vp <= (max(15, op - 40) if op is not None else 15):
        return put_aside(row, 'Students got the new numbers right only %d%% of the time (%d tries)%s.' % (
            vp, len(v), ', against %d%% with its own numbers' % op if op is not None else ''))
    return False


def build_subject(subject, apply=False, limit=None):
    """Find templates for a subject's calculation questions. Returns counts
    {checked, made, kept_staff, reasons: {why: n}}. Saves only with apply."""
    from models import db, MockJAMBQuestion as Q, QuestionTemplate
    ensure_table()
    qs = (Q.query.filter(Q.subject_id == subject.id, Q.mock_exam_id.is_(None),
                         Q.explanation.like('%[b]Formula%'))
          .order_by(Q.id))
    if limit:
        qs = qs.limit(limit)
    staff = {r.question_id for r in QuestionTemplate.query.filter_by(subject_id=subject.id, source='staff').all()}
    res = {'checked': 0, 'made': 0, 'kept_staff': 0, 'reasons': {}}
    for q in qs.all():
        res['checked'] += 1
        if q.id in staff:
            res['kept_staff'] += 1
            continue
        tpl, why = build(q, subject.name)
        if tpl is None:
            res['reasons'][why] = res['reasons'].get(why, 0) + 1
            if apply:                            # a template that stopped working is dropped
                QuestionTemplate.query.filter_by(question_id=q.id, source='auto').delete()
            continue
        res['made'] += 1
        if apply:
            save(q, tpl)
    if apply:
        db.session.commit()
    return res


def copy_text(q, sample=None, status=None):
    """Plain text for the Copy buttons: the question as shown (with its new
    numbers when there is an example, else as in the bank) and its options,
    nothing else. Maths stays as LaTeX so it pastes anywhere."""
    import re

    def plain(t):
        t = re.sub(r'<br\s*/?>', '\n', str(t or ''))
        return re.sub(r'<[^>]+>', '', t).strip()
    if sample:
        lines = [plain(sample.get('text'))] + ['%s. %s' % (L, plain(t)) for L, t in sample.get('options') or []]
    else:
        lines = [plain(q.question_text)] + ['%s. %s' % (L, plain(getattr(q, 'option_' + L.lower(), None)))
                                            for L in 'ABCD' if getattr(q, 'option_' + L.lower(), None)]
    return '\n'.join(lines)


def subject_total(subject_id, status=None):
    from models import QuestionTemplate
    ensure_table()
    q = QuestionTemplate.query.filter_by(subject_id=subject_id)
    if status:
        q = q.filter(QuestionTemplate.status == status)
    return q.count()


def counts(subject_id):
    from models import db, QuestionTemplate
    ensure_table()
    recheck_saved()
    try:
        rows = (db.session.query(QuestionTemplate.status, db.func.count(QuestionTemplate.id))
                .filter(QuestionTemplate.subject_id == subject_id).group_by(QuestionTemplate.status).all())
    except Exception:
        db.session.rollback()
        return {}
    return dict(rows)


# ---- serving and marking ------------------------------------------------------------------
def seen_ids(student, ids):
    """Of these questions, the ones this student has answered before."""
    from models import db, StudyAnswer
    ids = list(ids)
    if not ids:
        return set()
    return {i for (i,) in db.session.query(StudyAnswer.question_id).filter(
        StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(ids)).distinct().all()}


def apply_to_items(items, qs, student, rng=None):
    """Swap in a variant for each calculation question the student has seen
    before (and has a working template). Each changed item gets 'variant'
    (the seed) and 'variant_note'."""
    from utils.mathtext import question_html
    from utils import ai_versions
    rng = rng or random.Random()
    ids = [q.id for q in qs if (q.question_type or '') != 'theory']
    tpls = templates_for(ids)
    try:
        written = ai_versions.approved_for(ids)       # versions written by AI, approved by a teacher
    except Exception:
        from models import db
        db.session.rollback()
        written = {}
    if not tpls and not written:
        return items
    seen = seen_ids(student, set(tpls) | set(written))
    had = _seeds_seen(student, [i for i in written if i in seen]) if written else {}
    for it in items:
        tpl = tpls.get(it.get('id'))
        mine = written.get(it.get('id')) or []
        if (tpl is None and not mine) or it['id'] not in seen:
            continue
        # a written version the student hasn't had yet, or the formula's new numbers
        fresh = [r for r in mine if -r.id not in had.get(it['id'], ())] or mine
        pool = ([None] if tpl is not None else []) + fresh
        pick = rng.choice(pool)
        if pick is not None:
            d = ai_versions._d(pick)
            it['html'] = str(question_html(d['text']))
            opts = [[L, str(question_html(t))] for L, t in d['options']]
            rng.shuffle(opts)
            it['options'] = opts
            it['correct'] = d['correct']
            it['explain'] = str(question_html(d.get('explain') or ''))
            it['explain_ai'] = False
            it['variant'] = -pick.id
            it['variant_note'] = 'New numbers, same method' if pick.kind == 'numbers' else 'Same point, new wording'
            it['year'] = ''
            continue
        seed = rng.randint(1, 2 ** 31 - 1)
        v = make(tpl, seed)
        if v is None:
            continue
        it['html'] = str(question_html(v['text']))
        opts = [[L, str(question_html(t))] for L, t in v['options']]
        rng.shuffle(opts)
        it['options'] = opts
        it['correct'] = v['correct']
        it['explain'] = str(question_html(v['explain']))
        it['explain_ai'] = False
        it['variant'] = seed
        it['variant_note'] = 'New numbers, same method'
        it['year'] = ''
    return items


def _seeds_seen(student, ids):
    """{question id: {seeds this student has answered}}."""
    from models import db, QuestionVariantAnswer
    if not ids:
        return {}
    out = {}
    for qid, sd in db.session.query(QuestionVariantAnswer.question_id, QuestionVariantAnswer.seed).filter(
            QuestionVariantAnswer.student_id == student.id, QuestionVariantAnswer.question_id.in_(list(ids))).all():
        out.setdefault(qid, set()).add(sd)
    return out


def mark(question, seed):
    """The right letter for a variant of this question, or None (no template).
    A negative seed is a version written by AI (-its id)."""
    try:
        seed = int(seed)
    except (TypeError, ValueError):
        return None
    if seed < 0:
        from utils import ai_versions
        d = ai_versions.shown(question, seed)
        return d['correct'] if d else None
    tpl = template_for(question.id)
    return letter_for(tpl, seed) if tpl else None


def remember(student, question, seed, answer):
    from models import db, QuestionVariantAnswer
    ensure_table()
    try:
        db.session.flush()
        db.session.add(QuestionVariantAnswer(student_id=student.id, question_id=question.id, seed=int(seed),
                                             answer_id=answer.id if answer is not None else None))
    except Exception:
        db.session.rollback()
        return
    if answer is not None and not answer.is_correct:
        try:
            db.session.flush()
            if int(seed) < 0:
                from utils import ai_versions
                ai_versions.watch(-int(seed))
            else:
                watch(question.id)
        except Exception:
            pass


def variant_answer_ids(student):
    """Ids of this student's StudyAnswer rows that were on a variant."""
    from models import db, QuestionVariantAnswer
    ensure_table()
    try:
        return {a for (a,) in db.session.query(QuestionVariantAnswer.answer_id).filter(
            QuestionVariantAnswer.student_id == student.id, QuestionVariantAnswer.answer_id.isnot(None)).all()}
    except Exception:
        db.session.rollback()
        return set()


def build_from_parts(q, formula, givens, find):
    """A teacher's own template: the formula, the given values (one
    "symbol = value unit" per line) and the thing to find, in LaTeX without
    \\( \\). The same checks as a template read from the worked solution."""
    class _Q:
        pass
    p = _Q()
    for k in ('id', 'question_type', 'image_url', 'passage_id', 'question_text', 'options', 'correct_option'):
        setattr(p, k, getattr(q, k))
    items = ''.join('[*]\\(%s\\)' % ln.strip() for ln in (givens or '').splitlines() if ln.strip())
    p.explanation = '[b]Formula:[/b] \\(%s\\)[br][b]Given:[/b][ul]%s[/ul][b]Find:[/b] \\(%s\\)' % (
        (formula or '').strip(), items, (find or '').strip())
    return build(p)


def numbers(tpl):
    """{'changes': [...], 'fixed': [...]} — each "symbol = value unit" in
    LaTeX: which given values get new numbers and which stay as they are."""
    out = {'changes': [], 'fixed': []}
    for s in (tpl or {}).get('syms', {}).values():
        line = '%s = %s%s' % (s['tex'], sval(s, s['value']) or fmt_num(s['value'], s['dec']),
                              ('\\ ' + s['unit']) if s.get('unit') else '')
        out['changes' if s.get('var') else 'fixed'].append(line)
    for f in (tpl or {}).get('free') or []:
        out['changes'].append('%s\\ \\text{%s (not in the formula)}' % (f['raw'], f['unit']))
    return out


def parts(tpl):
    """The formula, givens and find of a template, for the edit form."""
    if not tpl:
        return {'formula': '', 'givens': '', 'find': ''}
    lines = ['%s = %s%s' % (s['tex'], s.get('gtex') or fmt_num(s['value'], s['dec']), (' ' + s['unit']) if s.get('unit') else '')
             for s in tpl['syms'].values()]
    return {'formula': tpl.get('formula_tex', ''), 'givens': '\n'.join(lines), 'find': tpl.get('find_tex', '')}


PER_PAGE = 20


def subject_rows(subject_id, limit=300, status=None, page=None, per=PER_PAGE):
    """Templates of one subject for the staff page: [{row, question, sample}].
    With page (1-based): that page of ``per`` rows; the total is in
    subject_total()."""
    from models import QuestionTemplate, MockJAMBQuestion as Q
    ensure_table()
    recheck_saved()
    q = QuestionTemplate.query.filter_by(subject_id=subject_id)
    if status:
        q = q.filter(QuestionTemplate.status == status)
    q = q.order_by(QuestionTemplate.id.desc())
    rows = (q.offset((page - 1) * per).limit(per) if page else q.limit(limit)).all()
    qs = {q.id: q for q in Q.query.filter(Q.id.in_([r.question_id for r in rows] or [-1])).all()}
    out = []
    for r in rows:
        try:
            tpl = json.loads(r.data or '{}')
        except ValueError:
            tpl = None
        out.append({'row': r, 'question': qs.get(r.question_id), 'tpl': tpl,
                    'sample': first_sample(r.data, tpl) if tpl else None})
    return out


_SAMPLE = {}


def first_sample(data, tpl):
    """make(tpl, SAMPLE_SEEDS[0]), remembered per template text: the staff list
    shows the same example every time, and a template whose answer has to be
    solved for takes a while to work out."""
    if data not in _SAMPLE:
        if len(_SAMPLE) > 5000:
            _SAMPLE.clear()
        _SAMPLE[data] = make(tpl, SAMPLE_SEEDS[0])
    return _SAMPLE[data]
