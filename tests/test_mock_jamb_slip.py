"""Mock JAMB printable results: one student or the whole exam as an A4 PDF with
the score breakdown, five topics to work on per subject, progress and logos."""
import io
import random
import uuid
from datetime import date, datetime, timedelta

import pytest

from models import (db, Subject, Branch, AcademicSession, Student, MockJAMBExam, MockJAMBQuestion,
                    MockJAMBAttempt, MockJAMBAnswer, MockJAMBResult, StudyAnswer)
from tests.conftest import auth_csrf

SUBJECTS = {
    'English Language': ['Comprehension', 'Lexis and Structure', 'Oral Forms', 'Antonyms', 'Synonyms',
                         'Sentence Interpretation', 'Novel', 'Cloze Test'],
    'Mathematics': ['Indices and Logarithms', 'Quadratic Equations', 'Probability', 'Statistics',
                    'Mensuration', 'Differentiation', 'Sequences and Series', 'Matrices'],
    'Physics': ['Motion', 'Waves', 'Electricity', 'Heat Energy', 'Optics', 'Magnetism',
                'Modern Physics', 'Work, Energy and Power'],
    'Chemistry': ['Mole Concept', 'Organic Chemistry', 'Electrolysis', 'Chemical Equilibrium',
                  'Acids, Bases and Salts', 'Periodic Table', 'Gas Laws', 'Rates of Reaction'],
}


