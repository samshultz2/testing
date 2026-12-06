"""Offline Mock JAMB sitting with the Exam Kit app (offline_kit/).

1. ``build_package(exam)`` draws every eligible student's paper — exactly as the
   online sitting would — and zips it for the kit: the students (with their
   portal password hashes, so they log in as usual, and a hash of each one's
   4-digit exam PIN, which the kit accepts instead), one paper file per student
   (questions and options as display HTML, NO answer key), the figures, and the
   offline web app students and the teacher use. The drawn papers are kept in
   ``MockJAMBOfflinePackage`` so uploads are marked against them.

2. On the day the kit serves each student their paper over the teacher's phone
   hotspot. Answers come back to the kit over Wi-Fi or as a QR code.

3. ``import_results(exam, text)`` takes the kit's results file (or QR codes
   pasted one per line), checks each result's signature, and turns it into a
   normal submitted attempt + result, so marking, answer review, result slips
   and analytics work as for an online sitting.

Signatures: every student gets a key ``HMAC(SECRET_KEY, "examkit|nonce|id")``.
The kit and the student's phone sign ``nonce|id|started|submitted|answers``
with it (HMAC-SHA256, first 16 hex characters); the server recomputes the key,
so a result can't be edited or made up for another student.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import io
import json
import mimetypes
import os
import re
import secrets
import zipfile
from datetime import datetime

from utils.timeutil import server_now

FORMAT = 'examkit-1'
RESULTS_FORMAT = 'examkit-results-1'
QR_PREFIX = 'EK1'
WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'offline_kit', 'web')
MAX_IMAGE_BYTES = 2 * 1024 * 1024


# ---------------------------------------------------------------------------
# keys and signatures
# ---------------------------------------------------------------------------

def _secret():
    from flask import current_app
    s = current_app.config.get('SECRET_KEY') or ''
    return s.encode() if isinstance(s, str) else s


def student_key(nonce, student_db_id):
    return hmac.new(_secret(), ('examkit|%s|%d' % (nonce, int(student_db_id))).encode(),
                    hashlib.sha256).hexdigest()


def sign(key_hex, nonce, student_db_id, started, submitted, answers):
    msg = '%s|%d|%d|%d|%s' % (nonce, int(student_db_id), int(started), int(submitted), answers)
    return hmac.new(bytes.fromhex(key_hex), msg.encode(), hashlib.sha256).hexdigest()[:16]


def exam_pin(exam_id, student_db_id):
    """The student's 4-digit PIN for this mock's offline sitting (printed on a
    slip; the kit accepts it instead of the portal password). Worked out from
    the secret key, so it stays the same however often the package is
    downloaded, and differs from mock to mock."""
    d = hmac.new(_secret(), ('examkit-pin|%d|%d' % (int(exam_id), int(student_db_id))).encode(),
                 hashlib.sha256).digest()
    return '%04d' % (int.from_bytes(d[:8], 'big') % 10000)


def pin_hash(nonce, student_db_id, pin):
    """What the package holds instead of the PIN itself (checked by the kit)."""
    return hashlib.sha256(('examkit-pin|%s|%d|%s' % (nonce, int(student_db_id), pin)).encode()).hexdigest()


def student_class_names(exam, students):
    """{student id: 'SSS3 Rose'} — the class each student is in for the mock's
    session (latest term), for the slips and the kit's name list."""
    from models import StudentEnrollment, ClassArmAssignment, Term
    ids = [s.id for s in students]
    if not ids:
        return {}
    rows = (StudentEnrollment.query
            .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
            .join(Term, ClassArmAssignment.term_id == Term.id)
            .filter(StudentEnrollment.student_id.in_(ids), StudentEnrollment.is_active.is_(True),
                    Term.session_id == exam.session_id)
            .order_by(Term.id).all())
    out = {}
    for e in rows:                       # later terms overwrite earlier ones
        try:
            out[e.student_id] = e.class_arm_assignment.display_name
        except Exception:
            pass
    return out


