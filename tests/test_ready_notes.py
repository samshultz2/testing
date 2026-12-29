"""Ready-made subject notes (utils.ready_notes): installed once per version as
published notes under the coded topic names and matching bank topics; teacher
notes and teacher deletions are respected; AI notes are replaced."""
import json
import uuid

import pytest

from models import db, Subject, MockJAMBQuestion, TopicNote, SchoolSettings


@pytest.fixture
def biology(app):
    from utils import ready_notes
    with app.app_context():
        s = Subject(name='Biology ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        for i, t in enumerate(['Photosynthesis', 'Photosynthesis', 'Cell Biology', 'Football']):
            db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN %s Q%d %s' % (t, i, uuid.uuid4().hex[:4]),
                                            option_a='a', option_b='b', correct_option='A', marks=1, topic=t))
        st = SchoolSettings.query.filter_by(key='ready_notes_installed').first()
        if st:
            db.session.delete(st)
        TopicNote.query.filter_by(subject_id=s.id).delete()
        db.session.commit()
        sid = s.id
    ready_notes.reset()
    yield sid
    with app.app_context():
        TopicNote.query.filter_by(subject_id=sid).delete()
        MockJAMBQuestion.query.filter(MockJAMBQuestion.subject_id == sid,
                                      MockJAMBQuestion.question_text.like('RN %')).delete(synchronize_session=False)
        st = SchoolSettings.query.filter_by(key='ready_notes_installed').first()
        if st:
            db.session.delete(st)
        db.session.delete(db.session.get(Subject, sid))
        db.session.commit()
    ready_notes.reset()


def _again(sid):
    from utils import ready_notes
    ready_notes.reset()
    ready_notes.ensure(sid)


def test_install_update_and_respect_teachers(app, biology):
    from utils import ready_notes, topic_notes as tn, topic_steps as ts
    from utils.ready_notes import biology as bio
    sid = biology
    with app.app_context():
        db.session.add(TopicNote(subject_id=sid, topic='Cell Biology', body='## Mine\n- x', status='published', source='staff'))
        db.session.add(TopicNote(subject_id=sid, topic='Living organisms', body='## AI\n- y', status='draft', source='ai'))
        db.session.commit()
        n = tn.note_for(sid, 'Nutrition')                      # note_for installs them
        assert n and n.status == 'published' and n.source == 'ready'
        assert tn.note_for(sid, 'Photosynthesis').body == n.body   # the bank's own topic name gets it too
        cb = tn.note_for(sid, 'Cell Biology')                    # earlier notes, a teacher's too, are replaced
        assert cb.source == 'ready' and cb.body == tn.note_for(sid, 'Living organisms').body
        assert tn.note_for(sid, 'Football') is None
        lo = tn.note_for(sid, 'Living organisms')
        assert lo.source == 'ready' and lo.status == 'published'      # AI notes replaced
        p = ts.parse(n.body)
        assert len(p['steps']) >= 10 and p['review']
        html = str(tn.render(n.body))
        assert 'tn-part' in html and 'Digestion in mammals' in html and 'Easy ways to remember' in html
        # a teacher edits one and deletes another; a new version leaves both alone
        n.body, n.source = n.body + '\n- teacher line', 'staff'
        db.session.delete(tn.note_for(sid, 'Living organisms'))
        db.session.commit()
        state = json.loads(SchoolSettings.get('ready_notes_installed'))
        state[str(sid)]['v'] = 'old'
        SchoolSettings.set('ready_notes_installed', json.dumps(state), 'string', '')
        db.session.commit()
        _again(sid)
        assert tn.note_for(sid, 'Nutrition').body.endswith('teacher line')
        assert tn.note_for(sid, 'Living organisms') is None
        # our unchanged earlier text is updated by a new version
        ph = tn.note_for(sid, 'Photosynthesis')
        ph.body = 'old ready text'
        state = json.loads(SchoolSettings.get('ready_notes_installed'))
        state[str(sid)]['fp']['Photosynthesis'] = ready_notes._sha('old ready text')
        state[str(sid)]['v'] = 'old'
        SchoolSettings.set('ready_notes_installed', json.dumps(state), 'string', '')
        db.session.commit()
        _again(sid)
        assert tn.note_for(sid, 'Photosynthesis').body.strip() == bio.topics()['Nutrition'].strip()


def test_every_biology_note_is_well_formed():
    import json as _j
    from utils.ready_notes import biology as bio, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = {t['name'] for s in _j.load(open('data/jamb_syllabi/biology.json'))['sections'] for t in s['topics']}
    assert set(bio.PLAN) <= coded and set(bio.KEYWORDS) <= coded
    for name, body in bio.topics().items():
        full, easy = tn.split(body)
        assert full.startswith(('## ', '# ')) and easy, name
        assert len(full.split()) > 700, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body))
    assert match('Biology', 'Digestion') == 'Nutrition' and match('Biology', 'Football') is None


def test_english_notes_replace_ai_and_earlier_notes(app):
    from models import Subject
    from utils import english_notes as en
    with app.app_context():
        s = Subject.query.filter_by(name='English Language').first()
        if s is None:
            s = Subject(name='English Language', is_active=True); db.session.add(s); db.session.flush()
        sid = s.id
        TopicNote.query.filter_by(subject_id=sid).delete()
        SchoolSettings.set(en.SETTING, '', 'string', '')
        db.session.add(TopicNote(subject_id=sid, topic='Vowels', body='old', status='draft', source='staff'))
        db.session.commit()
        __import__('utils.ready_notes', fromlist=['x']).reset(); en.ensure(sid)
        v = TopicNote.query.filter_by(subject_id=sid, topic='Vowels').first()
        assert v.body == en.NOTES['Vowels'].strip() + '\n' and v.status == 'published'   # first install replaces
        # after install: a teacher's own edit stays, AI notes are replaced
        v.body = 'teacher'
        c = TopicNote.query.filter_by(subject_id=sid, topic='Rhymes').first()
        c.body, c.source = 'ai text', 'ai'
        SchoolSettings.set(en.SETTING, '1:%d' % sid, 'string', '')
        db.session.commit()
        __import__('utils.ready_notes', fromlist=['x']).reset(); en.ensure(sid)
        assert TopicNote.query.filter_by(subject_id=sid, topic='Vowels').first().body == 'teacher'
        assert TopicNote.query.filter_by(subject_id=sid, topic='Rhymes').first().body == en.NOTES['Rhymes'].strip() + '\n'
        TopicNote.query.filter_by(subject_id=sid).delete()
        SchoolSettings.set(en.SETTING, '', 'string', '')
        db.session.commit()


