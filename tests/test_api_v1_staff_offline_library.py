"""Offline library desk for the staff app: lends and returns made with no
connection are recorded on the day they happened, once, with the website's
rules (free copies, reference books, closed loans, fines by return day)."""
import calendar
from datetime import datetime, timedelta

from tests.test_api_v1_staff import _login, school  # noqa: F401  (fixture)


def _hdr(client, username):
    r = _login(client, username)
    assert r.status_code == 200, r.get_json()
    return {'Authorization': 'Bearer ' + r.get_json()['token']}


def _ms(dt):
    return calendar.timegm(dt.timetuple()) * 1000


def test_offline_library_lend_and_return(client, school, app):
    from models import db, Book, BookLoan, SchoolSettings
    from utils import timeutil
    with app.app_context():
        one = Book(title='Offline Atlas', copies_total=1, copies_available=1, barcode='OFF-ATLAS')
        ref = Book(title='Offline Dictionary', copies_total=1, copies_available=1, reference_only=True)
        db.session.add_all([one, ref]); db.session.commit()
        one_id, ref_id, kid = one.id, ref.id, school['kid']
        SchoolSettings.set('library_fine_per_day', 10)
        db.session.commit()
    h = _hdr(client, 'sapp_admin')
    now = timeutil.now()
    sync = lambda actions, sent=None: client.post('/api/v1/staff/offline/library/sync', headers=h,  # noqa: E731
                                                  json={'sent_at': _ms(sent or now), 'actions': actions}).get_json()
    try:
        pack = client.get('/api/v1/staff/offline/library', headers=h).get_json()
        b = next(x for x in pack['books'] if x['id'] == one_id)
        assert b['free'] == 1 and b['barcode'] == 'OFF-ATLAS' and pack['can_issue'] and pack['can_return']
        assert any(s['id'] == kid for s in pack['students']) and pack['settings']['loan_days'] >= 1
        assert client.get('/api/v1/staff/offline/library', headers=_hdr(client, 'sapp_clerk')).status_code == 403

        # Lent 20 days ago (due 5 days later), returned 3 days ago: 12 days late.
        lent, back = now - timedelta(days=20), now - timedelta(days=3)
        due = (lent + timedelta(days=5)).date().isoformat()
        d = sync([{'kind': 'issue', 'key': 'k-atlas-1', 'book_id': one_id, 'type': 'student', 'who': kid, 'due': due,
                   'at': _ms(lent)},
                  {'kind': 'issue', 'key': 'k-atlas-2', 'book_id': one_id, 'type': 'student', 'who': kid, 'at': _ms(lent)},
                  {'kind': 'issue', 'key': 'k-dict', 'book_id': ref_id, 'type': 'student', 'who': kid, 'at': _ms(lent)}])
        assert [x['key'] for x in d['applied']] == ['k-atlas-1'], d
        reasons = {x['key']: x['reason'] for x in d['rejected']}
        assert 'No copy' in reasons['k-atlas-2'] and 'reference-only' in reasons['k-dict']
        loan_id = d['applied'][0]['loan_id']
        with app.app_context():
            loan = db.session.get(BookLoan, loan_id)
            assert loan.borrowed_date == lent.date() and loan.due_date.isoformat() == due
            assert db.session.get(Book, one_id).copies_available == 0
        # Sent again (the phone never heard back): not lent twice.
        d = sync([{'kind': 'issue', 'key': 'k-atlas-1', 'book_id': one_id, 'type': 'student', 'who': kid, 'at': _ms(lent)}])
        assert not d['applied'] and d['kept'][0]['loan_id'] == loan_id
        # The return names the loan by the phone's key; the fine counts to the return day.
        d = sync([{'kind': 'return', 'key': 'k-atlas-1', 'at': _ms(back)}])
        assert d['applied'][0]['loan_id'] == loan_id and d['applied'][0]['fine'] == 120.0, d
        with app.app_context():
            loan = db.session.get(BookLoan, loan_id)
            assert loan.status == 'Returned' and loan.returned_date == back.date()
            assert db.session.get(Book, one_id).copies_available == 1
        d = sync([{'kind': 'return', 'loan_id': loan_id, 'at': _ms(now)}])
        assert not d['applied'] and 'Already closed' in d['kept'][0]['reason']
        # A phone whose clock is a day fast still records the right day.
        d = sync([{'kind': 'issue', 'key': 'k-atlas-3', 'book_id': one_id, 'type': 'student', 'who': kid,
                   'at': _ms(now + timedelta(days=1))}], sent=now + timedelta(days=1))
        with app.app_context():
            assert db.session.get(BookLoan, d['applied'][0]['loan_id']).borrowed_date == now.date()
        d = sync([{'kind': 'return', 'key': 'k-atlas-3', 'waive': True, 'at': _ms(now)}])
        assert d['applied'][0]['fine'] == 0
    finally:
        with app.app_context():
            BookLoan.query.filter(BookLoan.book_id.in_([one_id, ref_id])).delete(synchronize_session=False)
            Book.query.filter(Book.id.in_([one_id, ref_id])).delete(synchronize_session=False)
            SchoolSettings.set('library_fine_per_day', 0)
            db.session.commit()