def pin_slips(exam):
    """[(student, class name, PIN)] for every student the package would hold,
    in class then name order."""
    students = eligible_students(exam)
    classes = student_class_names(exam, students)
    rows = [(st, classes.get(st.id, ''), exam_pin(exam.id, st.id)) for st in students]
    rows.sort(key=lambda r: (r[1], (r[0].surname or '').lower(), (r[0].first_name or '').lower()))
    return rows


# ---------------------------------------------------------------------------
# drawing the papers
# ---------------------------------------------------------------------------

def eligible_students(exam):
    """Students who may sit this mock offline: active, with a portal password,
    and enrolled — in a term of the mock's academic session — in one of the
    classes the mock allows (SSS3 unless the mock names others).

    Stricter than the online sitting, which lets a student with no placement
    in the current term through so a misconfigured term never locks a class
    out: a package must hold exactly the class(es) sitting it."""
    from models import Student, StudentEnrollment, ClassArmAssignment, Term
    from utils.mock_jamb_sitting import eligible_class_ids
    class_ids = eligible_class_ids(exam)
    if not class_ids:
        return []
    q = (Student.query
         .join(StudentEnrollment, StudentEnrollment.student_id == Student.id)
         .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
         .join(Term, ClassArmAssignment.term_id == Term.id)
         .filter(Student.is_active.is_(True), Student.portal_password_hash.isnot(None),
                 StudentEnrollment.is_active.is_(True),
                 ClassArmAssignment.class_id.in_(class_ids),
                 Term.session_id == exam.session_id))
    if hasattr(Student, 'deleted_at'):
        q = q.filter(Student.deleted_at.is_(None))
    out = []
    for st in q.distinct().order_by(Student.surname, Student.first_name).all():
        if exam.branch_id and getattr(st, 'branch_id', None) and st.branch_id != exam.branch_id:
            continue
        out.append(st)
    return out


def eligibility_summary(exam):
    """(class names the mock is for, session name) for the page."""
    from models import SchoolClass
    from utils.mock_jamb_sitting import eligible_class_ids
    ids = eligible_class_ids(exam)
    names = [c.name for c in SchoolClass.query.filter(SchoolClass.id.in_(ids or [-1])).order_by(SchoolClass.name)]
    sess = getattr(exam, 'session', None)
    return names, (sess.name if sess else '')


def _draw(exam, student, pool):
    """{subject id (str): [entries]} for one student, drawn like the online
    sitting does, on a throw-away attempt that is never saved."""
    from models import MockJAMBAttempt
    from utils.mock_jamb_sitting import candidate_subject_ids_from_pool, subject_items
    subj_ids, subjects = pool
    att = MockJAMBAttempt()
    att.id = 1_000_000_000 + secrets.randbelow(1_000_000_000)   # only seeds the draw
    att.status = 'Offline'
    att.paper = None
    for sid in candidate_subject_ids_from_pool(subj_ids, subjects, student):
        subject_items(exam, sid, att, subject=subjects.get(sid))
    try:
        return json.loads(att.paper or '{}')
    except ValueError:
        return {}


def _order(paper):
    """Question ids in paper order (subjects as stored, items in order)."""
    out = []
    for _sid, entries in paper.items():
        for e in entries:
            if 'p' in e:
                out.extend(e.get('q') or [])
            else:
                out.append(e['q'])
    return out


# ---------------------------------------------------------------------------
# the package
# ---------------------------------------------------------------------------

class _Assets:
    """Figures copied into the package once each (assets/<sha1>.<ext>)."""

    def __init__(self, zf):
        self.zf = zf
        self.seen = {}

    def add(self, url):
        if not url:
            return None
        if url in self.seen:
            return self.seen[url]
        data, ext = _read_image(url)
        name = None
        if data:
            name = 'a/%s%s' % (hashlib.sha1(data).hexdigest()[:20], ext)
            if name not in self.seen.values():
                self.zf.writestr(name, data)
        self.seen[url] = name
        return name