def test_checked_only_within_one_request(app):
    from utils import ready_notes
    with app.app_context():
        assert ready_notes.seen('ready', 7) is False
        assert ready_notes.seen('ready', 7) is True        # same request: not checked twice
    with app.app_context():
        assert ready_notes.seen('ready', 7) is False       # a new request looks at the database again


def test_install_at_deploy_for_a_school_database(tmp_path):
    """The deploy step installs the notes in a school's database with nobody
    opening a subject."""
    from utils import tenant_admin
    url = 'sqlite:///' + str(tmp_path / 'school.db')
    app = tenant_admin.tenant_app(url)
    with app.app_context():
        db.create_all()
        b = Subject(name='Biology', is_active=True); e = Subject(name='English Language', is_active=True)
        m = Subject(name='Mathematics', is_active=True)
        db.session.add_all([b, e, m]); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=b.id, question_text='Which organelle?', option_a='a', option_b='b',
                                        option_c='c', option_d='d', correct_option='A', marks=1, topic='Cell Biology'))
        db.session.add(TopicNote(subject_id=b.id, topic='Nutrition', body='old', status='draft', source='staff'))
        db.session.commit()
    res = tenant_admin.install_ready_notes(url)
    assert res == {'Biology': 'ok', 'English Language': 'ok', 'Mathematics': 'ok'}
    with app.app_context():
        bid = Subject.query.filter_by(name='Biology').first().id
        n = TopicNote.query.filter_by(subject_id=bid, topic='Nutrition').first()
        assert n.source == 'ready' and n.status == 'published'
        assert TopicNote.query.filter_by(subject_id=bid, status='published').count() >= 24
        assert TopicNote.query.filter_by(subject_id=bid, topic='Cell Biology').first() is not None
        eid = Subject.query.filter_by(name='English Language').first().id
        assert TopicNote.query.filter_by(subject_id=eid, topic='Vowels').first().status == 'published'
    assert tenant_admin.install_ready_notes(url) == {'Biology': 'ok', 'English Language': 'ok', 'Mathematics': 'ok'}   # again: harmless


def test_subject_known_by_its_syllabus_and_the_install_is_reported(app, auth_client, monkeypatch):
    """A Biology subject with an unusual name is still found (by name or by the
    JAMB syllabus attached to it), the result is recorded, a teacher sees it on
    the Topic notes page and can install again."""
    from models import MockJAMBSyllabus
    from utils import ready_notes, study
    from tests.conftest import auth_csrf
    with app.app_context():
        odd = Subject(name='Biological Science ' + uuid.uuid4().hex[:4], is_active=True)
        coded = Subject(name='Life Sci ' + uuid.uuid4().hex[:4], is_active=True)
        maths = Subject(name='Further Maths ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add_all([odd, coded, maths]); db.session.flush()
        db.session.add(MockJAMBSyllabus(subject_id=coded.id, subject_name='Biology', code='JAMB-BIO', prefix='BIO'))
        db.session.add(TopicNote(subject_id=coded.id, topic='Living organisms', body='## Key ideas\n- ai', status='published', source='ai'))
        db.session.commit()
        ids = odd.id, coded.id, maths.id
        assert ready_notes.module_for_subject(odd) is not None
        assert ready_notes.module_for_subject(coded) is not None
        assert ready_notes.module_for_subject(maths).__name__.endswith('further_mathematics')   # not Maths' notes
        ready_notes.reset(); ready_notes.ensure(coded.id)
        lo = TopicNote.query.filter_by(subject_id=coded.id, topic='Living organisms').first()
        assert lo.source == 'ready' and 'Key ideas' not in lo.body
        st = ready_notes.status(coded.id)
        assert st['ok'] and st['topics'] >= 24 and st['at']
        sub = db.session.get(Subject, coded.id)
    monkeypatch.setattr(study, 'subjects_for_staff', lambda: [db.session.get(Subject, ids[1])])
    page = auth_client.get('/mock-jamb/study/notes?subject_id=%d' % ids[1]).get_data(as_text=True)
    assert 'Ready-made notes for' in page and 'topics live for students' in page
    with app.app_context():                         # a teacher's AI rewrite later; install again puts ours back
        n = TopicNote.query.filter_by(subject_id=ids[1], topic='Nutrition').first()
        n.body, n.source = 'ai again', 'ai'
        db.session.commit()
    tok = auth_csrf(auth_client)
    r = auth_client.post('/mock-jamb/study/notes/ready-install', data={'_csrf_token': tok, 'subject_id': ids[1]})
    assert r.status_code in (200, 302, 303)
    with app.app_context():
        assert TopicNote.query.filter_by(subject_id=ids[1], topic='Nutrition').first().source == 'ready'
        for sid in ids:
            TopicNote.query.filter_by(subject_id=sid).delete()
        MockJAMBSyllabus.query.filter_by(subject_id=ids[1]).delete()
        for sid in ids:
            db.session.delete(db.session.get(Subject, sid))
        db.session.commit()


def test_one_bad_topic_does_not_stop_the_rest(app, biology, monkeypatch):
    from utils import ready_notes
    real = ready_notes._targets
    def bad_targets(*a, **k):
        out = dict(real(*a, **k))
        out['X' * 200] = 'too long'             # skipped (topic name too long), never fatal
        return out
    monkeypatch.setattr(ready_notes, '_targets', bad_targets)
    with app.app_context():
        ready_notes.reset(); ready_notes.ensure(biology)
        assert TopicNote.query.filter_by(subject_id=biology, source='ready').count() >= 24
        assert ready_notes.status(biology)['ok']


def test_every_chemistry_note_is_well_formed():
    import json as _j
    from utils.ready_notes import chemistry as chem, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/chemistry.json'))['sections'] for t in s['topics']]
    notes = chem.topics()
    assert set(notes) == set(coded) == set(chem.KEYWORDS)       # every coded topic has notes
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith(('## ', '# ')) and easy, name
        assert len(full.split()) > 700, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        html = str(tn.render(body))
        assert '<script' not in html and '| ---' not in html and '|---|' not in html, name
    assert 'PV = nRT' in notes['Gas laws'] and '96 500' in notes['Electrolysis']
    assert match('Chemistry', 'Mole concept') == 'Chemical combination'
    assert match('Chemistry', 'Electrochemistry') == 'Electrolysis'
    assert match('Chemistry', 'Football') is None


def test_chemistry_notes_install_for_a_chemistry_subject(app):
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Titration'))
        db.session.commit()
        sid = s.id
        try:
            ready_notes.reset()
            n = tn.note_for(sid, 'Gas laws')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Titration').body == tn.note_for(sid, 'Acids, bases and salts').body
            assert TopicNote.query.filter_by(subject_id=sid, source='ready').count() >= 28
            assert ready_notes.status(sid)['ok']
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_physics_note_is_well_formed():
    import json as _j
    from utils.ready_notes import physics as phy, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/physics.json'))['sections'] for t in s['topics']]
    notes = phy.topics()
    assert set(notes) == set(coded) == set(phy.KEYWORDS)        # every coded topic has notes
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith(('## ', '# ')) and easy, name
        assert len(full.split()) > 700, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        html = str(tn.render(body))
        assert '<script' not in html and '| ---' not in html and '|---|' not in html, name
    assert 'v = fλ' in notes['Production and propagation'] and 'F = ma' in notes["Newton's laws of motion"]
    assert 'PV = nRT' in notes['Gas laws'] and 'V = IR' in notes['Current electricity']
    assert 'm = zIt' in notes['Liquids'] and 'Expansion of liquids' in notes['Liquids']   # both "Liquids" topics
    assert match('Physics', 'Electrolysis') == 'Liquids'
    assert match('Physics', 'Cathode rays') == 'Gases'
    assert match('Physics', 'Photoelectric effect') == 'Elementary modern physics'
    assert match('Physics', "Ohm's law") == 'Current electricity'
    assert match('Physics', 'Football') is None


def test_physics_notes_install_for_a_physics_subject(app):
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Transformers'))
        db.session.commit()
        sid = s.id
        try:
            ready_notes.reset()
            n = tn.note_for(sid, 'Gas laws')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Transformers').body == tn.note_for(sid, 'Electromagnetic induction').body
            assert TopicNote.query.filter_by(subject_id=sid, source='ready').count() >= 64
            assert ready_notes.status(sid)['ok']
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_mathematics_note_is_well_formed():
    import json as _j
    from utils.ready_notes import mathematics as mth, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/mathematics.json'))['sections'] for t in s['topics']]
    notes = mth.topics()
    assert set(notes) == set(coded) == set(mth.KEYWORDS)        # every coded topic has notes
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith(('## ', '# ')) and easy, name
        assert len(full.split()) > 700, name
        assert '\\(' in full and '**Example:**' in full, name   # Maths format: LaTeX and worked examples
        assert '$' not in body, name                              # the CBT MathJax reads $ as maths
        assert body.count('\\(') == body.count('\\)'), name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        html = str(tn.render(body))
        assert '<script' not in html and '| ---' not in html and '|---|' not in html, name
    assert 'b^2 - 4ac' in notes['Polynomials'] and 'ad - bc' in notes['Matrices and Determinants']
    assert match('Mathematics', 'Quadratic equations') == 'Polynomials'
    assert match('Maths', 'Standard deviation') == 'Measures of Dispersion'
    assert match('General Mathematics', 'Latitudes and longitudes') == 'Mensuration'
    assert match('Mathematics', 'Football') is None


def test_mathematics_notes_install_but_not_for_further_maths(app):
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='Mathematics ' + uuid.uuid4().hex[:4], is_active=True)
        f = Subject(name='Further Mathematics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add_all([s, f]); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Sequence and series'))
        db.session.commit()
        sid, fid = s.id, f.id
        try:
            ready_notes.reset()
            n = tn.note_for(sid, 'Progression')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Sequence and series').body == n.body
            assert TopicNote.query.filter_by(subject_id=sid, source='ready').count() >= 23
            fm = ready_notes.module_for_subject(db.session.get(Subject, fid))
            assert fm is not None and fm.__name__.endswith('further_mathematics')   # its own notes, not Maths'
            assert ready_notes.module_for_subject(Subject(name='Physical and Health Education')) is None
        finally:
            TopicNote.query.filter(TopicNote.subject_id.in_([sid, fid])).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid)); db.session.delete(db.session.get(Subject, fid))
            db.session.commit()
            ready_notes.reset()


