"""The students a staff member can see, kept on the phone for offline use.

One compact download (names, class, contacts and the basics of a profile),
scoped exactly like the website's students list. The phone keeps it in its
encrypted store and wipes it on sign-out. ``?v=`` is the version the phone
already holds: when nothing changed the answer is a few bytes.
"""
import hashlib
import json

from flask import jsonify, request

from routes.api_v1 import api_error, api_v1_bp
from routes.api_v1.staff import allowed, staff_required

MAX_STUDENTS = 6000          # past this the phone keeps only what it opens


def _directory():
    from models import ClassArmAssignment, ParentContact, StudentEnrollment, db
    from routes.main import _can_medical, _students_query
    from utils.helpers import get_active_term
    from sqlalchemy.orm import joinedload
    rows = _students_query().order_by(None).limit(MAX_STUDENTS + 1).all()
    capped = len(rows) > MAX_STUDENTS
    rows = rows[:MAX_STUDENTS]
    ids = [s.id for s in rows]
    term = get_active_term()
    place = {}
    if term and ids:
        for i in range(0, len(ids), 900):
            for e in (StudentEnrollment.query.join(ClassArmAssignment)
                      .filter(StudentEnrollment.student_id.in_(ids[i:i + 900]),
                              ClassArmAssignment.term_id == term.id)
                      .options(joinedload(StudentEnrollment.class_arm_assignment)
                               .joinedload(ClassArmAssignment.school_class),
                               joinedload(StudentEnrollment.class_arm_assignment)
                               .joinedload(ClassArmAssignment.arm))
                      .order_by(StudentEnrollment.is_active.desc(), StudentEnrollment.enrolled_at.desc(),
                                StudentEnrollment.id.desc()).all()):
                if e.student_id in place:
                    continue
                a = e.class_arm_assignment
                place[e.student_id] = {
                    'name': a.display_name, 'class_id': a.class_id, 'arm_id': a.arm_id,
                    'class': a.school_class.name if a.school_class else '',
                    'arm': a.arm.name if a.arm and not getattr(a.arm, 'is_default', False) else '',
                    'term': term.name,
                }
    contacts = {}
    for i in range(0, len(ids), 900):
        for c in (ParentContact.query.filter(ParentContact.student_id.in_(ids[i:i + 900]))
                  .order_by(ParentContact.is_primary.desc(), ParentContact.id).all()):
            contacts.setdefault(c.student_id, []).append(
                {'name': c.name or '', 'phone_number': c.phone_number, 'relationship': c.relationship or '',
                 'is_primary': bool(c.is_primary)})
    photos = {}
    try:
        from utils import student_photo
        vers = student_photo.versions(ids) if ids else {}
        photos = {sid: student_photo.src(sid, v) for sid, v in vers.items()}
    except Exception:
        db.session.rollback()
    medical = _can_medical()
    out = []
    for s in rows:
        p = place.get(s.id) or {}
        row = {
            'id': s.id, 'student_id': s.student_id, 'name': s.full_name,
            'first_name': s.first_name, 'middle_name': s.middle_name or '', 'surname': s.surname,
            'gender': s.gender, 'dob': s.date_of_birth.strftime('%d %b %Y') if s.date_of_birth else '',
            'age': s.age, 'religion': s.religion or '', 'stream': s.stream or '',
            'house': s.house or '', 'boarding': s.boarding_status or '',
            'address': s.home_address or '', 'graduated': bool(s.is_graduated),
            'class': p.get('name') or '', 'class_id': p.get('class_id'), 'arm_id': p.get('arm_id'),
            'class_only': p.get('class') or '', 'arm': p.get('arm') or '', 'term': p.get('term') or '',
            'photo': photos.get(s.id, ''), 'contacts': contacts.get(s.id, []),
        }
        if medical:
            row['medical'] = {'blood_group': s.blood_group or '', 'genotype': s.genotype or '',
                              'allergies': s.allergies or '', 'conditions': s.medical_conditions or ''}
        out.append(row)
    out.sort(key=lambda r: ((r['surname'] or '').lower(), (r['first_name'] or '').lower()))
    return out, capped


@api_v1_bp.route('/staff/offline/students')
@staff_required
def staff_offline_students():
    """Every student this person may see, for the offline list and profiles."""
    if not allowed('main.api_students'):
        return api_error("You can't view students.", 403, 'forbidden')
    students, capped = _directory()
    body = json.dumps(students, sort_keys=True, separators=(',', ':'), default=str)
    v = hashlib.sha1(body.encode()).hexdigest()[:16]
    if request.args.get('v') == v:
        return jsonify(same=True, v=v)
    return jsonify(v=v, students=students, capped=capped, count=len(students))


PROFILE_BATCH = 25


@api_v1_bp.route('/staff/offline/students/profiles')
@staff_required
def staff_offline_student_profiles():
    """Full profiles (the same as the website's student page) for up to 25
    students at a time, so every student this person may open is kept on the
    phone in full. Students they may not open are left out (listed in
    ``skipped``). Editing and deleting stay online-only."""
    from werkzeug.exceptions import HTTPException
    from routes.main import _student_or_redirect, _student_view_payload
    if not allowed('main.api_student_view'):
        return api_error("You can't view students.", 403, 'forbidden')
    ids = []
    for x in (request.args.get('ids') or '').split(',')[:PROFILE_BATCH]:
        try:
            ids.append(int(x))
        except ValueError:
            continue
    profiles, skipped = {}, []
    for sid in ids:
        try:
            st, err = _student_or_redirect(sid)
        except HTTPException:
            st, err = None, True
        if err or st is None:
            skipped.append(sid)
            continue
        try:
            profiles[str(sid)] = _student_view_payload(st)
        except Exception:
            from models import db
            db.session.rollback()
            skipped.append(sid)
    return jsonify(profiles=profiles, skipped=skipped)