def _read_image(url):
    """(bytes, '.ext') for a figure the app serves itself, a data: URI, or
    (None, '') when it can't be read offline."""
    from flask import current_app
    url = (url or '').strip()
    if url.startswith('data:image/'):
        m = re.match(r'data:image/([a-z0-9.+-]+);base64,(.*)$', url, re.S)
        if not m:
            return None, ''
        try:
            data = base64.b64decode(m.group(2))
        except ValueError:
            return None, ''
        return (data if len(data) <= MAX_IMAGE_BYTES else None), '.' + m.group(1).replace('svg+xml', 'svg')
    path = url.split('?', 1)[0]
    if path.startswith('/static/'):
        full = os.path.normpath(os.path.join(current_app.root_path, path.lstrip('/')))
        root = os.path.normpath(os.path.join(current_app.root_path, 'static'))
        if full.startswith(root + os.sep) and os.path.isfile(full) and os.path.getsize(full) <= MAX_IMAGE_BYTES:
            with open(full, 'rb') as f:
                return f.read(), os.path.splitext(full)[1].lower() or '.png'
    return None, ''


_ASSET_REF = re.compile(r'a/[0-9a-f]{20}\.[a-z0-9]{1,5}')
_IMG_SRC = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', re.I)


def _html(text, assets):
    from utils.mathtext import question_html
    h = str(question_html(text or ''))

    def fix(m):
        name = assets.add(m.group(2))
        return m.group(1) + (name or '') + m.group(3) if name else ''
    return _IMG_SRC.sub(fix, h)


def build_package(exam, user_id=None):
    """(zip bytes, package row, summary) — or raises ValueError with a message."""
    from models import db, MockJAMBQuestion, MockJAMBPassage, Subject, MockJAMBOfflinePackage
    from utils.mock_jamb_sitting import exam_subject_pool
    students = eligible_students(exam)
    if not students:
        raise ValueError('No students can sit this mock offline. They need a portal password and to be '
                         'enrolled, in this mock\'s session, in a class allowed to sit it (SSS3 unless '
                         'you chose other classes on the mock).')
    pool = exam_subject_pool(exam)
    nonce = secrets.token_hex(12)
    papers, skipped = {}, []
    from utils.mock_jamb_sitting import shared_pools
    with shared_pools():                       # each subject's bank read once, not once per student
        for st in students:
            paper = _draw(exam, st, pool)
            if paper:
                papers[st.id] = paper
            else:
                skipped.append(st)
    if not papers:
        raise ValueError('None of the students has a subject with questions in this mock.')

    qids, pids = set(), set()
    for paper in papers.values():
        for entries in paper.values():
            for e in entries:
                if 'p' in e:
                    pids.add(e['p'])
                    qids.update(e.get('q') or [])
                else:
                    qids.add(e['q'])
    qmap = {q.id: q for q in MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(qids or [-1])).all()}
    pmap = {p.id: p for p in MockJAMBPassage.query.filter(MockJAMBPassage.id.in_(pids or [-1])).all()}
    subj_names = {s.id: s.name for s in Subject.query.filter(
        Subject.id.in_({int(k) for p in papers.values() for k in p} or {-1})).all()}

    buf = io.BytesIO()
    zf = zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED)
    assets = _Assets(zf)
    qhtml, phtml = {}, {}

    def q_out(qid):
        if qid not in qhtml:
            q = qmap[qid]
            qhtml[qid] = {'id': q.id, 'h': _html(q.question_text, assets),
                          'img': assets.add(q.image_url) if q.image_url else None,
                          'o': [[letter, _html(text, assets)] for letter, text in q.options if text]}
        return qhtml[qid]

    def p_out(pid):
        if pid not in phtml:
            p = pmap[pid]
            phtml[pid] = {'id': p.id, 'title': p.title or '', 'kind': p.kind_label if p.title else '',
                          'h': _html(p.body, assets), 'img': assets.add(p.image_url) if p.image_url else None}
        return phtml[pid]

    manifest_students = []
    class_names = student_class_names(exam, students)
    for idx, st in enumerate(s for s in students if s.id in papers):
        paper = papers[st.id]
        subjects = []
        for sid, entries in paper.items():
            items = []
            for e in entries:
                if 'p' in e:
                    qs = [q_out(i) for i in (e.get('q') or []) if i in qmap]
                    if e['p'] in pmap and qs:
                        items.append({'p': p_out(e['p']), 'q': qs})
                elif e['q'] in qmap:
                    items.append({'q': q_out(e['q'])})
            subjects.append({'id': int(sid), 'name': subj_names.get(int(sid), ''), 'items': items})
        doc = {'v': 1, 'student': st.id, 'order': _order(paper), 'subjects': subjects}
        text = json.dumps(doc, separators=(',', ':'))
        zf.writestr('papers/%d.json' % idx, text)
        manifest_students.append({
            'i': idx, 'id': st.id, 'sid': st.student_id, 'name': ' '.join(
                x for x in (st.first_name, st.surname) if x),
            'cls': class_names.get(st.id, ''),
            'pw': st.portal_password_hash, 'pin': pin_hash(nonce, st.id, exam_pin(exam.id, st.id)),
            'key': student_key(nonce, st.id),
            'n': len(paper and _order(paper)),
            'assets': sorted(set(_ASSET_REF.findall(text))),
        })

    from utils.school import school_profile
    try:
        school = (school_profile() or {}).get('name') or ''
    except Exception:
        school = ''
    try:
        from flask import request
        origin = request.host_url.rstrip('/')      # the kit hands its results file only to this site
    except Exception:
        origin = ''
    manifest = {
        'format': FORMAT, 'nonce': nonce, 'origin': origin, 'created': server_now().strftime('%Y-%m-%d %H:%M'),
        'exam': {'id': exam.id, 'name': exam.display_name, 'minutes': exam.duration_minutes or 120,
                 'school': school},
        'students': manifest_students,
    }
    zf.writestr('manifest.json', json.dumps(manifest, separators=(',', ':')))
    _add_web_app(zf)
    zf.close()

    row = MockJAMBOfflinePackage(mock_exam_id=exam.id, nonce=nonce, created_by=user_id,
                                 students=len(manifest_students),
                                 papers=json.dumps({str(k): v for k, v in papers.items()}))
    db.session.add(row)
    db.session.commit()
    return buf.getvalue(), row, {'students': len(manifest_students), 'skipped': skipped,
                                 'questions': len(qhtml), 'figures': len([v for v in assets.seen.values() if v])}


