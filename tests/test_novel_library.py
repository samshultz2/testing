"""The novel library: practice questions uploaded in bulk for a novel, the
novel's PDF and chapters for students, and the per-novel choice of which
questions students get (real JAMB / the school's practice / both) — in the
study area and in Mock JAMB papers."""
import io
import os
import re
import uuid

import pytest

from tests.conftest import auth_csrf
from tests.test_mock_jamb_sitting_save import _portal_login

BLOCKS = """1. Why did Tola leave Ibadan?
A. To find work
B. To attend school
C. To visit her uncle
D. To escape a flood
Answer: B
Explanation: In chapter 2 she says
she got a scholarship.

2) Who owns the bakery?
(a) Mr Ade  (b) Mrs Ade
(c) Chief Bayo  (d) Tola
Ans: c
Chapter: 3

3. A question with no answer line
A. one
B. two
C. three
D. four
"""


def test_parse_blocks_and_lines():
    from utils import novels
    rows, errors = novels.parse_text(BLOCKS)
    assert [r['correct_option'] for r in rows] == ['B', 'C']
    assert rows[0]['explanation'] == 'In chapter 2 she says\nshe got a scholarship.'
    assert rows[1]['option_b'] == 'Mrs Ade' and rows[1]['option_d'] == 'Tola' and rows[1]['chapter'] == 3
    assert len(errors) == 1 and 'answer' in errors[0]
    rows, errors = novels.parse_text('Who is Tola? | a girl | a boy | a dog | a cat | A | She is the narrator\n'
                                     'bad line | x | y\n')
    assert rows[0]['option_a'] == 'a girl' and rows[0]['explanation'] == 'She is the narrator'
    assert len(errors) == 1


def test_parse_sheet_csv():
    from utils import novels
    data = ('Question,A,B,C,D,Answer,Explanation,Chapter\n'
            'Who is Tola?,a girl,a boy,a dog,a cat,a girl,the narrator,two\n'
            'Broken,x,,z,w,B,,\n').encode()
    rows, errors = novels.parse_sheet(data, 'qs.csv')
    assert rows[0]['correct_option'] == 'A' and rows[0]['chapter'] == 2
    assert len(errors) == 1
    assert novels.parse_sheet(b'foo,bar\n1,2\n', 'x.csv')[0] == []


def test_chapter_text_is_safe_and_reflowed():
    from utils import novels
    body = ('It was a cold\nmorning in Ibadan. Tola woke ear-\nly.\n\n***\n\n'
            'She said **no** to <script>alert(1)</script> _again_.')
    html = str(novels.chapter_html(body))
    assert '<p>It was a cold morning in Ibadan. Tola woke early.</p>' in html
    assert '<hr class="nr-break">' in html
    assert '<strong>no</strong>' in html and '<em>again</em>' in html
    assert '<script>' not in html and '&lt;script&gt;' in html
    assert novels.paragraphs('Line one.\nLine two.') == ['Line one.', 'Line two.']
    parts = novels.split_chapters('Title page\n\nCHAPTER ONE\nThe Arrival\nShe came.\n\nChapter 2: Rain\nIt rained.\n'
                                  'Chapter III\nThe end.')
    assert [(n, t) for n, t, _b in parts] == [(1, 'The Arrival'), (2, 'Rain'), (3, '')]
    assert parts[0][2] == 'She came.'


