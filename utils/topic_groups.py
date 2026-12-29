"""Topic lists grouped the way the JAMB syllabus groups them.

``groups(subject, names)`` puts a flat list of topic names (the subject's
noted topics, say) under the coded syllabus's numbered sections, in syllabus
order: "20. Waves" with (a) Production and propagation, (b) Classification…
It reads the school's imported coded syllabus, else the bundled one in
data/jamb_syllabi. Names the syllabus doesn't have go to "Other topics" at the
end, A–Z. Display only: nothing about the topics themselves changes.
"""
import json
import re

_cache = {}


def _norm(t):
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


def _from_db(subject_id):
    from models import MockJAMBSyllabus, MockJAMBSyllabusNode
    syll = MockJAMBSyllabus.query.filter_by(subject_id=subject_id).first()
    if syll is None:
        return None
    nodes = MockJAMBSyllabusNode.query.filter_by(syllabus_id=syll.id).all()
    secs = sorted((n for n in nodes if n.kind == 'section'), key=lambda n: (n.sort_order or 0, n.id))
    if not secs:
        return None
    kids = {}
    for n in nodes:
        if n.kind == 'topic' and n.parent_id:
            kids.setdefault(n.parent_id, []).append(n)
    return [{'code': s.code, 'name': s.name or s.code,
             'topics': [t.name for t in sorted(kids.get(s.id, []), key=lambda n: (n.sort_order or 0, n.id))]}
            for s in secs]


def _from_file(subject_name):
    from utils.syllabus_sections import _bundled_path
    path = _bundled_path(subject_name)
    if not path:
        return None
    if path not in _cache:
        try:
            d = json.load(open(path, encoding='utf-8'))
            _cache[path] = [{'code': s.get('code'), 'name': s.get('name') or s.get('code'),
                             'topics': [t.get('name') for t in s.get('topics') or [] if t.get('name')]}
                            for s in d.get('sections') or []]
        except Exception:  # noqa: BLE001
            _cache[path] = None
    return _cache[path]


def outline(subject):
    """[{code, name, topics: [names]}] in syllabus order, or None."""
    out = None
    try:
        out = _from_db(subject.id)
    except Exception:  # noqa: BLE001
        from models import db
        db.session.rollback()
    return out or _from_file(subject.name)


def groups(subject, names):
    """The names grouped by syllabus section: [{n, code, name, topics}], where
    ``n`` is the section's syllabus number (None for "Other topics"). Sections
    with none of the names are left out; numbers stay the syllabus's own.
    Returns None when the subject has no coded syllabus."""
    names = [x for x in dict.fromkeys(names or []) if x]
    secs = outline(subject)
    if not secs:
        return None
    have = {_norm(x): x for x in names}
    used = set()
    out = []
    for i, s in enumerate(secs, 1):
        got = []
        for t in s['topics']:                      # a topic two sections share (Physics "Liquids") shows in both
            k = _norm(t)
            if k in have and have[k] not in got:
                got.append(have[k])
        if not got and _norm(s['name']) in have:      # a section noted as one topic
            got.append(have[_norm(s['name'])])
        if got:
            used.update(got)
            out.append({'n': i, 'code': s['code'], 'name': s['name'], 'topics': got})
    left = [x for x in names if x not in used]
    if left:
        out.append({'n': None, 'code': '', 'name': 'Other topics', 'topics': sorted(left, key=str.lower)})
    return out
