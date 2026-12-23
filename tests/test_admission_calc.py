"""PUTME / admission aggregate targets: each institution's formula (set by
the admin), the aggregate from the student's JAMB and O'level, the PUTME and
JAMB scores needed, and Safe / Borderline / Risky."""
import re
import uuid

import pytest

from tests.test_mock_jamb_sitting_save import _portal_login
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)


@pytest.fixture
def aspirant(app):
    """UNILAG and UNIBEN with their starting formulas, a Medicine course and a
    student with a real JAMB score and WAEC grades who chose them."""
    from models import (db, University, Course, Student, JAMBResult, WAECResult, AdmissionFormula,
                        AdmissionCutoff)
    from utils import admission_calc as ac
    tag = uuid.uuid4().hex[:5]
    with app.app_context():
        unis = {}
        for abbr, name in (('UNILAG', 'University of Lagos'), ('UNIBEN', 'University of Benin')):
            u = University.query.filter_by(abbreviation=abbr).first()
            if u is None:
                u = University(name=name, abbreviation=abbr, ownership='Federal', is_active=True)
                db.session.add(u); db.session.flush()
            AdmissionFormula.query.filter_by(university_id=u.id).delete()
            AdmissionCutoff.query.filter_by(university_id=u.id).delete()
            unis[abbr] = u.id
        c = Course(name='Medicine %s' % tag, base_cutoff=270, jamb_subjects='English Language,Biology,Chemistry,Physics',
                   waec_subjects='English Language,Mathematics,Biology,Chemistry,Physics', is_active=True)
        db.session.add(c); db.session.flush()
        st = Student(first_name='Ade', surname='Target', student_id='AT' + tag, gender='Male', is_active=True,
                     jamb_subjects='English Language,Biology,Chemistry,Physics',
                     target_university_id=unis['UNILAG'], target_course_id=c.id,
                     target2_university_id=unis['UNIBEN'], target2_course_id=c.id)
        st.set_portal_password('pass123'); db.session.add(st); db.session.flush()
        db.session.add(JAMBResult(student_id=st.id, exam_year=2026, total_score=280))
        for subj, g in (('English Language', 'B2'), ('Mathematics', 'A1'), ('Biology', 'B3'), ('Chemistry', 'C4'),
                        ('Physics', 'B2'), ('Economics', 'A1'), ('Civic Education', 'F9')):
            db.session.add(WAECResult(student_id=st.id, exam_year=2026, subject=subj, grade=g))
        db.session.commit()
        ac.ensure_presets()
        db.session.add(AdmissionCutoff(university_id=unis['UNILAG'], course_id=c.id, aggregate=75, session='2025/2026'))
        db.session.commit()
        yield {'student': st.student_id, 'sid': st.id, 'course': c.id, 'unis': unis}


