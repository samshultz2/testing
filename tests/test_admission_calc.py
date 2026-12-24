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
        # UNILAG: JAMB ÷ 8 + PUTME (40 questions) × 0.75 + O'level points (A1=4 … C6=2), out of 100
        t = ac.target(st, lag, med, putme=28)
        f = t['formula']
        assert f['summary'] == "JAMB 50% + PUTME 30% + O'level 20%" and not f['confirmed'] and f['scale'] == 100
        assert f['text'] == "JAMB ÷ 8 + PUTME × 0.75 (out of 40) + O'level points"
        # English B2, Maths A1, then Biology B3, Chemistry C4, Physics B2 (the course's subjects, not Economics A1)
        assert [s['subject'] for s in t['olevel']['subjects']] == ['English Language', 'Mathematics', 'Biology', 'Chemistry', 'Physics']
        assert t['olevel']['points'] == pytest.approx(3.6 + 4 + 3.2 + 2.8 + 3.6)
        assert t['parts'] == {'jamb': 35.0, 'putme': 21.0, 'olevel': pytest.approx(17.2)}
        assert t['aggregate'] == pytest.approx(73.2) and t['cutoff'] == {'aggregate': 75.0, 'estimated': False,
                                                                       'session': '2025/2026', 'jamb': t['cutoff']['jamb']}
        assert t['label'] == 'borderline' and t['eligible']
        assert t['need_putme'] == 31 and t['safe_putme'] == 35       # (75 - 35 - 17.2) / 0.75 = 30.4 of 40
        assert t['need_jamb'] == 295                                  # with 28 in PUTME
        assert any('Chemistry' in x for x in t['tips'])
        assert ac.target(st, lag, med, putme_pct=90)['putme_used'] == 36
        # UNIBEN: JAMB ÷ 8 + PUTME ÷ 2, cut-off estimated from the JAMB cut-off
        t2 = ac.target(st, ben, med, putme=70)
        assert t2['aggregate'] == 70.0 and t2['cutoff']['estimated'] and t2['formula']['text'] == 'JAMB ÷ 8 + PUTME ÷ 2'
        assert t2['olevel']['part'] == 0
        # below the minimum JAMB or missing a subject: Risky with the reason
        t3 = ac.target(st, ben, med, putme=100, jamb=190)
        assert t3['label'] == 'risky' and 'JAMB 200 and above' in t3['reasons'][0]
        st.jamb_subjects = 'English Language,Biology,Chemistry,Mathematics'
        t4 = ac.target(st, lag, med, putme=40)
        assert not t4['eligible'] and 'Physics' in t4['reasons'][0]


def _uni(abbr, name):
    from models import db, University, AdmissionFormula
    from utils import admission_calc as ac
    u = University.query.filter_by(abbreviation=abbr).first()
    if u is None:
        u = University(name=name, abbreviation=abbr, is_active=True)
        db.session.add(u); db.session.commit()
    AdmissionFormula.query.filter_by(university_id=u.id).delete(); db.session.commit()
    ac.ensure_presets()
    return u