@pytest.fixture
def novel(app):
    """A school-added novel set as the one students study, with the English
    subject, one real JAMB question on it and a student."""
    from models import db, SchoolSettings, Subject, Student, MockJAMBQuestion, JambNovel
    from utils import myschool as ms, study, novels
    tag = uuid.uuid4().hex[:5]
    title = 'Rivers of Glass %s' % tag
    full = '%s — Ada Obi' % title
    with app.app_context():
        eng = novels.english_subject()
        made_eng = eng is None
        if made_eng:
            eng = Subject(name='English Language', is_active=True)
            db.session.add(eng); db.session.flush()
        old_custom = list(SchoolSettings.get(ms.CUSTOM_NOVELS_KEY, []) or [])
        old_pick = SchoolSettings.get(study.SETTING_NOVEL, '')
        SchoolSettings.set(ms.CUSTOM_NOVELS_KEY, old_custom + [{'title': title, 'author': 'Ada Obi', 'first': None,
                                                                'last': None, 'characters': ''}], 'json')
        SchoolSettings.set(study.SETTING_NOVEL, full, 'string')
        real = MockJAMBQuestion(subject_id=eng.id, section='novel', topic=full, question_text='Real JAMB q %s?' % tag,
                                option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A',
                                marks=1, exam_body='JAMB', exam_year='2027', source='myschool')
        db.session.add(real)
        st = Student(first_name='Nov', surname='Reader', student_id='NV' + tag, gender='Female', is_active=True,
                     jamb_subjects='English Language')
        st.set_portal_password('pass123'); db.session.add(st)
        db.session.commit()
        info = dict(title=title, full=full, key=novels.key_for(full), eng=eng.id, real=real.id,
                    student=st.student_id)
    yield info
    with app.app_context():
        from models import StudyAnswer
        row = JambNovel.query.filter_by(key=info['key']).first()
        if row is not None:
            novels.remove_pdf(row)
            db.session.delete(row)
        qids = [q.id for q in MockJAMBQuestion.query.filter_by(subject_id=info['eng'], section='novel').all()
                if q.topic == full]
        StudyAnswer.query.filter(StudyAnswer.question_id.in_(qids or [-1])).delete(synchronize_session=False)
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(qids or [-1])).delete(synchronize_session=False)
        Student.query.filter_by(student_id=info['student']).delete()
        SchoolSettings.set(ms.CUSTOM_NOVELS_KEY, old_custom, 'json')
        SchoolSettings.set(study.SETTING_NOVEL, old_pick or '', 'string')
        if made_eng:
            db.session.delete(db.session.get(Subject, info['eng']))
        db.session.commit()


def _ids(app, novel):
    from utils import study
    with app.app_context():
        return set(study.novel_ids(novel['eng'], novel['full']))


def test_bulk_upload_check_then_add(app, auth_client, novel):
    from models import MockJAMBQuestion
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    page = auth_client.get(url).get_data(as_text=True)
    assert novel['title'] in page and 'Practice questions' in page
    assert novel['title'] in auth_client.get('/mock-jamb/novels').get_data(as_text=True)
    # "Check first" reads them but saves nothing
    r = auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'check'})
    html = r.get_data(as_text=True)
    assert '2 questions read' in html and 'could not be read' in html and 'Why did Tola leave Ibadan' in html
    with app.app_context():
        assert MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice').count() == 0
    r = auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save', 'chapter': 1})
    assert r.status_code == 302
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice').order_by(MockJAMBQuestion.id).all()
        assert len(qs) == 2 and qs[0].section == 'novel' and qs[0].mock_exam_id is None
        assert qs[0].subtopic == 'Chapter 1' and qs[1].subtopic == 'Chapter 3'      # a question's own chapter wins
        assert qs[0].explanation.startswith('In chapter 2') and qs[0].explanation_source == 'staff'
    # again: duplicates skipped; a spreadsheet works too
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save'})
    sheet = b'Question,A,B,C,D,Answer\nWhere is the bakery?,Lagos,Ibadan,Jos,Kano,B\n'
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'action': 'save',
                                               'file': (io.BytesIO(sheet), 'q.csv')},
                     content_type='multipart/form-data')
    with app.app_context():
        assert MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice').count() == 3
    assert len(_ids(app, novel)) == 4                     # 1 real + 3 practice


