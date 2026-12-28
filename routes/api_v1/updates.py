"""What's new for the student, for phone notifications.

The app asks for this when it opens, comes back to the front and every few
minutes while open. Each item has a stable ``key``; the phone remembers the
keys it has seen and shows a notification for each new one (the first check
on a phone only remembers, so old news isn't replayed). Items carry a title,
a short body and an app screen name, never a password or sign-in token.
"""
from flask import g, jsonify

from routes.api_v1 import api_v1_bp, student_required


def _add(out, key, kind, title, body, screen, params=None):
    out.append({'key': key, 'kind': kind, 'title': title[:120], 'body': (body or '')[:240],
                'screen': screen, 'params': params or {}})


@api_v1_bp.route('/updates')
@student_required
def updates():
    """``pushed``: keys Google confirmed it took for this phone, so the app can
    show anything else itself (a push that failed still reaches the student)."""
    pushed = []
    if g.api_token.push_token:
        from utils.app_push import confirmed
        pushed = confirmed(g.api_token.id)
    return jsonify(items=items_for(g.api_student), pushed=pushed)


@api_v1_bp.route('/push/test', methods=['POST'])
@student_required
def student_push_test():
    """Send one test notification to this phone and say, in plain words, how
    far it got (phone sign-up, the school server, Expo, Google)."""
    from utils.app_push import test_push
    return jsonify(test_push(g.api_token))


@api_v1_bp.route('/push', methods=['POST'])
@student_required
def student_push():
    """This phone's Expo push token ({token}); an empty token turns pushes off.
    It belongs to this sign-in: another student signing in on the same phone
    takes it over, and signing out ends it."""
    from models import db
    from models.models_api import ApiToken
    from routes.api_v1 import api_error, body
    from utils.app_push import valid_token
    tok = str(body().get('token') or '').strip()
    if tok and not valid_token(tok):
        return api_error("That isn't a phone push token.", 400, 'bad_token')
    if tok:
        ApiToken.query.filter(ApiToken.push_token == tok, ApiToken.id != g.api_token.id).update(
            {ApiToken.push_token: None}, synchronize_session=False)
    changed = (g.api_token.push_token or None) != (tok or None)
    g.api_token.push_token = tok or None
    db.session.commit()
    if tok:
        from utils import student_devices as sdev
        label = ' · '.join(x for x in ((g.api_token.device or '').strip(), (g.api_token.platform or '').strip()) if x)
        if sdev.record(g.api_student.id, sdev.app_key(tok), 'app', 'App · ' + (label or 'phone'), login=changed):
            try:
                from routes.cbt import _record_login_event
                _record_login_event(g.api_student, event='new_device')
            except Exception:
                db.session.rollback()
    if tok and changed:
        # Remember what this phone already has right now, so anything that
        # comes after this moment is pushed (not taken for old news).
        try:
            from utils.app_push import remember_seen
            remember_seen(g.api_token, items_for(g.api_student))
        except Exception:
            db.session.rollback()
    return jsonify(ok=True, push=bool(tok))


