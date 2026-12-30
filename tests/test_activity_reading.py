"""'What they did' also lists reading: notes, Learn in steps, sheets and the novel."""
import uuid
from datetime import timedelta

from models import db, Student, StudentActivityLog as L, local_now
from utils import student_activity as sa
from utils.student_presence import _ensure_log


def test_reading_time_shows_in_what_they_did(app):
    with app.app_context():
        _ensure_log()
        st = Student(student_id='RD' + uuid.uuid4().hex[:6], first_name='Amu', surname='Israel', gender='Male')
        db.session.add(st); db.session.flush()
        t = local_now() - timedelta(hours=2)
        m = lambda a, b: (t + timedelta(minutes=a), t + timedelta(minutes=b))
        for (a, b), act, src in [
            (m(0, 1), 'App: Studying: Mathematics', 'app'),                       # passing through: left out
            (m(1, 13), 'App: Reading notes: Mathematics · Calculus', 'app'),
            (m(15, 20), 'App: Reading notes: Mathematics · Calculus', 'app'),     # back to it 2 min later: joined
            (m(20, 28), 'App: Learning in steps: Physics · Motion', 'app'),
            (m(28, 29), 'App: Mathematics practice', 'app'),                     # answers have their own entries
            (m(29, 40), 'Studying: Chemistry', 'web'),                             # a real look at the topic list
            (m(41, 41), 'Formula and fact sheet: Chemistry', 'web'),
        ]:
            db.session.add(L(student_id=st.id, started_at=a, ended_at=b, area='study', activity=act, source=src))
        db.session.commit()
        got = [(e['title'], e['detail']) for e in sa.timeline(st) if e['kind'] == 'study']
        assert got == [
            ('Looked at the formula and fact sheet: Chemistry', 'under a minute · on the website'),
            ('Looked through the topics: Chemistry', '11 min · on the website'),
            ('Learnt in steps: Physics · Motion', '8 min · on the app'),
            ('Read notes: Mathematics · Calculus', '19 min · on the app'),
        ]
