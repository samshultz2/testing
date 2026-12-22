"""The apps report problems here (no sign-in needed: a crash can happen
before it). See utils.app_errors."""
from flask import jsonify, request

from routes.api_v1 import api_v1_bp, api_error


@api_v1_bp.route('/app-errors', methods=['POST'])
def app_error_report():
    from utils import app_errors
    if request.content_length and request.content_length > 16384:
        return api_error('Too big.', 413, 'size')
    if not app_errors.allowed(request.remote_addr or ''):
        return jsonify(ok=False, saved=0), 429
    data = request.get_json(silent=True) or {}
    items = data.get('reports') if isinstance(data.get('reports'), list) else [data]
    saved = sum(1 for d in items[:10] if app_errors.record(d) is not None)
    return jsonify(ok=True, saved=saved)
