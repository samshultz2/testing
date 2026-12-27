"""Numbers as they are written in questions and options, read and written back.

Used by the new-numbers templates (utils/question_variants.py). A number is
read together with its *form* (how it is written: decimals, thousands
separator, scientific notation, fraction, surd, multiple of pi, ...), so a new
value can be written the same way. Every reading is checked by writing the
value back with its form: when that doesn't give exactly the text it came
from, the number counts as unreadable. A form this module doesn't know is
therefore never misread: the question is left with its own numbers.

Forms (with their common alternatives):

* plain: 12, -3, +5, 0.25, .25, 1,200, 1{,}200, 1\\,200, 12.50, unicode minus
* scientific: 3 \\times 10^{8}, 3.0\\times10^{-5}, 3 × 10⁸, 3 x 10^8,
  2.5 \\cdot 10^{3}, 6.02*10^23, 3e8, 1.6E-19, 10^{-3}
* fractions: \\frac{3}{4}, \\dfrac{3}{4}, \\tfrac{3}{4}, \\frac34, -\\frac{1}{2},
  \\frac{-1}{2}, 2\\frac{1}{2}, 2 \\frac{1}{2}, 3/4, 2 1/2, ½, 2½
* surds: \\sqrt{3}, 2\\sqrt{3}, 2\\sqrt 3, \\frac{\\sqrt{3}}{2},
  \\frac{3\\sqrt{2}}{4}, \\frac{1}{2}\\sqrt{3}, √3, 2√3
* pi: \\pi, 2\\pi, 0.5\\pi, \\frac{\\pi}{4}, \\frac{3\\pi}{2}, \\frac{3}{2}\\pi, π, 2π
* accounting negatives: (1,200) as the whole amount, after N, ₦, \\#, # or $
Units, currency, %, degrees (^{\\circ}, °) and powers or subscripts in units
(ms^{-1}, cm^{3}, H_{2}O) are text around the number, not numbers.
"""
import math
import re
from fractions import Fraction