def build_demo(seed=7, n=6, manual=1, numbers=(1, 2), unique_names=False):
    """A mock with four subjects, 8 topics × 3 questions each, ``n`` students who
    sat it online (varied ability) and ``manual`` students whose scores were
    typed in (with some study-area practice), plus an earlier mock for the trend."""
    rng = random.Random(seed)
    tag = uuid.uuid4().hex[:5]
    bid = Branch.get_default().id
    sess = AcademicSession(name='2026/2027-' + tag)
    db.session.add(sess); db.session.flush()
    prev = MockJAMBExam(name='Mock A ' + tag, exam_number=numbers[0], session_id=sess.id, exam_date=date(2026, 9, 20),
                        branch_id=bid)
    ex = MockJAMBExam(name='Mock B ' + tag, exam_number=numbers[1], session_id=sess.id, exam_date=date(2026, 11, 14),
                      branch_id=bid, is_published=True, duration_minutes=120, source_mode='manual')
    db.session.add_all([prev, ex]); db.session.flush()
    subj, qs = {}, {}
    for name, topics in SUBJECTS.items():
        s = Subject.query.filter_by(name=name).first()
        if not s:
            s = Subject(name=name, is_active=True)
            db.session.add(s); db.session.flush()
        subj[name] = s
        qs[name] = []
        for t in topics:
            for k in range(3):
                q = MockJAMBQuestion(mock_exam_id=ex.id, subject_id=s.id, question_text='%s q%d' % (t, k),
                                     option_a='a', option_b='b', option_c='c', option_d='d', correct_option='A',
                                     marks=1, topic=t, subtopic='%s part %d' % (t, k % 2 + 1))
                db.session.add(q)
                qs[name].append(q)
    db.session.flush()
    first = ['Chiamaka', 'Tunde', 'Ifeoma', 'Musa', 'Adaeze', 'Bolaji', 'Kelechi', 'Zainab']
    last = ['Okafor', 'Adeyemi', 'Eze', 'Bello', 'Nwosu', 'Ogunleye', 'Obi', 'Yusuf']
    students = []
    for i in range(n + manual):
        st = Student(student_id='MJS%s%02d' % (tag, i), first_name=first[i % 8],
                     surname=last[i % 8] + (tag if unique_names else ''),
                     gender='Female' if i % 2 == 0 else 'Male', is_active=True, branch_id=bid,
                     jamb_subjects=', '.join(SUBJECTS), jamb_target=[260, 220, 240, 200, 280, 230, 210][i % 7])
        db.session.add(st); db.session.flush()
        students.append(st)
        ability = 0.82 - 0.09 * i
        online = i < n
        scores = {}
        if online:
            att = MockJAMBAttempt(mock_exam_id=ex.id, student_id=st.id, status='Submitted',
                                  started_at=datetime(2026, 11, 14, 9, 0),
                                  submitted_at=datetime(2026, 11, 14, 9, 0) + timedelta(minutes=70 + 7 * i),
                                  duration_minutes=120)
            db.session.add(att); db.session.flush()
            for name, qlist in qs.items():
                c = 0
                for j, q in enumerate(qlist):
                    topic_bias = 0.25 if (j // 3 + i) % 4 == 0 else -0.25 if (j // 3 + i) % 4 == 2 else 0
                    if rng.random() < 0.05:
                        continue                      # left blank
                    ok = rng.random() < max(0.05, min(0.97, ability + topic_bias))
                    c += ok
                    db.session.add(MockJAMBAnswer(attempt_id=att.id, question_id=q.id,
                                                  selected_option='A' if ok else 'C', is_correct=ok))
                scores[name] = round(100 * c / len(qlist))
        else:
            scores = {name: max(10, min(98, int(100 * ability) + rng.randint(-12, 12))) for name in SUBJECTS}
            # some study practice on bank questions
            for name in SUBJECTS:
                for t in SUBJECTS[name][:6]:
                    bq = MockJAMBQuestion(subject_id=subj[name].id, question_text='slipdemo bank %s' % t, option_a='a',
                                          option_b='b', correct_option='A', marks=1, topic=t, exam_body='JAMB',
                                          exam_year='2019')
                    db.session.add(bq); db.session.flush()
                    for k in range(3):
                        db.session.add(StudyAnswer(student_id=st.id, question_id=bq.id, subject_id=subj[name].id,
                                                   selected='A', is_correct=rng.random() < ability, mode='practice'))
        names = list(SUBJECTS)
        res = MockJAMBResult(student_id=st.id, mock_exam_id=ex.id, total_score=sum(scores.values()),
                             **{'subject%d' % (k + 1): names[k] for k in range(4)},
                             **{'subject%d_score' % (k + 1): scores[names[k]] for k in range(4)})
        pscores = {k: max(5, v - rng.randint(-6, 18)) for k, v in scores.items()}
        pres = MockJAMBResult(student_id=st.id, mock_exam_id=prev.id, total_score=sum(pscores.values()),
                              **{'subject%d' % (k + 1): names[k] for k in range(4)},
                              **{'subject%d_score' % (k + 1): pscores[names[k]] for k in range(4)})
        db.session.add_all([res, pres])
    db.session.commit()
    return ex.id, [s.id for s in students]


@pytest.fixture
def demo(app):
    with app.app_context():
        # exam numbers and surnames other tests don't use (the student-import
        # tests look for duplicates by name)
        out = build_demo(numbers=(31, 32), unique_names=True)
    yield out
    with app.app_context():      # keep the shared question bank clean for other tests
        ids = [i for (i,) in db.session.query(MockJAMBQuestion.id)
               .filter(MockJAMBQuestion.question_text.like('slipdemo bank %')).all()]
        if ids:
            StudyAnswer.query.filter(StudyAnswer.question_id.in_(ids)).delete(synchronize_session=False)
            MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).delete(synchronize_session=False)
            db.session.commit()


def _text(pdf_bytes):
    import fitz
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    return doc, '\n'.join(p.get_text() for p in doc)


