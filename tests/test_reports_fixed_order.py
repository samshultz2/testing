"""Fixed and dismissed reports: most recently closed first, with a subject
breakdown like the Waiting tab, and the time each one was closed."""
from datetime import timedelta

from models import db, QuestionReport, MockJAMBQuestion, local_now
from tests.test_study_more import four  # noqa: F401  (fixture)


def test_fixed_reports_newest_first(app, four):  # noqa: F811
    from utils import study_work
    _c, sids, stid = four
    with app.app_context():
        qs = MockJAMBQuestion.query.filter_by(subject_id=sids[1]).limit(3).all()
        now = local_now()
        # the question with the most reports was fixed longest ago
        for k, (q, ago) in enumerate(zip(qs, (300, 5, 60))):
            for _ in range(3 if k == 0 else 1):
                db.session.add(QuestionReport(question_id=q.id, student_id=stid, reason='wrong_answer', status='fixed',
                                              created_at=now - timedelta(days=2), resolved_at=now - timedelta(minutes=ago)))
        db.session.commit()
        try:
            mine = {q.id for q in qs}                  # other tests leave fixed reports too
            rows = [g for g in study_work.grouped_reports('fixed') if g['question'].id in mine]
            assert [g['question'].id for g in rows] == [qs[1].id, qs[2].id, qs[0].id]
            assert rows[0]['resolved'] is not None
        finally:
            QuestionReport.query.filter_by(student_id=stid).delete(); db.session.commit()
