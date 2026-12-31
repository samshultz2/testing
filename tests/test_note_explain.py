"""'Explain this' on a highlighted line of a topic's notes."""
import uuid

import pytest

from models import db, Student, Subject, TopicNote, NoteExplanation
from utils import note_explain as ne
from tests.test_study_more import four  # noqa: F401  (fixture)

BODY = ("## Osmosis\n"
        "- Osmosis is the movement of water molecules from a region of high water potential to a region of low "
        "water potential through a partially permeable membrane.\n"
        "- The pressure is \\(P = \\frac{F}{A}\\) and plasmolysis happens in a hypertonic solution.\n")
ANSWER = ("## What it means\nWater moves across the membrane.\n## Why it is so\nWater potential, $\\Psi = P + S$.\n"
          "## Example\nRaisins swell in water.\n## In the exam\nDon't confuse it with diffusion.")


@pytest.fixture
def note(app, four):
    _c, sids, stid = four
    sid = sids[0]
    with app.app_context():
        topic = 'Osmosis ' + uuid.uuid4().hex[:4]
        db.session.add(TopicNote(subject_id=sid, topic=topic, body=BODY, status='published', source='staff'))
        db.session.commit()
    yield sid, topic, stid
    with app.app_context():
        NoteExplanation.query.filter_by(subject_id=sid).delete()
        TopicNote.query.filter_by(subject_id=sid, topic=topic).delete()
        db.session.commit()


def _on(monkeypatch):
    from utils import study_work
    monkeypatch.setattr(study_work, 'ai_on', lambda: True)


def test_explains_a_line_once_then_from_the_saved_copy(app, note, monkeypatch):
    sid, topic, stid = note
    _on(monkeypatch)
    calls = []

    def fake(subject, t, text, context):
        calls.append((subject, t, text, context))
        return ANSWER
    line = 'movement of water molecules from a region of high water potential'
    with app.app_context():
        st, subj = db.session.get(Student, stid), db.session.get(Subject, sid)
        r = ne.explain(st, subj, topic, line, 'Osmosis is the movement of water molecules from a region', ask_fn=fake)
        assert r['status'] == 'ok' and not r['cached']
        assert '<h3' in r['html'] and '$' not in r['body'] and '\\(\\Psi = P + S\\)' in r['body']
        # only notes content went to the AI: subject name, topic, the line and its paragraph
        assert calls[0][0] == subj.name and calls[0][2] == line
        # the same line (spacing/case aside), by anyone: saved copy, no new AI call
        again = ne.explain(st, subj, topic, '  Movement of water molecules from a region of HIGH water potential ',
                           ask_fn=lambda *a: pytest.fail('asked the AI again'))
        assert again['status'] == 'ok' and again['cached']
        assert NoteExplanation.query.filter_by(subject_id=sid).one().uses == 2


def test_refuses_text_not_in_the_notes_and_other_cases(app, note, monkeypatch):
    sid, topic, stid = note
    never = lambda *a: pytest.fail('asked the AI')
    with app.app_context():
        st, subj = db.session.get(Student, stid), db.session.get(Subject, sid)
        # AI off
        assert ne.explain(st, subj, topic, 'partially permeable membrane', ask_fn=never)['status'] == 'off'
        _on(monkeypatch)
        # not from the notes: can't be used as a chatbot
        assert ne.explain(st, subj, topic, 'write me an essay about football', ask_fn=never)['status'] == 'notfound'
        assert ne.explain(st, subj, topic, 'ab', ask_fn=never)['status'] == 'short'
        assert ne.explain(st, subj, topic, 'water ' * 300, ask_fn=never)['status'] == 'long'
        # maths copied out of drawn formulae is a bit garbled: most words are enough
        assert ne.explain(st, subj, topic, 'The pressure is P = F A and plasmolysis happens',
                          ask_fn=lambda *a: ANSWER)['status'] == 'ok'
        # the AI failed: nothing saved, can try again
        assert ne.explain(st, subj, topic, 'hypertonic solution', ask_fn=lambda *a: None)['status'] == 'failed'
        assert NoteExplanation.query.filter_by(subject_id=sid, text='hypertonic solution').count() == 0
        # no daily limit: one student can ask for many in a day
        for line in ('partially permeable membrane', 'region of low water potential', 'plasmolysis happens',
                     'hypertonic solution', 'water molecules'):
            assert ne.explain(st, subj, topic, line, ask_fn=lambda *a: ANSWER)['status'] == 'ok'