def test_slip_data_topics_and_ranks(app, demo):
    from utils.mock_jamb_slip import build_slips, TOPICS_PER_SUBJECT
    eid, sids = demo
    with app.app_context():
        ex = db.session.get(MockJAMBExam, eid)
        slips = build_slips(ex, order='rank')
        assert len(slips) == len(sids)
        assert [s['rank'] for s in slips] == sorted(s['rank'] for s in slips)
        top = slips[0]
        assert top['rank'] == 1 and top['of'] == len(sids) and top['online']
        assert top['subjects'][0]['name'] == 'English Language' and top['subjects'][0]['core']
        for sub in top['subjects']:
            assert sub['source'] == 'mock'
            assert 1 <= len(sub['focus']) <= TOPICS_PER_SUBJECT
            rated = [t for t in sub['focus'] if t['total'] is not None]
            assert rated and [t['rate'] for t in rated] == sorted(t['rate'] for t in rated)   # weakest first
            assert all(t['total'] == 3 for t in rated)          # every served question counted
            assert sub['focus'][:len(rated)] == rated           # "often asked" top-ups come last
            assert sub['questions'] == 24 and sub['correct'] is not None
        assert top['prev'] and len(top['history']) == 2
        manual = [s for s in slips if not s['online']][0]
        assert all(sub['source'] in ('practice', 'bank') for sub in manual['subjects'])
        assert any(sub['source'] == 'practice' for sub in manual['subjects'])
        lead, steps = top['note']
        assert lead and 1 <= len(steps) <= 3


def test_single_and_all_results_pdf(app, demo, auth_client):
    eid, sids = demo
    r = auth_client.get('/mock-jamb/exam/%d/student/%d/result' % (eid, sids[0]))
    assert r.status_code == 200 and 'JAMB logo' in r.get_data(as_text=True)
    r = auth_client.get('/mock-jamb/exam/%d/student/%d/result.pdf' % (eid, sids[0]))
    assert r.status_code == 200 and r.mimetype == 'application/pdf'
    doc, text = _text(r.data)
    assert len(doc) == 1
    for s in ('STATEMENT OF RESULT', 'SCORE BREAKDOWN', 'TOPICS TO WORK ON', 'OKAFOR',
              'English Language', 'Mathematics', 'not an official JAMB result', 'PROGRESS ACROSS MOCKS'):
        assert s in text, s
    r = auth_client.get('/mock-jamb/exam/%d/results/print' % eid)
    page = r.get_data(as_text=True)
    assert r.status_code == 200 and 'Order of pages' in page
    assert 'Contents page (names link to their page)' in page
    # contents page first (on by default), each name links to that student's page
    r = auth_client.get('/mock-jamb/exam/%d/results.pdf?order=rank' % eid)
    doc, text = _text(r.data)
    assert len(doc) == len(sids) + 1 and 'CONTENTS' in doc[0].get_text()
    from tests.pdf_links import link_targets
    assert link_targets(doc, doc[0]) == list(range(1, len(sids) + 1))     # row n -> page n+1, in order
    top = doc[1].get_text()
    assert 'OKAFOR' in top and 'Back to contents' in top and 'Page 2 of %d' % (len(sids) + 1) in top
    assert link_targets(doc, doc[1]) == [0]                                # "Back to contents"
    # options: no contents page, no topics, black & white, no signatures
    r = auth_client.get('/mock-jamb/exam/%d/results.pdf?order=rank&toc=0&topics=0&bw=1&signers=none' % eid)
    doc, text = _text(r.data)
    assert len(doc) == len(sids) and 'TOPICS TO WORK ON' not in text and 'Back to contents' not in text
    assert 'Page 1 of %d' % len(sids) in text
    # a student with no result in this exam
    other = auth_client.get('/mock-jamb/exam/%d/student/999999/result.pdf' % eid)
    assert other.status_code == 404
    # exam page links to the printouts
    j = auth_client.get('/mock-jamb/exam/%d' % eid, headers={'Accept': 'application/json',
                                                            'X-Requested-With': 'fetch'})
    body = j.get_data(as_text=True)
    assert '/results/print' in body and '/student/%d/result' % sids[0] in body