def _add_web_app(zf):
    """The offline web app (offline_kit/web) and MathJax, under app/."""
    from flask import current_app
    for base, _dirs, files in os.walk(WEB_DIR):
        for fn in files:
            full = os.path.join(base, fn)
            zf.write(full, 'app/' + os.path.relpath(full, WEB_DIR).replace(os.sep, '/'))
    mj = os.path.join(current_app.root_path, 'static', 'vendor', 'mathjax')
    for base, _dirs, files in os.walk(mj):
        for fn in files:
            full = os.path.join(base, fn)
            zf.write(full, 'app/mathjax/' + os.path.relpath(full, mj).replace(os.sep, '/'))


# ---------------------------------------------------------------------------
# results
# ---------------------------------------------------------------------------

def parse_qr(text):
    """A QR result ``EK1.nonce.studentid.started.submitted.answers.mac`` as a
    result dict, or None."""
    parts = (text or '').strip().split('.')
    if len(parts) != 7 or parts[0] != QR_PREFIX:
        return None
    try:
        return {'nonce': parts[1], 's': int(parts[2]), 'started': int(parts[3], 36),
                'submitted': int(parts[4], 36), 'answers': parts[5], 'mac': parts[6], 'via': 'qr'}
    except ValueError:
        return None


def _collect(text):
    """[(result dict | None, label)] from a results file or QR lines."""
    text = (text or '').strip()
    out = []
    if text.startswith('{'):
        try:
            data = json.loads(text)
        except ValueError:
            return [(None, 'The file is not a results file from the Exam Kit.')]
        if data.get('format') != RESULTS_FORMAT:
            return [(None, 'The file is not a results file from the Exam Kit.')]
        for r in data.get('results') or []:
            if isinstance(r, dict):
                r = dict(r, nonce=data.get('nonce'))
                out.append((r, None))
        return out
    for line in text.splitlines():
        if line.strip():
            r = parse_qr(line)
            out.append((r, None if r else 'Not an Exam Kit QR code: %s…' % line.strip()[:30]))
    return out


