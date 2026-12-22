"""Staff app offline: this term's results (the broadsheet: each student's
subject totals, grade, average and position) for the classes the person may
see, kept on the phone to read with no connection. Read-only.

  GET /api/v1/staff/offline/results              the term and the classes
  GET /api/v1/staff/offline/results/<asg_id>?v=  one class ({same:true} when unchanged)
"""
import hashlib
import json

from flask import jsonify, request

from routes.api_v1 import api_error, api_v1_bp
from routes.api_v1.staff import allowed, staff_required


def _classes(term_id):
    from models import ClassArmAssignment
    from utils.access_control import filter_classes_for_user
    from utils.helpers import strip_sss3_third_term
    return strip_sss3_third_term(filter_classes_for_user(
        ClassArmAssignment.query.filter_by(term_id=term_id).all()), term_id)


@api_v1_bp.route('/staff/offline/results')
@staff_required
def staff_offline_results_meta():
    from utils.helpers import get_active_term
    if not allowed('subjects.broadsheet'):
        return api_error("You can't view results.", 403, 'forbidden')
    term = get_active_term()
    if not term:
        return jsonify(term=None, classes=[])
    return jsonify(term={'id': term.id, 'name': term.name},
                   classes=[{'id': a.id, 'name': a.display_name} for a in _classes(term.id)])


@api_v1_bp.route('/staff/offline/results/<int:asg_id>')
@staff_required
def staff_offline_results_class(asg_id):
    from models import GradeScale
    from utils.access_control import can_access_class
    from utils.broadsheet_export import build_model
    from utils.helpers import get_active_term
    if not allowed('subjects.broadsheet'):
        return api_error("You can't view results.", 403, 'forbidden')
    term = get_active_term()
    if not term or asg_id not in {a.id for a in _classes(term.id)} or not can_access_class(asg_id):
        return api_error("You can't view this class's results.", 403, 'forbidden')
    m = build_model(term.id, asg_id)
    if not m:
        return api_error('Not found', 404, 'none')
    bands = GradeScale.query.order_by(GradeScale.order, GradeScale.min_score.desc()).all()

    def grade(v):
        b = GradeScale.band_for(v, bands) if v else None
        return b.grade if b else '-'
    subjects = [{'id': cs.id, 'name': cs.subject.name} for cs in m['subjects']]
    rows = [{'id': r['student'].id, 'student_id': r['student'].student_id or '', 'name': r['student'].full_name,
             'gender': r['student'].gender or '', 'position': r['position'], 'total': r['total'],
             'average': r['average'], 'passed': r['passed'], 'failed': r['failed'],
             'scores': {str(k): [round(v, 1), grade(v)] for k, v in r['subjects'].items()}} for r in m['rows']]
    body = {'id': asg_id, 'name': m['assignment'].display_name, 'term': {'id': term.id, 'name': term.name},
            'pass_mark': m['pass_mark'], 'subjects': subjects, 'rows': rows}
    v = hashlib.sha1(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]
    if request.args.get('v') == v:
        return jsonify(same=True, v=v)
    return jsonify(v=v, **body)
