"""Short question previews (notifications, Home cards) show maths as readable
text, not raw LaTeX."""
from utils.mathtext import latex_to_text, plain_preview


def test_chemistry_equation_reads_cleanly():
    s = r'\(\text{Na}_2\text{CO}_3+2\text{HCl}\rightarrow2\text{NaCl}+\text{H}_2\text{O}+\text{CO}_2\)'
    assert latex_to_text(s) == 'Na₂CO₃+2HCl→2NaCl+H₂O+CO₂'


def test_fractions_roots_and_units():
    assert latex_to_text(r'Find \(\frac{x^2}{2}\) when \(x=\sqrt{4}\)') == 'Find x²/2 when x=√4'
    assert latex_to_text(r'\(v = 3\times10^{8}\,\text{m/s}\)') == 'v = 3×10⁸ m/s'
    assert latex_to_text(r'\(\left(\frac{a+b}{c}\right)\)') == '((a+b)/c)'


def test_preview_strips_html_and_cuts_after_converting():
    p = plain_preview('<p>Balance &amp; \\(\\text{H}_2\\text{O}\\)</p>' + ' word' * 40, 30)
    assert p.startswith('Balance & H₂O') and p.endswith('…') and '\\' not in p
