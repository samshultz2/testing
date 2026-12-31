"""Long formulas break onto the next line at sensible places (utils.math_wrap)."""
from utils.math_wrap import breakable, pieces


def test_breaks_at_relations_first_then_operators():
    assert pieces(r'P \div \sin \alpha = Q \div \sin \beta = R \div \sin \gamma') == [
        r'P \div \sin \alpha =', r' Q \div \sin \beta =', r' R \div \sin \gamma']
    sets = pieces(r'n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(A \cap C) - n(B \cap C) + n(A \cap B \cap C)')
    assert sets[0] == r'n(A \cup B \cup C) =' and r' n(A \cap B) -' in sets


def test_never_inside_fractions_powers_matrices_or_text():
    assert pieces(r'x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}') == ['x =', r' \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}']
    m = pieces(r'A = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \Rightarrow A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix}')
    assert all(p.count(r'\begin') == p.count(r'\end') for p in m) and len(m) == 4
    assert pieces(r'\begin{array}{|c|c|} p & q \\ T & F \end{array}') == [r'\begin{array}{|c|c|} p & q \\ T & F \end{array}']
    assert pieces('v = u + at') == ['v = u + at']                            # short: left alone
    assert pieces(r'1,000 + 2,000 + 3,000 = 6,000')[0] == '1,000 + 2,000 + 3,000 ='   # 1,000 is a number


def test_chemical_equation_and_set_listing():
    assert pieces(r'\mathrm{2C_{2}H_{6} + 7O_{2} \longrightarrow 4CO_{2} + 6H_{2}O}') == [
        r'\mathrm{2C_{2}H_{6} + 7O_{2} \longrightarrow}', r'\mathrm{4CO_{2} + 6H_{2}O}']
    assert len(pieces(r'A = \{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13\}')) > 2


def test_html_keeps_the_whole_formula_for_explain_this():
    h = breakable(r'<p>So \(180\,000 + 30\,000 - 8000 = 202\,000\) and n(A∪B)=n(A)+n(B)−n(A∩B)</p>')
    assert '<span class="mx-g" data-tex="180\\,000 + 30\\,000 - 8000 = 202\\,000">' in h
    assert h.count(r'\(') == 2 and '<wbr>' in h and 'n(A∪B)=<wbr>n(A)+<wbr>' in h
    assert breakable('<style>a{b:c}</style><p>short</p>') == '<style>a{b:c}</style><p>short</p>'


def test_notes_tables_become_cards_on_a_phone():
    from utils import topic_notes as tn
    h = str(tn.render('| Property | Alpha | Beta |\n|---|---|---|\n| Charge | +2 | -1 |'))
    assert 'tn-stack' in h and 'data-label="Alpha"' in h and '@media (max-width:600px)' in h


SAMPLES = [
    r'n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(A \cap C) - n(B \cap C) + n(A \cap B \cap C)',
    r'P \div \sin \alpha = Q \div \sin \beta = R \div \sin \gamma', r'x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}',
    r'\mathrm{2C_{2}H_{6} + 7O_{2} \longrightarrow 4CO_{2} + 6H_{2}O}', r'A = \{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12\}',
    r'0.125[3 + 1.5 + 2(2.8235 + 2.4 + 1.92)] = 0.125(18.787)', r'1,000 + 2,000 + 3,000 = 6,000', 'v = u + at',
    r'\left( a + b \right)^2 = a^2 + 2ab + b^2 + c + d', r'\begin{array}{|c|c|} p & q \\ T & F \end{array}',
    r'A = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \Rightarrow A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix}',
    r'59\,410 + 20\,000 + 2500 + 90 + 6500 = 88\,500', r'{a \over b} + c + d + e + f + g + h = 1',
]


def test_browser_copy_cuts_formulas_like_the_server():
    """static/js/math_wrap.js (every maths page in the student app) follows the same rules."""
    import json, os, shutil, subprocess
    import pytest
    if not shutil.which('node'):
        pytest.skip('node not installed')
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'js', 'math_wrap.js')
    js = ("var window={};var document={};eval(require('fs').readFileSync(%s,'utf8'));"
          "console.log(JSON.stringify(%s.map(function(t){return window.mathWrapPieces(t)})))") % (json.dumps(src), json.dumps(SAMPLES))
    got = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    assert got == [pieces(t) for t in SAMPLES]


def test_app_copy_of_math_wrap_is_up_to_date():
    import subprocess, sys
    assert subprocess.run([sys.executable, 'scripts/build_note_select.py', '--check']).returncode == 0