def test_question_source_decides_what_students_get(app, auth_client, novel):
    from models import db, MockJAMBQuestion
    from utils import novels, study
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save'})
    with app.app_context():
        practice = {q.id for q in MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice')}
    real = {novel['real']}
    assert _ids(app, novel) == practice | real
    for mode, want in (('jamb', real), ('school', practice), ('both', practice | real)):
        r = auth_client.post(url + '/source', data={'_csrf_token': tok, 'question_source': mode})
        assert r.status_code == 302
        assert _ids(app, novel) == want, mode
        with app.app_context():
            # the same rule in the study area's general bank and in Mock JAMB draws
            usable = {q.id for q in study.usable(novel['eng']).filter(MockJAMBQuestion.section == 'novel')
                      if q.topic == novel['full']}
            assert usable == want, mode
            for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(practice | real)):
                assert novels.allowed(q, novel['full']) == (q.id in want), mode
            # questions on other novels and other sections are never affected
            other = MockJAMBQuestion(subject_id=novel['eng'], section='lexis', question_text='Synonym?',
                                     option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A',
                                     source='practice')
            assert novels.allowed(other, novel['full'])
    assert auth_client.post(url + '/source', data={'_csrf_token': tok, 'question_source': 'nope'}).status_code == 400


def test_mock_draw_follows_the_setting(app, novel):
    """A Mock JAMB English paper naming the novel serves real / practice /
    both kinds of novel questions as the novel's setting says."""
    from datetime import date
    from models import db, MockJAMBQuestion, MockJAMBExam, MockJAMBAttempt, AcademicSession, Branch
    from utils import novels
    from utils.mock_jamb_sitting import subject_items
    with app.app_context():
        real = {novel['real']}
        for i in range(3):
            db.session.add(MockJAMBQuestion(subject_id=novel['eng'], section='novel', topic=novel['full'],
                                            question_text='Real %d %s?' % (i, novel['key']), option_a='a',
                                            option_b='b', option_c='c', option_d='d', correct_option='A', marks=1,
                                            exam_body='JAMB', source='myschool'))
        for i in range(4):
            db.session.add(MockJAMBQuestion(subject_id=novel['eng'], section='novel', topic=novel['full'],
                                            question_text='Practice %d %s?' % (i, novel['key']), option_a='a',
                                            option_b='b', option_c='c', option_d='d', correct_option='A', marks=1,
                                            exam_body='JAMB', source='practice'))
        db.session.flush()
        mine = MockJAMBQuestion.query.filter_by(topic=novel['full']).all()
        practice = {q.id for q in mine if q.source == 'practice'}
        real = {q.id for q in mine} - practice
        s = AcademicSession(name='NVL-' + novel['key'][-5:]); db.session.add(s); db.session.flush()
        ex = MockJAMBExam(name='Novel src mock', exam_number=1, session_id=s.id, exam_date=date(2027, 3, 1),
                          branch_id=Branch.get_default().id, is_published=True, novel_title=novel['full'])
        db.session.add(ex); db.session.flush()
        row = novels.get(novel['full'], create=True)
        try:
            for k, (mode, want) in enumerate((('jamb', real), ('school', practice), ('both', real | practice))):
                row.question_source = mode
                db.session.flush()
                novels.forget_cache()
                att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=900001 + k)
                db.session.add(att); db.session.flush()
                _items, served = subject_items(ex, novel['eng'], att)
                got = {q.id for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(served))
                       if q.section == 'novel'}
                assert got and got <= want, mode
                if mode != 'both':
                    assert got == want, mode
                else:
                    assert got & practice and got & real
        finally:
            db.session.rollback()
            novels.forget_cache()


