"""Shared pytest fixtures. Each test run uses a fresh temporary database."""
import os
import re
import tempfile

import pytest

os.environ['POSYHUB_TESTING'] = '1'
# Legacy shared-password login now has no built-in password and is off by
# default; the suite exercises it, so opt in with a known test password before
# config is imported (real env vars still win via setdefault).
os.environ.setdefault('ENABLE_LEGACY_LOGIN', '1')
os.environ.setdefault('ADMIN_PASSWORD', 'test-admin-secret-pw')

from app import create_app  # noqa: E402
from config import Config  # noqa: E402


@pytest.fixture(scope='session')
def app():
    tmpdir = tempfile.mkdtemp()

    class TestConfig(Config):
        TESTING = True
        # TEST_DATABASE_URL (e.g. a throwaway Postgres) runs the suite against the
        # production database engine; SQLite by default.
        SQLALCHEMY_DATABASE_URI = (os.environ.get('TEST_DATABASE_URL')
                                   or 'sqlite:///' + os.path.join(tmpdir, 'test.db'))
        BACKUP_RETENTION = 0
        # never fetch the real app downloads from the internet in tests
        MOBILE_APP_APK_URL = ''
        MOBILE_STAFF_APP_APK_URL = ''
        MOBILE_APP_APK_VARIANTS = ''
        MOBILE_STAFF_APP_APK_VARIANTS = ''
        APP_DOWNLOADS_DIR = os.path.join(tmpdir, 'app_downloads')

    return create_app(TestConfig)


@pytest.fixture()
def client(app):
    return app.test_client()


def login_token(client):
    html = client.get('/login').get_data(as_text=True)
    m = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', html)
    return m.group(1) if m else None


def page_token(client):
    html = client.get('/students').get_data(as_text=True)
    m = re.search(r'name="csrf-token" content="([0-9a-f]+)"', html)
    return m.group(1) if m else None


def auth_csrf(client):
    """The session CSRF token AFTER login. Logins now rotate the token (session-
    fixation fix), so a token captured before login is no longer valid for
    post-login POSTs — read the current one straight from the session."""
    with client.session_transaction() as sess:
        return sess.get('_csrf_token')


@pytest.fixture()
def auth_client(app):
    client = app.test_client()
    token = login_token(client)
    client.post('/login', data={'password': Config.ADMIN_PASSWORD, '_csrf_token': token})
    return client


def enroll_sss3(app, student_id):
    """Enrol a student into SSS3 for an active term, so they count as an
    exam-eligible (WAEC / JAMB / Mock) student. Only SSS3 sit these exams, so
    ``get_sss3_students`` returns nobody until a student is actually enrolled.
    Idempotent; creates the term / SSS3 class / assignment if missing."""
    from models import (db, AcademicSession, Term, SchoolClass, ClassArm,
                        ClassArmAssignment, StudentEnrollment)
    with app.app_context():
        # The term the app itself treats as current (it keeps the active term
        # inside the active session); a term merely flagged active in some
        # other session would leave the student invisible to SSS3 lookups.
        from utils.helpers import get_active_term
        term = get_active_term()
        if term is None:
            ssn = (AcademicSession.query.filter_by(is_active=True).first()
                   or AcademicSession.query.filter_by(name='ENR 25/26').first()
                   or AcademicSession(name='ENR 25/26'))
            ssn.is_active = True
            db.session.add(ssn); db.session.flush()
            term = (Term.query.filter_by(session_id=ssn.id, term_number=1).first()
                    or Term(session_id=ssn.id, term_number=1, name='First Term'))
            term.is_active = True
            db.session.add(term); db.session.flush()
        sss3 = SchoolClass.query.filter_by(name='SSS3').first() or SchoolClass(name='SSS3', level=6)
        db.session.add(sss3); db.session.flush()
        arm = ClassArm.query.first() or ClassArm(name='A', is_active=True)
        db.session.add(arm); db.session.flush()
        caa = (ClassArmAssignment.query.filter_by(class_id=sss3.id, term_id=term.id).first()
               or ClassArmAssignment(class_id=sss3.id, arm_id=arm.id, term_id=term.id))
        db.session.add(caa); db.session.flush()
        if not StudentEnrollment.query.filter_by(
                student_id=student_id, class_arm_assignment_id=caa.id).first():
            db.session.add(StudentEnrollment(
                student_id=student_id, class_arm_assignment_id=caa.id, is_active=True))
        db.session.commit()


