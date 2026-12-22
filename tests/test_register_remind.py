"""Register reminders: the form teacher of a class with no register by the set
time gets one reminder; admins get one midday list; nothing at weekends."""
from datetime import date, datetime, timedelta

from tests.test_api_v1_staff import school  # noqa: F401  (fixture)


def _weekday():
    d = date.today() + timedelta(days=40)          # a day no other test has taken a register on
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def test_teacher_then_admin_once_a_day(app, school):
    from models import db, Notification, SchoolSettings, Term, User
    from utils.register_remind import MARK_A, MARK_T, run_register_reminders
    with app.app_context():
        day = _weekday()
        term = db.session.get(Term, school['term'])
        old = (term.start_date, term.end_date)
        term.start_date, term.end_date = day - timedelta(days=30), day + timedelta(days=30)
        SchoolSettings.set(MARK_T, '', 'string', 't'); SchoolSettings.set(MARK_A, '', 'string', 't')
        for k, v in (('register_remind_on', '1'), ('register_remind_at', '10:00'), ('register_admin_at', '12:00')):
            SchoolSettings.set(k, v, 'string', 't')
        db.session.commit()
        try:
            at = lambda h, m: datetime.combine(day, datetime.min.time()).replace(hour=h, minute=m)  # noqa: E731
            assert run_register_reminders(app, at(9, 30)) == {'teachers': 0, 'admins': False}   # too early
            uid = User.query.filter_by(username='sapp_teacher').first().id
            r = run_register_reminders(app, at(10, 1))
            assert r['teachers'] >= 1 and r['admins'] is False
            n = Notification.query.filter_by(user_id=uid).order_by(Notification.id.desc()).first()
            assert "register isn't taken" in n.title and n.url == f"/attendance/mark?assignment_id={school['mine']}"
            assert run_register_reminders(app, at(10, 30))['teachers'] == 0                    # once a day
            r = run_register_reminders(app, at(12, 5))
            assert r['admins'] is True
            a = Notification.query.filter_by(role='admin').order_by(Notification.id.desc()).first()
            assert 'no register today' in a.title and a.url == '/attendance/daily'
            assert run_register_reminders(app, at(13, 0)) == {'teachers': 0, 'admins': False}
            sat = day + timedelta(days=(5 - day.weekday()))
            SchoolSettings.set(MARK_T, '', 'string', 't'); db.session.commit()
            assert run_register_reminders(app, datetime.combine(sat, datetime.min.time()).replace(hour=11)) == {'teachers': 0, 'admins': False}
        finally:
            term.start_date, term.end_date = old
            db.session.commit()