def test_shortcuts_tab_for_maths_physics_chemistry():
    from utils.ready_notes import shortcuts_for, mathematics, physics, chemistry
    from utils import topic_notes as tn
    for m in (mathematics, physics, chemistry):
        assert set(m.SHORTCUTS) == set(m._PARTS)                     # every topic has shortcuts
        for part, md in m.SHORTCUTS.items():
            assert md.strip().startswith('## ⚡') and len(md.split()) > 40, part
            assert '$' not in md and md.count('\\(') == md.count('\\)'), part
            assert '<script' not in str(tn.render(md)), part
        for name in m.topics():                                       # shortcuts are not inside the notes
            assert '## ⚡' not in m.topics()[name] and 'Exam shortcuts' not in m.topics()[name], name
    fast = shortcuts_for(Subject(name='Mathematics'), 'Sequence and series')
    assert 'Common difference' in fast and 'Sum to infinity' in fast
    assert 'Le Chatelier' in shortcuts_for(Subject(name='Chemistry'), 'Chemical equilibria')
    assert '# Expansion of liquids' in shortcuts_for(Subject(name='Physics'), 'Liquids')     # two parts
    assert 'AS × AS' in shortcuts_for(Subject(name='Biology'), 'Genetics')
    assert 'Swap, flip signs' in shortcuts_for(Subject(name='Further Mathematics'), 'Matrices')
    assert 'Common difference' not in shortcuts_for(Subject(name='Further Mathematics'), 'Matrices')
    assert shortcuts_for(Subject(name='Mathematics'), 'Football') == ''


def test_every_further_mathematics_note_is_well_formed():
    import json as _j
    from utils.ready_notes import further_mathematics as fm, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/further_mathematics.json'))['sections']
             for t in s['topics']]
    notes = fm.topics()
    assert set(notes) == set(coded) == set(fm.KEYWORDS) == set(fm.SHORTCUTS)   # every coded topic
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 700, name
        assert '\\(' in full and '**Example:**' in full and '**Answer:**' in full, name
        assert '$' not in body and body.count('\\(') == body.count('\\)'), name
        assert body.count('\\[') == body.count('\\]'), name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        html = str(tn.render(body))
        assert '<script' not in html, name
        assert '## ⚡' not in body, name
    for part, md in fm.SHORTCUTS.items():
        assert md.strip().startswith('## ⚡') and len(md.split()) > 40, part
        assert '$' not in md and md.count('\\(') == md.count('\\)'), part
    assert match('Further Mathematics', 'Partial fractions') == 'Rational Functions'
    assert match('Further Maths', "Lami's theorem") == 'Statics'
    assert match('Further Mathematics', 'Projectiles') == 'Dynamics'
    assert match('Further Mathematics', 'Football') is None


def test_every_economics_note_is_well_formed():
    import json as _j
    from utils.ready_notes import economics as eco, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/economics.json'))['sections'] for t in s['topics']]
    notes = eco.topics()
    assert set(notes) == set(coded) == set(eco.KEYWORDS)        # every coded topic has notes
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body and body.count('\\(') == body.count('\\)'), name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert '1 - MPC' in notes['National Income'] and 'MV = PT' in notes['Money and Inflation']
    assert match('Economics', 'Elasticity of demand') == 'The Theory of Demand'
    assert match('Econs', 'Balance of payments') == 'International Trade'
    assert match('Economics', 'Sole proprietorship') == 'Business Organizations'
    assert match('Economics', 'Football') is None


