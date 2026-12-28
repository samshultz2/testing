"""The speed-ups behind the study screens: school settings remembered for one
request, and bank-wide results kept between requests (per school, checked
against the bank, forgotten when a question is saved)."""
from models import db, SchoolSettings, MockJAMBQuestion, Subject


def test_settings_are_remembered_for_the_request_and_set_forgets(app):
    from sqlalchemy import event
    with app.test_request_context('/'):
        SchoolSettings.set('speed_test_key', 'one')
        db.session.commit()
        n = {'q': 0}

        def count(*_a):
            n['q'] += 1
        event.listen(db.engine, 'before_cursor_execute', count)
        try:
            assert SchoolSettings.get('speed_test_key') == 'one'
            first = n['q']
            for _ in range(20):
                assert SchoolSettings.get('speed_test_key') == 'one'
            assert n['q'] == first                       # read once for the request
            assert SchoolSettings.get('speed_missing', 'd') == 'd' and SchoolSettings.get('speed_missing', 'e') == 'e'
            SchoolSettings.set('speed_test_key', 'two')
            db.session.commit()
            assert SchoolSettings.get('speed_test_key') == 'two'   # a change in the same request is seen
        finally:
            event.remove(db.engine, 'before_cursor_execute', count)
            SchoolSettings.query.filter_by(key='speed_test_key').delete()
            db.session.commit()
    with app.test_request_context('/'):
        assert SchoolSettings.get('speed_test_key') is None     # a new request reads again


def test_bank_results_are_kept_and_refreshed(app):
    from utils import bank_cache
    app.config['BANK_CACHE'] = True
    bank_cache.clear()
    calls = {'n': 0}
    try:
        with app.app_context():
            s = Subject(name='Speed Subject', is_active=True)
            db.session.add(s); db.session.commit()
            sid = s.id

            def compute():
                calls['n'] += 1
                return frozenset(q.id for q in MockJAMBQuestion.query.filter_by(subject_id=sid))

            def ask():
                with app.test_request_context('/'):
                    return bank_cache.get('t', sid, bank_cache.subject_fingerprint(sid), compute)
            assert ask() == frozenset() and ask() == frozenset() and calls['n'] == 1     # kept
            q = MockJAMBQuestion(subject_id=sid, question_text='Q', option_a='a', option_b='b', correct_option='A', marks=1)
            db.session.add(q); db.session.commit()
            assert ask() == {q.id} and calls['n'] == 2                                # a new question: worked out again
            ask(); assert calls['n'] == 2
            q.question_text = 'Q edited'
            db.session.commit()                                                       # saving a question forgets
            ask(); assert calls['n'] == 3
            # another school (another database) never sees this school's copy
            real = bank_cache.school_key
            bank_cache.school_key = lambda: 'postgresql://other-school'
            try:
                ask(); assert calls['n'] == 4
            finally:
                bank_cache.school_key = real
            db.session.delete(q); db.session.delete(db.session.get(Subject, sid)); db.session.commit()
    finally:
        app.config.pop('BANK_CACHE', None)
        bank_cache.clear()


def test_bank_cache_is_off_in_tests_by_default(app):
    from utils import bank_cache
    calls = {'n': 0}

    def compute():
        calls['n'] += 1
        return 1
    with app.test_request_context('/'):
        bank_cache.get('t2', 1, 'fp', compute); bank_cache.get('t2', 1, 'fp', compute)
    assert calls['n'] == 2
