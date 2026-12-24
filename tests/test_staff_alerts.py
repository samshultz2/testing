"""Staff alerts: lessons soon, free periods, birthdays, absences, the score
deadline, CBT on the day, approvals, the weekly summary, quiet hours and the
settings page. Each fires once."""
from datetime import date, datetime, time, timedelta

import pytest

from tests.test_api_v1_staff import school  # noqa: F401  (fixture)


def _weekday(offset=60):
    d = date.today() + timedelta(days=offset)
    while d.weekday() >= 3:            # Mon-Wed, so the week has room for 3 school days
        d += timedelta(days=1)
    return d


@pytest.fixture()
def setup(app, school):
    from models import (db, ClassArmAssignment, ClassSubject, ClassTimetable, Notification, Subject,
                        Term, TimetableSlot, User)
    from utils import staff_alerts as sa
    with app.app_context():
        day = _weekday()
        term = db.session.get(Term, school['term'])
        old = (term.start_date, term.end_date)
        term.start_date, term.end_date = day - timedelta(days=30), day + timedelta(days=30)
        caa = db.session.get(ClassArmAssignment, school['mine'])
        subj = Subject.query.filter_by(name='SA Physics').first()
        if subj is None:
            subj = Subject(name='SA Physics'); db.session.add(subj); db.session.flush()
        s1 = TimetableSlot(slot_number=91, name='Period 1', start_time=time(10, 0), end_time=time(10, 40), is_active=True)
        s2 = TimetableSlot(slot_number=92, name='Period 2', start_time=time(10, 40), end_time=time(11, 20), is_active=True)
        db.session.add_all([s1, s2]); db.session.flush()
        e = ClassTimetable(class_arm_assignment_id=caa.id, slot_id=s1.id, day_of_week=day.weekday(),
                           subject_id=subj.id, teacher_name='sapp_teacher', room='Lab 2', is_active=True)
        cs = ClassSubject(subject_id=subj.id, class_id=caa.class_id, arm_id=caa.arm_id, term_id=term.id,
                          teacher_name='sapp_teacher', is_active=True)
        db.session.add_all([e, cs]); db.session.commit()
        sa._IDX.update(at=None, map={})
        out = dict(school, day=day, s1=s1.id, s2=s2.id, entry=e.id, cs=cs.id, subject=subj.name,
                   klass=caa.display_name, class_id=caa.class_id,
                   teacher=User.query.filter_by(username='sapp_teacher').first().id,
                   admin=User.query.filter_by(username='sapp_admin').first().id)
    yield out
    with app.app_context():
        from models.analytics_models import AnalyticsCache
        ClassTimetable.query.filter_by(id=out['entry']).delete()
        ClassSubject.query.filter_by(id=out['cs']).delete()
        TimetableSlot.query.filter(TimetableSlot.id.in_([out['s1'], out['s2']])).delete(synchronize_session=False)
        AnalyticsCache.query.filter(AnalyticsCache.cache_key.like('staffalert-%')).delete(synchronize_session=False)
        AnalyticsCache.query.filter_by(cache_key=sa.HELD_KEY).delete()
        Notification.query.filter(Notification.user_id.in_([out['teacher'], out['admin']])).delete(synchronize_session=False)
        t = db.session.get(Term, out['term'])
        t.start_date, t.end_date = old
        db.session.commit()


def _at(day, h, m):
    return datetime.combine(day, time(h, m))


def _last(uid):
    from models import Notification
    return Notification.query.filter_by(user_id=uid).order_by(Notification.id.desc()).first()


def test_lesson_soon_then_free_period(app, setup):
    from models import Term, db
    from utils import staff_alerts as sa
    with app.app_context():
        term = db.session.get(Term, setup['term'])
        day = setup['day']
        assert sa.run_lessons(_at(day, 9, 50), term)['lesson'] == 0          # too early
        r = sa.run_lessons(_at(day, 9, 56), term)
        assert r['lesson'] == 1
        n = _last(setup['teacher'])
        assert n.title == '%s with %s in 4 minutes' % (setup['subject'], setup['klass'])
        assert 'Lab 2' in n.body and n.url == '/timetable/mine' and n.category == 'lesson'
        assert sa.run_lessons(_at(day, 9, 57), term)['lesson'] == 0          # once
        # Period 2 has nothing on the timetable: the form teacher hears as it starts
        r = sa.run_lessons(_at(day, 10, 40), term)
        assert r['free'] == 1
        n = _last(setup['teacher'])
        assert n.title == '%s has a free period now' % setup['klass'] and 'No lesson' in n.body
        assert sa.run_lessons(_at(day, 10, 41), term)['free'] == 0