def test_economics_notes_and_shortcuts_but_not_for_home_economics(app):
    from utils import ready_notes, topic_notes as tn
    from utils.ready_notes import economics, shortcuts_for
    for part, md in economics.SHORTCUTS.items():
        assert part in economics._PARTS and md.strip().startswith('## ⚡') and len(md.split()) > 40, part
        assert '$' not in md, part
    for name, body in economics.topics().items():
        assert '## ⚡' not in body, name
    assert 'k = 1 ÷ MPS' in shortcuts_for(Subject(name='Economics'), 'Multiplier')
    assert shortcuts_for(Subject(name='Home Economics'), 'Food and nutrition') == ''
    assert ready_notes.module_for_subject(Subject(name='Home Economics')) is None
    with app.app_context():
        s = Subject(name='Economics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Elasticity'))
        db.session.commit()
        sid = s.id
        try:
            ready_notes.reset()
            n = tn.note_for(sid, 'The Theory of Demand')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Elasticity').body == n.body
            assert TopicNote.query.filter_by(subject_id=sid, source='ready').count() >= 23
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_export_questions_of_subjects_without_notes(app):
    import importlib.util
    spec = importlib.util.spec_from_file_location('exq', 'scripts/export_note_questions.py')
    exq = importlib.util.module_from_spec(spec); spec.loader.exec_module(exq)
    with app.app_context():
        s = Subject(name='Islamic Studies', is_active=True)
        db.session.add(s); db.session.flush()
        tag = uuid.uuid4().hex[:6]
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='What is the first pillar of Islam? ' + tag,
                                        option_a='Shahada', option_b='Zakat', correct_option='A',
                                        marks=1, topic='Pillars of Islam'))
        db.session.commit()
        sid = s.id
        try:
            assert 'islamic studies' not in exq.export(None)           # default: only subjects with notes
            rows = exq.export({'islamic studies'})['islamic studies']['Pillars of Islam']
            row = next(r for r in rows if r['q'].endswith(tag))
            assert row['ans'] == 'A' and row['opts']['A'] == 'Shahada'
        finally:
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()


def test_every_government_note_is_well_formed():
    import json as _j
    from utils.ready_notes import government as gov, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/government.json'))['sections'] for t in s['topics']]
    notes = gov.topics()
    assert len(coded) == 33 and set(notes) == set(coded) == set(gov.KEYWORDS)
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'Lyttleton' in notes['Constitutional Development in Nigeria']
    assert match('Government', 'Rule of law') == 'Principles of Democratic Government'
    assert match('Govt', 'Indirect rule') == 'Imperialist Penetration'
    assert match('Government', 'Creation of states') == 'The Structure and Workings of Nigerian Federalism'
    assert match('Government', 'ECOWAS') == 'International Organizations'
    assert match('Government', 'NEPAD') == "Nigeria's Relations with African Countries"
    assert match('Government', 'Football') is None


def test_government_notes_and_shortcuts(app):
    from utils import ready_notes, topic_notes as tn
    from utils.ready_notes import government, shortcuts_for
    for part, md in government.SHORTCUTS.items():
        assert part in government._PARTS and md.strip().startswith('## ⚡') and len(md.split()) > 40, part
        assert '$' not in md, part
    for name, body in government.topics().items():
        assert '## ⚡' not in body, name
    assert 'Lusaka' in shortcuts_for(Subject(name='Government'), "Nigeria's Relations with African Countries")
    with app.app_context():
        s = Subject(name='Government ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Military rule'))
        db.session.commit()
        sid = s.id
        try:
            ready_notes.reset()
            n = tn.note_for(sid, 'The Military in Nigerian Politics')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Military rule').body == n.body
            assert TopicNote.query.filter_by(subject_id=sid, source='ready').count() >= 33
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_a_syllabus_label_must_start_with_the_subject(app):
    """'phy' inside 'Geography' or 'mat' inside 'Information Technology' is not
    Physics or Maths; notes an earlier version put there wrongly come out
    again, but a teacher's edit of one stays."""
    from models import MockJAMBSyllabus
    from utils import ready_notes
    with app.app_context():
        g = Subject(name='Infotech ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(g); db.session.flush()
        syl = MockJAMBSyllabus(subject_id=g.id, subject_name='Information Technology')
        db.session.add(syl); db.session.flush()
        gid = g.id
        try:
            assert ready_notes.module_for_subject(g) is None
            syl.subject_name = 'Geography'
            db.session.flush()
            assert ready_notes.module_for_subject(g).__name__.endswith('geography')
            syl.subject_name = 'PHY'
            db.session.flush()
            assert ready_notes.module_for_subject(g).__name__.endswith('physics')
            syl.subject_name = 'Information Technology'
            db.session.flush()
            # as an earlier version left it: Physics notes installed in another subject
            body = 'Physics note\n'
            mine = TopicNote(subject_id=gid, topic='Waves', body=body, status='published', source='ready')
            edited = TopicNote(subject_id=gid, topic='Light', body='a teacher changed this\n', status='published',
                               source='ready')
            db.session.add_all([mine, edited])
            st = json.loads(SchoolSettings.get('ready_notes_installed', '') or '{}')
            st[str(gid)] = {'v': '7', 'm': 'physics', 'fp': {'Waves': ready_notes._sha(body),
                                                             'Light': ready_notes._sha('old')}}
            SchoolSettings.set('ready_notes_installed', json.dumps(st), 'string', 'x')
            db.session.commit()
            res = ready_notes.install_all()
            assert 'failed' not in str(res)
            assert TopicNote.query.filter_by(subject_id=gid, topic='Waves').first() is None
            assert TopicNote.query.filter_by(subject_id=gid, topic='Light').first() is not None
            assert str(gid) not in json.loads(SchoolSettings.get('ready_notes_installed', '') or '{}')
        finally:
            TopicNote.query.filter_by(subject_id=gid).delete()
            MockJAMBSyllabus.query.filter_by(subject_id=gid).delete()
            db.session.delete(db.session.get(Subject, gid))
            db.session.commit()
            ready_notes.reset()


def test_tables_in_notes():
    from utils.topic_notes import render
    html = str(render('Before\n| A | B |\n|---|---|\n| <b>x</b> | **y** |\nAfter'))
    assert '<table' in html and '<th' in html and '&lt;b&gt;x' in html and '<b>y</b>' in html
    assert html.index('Before') < html.index('<table') < html.index('After')


def test_steps_carry_the_full_notes_they_stand_for():
    from utils.ready_notes import chemistry as chem, physics as phy, biology as bio
    from utils import topic_steps as ts
    p = ts.parse(chem.topics()['Acids, bases and salts'])
    first = p['steps'][0]['md']
    assert 'ethanedioic' in first and 'highest conductivity' in first      # the full notes...
    assert first.rstrip().endswith(p['steps'][0]['trick'].rstrip())          # ...then the memory tricks
    assert 'Common traps' in p['review']
    for mod in (chem, phy, bio):                                             # every full section is in a step
        for name, body in mod.topics().items():
            p = ts.parse(body)
            for st in p['steps']:
                assert st['md'] != st['trick'] or len(p['steps']) > 4, name


def test_subscripts_in_notes_and_options():
    from utils.topic_notes import render
    from utils.mathtext import question_html
    html = str(render('- C_(b)V_(b), X_L = 2πfL, I_rms, \\(C_6H_{12}O_6\\), snake_case_word'))
    assert 'C<sub>b</sub>V<sub>b</sub>' in html and 'X<sub>L</sub>' in html and 'I<sub>rms</sub>' in html
    assert '\\(C_6H_{12}O_6\\)' in html and 'snake_case_word' in html
    assert str(question_html('NaOH _((aq))')) == 'NaOH<sub>(aq)</sub>'
    assert str(question_html('H ₂SO _(4(aq))')) == 'H₂SO<sub>4(aq)</sub>'


def test_export_note_questions(app):
    import importlib.util
    spec = importlib.util.spec_from_file_location('exq', 'scripts/export_note_questions.py')
    exq = importlib.util.module_from_spec(spec); spec.loader.exec_module(exq)
    from utils import ready_notes
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='Which acid is dibasic? ' + uuid.uuid4().hex[:6],
                                        option_a='HCl', option_b='ethanedioic acid', correct_option='B', marks=1,
                                        topic='Acids, bases and salts'))
        db.session.commit()
        sid = s.id
        try:
            ready_notes.reset()
            data = exq.export({'chemistry'})
            rows = [r for r in data['chemistry']['Acids, bases and salts'] if r['q'].startswith('Which acid is dibasic')]
            assert rows and rows[0]['ans'] == 'B' and rows[0]['opts']['B'] == 'ethanedioic acid'
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_more_facts_from_past_questions_land_in_the_notes():
    """Facts added from the question-bank audit (chem_more, bio_more, phy_more) must reach the notes."""
    import importlib, re
    from utils.ready_notes import chemistry, biology, physics
    checked = 0
    for subj, extra in ((chemistry, 'chem_more'), (biology, 'bio_more'), (physics, 'phy_more')):
        try:
            more = importlib.import_module('utils.ready_notes.' + extra).MORE
        except ImportError:
            continue
        notes = subj.topics()
        for part, adds in more.items():
            assert part in subj._PARTS, (extra, part)
            body = subj._PARTS[part]
            full = body.split('=== Easy ways')[0]
            for head, md in adds.items():
                assert re.search(r'(?m)^## %s[ \t]*$' % re.escape(head), full), (extra, part, head)
                first = md.strip().splitlines()[0][:60]
                assert first in full, (extra, part, head)
                assert any(first in n for n in notes.values()), (extra, part, head)
                checked += 1
    assert checked > 50