def test_unn_and_unizik_score_the_four_utme_subjects_out_of_400(app, aspirant):
    from models import db, Student, Course
    from utils import admission_calc as ac
    with app.app_context():
        st = db.session.get(Student, aspirant['sid'])
        med = db.session.get(Course, aspirant['course'])
        # UNN: 0.9 × JAMB + 0.1 × (O'level points of the 4 UTME subjects + 40 for one sitting)
        t = ac.target(st, _uni('UNN', 'University of Nigeria, Nsukka'), med)
        assert [s['subject'] for s in t['olevel']['subjects']] == ['English Language', 'Biology', 'Chemistry', 'Physics']
        assert t['olevel']['points'] == 80 + 70 + 60 + 80 + 40          # B2 B3 C4 B2, one sitting
        assert t['parts'] == {'jamb': 252.0, 'putme': 0, 'olevel': 33.0} and t['aggregate'] == 285.0
        assert t['scale'] == 400 and t['margin'] == 12 and t['putme_used'] is None and t['need_putme'] is None
        assert t['formula']['text'] == "JAMB × 0.9 + (O'level points + bonus) × 0.1"
        assert t['cutoff']['estimated']                                  # on the 400 scale, from the JAMB cut-off
        assert any('adds 1' in x for x in t['tips'])                     # C4 → B3 is +10 points × 0.1
        # UNIZIK: 0.7 × JAMB + 0.3 × (O'level points + 10 for one sitting), C5 = 55, C6 = 50
        t = ac.target(st, _uni('UNIZIK', 'Nnamdi Azikiwe University'), med)
        assert t['olevel']['points'] == 80 + 70 + 60 + 80 + 10 and t['parts']['olevel'] == pytest.approx(90)
        assert t['parts']['jamb'] == 196.0 and t['aggregate'] == pytest.approx(286) and t['scale'] == 391
        # a UTME subject without an O'level grade scores 0, and there's no one-sitting bonus
        from models import WAECResult
        WAECResult.query.filter_by(student_id=st.id, subject='Physics').delete(); db.session.commit()
        t = ac.target(st, _uni('UNN', 'University of Nigeria, Nsukka'), med)
        assert t['olevel']['points'] == 80 + 70 + 60 and t['olevel']['subjects'][-1]['grade'] == '—'


def test_private_and_jamb_only_institutions(app, aspirant):
    from models import db, Student, Course
    from utils import admission_calc as ac
    with app.app_context():
        st = db.session.get(Student, aspirant['sid'])
        med = db.session.get(Course, aspirant['course'])
        for abbr, name in (('BIU', 'Benson Idahosa University'), ('IUO', 'Igbinedion University, Okada')):
            t = ac.target(st, _uni(abbr, name), med)
            assert t['formula']['text'] == 'JAMB ÷ 4' and t['aggregate'] == 70.0 and t['need_putme'] is None
        # LASU: JAMB ÷ 8 + O'level points (5 subjects for the course, A1=10 … C6=5)
        t = ac.target(st, _uni('LASU', 'Lagos State University'), med)
        assert t['olevel']['points'] == 9 + 10 + 8 + 7 + 9 and t['aggregate'] == 35 + 43 and t['scale'] == 100
        t = ac.target(st, _uni('UNIABUJA', 'University of Abuja'), med, putme=70)
        assert t['formula']['text'] == 'JAMB ÷ 8 + PUTME ÷ 2' and t['aggregate'] == 70.0
        assert ac.parse_num('÷ 8') == 0.125 and ac.parse_num('1/8') == 0.125 and ac.parse_num('0.9') == 0.9
        assert ac.mult_input(0.125) == '÷ 8' and ac.mult_input(0.3) == '0.3' and ac.mult_input(0) == '0'


def test_admin_sets_a_formula_and_cutoff(app, auth_client, aspirant):
    from models import db, AdmissionFormula, AdmissionCutoff
    uid = aspirant['unis']['UNIBEN']
    page = auth_client.get('/settings/admission-formulas?u=%d' % uid).get_data(as_text=True)
    assert 'Admission formulas' in page and 'University of Benin' in page and 'Not confirmed' in page
    assert 'value="÷ 8"' in page and 'value="÷ 2"' in page
    tok = re.search(r'name="_csrf_token" value="([^"]+)"', page).group(1)
    form = {'_csrf_token': tok, 'action': 'save', 'university_id': uid, 'u': uid, 'jamb_mult': 'abc', 'putme_mult': '0',
            'putme_max': 100, 'olevel_mult': '0.1', 'min_jamb': 180, 'olevel_count': 4, 'sitting_bonus': 40,
            'olevel_rule': 'jamb', 'pt_A1': 90, 'pt_B2': 80, 'pt_B3': 70, 'pt_C4': 60, 'pt_C5': 50, 'pt_C6': 40,
            'session': '2026/2027', 'confirmed': '1'}
    r = auth_client.post('/settings/admission-formulas', data=form, follow_redirects=True).get_data(as_text=True)
    assert 'Check the value for JAMB multiplier' in r
    form['jamb_mult'] = '0.9'
    r = auth_client.post('/settings/admission-formulas', data=form, follow_redirects=True).get_data(as_text=True)
    assert 'out of 400' in r
    auth_client.post('/settings/admission-formulas', data={'_csrf_token': tok, 'action': 'cutoff', 'u': uid,
                                                           'course_id': aspirant['course'], 'aggregate': '298.4'})
    with app.app_context():
        f = AdmissionFormula.query.filter_by(university_id=uid).first()
        assert (f.jamb_mult, f.putme_mult, f.olevel_mult, f.olevel_rule, f.min_jamb, f.confirmed) == (0.9, 0, 0.1, 'jamb', 180, True)
        assert (f.jamb_weight, f.olevel_weight) == (90, 10)
        assert AdmissionCutoff.query.filter_by(university_id=uid, course_id=aspirant['course']).first().aggregate == 298.4