_SUP = dict(zip('0123456789-+', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'))
_UNSUP = {v: k for k, v in _SUP.items()}
_VULGAR = {'½': (1, 2), '⅓': (1, 3), '⅔': (2, 3), '¼': (1, 4), '¾': (3, 4), '⅕': (1, 5), '⅖': (2, 5),
           '⅗': (3, 5), '⅘': (4, 5), '⅙': (1, 6), '⅚': (5, 6), '⅛': (1, 8), '⅜': (3, 8), '⅝': (5, 8),
           '⅞': (7, 8)}
_VGLYPH = {v: k for k, v in _VULGAR.items()}

# a plain number: grouped thousands (one kind of separator) or not, decimals
_INT = r'(?:\d{1,3}(?:(?P<sep>,|\{,\}|\\,)\d{3})(?:(?P=sep)\d{3})*|\d+)'
_DEC = _INT + r'(?:\.(?P<frac>\d+))?|\.(?P<frac2>\d+)'
_RE_DEC = re.compile(r'(?P<sg>[-−+])?(?P<num>' + _DEC + ')')
_RE_SCI = re.compile(r'(?P<sg>[-−+])?(?P<m>\d+(?:\.\d+)?)(?P<x>\s*(?:\\times|\\cdot|×|·|x|X|\*)\s*10)'
                     r'(?:(?P<p1>\s*\^\s*\{\s*)(?P<e1>[-−+]?\d+)(?P<q1>\s*\})|(?P<p2>\s*\^\s*)(?P<e2>[-−+]?\d)'
                     r'|(?P<e3>[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))')
_RE_SCI0 = re.compile(r'(?P<sg>[-−+])?10(?:(?P<p1>\^\{)(?P<e1>[-−+]?\d+)(?P<q1>\})|(?P<p2>\^)(?P<e2>[-−+]?\d)'
                      r'|(?P<e3>[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))')
_RE_E = re.compile(r'(?P<sg>[-−+])?(?P<m>\d+(?:\.\d+)?)(?P<e>[eE])(?P<es>[-+]?)(?P<ed>\d{1,3})(?![A-Za-z\d])')
_FRAC_CMD = r'\\(?P<cmd>dfrac|tfrac|frac)\s*'
_ARG = lambda n: r'(?:\{(?P<%s>[-−]?\d+)\}|(?P<%s1>\d))' % (n, n)
_RE_FRAC = re.compile(r'(?P<sg>[-−])?(?:(?P<w>\d+)(?P<gap>\s|\\ |\\,|~)?)?' + _FRAC_CMD + _ARG('n') + _ARG('d'))
_RE_SLASH = re.compile(r'(?P<sg>[-−])?(?:(?P<w>\d+) )?(?P<n>\d{1,3})/(?P<d>\d{1,3})(?![\d/])')
_RE_VULG = re.compile(r'(?P<sg>[-−])?(?P<w>\d+)?(?P<v>[' + ''.join(_VULGAR) + '])')
# k·√r and k·π, with the coefficient as a whole number, a decimal or a fraction
_COEF = r'(?P<c>\d+(?:\.\d+)?)?'
_RE_ROOT = re.compile(
    r'(?P<sg>[-−])?(?:'
    r'\\(?P<cmd>dfrac|tfrac|frac)\{(?P<fc>\d+)?(?P<fk>\\sqrt\{(?P<fr>\d+)\}|\\pi|π)\}\{(?P<fd>\d+)\}'   # \frac{3\sqrt{2}}{4}
    r'|\\(?P<cmd2>dfrac|tfrac|frac)\{(?P<pn>\d+)\}\{(?P<pd>\d+)\}(?P<pk>\\sqrt\{(?P<pr>\d+)\}|\\sqrt (?P<pr2>\d)|\\pi|π)'  # \frac{1}{2}\sqrt{3}
    r'|' + _COEF + r'(?P<k>\\sqrt\{(?P<r>\d+)\}|\\sqrt (?P<r2>\d)|√(?P<r3>\d+)|\\pi(?![A-Za-z])|π)'   # 2\sqrt{3}, 2π
    r')')


def _minus(ch):
    return ch if ch in ('-', '−') else '-'


# ---- writing --------------------------------------------------------------------------------
def _group(int_part, sep):
    if not sep or len(int_part) <= 3:
        return int_part
    out = []
    while len(int_part) > 3:
        out.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    return sep.join([int_part] + out)


def _write_dec(v, f):
    dec = f.get('dec', 0)
    s = ('%.' + str(dec) + 'f') % abs(v)
    neg = v < 0 and float(s) != 0
    ip, _, fp = s.partition('.')
    if f.get('trim'):
        fp = fp.rstrip('0')                     # options written as 22.5 and 11.25, not 22.50
    ip = _group(ip, f.get('sep', ''))
    if not f.get('lead', True) and ip == '0' and fp:
        ip = ''
    body = ip + ('.' + fp if fp else '')
    if neg:
        if f.get('paren'):
            return '(' + body + ')'
        return f.get('minus', '-') + body
    return ('+' if f.get('plus') and float(s) != 0 else '') + body


def _exp_text(e, f):
    style = f['estyle']
    if style == 'sup':
        t = str(e)
        if e < 0:
            t = '-' + str(-e)
        elif f.get('eplus'):
            t = '+' + t
        return ''.join(_SUP[c] for c in t)
    t = (f.get('eminus', '-') + str(-e)) if e < 0 else (('+' if f.get('eplus') else '') + str(e))
    if style == 'bare' and len(t) > 1 and not (len(t) == 2 and t[0] in '-−+'):
        return None                           # 10^12 written without braces would draw wrong
    if style == 'bare' and len(t) == 2 and t[0] in '-−+' and len(str(abs(e))) > 1:
        return None
    if style == 'e' and f.get('epad'):
        t = (f.get('eminus', '-') if e < 0 else ('+' if f.get('eplus') else '')) + str(abs(e)).zfill(f['epad'])
    return t


def _write_sci(v, f):
    if v == 0:
        return None
    mdec = f.get('mdec', 0)
    if f.get('nomant'):
        e = round(math.log10(abs(v)))
        if abs(abs(v) - 10.0 ** e) > 1e-9 * abs(v) or v < 0:
            return None
        et = _exp_text(e, f)
        return None if et is None else f['pre10'] + et + f.get('post', '')
    if f.get('norm', True):
        e = math.floor(math.log10(abs(v)))
        m = round(abs(v) / 10.0 ** e, mdec)
        if m >= 10:
            e += 1
            m = round(abs(v) / 10.0 ** e, mdec)
    else:
        e = f['e0']
        m = round(abs(v) / 10.0 ** e, mdec)
        if m == 0:
            return None
    et = _exp_text(e, f)
    if et is None:
        return None
    sign = f.get('minus', '-') if v < 0 else ('+' if f.get('plus') else '')
    if f['estyle'] == 'e':
        return sign + ('%.' + str(mdec) + 'f') % m + f['echar'] + et
    return sign + ('%.' + str(mdec) + 'f') % m + f['x'] + f['p'] + et + f.get('q', '')


def _fraction(v, den_max=1000):
    fr = Fraction(v).limit_denominator(den_max)
    return fr if abs(float(fr) - v) <= 1e-9 * max(1.0, abs(v)) else None


def _frac_tex(n, d, f):
    cmd = f.get('cmd', 'frac')
    if f.get('nobrace') and n < 10 and d < 10:
        return '\\%s%d%d' % (cmd, n, d)
    return '\\%s{%d}{%d}' % (cmd, n, d)


def _write_frac(v, f):
    fr = _fraction(v)
    if fr is None:
        return None
    neg, fr = fr < 0, abs(fr)
    sg = f.get('minus', '-') if neg else ''
    if fr.denominator == 1:
        return sg + str(fr.numerator)
    kind = f['k']
    if kind == 'vulgar':
        w, r = divmod(fr.numerator, fr.denominator)
        g = _VGLYPH.get((r, fr.denominator))
        if g is None or (w and not f.get('mixed')):
            return None
        return sg + (str(w) if w else '') + g
    if kind == 'slash':
        w, r = divmod(fr.numerator, fr.denominator)
        if f.get('mixed') and w:
            return sg + '%d %d/%d' % (w, r, fr.denominator)
        return sg + '%d/%d' % (fr.numerator, fr.denominator)
    w, r = divmod(fr.numerator, fr.denominator)
    if f.get('mixed') and w:
        return sg + str(w) + f.get('gap', '') + _frac_tex(r, fr.denominator, f)
    if neg and f.get('negin'):                 # \frac{-1}{2}
        return '\\%s{-%d}{%d}' % (f.get('cmd', 'frac'), fr.numerator, fr.denominator)
    return sg + _frac_tex(fr.numerator, fr.denominator, f)


def _write_root(v, f):
    """k·√r or k·π, k a whole number, a fraction or (when it was) a decimal."""
    unit = math.sqrt(f['r']) if f['k'] == 'sqrt' else math.pi
    k = v / unit
    neg = k < 0
    k = abs(k)
    sg = f.get('minus', '-') if neg else ''
    sym = f['sym']                              # \sqrt{3}, √3, \pi, π (as written)
    style = f['style']
    if style == 'dec':
        dec = f.get('dec', 0)
        if abs(k - round(k, dec)) > 1e-9 * max(1.0, k):
            return None
        kt = ('%.' + str(dec) + 'f') % k
        return sg + ('' if kt in ('1', '1.0') and f.get('one_bare') else kt) + sym
    fr = _fraction(k, 100)
    if fr is None or fr == 0:
        return None
    n, d = fr.numerator, fr.denominator
    if d == 1:
        return sg + ('' if n == 1 else str(n)) + sym
    cmd = f.get('cmd', 'frac')
    if style == 'outer':                        # \frac{1}{2}\sqrt{3}
        return sg + '\\%s{%d}{%d}' % (cmd, n, d) + sym
    return sg + '\\%s{%s%s}{%d}' % (cmd, '' if n == 1 else str(n), sym, d)   # \frac{3\sqrt{2}}{4}


def write(v, f):
    """The value written in form ``f``, or None when it can't be written that
    way exactly (a fraction that isn't one, a multiple of √3 that isn't, ...)."""
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return None
    k = f.get('k', 'dec')
    if k == 'dec':
        return _write_dec(v, f)
    if k == 'sci':
        return _write_sci(v, f)
    if k in ('frac', 'slash', 'vulgar'):
        return _write_frac(v, f)
    if k in ('sqrt', 'pi'):
        return _write_root(v, f)
    return None


def shown(v, f):
    """(text, the value that text stands for) or None."""
    t = write(v, f)
    if t is None:
        return None
    r = read_option(t)                         # read back: it must be one whole number
    if r is None or r['pre'] or r['suf']:
        return None
    return t, r['value']


def snap(v, f):
    """The nearest value that form ``f`` writes exactly (for picking new
    numbers): same decimals, same mantissa decimals, same denominator."""
    k = f.get('k', 'dec')
    if k == 'dec':
        return round(v, f.get('dec', 0))
    if k == 'sci':
        if v == 0:
            return None
        e = math.floor(math.log10(abs(v))) if f.get('norm', True) else f['e0']
        m = round(v / 10.0 ** e, f.get('mdec', 0))
        return m * 10.0 ** e if m else None
    if k in ('frac', 'slash', 'vulgar'):
        d = f.get('d0') or 1
        n = round(v * d)
        return n / d if n else None
    if k in ('sqrt', 'pi'):
        unit = math.sqrt(f['r']) if k == 'sqrt' else math.pi
        d = f.get('d0') or 1
        n = round(v / unit * d)
        return n * unit / d if n else None
    return None


def precision(f):
    """Decimal places that stand for this form's precision (for comparing)."""
    k = f.get('k', 'dec')
    if k == 'dec':
        return f.get('dec', 0)
    return 9                                       # exact forms: compared by a relative margin


# ---- reading ------------------------------------------------------------------------------
def _read_dec(m):
    num = m.group('num')
    sep = m.group('sep') or ''
    frac = m.group('frac') or m.group('frac2') or ''
    sg = m.group('sg') or ''
    raw = num.replace(sep, '') if sep else num
    v = float(raw)
    if sg in ('-', '−'):
        v = -v
    f = {'k': 'dec', 'dec': len(frac), 'sep': sep, 'lead': not num.startswith('.'), 'minus': _minus(sg),
         'plus': sg == '+'}
    return v, f


def _exp_val(m):
    e = m.group('e1') or m.group('e2')
    if e is not None:
        return int(e.replace('−', '-')), ('braced' if m.group('e1') is not None else 'bare'), \
            ('−' if '−' in e else '-'), e.startswith('+')
    e3 = m.group('e3')
    t = ''.join(_UNSUP[c] for c in e3)
    return int(t), 'sup', '-', t.startswith('+')


def _read_sci(m):
    e, style, eminus, eplus = _exp_val(m)
    mt = m.group('m')
    mv = float(mt)
    sg = m.group('sg') or ''
    v = mv * 10.0 ** e
    if sg in ('-', '−'):
        v = -v
    f = {'k': 'sci', 'mdec': len(mt.split('.')[1]) if '.' in mt else 0, 'x': m.group('x'),
         'p': m.group('p1') or m.group('p2') or '', 'q': m.group('q1') or '', 'estyle': style,
         'eminus': eminus, 'eplus': eplus, 'norm': 1 <= mv < 10, 'e0': e, 'minus': _minus(sg), 'plus': sg == '+'}
    return v, f


def _read_sci0(m):
    e, style, eminus, eplus = _exp_val(m)
    if m.group('sg'):
        return None
    return 10.0 ** e, {'k': 'sci', 'nomant': True, 'pre10': '10' + (m.group('p1') or m.group('p2') or ''),
                       'post': m.group('q1') or '', 'estyle': style, 'eminus': eminus, 'eplus': eplus}


def _read_e(m):
    mt, es, ed = m.group('m'), m.group('es'), m.group('ed')
    e = int(ed) * (-1 if es == '-' else 1)
    v = float(mt) * 10.0 ** e
    sg = m.group('sg') or ''
    if sg in ('-', '−'):
        v = -v
    mv = float(mt)
    return v, {'k': 'sci', 'estyle': 'e', 'echar': m.group('e'), 'mdec': len(mt.split('.')[1]) if '.' in mt else 0,
               'eplus': es == '+', 'epad': len(ed) if ed.startswith('0') and len(ed) > 1 else 0,
               'norm': 1 <= mv < 10, 'e0': e, 'minus': _minus(sg), 'plus': sg == '+'}


def _read_frac(m):
    n = m.group('n') if m.group('n') is not None else m.group('n1')
    d = m.group('d') if m.group('d') is not None else m.group('d1')
    nobrace = m.group('n1') is not None and m.group('d1') is not None
    negin = n.startswith(('-', '−'))
    ni, di = int(n.replace('−', '-')), int(d)
    if di == 0:
        return None
    w = m.group('w')
    if w is not None and negin:
        return None
    fr = Fraction(abs(ni), di) + (int(w) if w else 0)
    sg = m.group('sg') or ''
    if negin or sg:
        fr = -fr
    return float(fr), {'k': 'frac', 'cmd': m.group('cmd'), 'nobrace': nobrace, 'mixed': w is not None,
                       'gap': m.group('gap') or '', 'negin': negin, 'minus': _minus(sg), 'd0': di}


def _read_slash(m):
    d = int(m.group('d'))
    if d == 0:
        return None
    fr = Fraction(int(m.group('n')), d) + (int(m.group('w')) if m.group('w') else 0)
    if m.group('sg'):
        fr = -fr
    return float(fr), {'k': 'slash', 'mixed': m.group('w') is not None, 'minus': _minus(m.group('sg') or ''), 'd0': d}


def _read_vulg(m):
    n, d = _VULGAR[m.group('v')]
    fr = Fraction(n, d) + (int(m.group('w')) if m.group('w') else 0)
    if m.group('sg'):
        fr = -fr
    return float(fr), {'k': 'vulgar', 'mixed': m.group('w') is not None, 'minus': _minus(m.group('sg') or ''), 'd0': d}


def _read_root(m):
    sg = m.group('sg') or ''
    f = {'minus': _minus(sg)}
    if m.group('cmd'):                          # \frac{3\sqrt{2}}{4}
        sym = m.group('fk')
        c = Fraction(int(m.group('fc') or 1), int(m.group('fd')))
        r = m.group('fr')
        f.update(style='inner', cmd=m.group('cmd'), d0=int(m.group('fd')))
    elif m.group('cmd2'):                       # \frac{1}{2}\sqrt{3}
        sym = m.group('pk')
        c = Fraction(int(m.group('pn')), int(m.group('pd')))
        r = m.group('pr') or m.group('pr2')
        f.update(style='outer', cmd=m.group('cmd2'), d0=int(m.group('pd')))
    else:
        sym = m.group('k')
        ct = m.group('c')
        r = m.group('r') or m.group('r2') or m.group('r3')
        if ct and '.' in ct:
            c = float(ct)
            f.update(style='dec', dec=len(ct.split('.')[1]))
        else:
            c = Fraction(int(ct or 1))
            f.update(style='inner', cmd='frac', d0=1)
    if c == 0:
        return None
    if r is not None:
        if int(r) < 2:
            return None
        f.update(k='sqrt', r=int(r))
        unit = math.sqrt(int(r))
    else:
        f.update(k='pi')
        unit = math.pi
    f['sym'] = sym
    v = float(c) * unit
    return (-v if sg else v), f


_READERS = ((_RE_ROOT, _read_root), (_RE_SCI, _read_sci), (_RE_E, _read_e), (_RE_FRAC, _read_frac),
            (_RE_VULG, _read_vulg), (_RE_SCI0, _read_sci0), (_RE_SLASH, _read_slash), (_RE_DEC, _read_dec))
_STARTS = re.compile(r'[-−+]?(?:\d|\.\d|\\(?:d|t)?frac|\\sqrt|\\pi(?![A-Za-z])|√|π|[' + ''.join(_VULGAR) + '])')
# letters that may stand right before an amount: currency
_CURRENCY_BEFORE = ('N', '₦', '#', '$')


def _context_ok(text, start, end):
    """Not part of a power, subscript, label (P1, R_2), or another number."""
    before = text[:start]
    if re.search(r'[\^_]\s*\{?\s*[-−+]?\s*$', before):
        return False                             # ms^{-1}, H_{2}O, x^2: in a power or subscript
    prev = before[-1:]
    if prev.isdigit() or prev == '.':
        return False
    if prev.isalpha() and prev not in _CURRENCY_BEFORE and not before.endswith(('\\times', '\\cdot')):
        if not re.search(r'\\[A-Za-z]+$', before):      # \text{N}400 is fine, P1 / R2 are labels
            return False
    after = text[end:]
    if re.match(r'\s*\^(?!\s*\{?\s*\\circ|\s*\\circ|\s*\{\s*o\s*\}|\s*o(?![A-Za-z]))', after):
        return False                             # 2^{3}: a power of the number (degrees are fine)
    if re.match(r'\d|\.\d|,\d', after):
        return False                             # part of a longer number (a full stop after it is fine)
    return True


def scan(text):
    """Every number in the text: [{start, end, value, form, ok}]. ``ok`` is
    False for a number that couldn't be read exactly (it must not be used)."""
    text = str(text or '')
    out, i = [], 0
    while i < len(text):
        m0 = _STARTS.match(text, i)
        if not m0 or (i > 0 and (text[i - 1].isdigit() or text[i - 1] == '.')):
            i += 1
            continue
        best = None
        for rx, rd in _READERS:
            m = rx.match(text, i)
            if not m or m.end() == i:
                continue
            try:
                r = rd(m)
            except (ValueError, ZeroDivisionError, OverflowError, KeyError):
                r = None
            if r is None:
                continue
            if best is None or m.end() > best[0]:
                best = (m.end(), r)
        if best is None:
            i += 1
            continue
        end, (v, f) = best
        start = i
        sg_in = text[i] in '-−+'
        if sg_in and i > 0 and (text[i - 1].isalnum() or text[i - 1] in ')}'):
            # "5 - 3", "x-2": an operator, not a sign
            i += 1
            continue
        ok = _context_ok(text, start, end) and write(v, f) == text[start:end]
        out.append({'start': start, 'end': end, 'value': v, 'form': f, 'ok': ok, 'raw': text[start:end]})
        i = end
    # a power or subscript after a number (2^{3}, m^{2}) is skipped above; drop
    # tokens that sit inside one (the 3 of 2^{3})
    return [t for t in out if not re.search(r'[\^_]\s*\{?\s*[-−+]?\s*$', text[:t['start']])]


def close(a, b):
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def read_option(text):
    """{'value', 'form', 'pre', 'suf'} for an option that is one number with
    words, a unit or a currency around it, else None. Checked: pre + the
    number written back + suf is exactly the option."""
    t = str(text or '')
    toks = scan(t)
    if len(toks) != 1 or not toks[0]['ok']:
        return None
    tk = toks[0]
    pre, suf = t[:tk['start']], t[tk['end']:]
    v, f = tk['value'], dict(tk['form'])
    # accounting: (1,200) after a currency (or alone) is minus 1,200
    if f['k'] == 'dec' and v > 0 and re.search(r'\(\s*$', pre) and re.match(r'^\s*\)', suf):
        p2, s2 = re.sub(r'\(\s*$', '', pre), re.sub(r'^\s*\)', '', suf)
        if re.fullmatch(r'\s*(?:\\\(\s*)?(?:N|₦|\\#|#|\$|NGN|USD)?\s*', p2) and re.fullmatch(r'\s*(?:\\\))?\s*', s2):
            f['paren'] = True
            v = -v
            if write(v, f) != t[len(p2):len(t) - len(s2)]:
                return None
            pre, suf = p2, s2
            return {'value': v, 'form': f, 'pre': pre, 'suf': suf} if pre + write(v, f) + suf == t else None
    if pre + write(v, f) + suf != t:
        return None
    return {'value': v, 'form': f, 'pre': pre, 'suf': suf}


def read_given(tex):
    """(value, form, unit, raw) from a Given line's value ('10\\ \\text{m/s}',
    '3.0 \\times 10^{8}\\ \\text{m/s}', '\\frac{1}{2}\\ \\text{kg}'), else None."""
    t = str(tex or '').strip()
    toks = scan(t)
    if not toks or toks[0]['start'] != 0 or not toks[0]['ok'] or len(toks) > 1:
        return None
    tk = toks[0]
    unit = t[tk['end']:].strip()
    unit = re.sub(r'^(\\[ ,;!]|~)+', '', unit).strip()
    return tk['value'], tk['form'], unit, tk['raw']
