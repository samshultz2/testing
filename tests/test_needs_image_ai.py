"""AI check on the needs-images queue: clears only confident false alarms,
keeps everything else, never asks about questions that clearly had a picture,
walks "all matching" in batches, and sends no data when no key is set."""
import uuid

from tests.test_mock_figures import _admin, _csrf, _q


def _fake(monkeypatch, verdicts, seen=None):
    from utils import needs_image_ai as ai
    monkeypatch.setattr(ai, 'config', lambda: (True, {'key': 'k', 'model': 'm'}))

    def ask(rows, subj_name, cfg):
        if seen is not None:
            seen.extend(r.id for r in rows)
        return {r.id: verdicts(r) for r in rows}
    monkeypatch.setattr(ai, 'ask', ask)


def _seed(app, texts, **kw):
    from models import db, Subject
    with app.app_context():
        s = Subject(name='AiFig ' + uuid.uuid4().hex[:6], is_active=True)
        db.session.add(s); db.session.flush()
        qs = [_q(s.id, t, needs_image=True, **kw) for t in texts]
        db.session.add_all(qs); db.session.commit()
        return s.id, [q.id for q in qs]


def test_ai_check_clears_confident_false_alarms_only(app, monkeypatch):
    from models import db, MockJAMBQuestion
    sid, ids = _seed(app, ['Draw a diagram of a cell. (theory)', 'In the diagram above, find angle x.',
                           'The table shows 2, 4, 6. Find the mean.'])
    clear, keep, unsure = ids

    def verdict(r):
        if r.id == clear:
            return {'needed': False, 'confident': True, 'why': 'Asks the student to draw.'}
        if r.id == unsure:
            return {'needed': False, 'confident': False, 'why': 'Maybe.'}
        return {'needed': True, 'confident': True, 'why': 'Needs the diagram.'}
    _fake(monkeypatch, verdict)
    c = _admin(app)
    r = c.post('/mock-jamb/bank/needs-images/ai-check',
               data={'_csrf_token': _csrf(c), 'question_ids': ','.join(map(str, ids))})
    j = r.get_json()
    assert r.status_code == 200 and j['ok'] and j['checked'] == 3
    assert [x['id'] for x in j['cleared']] == [clear]
    assert sorted(x['id'] for x in j['kept']) == sorted([keep, unsure])
    with app.app_context():
        q = db.session.get(MockJAMBQuestion, clear)
        assert q.needs_image is False and q.image_not_needed is True
        for qid in (keep, unsure):
            assert db.session.get(MockJAMBQuestion, qid).needs_image is True
        from utils import mock_figures
        mock_figures.sync(force=True)                 # a cleared question stays cleared
        assert db.session.get(MockJAMBQuestion, clear).needs_image is False


def test_ai_check_never_clears_image_required(app, monkeypatch):
    seen = []
    sid, ids = _seed(app, ['Name the organ labelled X.'], image_required=True)
    _fake(monkeypatch, lambda r: {'needed': False, 'confident': True, 'why': 'x'}, seen)
    c = _admin(app)
    j = c.post('/mock-jamb/bank/needs-images/ai-check',
               data={'_csrf_token': _csrf(c), 'question_ids': str(ids[0])}).get_json()
    assert j['cleared'] == [] and j['kept'][0]['id'] == ids[0] and seen == []


def test_ai_check_all_matching_walks_in_batches(app, monkeypatch):
    from utils import needs_image_ai as ai
    monkeypatch.setattr(ai, 'BATCH', 2)
    sid, ids = _seed(app, ['Use the graph shown, item %d.' % i for i in range(5)])
    seen = []
    _fake(monkeypatch, lambda r: {'needed': True, 'confident': True, 'why': 'graph'}, seen)
    c = _admin(app)
    tok, after, calls = _csrf(c), 0, 0
    while True:
        j = c.post('/mock-jamb/bank/needs-images/ai-check',
                   data={'_csrf_token': tok, 'scope': 'all', 'subject_id': sid, 'after': after}).get_json()
        calls += 1
        if j['checked']:
            after = j['after']
        if j['done']:
            break
        assert calls < 10
    assert sorted(seen) == sorted(ids) and calls == 3


def test_ai_check_without_key_says_so(app, monkeypatch):
    from utils import needs_image_ai as ai
    monkeypatch.setattr(ai, 'config', lambda: (False, 'No AI key is set up.'))
    sid, ids = _seed(app, ['From the figure, find y.'])
    c = _admin(app)
    r = c.post('/mock-jamb/bank/needs-images/ai-check', data={'_csrf_token': _csrf(c), 'question_ids': str(ids[0])})
    assert r.status_code == 400 and 'key' in r.get_json()['error']


def test_prompt_sends_only_question_content(app):
    from models import db
    from utils import needs_image_ai as ai
    sid, ids = _seed(app, ['<p>From the <b>graph</b>, find y.</p>'])
    with app.app_context():
        from models import MockJAMBQuestion
        q = db.session.get(MockJAMBQuestion, ids[0])
        p = ai._prompt([q], {sid: 'Physics'})
        assert 'From the graph , find y.' in p or 'From the graph, find y.' in p
        assert '<b>' not in p and '"subject": "Physics"' in p
    assert ai._extract('noise [{"id": 5, "needed": false, "confident": true, "why": "ok"}]') == \
        {5: {'needed': False, 'confident': True, 'why': 'ok'}}
    assert ai._extract('[{"id": 6}]')[6]['needed'] is True          # missing answer = keep


def test_needs_images_page_gives_the_app_labels_sources_and_passages(app, monkeypatch):
    """The staff app's Need a picture screen gets each question's topic label,
    myschool.ng link and passage in the page data (it can't call the
    template helpers)."""
    import flask
    from models import db, MockJAMBPassage, MockJAMBQuestion
    sid, ids = _seed(app, ['From the diagram above, find x.'])
    with app.app_context():
        pa = MockJAMBPassage(subject_id=sid, title='Read this', body='Once upon a time.')
        db.session.add(pa); db.session.flush()
        q = db.session.get(MockJAMBQuestion, ids[0]); q.passage_id = pa.id; q.topic = 'Mechanics'
        db.session.commit()
    seen = {}
    orig = flask.templating._render

    def spy(app_, template, context):
        if template.name == 'mock_jamb/needs_images.html':
            seen.update(context)
        return orig(app_, template, context)
    monkeypatch.setattr(flask.templating, '_render', spy)
    c = _admin(app)
    assert c.get(f'/mock-jamb/bank/needs-images?subject_id={sid}').status_code == 200
    assert seen['passages'][ids[0]] == {'title': 'Read this', 'body': 'Once upon a time.'}
    assert 'myschool.ng' in seen['sources'][ids[0]] and seen['source_exact'][ids[0]] is False
    assert 'Mechanics' in seen['labels'][ids[0]]
