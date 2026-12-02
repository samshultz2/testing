"""CBT exam: edit a question (re-marking finished scripts) and download the
exam as a typeset A4 question paper (PDF / PNG pages)."""
import io
import uuid

from models import db, CBTExam, CBTQuestion, CBTAttempt, CBTAnswer, Student
from tests.conftest import auth_csrf

MATHS = r"Simplify \(\frac{3}{4} + \frac{2}{3}\) and find \(\sqrt{b^2-4ac}\) when \(A = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}\)."


def _exam():
    e = CBTExam(title='Paper ' + uuid.uuid4().hex[:6], duration_minutes=40)
    db.session.add(e); db.session.flush()
    db.session.add(CBTQuestion(exam_id=e.id, question_text=MATHS, option_a=r'\(\frac{17}{12}\)', option_b='2',
                               option_c=r'\(1\tfrac{1}{12}\)', option_d='[b]none[/b]', correct_option='A', marks=1, order=1))
    db.session.add(CBTQuestion(exam_id=e.id, question_text='Which is a gas?\n[table: State | Example ; gas | oxygen]',
                               option_a='iron', option_b='oxygen', option_c='water', option_d='salt',
                               correct_option='B', marks=1, order=2))
    return e


def test_typesetter_lays_out_maths_as_boxes():
    from utils.texbox import typeset, Frac, Sqrt
    b = typeset(r'\frac{a+b}{2} = \sqrt{x^2}', 11)
    kinds = {type(x).__name__ for x in b.items}
    assert 'Frac' in kinds and 'Sqrt' in kinds
    frac = next(x for x in b.items if isinstance(x, Frac))
    assert frac.h > 11 * .5 and frac.d > 0                 # numerator above, denominator below the line
    # the visual editor saves compact LaTeX: \frac34 is 3 over 4, not "34"
    fr = [x for x in typeset(r'\frac34+\frac23', 11).items if isinstance(x, Frac)]
    assert [(f.num.text, f.den.text) for f in fr] == [('3', '4'), ('2', '3')]
    # an unknown command never breaks the paper
    assert typeset(r'\weirdcmd{x} + 1', 11).w > 0
    # too wide → scaled to fit
    assert typeset(r'x' * 200, 11, max_w=100).w <= 100.01


def test_paper_versions_render(app, auth_client):
    import fitz
    with app.app_context():
        e = _exam(); db.session.commit(); eid = e.id
    try:
        for version in ('paper', 'marked', 'key_end', 'key'):
            r = auth_client.get('/cbt/exams/%d/paper?version=%s&cols=2' % (eid, version))
            assert r.status_code == 200 and r.mimetype == 'application/pdf'
            assert 'attachment' in r.headers['Content-Disposition']
            doc = fitz.open(stream=r.data, filetype='pdf')
            assert doc.page_size if hasattr(doc, 'page_size') else True
            w, h = doc[0].rect.width, doc[0].rect.height
            assert abs(w - 595.3) < 1 and abs(h - 841.9) < 1             # A4 portrait
            text = ''.join(p.get_text() for p in doc)
            if version == 'key':
                assert 'ANSWER KEY' in text and 'Which is a gas' not in text
            else:
                assert 'Which is a gas' in text and 'oxygen' in text
                assert '\\frac' not in text and 'begin{pmatrix}' not in text   # maths typeset, not raw LaTeX
            assert ("TEACHER'S COPY" in text) == (version == 'marked')
            if version == 'paper':
                assert 'Name:' in text and 'ANSWER KEY' not in text
            if version == 'key_end':
                assert doc.page_count >= 2 and 'ANSWER KEY' in doc[-1].get_text()
        # page images for the preview / image download
        r = auth_client.get('/cbt/exams/%d/paper?format=image&preview=1&page=1' % eid)
        assert r.status_code == 200 and r.mimetype == 'image/png' and r.headers['X-Total-Pages'] == '1'
        assert r.data[:8] == b'\x89PNG\r\n\x1a\n'
        page = auth_client.get('/cbt/exams/%d' % eid).get_data(as_text=True)
        assert 'Download paper' in page and 'cpModal' in page and '/cbt/questions/' in page
    finally:
        with app.app_context():
            db.session.delete(db.session.get(CBTExam, eid)); db.session.commit()


