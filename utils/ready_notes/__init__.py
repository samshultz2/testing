"""Ready-made notes for whole subjects, written by hand like the English ones.

Each subject's notes live in their own module (``biology.py`` ...), which has
``VERSION``, ``topics()`` -> {topic: body} keyed by the coded JAMB syllabus's
topic names (what students see), and ``KEYWORDS`` -> {topic: [words]} to match
a school's own free-text topic names. A body has the full notes, then the
topic_notes.TRICKS line and "Easy ways to remember" in ``=== Step: … ===``
steps, so Learn in steps works with the topic's real past questions.

They are installed once per school per VERSION, as published notes:
- under the bank's own topic name when it matches a syllabus item, and under
  the syllabus item itself otherwise;
- a note a teacher wrote or edited (source ``staff``) is never touched, and one a
  teacher deleted after an install isn't put back;
- AI-written notes are replaced;
- a later version replaces our earlier text only while it is unchanged (the
  fingerprint of what was installed is kept per topic).
"""
from __future__ import annotations

import hashlib
import importlib
import json

SOURCE = 'ready'
STATUS = 'ready_notes_status'               # {subject_id: last install result}
SETTING = 'ready_notes_installed'          # {subject_id: {'v': version, 'fp': {topic: sha}}}
SUBJECTS = {'biology': 'biology', 'chemistry': 'chemistry', 'physics': 'physics',
            'mathematics': 'mathematics', 'general mathematics': 'mathematics', 'economics': 'economics',
            'government': 'government', 'commerce': 'commerce', 'history': 'history',
            'christian religious studies': 'crs', 'christian religious knowledge': 'crs', 'bible knowledge': 'crs',
            'crs': 'crs', 'crk': 'crs', 'literature in english': 'literature', 'lit in english': 'literature',
            'lit in eng': 'literature', 'literature': 'literature', 'english literature': 'literature',
            'geography': 'geography', 'agricultural science': 'agricultural_science',
            'agric science': 'agricultural_science', 'agriculture': 'agricultural_science',
            'agric': 'agricultural_science', 'accounting': 'accounting', 'accountancy': 'accounting',
            'book keeping': 'accounting', 'bookkeeping': 'accounting', 'financial accounts': 'accounting',
            'principles of accounting': 'accounting', 'further mathematics': 'further_mathematics',
            'further maths': 'further_mathematics', 'further math': 'further_mathematics',
            'mathematics elective': 'further_mathematics', 'elective mathematics': 'further_mathematics',
            'additional mathematics': 'further_mathematics',
            'civic education': 'civic_education', 'civics': 'civic_education', 'civic': 'civic_education',
            'citizenship education': 'civic_education'}          # normalised subject name -> module
# how a syllabus code/label must start to be the subject (default: its first 3
# letters); 'COMP' (Computer Studies) is not 'COMM' (Commerce)
_CODE = {'commerce': 'comm'}


# What has been checked is remembered only for the current request (or app
# context), never by the server process: one process serves many schools, and a
# fresh request always looks at the school's own database again.
def seen(kind, subject_id):
    """True if this request already checked it; marks it checked otherwise."""
    from flask import g, has_app_context
    if not has_app_context():
        return False
    done = g.setdefault('_ready_notes_seen', set())
    k = (kind, subject_id)
    if k in done:
        return True
    done.add(k)
    return False


def forget(kind, subject_id):
    from flask import g, has_app_context
    if has_app_context():
        g.setdefault('_ready_notes_seen', set()).discard((kind, subject_id))


def reset():
    """Forget everything checked in this request (tests)."""
    from flask import g, has_app_context
    if has_app_context():
        g.pop('_ready_notes_seen', None)


def _sha(text):
    return hashlib.sha1(((text or '').strip() + '\n').encode()).hexdigest()


def module_for(subject_name):
    from utils.jamb_blueprint import norm_subject
    n = norm_subject(subject_name or '')
    mod = SUBJECTS.get(n) or next((v for k, v in SUBJECTS.items() if n.startswith(k + ' ')), None)
    return importlib.import_module('utils.ready_notes.' + mod) if mod else None


def _other_subject(compact):
    """Names that look like a notes subject but are not one: Further Maths
    is not Mathematics (it has its own notes, found by name), Physical (and
    Health) Education is not Physics, and Home Economics is not Economics."""
    return 'further' in compact or 'home' in compact or compact.startswith(('physical', 'phe', 'phed'))