def import_results(exam, text):
    """Check and save results. Returns {'added': [...names], 'skipped': [(name, why)],
    'errors': [messages]}."""
    from models import (db, Student, MockJAMBAttempt, MockJAMBAnswer, MockJAMBQuestion,
                        MockJAMBOfflinePackage)
    from utils.mock_jamb_sitting import grade_attempt
    summary = {'added': [], 'skipped': [], 'errors': []}
    packages = {}
    for r, err in _collect(text):
        if r is None:
            summary['errors'].append(err)
            continue
        nonce = str(r.get('nonce') or '')
        pkg = packages.get(nonce)
        if pkg is None:
            pkg = MockJAMBOfflinePackage.query.filter_by(nonce=nonce).first()
            packages[nonce] = pkg
        if pkg is None or pkg.mock_exam_id != exam.id:
            summary['errors'].append('A result is from a package for a different mock (or one that was deleted).')
            continue
        try:
            sid = int(r.get('s'))
            started, submitted = int(r.get('started') or 0), int(r.get('submitted') or 0)
        except (TypeError, ValueError):
            summary['errors'].append('A result could not be read.')
            continue
        answers = str(r.get('answers') or '')
        papers = json.loads(pkg.papers or '{}')
        paper = papers.get(str(sid))
        student = db.session.get(Student, sid)
        name = (' '.join(x for x in (student.first_name, student.surname) if x) if student else 'Unknown student')
        if paper is None or student is None:
            summary['errors'].append('%s is not in this package.' % name)
            continue
        expect = sign(student_key(nonce, sid), nonce, sid, started, submitted, answers)
        if not hmac.compare_digest(expect, str(r.get('mac') or '')):
            summary['skipped'].append((name, 'the result was changed after it was saved, or the code is incomplete'))
            continue
        order = _order(paper)
        if len(answers) != len(order) or any(ch not in 'ABCDE-' for ch in answers):
            summary['skipped'].append((name, 'the answers do not match the paper'))
            continue
        existing = MockJAMBAttempt.query.filter_by(mock_exam_id=exam.id, student_id=sid).first()
        if existing is not None:
            if existing.paper and json.loads(existing.paper) == paper:
                summary['skipped'].append((name, 'already uploaded'))
            else:
                summary['skipped'].append((name, 'already sat this mock online — that result is kept'))
            continue
        att = MockJAMBAttempt(mock_exam_id=exam.id, student_id=sid, duration_minutes=exam.duration_minutes or 120,
                              status='Submitted', paper=json.dumps(paper),
                              started_at=_when(started), submitted_at=_when(submitted))
        db.session.add(att)
        db.session.flush()
        keys = dict(MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(order or [-1]))
                    .with_entities(MockJAMBQuestion.id, MockJAMBQuestion.correct_option).all())
        for qid, letter in zip(order, answers):
            if letter != '-':
                db.session.add(MockJAMBAnswer(attempt_id=att.id, question_id=qid, selected_option=letter,
                                              is_correct=(letter == (keys.get(qid) or '').upper())))
        db.session.flush()
        db.session.refresh(att)
        grade_attempt(att)
        att.submitted_at = _when(submitted)
        pkg.uploaded = (pkg.uploaded or 0) + 1
        pkg.last_upload_at = server_now()
        db.session.commit()
        summary['added'].append(name)
    return summary


def _when(epoch):
    """A device time (seconds since 1970) as the server's local naive time,
    the clock attempts are stored in; now if missing or absurd."""
    try:
        t = datetime.fromtimestamp(int(epoch))
    except (TypeError, ValueError, OverflowError, OSError):
        return server_now()
    if t.year < 2020 or t > server_now().replace(year=server_now().year + 1):
        return server_now()
    return t