def test_edit_question_and_remark_submitted_scripts(app, auth_client):
    with app.app_context():
        e = _exam()
        st = Student(student_id='CPP' + uuid.uuid4().hex[:5], first_name='Ada', surname='Paper', gender='Female')
        db.session.add(st); db.session.flush()
        q1, q2 = e.questions.order_by(CBTQuestion.order).all()
        att = CBTAttempt(exam_id=e.id, student_id=st.id, status='Submitted', raw_score=1, score=1)
        db.session.add(att); db.session.flush()
        db.session.add(CBTAnswer(attempt_id=att.id, question_id=q1.id, selected_option='C', is_correct=False))
        db.session.add(CBTAnswer(attempt_id=att.id, question_id=q2.id, selected_option='B', is_correct=True))
        db.session.commit()
        eid, qid, aid, stid = e.id, q1.id, att.id, st.id
    try:
        page = auth_client.get('/cbt/questions/%d/edit' % qid).get_data(as_text=True)
        assert 'Edit question 1' in page and '1 of 2' in page and 'already submitted' in page
        assert 'frac{17}{12}' in page
        r = auth_client.post('/cbt/questions/%d/edit' % qid, data={
            '_csrf_token': auth_csrf(auth_client), 'question_text': 'Simplify \\(\\frac{1}{2}+\\frac{1}{2}\\).',
            'option_a': '2', 'option_b': '0', 'option_c': '1', 'option_d': '3', 'correct_option': 'C', 'marks': '2'})
        assert r.status_code == 302 and r.headers['Location'].endswith('#q%d' % qid)
        with app.app_context():
            q = db.session.get(CBTQuestion, qid)
            assert q.correct_option == 'C' and q.marks == 2 and q.option_c == '1' and 'frac{1}{2}' in q.question_text
            att = db.session.get(CBTAttempt, aid)
            assert att.raw_score == 3 and att.status == 'Submitted'          # re-marked: 2 + 1
            assert CBTAnswer.query.filter_by(attempt_id=aid, question_id=qid).one().is_correct
        # missing answer is refused, nothing changes
        auth_client.post('/cbt/questions/%d/edit' % qid, data={
            '_csrf_token': auth_csrf(auth_client), 'question_text': 'x', 'correct_option': ''})
        with app.app_context():
            assert db.session.get(CBTQuestion, qid).correct_option == 'C'
    finally:
        with app.app_context():
            CBTAnswer.query.filter_by(attempt_id=aid).delete()
            db.session.delete(db.session.get(CBTAttempt, aid))
            db.session.delete(db.session.get(CBTExam, eid))
            db.session.delete(db.session.get(Student, stid))
            db.session.commit()


def test_bare_latex_is_treated_as_maths(app, auth_client):
    """\\frac{3}{4} typed without \\( … \\) shows (and prints, and saves) as maths."""
    from utils.latex_wrap import wrap_bare
    assert wrap_bare(r'Simplify \frac{3}{4} + \frac{2}{3}.') == r'Simplify \(\frac{3}{4} + \frac{2}{3}\).'
    assert wrap_bare(r'Find x if 2x^2 + \sqrt{5} = 0 now') == r'Find x if \(2x^2 + \sqrt{5} = 0\) now'
    assert wrap_bare(r'Already \(\frac{1}{2}\) and $x^2$') == r'Already \(\frac{1}{2}\) and $x^2$'
    assert wrap_bare('Plain words, $5 and $10') == 'Plain words, $5 and $10'
    assert wrap_bare(r'\begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix} is A') == \
        r'\(\begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}\) is A'
    with app.app_context():
        e = CBTExam(title='Bare ' + uuid.uuid4().hex[:6]); db.session.add(e); db.session.flush()
        q = CBTQuestion(exam_id=e.id, question_text=r'Simplify \frac{3}{4}', option_a=r'\frac{1}{2}', option_b='2',
                        option_c='3', option_d='4', correct_option='A', marks=1, order=1)
        db.session.add(q); db.session.commit(); eid, qid = e.id, q.id
    try:
        page = auth_client.get('/cbt/questions/%d/edit' % qid).get_data(as_text=True)
        assert r'Simplify \(\frac{3}{4}\)</textarea>' in page and r'value="\(\frac{1}{2}\)"' in page
        assert r'\(\frac{3}{4}\)' in auth_client.get('/cbt/exams/%d' % eid).get_data(as_text=True)
        import fitz
        pdf = auth_client.get('/cbt/exams/%d/paper' % eid).data
        assert 'frac' not in ''.join(p.get_text() for p in fitz.open(stream=pdf, filetype='pdf'))
        auth_client.post('/cbt/questions/%d/edit' % qid, data={
            '_csrf_token': auth_csrf(auth_client), 'question_text': r'Find \sqrt{16}', 'option_a': r'\frac{8}{2}',
            'option_b': '2', 'option_c': '3', 'option_d': '5', 'correct_option': 'A', 'marks': '1'})
        with app.app_context():
            q = db.session.get(CBTQuestion, qid)
            assert q.question_text == r'Find \(\sqrt{16}\)' and q.option_a == r'\(\frac{8}{2}\)'
    finally:
        with app.app_context():
            db.session.delete(db.session.get(CBTExam, eid)); db.session.commit()


