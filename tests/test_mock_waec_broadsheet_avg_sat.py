"""The broadsheet's per-subject average score %, average grade and credit
rate are worked out over the students who sat the paper — absent students
are left out of the division — on the page, the Excel export and the PDF."""
import io
import uuid

from openpyxl import load_workbook

from models import db
from models.mock_waec import MockWAECResult, MockWAECAnalytics
from tests.test_mock_waec_broadsheet_extras import _admin, _session, _exam, _student


def _setup(app):
    ex = _exam(app, _session(app), n=300 + int(uuid.uuid4().int % 600))
    sids = [_student(app, 'AV' + uuid.uuid4().hex[:5].upper(), f'S{i}', 'Avg') for i in range(4)]
    with app.app_context():
        # Two sat Maths (80 and 60 -> average 70, B2); one absent with a blank
        # score; one absent left holding an old 0 (as some earlier entries were).
        db.session.add_all([
            MockWAECResult(student_id=sids[0], mock_exam_id=ex, subject='Mathematics', score=80, grade='A1'),
            MockWAECResult(student_id=sids[1], mock_exam_id=ex, subject='Mathematics', score=60, grade='C4'),
            MockWAECResult(student_id=sids[2], mock_exam_id=ex, subject='Mathematics', is_absent=True),
            MockWAECResult(student_id=sids[3], mock_exam_id=ex, subject='Mathematics', score=0, grade='F9',
                           is_absent=True),
        ])
        db.session.commit()
    return ex


def test_summary_counts_only_those_who_sat(app):
    ex = _setup(app)
    with app.app_context():
        d = MockWAECAnalytics.get_broadsheet(ex)['subject_summary']['Mathematics']
    assert d['offered'] == 4 and d['sat'] == 2 and d['absent'] == 2
    assert d['total_score'] == 140 and d['avg_score'] == 70.0 and d['avg_grade'] == 'B2'
    assert d['passed'] == 2 and d['failed'] == 0 and d['pass_rate'] == 100.0
    assert d['distribution']['F9'] == 0


def test_page_and_exports_use_those_who_sat(app):
    ex = _setup(app)
    c = _admin(app)
    html = c.get(f'/mock-waec/exam/{ex}/broadsheet').get_data(as_text=True)
    assert 'No. who sat' in html and '2 sat, 2 absent' in html
    assert '<td>70.0</td>' in html and 'number who sat it' in html
    assert '>Total score</td>' in html and '<td>140</td>' in html and '>Total</th>' in html

    r = c.get(f'/mock-waec/exam/{ex}/broadsheet/export')
    assert r.status_code == 200
    ws = load_workbook(io.BytesIO(r.data)).active
    rows = {row[1]: row for row in ws.iter_rows(values_only=True) if row and row[1]}
    col = list(ws.iter_rows(values_only=True))[0].index('Mathematics')
    assert rows['No. sat'][col] == 2
    assert rows['Average score %'][col] == 70.0 and rows['Average grade'][col] == 'B2'
    assert rows['Total score'][col] == 140
    head = list(ws.iter_rows(values_only=True))[0]
    totals = [row[head.index('Total')] for row in ws.iter_rows(min_row=2, values_only=True)
              if row and isinstance(row[0], int)]
    assert sorted(t for t in totals if t not in (None, '')) == [60, 80]   # absentees: blank

    r = c.get(f'/mock-waec/exam/{ex}/broadsheet.pdf')
    assert r.status_code == 200 and r.data[:4] == b'%PDF'


def test_pdf_has_total_column_and_row(app):
    ex = _setup(app)
    with app.app_context():
        from models.mock_waec import MockWAECExam
        from utils.mock_broadsheet_extras import enrich
        from utils.mock_waec_pdf import broadsheet_pdf
        import fitz
        bs = enrich(MockWAECAnalytics.get_broadsheet(ex))
        buf = broadsheet_pdf(bs, db.session.get(MockWAECExam, ex), {'name': 'Test School'})
        text = ''.join(p.get_text() for p in fitz.open(stream=buf.getvalue(), filetype='pdf'))
    assert 'Total score' in text and '140' in text and 'Total' in text


def test_filled_broadsheet_print_is_offered_from_exam_and_broadsheet_pages(app):
    """The exam's results page and the broadsheet page both link to printing
    the filled broadsheet (it went missing from the exam page in a redesign)."""
    ex = _setup(app)
    c = _admin(app)
    for url in (f'/mock-waec/exam/{ex}', f'/mock-waec/exam/{ex}/broadsheet'):
        html = c.get(url).get_data(as_text=True)
        assert f'/mock-waec/exam/{ex}/broadsheet/print' in html, url
    page = c.get(f'/mock-waec/exam/{ex}/broadsheet/print')
    assert page.status_code == 200 and f'/mock-waec/exam/{ex}/broadsheet.pdf' in page.get_data(as_text=True)
