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
SETTING = 'ready_notes_installed'          # {subject_id: {'v': version, 'fp': {topic: sha}}}
SUBJECTS = {'biology': 'biology'}          # normalised subject name -> module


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


def notes_for(subject_name):
    """{topic: body} for a subject (the coded syllabus's topic names), or {}."""
    m = module_for(subject_name)
    return m.topics() if m else {}


def _norm(t):
    import re
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


def match(subject_name, topic):
    """The ready-made topic a bank topic name belongs to, or None: the same
    name, else the topic whose key words it contains (longest key word wins)."""
    m = module_for(subject_name)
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


def _targets(subject_id, subject_name, notes):
    """{topic to save under: body}: every ready-made topic under its own name,
    and each bank topic that matches one under the bank's name."""
    from utils import topic_notes as tn
    out = dict(notes)
    for t, _n in tn.topic_counts(subject_id):
        k = match(subject_name, t)
        if k and t not in out:
            out[t] = notes[k]
    return out


def ensure(subject_id):
    """Install (or update) this subject's ready-made notes, once per version."""
    if not subject_id or seen(SOURCE, subject_id):
        return
    from models import db, Subject, TopicNote, SchoolSettings
    try:
        subject = db.session.get(Subject, subject_id)
        m = module_for(subject.name if subject else '')
        if m is None:
            return
        state = json.loads(SchoolSettings.get(SETTING, '') or '{}')
        mine = state.get(str(subject_id)) or {}
        if mine.get('v') == m.VERSION:
            return
        fps = dict(mine.get('fp') or {})
        rows = {r.topic: r for r in TopicNote.query.filter_by(subject_id=subject_id).all()}
        for topic, body in _targets(subject_id, subject.name, m.topics()).items():
            text = body.strip() + '\n'
            row = rows.get(topic)
            if row is None:
                if topic in fps:               # we installed it before and a teacher deleted it
                    continue
                db.session.add(TopicNote(subject_id=subject_id, topic=topic[:150], body=text, status='published',
                                         source=SOURCE, question_count=0))
            elif topic not in fps:             # first install: ours replace whatever was there
                row.body, row.source, row.error, row.status = text, SOURCE, None, 'published'
            elif row.source == 'staff':
                continue                       # a teacher rewrote ours after we installed it
            elif row.source == SOURCE and topic in fps and _sha(row.body) != fps[topic]:
                continue                       # changed since we installed it
            else:                              # AI notes, or our unchanged earlier text
                ours = row.source == SOURCE
                row.body, row.source, row.error = text, SOURCE, None
                if not (ours and row.status == 'draft'):   # a teacher unpublished ours: keep it so
                    row.status = 'published'
            fps[topic] = _sha(text)
        state[str(subject_id)] = {'v': m.VERSION, 'fp': fps}
        SchoolSettings.set(SETTING, json.dumps(state), 'string', 'Ready-made subject notes installed')
        db.session.commit()
    except Exception:
        import logging, traceback; logging.getLogger(__name__).warning('ready notes: %s', traceback.format_exc())
        db.session.rollback()
        forget(SOURCE, subject_id)


def install_all():
    """Install or update every subject's ready-made notes (English included) in
    the current school's database. Run at deploy time for each school, so the
    notes are there before anyone opens a subject. Returns {subject: result}."""
    from models import db, Subject
    from utils import english_notes
    out = {}
    for sub in Subject.query.order_by(Subject.id).all():
        if module_for(sub.name) is None and not english_notes.is_english(sub):
            continue
        reset()
        try:
            english_notes.ensure(sub.id)          # installs both kinds
            m = module_for(sub.name)
            if m is not None:
                from models import SchoolSettings
                st = json.loads(SchoolSettings.get(SETTING, '') or '{}').get(str(sub.id)) or {}
                out[sub.name] = 'ok' if st.get('v') == m.VERSION else 'failed (see the server log)'
            else:
                out[sub.name] = 'ok'
        except Exception as e:  # noqa: BLE001
            db.session.rollback()
            out[sub.name] = 'failed: %s' % e
    return out