def test_every_commerce_note_is_well_formed():
    import json as _j
    from utils.ready_notes import commerce as com, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/commerce.json'))['sections'] for t in s['topics']]
    notes = com.topics()
    assert len(coded) == 16 and set(notes) == set(coded) == set(com.KEYWORDS)
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'uberrimae fidei' in notes['Aids-to-Trade'] and 'N43,750' in notes['Purchase and Sale of Goods']
    assert match('Commerce', 'Aids to Trade') == 'Aids-to-Trade'
    assert match('Commerce', 'Introduction to Commerce') == 'Commerce'
    assert match('Commerce', 'Business Finance & Institutions') == 'Financing Business'
    assert match('Commerce', 'Business Environment') == 'Business Environment and Social Responsibility'
    assert match('Commerce', 'Sole proprietorship') == 'Business Units'
    assert match('Commerce', 'Football') is None


def test_commerce_notes_install_but_not_in_computer_studies(app):
    from models import MockJAMBSyllabus
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='Commerce ' + uuid.uuid4().hex[:4], is_active=True)
        c = Subject(name='Comp ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add_all([s, c]); db.session.flush()
        db.session.add(MockJAMBSyllabus(subject_id=c.id, subject_name='COMP'))
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Insurance'))
        db.session.commit()
        sid, cid = s.id, c.id
        try:
            assert ready_notes.module_for_subject(c) is None
            ready_notes.reset()
            n = tn.note_for(sid, 'Aids-to-Trade')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Insurance').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            MockJAMBSyllabus.query.filter_by(subject_id=cid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.delete(db.session.get(Subject, cid))
            db.session.commit()
            ready_notes.reset()


def test_every_history_note_is_well_formed():
    import json as _j
    from utils.ready_notes import history as hist, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/history.json'))['sections'] for t in s['topics']]
    notes = hist.topics()
    assert len(coded) == 42 and set(notes) == set(coded) == set(hist.KEYWORDS)
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'Nwanyeruwa' in notes['Colonial Administration After the Amalgamation']
    assert 'Palaeography' in notes['Early Centres of Civilization'] or 'palaeography' in notes['Early Centres of Civilization']
    assert match('History', 'The Sokoto Jihad') == 'The Sokoto Caliphate'
    assert match('History', 'Indirect Rule') == 'Colonial Administration After the Amalgamation'
    assert match('History', 'Part II - West and North Africa') == 'Islamic Reform Movements and State Building in West Africa'
    assert match('History', 'Apartheid') == 'Apartheid in South Africa'
    assert match('History', 'Scramble for Africa') == 'The New Imperialism and European Occupation of Africa'
    assert match('History', 'Writing skills') is None


def test_history_notes_install_and_hist_syllabus_is_history(app):
    from models import MockJAMBSyllabus
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='History ' + uuid.uuid4().hex[:4], is_active=True)
        c = Subject(name='Hst ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add_all([s, c]); db.session.flush()
        db.session.add(MockJAMBSyllabus(subject_id=c.id, subject_name='HIST'))
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='The Gowon Era'))
        db.session.commit()
        sid, cid = s.id, c.id
        try:
            assert ready_notes.module_for_subject(c).__name__.endswith('.history')
            ready_notes.reset()
            n = tn.note_for(sid, 'The Gowon Regime')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'The Gowon Era').body == n.body
        finally:
            for x in (sid, cid):
                TopicNote.query.filter_by(subject_id=x).delete()
                MockJAMBQuestion.query.filter_by(subject_id=x).delete()
                MockJAMBSyllabus.query.filter_by(subject_id=x).delete()
                db.session.delete(db.session.get(Subject, x))
            db.session.commit()
            ready_notes.reset()


