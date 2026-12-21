"""Offline lending for the staff app's library desk.

The phone keeps the catalogue (titles, codes, free copies), the books that
are out, and the borrowers of the branch, so a librarian can lend and take
back books with no connection. Each lend or return is saved on the phone
with its time and sent when the internet is back. The school then applies
the website's rules: the borrower and book must be in the librarian's
branch, reference books can't be lent, a copy must be free, a closed loan
can't be returned twice. Overdue fines are worked out from the day the book
actually came back, not the day the phone synced.

Every lend carries a key made on the phone (kept in the loan's note), so a
sync that is sent twice never lends a book twice, and a book lent and
returned while offline can be returned by that key.
"""
from datetime import date, timedelta

from flask import jsonify

from routes.api_v1 import api_error, api_v1_bp, body
from routes.api_v1.staff import allowed, staff_required
from routes.api_v1.staff_offline import _from_ms, _ms, _now

MAX_ACTIONS = 1000
MAX_AGE_DAYS = 31
NOTE = 'offline:'


def _rights():
    return allowed('library.issue', True), allowed('library.return_loan', True)


@api_v1_bp.route('/staff/offline/library')
@staff_required
def staff_offline_library():
    """Everything the desk needs offline, in one go (a few hundred KB for a
    large school): books, open loans, borrowers and the loan rules."""
    can_issue, can_return = _rights()
    if not (can_issue or can_return):
        return api_error("You can't lend or take back books.", 403, 'forbidden')
    from models import db, Book, BookLoan, StaffMember, Student
    from routes.library import _settings
    from utils.branch_scope import scope_query
    books = (scope_query(Book.query.filter_by(is_active=True), Book)
             .with_entities(Book.id, Book.title, Book.author, Book.isbn, Book.barcode, Book.copies_total,
                            Book.copies_available, Book.reference_only, Book.status)
             .order_by(Book.title).all())
    ids = {b.id for b in books}
    loans = (BookLoan.query.filter(BookLoan.status == 'Borrowed', BookLoan.book_id.in_(ids) if ids else False)
             .with_entities(BookLoan.id, BookLoan.book_id, BookLoan.borrower_type, BookLoan.student_id,
                            BookLoan.staff_id, BookLoan.borrowed_date, BookLoan.due_date, BookLoan.note).all())
    students = (scope_query(Student.query.filter_by(is_active=True), Student)
                .with_entities(Student.id, Student.first_name, Student.surname, Student.student_id)
                .order_by(Student.surname, Student.first_name).all())
    staff = (scope_query(StaffMember.query.filter_by(is_active=True), StaffMember)
             .order_by(StaffMember.surname).all())
    d = lambda x: x.isoformat() if x else None  # noqa: E731
    return jsonify(
        books=[{'id': b.id, 'title': b.title, 'author': b.author or '', 'isbn': b.isbn or '', 'barcode': b.barcode or '',
                'total': b.copies_total or 0, 'free': b.copies_available or 0, 'ref': bool(b.reference_only),
                'withdrawn': (b.status or 'Available') != 'Available'} for b in books],
        loans=[{'id': l.id, 'book_id': l.book_id, 'type': l.borrower_type or 'student',
                'who': l.staff_id if (l.borrower_type == 'staff') else l.student_id,
                'out': d(l.borrowed_date), 'due': d(l.due_date),
                'key': l.note[len(NOTE):] if (l.note or '').startswith(NOTE) else None} for l in loans],
        students=[{'id': s.id, 'name': f'{s.surname} {s.first_name}'.strip(), 'ref': s.student_id or ''} for s in students],
        staff=[{'id': s.id, 'name': s.display_name or s.full_name, 'ref': s.staff_id or ''} for s in staff],
        settings=_settings(), can_issue=can_issue, can_return=can_return, server_time=_ms(_now()))


