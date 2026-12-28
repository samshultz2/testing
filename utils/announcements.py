"""School notices (announcements): formatting, maths, pictures, files, who
they are for, posting time, "seen by" and replies.

Text
  Title and body may hold maths as \\( … \\) or \\[ … \\] (never $), and LaTeX
  tables (\\begin{tabular}). The body also takes a few simple marks:
  ``**bold**``, ``*italic*``, ``# heading`` (also ## and ###), ``- item`` or
  ``1. item`` lists, ``[words](https://…)`` links and kept line breaks. HTML
  typed into a notice is shown as text, never run. ``body_html`` makes the safe
  HTML; ``plain`` makes readable text for phone notifications (x² + 1).

Pictures and files
  CommAttachment rows, listed in ``picture_ids`` / ``file_ids`` (the older
  single ``attachment_id`` still counts as the first file). Phones' web views
  can't send a sign-in, so each file has a signed link that only names the
  file and stops working after a while (FILE_DAYS).

Who it's for
  ``audience`` (All / Staff / Students / Parents) as before; for students and
  parents ``targets`` can narrow it to classes or arms, and ``jamb_only`` to
  students who write JAMB. ``post_at`` holds a notice back until that time;
  ``run_due`` then sends its notifications.
"""
from __future__ import annotations

import json
import re

from markupsafe import Markup, escape

FILE_DAYS = 30
MAX_PICTURES = 6
MAX_FILES = 5
REPLY_OPTIONS = {
    'yesno': [('yes', 'Yes'), ('no', 'No')],
    'attend': [('attend', "I'll attend"), ('maybe', 'Maybe'), ('no', "Can't attend")],
}
REPLY_KINDS = [('', 'No reply needed'), ('yesno', 'Yes / No'), ('attend', "I'll attend / Maybe / Can't attend")]
# Only staff answer; students and parents just read.


# ------------------------------------------------------------------ text ---

_MATH = re.compile(r'\\\((?:.|\n)*?\\\)|\\\[(?:.|\n)*?\\\]')
_LINK = re.compile(r'\[([^\]\n]{1,200})\]\((https?://[^\s)<>"]{1,500})\)')
# Both ways of writing are understood: WhatsApp (*bold*, _italic_, ~struck~)
# and web style (**bold**, ~~struck~~), so a message pasted from WhatsApp
# looks the same here.
_BOLD = re.compile(r'\*\*(?=\S)(.+?)(?<=\S)\*\*|(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])')
_ITAL = re.compile(r'(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])')
_STRIKE = re.compile(r'~~(?=\S)(.+?)(?<=\S)~~|(?<![\w~])~(?=\S)([^~\n]+?)(?<=\S)~(?![\w~])')


def _inline(s, links=True):
    """One line of escaped text with its maths kept as typed and the inline
    marks (bold, italic, crossed out, links) made into HTML."""
    keep = []

    def hold(text):
        keep.append(text)
        return '\x00%d\x00' % (len(keep) - 1)
    s = _MATH.sub(lambda m: hold(str(escape(m.group(0)))), s)
    s = str(escape(s))
    if links:
        s = _LINK.sub(lambda m: hold('<a href="%s" target="_blank" rel="noopener noreferrer nofollow">%s</a>'
                                     % (m.group(2), m.group(1))), s)
    s = _BOLD.sub(lambda m: '<b>%s</b>' % (m.group(1) or m.group(2)), s)
    s = _ITAL.sub(r'<i>\1</i>', s)
    s = _STRIKE.sub(lambda m: '<s>%s</s>' % (m.group(1) or m.group(2)), s)
    for _ in range(2):   # a link's text was held after its maths
        s = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], s)
    return s