def test_text_mode_latex_and_marks(app, auth_client):
    r"""\textbf{…} pasted into a question becomes bold, not code, everywhere."""
    from utils.latex_wrap import normalize, cbt_html
    raw = r'\textbf{Express } 0.004726 \textbf{ in standard form, correct to 2 significant figures.}'
    assert normalize(raw) == '[b]Express[/b] 0.004726 [b]in standard form, correct to 2 significant figures.[/b]'
    assert str(cbt_html(raw)) == '<b>Express</b> 0.004726 <b>in standard form, correct to 2 significant figures.</b>'
    assert str(cbt_html(r'Find $x_2$ if \frac{1}{2}')) == r'Find \(x_2\) if \(\frac{1}{2}\)'   # maths untouched
    assert '<script>' not in str(cbt_html('<script>x</script>'))
    with app.app_context():
        e = CBTExam(title='Txt ' + uuid.uuid4().hex[:6]); db.session.add(e); db.session.commit(); eid = e.id
    try:
        auth_client.post('/cbt/exams/%d/questions/add' % eid, data={
            '_csrf_token': auth_csrf(auth_client), 'question_text': raw, 'option_a': r'\(4.7 \times 10^{-3}\)',
            'option_b': r'4.7 \times 10^{3}', 'option_c': '0.0047', 'option_d': '47', 'correct_option': 'A', 'marks': '1'})
        with app.app_context():
            q = CBTQuestion.query.filter_by(exam_id=eid).one()
            assert q.question_text.startswith('[b]Express[/b] 0.004726') and q.option_b == r'\(4.7 \times 10^{3}\)'
        page = auth_client.get('/cbt/exams/%d' % eid).get_data(as_text=True)
        assert '<b>Express</b> 0.004726' in page and r'\textbf{Express' not in page
        import fitz
        text = ''.join(p.get_text() for p in fitz.open(stream=auth_client.get('/cbt/exams/%d/paper' % eid).data, filetype='pdf'))
        assert 'Express 0.004726' in text.replace('\n', ' ') and 'textbf' not in text and '[b]' not in text
    finally:
        with app.app_context():
            db.session.delete(db.session.get(CBTExam, eid)); db.session.commit()


PASTED = r"""\textbf{Question:} \\
Express $0.004726$ in standard form, correct to $2$ significant figures.

\textbf{Options:} \\
A. $4.7 \times 10^{-4}$ \\
B. $4.7 \times 10^{-3}$ \\
C. $4.7 \times 10^3$ \\
D. $4.73 \times 10^{-3}$

Answer: B"""


def test_split_pasted_question_formats():
    from utils.cbt_paste import split_pasted
    sp = split_pasted(PASTED)
    assert sp['question'] == 'Express $0.004726$ in standard form, correct to $2$ significant figures.'
    assert sp['options'] == {'A': r'$4.7 \times 10^{-4}$', 'B': r'$4.7 \times 10^{-3}$',
                             'C': r'$4.7 \times 10^3$', 'D': r'$4.73 \times 10^{-3}$'}
    assert sp['answer'] == 'B'
    inline = split_pasted('Which is prime? A. 4 B. 6 C. 7 D. 9\nCorrect answer: (C)')
    assert inline['question'] == 'Which is prime?' and inline['options']['C'] == '7' and inline['answer'] == 'C'
    md = split_pasted('**Question 3:** What is 2+2?\n(A) 3\n(B) 4\n(C) 5\n(D) 6\n**Answer:** B')
    assert md['question'] == 'What is 2+2?' and md['options']['B'] == '4' and md['answer'] == 'B'
    assert split_pasted("A question about A. Smith's farm") is None
    assert split_pasted('Express 0.004726 in standard form') is None


def test_pasted_block_is_split_on_save(app, auth_client):
    """A whole block that reaches the server in the question box (e.g. pasted in
    LaTeX view) is still placed into the question, the options and the answer."""
    with app.app_context():
        e = CBTExam(title='Paste ' + uuid.uuid4().hex[:6]); db.session.add(e); db.session.commit(); eid = e.id
    try:
        r = auth_client.post('/cbt/exams/%d/questions/add' % eid, data={
            '_csrf_token': auth_csrf(auth_client), 'question_text': PASTED, 'marks': '1'})
        assert r.status_code == 302
        with app.app_context():
            q = CBTQuestion.query.filter_by(exam_id=eid).one()
            # $…$ is stored as \( … \) (same maths; Mock pages only read \( … \))
            assert q.question_text.startswith('Express \\(0.004726\\)') and 'Options' not in q.question_text
            assert q.option_b == r'\(4.7 \times 10^{-3}\)' and q.option_d == r'\(4.73 \times 10^{-3}\)'
            assert q.correct_option == 'B'
    finally:
        with app.app_context():
            db.session.delete(db.session.get(CBTExam, eid)); db.session.commit()


def test_split_after_editor_converted_labels():
    """The editor turns \\textbf{Question:} into [b]Question:[/b] and $…$ into \\( … \\);
    a block in that form still splits (Split button / on save)."""
    from utils.cbt_paste import split_pasted
    t = ("[b]Question:[/b] \\\\\nExpress \\(0.004726\\) in standard form, correct to \\(2\\) significant figures.\n\n"
         "[b]Options:[/b] \\\\\nA. \\(4.7\\times10^{-4}\\) \\\\\nB. \\(4.7\\times10^{-3}\\) \\\\\n"
         "C. \\(4.7\\times10^3\\) \\\\\nD. \\(4.73\\times10^{-3}\\)\n[b]Answer:[/b] B")
    sp = split_pasted(t)
    assert sp['question'] == r'Express \(0.004726\) in standard form, correct to \(2\) significant figures.'
    assert sp['options']['D'] == r'\(4.73\times10^{-3}\)' and sp['answer'] == 'B'