def module_for_subject(subject):
    """The notes module for a Subject row: by its name ('Biology', 'Bio',
    'Biological Science', ...), else by the JAMB syllabus attached to it."""
    if subject is None:
        return None
    m = module_for(subject.name)
    if m is not None:
        return m
    import re
    n = re.sub(r'[^a-z]', '', (subject.name or '').lower())
    if _other_subject(n):
        return None
    for key, mod in SUBJECTS.items():
        if ' ' not in key and n.startswith(key[:6]):
            return importlib.import_module('utils.ready_notes.' + mod)
    try:
        from models import MockJAMBSyllabus
        for syl in MockJAMBSyllabus.query.filter_by(subject_id=subject.id).all():
            for label in (syl.subject_name, syl.code, syl.prefix):
                m = module_for(label) or module_for(re.sub(r'^(jamb|waec|neco)[-_ ]*', '', (label or ''), flags=re.I))
                if m is None and label:
                    low = re.sub(r'[^a-z]', '', label.lower())
                    # the label must start with the subject (a code like 'PHY' or 'ECO'): 'phy'
                    # inside 'Geography' or 'mat' inside 'Information' is another subject
                    low = re.sub(r'^(utme|ssce|wassce|ssc)', '', low)
                    m = None if _other_subject(low) else next(
                        (importlib.import_module('utils.ready_notes.' + v) for k, v in SUBJECTS.items()
                         if ' ' not in k and low.startswith(_CODE.get(k, k[:3]))), None)
                if m is not None:
                    return m
    except Exception:  # noqa: BLE001
        pass
    return None


def status(subject_id):
    """What happened the last time this subject's notes were installed:
    {'ok': bool, 'at': iso time, 'topics': n, 'error': str} or None."""
    from models import SchoolSettings
    try:
        return (json.loads(SchoolSettings.get(STATUS, '') or '{}')).get(str(subject_id))
    except Exception:  # noqa: BLE001
        return None


def _set_status(subject_id, **kw):
    from models import db, SchoolSettings
    from utils.timeutil import now as _tnow
    try:
        st = json.loads(SchoolSettings.get(STATUS, '') or '{}')
        st[str(subject_id)] = dict(kw, at=_tnow().isoformat(timespec='minutes'))
        SchoolSettings.set(STATUS, json.dumps(st), 'string', 'Ready-made notes: last install result')
        db.session.commit()
    except Exception:  # noqa: BLE001
        db.session.rollback()


def notes_for(subject_name):
    """{topic: body} for a subject (the coded syllabus's topic names), or {}."""
    m = module_for(subject_name)
    return m.topics() if m else {}


def _norm(t):
    import re
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


def match(subject_name, topic, module=None):
    """The ready-made topic a bank topic name belongs to, or None: the same
    name, else the topic whose key words it contains (longest key word wins)."""
    m = module or module_for(subject_name)
    if not m:
        return None
    t = _norm(topic)
    if not t:
        return None
    names = {_norm(k): k for k in m.topics()}
    if t in names:
        return names[t]
    best, size = None, 0
    for name, words in m.KEYWORDS.items():
        for w in words:
            w = _norm(w)
            if w and (' %s ' % w) in (' %s ' % t) and len(w) > size:
                best, size = name, len(w)
    return best


def _targets(subject_id, subject_name, notes, module=None):
    """{topic to save under: body}: every ready-made topic under its own name,
    and each bank topic that matches one under the bank's name."""
    from utils import topic_notes as tn
    out = dict(notes)
    for t, _n in tn.topic_counts(subject_id):
        k = match(subject_name, t, module)
        if k and t not in out:
            out[t] = notes[k]
    return out