def _blocks(text):
    """Text (no tables) as paragraphs, headings and lists."""
    out, para, lst = [], [], None   # lst: ('ul'|'ol', [items])

    def end_para():
        if para:
            out.append('<p>' + '<br>'.join(para) + '</p>')
            para.clear()

    def end_list():
        nonlocal lst
        if lst:
            out.append('<%s>%s</%s>' % (lst[0], ''.join('<li>%s</li>' % i for i in lst[1]), lst[0]))
            lst = None
    # A display formula may run over lines: keep it on one line for the split.
    text = _MATH.sub(lambda m: m.group(0).replace('\n', ' '), text)
    for raw in text.split('\n'):
        line = raw.rstrip()
        h = re.match(r'^\s{0,3}(#{1,3})\s+(.+)$', line)
        ul = re.match(r'^\s*[-*•]\s+(.+)$', line)
        ol = re.match(r'^\s*\d{1,3}[.)]\s+(.+)$', line)
        if not line.strip():
            end_para(); end_list()
        elif h:
            end_para(); end_list()
            n = len(h.group(1)) + 2              # # → h3, ## → h4, ### → h5
            out.append('<h%d>%s</h%d>' % (n, _inline(h.group(2)), n))
        elif ul or ol:
            end_para()
            kind = 'ul' if ul else 'ol'
            if not lst or lst[0] != kind:
                end_list()
                lst = (kind, [])
            lst[1].append(_inline((ul or ol).group(1)))
        else:
            end_list()
            para.append(_inline(line))
    end_para(); end_list()
    return ''.join(out)


def body_html(text):
    """The notice body as safe HTML (see the module notes). Maths is left for
    MathJax to draw; LaTeX tables become tables."""
    if not text:
        return Markup('')
    s = str(text).replace('\r\n', '\n').replace('\r', '\n')
    if '\\begin{' in s:
        from utils.latex_wrap import split_tabular
        from utils.mathtext import tabular_html
        parts = split_tabular(s)
        html = ''.join(tabular_html(p) if i % 2 else _blocks(p) for i, p in enumerate(parts))
    else:
        html = _blocks(s)
    return Markup('<div class="ann-body">%s</div>' % html)


def title_html(text):
    """The title: the same bold, italic and crossed-out marks as the text
    (WhatsApp or web style), maths left for MathJax, HTML shown as typed.
    No links, headings or lists in a title."""
    t = ' '.join(str(text or '').split())
    return Markup(_inline(t, links=False)) if t else Markup('')


def plain(text, limit=None):
    """Readable one-paragraph text for notifications and lists that can't draw
    maths: marks dropped, maths as Unicode, tables as "(table)"."""
    if not text:
        return ''
    s = str(text)
    if '\\begin{' in s:
        from utils.latex_wrap import split_tabular
        parts = split_tabular(s)
        s = ' '.join('(table)' if i % 2 else p for i, p in enumerate(parts))
    s = _LINK.sub(r'\1', s)
    s = re.sub(r'^\s{0,3}#{1,3}\s+', '', s, flags=re.M)
    s = re.sub(r'^\s*[-*•]\s+', '• ', s, flags=re.M)
    keep = []
    s = _MATH.sub(lambda m: keep.append(m.group(0)) or '\x00%d\x00' % (len(keep) - 1), s)
    s = _BOLD.sub(lambda m: m.group(1) or m.group(2), s)
    s = _ITAL.sub(r'\1', s)
    s = _STRIKE.sub(lambda m: m.group(1) or m.group(2), s)
    s = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], s)
    from utils.mathtext import latex_to_text
    s = ' '.join((latex_to_text(s) or '').split())
    if limit and len(s) > limit:
        s = s[:limit - 1].rstrip() + '…'
    return s


# ------------------------------------------------------------ attachments ---

def ids(raw):
    try:
        v = json.loads(raw or '[]')
    except (ValueError, TypeError):
        return []
    return [int(x) for x in v if str(x).isdigit()] if isinstance(v, list) else []


def dump_ids(values, cap):
    out = []
    for x in values or []:
        try:
            x = int(x)
        except (TypeError, ValueError):
            continue
        if x > 0 and x not in out:
            out.append(x)
    return json.dumps(out[:cap]) if out else None


