"""The AI answer check in the background (Message Batches via the jobs
worker): round 1 settles the agreeing questions, round 2 takes a second look
at the different/unsure ones and only reports when both looks agree; the run
can be stopped, and only one runs per subject."""
import json
from types import SimpleNamespace as NS

from tests.test_answer_ai import _seed
from tests.test_mock_figures import _admin, _csrf


class _Batches:
    def __init__(self, answers):
        self.answers, self.made, self.cancelled = answers, [], []

    def create(self, requests):
        self.made.append(requests)
        return NS(id='b%d' % len(self.made))

    def retrieve(self, bid):
        n = len(self.made[int(bid[1:]) - 1])
        return NS(processing_status='ended', request_counts=NS(processing=0, succeeded=n, errored=0, canceled=0, expired=0))

    def results(self, bid):
        rnd = int(bid[1:])
        for r in self.made[rnd - 1]:
            qid = int(r['custom_id'][1:])
            a = self.answers(qid, rnd)
            if a is None:
                yield NS(custom_id=r['custom_id'], result=NS(type='errored'))
                continue
            text = json.dumps([{'id': qid, 'answer': a, 'confident': bool(a), 'solution': 'Add one. So the answer is 2.'}])
            yield NS(custom_id=r['custom_id'], result=NS(type='succeeded', message=NS(
                stop_reason='end_turn', content=[NS(type='text', text=text)])))

    def cancel(self, bid):
        self.cancelled.append(bid)


def _setup(monkeypatch, answers):
    import anthropic
    from utils import answer_ai, jobs
    monkeypatch.setattr(answer_ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))
    b = _Batches(answers)
    monkeypatch.setattr(anthropic, 'Anthropic', lambda **kw: NS(messages=NS(batches=b)))
    queue = []
    monkeypatch.setattr(jobs, 'enqueue', lambda kind, params, branch_id=None: queue.append((kind, params)))
    monkeypatch.setattr(jobs, 'async_enabled', lambda: True)
    return b, queue


def _drain(app, queue, limit=20):
    from utils.answer_ai_batch import run_job
    with app.app_context():
        for _ in range(limit):
            if not queue:
                return
            kind, params = queue.pop(0)
            if kind == 'calc_explain_follow':      # the layout rewrite that follows (tests/test_calc_explain.py)
                continue
            assert kind == 'bank_ai_answers_batch'
            run_job(NS(branch_id=None), **params)
    raise AssertionError('the run never finished')


def test_background_run_with_second_look(app, monkeypatch):
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 4)
    agree, wrong, flip, unsure = ids

    def answers(qid, rnd):
        if qid == agree:
            return 'A'
        if qid == wrong:
            return 'C'                                  # both looks say C: reported
        if qid == flip:
            return 'C' if rnd == 1 else 'A'             # second look agrees with the key
        return '' if rnd == 1 else 'A'                  # unsure, then works it out
    b, queue = _setup(monkeypatch, answers)
    c = _admin(app)
    j = c.post('/mock-jamb/bank/ai-answers/batch', data={'_csrf_token': _csrf(c), 'subject_id': sid,
                                                          'question_ids': ','.join(map(str, ids)), 'solutions': '1'}).get_json()
    assert j['ok'] and j['state']['stage'] == 'queued' and j['state']['total'] == 4
    # a second run of the same subject is refused while this one is going
    j2 = c.post('/mock-jamb/bank/ai-answers/batch', data={'_csrf_token': _csrf(c), 'subject_id': sid,
                                                           'question_ids': str(agree)}).get_json()
    assert not j2['ok'] and 'already running' in j2['error']
    _drain(app, queue)
    assert len(b.made) == 2
    assert sorted(int(r['custom_id'][1:]) for r in b.made[1]) == sorted([wrong, flip, unsure])
    for r in b.made[0]:                                 # never the key, never student data
        sent = json.dumps(r['params']['messages'])
        assert 'correct_option' not in sent
    st = c.get('/mock-jamb/bank/ai-answers/batch-status?subject_id=%d' % sid).get_json()['state']
    assert st['stage'] == 'done' and st['agree'] == 3 and st['differ'] == 1 and st['unsure'] == 0
    assert 'first' not in st
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, wrong).ai_answer_check == 'differ'
        assert db.session.get(MockJAMBQuestion, wrong).correct_option == 'A'
        assert db.session.get(MockJAMBQuestion, flip).ai_answer_check == 'agree'
        assert db.session.get(MockJAMBQuestion, unsure).ai_answer_check == 'agree'
        assert QuestionReport.query.filter_by(question_id=wrong, status='open').count() == 1
        assert QuestionReport.query.filter_by(question_id=flip).count() == 0
        assert db.session.get(MockJAMBQuestion, agree).explanation_source == 'ai'


def test_second_look_missing_leaves_unsure(app, monkeypatch):
    from models import db, MockJAMBQuestion, QuestionReport
    sid, ids = _seed(app, 1)
    b, queue = _setup(monkeypatch, lambda qid, rnd: 'C' if rnd == 1 else None)
    c = _admin(app)
    c.post('/mock-jamb/bank/ai-answers/batch', data={'_csrf_token': _csrf(c), 'subject_id': sid, 'question_ids': str(ids[0])})
    _drain(app, queue)
    with app.app_context():
        assert db.session.get(MockJAMBQuestion, ids[0]).ai_answer_check == 'unsure'
        assert QuestionReport.query.filter_by(question_id=ids[0]).count() == 0


def test_all_matching_and_stop(app, monkeypatch):
    sid, ids = _seed(app, 3)
    b, queue = _setup(monkeypatch, lambda qid, rnd: 'A')
    c = _admin(app)
    j = c.post('/mock-jamb/bank/ai-answers/batch', data={'_csrf_token': _csrf(c), 'subject_id': sid}).get_json()
    assert j['ok'] and j['state']['total'] == 3
    _drain(app, [queue.pop(0)])                         # submit only: now waiting on Claude
    j = c.post('/mock-jamb/bank/ai-answers/batch-cancel', data={'_csrf_token': _csrf(c), 'subject_id': sid}).get_json()
    assert j['ok'] and j['state']['stage'] == 'cancelled' and b.cancelled == ['b1']
    _drain(app, queue)                                  # the queued poll sees the stop and does nothing
    st = c.get('/mock-jamb/bank/ai-answers/batch-status?subject_id=%d' % sid).get_json()['state']
    assert st['stage'] == 'cancelled' and st['agree'] == 0


def test_needs_the_worker(app, monkeypatch):
    from utils import answer_ai, jobs
    sid, ids = _seed(app, 1)
    monkeypatch.setattr(answer_ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))
    monkeypatch.setattr(jobs, 'async_enabled', lambda: False)
    c = _admin(app)
    r = c.post('/mock-jamb/bank/ai-answers/batch', data={'_csrf_token': _csrf(c), 'subject_id': sid, 'question_ids': str(ids[0])})
    assert r.status_code == 400 and 'jobs worker' in r.get_json()['error']
