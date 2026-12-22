"""Mobile app API (/api/v1): home, results behind scratch cards, timetable, notices."""
import uuid

import pytest

from tests.test_api_v1_auth import _h, _login, student  # noqa: F401  (fixture)


@pytest.fixture
def scored(app, student):  # noqa: F811
    """The student has a score in the active term, whose results are released."""
    from models import (db, Subject, ClassSubject, AssessmentType, StudentScore,
                        StudentEnrollment, ClassArmAssignment, Term)
    with app.app_context():
        enr = (StudentEnrollment.query.filter_by(student_id=student['id']).first())
        caa = db.session.get(ClassArmAssignment, enr.class_arm_assignment_id)
        subj = Subject(name='Physics ' + uuid.uuid4().hex[:4], short_name='PHY')
        db.session.add(subj); db.session.flush()
        cs = ClassSubject(subject_id=subj.id, class_id=caa.class_id, term_id=caa.term_id,
                          teacher_name='Mr Okafor', is_active=True)
        db.session.add(cs); db.session.flush()
        at = AssessmentType.query.filter_by(is_active=True).order_by(AssessmentType.order).first()
        if at is None:
            at = AssessmentType(name='1st CA', short_name='CA1', max_score=20, order=1, is_active=True)
            db.session.add(at); db.session.flush()
        db.session.add(StudentScore(student_id=student['id'], class_subject_id=cs.id,
                                    assessment_type_id=at.id, score=15))
        term = db.session.get(Term, caa.term_id)
        was = term.results_published
        term.results_published = True
        db.session.commit()
        tid = term.id
        sname = subj.name
    yield dict(student, term=tid, subject=sname)
    with app.app_context():
        db.session.get(Term, tid).results_published = was
        db.session.commit()


def _card(app, **kw):
    from models import db, ScratchCard
    with app.app_context():
        c = ScratchCard.generate_unique(max_uses=3, **kw)
        db.session.add(c)
        db.session.commit()
        return c.pin


def test_home_notices_timetable(app, client, student):  # noqa: F811
    from models import db, Announcement
    with app.app_context():
        db.session.add(Announcement(title='Sports day Friday', body='Wear house colours', audience='Students'))
        db.session.add(Announcement(title='Staff meeting', audience='Staff'))
        db.session.commit()
    tok = _login(client, student).get_json()['token']
    home = client.get('/api/v1/home', headers=_h(tok)).get_json()
    assert home['student']['student_id'] == student['sid'] and home['term']
    titles = [n['title'] for n in client.get('/api/v1/notices', headers=_h(tok)).get_json()['notices']]
    assert 'Sports day Friday' in titles and 'Staff meeting' not in titles
    tt = client.get('/api/v1/timetable', headers=_h(tok)).get_json()['timetable']
    assert tt['class'] and [d['name'] for d in tt['days']][0] == 'Monday'


def test_result_needs_card_then_stays_open(app, client, scored):
    tok = _login(client, scored).get_json()['token']
    terms = client.get('/api/v1/results/terms', headers=_h(tok)).get_json()['terms']
    t = next(x for x in terms if x['id'] == scored['term'])
    assert t['unlocked'] is False
    r = client.get('/api/v1/results/%d' % scored['term'], headers=_h(tok))
    assert r.status_code == 403 and r.get_json()['code'] == 'needs_card'
    assert client.get('/api/v1/results/%d/pdf' % scored['term'], headers=_h(tok)).status_code == 403

    r = client.post('/api/v1/results/check', headers=_h(tok), json={'pin': 'NOTACARD1234', 'term_id': scored['term']})
    assert r.status_code == 400 and r.get_json()['code'] == 'bad_pin'

    pin = _card(app)
    r = client.post('/api/v1/results/check', headers=_h(tok), json={'pin': pin.lower(), 'term_id': scored['term']})
    assert r.status_code == 200, r.get_data(as_text=True)
    data = r.get_json()
    assert data['uses_left'] == 2
    # this fixture's own subject (an earlier test may have left another of Mr Okafor's)
    row = next(s for s in data['report']['subjects'] if s['teacher'] == 'Mr Okafor'
               and scored['subject'] in (s.get('name'), s.get('subject'), s.get('subject_name')))
    assert row['total'] == 15
    # Re-opening costs nothing more.
    r = client.get('/api/v1/results/%d' % scored['term'], headers=_h(tok))
    assert r.status_code == 200
    pdf = client.get('/api/v1/results/%d/pdf' % scored['term'], headers=_h(tok))
    assert pdf.status_code == 200 and pdf.data[:4] == b'%PDF'
    from models import ScratchCard
    with app.app_context():
        c = ScratchCard.query.filter_by(pin=pin).one()
        assert c.used_count == 1 and c.student_id == scored['id']


def test_card_bound_to_someone_else_is_refused(app, client, scored):
    from models import db, Student
    with app.app_context():
        other = Student(student_id='OTH' + uuid.uuid4().hex[:5], first_name='B', surname='C',
                        gender='Male', is_active=True)
        db.session.add(other); db.session.commit()
        oid = other.id
    pin = _card(app, student_id=oid)
    tok = _login(client, scored).get_json()['token']
    r = client.post('/api/v1/results/check', headers=_h(tok), json={'pin': pin, 'term_id': scored['term']})
    assert r.status_code == 400 and r.get_json()['code'] == 'bad_pin'


def test_unreleased_term_cannot_be_unlocked(app, client, student):  # noqa: F811
    from models import Term
    with app.app_context():
        from utils.helpers import get_active_term
        t = get_active_term()
        assert not t.results_published
        tid = t.id
    tok = _login(client, student).get_json()['token']
    pin = _card(app)
    r = client.post('/api/v1/results/check', headers=_h(tok), json={'pin': pin, 'term_id': tid})
    assert r.status_code == 400 and r.get_json()['code'] == 'not_released'
    assert client.get('/api/v1/results/%d' % tid, headers=_h(tok)).get_json()['code'] == 'not_released'


def test_updates_feed_for_phone_notifications(app, client, scored):
    from models import db, Announcement
    with app.app_context():
        a = Announcement(title='Inter-house sports', body='Friday at 10am', audience='Students')
        db.session.add(a); db.session.commit()
        nid = a.id
    tok = _login(client, scored).get_json()['token']
    items = client.get('/api/v1/updates', headers=_h(tok)).get_json()['items']
    keys = {x['key']: x for x in items}
    assert 'res-%d' % scored['term'] in keys and keys['res-%d' % scored['term']]['screen'] == 'Results'
    assert 'notice-%d' % nid in keys and keys['notice-%d' % nid]['title'] == 'Inter-house sports'
    assert all(set(x) >= {'key', 'title', 'body', 'screen'} for x in items)
    assert not any('token' in str(x).lower() for x in items)
    assert client.get('/api/v1/updates').status_code == 401
