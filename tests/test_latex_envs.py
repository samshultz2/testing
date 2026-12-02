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


def test_a_pasted_worked_solution(app):
    """A typical ChatGPT / Overleaf worked solution: $…$ maths, \\textbf headings
    with maths inside, itemize, \\[ … \\], align*, \\textit."""
    import os
    from utils.latex_wrap import dollars
    src = open(os.path.join(os.path.dirname(__file__), 'data', 'latex_worked_solution.txt'), encoding='utf-8').read()
    n = normalize(src)
    assert normalize(n) == n
    assert '$' not in n and '\\textbf' not in n and '\\textit' not in n and '\\begin{itemize}' not in n
    assert '[b]Step 2: Find the half-length of the chord (\\(MB\\))[/b]' in n          # braces matched across maths
    assert '[b]Step 3: Calculate the distance \\(OM\\) using Pythagoras\' theorem[/b]' in n
    assert '[*]Radius of the circle (\\(r = OB\\)) = \\(5\\text{ cm}\\)' in n            # \text inside maths kept
    assert '\\[\\begin{aligned}' in n and 'OM &= \\sqrt{16} = 4\\text{ cm}' in n
    html = str(question_html(n))
    assert html.count('<li>') == 4 and '<b>Conclusion:</b>' in html
    assert '[b]' not in html and '\\textbf' not in html
    # prices are not maths
    assert dollars('It costs $5 and $10.') == 'It costs $5 and $10.'


def test_mock_question_tidied_on_save(app, auth_client):
    from models import db, Subject, MockJAMBQuestion
    from tests.conftest import auth_csrf
    with app.app_context():
        sub = Subject.query.first() or Subject(name='Maths LX', is_active=True)
        db.session.add(sub); db.session.flush()
        q = MockJAMBQuestion(subject_id=sub.id, question_text='x', option_a='a', option_b='b', option_c='c',
                             option_d='d', correct_option='A', marks=1, exam_body='JAMB')
        db.session.add(q); db.session.commit(); qid = q.id
    r = auth_client.post('/mock-jamb/bank/question/%d/edit' % qid, data={
        '_csrf_token': auth_csrf(auth_client), 'question_text': '\\textbf{Find} $x$ if:\n\\begin{itemize}\\item $2x = 4$\\end{itemize}',
        'option_a': '$2$', 'option_b': '\\frac{1}{2}', 'option_c': '4', 'option_d': '8', 'correct_option': 'A',
        'section': '', 'exam_body': 'JAMB'})
    assert r.status_code in (302, 303)
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, qid)
        assert q.question_text == '[b]Find[/b] \\(x\\) if:\n[ul][*]\\(2x = 4\\)[/ul]'
        assert q.option_a == '\\(2\\)' and q.option_b == '\\(\\frac{1}{2}\\)' and q.option_c == '4'
        db.session.delete(q); db.session.commit()


def test_newline_commands_are_line_breaks():
    """\\\\ and \\newline (and Enter in the editor, saved as [br]) start a new line
    on every page; inside maths \\\\ stays a row break; plain new lines in
    imported text are not forced."""
    from utils.latex_wrap import line_breaks
    assert normalize('Line one \\\\ Line two') == 'Line one[br]Line two'
    assert normalize('First\\newline Second') == 'First[br]Second'
    assert normalize('Given \\(x\\) \\\\ find \\(y\\)') == 'Given \\(x\\)[br]find \\(y\\)'
    assert normalize('\\[a \\\\ b\\]') == '\\[a \\\\ b\\]'                         # a matrix row, not a line break
    n = normalize('\\begin{align*} a&=b \\\\ c&=d \\end{align*} then \\\\ done')
    assert '\\\\ c&=d' in n and n.endswith('then[br]done') and normalize(n) == n
    for page in (str(question_html('Line one \\\\ Line two')), str(cbt_html('Line one \\\\ Line two')),
                 str(question_html('saved[br]text'))):
        assert '<br>' in page and '\\\\' not in page and '[br]' not in page
    assert '<br>' not in str(question_html('scanned\ntext'))                     # stray line breaks: unchanged
    assert line_breaks('\\(a \\\\ b\\) x \\\\ y') == '\\(a \\\\ b\\) x[br]y'
    assert lists_text('one[br]two') == 'one\ntwo'                                  # PDF paper
    from utils.cbt_paper import wrap_bare
    assert wrap_bare('Line one \\\\ Line two') == 'Line one\nLine two'