def test_student_page_app_and_teacher_list(app, client, auth_client, aspirant):
    c = app.test_client()
    _portal_login(c, aspirant['student'])
    page = c.get('/exam/mock-jamb/study/admission').get_data(as_text=True)
    assert 'My admission target' in page and '1st choice' in page and '2nd choice' in page
    assert 'Your JAMB result: 280' in page and 'Borderline' in page and 'not yet confirmed' in page
    j = c.get('/exam/mock-jamb/study/admission?json=1&putme=90').get_json()
    assert j['putme_pct'] == 90 and j['choices'][0]['label'] == 'safe'     # 35 + 27 + 17.2 = 79.2
    # only the choices on the student's profile: no other institutions or courses to try
    assert 'Try another' not in page and 'name="university_id"' not in page
    from models import University
    with app.app_context():
        other = University.query.filter(~University.id.in_(list(aspirant['unis'].values()))).first()
    if other is not None:
        assert other.name not in page
        j2 = c.get('/exam/mock-jamb/study/admission?json=1&university_id=%d&course_id=%d'
                   % (other.id, aspirant['course'])).get_json()
        assert j2['tried'] is None and [x['university_id'] for x in j2['choices']] == [aspirant['unis']['UNILAG'], aspirant['unis']['UNIBEN']]
    assert 'Admission target' in c.get('/exam/mock-jamb/study').get_data(as_text=True)

    tok = client.post('/api/v1/auth/login', json={'student_id': aspirant['student'], 'password': 'pass123'}).get_json()['token']
    a = client.get('/api/v1/study/admission?options=1', headers={'Authorization': 'Bearer ' + tok}).get_json()
    assert a['choices'][0]['aggregate'] == pytest.approx(70.2) and len(a['choices']) == 2
    assert 'universities' not in a and 'courses' not in a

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


def test_delsu_and_old_presets_move_but_admin_edits_stay(app, aspirant):
    from models import db, Student, University, Course, AdmissionFormula
    from utils import admission_calc as ac
    with app.app_context():
        u = University.query.filter_by(abbreviation='DELSU').first()
        if u is None:
            u = University(name='Delta State University, Abraka', abbreviation='DELSU', is_active=True)
            db.session.add(u); db.session.commit()
        lag = aspirant['unis']['UNILAG']
        AdmissionFormula.query.filter(AdmissionFormula.university_id.in_([u.id, lag])).delete()
        # the old 50/50 DELSU starting formula, untouched by the admin, and an edited UNILAG one
        db.session.add(AdmissionFormula(university_id=u.id, jamb_weight=50, putme_weight=50, putme_max=100,
                                        olevel_weight=0, min_jamb=160, confirmed=False))
        db.session.add(AdmissionFormula(university_id=lag, jamb_weight=60, putme_weight=40, putme_max=100,
                                        olevel_weight=0, min_jamb=200, confirmed=False))
        db.session.commit()
        ac.ensure_presets()
        f = AdmissionFormula.query.filter_by(university_id=u.id).first()
        assert f.jamb_mult == 0.175 and f.olevel_mult == 1 and (f.jamb_weight, f.putme_weight, f.olevel_weight) == (70, 0, 30)
        st = db.session.get(Student, aspirant['sid'])
        med = db.session.get(Course, aspirant['course'])
        t = ac.target(st, u, med)
        # JAMB 280 × 70/400 = 49; O'level B2 5 + A1 6 + B3 4 + C4 3 + B2 5 = 23 of 30
        assert t['parts']['jamb'] == 49.0 and t['parts']['olevel'] == 23.0 and t['putme_used'] is None
        assert t['aggregate'] == 72.0 and t['need_putme'] is None and t['scale'] == 100
        # the edited (60/40) formula is kept and still worked out from its weights
        g = AdmissionFormula.query.filter_by(university_id=lag).first()
        assert g.jamb_mult is None and g.jamb_weight == 60
        t = ac.target(st, db.session.get(University, lag), med, putme=50)
        assert t['aggregate'] == 42 + 20 and t['formula']['summary'] == 'JAMB 60% + PUTME 40%'