def test_every_crs_note_is_well_formed():
    import json as _j
    from utils.ready_notes import crs, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/christian_religious_studies.json'))['sections']
             for t in s['topics']]
    notes = crs.topics()
    assert len(coded) == 52 and set(notes) == set(crs.KEYWORDS) == set(coded)
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'Huldah' in notes['Religious Reforms in Judah']
    assert match('CRS', 'The Prophets') == 'Concern for Judah'
    assert match('CRS', 'Pentecost') == 'The Holy Spirit and the Mission of the Church'
    assert match('CRS', 'Writing skills') is None


def test_crs_notes_install_for_crs_and_crk(app):
    from utils import ready_notes, topic_notes as tn
    with app.app_context():
        s = Subject(name='CRK ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='The Prophets'))
        db.session.commit()
        sid = s.id
        try:
            assert ready_notes.module_for_subject(s).__name__.endswith('.crs')
            assert ready_notes.module_for('Islamic Studies') is None
            ready_notes.reset()
            n = tn.note_for(sid, 'Concern for Judah')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'The Prophets').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_literature_note_is_well_formed():
    import json as _j
    from utils.ready_notes import literature, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = {t['name'] for s in _j.load(open('data/jamb_syllabi/literature_in_english.json'))['sections']
             for t in s['topics']}
    notes = literature.topics()
    assert len(coded) == 9 and set(notes) == set(literature.KEYWORDS) == coded
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'Bluntschli' in notes['Interpretation of the Prescribed Texts']
    assert 'Sabonville' in notes['Textual Analysis']
    assert match('Literature in English', 'Hamlet') == 'Interpretation of the Prescribed Texts'
    assert match('Literature in English', 'Kossoh Town Boy') == 'Textual Analysis'
    assert match('Literature in English', 'General Literary Terms and Principles') == 'Literary Terms'
    assert match('Literature in English', 'Writing skills') is None


def test_literature_notes_install_and_leave_english_alone(app):
    from utils import ready_notes, topic_notes as tn
    assert ready_notes.module_for('English Language') is None
    assert ready_notes.module_for('Use of English') is None
    assert ready_notes.module_for('Lit. in English').__name__.endswith('.literature')
    with app.app_context():
        s = Subject(name='Literature ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Othello'))
        db.session.commit()
        sid = s.id
        try:
            assert ready_notes.module_for_subject(s).__name__.endswith('.literature')
            ready_notes.reset()
            n = tn.note_for(sid, 'Interpretation of the Prescribed Texts')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Othello').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_geography_note_is_well_formed():
    import json as _j
    from utils.ready_notes import geography, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = {t['name'] for s in _j.load(open('data/jamb_syllabi/geography.json'))['sections']
             for t in s['topics']}
    notes = geography.topics()
    assert len(coded) == 24 and set(notes) == set(geography.KEYWORDS) == coded
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert 'Benguela' in notes['Water Bodies']
    assert 'Ajaokuta' in notes['Economic and Human Geography of Nigeria']
    assert match('Geography', 'Ocean currents') == 'Water Bodies'
    assert match('Geography', 'Practical Geography') == 'Maps'
    assert match('Geography', 'Regional Geography of Nigeria') == 'Broad Outline of Nigeria'


def test_every_agricultural_science_note_is_well_formed():
    import json as _j
    from utils.ready_notes import agricultural_science as agr, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = {t['name'] for s in _j.load(open('data/jamb_syllabi/agricultural_science.json'))['sections']
             for t in s['topics']}
    notes = agr.topics()
    assert len(coded) == 45 and set(notes) == set(agr.KEYWORDS) == coded
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert '114 days' in notes['Reproduction in Farm Animals']
    assert '37,037' in notes['Cropping Systems, Planting Patterns and Plant Densities']
    assert match('Agricultural Science', 'Agronomy') == 'Crop Husbandry'
    assert match('Agriculture', 'Animal Production') == 'Forms and Classification of Major Farm Animals in West Africa'
    assert match('Agric', 'Agricultural Ecology & Soil') == 'Agricultural Ecology'
    assert match('Agricultural Science', 'Land Tenure System') == 'Factors of Agricultural Production'


def test_agricultural_science_notes_install_for_an_agric_subject(app):
    from utils import ready_notes, topic_notes as tn
    for name in ('Agricultural Science', 'Agriculture', 'Agric', 'Agric Science', 'Agric. Science'):
        assert ready_notes.module_for(name).__name__.endswith('.agricultural_science'), name
    with app.app_context():
        s = Subject(name='Agric ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Soil profile'))
        db.session.commit()
        sid = s.id
        try:
            assert ready_notes.module_for_subject(s).__name__.endswith('.agricultural_science')
            ready_notes.reset()
            n = tn.note_for(sid, 'Rocks and Soil Formation')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Soil profile').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_accounting_note_is_well_formed():
    import json as _j
    from utils.ready_notes import accounting as acc, match
    from utils import topic_notes as tn, topic_steps as ts
    coded = {t['name'] for s in _j.load(open('data/jamb_syllabi/principles_of_accounts.json'))['sections']
             for t in s['topics']}
    notes = acc.topics()
    assert len(coded) == 18 and set(notes) == set(acc.KEYWORDS) == coded
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        assert 'Common traps' in full and 'Quick revision' in full, name
        assert '$' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    assert '₦744,800' in notes['Final Accounts of a Sole Trader/Proprietor']
    assert '₦12,530' in notes['Control Accounts']
    assert match('Accounting', 'Final Accounts') == 'Final Accounts of a Sole Trader/Proprietor'
    assert match('Principles of Accounts', 'Double Entry & Books of Account') == 'Principles of Double Entry'
    assert match('Accounting', 'Interpretation & Public Sector') == 'Public Sector Accounting'
    assert match('Accounting', 'Specialised Accounts') == 'Joint Venture Accounts'
    assert match('Accounting', 'No topic') is None