def test_birthdays_go_to_the_form_teacher_and_staff(app, setup):
    from models import Student, Term, db
    from models.models_hr import StaffMember
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        kid = db.session.get(Student, setup['kid'])
        old = kid.date_of_birth
        kid.date_of_birth = date(2010, day.month, min(day.day, 28))
        sm = StaffMember(first_name='Bola', surname='Ade', status='Active', staff_id='SAB%d' % setup['admin'],
                         date_of_birth=date(1985, day.month, min(day.day, 28)), user_id=setup['admin'])
        db.session.add(sm); db.session.commit()
        try:
            when = date(day.year, day.month, min(day.day, 28))
            assert sa.run_birthdays(when, db.session.get(Term, setup['term'])) >= 2
            n = _last(setup['teacher'])
            assert n.category == 'birthday'
            assert "Bola Ade's birthday" in n.title or 'birthday' in n.title
            from models import Notification
            mine = Notification.query.filter_by(user_id=setup['teacher'], category='birthday').all()
            assert any('Kid0' in (x.title + x.body) for x in mine)
            assert any(x.title.startswith('Happy birthday, Bola') for x in
                       Notification.query.filter_by(user_id=setup['admin'], category='birthday').all())
            assert sa.run_birthdays(when, db.session.get(Term, setup['term'])) == 0     # once a day
        finally:
            kid.date_of_birth = old
            db.session.delete(sm); db.session.commit()


def test_three_absences_this_week(app, setup):
    from models import Attendance, StudentEnrollment, Term, Week, db
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        mon = day - timedelta(days=day.weekday())
        en = StudentEnrollment.query.filter_by(student_id=setup['kid'], class_arm_assignment_id=setup['mine']).first()
        wk = Week.query.filter_by(term_id=setup['term']).first()
        rows = [Attendance(enrollment_id=en.id, week_id=wk.id, date=mon + timedelta(days=i),
                           morning_present=False, afternoon_present=False) for i in range(3)]
        db.session.add_all(rows); db.session.commit()
        try:
            assert sa.run_absences(mon + timedelta(days=2), db.session.get(Term, setup['term'])) == 1
            n = _last(setup['teacher'])
            assert 'missed 3 days this week' in n.title and n.url == '/students/%d' % setup['kid']
            assert sa.run_absences(mon + timedelta(days=2), db.session.get(Term, setup['term'])) == 0
        finally:
            for r in rows:
                db.session.delete(r)
            db.session.commit()


def test_score_deadline_counts_what_is_entered(app, setup):
    from models import SchoolSettings, Term, db
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        SchoolSettings.set(sa.SET_DEADLINE, (day + timedelta(days=1)).isoformat(), 'string')
        db.session.commit()
        try:
            term = db.session.get(Term, setup['term'])
            assert sa.run_deadline(day + timedelta(days=-1), term) == 0       # 2 days left: not a reminder day
            assert sa.run_deadline(day, term) >= 1
            n = _last(setup['teacher'])
            assert n.title == 'Scores are due tomorrow' and 'of' in n.body and 'entered' in n.body
            assert n.url == '/subjects/scores'
            assert sa.run_deadline(day, term) == 0
        finally:
            SchoolSettings.set(sa.SET_DEADLINE, '', 'string'); db.session.commit()


def test_cbt_on_the_day(app, setup):
    from models import Term, db
    from models.models_cbt import CBTExam
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        ex = CBTExam(title='SA Physics test', class_id=setup['class_id'], term_id=setup['term'], exam_date=day,
                     start_time='10:00', end_time='11:00', is_published=True, created_by='sapp_teacher')
        db.session.add(ex); db.session.commit()
        try:
            term = db.session.get(Term, setup['term'])
            assert sa.run_exams(_at(day, 9, 45), term) == 1
            assert _last(setup['teacher']).title == 'SA Physics test starts at 10:00'
            assert sa.run_exams(_at(day, 9, 50), term) == 0
            assert sa.run_exams(_at(day, 10, 12), term) == 1
            assert "haven't started SA Physics test" in _last(setup['teacher']).title
            assert sa.run_exams(_at(day, 11, 5), term) == 1
            n = _last(setup['teacher'])
            assert n.title == 'SA Physics test has ended' and 'submitted' in n.body
            assert n.url == '/cbt/exams/%d/results' % ex.id
        finally:
            db.session.delete(ex); db.session.commit()