def ensure(subject_id):
    """Install (or update) this subject's ready-made notes, once per version."""
    if not subject_id or seen(SOURCE, subject_id):
        return
    from models import db, Subject, TopicNote, SchoolSettings
    subject = None
    try:
        subject = db.session.get(Subject, subject_id)
        m = module_for_subject(subject)
        state = json.loads(SchoolSettings.get(SETTING, '') or '{}')
        mine = state.get(str(subject_id)) or {}
        kind = m.__name__.rsplit('.', 1)[-1] if m is not None else None
        if mine and (m is None or mine.get('m', kind) != kind):
            # notes of another subject are here (the id was reused, or an earlier
            # version matched this subject wrongly): take ours back out
            _remove_ours(subject_id, mine)
            state.pop(str(subject_id), None)
            SchoolSettings.set(SETTING, json.dumps(state), 'string', 'Ready-made subject notes installed')
            db.session.commit()
            mine = {}
        if m is None:
            return
        if mine.get('v') == m.VERSION and mine:
            return
        fps = dict(mine.get('fp') or {})
        rows = {r.topic: r for r in TopicNote.query.filter_by(subject_id=subject_id).all()}
        done, errors = 0, []
        for topic, body in _targets(subject_id, subject.name, m.topics(), m).items():
            text = body.strip() + '\n'
            if len(topic) > 150:
                continue                       # too long to save as a topic name
            try:
                with db.session.begin_nested():    # one bad topic can't undo the rest
                    row = rows.get(topic)
                    if row is None:
                        if topic in fps:           # we installed it before and a teacher deleted it
                            continue
                        row = TopicNote(subject_id=subject_id, topic=topic, body=text, status='published',
                                        source=SOURCE, question_count=0)
                        db.session.add(row)
                        rows[topic] = row
                    elif topic not in fps:         # first install: ours replace whatever was there
                        row.body, row.source, row.error, row.status = text, SOURCE, None, 'published'
                    elif row.source == 'staff':
                        continue                   # a teacher rewrote ours after we installed it
                    elif row.source == SOURCE and _sha(row.body) != fps[topic]:
                        continue                   # changed since we installed it
                    else:                          # AI notes, or our unchanged earlier text
                        ours = row.source == SOURCE
                        row.body, row.source, row.error = text, SOURCE, None
                        if not (ours and row.status == 'draft'):   # a teacher unpublished ours: keep it so
                            row.status = 'published'
                fps[topic] = _sha(text)
                done += 1
            except Exception as e:  # noqa: BLE001
                errors.append('%s: %s' % (topic, str(e).splitlines()[0][:150]))
        state[str(subject_id)] = {'v': m.VERSION, 'm': kind, 'fp': fps}
        SchoolSettings.set(SETTING, json.dumps(state), 'string', 'Ready-made subject notes installed')
        db.session.commit()
        _set_status(subject_id, ok=not errors, topics=done, error='; '.join(errors[:3]))
    except Exception as e:  # noqa: BLE001
        import logging, traceback; logging.getLogger(__name__).warning('ready notes: %s', traceback.format_exc())
        db.session.rollback()
        forget(SOURCE, subject_id)
        _set_status(subject_id, ok=False, topics=0, error=str(e).splitlines()[0][:300] if str(e) else type(e).__name__)


def _remove_ours(subject_id, record):
    """Delete the notes we installed for this subject that nobody has changed
    since (a teacher's own or edited notes stay)."""
    from models import TopicNote
    fps = record.get('fp') or {}
    for row in TopicNote.query.filter_by(subject_id=subject_id, source=SOURCE).all():
        if row.topic in fps and _sha(row.body) == fps[row.topic]:
            TopicNote.query.filter_by(id=row.id).delete()


def install_all():
    """Install or update every subject's ready-made notes (English included) in
    the current school's database. Run at deploy time for each school, so the
    notes are there before anyone opens a subject. Returns {subject: result}."""
    from models import db, Subject, SchoolSettings
    from utils import english_notes
    out = {}
    for sub in Subject.query.order_by(Subject.id).all():
        if module_for_subject(sub) is None and not english_notes.is_english(sub):
            if str(sub.id) in json.loads(SchoolSettings.get(SETTING, '') or '{}'):
                reset()
                ensure(sub.id)                    # notes it should never have had come out
            continue
        reset()
        try:
            english_notes.ensure(sub.id)          # installs both kinds
            m = module_for_subject(sub)
            if m is not None:
                st = json.loads(SchoolSettings.get(SETTING, '') or '{}').get(str(sub.id)) or {}
                last = status(sub.id) or {}
                out[sub.name] = ('ok' if st.get('v') == m.VERSION and st.get('m', m.__name__.rsplit('.', 1)[-1])
                                 == m.__name__.rsplit('.', 1)[-1] and last.get('ok', True)
                                 else 'failed: %s' % (last.get('error') or 'see the server log'))
            else:
                out[sub.name] = 'ok'
        except Exception as e:  # noqa: BLE001
            db.session.rollback()
            out[sub.name] = 'failed: %s' % e
    return out


def shortcuts_for(subject, topic):
    """Competition-style exam shortcuts for a topic (markdown), shown in their
    own "Shortcuts" tab; '' for subjects or topics that have none. They live in
    the code (the module's SHORTCUTS, by part), not in the school's note, so
    teachers' own notes still get them and they never go out of date."""
    from utils import english_notes
    if subject is not None and topic and english_notes.is_english(subject):
        name = {t.lower(): t for t in english_notes.SHORTCUTS}.get(topic.strip().lower())
        return english_notes.SHORTCUTS[name].strip() if name else ''
    m = module_for_subject(subject) if subject is not None else None
    table = getattr(m, 'SHORTCUTS', None) if m else None
    if not table or not topic:
        return ''
    name = match(subject.name, topic, module=m)
    if name is None:
        return ''
    parts = [p for p in m.PLAN.get(name, [name]) if table.get(p)]
    if len(parts) == 1:
        return table[parts[0]].strip()
    return '\n\n'.join('# %s\n%s' % (p, table[p].strip()) for p in parts)