def test_exam_report_aspiration_shows_target_current_aggregate_and_gap(app, auth_client, aspirant):
    sid = aspirant['sid']
    page = auth_client.get('/results/student/%d/report' % sid).get_data(as_text=True)
    assert 'Current aggregate' in page and 'Target (safe)' in page and 'Below the target' in page
    assert '1st choice: Medicine' in page and '2nd choice: Medicine' in page


def test_staff_app_exam_report_has_the_admission_aggregate(app, client, aspirant, school):
    from tests.test_api_v1_staff_site import _hdr
    r = client.get('/api/v1/staff/site/results/student/%d/report' % aspirant['sid'], headers=_hdr(client, 'sapp_admin'))
    assert r.status_code == 200, r.get_data(as_text=True)[:300]
    t = r.get_json()['admission_target']['choices'][0]     # UNILAG at 60% PUTME: 35 + 18 + 17.2 = 70.2; target 78
    assert t['aggregate'] == pytest.approx(70.2) and t['target'] == 78.0 and t['to_target'] == pytest.approx(-7.8)


def test_student_profile_has_the_admission_aggregate(app, auth_client, aspirant):
    j = auth_client.get('/api/students/%d' % aspirant['sid']).get_json()
    t = j['admission_target']['choices'][0]     # UNILAG at 60% PUTME: 70.2 against a target of 78
    assert t['aggregate'] == pytest.approx(70.2) and t['target'] == 78.0 and t['to_target'] == pytest.approx(-7.8)
    assert j['admission_target']['report_url'].endswith('/report#aspiration')
    page = auth_client.get('/students/%d' % aspirant['sid']).get_data(as_text=True)
    assert '"admission_target"' in page


def test_mock_results_until_real_ones_arrive_then_the_real_ones(app, aspirant, monkeypatch):
    """No real JAMB/WAEC: the Mock JAMB prediction and the latest Mock WAEC
    grades (from an earlier session if this one has none). Real results take
    over as soon as they're recorded."""
    import datetime
    from models import db, Student, JAMBResult, WAECResult, AcademicSession
    from models.mock_waec import MockWAECExam, MockWAECResult
    from models.mock_jamb import MockJAMBAnalytics
    from utils import admission_calc as ac
    with app.app_context():
        st = Student.query.get(aspirant['sid'])
        JAMBResult.query.filter_by(student_id=st.id).delete()
        WAECResult.query.filter_by(student_id=st.id).delete()
        tag = uuid.uuid4().hex[:4]
        old, now = AcademicSession(name='AT old %s' % tag), AcademicSession(name='AT now %s' % tag)
        db.session.add_all([old, now]); db.session.flush()
        for n, grade in ((1, 'C6'), (2, 'B2')):      # the later mock is the one used
            e = MockWAECExam(name='AT mock %d %s' % (n, tag), exam_number=n, session_id=old.id,
                             exam_date=datetime.date(2025, n, 1))
            db.session.add(e); db.session.flush()
            for subj in ('English Language', 'Mathematics', 'Biology', 'Chemistry', 'Physics'):
                db.session.add(MockWAECResult(student_id=st.id, mock_exam_id=e.id, subject=subj, grade=grade))
        db.session.commit()
        monkeypatch.setattr(MockJAMBAnalytics, 'predict_real_jamb',
                            staticmethod(lambda sid, ses: {'predicted_score': 250, 'confidence_level': 70}))

        j = ac.jamb_score(st, now.id)
        g, src = ac.olevel_grades(st, now.id)
        assert j['source'] == 'mock' and j['score'] == 250 and 'Mock JAMB' in j['label']
        assert src == 'mock' and g['Physics'][0] == 'B2'
        mock_agg = ac.student_view(st, {}, now.id)['choices'][0]['aggregate']

        db.session.add(JAMBResult(student_id=st.id, exam_year=2026, total_score=300))
        for subj in ('English Language', 'Mathematics', 'Biology', 'Chemistry', 'Physics'):
            db.session.add(WAECResult(student_id=st.id, exam_year=2026, subject=subj, grade='A1'))
        db.session.commit()
        j = ac.jamb_score(st, now.id)
        g, src = ac.olevel_grades(st, now.id)
        assert j['source'] == 'actual' and j['score'] == 300
        assert src == 'actual' and g['Physics'][0] == 'A1'
        v = ac.student_view(st, {}, now.id)
        assert v['olevel_source'] == 'actual' and v['choices'][0]['aggregate'] > mock_agg