def test_pdf_is_private_and_students_download_it(app, auth_client, novel):
    from models import JambNovel
    from utils import novels
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    r = auth_client.post(url + '/pdf', data={'_csrf_token': tok, 'pdf': (io.BytesIO(b'hello'), 'book.pdf')},
                         content_type='multipart/form-data', follow_redirects=True)
    assert 'not a PDF' in r.get_data(as_text=True)
    pdf = b'%PDF-1.4\n%fake book\n' + b'x' * 2000
    r = auth_client.post(url + '/pdf', data={'_csrf_token': tok, 'pdf': (io.BytesIO(pdf), 'Rivers.pdf')},
                         content_type='multipart/form-data')
    assert r.status_code == 302
    with app.app_context():
        row = JambNovel.query.filter_by(key=novel['key']).one()
        path = novels.pdf_path(row)
        assert path and os.path.exists(path) and '/static/' not in path.replace(os.sep, '/')
    assert auth_client.get(url + '/pdf').data == pdf                     # staff preview
    anon = app.test_client()
    r = anon.get('/exam/mock-jamb/study/novel/pdf')
    assert r.status_code in (301, 302) and '/exam/login' in r.headers['Location']
    c = app.test_client()
    _portal_login(c, novel['student'])
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'Download PDF' in home
    r = c.get('/exam/mock-jamb/study/novel/pdf')
    assert r.status_code == 200 and r.data == pdf and 'attachment' in r.headers['Content-Disposition']
    assert 'no-store' in r.headers['Cache-Control']
    auth_client.post(url + '/pdf/remove', data={'_csrf_token': tok})
    assert c.get('/exam/mock-jamb/study/novel/pdf').status_code == 404
    with app.app_context():
        assert not os.path.exists(path)


def test_chapters_added_and_read_online(app, auth_client, novel):
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    assert 'Chapter text' in auth_client.get(url + '/chapter/new').get_data(as_text=True)
    r = auth_client.post(url + '/chapter/new', data={'_csrf_token': tok, 'number': 1, 'title': 'The Arrival',
                                                      'body': 'Tola came\nhome late.\n\nShe slept.', 'published': '1'})
    assert r.status_code == 302
    auth_client.post(url + '/chapters/split', data={'_csrf_token': tok,
                                                    'book': 'CHAPTER TWO\nRain\nIt rained.\nChapter 3\nThe end.'})
    auth_client.post(url + '/chapter/new', data={'_csrf_token': tok, 'number': 4, 'body': 'Secret draft.'})
    page = auth_client.get(url).get_data(as_text=True)
    assert 'The Arrival' in page and 'Rain' in page and 'hidden from students' in page
    c = app.test_client()
    _portal_login(c, novel['student'])
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'Read the novel' in home and 'The Arrival' in home and 'Secret' not in home
    one = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert '<p>Tola came home late.</p>' in one and '/study/novel/read/2' in one
    assert 'Chapter 1 of 3' in one
    assert c.get('/exam/mock-jamb/study/novel/read/4').status_code == 404       # unpublished
    assert c.get('/exam/mock-jamb/study/novel/read/9').status_code == 404
    # the study home links to the novel even with no questions practised yet
    assert '/exam/mock-jamb/study/novel' in c.get('/exam/mock-jamb/study').get_data(as_text=True)


def test_practice_questions_in_student_novel_set(app, auth_client, novel):
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save'})
    auth_client.post(url + '/source', data={'_csrf_token': tok, 'question_source': 'school'})
    c = app.test_client()
    _portal_login(c, novel['student'])
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert re.search(r'<b>2</b><span>questions</span>', home)
    s = c.get('/exam/mock-jamb/study/novel?n=5').get_data(as_text=True)
    assert 'Why did Tola leave Ibadan' in s or 'Who owns the bakery' in s
    assert 'Real JAMB q' not in s