def test_approvals_and_weekly_summary_go_to_admins(app, setup):
    from models import db
    from models.models_hr import LeaveRecord, StaffMember
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        sm = StaffMember(first_name='Tayo', surname='Lee', status='Active', staff_id='SAL%d' % setup['admin'])
        db.session.add(sm); db.session.flush()
        lv = LeaveRecord(staff_id=sm.id, start_date=day, end_date=day, status='Pending',
                         created_at=_at(day, 8, 0) - timedelta(days=2))
        db.session.add(lv); db.session.commit()
        try:
            assert sa.run_approvals(_at(day, 8, 30)) >= 1
            n = _last(setup['admin'])
            assert 'waiting for approval' in n.title and 'leave request' in n.body and n.url == '/hr/leave'
            assert sa.run_approvals(_at(day, 9, 0)) == 0
            monday = day - timedelta(days=day.weekday())
            assert sa.run_weekly(monday) >= 1
            n = _last(setup['admin'])
            assert n.title.startswith('Last week at school') and 'Fees ₦' in n.body and n.category == 'digest'
        finally:
            db.session.delete(lv); db.session.delete(sm); db.session.commit()


def test_quiet_hours_hold_pushes_until_morning(app, setup, monkeypatch):
    from utils import app_push, staff_alerts as sa, webpush
    from utils.notify import notify
    sent = []
    monkeypatch.setattr(webpush, 'is_configured', lambda: True)
    monkeypatch.setattr(webpush, 'push_to_users', lambda uids, t, b, u=None: sent.append((tuple(uids), t, u)))
    monkeypatch.setattr(app_push, '_enabled', lambda: False)
    with app.app_context():
        day = setup['day']
        assert sa.in_quiet_hours(_at(day, 22, 0)) and sa.in_quiet_hours(_at(day, 5, 59))
        assert not sa.in_quiet_hours(_at(day, 6, 0)) and not sa.in_quiet_hours(_at(day, 20, 59))
        monkeypatch.setattr(sa, 'in_quiet_hours', lambda now=None: True)
        for i in range(3):
            notify('Night note %d' % i, 'b', '/x', user_id=setup['teacher'], category='info')
        notify('New sign-in to your account', 'b', '/account/sessions', user_id=setup['teacher'], category='warning')
        assert [s[1] for s in sent] == ['New sign-in to your account']       # security alerts are not held
        assert sa.flush_held(_at(day, 5, 0)) == 0                             # still quiet
        monkeypatch.setattr(sa, 'in_quiet_hours', lambda now=None: False)
        assert sa.flush_held(_at(day, 6, 5)) == 1                             # three held → one summary
        assert sent[-1] == ((setup['teacher'],), '3 notifications came in overnight', '/?bell=1')
        assert sa.flush_held(_at(day, 6, 6)) == 0


def test_settings_page_saves(app, auth_client):
    from tests.conftest import page_token
    from utils import staff_alerts as sa
    tok = page_token(auth_client)
    form = {'_csrf_token': tok, 'on_lesson': 'on', 'lesson_minutes': '7', 'at_birthday': '06:45',
            'score_deadline': '2027-03-26', 'quiet_on': 'on', 'quiet_from': '22:00', 'quiet_to': '06:30'}
    r = auth_client.post('/settings/staff-alerts', data=form)
    assert r.status_code in (200, 302)
    with app.app_context():
        v = sa.settings_view()
        on = {k['id']: k['on'] for k in v['kinds']}
        assert on['lesson'] and not on['free'] and v['lesson_minutes'] == 7
        assert sa.at('birthday') == '06:45' and v['score_deadline'] == '2027-03-26'
        assert (v['quiet_on'], v['quiet_from'], v['quiet_to']) == (True, '22:00', '06:30')
        # put them back on for other tests
        sa.save_settings({**{'on_' + k: 'on' for k in sa.KIND_KEYS}, 'lesson_minutes': '5', 'score_deadline': '',
                          'quiet_on': 'on', 'quiet_from': '21:00', 'quiet_to': '06:00', 'at_birthday': '07:00'})
        from models import db
        db.session.commit()
    r = auth_client.get('/settings/staff-alerts', headers={'Accept': 'application/json', 'X-Requested-With': 'fetch'})
    assert r.status_code == 200 and r.get_json()['page'] == 'staff_alerts'
    assert auth_client.get('/settings/staff-alerts').status_code == 200


def test_other_kinds_and_the_full_pass_run_cleanly(app, setup):
    from models import Term, db
    from utils import staff_alerts as sa
    with app.app_context():
        day = setup['day']
        term = db.session.get(Term, setup['term'])
        mon = day - timedelta(days=day.weekday())
        for fn in (lambda: sa.run_score_drops(mon, term), lambda: sa.run_study_stopped(mon, term),
                   lambda: sa.run_study_work(day, term), lambda: sa.run_waiting(_at(day, 9, 0))):
            assert isinstance(fn(), int)
        for h, m in ((7, 0), (9, 56), (14, 0), (16, 0), (22, 0)):
            assert isinstance(sa.run_staff_alerts(app, _at(mon, h, m)), dict)
