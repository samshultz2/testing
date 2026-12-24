"""Badges: earned from real study, kept once with the day, new ones shown
until looked at."""
from datetime import datetime, timedelta

from models import db, Student, StudyAnswer, StudyBadge, MockJAMBQuestion
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h


def test_best_streak():
    from datetime import date
    from utils.badges import _best_streak
    d = date(2027, 1, 1)
    assert _best_streak([d, d + timedelta(1), d + timedelta(2), d + timedelta(5)]) == 3
    assert _best_streak([]) == 0


def test_badges_from_study(app, client, four):
    from utils import badges
    c, sids, stid = four
    try:
        with app.app_context():
            qs = MockJAMBQuestion.query.filter_by(subject_id=sids[1], topic='T1').all()
            start = datetime.now() - timedelta(days=10)
            n = 0
            for day in range(8):                                  # 8 days in a row, 7 answers a day
                for k in range(7):
                    q = qs[(day * 7 + k) % len(qs)]
                    db.session.add(StudyAnswer(student_id=stid, question_id=q.id, subject_id=sids[1],
                                               selected='A', is_correct=True, mode='practice',
                                               created_at=start + timedelta(days=day, minutes=k)))
                    n += 1
            db.session.commit()
            st = db.session.get(Student, stid)
            cnt = badges.counts(st)
            assert cnt['answers'] == 56 and cnt['streak'] == 8 and cnt['topics'] == 1
            new = badges.sync(st)
            assert set(new) == {'answers:50', 'streak:3', 'streak:7', 'topics:1'}
            assert badges.sync(st) == []                          # kept once
            assert badges.summary(st)['new'] == 4
        home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
        assert 'New badges!' in home
        page = c.get('/exam/mock-jamb/study/badges').get_data(as_text=True)
        assert 'Study streak' in page and 'New since you last looked' in page
        assert 'New badges!' not in c.get('/exam/mock-jamb/study').get_data(as_text=True)   # seen now
        t = _tok(app, client, stid)
        r = client.get('/api/v1/study', headers=_h(t)).get_json()
        assert r['badges']['earned'] == 4 and r['badges']['new'] == 0
        r = client.get('/api/v1/study/badges', headers=_h(t)).get_json()
        fam = {f['family']: f for f in r['families']}
        assert fam['streak']['next'] == 14 and fam['answers']['count'] == 56
    finally:
        with app.app_context():
            StudyBadge.query.filter_by(student_id=stid).delete()
            db.session.commit()