def _practice(st, good_before, good_recent, n=40):
    """n answers more than 4 weeks ago and n in the last 4 weeks, with the
    given share right, in a JAMB subject of the student's."""
    import datetime
    from models import db, Subject, StudyAnswer
    from models.mock_jamb import MockJAMBQuestion
    s = Subject.query.filter_by(name='Biology').first() or Subject(name='Biology')
    db.session.add(s); db.session.flush()
    q = MockJAMBQuestion(mock_exam_id=None, subject_id=s.id, question_text='Q %s' % uuid.uuid4().hex[:5])
    db.session.add(q); db.session.flush()
    now = datetime.datetime.now()
    for i in range(n):
        db.session.add(StudyAnswer(student_id=st.id, question_id=q.id, subject_id=s.id, selected='A', mode='practice',
                                   is_correct=i < n * good_before, created_at=now - datetime.timedelta(days=60, minutes=i)))
        db.session.add(StudyAnswer(student_id=st.id, question_id=q.id, subject_id=s.id, selected='A', mode='practice',
                                   is_correct=i < n * good_recent, created_at=now - datetime.timedelta(days=3, minutes=i)))
    db.session.commit()
    return s.id


def test_mock_jamb_is_blended_with_practice_and_its_recent_change(app, aspirant, monkeypatch):
    from models import db, Student, JAMBResult
    from utils import admission_calc as ac, study
    with app.app_context():
        st = Student.query.get(aspirant['sid'])
        JAMBResult.query.filter_by(student_id=st.id).delete(); db.session.commit()
        sid = _practice(st, 0.5, 0.65)                # accuracy 50% → 65% in the last 4 weeks
        monkeypatch.setattr(study, 'daily_subjects', lambda s: [{'id': sid, 'name': 'Biology'}])
        t = ac.practice_trend(st)
        assert t['before'] == 50 and t['recent'] == 65 and t['points'] == 25     # 15 points × 2, capped at 25

        mock = {'source': 'mock', 'score': 240}
        monkeypatch.setattr(study, 'latest_mock', lambda s: None)
        monkeypatch.setattr(study, 'projection', lambda s, with_mock=True:
                            {'ready': True, 'out_of': 400, 'total': 255, 'answered': 80})
        j = ac.jamb_score(st, None, _mock=mock)
        # practice 255 + 25 = 280, counting 30% (80 answers): 0.7×240 + 0.3×280 = 252
        assert j['source'] == 'mock' and j['score'] == 252
        assert j['parts'] == {'mock': 240, 'practice': 280, 'practice_weight': 30, 'trend': t}
        assert 'Mock JAMB 240 and practice tests 280' in j['detail'] and 'up from 50% to 65%' in j['detail']

        # slipping practice pulls it down
        from models import StudyAnswer
        StudyAnswer.query.filter_by(student_id=st.id).delete(); db.session.commit()
        _practice(st, 0.6, 0.5)
        j2 = ac.jamb_score(st, None, _mock=mock)
        assert j2['parts']['trend']['points'] == -20 and j2['score'] == round(0.7 * 240 + 0.3 * 235)

        # a real JAMB result replaces all of it
        db.session.add(JAMBResult(student_id=st.id, exam_year=2026, total_score=290)); db.session.commit()
        assert ac.jamb_score(st, None)['score'] == 290 and ac.jamb_score(st, None)['source'] == 'actual'
        StudyAnswer.query.filter_by(student_id=st.id).delete(); db.session.commit()


