"""Challenge a friend (see utils.study_challenge)."""
from flask import g, jsonify, request

from routes.api_v1 import api_v1_bp, api_error, student_required
from routes.api_v1.study import _abs_items, plain


def _err(e):
    return api_error(str(e), 409 if e.code in ('played', 'expired', 'declined', 'too_many') else
                     404 if e.code in ('off', 'none', 'empty') else 400, e.code)


@api_v1_bp.route('/study/challenges')
@student_required
def challenges_list():
    from utils import study_challenge as sc, study
    if not sc.enabled():
        return api_error('Your school has turned challenges off.', 404, 'off')
    st = g.api_student
    w, p = sc.record_wins(st)
    return jsonify(plain({
        'challenges': sc.list_for(st),
        'classmates': [{'id': s.id, 'name': sc.short_name(s)} for s in sc.classmates(st)],
        'subjects': [{'id': s['id'], 'name': s['name'], 'mine': s['mine']}
                     for s in study.subjects_for(st) if s['questions'] >= sc.N_QUESTIONS],
        'wins': w, 'played': p, 'questions': sc.N_QUESTIONS, 'days_open': sc.DAYS_OPEN,
    }))


@api_v1_bp.route('/study/challenges', methods=['POST'])
@student_required
def challenges_create():
    from utils import study_challenge as sc
    d = request.get_json(silent=True) or request.form
    try:
        ch = sc.create(g.api_student, int(d.get('friend_id') or 0), int(d.get('subject_id') or 0))
    except (TypeError, ValueError):
        return api_error('Choose a classmate and a subject.', 400, 'bad')
    except sc.ChallengeError as e:
        return _err(e)
    return jsonify(plain({'challenge': sc.state(g.api_student, ch),
                          'items': _abs_items(sc.items_to_play(g.api_student, ch))})), 201


@api_v1_bp.route('/study/challenges/<int:cid>')
@student_required
def challenges_one(cid):
    """Before playing: the questions (no answers). After: the review."""
    from utils import study_challenge as sc
    st = g.api_student
    ch = sc.get_for(st, cid)
    if ch is None:
        return api_error('Challenge not found.', 404, 'none')
    s = sc.state(st, ch)
    if s['my_score'] is not None:
        r = sc.review(st, ch)
        return jsonify(plain({'challenge': r['challenge'], 'review': _abs_items(r['items'])}))
    if s['status'] != 'your_turn':
        return jsonify(plain({'challenge': s}))
    return jsonify(plain({'challenge': s, 'items': _abs_items(sc.items_to_play(st, ch))}))


@api_v1_bp.route('/study/challenges/<int:cid>/submit', methods=['POST'])
@student_required
def challenges_submit(cid):
    from utils import study_challenge as sc
    st = g.api_student
    ch = sc.get_for(st, cid)
    if ch is None:
        return api_error('Challenge not found.', 404, 'none')
    d = request.get_json(silent=True) or {}
    try:
        r = sc.submit(st, ch, d.get('answers') or {}, d.get('seconds'))
    except sc.ChallengeError as e:
        return _err(e)
    return jsonify(plain({'challenge': r['challenge'], 'review': _abs_items(r['items'])}))


@api_v1_bp.route('/study/challenges/<int:cid>/decline', methods=['POST'])
@student_required
def challenges_decline(cid):
    from utils import study_challenge as sc
    st = g.api_student
    ch = sc.get_for(st, cid)
    if ch is None:
        return api_error('Challenge not found.', 404, 'none')
    try:
        sc.decline(st, ch)
    except sc.ChallengeError as e:
        return _err(e)
    return jsonify(ok=True)


# ---- study friends (see utils.study_buddy) ----------------------------------
def _buddy_err(e):
    return api_error(str(e), 404 if e.code in ('off', 'none') else 409 if e.code in ('exists', 'too_many') else 400, e.code)


@api_v1_bp.route('/study/friends')
@student_required
def friends_list():
    from utils import study_buddy as sb
    sb.ensure_table()
    if not sb.enabled():
        return api_error('Your school has turned this off.', 404, 'off')
    return jsonify(plain(sb.view(g.api_student)))


@api_v1_bp.route('/study/friends', methods=['POST'])
@student_required
def friends_ask():
    from utils import study_buddy as sb
    sb.ensure_table()
    d = request.get_json(silent=True) or request.form
    try:
        row = sb.ask(g.api_student, int(d.get('friend_id') or 0))
    except (TypeError, ValueError):
        return api_error('Choose a classmate.', 400, 'bad')
    except sb.BuddyError as e:
        return _buddy_err(e)
    return jsonify({'ok': True, 'status': row.status}), 201


@api_v1_bp.route('/study/friends/<int:rid>/accept', methods=['POST'])
@student_required
def friends_accept(rid):
    from utils import study_buddy as sb
    try:
        sb.accept(g.api_student, rid)
    except sb.BuddyError as e:
        return _buddy_err(e)
    return jsonify({'ok': True})


@api_v1_bp.route('/study/friends/<int:rid>/remove', methods=['POST'])
@student_required
def friends_remove(rid):
    from utils import study_buddy as sb
    try:
        sb.remove(g.api_student, rid)
    except sb.BuddyError as e:
        return _buddy_err(e)
    return jsonify({'ok': True})