def test_jamb_logo_upload_and_remove(app, demo, auth_client):
    from PIL import Image
    from utils.mock_jamb_slip import jamb_logo_path
    eid, sids = demo
    img = io.BytesIO()
    Image.new('RGB', (120, 120), (10, 120, 60)).save(img, 'PNG')
    img.seek(0)
    nxt = '/mock-jamb/exam/%d/results/print' % eid
    r = auth_client.post('/mock-jamb/jamb-logo', data={'_csrf_token': auth_csrf(auth_client), 'next': nxt,
                                                      'logo': (img, 'jamb.png')},
                         content_type='multipart/form-data')
    assert r.status_code in (302, 303) and r.headers['Location'].endswith(nxt)
    with app.test_request_context():
        assert jamb_logo_path()
    page = auth_client.get(nxt).get_data(as_text=True)
    assert 'jamb_logo.png' in page
    pdf = auth_client.get('/mock-jamb/exam/%d/student/%d/result.pdf' % (eid, sids[0]))
    assert pdf.status_code == 200
    bad = auth_client.post('/mock-jamb/jamb-logo', data={'_csrf_token': auth_csrf(auth_client),
                                                        'next': 'https://evil.example/', 'logo': (io.BytesIO(b'xx'), 'a.png')},
                           content_type='multipart/form-data')
    assert bad.status_code in (302, 303) and 'evil' not in bad.headers['Location']
    auth_client.post('/mock-jamb/jamb-logo/remove', data={'_csrf_token': auth_csrf(auth_client)})
    with app.test_request_context():
        assert jamb_logo_path() is None


def test_watermark_uses_school_logo_and_toc_paging(app, demo):
    """A faint school-logo watermark on every page (not in black & white), and
    the contents runs onto more pages for a big class."""
    import os
    from PIL import Image
    from utils.mock_jamb_slip import build_slips, render, toc_pages, TOC_FIRST, TOC_NEXT
    assert toc_pages(1) == 1 and toc_pages(TOC_FIRST) == 1 and toc_pages(TOC_FIRST + 1) == 2
    assert toc_pages(TOC_FIRST + TOC_NEXT + 1) == 3
    eid, sids = demo
    with app.test_request_context():
        from utils.school import logo_rel, school_profile
        lp = os.path.join(app.root_path, 'static', logo_rel())
        made = not os.path.exists(lp)
        if made:
            os.makedirs(os.path.dirname(lp), exist_ok=True)
            Image.new('RGBA', (80, 80), (12, 74, 140, 255)).save(lp)
        try:
            import fitz
            ex = db.session.get(MockJAMBExam, eid)
            slips = build_slips(ex)
            def images(**kw):
                doc = fitz.open(stream=render(slips, ex, school_profile(), **kw).getvalue(), filetype='pdf')
                return [len(p.get_images()) for p in doc]
            with_wm = images(opts={})
            no_wm = images(opts={'watermark': False})
            bw = images(opts={}, bw=True)
            assert all(a == b + 1 for a, b in zip(with_wm, no_wm))     # one extra image per page
            assert bw == no_wm
        finally:
            if made:
                os.remove(lp)


def test_score_bar_and_band_label_are_optional(app, demo, auth_client):
    eid, sids = demo
    page = auth_client.get('/mock-jamb/exam/%d/results/print' % eid).get_data(as_text=True)
    assert 'Score bar in the breakdown' in page and 'Band label under the total' in page
    url = '/mock-jamb/exam/%d/student/%d/result.pdf' % (eid, sids[0])
    _d, on = _text(auth_client.get(url).data)
    _d, off = _text(auth_client.get(url + '?score_bar=0').data)
    assert 'bar = score out of 100' in on and 'bar = score out of 100' not in off
    assert 'SCORE BREAKDOWN' in off and 'CLASS AVG' in off
    doc, _t = _text(auth_client.get('/mock-jamb/exam/%d/results.pdf' % eid).data)
    assert 'BAND' in doc[0].get_text()
    doc, _t = _text(auth_client.get('/mock-jamb/exam/%d/results.pdf?band_pill=0' % eid).data)
    assert 'BAND' not in doc[0].get_text()