def test_aspiration_uses_the_blend_without_touching_real_or_mock_scores(app, aspirant, monkeypatch):
    from models import db, Student, JAMBResult, StudyAnswer
    from models.mock_jamb import MockJAMBAnalytics, MockJAMBResult
    from utils import exam_insights as ei, study
    from utils.aspiration import course_eligibility, recommend_courses
    with app.app_context():
        st = Student.query.get(aspirant['sid'])
        JAMBResult.query.filter_by(student_id=st.id).delete(); db.session.commit()
        sid = _practice(st, 0.5, 0.65)
        monkeypatch.setattr(study, 'daily_subjects', lambda s: [{'id': sid, 'name': 'Biology'}])
        monkeypatch.setattr(study, 'latest_mock', lambda s: None)
        monkeypatch.setattr(study, 'projection', lambda s, with_mock=True:
                            {'ready': True, 'out_of': 400, 'total': 255, 'answered': 80})
        monkeypatch.setattr(MockJAMBAnalytics, 'predict_real_jamb',
                            staticmethod(lambda s, ses: {'predicted_score': 240, 'confidence_level': 70}))
        mock_rows = MockJAMBResult.query.filter_by(student_id=st.id).count()

        e = course_eligibility(st, 1)
        assert e['projected'] == 252 and e['projected_source'] == 'mock'          # 0.7×240 + 0.3×280
        assert 'Mock JAMB 240 and practice tests 280' in e['projected_detail']
        assert recommend_courses(st, 1) is not None
        # the Mock JAMB prediction itself and the stored records are unchanged
        assert ei.projected_jamb(st, 1)['score'] == 240
        assert JAMBResult.query.filter_by(student_id=st.id).count() == 0
        assert MockJAMBResult.query.filter_by(student_id=st.id).count() == mock_rows

        # a real JAMB result is used exactly as recorded, with no blend
        db.session.add(JAMBResult(student_id=st.id, exam_year=2026, total_score=290)); db.session.commit()
        e = course_eligibility(st, 1)
        assert e['projected'] == 290 and e['projected_source'] == 'actual' and e['projected_detail'] == ''
        assert [r.total_score for r in JAMBResult.query.filter_by(student_id=st.id)] == [290]
        StudyAnswer.query.filter_by(student_id=st.id).delete(); db.session.commit()


def test_app_home_has_the_admission_target_card(app, client, aspirant):
    tok = client.post('/api/v1/auth/login', json={'student_id': aspirant['student'], 'password': 'pass123'}).get_json()['token']
    h = client.get('/api/v1/home', headers={'Authorization': 'Bearer ' + tok}).get_json()
    adm = h['admission']
    assert [c['head'] for c in adm['choices']] == ['1st choice', '2nd choice']
    first = adm['choices'][0]
    assert first['abbreviation'] == 'UNILAG' and first['aggregate'] == pytest.approx(70.2)
    assert first['target'] > 75 and first['to_target'] == pytest.approx(first['aggregate'] - first['target'])
    assert first['label'] in ('safe', 'borderline', 'risky') and first['label_text']
    assert adm['jamb']['score'] == 280
    # only the summary: no formula working or grades on Home
    assert 'formula' not in first and 'olevel' not in first


def test_app_home_has_no_admission_card_without_choices(app, client, aspirant):
    from models import db, Student
    with app.app_context():
        st = db.session.get(Student, aspirant['sid'])
        st.target_university_id = st.target_course_id = st.target2_university_id = st.target2_course_id = None
        db.session.commit()
    tok = client.post('/api/v1/auth/login', json={'student_id': aspirant['student'], 'password': 'pass123'}).get_json()['token']
    assert client.get('/api/v1/home', headers={'Authorization': 'Bearer ' + tok}).get_json()['admission'] is None