def test_delete_practice_questions(app, auth_client, novel):
    from models import db, MockJAMBQuestion
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save'})
    with app.app_context():
        ids = [q.id for q in MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice')]
    auth_client.post(url + '/questions/delete', data={'_csrf_token': tok, 'ids': [ids[0], novel['real']]})
    with app.app_context():
        assert MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice').count() == 1
        assert db.session.get(MockJAMBQuestion, novel['real']) is not None          # real JAMB questions untouched
    auth_client.post(url + '/questions/delete', data={'_csrf_token': tok, 'all': '1'})
    with app.app_context():
        assert MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice').count() == 0


def test_unknown_novel_404(auth_client):
    assert auth_client.get('/mock-jamb/novels/nosuchbookatall').status_code == 404


def test_chapter_summary_and_chapter_questions(app, auth_client, novel):
    """A chapter can have a summary students switch to, and students can
    answer only the questions on one chapter."""
    from models import MockJAMBQuestion
    from utils import study
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    for n in (1, 2):
        auth_client.post(url + '/chapter/new', data={'_csrf_token': tok, 'number': n, 'title': 'Part %d' % n,
                                                      'body': 'Full text of chapter %d.' % n, 'published': '1',
                                                      'summary': ('In short: Tola arrives.' if n == 1 else '')})
    # BLOCKS: q1 has no chapter, q2 says "Chapter: 3"; the form's chapter (2) fills in q1
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save', 'chapter': 2})
    with app.app_context():
        qs = {q.subtopic: q.id for q in MockJAMBQuestion.query.filter_by(topic=novel['full'], source='practice')}
    assert set(qs) == {'Chapter 2', 'Chapter 3'}
    # staff move a question to chapter 1
    auth_client.post(url + '/questions/chapter', data={'_csrf_token': tok, 'ids': [qs['Chapter 3']], 'chapter': 1})
    with app.app_context():
        assert __import__('models').db.session.get(MockJAMBQuestion, qs['Chapter 3']).subtopic == 'Chapter 1'
        assert study.novel_ids(novel['eng'], novel['full'], 1) == [qs['Chapter 3']]
        assert study.novel_ids(novel['eng'], novel['full'], 2) == [qs['Chapter 2']]
        assert study.novel_chapter_counts(novel['eng'], novel['full']) == {1: 1, 2: 1}
    page = auth_client.get(url).get_data(as_text=True)
    assert 'summary · 1 question' in page

    c = app.test_client()
    _portal_login(c, novel['student'])
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'ch=1' in home and 'Quiz' in home
    full = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert 'Full text of chapter 1.' in full and 'view=summary' in full and 'Check what I remember' in full and 'Chapter check' in full
    summ = c.get('/exam/mock-jamb/study/novel/read/1?view=summary').get_data(as_text=True)
    assert 'In short: Tola arrives.' in summ and 'Full text of chapter 1.' not in summ
    # chapter 2 has no summary: no switch, and ?view=summary falls back to the full text
    two = c.get('/exam/mock-jamb/study/novel/read/2?view=summary').get_data(as_text=True)
    assert 'Full text of chapter 2.' in two and 'view=summary' not in two
    s1 = c.get('/exam/mock-jamb/study/novel?ch=1&n=1').get_data(as_text=True)
    assert 'Who owns the bakery' in s1 and 'Why did Tola leave' not in s1 and 'Chapter 1' in s1
    s2 = c.get('/exam/mock-jamb/study/novel?ch=2&n=5').get_data(as_text=True)
    assert 'Why did Tola leave' in s2 and 'Who owns the bakery' not in s2
    r = c.get('/exam/mock-jamb/study/novel?ch=9&n=5')
    assert r.status_code == 302                                    # no questions on that chapter


def test_big_novel_pdf_upload_allowed_up_to_its_own_limit(app, auth_client, novel):
    """A whole book is often over the app-wide 16 MB cap; the novel PDF upload
    has its own (NOVEL_PDF_MAX_MB, 80 MB by default). Other uploads keep 16 MB."""
    url = '/mock-jamb/novels/%s' % novel['key']
    tok = auth_csrf(auth_client)
    assert 'Up to 80 MB' in auth_client.get(url).get_data(as_text=True)
    big = b'%PDF-1.4\n' + b'x' * (30 * 1024 * 1024)                    # 30 MB
    r = auth_client.post(url + '/pdf', data={'_csrf_token': tok, 'pdf': (io.BytesIO(big), 'Book.pdf')},
                         content_type='multipart/form-data')
    assert r.status_code in (302, 303)
    from models import JambNovel
    with app.app_context():
        row = JambNovel.query.filter_by(key=novel['key']).one()
        assert row.pdf_size == len(big)

    old = app.config['NOVEL_PDF_MAX_MB']
    app.config['NOVEL_PDF_MAX_MB'] = 1                                   # over the limit: a clear message
    try:
        r = auth_client.post(url + '/pdf', data={'_csrf_token': tok,
                             'pdf': (io.BytesIO(b'%PDF-1.4\n' + b'x' * (2 * 1024 * 1024)), 'Huge.pdf')},
                             content_type='multipart/form-data')
        assert r.status_code == 413 and 'under 1 MB' in r.get_data(as_text=True)
    finally:
        app.config['NOVEL_PDF_MAX_MB'] = old

    # Anywhere else, 30 MB is still refused at the app-wide cap.
    r = auth_client.post('/mock-jamb/novels/%s/source' % novel['key'],
                         data={'_csrf_token': tok, 'f': (io.BytesIO(big), 'x.bin')},
                         content_type='multipart/form-data')
    assert r.status_code == 413 and 'under 16 MB' in r.get_data(as_text=True)


def test_novel_options_are_shuffled_but_marked_on_their_real_letter(app, novel):
    """Each novel set lists a question's options in a new order; every option
    keeps its real letter, which is what is sent back and marked."""
    import json
    import random
    from models import MockJAMBQuestion
    from utils import study
    with app.app_context():
        q = MockJAMBQuestion.query.get(novel['real'])
        from models import Student
        st = Student.query.filter_by(student_id=novel['student']).one()
        orders = {tuple(o[0] for o in study.serialize([q], st, shuffle_options=True, rng=random.Random(s))[0]['options'])
                  for s in range(30)}
        plain = study.serialize([q], st)[0]
        fixed = study.serialize([q], st, shuffle_options=False)[0]
    assert [o[0] for o in fixed['options']] == ['A', 'B', 'C', 'D']
    assert len(orders) > 1                                       # the order changes from set to set
    assert all(sorted(o) == ['A', 'B', 'C', 'D'] for o in orders)
    assert sorted(o[0] for o in plain['options']) == ['A', 'B', 'C', 'D']   # all study pages shuffle now
    assert plain['correct'] == 'A'

    # The student's page: options shuffled, each still carrying its real letter and text.
    c = app.test_client()
    _portal_login(c, novel['student'])
    seen = set()
    for _ in range(12):
        html = c.get('/exam/mock-jamb/study/novel?n=5').get_data(as_text=True)
        items = json.loads(re.search(r'id="sxData">(.*?)</script>', html, re.S).group(1))
        it = next(x for x in items if x['id'] == novel['real'])
        assert it['correct'] == 'A' and sorted(o[0] for o in it['options']) == ['A', 'B', 'C', 'D']
        assert {o[0]: o[1] for o in it['options']} == {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'}
        seen.add(tuple(o[0] for o in it['options']))
    assert len(seen) > 1

    # Choosing the right option (sent as its real letter) is marked right.
    tok = re.search(r'csrf-token" content="([0-9a-f]+)"', html).group(1)
    r = c.post('/exam/mock-jamb/study/answer', json={'qid': novel['real'], 'selected': 'A', 'correct': 1},
               headers={'X-CSRFToken': tok, 'X-Requested-With': 'fetch'})
    assert r.get_json()['correct'] is True and r.get_json()['key'] == 'A'


def test_novel_questions_pdf_shuffled_with_answer_key(app, auth_client, novel):
    """Staff download the novel's questions (all, or one chapter) as a PDF
    with the answers on the last page; every download shuffles the questions
    and their options, and the key follows that copy's lettering."""
    import random
    import fitz
    from models import MockJAMBQuestion
    from utils import novel_paper
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    # BLOCKS: q1 (answer B, "To attend school") gets chapter 2 from the form; q2 says Chapter 3
    auth_client.post(url + '/questions', data={'_csrf_token': tok, 'raw': BLOCKS, 'action': 'save', 'chapter': 2})
    with app.app_context():
        mine = [q for q in MockJAMBQuestion.query.filter_by(subject_id=novel['eng'], section='novel').all()
                if q.topic == novel['full']]
        mine[0].question_text = '<p>Who <b>really</b> waited&nbsp;by the door?</p>'
        from models import db
        db.session.commit()
        qs = novel_paper.questions(novel['eng'], novel['full'])
        assert len(qs) == 3                                         # real JAMB q + 2 practice
        right = {q.id: dict((L.upper(), t) for L, t in q.options)[q.correct_option.upper()] for q in qs}
        orders, letters = set(), set()
        for seed in range(25):
            items = novel_paper.shuffled(qs, random.Random(seed))
            orders.add(tuple(it['id'] for it in items))
            for it in items:
                opts = dict(it['options'])
                assert [L for L, _t in it['options']] == list('ABCD')[:len(opts)]
                assert opts[it['answer']] == novel_paper.plain(right[it['id']])     # key matches this copy
                letters.add((it['id'], it['answer']))
        assert len(orders) > 1 and len(letters) > len(qs)           # order and lettering both change
        assert novel_paper.plain('<p>Who <b>really</b> waited&nbsp;by the door?</p>') == 'Who [b]really[/b] waited by the door?'
        assert [q.id for q in novel_paper.questions(novel['eng'], novel['full'], which='jamb')] == [novel['real']]
        assert len(novel_paper.questions(novel['eng'], novel['full'], which='school')) == 2
        assert len(novel_paper.questions(novel['eng'], novel['full'], chapter=3)) == 1

    page = auth_client.get(url).get_data(as_text=True)
    assert 'Download the questions (PDF)' in page and 'Chapter 3 (1)' in page and 'All questions (3)' in page

    r = auth_client.get(url + '/questions.pdf')
    assert r.status_code == 200 and r.data[:4] == b'%PDF'
    doc = fitz.open(stream=r.data, filetype='pdf')
    text = ''.join(p.get_text() for p in doc)
    last = doc[-1].get_text()
    assert 'ANSWER KEY' in last and 'Who owns the bakery?' in text and 'really' in text and '<b>' not in text

    r = auth_client.get(url + '/questions.pdf?ch=3')
    t = ''.join(p.get_text() for p in fitz.open(stream=r.data, filetype='pdf'))
    assert 'Chapter 3' in t and 'Who owns the bakery?' in t and 'Why did Tola leave Ibadan?' not in t

    r = auth_client.get(url + '/questions.pdf?ch=9')                 # nothing there: back with a message
    assert r.status_code in (302, 303)


def test_long_answer_key_stays_readable():
    """A long paper's key is at most 10 column pairs across (it ran to 22 and
    the numbers ran into each other); more questions continue underneath."""
    import fitz
    from utils import cbt_paper
    qs = [{'text': 'Q%d?' % i, 'image': None, 'options': [(L, L.lower()) for L in 'ABCD'], 'answer': 'ABCD'[i % 4],
           'marks': 1.0} for i in range(550)]
    spec = {'version': 'key', 'cols': 1, 'size': 'm', 'name_box': False, 'show_instructions': False, 'title': 'T',
            'subject': '', 'klass': '', 'duration': 0, 'date': '', 'total': 0, 'instructions': '',
            'uniform_marks': None, 'questions': qs, 'school': {}, 'primary': '#0d6a4e', 'root': None}
    doc = fitz.open(stream=cbt_paper.render_pdf(spec), filetype='pdf')
    words = [w for p in doc for w in p.get_text('words')]
    heads = [w for w in doc[0].get_text('words') if w[4] == 'No.']        # first page's top row
    first_row_y = min(w[1] for w in heads)
    assert sum(1 for w in heads if abs(w[1] - first_row_y) < 1) == cbt_paper.KEY_COLS
    nums = {w[4] for w in words}
    assert all(str(k) in nums for k in range(1, 551))       # every number is its own word, nothing run together


def test_download_novel_questions_from_myschool_link(app, auth_client, novel, monkeypatch):
    """Staff paste a novel's myschool.ng link; every question it lists is saved
    to the bank as a JAMB novel question on this book (with its answer and the
    year myschool files it under), and a second run adds nothing twice."""
    from models import MockJAMBQuestion, SchoolSettings
    from utils import myschool as ms
    from utils import myschool_harvest as mh
    from tests.test_myschool import _fixture

    listing = {1: ['9001', '9002'], 2: ['9003'], 3: []}
    asked = []

    def fake_fetch(url, sess, **k):
        asked.append(url)
        m = re.search(r'english-language/(\d+)\?novel=wounds-to-wings$', url)
        if m:
            year_link = '<a href="/classroom/english-language?exam_type=jamb&amp;exam_year=2027">JAMB 2027</a>'
            note = 'From the novel; Wounds to Wings' if m.group(1) != '9003' else None
            return year_link + _fixture('Question %s about Ade?' % m.group(1), correct='c', instruction=note)
        m = re.search(r'english-language\?novel=wounds-to-wings(?:&page=(\d+))?$', url)
        assert m, url
        ids = listing[int(m.group(1) or 1)]
        return ''.join('<a href="/classroom/english-language/%s?novel=wounds-to-wings">q</a>' % i for i in ids)

    monkeypatch.setattr(ms, 'fetch', fake_fetch)
    monkeypatch.setattr(ms.time, 'sleep', lambda s: None)
    with app.app_context():
        saved = SchoolSettings.get(mh._KEY, None)
    tok = auth_csrf(auth_client)
    url = '/mock-jamb/novels/%s' % novel['key']
    try:
        page = auth_client.get(url).get_data(as_text=True)
        assert 'Download questions from myschool.ng' in page and 'id="nmMs"' in page

        r = auth_client.post(url + '/myschool', data={'_csrf_token': tok, 'link': 'https://example.com/x'})
        assert r.status_code == 400 and 'myschool.ng link' in r.get_json()['error']

        def run(link):
            st = auth_client.post(url + '/myschool', data={'_csrf_token': tok, 'link': link}).get_json()
            assert st['status'] == 'running' and st['novel'] == novel['full'], st
            # a second start while this one runs is refused
            again = auth_client.post(url + '/myschool', data={'_csrf_token': tok, 'link': link})
            assert again.status_code == 409
            for _ in range(10):
                st = auth_client.post('/mock-jamb/bank/scrape/step', data={'_csrf_token': tok}).get_json()
                if st['status'] != 'running':
                    break
            return st

        st = run('https://myschool.ng/classroom/english-language?novel=wounds-to-wings')
        assert st['status'] == 'done' and st['added'] == 3, st
        with app.app_context():
            rows = [q for q in MockJAMBQuestion.query.filter_by(subject_id=novel['eng'], source='myschool').all()
                    if q.source_ref in ('9001', '9002', '9003')]
            assert len(rows) == 3
            for q in rows:
                assert q.section == 'novel' and q.topic == novel['full']      # even 9003, whose note was missing
                assert q.correct_option == 'C' and q.exam_year == '2027' and q.exam_body == 'JAMB'
        assert any('/english-language/9001?novel=wounds-to-wings' in u for u in asked)

        # run again (a question link works too): nothing added twice
        st = run('https://myschool.ng/classroom/english-language/9001?novel=wounds-to-wings')
        assert st['added'] == 0 and st['duplicates'] == 3
        page = auth_client.get(url).get_data(as_text=True)
        assert re.search(r'<b>\s*4\s*</b><span>JAMB qs', page)          # fixture's real q + 3 downloaded
    finally:
        with app.app_context():
            from models import db
            SchoolSettings.set(mh._KEY, saved, 'json')
            db.session.commit()
