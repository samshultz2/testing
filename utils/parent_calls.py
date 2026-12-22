"""Parent call log helpers shared by the website and the staff app."""
OUTCOMES = {'spoke': 'Spoke to them', 'no_answer': 'No answer', 'busy': 'Busy / call back',
            'message': 'Left a message', 'wrong_number': 'Wrong number'}
REASONS = {'absence': 'Absence', 'lateness': 'Lateness', 'behaviour': 'Behaviour',
           'academics': 'Schoolwork', 'health': 'Health', 'other': 'Other'}
_ok = False


def ensure_table():
    global _ok
    if _ok:
        return
    from models import db, ParentCallLog
    try:
        ParentCallLog.__table__.create(bind=db.engine, checkfirst=True)
        _ok = True
    except Exception:
        db.session.rollback()


def row(c, me=None):
    by = c.user
    return {'id': c.id, 'key': c.key, 'student_id': c.student_id, 'contact_name': c.contact_name or '',
            'contact_phone': c.contact_phone or '', 'relationship': c.relationship or '', 'outcome': c.outcome,
            'outcome_label': OUTCOMES.get(c.outcome, c.outcome), 'reason': c.reason or '',
            'reason_label': REASONS.get(c.reason or '', ''), 'note': c.note or '',
            'called_at': c.called_at.isoformat(timespec='minutes'),
            'when': c.called_at.strftime('%d %b %Y, %H:%M'),
            'by': (getattr(by, 'full_name', None) or getattr(by, 'username', None) or 'Staff') if by else 'Staff',
            'mine': me is not None and c.user_id == me}


def for_student(student_id, limit=50, me=None):
    from models import ParentCallLog
    ensure_table()
    q = (ParentCallLog.query.filter_by(student_id=student_id)
         .order_by(ParentCallLog.called_at.desc(), ParentCallLog.id.desc()).limit(limit))
    return [row(c, me) for c in q.all()]


def last_calls(student_ids, since=None):
    """{student_id: latest call row} for these students (optionally since a date)."""
    from models import ParentCallLog
    ensure_table()
    if not student_ids:
        return {}
    q = ParentCallLog.query.filter(ParentCallLog.student_id.in_(list(student_ids)))
    if since is not None:
        q = q.filter(ParentCallLog.called_at >= since)
    out = {}
    for c in q.order_by(ParentCallLog.called_at.desc(), ParentCallLog.id.desc()).all():
        out.setdefault(c.student_id, row(c))
    return out


def add(student, user_id, data, key=None):
    """Save a call from the website form (or the app). Returns the row."""
    import secrets
    from datetime import datetime
    from models import db, local_now, ParentCallLog
    ensure_table()
    when = local_now()
    raw = (data.get('called_at') or '').strip()
    if raw:
        try:
            t = datetime.fromisoformat(raw[:16])
            if t <= when:
                when = t
        except ValueError:
            pass
    c = ParentCallLog(key=key or ('w' + secrets.token_hex(12)), student_id=student.id, user_id=user_id,
                      called_at=when, outcome=data.get('outcome') if data.get('outcome') in OUTCOMES else 'spoke',
                      reason=data.get('reason') if data.get('reason') in REASONS else None,
                      contact_name=(data.get('contact_name') or '').strip()[:120] or None,
                      contact_phone=(data.get('contact_phone') or '').strip()[:40] or None,
                      relationship=(data.get('relationship') or '').strip()[:40] or None,
                      note=(data.get('note') or '').strip()[:2000] or None)
    db.session.add(c)
    db.session.commit()
    return c
