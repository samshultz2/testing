"""Offline score entry for the staff app: the score sheets a teacher may fill
in, syncing scores typed with no connection, and the website's rules
(maximums, publication lock, enter-only teachers, most recent edit wins)."""
import calendar
from datetime import timedelta

from tests.test_api_v1_staff import _login, school  # noqa: F401  (fixture)


def _hdr(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}


def _ms(dt):
    return calendar.timegm(dt.timetuple()) * 1000


def test_offline_score_sheets_sync_and_rules(client, school, app):
    from models import (db, AssessmentType, ClassArmAssignment, ClassSubject, Notification, StudentScore,
                        Subject, Teacher, TeacherSubjectAssignment, Term, User)
    from utils import timeutil
    with app.app_context():
        caa = db.session.get(ClassArmAssignment, school['mine'])
        subj = Subject.query.filter_by(name='Offline Physics').first()
        if subj is None:
            subj = Subject(name='Offline Physics', short_name='OPHY', is_active=True)
            db.session.add(subj); db.session.flush()
        cs = ClassSubject.query.filter_by(subject_id=subj.id, class_id=caa.class_id, term_id=school['term']).first()
        if cs is None:
            cs = ClassSubject(subject_id=subj.id, class_id=caa.class_id, term_id=school['term'], is_active=True)
            db.session.add(cs); db.session.flush()
        tu = User.query.filter_by(username='sapp_teacher').first()
        t = Teacher.query.filter_by(user_id=tu.id).first()
        t.can_enter_results, t.can_edit_results = True, True
        if not TeacherSubjectAssignment.query.filter_by(teacher_id=t.id, subject_id=subj.id,
                                                        class_arm_assignment_id=caa.id).first():
            db.session.add(TeacherSubjectAssignment(teacher_id=t.id, subject_id=subj.id,
                                                    class_arm_assignment_id=caa.id, is_active=True))
        if not AssessmentType.query.filter_by(is_active=True).first():
            db.session.add(AssessmentType(name='1st CA', short_name='CA1', max_score=20, order=1, is_active=True))
        db.session.commit()
        cs_id, aid, kid, teacher_uid, subj_id = cs.id, caa.id, school['kid'], tu.id, subj.id
        StudentScore.query.filter_by(class_subject_id=cs_id).delete()
        db.session.commit()
        notes_before = Notification.query.filter_by(user_id=teacher_uid).count()
    t, a = _hdr(client, 'sapp_teacher'), _hdr(client, 'sapp_admin')
    try:
        meta = client.get('/api/v1/staff/offline/scores', headers=t).get_json()
        sheet = next(s for s in meta['sheets'] if s['class_subject_id'] == cs_id)
        assert sheet["mine"] is True                                           # their subject: kept offline by itself
        assert sheet['assignment_id'] == aid and sheet['subject'] == 'Offline Physics' and sheet['may_edit']
        assert all(s['assignment_id'] == aid for s in meta['sheets'])          # only the teacher's class
        col = sheet['columns'][0]
        assert client.get('/api/v1/staff/offline/scores', headers=_hdr(client, 'sapp_clerk')).status_code == 403
        doc = client.get(f'/api/v1/staff/offline/scores/sheet/{aid}/{cs_id}', headers=t).get_json()
        same = client.get(f'/api/v1/staff/offline/scores/sheet/{aid}/{cs_id}?v={doc["v"]}', headers=t).get_json()
        assert same['same'] is True and same['v'] == doc['v']                  # unchanged: a few bytes
        assert kid in [s['id'] for s in doc['students']] and doc['scores'] == {}
        assert client.get(f'/api/v1/staff/offline/scores/sheet/{school["other"]}/{cs_id}', headers=t).status_code == 403

        def sync(h, at, score, **extra):
            ch = {'assignment_id': aid, 'class_subject_id': cs_id, 'assessment_type_id': col['id'],
                  'student_id': kid, 'score': score, 'at': at}
            ch.update(extra)
            return client.post('/api/v1/staff/offline/scores/sync', headers=h, json={
                'sent_at': _ms(timeutil.now()), 'changes': [ch]}).get_json()

        now = timeutil.now()
        r = sync(t, _ms(now) - 60_000, 2)
        assert r['applied'] == 1 and not r['kept'] and not r['rejected'], r
        doc = client.get(f'/api/v1/staff/offline/scores/sheet/{aid}/{cs_id}', headers=t).get_json()
        assert doc['scores'][str(kid)][str(col['id'])][0] == 2
        # over the column's maximum, another class's sheet, a stranger
        assert 'range' in sync(t, _ms(now), col['max'] + 1)['rejected'][0]['reason']
        assert sync(t, _ms(now), 1, assignment_id=school['other'])['rejected']
        assert 'no longer' in sync(t, _ms(now), 1, student_id=school['other_kid'])['rejected'][0]['reason']
        # an older edit from another phone doesn't replace the newer one
        r = sync(a, _ms(now) - 3_600_000, 4)
        assert r['applied'] == 0 and r['kept'][0]['score'] == 2 and r['kept'][0]['by'] == 'Sapp_Teacher'
        # a newer one does, and the teacher is told
        r = sync(a, _ms(timeutil.now()), 4)
        assert r['applied'] == 1
        with app.app_context():
            row = StudentScore.query.filter_by(class_subject_id=cs_id, student_id=kid).first()
            assert row.score == 4 and row.marked_by == 'Sapp_Admin'
            n = Notification.query.filter_by(user_id=teacher_uid).order_by(Notification.id.desc()).first()
            assert Notification.query.filter_by(user_id=teacher_uid).count() == notes_before + 1
            assert 'replacing yours' in n.body and n.url.startswith('/scores?')
            # an enter-only teacher can add scores but not change saved ones
            Teacher.query.filter_by(user_id=teacher_uid).first().can_edit_results = False
            db.session.commit()
        later = _ms(timeutil.now()) + 1000
        assert 'not change' in sync(t, later, 1)['rejected'][0]['reason']
        # clearing a score deletes it (by someone who may edit)
        assert sync(a, later, None)['applied'] == 1
        with app.app_context():
            assert StudentScore.query.filter_by(class_subject_id=cs_id, student_id=kid).first() is None
            # published results are locked for teachers
            term = db.session.get(Term, school['term'])
            term.results_published = True
            db.session.commit()
        assert 'published' in sync(t, _ms(timeutil.now()), 1)['rejected'][0]['reason']
    finally:
        with app.app_context():
            term = db.session.get(Term, school['term'])
            term.results_published = False
            StudentScore.query.filter_by(class_subject_id=cs_id).delete()
            Notification.query.filter(Notification.user_id == teacher_uid,
                                      Notification.title == 'Scores changed').delete()
            tt = Teacher.query.filter_by(user_id=teacher_uid).first()
            tt.can_enter_results, tt.can_edit_results = False, False
            TeacherSubjectAssignment.query.filter_by(teacher_id=tt.id, subject_id=subj_id).delete()
            db.session.commit()