def test_accounting_notes_install_for_an_accounting_subject(app):
    from utils import ready_notes, topic_notes as tn
    for name in ('Accounting', 'Principles of Accounts', 'Financial Accounting', 'Book Keeping', 'Bookkeeping',
                 'Accountancy', 'Accounts', 'POA'):
        assert ready_notes.module_for(name).__name__.endswith('.accounting'), name
    with app.app_context():
        s = Subject(name='Accounting ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Final Accounts'))
        db.session.commit()
        sid = s.id
        try:
            assert ready_notes.module_for_subject(s).__name__.endswith('.accounting')
            ready_notes.reset()
            n = tn.note_for(sid, 'Final Accounts of a Sole Trader/Proprietor')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Final Accounts').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_geography_notes_install_for_a_geography_subject(app):
    from utils import ready_notes, topic_notes as tn
    assert ready_notes.module_for('Geography').__name__.endswith('.geography')
    with app.app_context():
        s = Subject(name='Geography ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='RN Q ' + uuid.uuid4().hex[:6], option_a='a',
                                        option_b='b', correct_option='A', marks=1, topic='Soil profile'))
        db.session.commit()
        sid = s.id
        try:
            assert ready_notes.module_for_subject(s).__name__.endswith('.geography')
            ready_notes.reset()
            n = tn.note_for(sid, 'Soils')
            assert n and n.source == 'ready' and n.status == 'published'
            assert tn.note_for(sid, 'Soil profile').body == n.body
        finally:
            TopicNote.query.filter_by(subject_id=sid).delete()
            MockJAMBQuestion.query.filter_by(subject_id=sid).delete()
            db.session.delete(db.session.get(Subject, sid))
            db.session.commit()
            ready_notes.reset()


def test_every_civic_education_note_is_well_formed():
    import json as _j
    from utils.ready_notes import civic_education as civ, match, shortcuts_for
    from utils import ready_notes, topic_notes as tn, topic_steps as ts
    coded = [t['name'] for s in _j.load(open('data/jamb_syllabi/civic_education.json'))['sections'] for t in s['topics']]
    notes = civ.topics()
    assert set(notes) == set(coded) == set(civ.KEYWORDS) == set(civ.SHORTCUTS)   # all 17 coded topics
    for name, body in notes.items():
        full, easy = tn.split(body)
        assert full.startswith('## ') and easy, name
        assert len(full.split()) > 600, name
        for part in ('Past questions, step by step', 'Common traps', 'Quick revision'):
            assert part in full, (name, part)
        assert '**Answer:**' in full and '🧠' in easy, name
        assert '$' not in body and '## ⚡' not in body, name
        p = ts.parse(body)
        assert len(p['steps']) >= 3, name
        assert all(len(s['md'].split()) > 40 for s in p['steps']), name
        assert '<script' not in str(tn.render(body)), name
    for part, md in civ.SHORTCUTS.items():
        assert md.strip().startswith('## ⚡') and len(md.split()) > 40, part
        assert 'Real past questions in seconds' in md and '$' not in md, part
    assert ready_notes.module_for_subject(Subject(name='Civic Education')).__name__.endswith('civic_education')
    assert 'Pyrates, 1952' in shortcuts_for(Subject(name='Civic Education'), 'Cultism')
    assert match('Civic Education', 'Cultism and its effects') == 'Cultism'
    assert match('Civic Education', 'Rule of law') == 'Democracy, Rule of Law and National Development'
    assert match('Civics', 'HIV/AIDS') == 'HIV/AIDS'
    assert match('Civic Education', 'Football') is None


def test_economics_government_crs_notes_have_worked_past_questions_and_quick_routes():
    """Every Economics, Government and CRS topic has real past questions worked
    step by step in its notes, and a Shortcuts entry ending with the same kind
    of questions answered in seconds."""
    import re
    from utils.ready_notes import crs, economics, government
    for m in (economics, government, crs):
        assert set(m.SHORTCUTS) == set(m._PARTS), m.__name__
        for part, body in m._PARTS.items():
            head, easy = body.split('=== Easy ways to remember ===')[0], body
            assert '## Past questions, step by step' in head, (m.__name__, part)
            pq = head.split('## Past questions, step by step')[1].split('\n## ')[0]
            assert re.search(r'^- (JAMB|WAEC) \d{4}', pq, re.M), (m.__name__, part)
            assert '**Answer:**' in pq, (m.__name__, part)
            assert head.index('## Past questions, step by step') < head.index('## Common traps'), part
            assert '## ⚡' not in body and '$' not in body, part
            sc = m.SHORTCUTS[part].strip()
            assert sc.startswith('## ⚡') and len(sc.split()) > 40 and '$' not in sc, part
            assert '## ⚡ Real past questions in seconds' in sc, part
            assert re.search(r'^- ⚡ (JAMB|WAEC) \d{4}', sc, re.M), part
            assert '🧠' in easy, part
    # a calculation is worked one step per line
    nat = economics._PARTS['National Income']
    assert '**Step 1:**' in nat and '**Step 4:**' in nat and '\\( Y = \\dfrac{350}{0.25}' in nat


def test_biology_commerce_notes_have_worked_past_questions_and_quick_routes():
    """Every Biology, Geography and Commerce part has real past questions worked step by
    step in its notes, and a Shortcuts entry ending with the same kind of
    questions answered in seconds."""
    import re
    from utils.ready_notes import accounting, agricultural_science, biology, geography
    mods = [accounting, agricultural_science, biology, geography]
    try:
        from utils.ready_notes import com_pq  # noqa: F401
        from utils.ready_notes import commerce
        mods.append(commerce)
    except ImportError:
        pass
    for m in mods:
        assert set(m.SHORTCUTS) == set(m._PARTS), m.__name__
        for part, body in m._PARTS.items():
            head = body.split('=== Easy ways to remember ===')[0]
            assert '## Past questions, step by step' in head, (m.__name__, part)
            pq = head.split('## Past questions, step by step')[1].split('\n## ')[0]
            assert re.search(r'^- (JAMB|WAEC) \d{4}', pq, re.M), (m.__name__, part)
            assert '**Answer:**' in pq and '**Step 1:**' in body, (m.__name__, part)
            assert head.index('## Past questions, step by step') < head.index('## Common traps'), part
            assert '## ⚡' not in body and '$' not in body, part
            sc = m.SHORTCUTS[part].strip()
            assert sc.startswith('## ⚡') and len(sc.split()) > 40 and '$' not in sc, part
            assert '## ⚡ Real past questions in seconds' in sc, part
            assert re.search(r'^- ⚡ (JAMB|WAEC) \d{4}', sc, re.M), part
            assert '🧠' in body, part
    # the population-density sum is worked one step per line
    pop = biology._PARTS['The ecology of populations']
    assert '**Step 1:**' in pop and '**Step 2:**' in pop and '2000}{200}' in pop
    # Geography: the halved-map scale is the corrected one, worked step by step
    sc = geography._PARTS['Scale and Measurement']
    assert '**1:100,000**' in sc and '50,000 × 2 = 100,000' in sc
    # Agric: plant population worked one step per line
    pp = agricultural_science._PARTS['Cropping Systems, Planting Patterns and Plant Densities']
    assert '7,200 ÷ 0.36 = 20,000' in pp
    # Accounts: the disposal loss and the bank reconciliation, one step per line
    fa = accounting._PARTS['Final Accounts of a Sole Trader/Proprietor']
    assert '**N17,000 loss**' in fa and '60\\,000 - 27\\,000 = 33\\,000' in fa
    assert '**₦20,461**' in accounting._PARTS['Bank Transactions and Reconciliation Statements']
    # memory lines sit inside the full notes, beside the list they help with
    for m, part, hook in ((biology, 'Excretion', 'Kids Use Big Umbrellas'),
                          (geography, 'The Earth as a Planet', 'My Very Educated Mother'),
                          (agricultural_science, 'Anatomy and Physiology of Farm Animals', 'Real Rabbits Only Act'),
                          (accounting, 'Principles of Double Entry', 'DEAD CLIC')):
        full = m._PARTS[part].split('## Past questions, step by step')[0]
        assert hook in full, part


