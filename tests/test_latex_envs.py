"""LaTeX environments teachers paste (Overleaf / ChatGPT style): maths blocks
such as align* and cases show as display maths, itemize / enumerate as real
lists — on CBT and Mock JAMB pages, explanations, the editor preview and the
PDF / image paper."""
from utils.latex_wrap import normalize, latex_blocks, lists_text, cbt_html
from utils.mathtext import question_html
from utils.mathjax_content import has_math_markup

ALIGN = "Solve:\n\\begin{align*}\n2x + 3 &= 11 \\\\\nx &= 4 \\label{a}\n\\end{align*}\nThen check."
ITEMS = "Metals?\n\\begin{itemize}\n\\item Iron\n\\item [b]Copper[/b]\n\\item \\textbf{Zinc} \\frac{1}{2}\n\\end{itemize}\nPick one."
LABELS = "\\begin{enumerate}\\item[(i)] \\sqrt{16} = 4 \\item[(ii)] 2^3 = 6\\end{enumerate}"


def test_maths_blocks_become_display_maths():
    n = normalize(ALIGN)
    assert '\\[\\begin{aligned}' in n and '\\end{aligned}\\]' in n
    assert '11 \\\\' in n                       # row breaks kept (not turned into new lines)
    assert '\\label' not in n and normalize(n) == n
    assert normalize('\\begin{cases} x & x>0 \\\\ -x & x<0 \\end{cases}').startswith('\\[\\begin{cases}')
    assert latex_blocks('\\begin{equation} E = mc^2 \\end{equation}') == '\\[E = mc^2\\]'
    assert latex_blocks('\\begin{eqnarray} a &=& b \\end{eqnarray}') == '\\[\\begin{array}{rcl} a &=& b \\end{array}\\]'
    # already inside delimiters: left alone
    s = 'See \\[\\begin{aligned} a&=b \\end{aligned}\\] ok'
    assert normalize(s) == s


def test_lists_become_lists():
    n = normalize(ITEMS)
    assert n == 'Metals?\n[ul][*]Iron[*][b]Copper[/b][*][b]Zinc[/b] \\(\\frac{1}{2}\\)[/ul]Pick one.'
    assert normalize(n) == n
    lab = normalize(LABELS)
    assert lab.startswith('[ol-plain][*](i) \\(\\sqrt{16}') and '[*](ii)' in lab
    nested = normalize('\\begin{itemize}\\item A \\begin{enumerate}\\item a1 \\item a2\\end{enumerate}\\item B\\end{itemize}')
    assert nested == '[ul][*]A [ol][*]a1[*]a2[/ol][*]B[/ul]'


def test_pages_show_real_lists_and_load_maths():
    html = str(cbt_html(ITEMS))
    assert '<ul class="q-list"' in html and 'list-style:disc' in html and '<li><b>Copper</b></li>' in html
    assert '<ol class="q-list"' in str(question_html(normalize('\\begin{enumerate}\\item a\\end{enumerate}')))
    plain = str(question_html(normalize(LABELS)))
    assert 'list-style:none' in plain and '(i)' in plain
    # Mock pages run question_html on the raw text
    assert '\\[\\begin{aligned}' in str(question_html(ALIGN))
    assert '<ul class="q-list"' in str(question_html(ITEMS))
    # escaping still applies inside items
    bad = str(question_html('\\begin{itemize}\\item <img src=x onerror=alert(1)>\\end{itemize}'))
    assert '<img' not in bad and '&lt;img' in bad
    # an environment alone is enough to load MathJax
    assert has_math_markup('\\begin{align*} a&=b \\end{align*}', dollar_delims=False)
    assert not has_math_markup('plain text', dollar_delims=False)


def test_paper_export_text():
    from utils.cbt_paper import wrap_bare
    assert wrap_bare(ITEMS) == 'Metals?\n• Iron\n• [b]Copper[/b]\n• [b]Zinc[/b] \\(\\frac{1}{2}\\)\nPick one.'
    assert lists_text(normalize(LABELS)).startswith('(i) ')
    assert '\\[\\begin{aligned}' in wrap_bare(ALIGN)