@api_v1_bp.route('/staff/offline/library/sync', methods=['POST'])
@staff_required
def staff_offline_library_sync():
    """Body: ``{sent_at, actions: [...]}``, oldest first, where an action is
    ``{kind: 'issue', key, book_id, type: 'student'|'staff', who, due, at}`` or
    ``{kind: 'return', loan_id | key, waive, at}``. Returns ``applied``,
    ``kept`` (already done) and ``rejected`` lists, each carrying the action's
    ``key`` (issue) or ``ref`` (return: the loan id or key) back."""
    from models import db, Book, BookLoan, StaffMember, Student
    from routes.library import _post_library_charge, _promote_next, _restock, _settings
    from utils.audit import log_action
    from utils.branch_scope import can_access_branch
    can_issue, can_return = _rights()
    data = body()
    actions = data.get('actions') or []
    if not isinstance(actions, list) or len(actions) > MAX_ACTIONS:
        return api_error('Too many library changes in one sync.', 400, 'bad_request')
    now = _now()
    try:
        skew = _ms(now) - int(data.get('sent_at') or _ms(now))
    except (TypeError, ValueError):
        skew = 0
    s = _settings()
    applied, kept, rejected = [], [], []

    def day_of(a):
        try:
            return min(_from_ms(int(a.get('at')) + skew), now).date()
        except (TypeError, ValueError):
            return None

    def by_key(key):
        return BookLoan.query.filter_by(note=NOTE + str(key)).first() if key else None

    for a in actions:
        if not isinstance(a, dict):
            continue
        kind = a.get('kind')
        day = day_of(a)
        if kind == 'issue':
            key = str(a.get('key') or '')[:60]
            tag = {'kind': kind, 'key': key}
            if not can_issue:
                rejected.append({**tag, 'reason': "You can't lend books."}); continue
            if not key or day is None:
                rejected.append({**tag, 'reason': 'Not a lend.'}); continue
            if day < now.date() - timedelta(days=MAX_AGE_DAYS):
                rejected.append({**tag, 'reason': 'Older than 30 days.'}); continue
            done = by_key(key)
            if done:
                kept.append({**tag, 'loan_id': done.id, 'reason': 'Already recorded.'}); continue
            book = db.session.get(Book, int(a.get('book_id') or 0))
            staff_loan = a.get('type') == 'staff'
            who = db.session.get(StaffMember if staff_loan else Student, int(a.get('who') or 0))
            if not book or not book.is_active or not who:
                rejected.append({**tag, 'reason': 'The book or borrower is no longer on the school\'s records.'}); continue
            if not can_access_branch(book.branch_id) or not can_access_branch(who.branch_id):
                rejected.append({**tag, 'reason': 'That book or borrower belongs to another branch.'}); continue
            if book.reference_only:
                rejected.append({**tag, 'reason': f'"{book.title}" is reference-only and cannot be borrowed.'}); continue
            if not book.borrowable:
                rejected.append({**tag, 'reason': f'No copy of "{book.title}" is free on the school\'s records. '
                                                  'Check the books out before lending it again.'}); continue
            try:
                due = date.fromisoformat(a.get('due')) if a.get('due') else None
            except (TypeError, ValueError):
                due = None
            due = due if due and due >= day else day + timedelta(days=s['loan_days'])
            loan = BookLoan(book_id=book.id, borrower_type='staff' if staff_loan else 'student',
                            borrowed_date=day, due_date=due, status='Borrowed', note=NOTE + key)
            if staff_loan:
                loan.staff_id = who.id
                name = who.display_name or who.full_name
            else:
                loan.student_id = who.id
                name = who.full_name
            book.copies_available = (book.copies_available or 0) - 1
            db.session.add(loan)
            db.session.flush()
            log_action('library.issue', detail=f'{book.title} -> {name} (offline)', target=loan)
            applied.append({**tag, 'loan_id': loan.id})
        elif kind == 'return':
            ref = a.get('loan_id') or a.get('key')
            tag = {'kind': kind, 'ref': ref}
            if not can_return:
                rejected.append({**tag, 'reason': "You can't take back books."}); continue
            loan = (db.session.get(BookLoan, int(a['loan_id'])) if str(a.get('loan_id') or '').isdigit()
                    else by_key(a.get('key')))
            if not loan or day is None:
                rejected.append({**tag, 'reason': 'That loan is no longer on the school\'s records.'}); continue
            if not can_access_branch(loan.book.branch_id if loan.book else None):
                rejected.append({**tag, 'reason': 'That book belongs to another branch.'}); continue
            if loan.status != 'Borrowed':
                kept.append({**tag, 'loan_id': loan.id, 'reason': f'Already closed ({loan.status.lower()}'
                             + (f' on {loan.returned_date:%d %b}' if loan.returned_date else '') + ').'}); continue
            loan.returned_date = max(day, loan.borrowed_date or day)
            loan.status = 'Returned'
            if a.get('waive'):
                loan.fine_waived, loan.fine = True, 0
            else:
                loan.fine = round(loan.days_overdue * s['fine_per_day'], 2)
            _restock(loan.book)
            _promote_next(loan.book)
            if loan.fine:
                _post_library_charge(loan, loan.fine, 'Overdue library book')
            db.session.flush()
            log_action('library.return', detail=f'{loan.book.title if loan.book else "book"} ({loan.borrower_name}) (offline)',
                       target=loan)
            applied.append({**tag, 'loan_id': loan.id, 'fine': loan.fine or 0})
        else:
            rejected.append({'kind': kind, 'reason': 'Not a library change.'})
    db.session.commit()
    return jsonify(applied=applied, kept=kept, rejected=rejected, server_time=_ms(now))