def _serializer():
    from flask import current_app
    from itsdangerous import URLSafeTimedSerializer
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='notice-file')


def file_token(att_id):
    return _serializer().dumps(int(att_id))


def read_token(token):
    """The attachment id a signed link names, or None (bad or too old)."""
    from itsdangerous import BadSignature
    try:
        return int(_serializer().loads(token, max_age=FILE_DAYS * 86400))
    except (BadSignature, ValueError, TypeError):
        return None


def file_url(att_id, download=False):
    from flask import url_for
    return url_for('comms.notice_file', token=file_token(att_id), dl=1 if download else None)


def _att_rows(id_list):
    from models import db, CommAttachment
    if not id_list:
        return []
    rows = {a.id: a for a in CommAttachment.query.filter(CommAttachment.id.in_(id_list)).all()}
    return [rows[i] for i in id_list if i in rows]


def pictures(a):
    return [{'id': x.id, 'name': x.original_name, 'url': file_url(x.id)} for x in _att_rows(ids(a.picture_ids))]


def file_list(a):
    want = ([a.attachment_id] if a.attachment_id else []) + [i for i in ids(a.file_ids) if i != a.attachment_id]
    return [{'id': x.id, 'name': x.original_name, 'size': x.human_size, 'type': x.content_type or '',
             'url': file_url(x.id, download=True)} for x in _att_rows(want)]


def is_picture(att):
    return (att.content_type or '').startswith('image/') or \
        (att.original_name or '').lower().rsplit('.', 1)[-1] in ('png', 'jpg', 'jpeg', 'gif', 'webp')


# --------------------------------------------------------- who it's for ---

def parse_targets(raw):
    """[(class_id, arm_id or None)] from the stored list."""
    out = []
    try:
        v = json.loads(raw or '[]')
    except (ValueError, TypeError):
        return out
    for t in v if isinstance(v, list) else []:
        m = re.fullmatch(r'c(\d+)(?:a(\d+))?', str(t))
        if m:
            out.append((int(m.group(1)), int(m.group(2)) if m.group(2) else None))
    return out


def clean_targets(values):
    keep = []
    for t in values or []:
        t = str(t).strip()
        if re.fullmatch(r'c\d+(?:a\d+)?', t) and t not in keep:
            keep.append(t)
    return json.dumps(keep[:60]) if keep else None


def _active_term():
    try:
        from routes.cbt import _active_term as at
        return at()
    except Exception:
        return None


def placement(student_id, term=None):
    """(class_id, arm_id) this term, or (None, None)."""
    try:
        from routes.cbt import _student_placement
        return _student_placement(student_id, term or _active_term())
    except Exception:
        return None, None


def writes_jamb(student):
    return bool((getattr(student, 'jamb_subjects', None) or '').strip())


def reaches(a, class_id, arm_id, jamb):
    """Does a student/parent notice reach a student in this class and arm?"""
    if a.jamb_only and not jamb:
        return False
    tg = parse_targets(a.targets)
    if not tg:
        return True
    return any(c == class_id and (arm is None or arm == arm_id) for c, arm in tg)


def for_student(student, limit=50, who='Students'):
    """Notices a student (who='Students') or their parent (who='Parents') sees
    now, pinned first, newest first."""
    from models import Announcement
    class_id, arm_id = placement(student.id)
    jamb = writes_jamb(student)
    rows = (Announcement.query.filter(Announcement.audience.in_(['All', who]))
            .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
            .limit(limit * 3).all())
    out = []
    for a in rows:
        if a.is_active and reaches(a, class_id, arm_id, jamb):
            out.append(a)
            if len(out) >= limit:
                break
    return out


