"""On the Mock WAEC broadsheet, a subject a student offers (their saved WAEC
subjects) but has no score entered for shows as absent: ABS on the page, the
Excel export and the app, left out of averages, and nothing saved. Subjects
nobody in the exam has a score for yet are left alone."""
import io
import uuid

from openpyxl import load_workbook

from models import db, Student
from models.mock_waec import MockWAECResult, MockWAECAnalytics
from tests.test_mock_waec_broadsheet_extras import _admin, _session, _exam, _student


def _setup(app):
    ex = _exam(app, _session(app), n=300 + int(uuid.uuid4().int % 600))
    a = _student(app, 'AA' + uuid.uuid4().hex[:5].upper(), 'Ada', 'Absent')
    b = _student(app, 'AB' + uuid.uuid4().hex[:5].upper(), 'Bola', 'Absent')
    with app.app_context():
        # Ada offers Maths, English, Biology and Geography; only her Maths is in.
        # Biology has Bola's score, Geography nobody's yet.
        db.session.get(Student, a).waec_subjects = 'Mathematics, english language,Biology,Geography'
        db.session.get(Student, b).waec_subjects = 'Mathematics,English Language,Biology'
        db.session.add_all([
            MockWAECResult(student_id=a, mock_exam_id=ex, subject='Mathematics', score=70, grade='B2'),
            MockWAECResult(student_id=b, mock_exam_id=ex, subject='Mathematics', score=50, grade='C6'),
            MockWAECResult(student_id=b, mock_exam_id=ex, subject='English Language', score=60, grade='C4'),
            MockWAECResult(student_id=b, mock_exam_id=ex, subject='Biology', score=40, grade='E8'),
        ])
        db.session.commit()
    return ex, a, b


def test_offered_but_unscored_subjects_are_absent(app):
    ex, a, b = _setup(app)
    with app.app_context():
        bs = MockWAECAnalytics.get_broadsheet(ex)
        row = next(r for r in bs['rows'] if r['student'].id == a)
        assert row['cells']['English Language'].is_absent and row['cells']['English Language'].score is None
        assert row['cells']['Biology'].is_absent
        assert 'Geography' not in row['cells'] and 'Geography' not in bs['subjects']
        assert row['average_score'] == 70 and row['credits'] == 1
        eng = bs['subject_summary']['English Language']
        assert eng['offered'] == 2 and eng['sat'] == 1 and eng['absent'] == 1 and eng['avg_score'] == 60
        # Nothing was written to the database.
        assert MockWAECResult.query.filter_by(mock_exam_id=ex, student_id=a).count() == 1


def test_page_and_export_show_abs(app):
    ex, a, b = _setup(app)
    c = _admin(app)
    html = c.get(f'/mock-waec/exam/{ex}/broadsheet').get_data(as_text=True)
    assert html.count('title="Absent">ABS') == 2
    r = c.get(f'/mock-waec/exam/{ex}/broadsheet/export')
    ws = load_workbook(io.BytesIO(r.data)).active
    head = list(ws.iter_rows(values_only=True))[0]
    vals = [v for row in ws.iter_rows(min_row=2, values_only=True) for v in row]
    assert vals.count('ABS') == 2 and 'Biology' in head


def test_pdf_and_app_json(app):
    ex, a, b = _setup(app)
    c = _admin(app)
    r = c.get(f'/mock-waec/exam/{ex}/broadsheet.pdf')
    assert r.status_code == 200 and r.data[:4] == b'%PDF'
    # The staff app reads the broadsheet as JSON: an absent cell goes out with is_absent.
    from routes.api_v1.staff import _tpl_json
    with app.app_context():
        bs = MockWAECAnalytics.get_broadsheet(ex)
        row = next(r for r in bs['rows'] if r['student'].id == a)
        cell = _tpl_json(row['cells'])['English Language']
    assert cell['is_absent'] is True and cell['score'] is None


def _pdf_text(data):
    import fitz
    with fitz.open(stream=data, filetype='pdf') as d:
        return '\n'.join(p.get_text() for p in d)


def test_summary_rows_are_each_optional(app):
    ex, a, b = _setup(app)
    c = _admin(app)
    full = _pdf_text(c.get(f'/mock-waec/exam/{ex}/broadsheet.pdf').data)
    for label in ('No. offered', 'No. sat', 'Total score', 'Average score %', 'Average grade', 'No. failed'):
        assert label in full
    q = 'row_offered=0&row_sat=0&row_total=0&row_failed=0'
    some = _pdf_text(c.get(f'/mock-waec/exam/{ex}/broadsheet.pdf?{q}').data)
    for label in ('No. offered', 'No. sat', 'Total score', 'No. failed'):
        assert label not in some
    assert 'Average score %' in some and 'No. passed' in some
    ws = load_workbook(io.BytesIO(c.get(f'/mock-waec/exam/{ex}/broadsheet/export?{q}').data)).active
    labels = {row[1] for row in ws.iter_rows(values_only=True) if row and len(row) > 1}
    assert 'No. offered' not in labels and 'Total score' not in labels and 'Average grade' in labels
    page = c.get(f'/mock-waec/exam/{ex}/broadsheet/print').get_data(as_text=True)
    assert 'row_total' in page and 'Total score row' in page


def test_abs_spans_score_and_grade_columns(app):
    ex, a, b = _setup(app)
    c = _admin(app)
    from utils import mock_waec_pdf
    spans = []
    real = mock_waec_pdf.TableStyle

    def spy(cmds, *a_, **k):
        spans.extend(x for x in cmds if x[0] == 'SPAN')
        return real(cmds, *a_, **k)
    mock_waec_pdf.TableStyle = spy
    try:
        r = c.get(f'/mock-waec/exam/{ex}/broadsheet.pdf?mode=separate&summary=0')
    finally:
        mock_waec_pdf.TableStyle = real
    assert r.status_code == 200 and _pdf_text(r.data).count('ABS') >= 2
    # Two absent cells, each merged over its Score and Grade sub-columns
    # (header spans are on rows 0-1; body rows start at 2).
    body = [x for x in spans if x[1][1] >= 2 and x[1][1] == x[2][1] and x[2][0] == x[1][0] + 1]
    assert len(body) == 2