def test_prompt_asks_for_a_memory_aid_that_matches_the_list():
    p = ne._PROMPT
    assert '## Easy way to remember' in p and 'mnemonic' in p
    assert 'same order' in p and 'never leave out, add or reorder' in p


def test_tidy_turns_dollars_into_brackets():
    assert ne.tidy('Area $A = \\pi r^2$ and $$E = mc^2$$') == 'Area \\(A = \\pi r^2\\) and \\[E = mc^2\\]'


def test_routes(app, note, monkeypatch):
    sid, topic, stid = note
    _on(monkeypatch)
    monkeypatch.setattr(ne, 'ask', lambda *a: ANSWER)
    from tests.test_api_v1_study_more import _tok
    from tests.test_api_v1_auth import _h
    c = app.test_client()
    tok = _tok(app, c, stid)
    r = c.get('/api/v1/study/subjects/%d/notes?topic=%s' % (sid, topic), headers=_h(tok))
    assert r.status_code == 200 and r.get_json()['ai_explain'] is True
    r = c.post('/api/v1/study/subjects/%d/notes/explain' % sid, json={'topic': topic, 'text': 'partially permeable membrane'},
               headers=_h(tok))
    assert r.get_json()['status'] == 'ok' and '<h3' in r.get_json()['html']
    r = c.post('/api/v1/study/subjects/%d/notes/explain' % sid, json={'topic': topic, 'text': 'tell me a joke please now'},
               headers=_h(tok))
    assert r.get_json()['status'] == 'notfound'


def test_website_route_and_page(app, note, four, monkeypatch):
    sid, topic, stid = note
    client, _sids, _st = four
    _on(monkeypatch)
    monkeypatch.setattr(ne, 'ask', lambda *a: ANSWER)
    page = client.get('/exam/mock-jamb/study/%d/notes?topic=%s' % (sid, topic))
    assert page.status_code == 200 and b'Explain this' in page.data
    r = client.post('/exam/mock-jamb/study/%d/notes/explain' % sid, json={'topic': topic, 'text': 'water potential'},
                    headers={'X-CSRFToken': 'tok'})
    assert r.status_code == 200 and r.get_json()['status'] == 'ok'


def test_formula_gets_shortcut_section_and_fastest_way(monkeypatch):
    """A highlighted formula gets a shortcut formula and the fastest multiple-choice route."""
    sent = {}

    class R:
        stop_reason = 'end_turn'
        content = [type('B', (), {'text': '## What it means\nx'})()]
    from utils import ai_tag_params, study_work
    monkeypatch.setattr(study_work, '_ai_cfg', lambda: {'key': 'x', 'model': 'm'})
    monkeypatch.setattr(ai_tag_params, 'create', lambda c, m, mt, messages: sent.update(p=messages[0]['content']) or R())
    ne.ask('Physics', 'Motion', r'\( v = u + at \)', '')
    assert '## Shortcut formula and fastest way' in sent['p'] and 'competition' in sent['p']
    assert 'What each letter stands for' in sent['p'] and 'SI unit' in sent['p']
    ne.ask('Biology', 'Cells', 'Osmosis is the movement of water', '')
    assert 'Shortcut formula' not in sent['p'] and '## Easy way to remember' in sent['p']
    assert ne.from_notes(r'\( v = u + at \)', {'v', 'u', 'at'}) and not ne.from_notes(r'\( x + y \)', {'a'})


def test_app_copy_of_the_selection_code_is_up_to_date():
    import subprocess
    import sys
    assert subprocess.run([sys.executable, 'scripts/build_note_select.py', '--check']).returncode == 0, \
        'run: python scripts/build_note_select.py'