def class_options():
    """Classes this term with their arms, for the "who it's for" picker:
    [{value: 'c3', label: 'SS3', arms: [{value: 'c3a2', label: 'SS3 Gold'}]}]."""
    from models import db, SchoolClass, ClassArm, ClassArmAssignment
    term = _active_term()
    classes = SchoolClass.query.filter_by(is_active=True).order_by(SchoolClass.level, SchoolClass.name).all()
    arms = {}
    if term is not None:
        for caa in ClassArmAssignment.query.filter_by(term_id=term.id).all():
            arm = db.session.get(ClassArm, caa.arm_id)
            if arm is not None and not getattr(arm, 'is_default', False):
                arms.setdefault(caa.class_id, {})[arm.id] = arm.name
    return [{'value': 'c%d' % c.id, 'label': c.name,
             'arms': [{'value': 'c%da%d' % (c.id, aid), 'label': '%s %s' % (c.name, nm)}
                      for aid, nm in sorted(arms.get(c.id, {}).items(), key=lambda x: x[1])]}
            for c in classes]


def target_label(a):
    """"Everyone", "SS3, JSS1 Gold" … plus "· JAMB students"."""
    from models import db, SchoolClass, ClassArm
    names = []
    for cid, aid in parse_targets(a.targets):
        c = db.session.get(SchoolClass, cid)
        if c is None:
            continue
        arm = db.session.get(ClassArm, aid) if aid else None
        names.append(c.name + (' ' + arm.name if arm else ''))
    s = ', '.join(names)
    if a.jamb_only:
        s = (s + ' · ' if s else '') + 'JAMB students only'
    return s


def audience_students(a):
    """The students a notice is for (students it reaches as students), as
    [(student, class name)]. Empty for staff-only and parent-only notices."""
    from models import db, Student, StudentEnrollment, ClassArmAssignment, SchoolClass, ClassArm
    if (a.audience or 'All') not in ('All', 'Students'):
        return []
    term = _active_term()
    if term is None:
        return []
    rows = (db.session.query(StudentEnrollment.student_id, ClassArmAssignment.class_id, ClassArmAssignment.arm_id)
            .join(ClassArmAssignment, StudentEnrollment.class_arm_assignment_id == ClassArmAssignment.id)
            .filter(StudentEnrollment.is_active.is_(True), ClassArmAssignment.term_id == term.id).all())
    place = {sid: (cid, aid) for sid, cid, aid in rows}
    if not place:
        return []
    cnames = {c.id: c.name for c in SchoolClass.query.all()}
    anames = {r.id: (r.name, bool(getattr(r, 'is_default', False))) for r in ClassArm.query.all()}
    out = []
    for st in Student.query.filter(Student.id.in_(list(place)), Student.is_active.is_(True)).all():
        cid, aid = place[st.id]
        if reaches(a, cid, aid, writes_jamb(st)):
            an, default = anames.get(aid, ('', True))
            out.append((st, cnames.get(cid, '') + ('' if default or not an else ' ' + an)))
    out.sort(key=lambda x: (x[1], (x[0].surname or '').lower(), (x[0].first_name or '').lower()))
    return out


# ------------------------------------------------------- seen and replies ---

def mark_seen(student_id, ann_ids):
    """Record that a student opened these notices (once each)."""
    from models import db, AnnouncementSeen
    ann_ids = [int(i) for i in ann_ids or [] if str(i).isdigit()][:100]
    if not ann_ids:
        return 0
    have = {r[0] for r in db.session.query(AnnouncementSeen.announcement_id)
            .filter(AnnouncementSeen.student_id == student_id,
                    AnnouncementSeen.announcement_id.in_(ann_ids)).all()}
    from models import Announcement
    real = {r[0] for r in db.session.query(Announcement.id).filter(Announcement.id.in_(ann_ids)).all()}
    new = [i for i in ann_ids if i in real and i not in have]
    for i in new:
        db.session.add(AnnouncementSeen(announcement_id=i, student_id=student_id))
    if new:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return 0
    return len(new)


def options_for(a):
    return [{'value': v, 'label': l} for v, l in REPLY_OPTIONS.get(a.reply_kind or '', [])]