def test_crs_shortcuts_show_for_crs(app):
    from utils.ready_notes import shortcuts_for
    from models import Subject
    with app.app_context():
        sc = shortcuts_for(Subject(name='Christian Religious Studies'), 'The Transfiguration')
        assert 'Moses' in sc and 'Real past questions in seconds' in sc


def test_english_notes_have_strong_weak_syllables_past_questions_and_shortcuts():
    """Word Stress explains strong and weak syllables (O/o boxes, schwa, weak
    forms of small words); every English note has real past questions worked
    step by step before its practice questions, and its own Shortcuts tab."""
    import re
    from models import Subject
    from utils import english_notes as en
    from utils.ready_notes import shortcuts_for
    ws = en.NOTES['Word Stress']
    for bit in ('## Strong and weak syllables', '## Stress patterns as boxes', '## Strong and weak forms of small words',
                '/bəˈnɑːnə/', '**extrude** (ex-TRUDE) is stressed on the second syllable', '### Strong and weak beats'):
        assert bit in ws, bit
    assert ws.index('## Strong and weak syllables') < ws.index('## Rule 1')
    eng = Subject(name='English Language')
    for t, body in en.NOTES.items():
        assert '## Past questions, step by step' in body, t
        if '## Try these' in body:
            assert body.index('## Past questions, step by step') < body.index('## Try these'), t
        pq = body.split('## Past questions, step by step')[1].split('\n## ')[0]
        assert re.search(r'^\d+\. (JAMB|WAEC) \d{4}', pq, re.M) and '**Answer:** **' in pq and '**Step 1:**' in pq, t
        sc = shortcuts_for(eng, t)
        assert sc.startswith('## ⚡') and '## ⚡ Real past questions in seconds' in sc, t
        assert en.fingerprint(body) not in en.OLD_BODIES.get(t, ()), t     # the new text is not mistaken for an old one
    assert shortcuts_for(eng, 'word stress') and shortcuts_for(eng, 'Comprehension') == ''
    # how to recognise strong and weak syllables, and memory lines for the rules and their exceptions
    for bit in ('SHUN – IC – IAL – IAN – IOUS – ITY', 'A weak tail can', 'Double letters guard a strong vowel',
                'A heavy middle holds the stress', 'Lazy tails', 'LUnatic CAtholic', 'aRITHmetic'):
        assert bit in ws, bit
    assert 'ARithmetic' not in ws
    # every past question shows its options, each marked right or wrong with a reason (never a letter)
    for t in en.NOTES:
        pq = en.NOTES[t].split('## Past questions, step by step', 1)[1]
        assert '**Solution**' in pq and '   - **A.** ' in pq and ', so A is wrong.' in pq or ', so A is correct.' in pq, t
    assert len(re.findall(r'^\d+\. (?:JAMB|WAEC) ', ws, re.M)) >= 80 and 'Boxes, Job, Ending, Prefix' in ws
    assert ws.index('## The quick method') < ws.index('## Strong and weak syllables') < ws.index('## Rule 1')
    count = lambda t: len(re.findall(r'^\d+\. (?:JAMB|WAEC) ', en.NOTES[t], re.M))
    assert count('Vowels') >= 200 and count('Consonants') >= 200 and count('Rhymes') >= 80
    assert all(count(t) >= 25 for t in ('Basic Grammar', 'Concord', 'Synonyms', 'Antonyms', 'Sentence Interpretation'))
    assert 'Watch out: in upholstery the p and h are separate sounds' in en.NOTES['Consonants']
    from utils import topic_notes as _tn
    assert '<u>o</u>' in _tn.render('- the underlined letters in **l[u]o[/u]ck**')
    emph = en.NOTES['Emphatic Stress']
    first = emph[emph.index('## Past questions'):]
    assert first.index('   - **A.** ') < first.index('**Solution**') < first.index('**Step 1:**') < first.index('so B is correct.')
    assert 'so the correct option should not contain ENTIRELY or any word that means the same as ENTIRELY' in emph and 'In this option, "completely" means the same as ENTIRELY, so A is wrong.' in emph
    assert len(re.findall(r'^\d+\. (?:JAMB|WAEC) ', emph, re.M)) >= 18 and 'Find, Flip, Fix' not in emph
    # every rule explained (what it means, then examples), and the words used to trick candidates
    for bit in ('**Step 1: find the second-last syllable**', 'It is **HEAVY** when', 'It is **LIGHT** when',
                '### E3: -AGE never takes the stress', '**GAR**-age', 'EEN is keen to be stressed',
                'The words JAMB and WAEC use to trick you', 'Hidden syllables', 'ADMIRE, COMPARE, PREFER'):
        assert bit in ws, bit
    for t, bit in (('Vowels', 'EAR has four sounds'), ('Vowels', 'homographs'), ('Consonants', 'Hissers get IZ'),
                   ('Rhymes', 'Said rhymes with bed'), ('Emphatic Stress', 'the answer does NOT contain the CAPITAL word'),
                   ('Concord', 'The one idea behind all of them'), ('Basic Grammar', 'Mirror the helper, flip the sign'),
                   ('Sentence Interpretation', 'Few is a frown'), ('Synonyms', 'More look-alike pairs'),
                   ('Antonyms', 'Inflammable burns')):
        assert bit in en.NOTES[t] and '**What it means:**' in en.NOTES[t], (t, bit)
    for t, bit in (('Vowels', 'The SON of my MOTHER'), ('Consonants', 'CHef is French'), ('Rhymes', 'Eye rhymes lie'),
                   ('Emphatic Stress', 'Capital OUT, rest IN'), ('Concord', 'A number ARE, the number IS'),
                   ('Basic Grammar', 'OSASCOMP'), ('Sentence Interpretation', 'Had means it didn'),
                   ('Synonyms', 'Charge, Swap, Check'), ('Antonyms', 'The synonym is the bait')):
        assert bit in en.NOTES[t], t
    assert {'Sentence Interpretation', 'Synonyms', 'Antonyms'} <= set(en.NOTES) <= set(en.SECTIONS)