def items_for(st):
    """What's new for this student (also used by the push job, which has no
    signed-in request: ``g.api_student`` is set here for the helpers)."""
    from models import CBTExam, Term
    from routes.api_v1.student import _enrollment, _notices
    from routes.cbt import _active_term, _student_placement
    from utils import timeutil, study_work
    g.api_student = st
    out = []
    # Results released for a term the student was in a class for.
    try:
        for t in Term.query.filter_by(results_published=True).order_by(Term.id.desc()).limit(3).all():
            if _enrollment(st.id, t) is not None:
                name = t.full_name if t.session else t.name
                _add(out, 'res-%d' % t.id, 'result', 'Your results are out 🎉', (name + ' results have been released.').strip(),
                     'Results')
    except Exception:
        pass
    # New CBT tests for the class, today or later.
    try:
        class_id, arm_id = _student_placement(st.id, _active_term())
        if class_id:
            q = CBTExam.query.filter(CBTExam.is_published.is_(True), CBTExam.exam_date >= timeutil.today(),
                                     CBTExam.class_id == class_id)
            q = q.filter((CBTExam.arm_id.is_(None)) | (CBTExam.arm_id == arm_id))
            for e in q.order_by(CBTExam.exam_date).limit(10).all():
                when = 'today' if e.exam_date == timeutil.today() else e.exam_date.strftime('%a %d %b')
                _add(out, 'cbt-%d' % e.id, 'test', 'New test: ' + (e.title or 'CBT'),
                     'On %s%s.' % (when, (' · ' + e.window_label) if getattr(e, 'window_label', '') else ''), 'Exams')
    except Exception:
        pass
    # Mock JAMB papers the student can sit.
    try:
        from routes.api_v1.exams import mock_exams
        for m in (mock_exams().get_json() or {}).get('exams', [])[:5]:
            if not m.get('submitted'):
                _add(out, 'mock-%d' % m['id'], 'test', 'Mock JAMB: ' + m['name'],
                     ('On ' + m['date'] + '.') if m.get('date') else 'Ready to sit.', 'Exams')
    except Exception:
        pass
    # Study work set by a teacher.
    try:
        for w in study_work.work_for(st)[:10]:
            a = w['a']
            if w['done']:
                continue
            due = (' Due ' + a.due_date.strftime('%a %d %b') + '.') if a.due_date else ''
            _add(out, 'work-%d' % a.id, 'work', 'Study work: ' + a.title,
                 ('%s · %d questions.%s' % (a.subject.name if a.subject else '', a.total or 0, due)).strip(' ·'), 'Study')
    except Exception:
        pass
    # A classmate challenged the student.
    try:
        from utils import study_challenge as sc
        if sc.enabled():
            from models import db, Student, Subject
            for c in sc.waiting_for(st):
                who, subj = db.session.get(Student, c.created_by), db.session.get(Subject, c.subject_id)
                _add(out, 'chal-%d' % c.id, 'challenge', '%s challenged you ⚔️' % sc.short_name(who),
                     '%d %s questions. Beat their score!' % (len(sc._qids(c)), subj.name if subj else ''),
                     'Challenge', {'id': c.id})
            # a challenge the student sent has been played back
            for s in sc.list_for(st, 10):
                if s['sent_by_me'] and s['status'] == 'done':
                    _add(out, 'chaldone-%d' % s['id'], 'challenge',
                         {'win': 'You won your challenge 🏆', 'lose': '%s won your challenge' % s['friend'],
                          'draw': 'Your challenge was a draw'}.get(s.get('result'), 'Challenge finished'),
                         '%s · you %s, %s %s.' % (s['subject'], s['my_score'], s['friend'], s['friend_score']),
                         'Challenge', {'id': s['id']})
    except Exception:
        pass
    # The student's own week of study (Sunday evening to Tuesday).
    try:
        day = study_work.week_report_day()
        if day:
            s = study_work.parent_summary(st, day)
            if s:
                try:
                    from utils.study_coach import focus_line, focus_subject
                    s['focus'] = focus_line(focus_subject(st, day))
                except Exception:
                    pass
                _add(out, 'week-' + day.isoformat(), 'week', 'Your study this week 📊',
                     study_work.student_week_text(s), 'Progress')
    except Exception:
        pass
    # Monday and Tuesday: the JAMB subject that needs the most work this week.
    try:
        from models import local_now
        from utils.study_coach import focus_line, focus_subject
        today = local_now().date()
        if today.weekday() in (0, 1):
            f = focus_subject(st, today)
            if f:
                monday = today - __import__('datetime').timedelta(days=today.weekday())
                _add(out, 'focus-' + monday.isoformat(), 'plan', 'This week: focus on %s' % f['name'],
                     focus_line(f), 'Plan')
    except Exception:
        pass
    # School notices.
    try:
        for n in _notices(5, st):
            _add(out, 'notice-%d' % n['id'], 'notice', n['title_plain'] or 'New notice', n['plain'][:200], 'Notices')
    except Exception:
        pass
    # Questions the student reported that a teacher has now fixed.
    try:
        for r in study_work.fixed_for(st).get('items', []):
            _add(out, 'fixed-%d' % r['id'], 'fixed', 'A question you reported was fixed ✅',
                 ('Thanks for flagging it. ' + (r['question'] or '')).strip(), 'MyReports',
                 {'qid': r['question_id']})
    except Exception:
        pass
    # At most one study nudge a day: a running paper, a streak to save, or "come back".
    try:
        from utils.study_nudge import nudge
        nd = nudge(st)
        if nd:
            _add(out, nd['key'], 'nudge', nd['title'], nd['body'], nd['screen'])
    except Exception:
        pass
    # Daily to-dos, each at its own time of day and only while not done: weekend
    # review (10:00), novel chapters (14:00), Daily mix (16:00), English sprint
    # (17:30) and topics due for revision (19:00).
    try:
        from utils.study_nudge import todos
        for t in todos(st):
            _add(out, t['key'], 'todo', t['title'], t['body'], t['screen'], t['params'])
    except Exception:
        pass
    return out