def reply(a, answer, who, student_id=None, user_id=None):
    """Save (or change) an answer. Raises ValueError for a notice that asks
    for none, or an answer it doesn't offer."""
    from models import db, AnnouncementReply
    if not a.reply_kind or answer not in dict(REPLY_OPTIONS.get(a.reply_kind, [])):
        raise ValueError('This notice does not take that answer.')
    q = AnnouncementReply.query.filter_by(announcement_id=a.id, who=who)
    q = q.filter_by(user_id=user_id) if who == 'staff' else q.filter_by(student_id=student_id)
    row = q.first()
    from utils import timeutil
    if row is None:
        row = AnnouncementReply(announcement_id=a.id, who=who, student_id=student_id, user_id=user_id)
        db.session.add(row)
    row.answer = answer
    row.answered_at = timeutil.now()
    db.session.commit()
    return row


def my_replies(ann_ids, who, student_id=None, user_id=None):
    from models import AnnouncementReply
    if not ann_ids:
        return {}
    q = AnnouncementReply.query.filter(AnnouncementReply.announcement_id.in_(list(ann_ids)),
                                       AnnouncementReply.who == who)
    q = q.filter(AnnouncementReply.user_id == user_id) if who == 'staff' else \
        q.filter(AnnouncementReply.student_id == student_id)
    return {r.announcement_id: r.answer for r in q.all()}


def seen_ids(student_id, ann_ids):
    from models import db, AnnouncementSeen
    if not ann_ids:
        return set()
    return {r[0] for r in db.session.query(AnnouncementSeen.announcement_id)
            .filter(AnnouncementSeen.student_id == student_id,
                    AnnouncementSeen.announcement_id.in_(list(ann_ids))).all()}


def counts(ann_list):
    """{id: {'seen': n, 'replies': {answer: n}}} for the staff list."""
    from sqlalchemy import func
    from models import db, AnnouncementSeen, AnnouncementReply
    ids_ = [a.id for a in ann_list]
    out = {i: {'seen': 0, 'replies': {}} for i in ids_}
    if not ids_:
        return out
    for aid, n in (db.session.query(AnnouncementSeen.announcement_id, func.count(AnnouncementSeen.id))
                   .filter(AnnouncementSeen.announcement_id.in_(ids_))
                   .group_by(AnnouncementSeen.announcement_id).all()):
        out[aid]['seen'] = n
    for aid, ans, n in (db.session.query(AnnouncementReply.announcement_id, AnnouncementReply.answer,
                                         func.count(AnnouncementReply.id))
                        .filter(AnnouncementReply.announcement_id.in_(ids_))
                        .group_by(AnnouncementReply.announcement_id, AnnouncementReply.answer).all()):
        out[aid]['replies'][ans] = n
    return out


def report(a):
    """Seen-by and replies for one notice (staff only): totals, who hasn't
    seen it, and every answer with who gave it."""
    from models import db, AnnouncementSeen, AnnouncementReply, Student, User
    people = audience_students(a)
    seen = {r.student_id: r.seen_at for r in AnnouncementSeen.query.filter_by(announcement_id=a.id).all()}
    fmt = lambda d: d.strftime('%d %b, %H:%M') if d else ''
    rows = [{'id': st.id, 'name': st.full_name, 'class': cls, 'seen': fmt(seen.get(st.id))} for st, cls in people]
    labels = dict(REPLY_OPTIONS.get(a.reply_kind or '', []))
    answers = []
    for r in AnnouncementReply.query.filter_by(announcement_id=a.id).order_by(AnnouncementReply.answered_at.desc()).all():
        if r.who == 'staff':
            u = db.session.get(User, r.user_id) if r.user_id else None
            name = (getattr(u, 'full_name', None) or getattr(u, 'username', None) or 'Staff') if u else 'Staff'
        else:
            st = db.session.get(Student, r.student_id) if r.student_id else None
            name = st.full_name if st else 'Student'
            if r.who == 'parent':
                name = 'Parent of ' + name
        answers.append({'name': name, 'who': r.who, 'answer': labels.get(r.answer, r.answer), 'value': r.answer,
                        'at': fmt(r.answered_at)})
    tally = {}
    for x in answers:
        tally[x['answer']] = tally.get(x['answer'], 0) + 1
    return {'total': len(rows), 'seen': sum(1 for r in rows if r['seen']),
            'not_seen': [r for r in rows if not r['seen']], 'seen_list': [r for r in rows if r['seen']],
            'answers': answers, 'tally': [{'label': l, 'count': tally.get(l, 0)} for _, l in REPLY_OPTIONS.get(a.reply_kind or '', [])]}