@pytest.fixture(autouse=True)
def _fresh_rate_limits(request):
    """Every test starts with an empty rate-limit history. The session-wide app
    shares one database, and every test signs in as the same admin, so per-user
    caps on exports (PDF/Excel/…) used to fill up part-way through a full run
    and later tests got 429s depending on test order. Tests that exercise a
    limiter make their own hits inside the test, so clearing first is safe."""
    if 'app' in request.fixturenames or 'auth_client' in request.fixturenames or 'client' in request.fixturenames:
        app = request.getfixturevalue('app')
        from sqlalchemy import text
        from models import db
        from utils.security import login_limiter
        with app.app_context():
            try:
                with db.engine.begin() as conn:
                    conn.execute(text('DELETE FROM rate_limit_hits'))
            except Exception:
                pass
        with login_limiter._lock:
            login_limiter._attempts.clear()
    yield


def activate_term(term_id):
    """Make ``term_id`` and its session the only active term/session (the app
    keeps the active term inside the active session, so flagging the term alone
    isn't enough if another test left a different session active). Returns a
    restore() that puts the previous flags back. Call inside an app context."""
    from models import db, Term, AcademicSession
    prev_terms = [t.id for t in Term.query.filter_by(is_active=True).all()]
    prev_sess = [s.id for s in AcademicSession.query.filter_by(is_active=True).all()]
    term = db.session.get(Term, term_id)
    Term.query.update({Term.is_active: False}, synchronize_session=False)
    AcademicSession.query.update({AcademicSession.is_active: False}, synchronize_session=False)
    Term.query.filter_by(id=term_id).update({Term.is_active: True}, synchronize_session=False)
    AcademicSession.query.filter_by(id=term.session_id).update({AcademicSession.is_active: True}, synchronize_session=False)
    db.session.commit()

    def restore():
        Term.query.update({Term.is_active: False}, synchronize_session=False)
        AcademicSession.query.update({AcademicSession.is_active: False}, synchronize_session=False)
        if prev_terms:
            Term.query.filter(Term.id.in_(prev_terms)).update({Term.is_active: True}, synchronize_session=False)
        if prev_sess:
            AcademicSession.query.filter(AcademicSession.id.in_(prev_sess)).update(
                {AcademicSession.is_active: True}, synchronize_session=False)
        db.session.commit()
    return restore


def use_session(name, active=True):
    """The AcademicSession called ``name`` — reused if an earlier test already
    made it (names are unique and the test DB is shared), else created — and,
    when ``active``, made the only active session. Returns (session, created)
    so a test deletes it afterwards only if it created it. Call inside an
    app context."""
    from models import db, AcademicSession
    s = AcademicSession.query.filter_by(name=name).first()
    created = s is None
    if created:
        s = AcademicSession(name=name)
        db.session.add(s)
    if active:
        AcademicSession.query.update({AcademicSession.is_active: False}, synchronize_session=False)
    s.is_active = bool(active)
    db.session.commit()
    return s, created


@pytest.fixture()
def no_active_session(app):
    """Run a test with no session or term active — the state these tests see when
    run on their own — and put the previous flags back afterwards. Other tests
    leave assorted sessions active in the shared database, which changes which
    exam year a page treats as current."""
    from models import db, Term, AcademicSession
    with app.app_context():
        prev_t = [t.id for t in Term.query.filter_by(is_active=True).all()]
        prev_s = [s.id for s in AcademicSession.query.filter_by(is_active=True).all()]
        Term.query.update({Term.is_active: False}, synchronize_session=False)
        AcademicSession.query.update({AcademicSession.is_active: False}, synchronize_session=False)
        db.session.commit()
    yield
    with app.app_context():
        Term.query.update({Term.is_active: False}, synchronize_session=False)
        AcademicSession.query.update({AcademicSession.is_active: False}, synchronize_session=False)
        if prev_t:
            Term.query.filter(Term.id.in_(prev_t)).update({Term.is_active: True}, synchronize_session=False)
        if prev_s:
            AcademicSession.query.filter(AcademicSession.id.in_(prev_s)).update(
                {AcademicSession.is_active: True}, synchronize_session=False)
        db.session.commit()


@pytest.fixture(autouse=True)
def _daytime_for_quiet_hours(request, monkeypatch):
    """Staff quiet hours (21:00–06:00 by default) hold phone pushes until the
    morning, read from the real clock — so push tests failed whenever the suite
    ran at night. Outside the staff-alerts tests (which test quiet hours on
    purpose), 'now' is never inside quiet hours; an explicit time still is."""
    if request.module.__name__.endswith('test_staff_alerts'):
        return
    from utils import staff_alerts
    real = staff_alerts.in_quiet_hours
    monkeypatch.setattr(staff_alerts, 'in_quiet_hours', lambda now=None: False if now is None else real(now))