def test_presets_and_the_maths(app, aspirant):
    from models import db, Student, University, Course
    from utils import admission_calc as ac
    with app.app_context():
        st = db.session.get(Student, aspirant['sid'])
        lag = db.session.get(University, aspirant['unis']['UNILAG'])
        ben = db.session.get(University, aspirant['unis']['UNIBEN'])
        med = db.session.get(Course, aspirant['course'])
        # UNILAG: JAMB 50 + PUTME 30 + O'level 20 (A1=4 … C6=2), cut-off 75 from the admin
        t = ac.target(st, lag, med, putme=70)
        assert t['formula']['summary'] == "JAMB 50% + PUTME 30% + O'level 20%" and not t['formula']['confirmed']
        # English B2, Maths A1, then Biology B3, Chemistry C4, Physics B2 (the course's subjects, not Economics A1)
        assert [s['subject'] for s in t['olevel']['subjects']] == ['English Language', 'Mathematics', 'Biology', 'Chemistry', 'Physics']
        assert t['olevel']['points'] == pytest.approx(3.6 + 4 + 3.2 + 2.8 + 3.6)
        assert t['parts'] == {'jamb': 35.0, 'putme': 21.0, 'olevel': pytest.approx(17.2)}
        assert t['aggregate'] == pytest.approx(73.2) and t['cutoff'] == {'aggregate': 75.0, 'estimated': False,
                                                                       'session': '2025/2026', 'jamb': t['cutoff']['jamb']}
        assert t['label'] == 'borderline' and t['eligible']
        assert t['need_putme'] == 76 and t['safe_putme'] == 86       # (75 - 35 - 17.2) / 30 × 100 = 76
        assert t['need_jamb'] == 295                                  # with 70 in PUTME
        assert any('Chemistry from C4 to C5' not in x and 'Chemistry' in x for x in t['tips'])
        # UNIBEN: JAMB ÷ 8 + PUTME ÷ 2, cut-off estimated from the JAMB cut-off
        t2 = ac.target(st, ben, med, putme=70)
        assert t2['aggregate'] == 70.0 and t2['cutoff']['estimated']
        assert t2['olevel']['part'] == 0
        # below the minimum JAMB or missing a subject: Risky with the reason
        t3 = ac.target(st, ben, med, putme=100, jamb=190)
        assert t3['label'] == 'risky' and 'JAMB 200 and above' in t3['reasons'][0]
        st.jamb_subjects = 'English Language,Biology,Chemistry,Mathematics'
        t4 = ac.target(st, lag, med, putme=100)
        assert not t4['eligible'] and 'Physics' in t4['reasons'][0]


def test_unizik_one_sitting_bonus_and_no_putme(app, aspirant):
    from models import db, Student, University, Course, AdmissionFormula
    from utils import admission_calc as ac
    with app.app_context():
        u = University.query.filter_by(abbreviation='UNIZIK').first()
        if u is None:
            u = University(name='Nnamdi Azikiwe University', abbreviation='UNIZIK', is_active=True)
            db.session.add(u); db.session.commit()
        AdmissionFormula.query.filter_by(university_id=u.id).delete(); db.session.commit()
        ac.ensure_presets()
        st = db.session.get(Student, aspirant['sid'])
        t = ac.target(st, u, db.session.get(Course, aspirant['course']))
        # O'level (16+18+14+12+16 = 76) + 10 for one sitting = 86 of 100 → × 30
        assert t['olevel']['points'] == 86 and t['parts']['olevel'] == pytest.approx(25.8)
        assert t['parts']['jamb'] == 49.0 and t['putme_used'] is None and t['need_putme'] is None


def test_admin_sets_a_formula_and_cutoff(app, auth_client, aspirant):
    from models import db, AdmissionFormula, AdmissionCutoff
    uid = aspirant['unis']['UNIBEN']
    page = auth_client.get('/settings/admission-formulas?u=%d' % uid).get_data(as_text=True)
    assert 'Admission formulas' in page and 'University of Benin' in page and 'Not confirmed' in page
    tok = re.search(r'name="_csrf_token" value="([^"]+)"', page).group(1)
    form = {'_csrf_token': tok, 'action': 'save', 'university_id': uid, 'u': uid, 'jamb_weight': 60, 'putme_weight': 30,
            'putme_max': 100, 'olevel_weight': 5, 'min_jamb': 180, 'olevel_count': 5, 'sitting_bonus': 0,
            'pt_A1': 6, 'pt_B2': 5, 'pt_B3': 4, 'pt_C4': 3, 'pt_C5': 2, 'pt_C6': 1, 'session': '2026/2027', 'confirmed': '1'}
    r = auth_client.post('/settings/admission-formulas', data=form, follow_redirects=True).get_data(as_text=True)
    assert 'add up to 95' in r
    form['olevel_weight'] = 10
    auth_client.post('/settings/admission-formulas', data=form)
    auth_client.post('/settings/admission-formulas', data={'_csrf_token': tok, 'action': 'cutoff', 'u': uid,
                                                           'course_id': aspirant['course'], 'aggregate': '68.5'})
    with app.app_context():
        f = AdmissionFormula.query.filter_by(university_id=uid).first()
        assert (f.jamb_weight, f.putme_weight, f.olevel_weight, f.min_jamb, f.confirmed) == (60, 30, 10, 180, True)
        assert AdmissionCutoff.query.filter_by(university_id=uid, course_id=aspirant['course']).first().aggregate == 68.5