# ----------------------------------------------------------- for screens ---

def public(a, seen=None, mine=None, replies=False):
    """A notice for students, parents and staff screens (no counts).
    Students and parents only read notices: the reply buttons are for staff
    (``replies=True``)."""
    return {
        'id': a.id, 'title': a.title or '', 'title_plain': plain(a.title), 'title_html': str(title_html(a.title)),
        'body': a.body or '', 'html': str(body_html(a.body)), 'plain': plain(a.body),
        'category': a.category or 'Info', 'pinned': bool(a.is_pinned),
        'date': a.created_at.strftime('%Y-%m-%d') if a.created_at else '',
        'when': (a.post_at or a.created_at).strftime('%d %b %Y') if (a.post_at or a.created_at) else '',
        'pictures': pictures(a), 'files': file_list(a),
        'reply_kind': (a.reply_kind or '') if replies else '', 'reply_options': options_for(a) if replies else [],
        'my_reply': (mine or {}).get(a.id, ''), 'seen': a.id in (seen or set()),
    }


def staff_extra(a, c=None):
    """What the staff list adds: who it's for, posting time, counts."""
    c = c or {'seen': 0, 'replies': {}}
    labels = dict(REPLY_OPTIONS.get(a.reply_kind or '', []))
    return {
        'targets': [t for t in json.loads(a.targets or '[]')] if a.targets else [],
        'target_label': target_label(a), 'jamb_only': bool(a.jamb_only),
        'post_at_iso': a.post_at.strftime('%Y-%m-%dT%H:%M') if a.post_at else '',
        'post_at': a.post_at.strftime('%d %b %Y, %H:%M') if a.post_at else '',
        'is_posted': bool(a.is_posted), 'picture_ids': ids(a.picture_ids), 'file_ids': ids(a.file_ids),
        'seen_count': c['seen'], 'counts_students': (a.audience or 'All') in ('All', 'Students'),
        'reply_counts': [{'label': labels.get(k, k), 'count': c['replies'].get(k, 0)}
                         for k, _ in REPLY_OPTIONS.get(a.reply_kind or '', [])],
    }


# ---------------------------------------------------------- notifications ---

def notify_staff(a, skip_user_id=None):
    """Ring each active staff member's bell for a notice for everyone or for
    staff (not the poster). Text is plain: maths as Unicode."""
    if (a.audience or 'All') not in ('All', 'Staff') or not a.is_active:
        return
    from models import db, User
    from utils.notify import notify
    try:
        uids = [u.id for u in User.query.filter(User.is_active.is_(True)).all() if u.id != skip_user_id]
        for uid in uids[:500]:
            notify('📢 ' + (plain(a.title, 140) or 'New notice'), plain(a.body, 200),
                   '/communication/announcements', user_id=uid, category='announcement')
    except Exception:
        db.session.rollback()


def run_due(app=None):
    """Send the notifications of notices whose posting time has come (the
    minute job). Students' phones get them through the student app's news."""
    from models import db, Announcement
    from utils import timeutil
    now = timeutil.now()
    try:
        due = Announcement.query.filter(Announcement.post_at.isnot(None), Announcement.post_at <= now,
                                        Announcement.notified_at.is_(None)).limit(20).all()
    except Exception:
        db.session.rollback()
        return 0
    for a in due:
        a.notified_at = now
        db.session.commit()
        notify_staff(a)
    return len(due)
