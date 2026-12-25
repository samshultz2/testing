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
_done = set()          # (school, subject id) pairs already checked by this process


def done_key(subject_id):
    """One server process serves many schools whose subject ids overlap, so
    what's been checked is remembered per school."""
    try:
        from utils.tenant_runtime import current_tenant
        t = current_tenant()
        sub = getattr(t, 'subdomain', None) if t is not None else None
    except Exception:  # noqa: BLE001  (outside a request)
        sub = None
    return (sub or '', subject_id)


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
    key = done_key(subject_id)
    if not subject_id or key in _done:
        return
    _done.add(key)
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
        _done.discard(key)