def test_student_page_app_and_teacher_list(app, client, auth_client, aspirant):
    c = app.test_client()
    _portal_login(c, aspirant['student'])
    page = c.get('/exam/mock-jamb/study/admission').get_data(as_text=True)
    assert 'My admission target' in page and '1st choice' in page and '2nd choice' in page
    assert 'Your JAMB result: 280' in page and 'Borderline' in page and 'not yet confirmed' in page
    j = c.get('/exam/mock-jamb/study/admission?json=1&putme=90').get_json()
    assert j['putme_pct'] == 90 and j['choices'][0]['label'] == 'safe'     # 35 + 27 + 17.2 = 79.2
    tried = c.get('/exam/mock-jamb/study/admission?json=1&university_id=%d&course_id=%d'
                  % (aspirant['unis']['UNIBEN'], aspirant['course'])).get_json()['tried']
    assert tried['university'] == 'University of Benin'
    assert 'Admission target' in c.get('/exam/mock-jamb/study').get_data(as_text=True)

    tok = client.post('/api/v1/auth/login', json={'student_id': aspirant['student'], 'password': 'pass123'}).get_json()['token']
    a = client.get('/api/v1/study/admission?options=1', headers={'Authorization': 'Bearer ' + tok}).get_json()
    assert a['choices'][0]['aggregate'] == pytest.approx(70.2) and a['universities'][0]['formula']
    assert any(x['id'] == aspirant['course'] for x in a['courses'])

    t = auth_client.get('/mock-jamb/admission-targets')
    assert t.status_code == 200 and 'Admission targets' in t.get_data(as_text=True)
    js = auth_client.get('/mock-jamb/admission-targets?json=1').get_json()
    assert set(js['counts']) == {'safe', 'borderline', 'risky', 'none'}


def test_staff_app_opens_admission_targets(app, client, aspirant, school):
    from tests.test_api_v1_staff_site import _hdr
    h = _hdr(client, 'sapp_admin')
    r = client.get('/api/v1/staff/site/mock-jamb/admission-targets', headers=h)
    assert r.status_code == 200, r.get_data(as_text=True)[:300]
    assert 'rows' in r.get_json() and 'counts' in r.get_json()


def test_delsu_is_jamb_and_olevel_and_old_preset_moves(app, aspirant):
    from models import db, Student, University, Course, AdmissionFormula
    from utils import admission_calc as ac
    with app.app_context():
        u = University.query.filter_by(abbreviation='DELSU').first()
        if u is None:
            u = University(name='Delta State University, Abraka', abbreviation='DELSU', is_active=True)
            db.session.add(u); db.session.commit()
        AdmissionFormula.query.filter_by(university_id=u.id).delete()
        # the old 50/50 starting formula, untouched by the admin
        db.session.add(AdmissionFormula(university_id=u.id, jamb_weight=50, putme_weight=50, putme_max=100,
                                        olevel_weight=0, min_jamb=160, confirmed=False))
        db.session.commit()
        ac.ensure_presets()
        f = AdmissionFormula.query.filter_by(university_id=u.id).first()
        assert (f.jamb_weight, f.putme_weight, f.olevel_weight) == (70, 0, 30)
        st = db.session.get(Student, aspirant['sid'])
        t = ac.target(st, u, db.session.get(Course, aspirant['course']))
        # JAMB 280 → 49; O'level B2 5 + A1 6 + B3 4 + C4 3 + B2 5 = 23 of 30 → 23
        assert t['parts']['jamb'] == 49.0 and t['parts']['olevel'] == 23.0 and t['putme_used'] is None
        assert t['aggregate'] == 72.0 and t['need_putme'] is None
        # an admin's own change is never replaced
        f.jamb_weight, f.olevel_weight, f.putme_weight = 50, 0, 50
        f.confirmed = True
        db.session.commit()
        ac.ensure_presets()
        assert AdmissionFormula.query.filter_by(university_id=u.id).first().putme_weight == 50
