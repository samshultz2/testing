"""Mock JAMB result sheet (PDF): one A4 page per student, for one student or
the whole exam.

Each page carries the JAMB logo (uploaded once by the school; see
``jamb_logo_path``) and the school's logo, the student's total out of 400 with
position and class comparisons, a score breakdown per subject, five topics to
work on in every subject, progress across mocks, the target course gap, an
automatic teacher's note, signatures and a footer.

Where the topics come from, best first:

1. this mock's own online answers (every question served to the student,
   unanswered ones count as missed);
2. otherwise the student's practice in the study area and earlier online mocks;
3. otherwise the topics JAMB asks most often in that subject (from the bank).

``build_slips`` gathers the data in a handful of batched queries; ``render``
draws it with reportlab. Every block can be switched off (SLIP_OPTIONS).
"""
from __future__ import annotations

import io
import os
from collections import defaultdict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont

_FONTS = os.path.join(os.path.dirname(__file__), '..', 'assets', 'fonts')

# (param, label) — every block is on unless ?param=0.
SLIP_OPTIONS = [
    ('jamb_logo', 'JAMB logo'), ('logo', 'School logo'), ('address', 'School address'),
    ('contact', 'Phone / email'), ('motto', 'School motto'),
    ('photo', 'Passport photo (initials when there is none)'),
    ('position', 'Position in the exam'), ('class_avg', 'Class average comparisons'),
    ('change', 'Change since the previous mock'), ('target', 'Target course & cut-off'),
    ('band_pill', 'Band label under the total (e.g. “Very Good”)'),
    ('score_bar', 'Score bar in the breakdown'),
    ('correct', 'Correct answers per subject'), ('subject_rank', 'Position in each subject'),
    ('topics', 'Topics to work on (5 per subject)'), ('strengths', 'Strong topics'),
    ('progress', 'Progress across mocks'), ('note', 'Teacher’s note & next steps'),
    ('bands', 'Score bands key'), ('signatures', 'Signatures'),
    ('disclaimer', '“Not an official JAMB result” line'), ('printed_on', 'Printed-on date'),
    ('watermark', 'Watermark — faint school logo (colour only)'),
]
TOC_OPTION = ('toc', 'Contents page (names link to their page)')
SLIP_FLAGS = tuple(p for p, _ in SLIP_OPTIONS) + ('toc',)

TOPICS_PER_SUBJECT = 5

BANDS = [(300, 'Excellent'), (250, 'Very Good'), (200, 'Good'), (180, 'Fair'), (0, 'Needs Improvement')]


# ---------------------------------------------------------------------------
# JAMB logo (uploaded once per school)
# ---------------------------------------------------------------------------

def jamb_logo_rel():
    from utils.school import logo_rel
    return os.path.join(os.path.dirname(logo_rel()), 'jamb_logo.png')


def jamb_logo_path():
    try:
        from flask import current_app
        p = os.path.join(current_app.root_path, 'static', jamb_logo_rel())
    except Exception:
        return None
    return p if os.path.exists(p) else None


def jamb_logo_url():
    p = jamb_logo_path()
    if not p:
        return ''
    from flask import url_for
    return url_for('static', filename=jamb_logo_rel()) + '?v=%d' % int(os.path.getmtime(p))


def save_jamb_logo(file_storage):
    """Resize (max 600px) and store an uploaded logo as PNG. Raises ValueError."""
    from flask import current_app
    from PIL import Image
    try:
        im = Image.open(file_storage.stream)
        im.load()
    except Exception:
        raise ValueError('That file is not an image.')
    im = im.convert('RGBA')
    im.thumbnail((600, 600))
    p = os.path.join(current_app.root_path, 'static', jamb_logo_rel())
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, 'PNG', optimize=True)
    return p


def remove_jamb_logo():
    p = jamb_logo_path()
    if p:
        os.remove(p)


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------

def band(total):
    for lo, name in BANDS:
        if (total or 0) >= lo:
            return name
    return BANDS[-1][1]


def _ordinal(n):
    if n is None:
        return '—'
    suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return '%d%s' % (n, suf)


def _ranks(values):
    """{key: competition rank} from {key: score} (1 = highest; ties share)."""
    order = sorted(values.items(), key=lambda kv: -kv[1])
    out, prev, rank = {}, None, 0
    for i, (k, v) in enumerate(order, 1):
        if v != prev:
            rank, prev = i, v
        out[k] = rank
    return out


def _subject_ids(names):
    from models import Subject
    want = {(n or '').strip().lower() for n in names if n}
    out = {}
    for s in Subject.query.all():
        k = (s.name or '').strip().lower()
        if k in want and k not in out:
            out[k] = s.id
    return out


def _online_topics(exam, attempts):
    """{student_id: {subject_name: {'topics': {topic: [correct, total, {sub: missed}]},
    'answered', 'correct', 'served'}}} from the questions each student was served."""
    from models import db, MockJAMBAnswer, MockJAMBQuestion as Q, Subject
    from utils.coded_topics import label_maps, label, NOT_CODED
    if not attempts:
        return {}
    try:
        from utils.mock_jamb_item_analysis import _served_by_attempt
        served = _served_by_attempt(exam, attempts)
    except Exception:
        served = {}
    answers = defaultdict(dict)
    for aid, qid, sel, ok in (db.session.query(MockJAMBAnswer.attempt_id, MockJAMBAnswer.question_id,
                                               MockJAMBAnswer.selected_option, MockJAMBAnswer.is_correct)
                              .filter(MockJAMBAnswer.attempt_id.in_([a.id for a in attempts])).all()):
        answers[aid][qid] = (sel, bool(ok))
    qids = set()
    for a in attempts:
        qids |= set(served.get(a.id) or ()) | set(answers[a.id])
    meta = {}
    ids = list(qids)
    for i in range(0, len(ids), 900):
        for row in (db.session.query(Q.id, Q.subject_id, Subject.name, Q.syllabus_item_code, Q.topic, Q.subtopic)
                    .outerjoin(Subject, Subject.id == Q.subject_id).filter(Q.id.in_(ids[i:i + 900])).all()):
            meta[row[0]] = row[1:]
    maps, coded = label_maps({m[0] for m in meta.values()})
    out = {}
    for a in attempts:
        per = {}
        for qid in (set(served.get(a.id) or ()) | set(answers[a.id])):
            m = meta.get(qid)
            if not m:
                continue
            sid, sname, code, topic, sub = m
            t, st = label(sid, code, topic, sub, maps, coded)
            s = per.setdefault((sname or '').strip().lower(),
                               {'topics': {}, 'answered': 0, 'correct': 0, 'served': 0})
            sel, ok = answers[a.id].get(qid, (None, False))
            s['served'] += 1
            s['answered'] += 1 if sel else 0
            s['correct'] += 1 if ok else 0
            if not t or t == NOT_CODED:
                continue
            rec = s['topics'].setdefault(t, [0, 0, defaultdict(int)])
            rec[0] += 1 if ok else 0
            rec[1] += 1
            if not ok and st:
                rec[2][st] += 1
        out[a.student_id] = per
    return out


def _practice_topics(student_ids, subject_ids):
    """{student_id: {subject_id: {topic: [correct, total, {}]}}} from study-area
    practice and earlier online mocks (bank questions)."""
    from models import db, StudyAnswer, MockJAMBQuestion as Q, MockJAMBAnswer, MockJAMBAttempt
    from utils.coded_topics import label_maps, label, NOT_CODED
    if not student_ids or not subject_ids:
        return {}
    rows = (db.session.query(StudyAnswer.student_id, Q.subject_id, Q.syllabus_item_code, Q.topic, Q.subtopic,
                             StudyAnswer.is_correct)
            .join(Q, Q.id == StudyAnswer.question_id)
            .filter(StudyAnswer.student_id.in_(student_ids), Q.subject_id.in_(subject_ids)).all())
    try:
        rows += (db.session.query(MockJAMBAttempt.student_id, Q.subject_id, Q.syllabus_item_code, Q.topic,
                                  Q.subtopic, MockJAMBAnswer.is_correct)
                 .join(MockJAMBAnswer, MockJAMBAnswer.question_id == Q.id)
                 .join(MockJAMBAttempt, MockJAMBAttempt.id == MockJAMBAnswer.attempt_id)
                 .filter(MockJAMBAttempt.student_id.in_(student_ids), MockJAMBAttempt.status == 'Submitted',
                         Q.subject_id.in_(subject_ids)).all())
    except Exception:
        db.session.rollback()
    maps, coded = label_maps(set(subject_ids))
    out = {}
    for stid, sid, code, topic, sub, ok in rows:
        t, _s = label(sid, code, topic, sub, maps, coded)
        if not t or t == NOT_CODED:
            continue
        rec = out.setdefault(stid, {}).setdefault(sid, {}).setdefault(t, [0, 0, {}])
        rec[0] += 1 if ok else 0
        rec[1] += 1
    return out


def _high_yield(subject_ids):
    """{subject_id: [topic, …]} — the topics with most past questions in the bank."""
    from models import MockJAMBQuestion as Q, db
    from utils.study import usable
    from utils.coded_topics import label_maps, label, NOT_CODED
    maps, coded = label_maps(set(subject_ids))
    out = {}
    for sid in subject_ids:
        counts = defaultdict(int)
        try:
            for code, topic, sub, n in (usable(sid).with_entities(Q.syllabus_item_code, Q.topic, Q.subtopic,
                                                                 db.func.count(Q.id))
                                        .group_by(Q.syllabus_item_code, Q.topic, Q.subtopic).all()):
                t, _s = label(sid, code, topic, sub, maps, coded)
                if t and t != NOT_CODED:
                    counts[t] += n
        except Exception:
            db.session.rollback()
        out[sid] = [t for t, _n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    return out


def _pick_topics(topics, n=TOPICS_PER_SUBJECT):
    """Weakest topics with at least one miss: [{'topic', 'correct', 'total', 'rate', 'sub'}]."""
    rows = []
    for t, (c, k, subs) in topics.items():
        if k and c < k:
            sub = max(subs.items(), key=lambda kv: kv[1])[0] if subs else None
            rows.append({'topic': t, 'correct': c, 'total': k, 'rate': round(100 * c / k), 'sub': sub})
    rows.sort(key=lambda r: (r['rate'], -(r['total'] - r['correct']), r['topic'].lower()))
    return rows[:n]


def _strong_topics(topics, n=3):
    rows = [(t, c, k) for t, (c, k, _s) in topics.items() if k >= 2 and c / k >= 0.75]
    rows.sort(key=lambda r: (-r[1] / r[2], -r[2], r[0].lower()))
    return [r[0] for r in rows[:n]]


def build_slips(exam, student_ids=None, order='name'):
    """One dict per student with everything the page shows."""
    from models import db, Student, MockJAMBAttempt
    from models.mock_jamb import MockJAMBResult, MockJAMBExam
    from sqlalchemy.orm import contains_eager
    from utils.jamb_config import question_count_for, COMPULSORY_SUBJECT

    results = (MockJAMBResult.query.filter_by(mock_exam_id=exam.id)
               .join(Student).options(contains_eager(MockJAMBResult.student)).all())
    if not results:
        return []
    totals = {r.student_id: r.total_score or 0 for r in results}
    rank = _ranks(totals)
    n = len(results)
    cohort_avg = sum(totals.values()) / n
    top = max(totals.values())
    subj_scores = defaultdict(dict)
    for r in results:
        for s in r.subjects_list:
            subj_scores[s['name']][r.student_id] = s['score'] or 0
    subj_avg = {k: sum(v.values()) / len(v) for k, v in subj_scores.items() if v}
    subj_rank = {k: _ranks(v) for k, v in subj_scores.items()}

    picked = [r for r in results if student_ids is None or r.student_id in set(student_ids)]
    pids = [r.student_id for r in picked]

    attempts = (MockJAMBAttempt.query.filter(MockJAMBAttempt.mock_exam_id == exam.id,
                                             MockJAMBAttempt.status == 'Submitted',
                                             MockJAMBAttempt.student_id.in_(pids or [-1])).all())
    att_by = {a.student_id: a for a in attempts}
    online = _online_topics(exam, attempts)

    names = {s['name'] for r in picked for s in r.subjects_list}
    sid_by_name = _subject_ids(names)
    offline_students = [r.student_id for r in picked
                        if not any(v['topics'] for v in (online.get(r.student_id) or {}).values())]
    practice = _practice_topics(offline_students, list(set(sid_by_name.values())))
    yield_cache = {}

    def high_yield(sid):
        if sid not in yield_cache:
            yield_cache.update(_high_yield([sid]))
        return yield_cache.get(sid) or []

    # history: every result of these students up to this exam (date order)
    hist = defaultdict(list)
    q = (db.session.query(MockJAMBResult.student_id, MockJAMBExam.id, MockJAMBExam.exam_number,
                          MockJAMBExam.exam_date, MockJAMBResult.total_score, MockJAMBResult)
         .join(MockJAMBExam, MockJAMBExam.id == MockJAMBResult.mock_exam_id)
         .filter(MockJAMBResult.student_id.in_(pids or [-1])))
    if exam.exam_date:
        q = q.filter(MockJAMBExam.exam_date <= exam.exam_date)
    for stid, eid, num, d, tot, res in q.all():
        hist[stid].append((d, num or 0, eid, tot or 0, res))
    for v in hist.values():
        v.sort(key=lambda x: (x[0] or 0, x[1], x[2]))

    try:
        from routes.mock_waec import _with_class
        klass = {s['student'].id: s.get('klass') or ''
                 for s in _with_class([{'student': r.student, 'summary': None} for r in picked])}
    except Exception:
        klass = {}

    slips = []
    for r in picked:
        st = r.student
        on = online.get(r.student_id) or {}
        att = att_by.get(r.student_id)
        h = [x for x in hist.get(r.student_id, []) if x[2] != exam.id]
        prev = h[-1] if h else None
        prev_subj = {s['name']: s['score'] for s in prev[4].subjects_list} if prev else {}
        subjects = []
        subs = sorted(r.subjects_list, key=lambda s: (s['name'] != COMPULSORY_SUBJECT, s['name']))
        for s in subs:
            key = (s['name'] or '').strip().lower()
            o = on.get(key) or {}
            source, focus, strong = None, [], []
            if o.get('topics'):
                focus, strong, source = _pick_topics(o['topics']), _strong_topics(o['topics']), 'mock'
            if not focus:
                sid = sid_by_name.get(key)
                p = (practice.get(r.student_id) or {}).get(sid) or {}
                if p:
                    focus, strong, source = _pick_topics(p), (strong or _strong_topics(p)), 'practice'
                    if not focus:
                        source = None
            sid = sid_by_name.get(key)
            if len(focus) < TOPICS_PER_SUBJECT and sid:
                # Top up to five with the topics JAMB asks most that aren't already
                # listed or among the student's strong ones.
                have = {t['topic'] for t in focus} | set(strong)
                extra = [{'topic': t, 'correct': None, 'total': None, 'rate': None, 'sub': None}
                         for t in high_yield(sid) if t not in have][:TOPICS_PER_SUBJECT - len(focus)]
                if extra and not focus:
                    source = 'bank'
                focus = focus + extra
            qn = question_count_for(s['name'])
            subjects.append({
                'name': s['name'], 'score': s['score'],
                'correct': o.get('correct') if o else None,
                'questions': o.get('served') or qn if o else qn,
                'answered': o.get('answered') if o else None,
                'avg': subj_avg.get(s['name']),
                'rank': (subj_rank.get(s['name']) or {}).get(r.student_id),
                'of': len(subj_scores.get(s['name']) or {}),
                'prev': prev_subj.get(s['name']),
                'core': s['name'] == COMPULSORY_SUBJECT,
                'focus': focus, 'strong': strong, 'source': source,
            })
        target = None
        try:
            if st.target_course_id and st.target_university_id:
                from models.models_university import effective_cutoff
                target = {'label': '%s, %s' % (st.target_course.name,
                                               st.target_university.abbreviation or st.target_university.name),
                          'cutoff': effective_cutoff(st.target_university, st.target_course)}
            elif st.jamb_target:
                target = {'label': 'Personal target', 'cutoff': int(st.jamb_target)}
        except Exception:
            target = None
        minutes = None
        if att and att.started_at and att.submitted_at:
            minutes = max(1, round((att.submitted_at - att.started_at).total_seconds() / 60))
        total = r.total_score or 0
        slips.append({
            'student': st, 'klass': klass.get(st.id, ''), 'total': total, 'band': band(total),
            'rank': rank.get(r.student_id), 'of': n, 'avg': cohort_avg, 'top': top,
            'subjects': subjects, 'online': bool(on), 'minutes': minutes,
            'duration': (att.duration_minutes if att else None) or exam.duration_minutes,
            'prev': ({'total': prev[3], 'label': 'Mock %d' % prev[1] if prev[1] else 'last mock'} if prev else None),
            'history': [(('M%d' % x[1]) if x[1] else '•', x[3]) for x in h[-5:]] + [
                (('M%d' % exam.exam_number) if exam.exam_number else 'Now', total)],
            'target': target,
        })
    if order == 'rank':
        slips.sort(key=lambda s: (s['rank'] or 9999, s['student'].surname or '', s['student'].first_name or ''))
    else:
        slips.sort(key=lambda s: ((s['student'].surname or '').lower(), (s['student'].first_name or '').lower()))
    for s in slips:
        s['note'] = teacher_note(s)
    return slips


def teacher_note(s):
    """(summary sentence, [next steps]) written from the numbers."""
    total, subs = s['total'], [x for x in s['subjects'] if x['score'] is not None]
    first = s['student'].first_name or 'This student'
    weakest = min(subs, key=lambda x: x['score']) if subs else None
    best = max(subs, key=lambda x: x['score']) if subs else None
    if total >= 300:
        lead = '%s has produced an outstanding result.' % first
    elif total >= 250:
        lead = '%s is performing very well and is within reach of competitive courses.' % first
    elif total >= 200:
        lead = '%s has a good, solid result with clear room to push higher.' % first
    elif total >= 180:
        lead = '%s is close to the common admission mark; steady practice will make the difference.' % first
    else:
        lead = '%s needs focused, daily practice to reach the admission range.' % first
    bits = [lead]
    if best and weakest and best['name'] != weakest['name']:
        bits.append('Strongest in %s (%d); %s (%d) needs the most attention.'
                    % (best['name'], best['score'], weakest['name'], weakest['score']))
    if s.get('prev'):
        d = total - s['prev']['total']
        if d > 0:
            bits.append('Up %d marks since %s — keep it going.' % (d, s['prev']['label']))
        elif d < 0:
            bits.append('Down %d marks since %s.' % (-d, s['prev']['label']))
    steps = []
    if weakest and weakest['focus']:
        steps.append('Revise the %s topics listed above first, one topic a day.' % weakest['name'])
    elif weakest:
        steps.append('Give %s the largest share of revision time.' % weakest['name'])
    if s.get('target') and s['target'].get('cutoff'):
        gap = s['target']['cutoff'] - total
        what = ('the target of %d' % s['target']['cutoff'] if s['target']['label'] == 'Personal target'
                else '%s (cut-off %d)' % (s['target']['label'], s['target']['cutoff']))
        if gap > 0:
            steps.append('Needs %d more marks to reach %s — about %d per subject.' % (gap, what, -(-gap // 4)))
        else:
            steps.append('Already above %s — keep building a safe margin.' % what)
    unanswered = sum((x['questions'] or 0) - (x['answered'] or 0) for x in subs if x.get('answered') is not None)
    if unanswered >= 5:
        steps.append('%d questions were left blank — never leave a question unanswered.' % unanswered)
    if s.get('minutes') and s.get('duration') and s['minutes'] < 0.6 * s['duration'] and total < 250:
        steps.append('Finished in %d of %d minutes — use the full time to check answers.'
                     % (s['minutes'], s['duration']))
    steps.append('Practise timed past questions in the student portal every day.')
    return ' '.join(bits), steps[:3]


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------

INK = colors.HexColor('#101828')
BODY = colors.HexColor('#344054')
MUTED = colors.HexColor('#667085')
FAINT = colors.HexColor('#98A2B3')
LINE = colors.HexColor('#E4E7EC')
CARD = colors.HexColor('#F6F8FA')
TRACK = colors.HexColor('#E7EBF0')
PRIMARY = colors.HexColor('#0B6B4B')
PRIMARY_DK = colors.HexColor('#074B35')
PRIMARY_SOFT = colors.HexColor('#E6F3ED')
GOLD = colors.HexColor('#B7862B')
GOLD_SOFT = colors.HexColor('#FBF3E2')

LEVEL = {   # band -> (soft, strong)
    'Excellent': ('#DCFAE6', '#067647'), 'Very Good': ('#DDF4F8', '#0E7090'),
    'Good': ('#E0E7FF', '#3538CD'), 'Fair': ('#FEF0C7', '#B54708'),
    'Needs Improvement': ('#FEE4E2', '#B42318'),
}


def _score_tone(score):
    if score is None:
        return '#98A2B3'
    if score >= 70:
        return '#079455'
    if score >= 50:
        return '#1570EF'
    if score >= 40:
        return '#DC6803'
    return '#D92D20'


def _fonts():
    have = pdfmetrics.getRegisteredFontNames()
    if 'MjInter' not in have:
        try:
            for name, f in (('MjInter', 'Inter-Regular.ttf'), ('MjInter-M', 'Inter-Medium.ttf'),
                            ('MjInter-SB', 'Inter-SemiBold.ttf'), ('MjInter-B', 'Inter-Bold.ttf'),
                            ('MjJak-XB', 'PlusJakartaSans-ExtraBold.ttf')):
                pdfmetrics.registerFont(TTFont(name, os.path.join(_FONTS, f)))
        except Exception:
            return {'r': 'Helvetica', 'm': 'Helvetica', 'sb': 'Helvetica-Bold', 'b': 'Helvetica-Bold',
                    'xb': 'Helvetica-Bold'}
    return {'r': 'MjInter', 'm': 'MjInter-M', 'sb': 'MjInter-SB', 'b': 'MjInter-B', 'xb': 'MjJak-XB'}


def _on(opts, k):
    return (opts or {}).get(k, True) is not False


def _fit(text, font, size, width, min_size=5.5):
    while size > min_size and stringWidth(text, font, size) > width:
        size -= 0.25
    return size


def _clip(text, font, size, width):
    text = text or ''
    if stringWidth(text, font, size) <= width:
        return text
    while text and stringWidth(text + '…', font, size) > width:
        text = text[:-1]
    return text.rstrip() + '…'


def _wrap(text, font, size, width):
    words, lines, cur = (text or '').split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if stringWidth(t, font, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _spaced(c, x, y, text, font, size, color, spacing=0.9, align='left'):
    w = stringWidth(text, font, size) + spacing * max(len(text) - 1, 0)
    if align == 'right':
        x -= w
    elif align == 'center':
        x -= w / 2
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(spacing)
    t.textOut(text)
    t.setCharSpace(0)
    c.drawText(t)
    return w


def _img(c, path, x, y, w, h):
    """Draw an image file fitted (aspect kept) and centred in the box."""
    try:
        from reportlab.lib.utils import ImageReader
        ir = ImageReader(path)
        iw, ih = ir.getSize()
        s = min(w / iw, h / ih)
        dw, dh = iw * s, ih * s
        c.drawImage(ir, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask='auto')
        return True
    except Exception:
        return False


class _Pal:
    def __init__(self, bw):
        g = colors.HexColor
        self.bw = bw
        self.primary = colors.black if bw else PRIMARY
        self.primary_dk = colors.black if bw else PRIMARY_DK
        self.primary_soft = g('#EEEEEE') if bw else PRIMARY_SOFT
        self.gold = g('#444444') if bw else GOLD
        self.gold_soft = g('#F2F2F2') if bw else GOLD_SOFT
        self.card = colors.white if bw else CARD
        self.track = g('#E2E2E2') if bw else TRACK

    def tone(self, score):
        return colors.HexColor('#222222' if self.bw else _score_tone(score))

    def level(self, name):
        soft, strong = LEVEL.get(name, ('#EEEEEE', '#333333'))
        if self.bw:
            return colors.HexColor('#EDEDED'), colors.black
        return colors.HexColor(soft), colors.HexColor(strong)


def _header(c, F, P, school, exam, opts, L, R, top):
    """Logos either side of the centred school block. Returns the y below it."""
    PW = R - L
    h = 50
    jl = jamb_logo_path() if _on(opts, 'jamb_logo') else None
    sl = (school or {}).get('logo_path') if _on(opts, 'logo') else None
    if jl:
        _img(c, jl, L, top - h, h, h)
    elif _on(opts, 'jamb_logo'):
        # No logo uploaded yet: a plain "MOCK UTME" seal (not JAMB's emblem).
        cx, cy, rr = L + h / 2, top - h / 2, h / 2 - 1
        c.setStrokeColor(P.primary)
        c.setLineWidth(1.4)
        c.circle(cx, cy, rr, stroke=1, fill=0)
        c.setLineWidth(0.5)
        c.circle(cx, cy, rr - 3.2, stroke=1, fill=0)
        _spaced(c, cx, cy + 2, 'MOCK', F['b'], 8.5, P.primary, 0.8, 'center')
        _spaced(c, cx, cy - 8, 'UTME', F['b'], 8.5, P.primary, 0.8, 'center')
    if sl and os.path.exists(sl):
        _img(c, sl, R - h, top - h, h, h)
    cx = L + PW / 2
    inner = PW - 2 * (h + 14)
    name = (school or {}).get('name') or 'School'
    size = _fit(name.upper(), F['xb'], 15.5, inner, 9)
    y = top - 16
    c.setFillColor(INK)
    c.setFont(F['xb'], size)
    c.drawCentredString(cx, y, name.upper())
    y -= 11
    if _on(opts, 'address') and school.get('address'):
        txt = _clip(school['address'], F['r'], 7.6, inner)
        c.setFont(F['r'], 7.6)
        c.setFillColor(BODY)
        c.drawCentredString(cx, y, txt)
        y -= 9.5
    if _on(opts, 'contact'):
        bits = [b for b in (school.get('phone'), school.get('email')) if b]
        if bits:
            c.setFont(F['r'], 7.2)
            c.setFillColor(MUTED)
            c.drawCentredString(cx, y, _clip('  ·  '.join(bits), F['r'], 7.2, inner))
            y -= 9.5
    if _on(opts, 'motto') and school.get('motto'):
        c.setFont(F['m'], 7.2)
        c.setFillColor(P.gold)
        c.drawCentredString(cx, y, _clip('“%s”' % school['motto'], F['m'], 7.2, inner))
    return top - h - 8


def _title_band(c, F, P, exam, L, R, y, label='MOCK UTME  ·  STATEMENT OF RESULT'):
    h = 27
    c.setFillColor(P.primary)
    c.roundRect(L, y - h, R - L, h, 7, stroke=0, fill=1)
    if not P.bw:
        c.setFillColor(P.primary_dk)
        c.roundRect(R - 200, y - h, 200, h, 7, stroke=0, fill=1)
        c.rect(R - 200, y - h, 10, h, stroke=0, fill=1)
    _spaced(c, L + 13, y - 17.5, label, F['b'], 9.6, colors.white, 1.3)
    parts = [exam.display_name]
    if exam.session:
        parts.append(exam.session.name)
    c.setFont(F['sb'], 8.2)
    c.setFillColor(colors.white)
    c.drawRightString(R - 12, y - 12.5, _clip(' · '.join(parts), F['sb'], 8.2, 178))
    if exam.exam_date:
        c.setFont(F['r'], 7.2)
        c.setFillColor(colors.HexColor('#D1E9DF') if not P.bw else colors.white)
        c.drawRightString(R - 12, y - 21.5, exam.exam_date.strftime('%d %B %Y').lstrip('0'))
    return y - h - 9


def _photo(student):
    try:
        from utils.mock_slip_profile import _photo_reader
        return _photo_reader(student)
    except Exception:
        return None


def _candidate(c, F, P, s, opts, L, R, y):
    """Profile card: photo, name and chips on the left; the score ring on the right."""
    h = 92
    c.setFillColor(P.card)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.roundRect(L, y - h, R - L, h, 10, stroke=1, fill=1)
    st = s['student']
    x = L + 13
    if _on(opts, 'photo'):
        pw, ph = 56, 68
        py = y - 12 - ph
        ir = _photo(st)
        c.saveState()
        p = c.beginPath()
        p.roundRect(x, py, pw, ph, 7)
        c.clipPath(p, stroke=0, fill=0)
        if ir is not None:
            iw, ih = ir.getSize()
            sc = max(pw / iw, ph / ih)
            c.drawImage(ir, x + (pw - iw * sc) / 2, py + (ph - ih * sc) / 2, iw * sc, ih * sc)
        else:
            c.setFillColor(P.primary_soft)
            c.rect(x, py, pw, ph, stroke=0, fill=1)
            ini = ''.join(p[0] for p in (st.surname or '', st.first_name or '') if p).upper() or '?'
            c.setFillColor(P.primary)
            c.setFont(F['xb'], 20)
            c.drawCentredString(x + pw / 2, py + ph / 2 - 7, ini[:2])
        c.restoreState()
        x += pw + 13
    ring_d = 74
    ring_x = R - 16 - ring_d
    text_w = ring_x - 16 - x
    _spaced(c, x, y - 21, 'CANDIDATE', F['sb'], 6.4, MUTED, 1.1)
    name = ' '.join(p for p in ((st.surname or '').upper(), st.first_name or '', st.middle_name or '') if p)
    size = _fit(name, F['xb'], 16, text_w, 10)
    c.setFillColor(INK)
    c.setFont(F['xb'], size)
    c.drawString(x, y - 39, name)
    # chips
    chips = [('ID', st.student_id)]
    if s.get('klass'):
        chips.append(('CLASS', s['klass']))
    if st.gender:
        chips.append(('', st.gender))
    if getattr(st, 'jamb_reg_number', None):
        chips.append(('JAMB REG', st.jamb_reg_number))
    cx, cy = x, y - 58
    for lab, val in chips:
        val = str(val or '')
        w = (stringWidth(lab, F['sb'], 6) + 4 if lab else 0) + stringWidth(val, F['m'], 7.4) + 14
        if cx + w > x + text_w:
            break
        c.setFillColor(colors.white)
        c.setStrokeColor(LINE)
        c.roundRect(cx, cy - 4.5, w, 15, 7.5, stroke=1, fill=1)
        tx = cx + 7
        if lab:
            c.setFillColor(MUTED)
            c.setFont(F['sb'], 6)
            c.drawString(tx, cy + 0.5, lab)
            tx += stringWidth(lab, F['sb'], 6) + 4
        c.setFillColor(INK)
        c.setFont(F['m'], 7.4)
        c.drawString(tx, cy, val)
        cx += w + 5
    subj = ', '.join(x_['name'] for x_ in s['subjects'])
    c.setFont(F['r'], 7.4)
    c.setFillColor(BODY)
    c.drawString(x, y - 78, _clip('Subjects: ' + subj, F['r'], 7.4, text_w))
    # ring
    rcx, rcy, rr = ring_x + ring_d / 2, y - h / 2 + 4, ring_d / 2
    soft, strong = P.level(s['band'])
    c.setStrokeColor(P.track)
    c.setLineWidth(7)
    c.circle(rcx, rcy, rr - 4, stroke=1, fill=0)
    frac = max(0.0, min(1.0, (s['total'] or 0) / 400.0))
    if frac > 0:
        c.setStrokeColor(strong)
        c.setLineCap(1)
        p = c.beginPath()
        p.arc(rcx - rr + 4, rcy - rr + 4, rcx + rr - 4, rcy + rr - 4, startAng=90, extent=-360 * frac)
        c.drawPath(p, stroke=1, fill=0)
        c.setLineCap(0)
    c.setFillColor(INK)
    c.setFont(F['xb'], 21)
    c.drawCentredString(rcx, rcy - 2, str(s['total']))
    c.setFont(F['m'], 7)
    c.setFillColor(MUTED)
    c.drawCentredString(rcx, rcy - 12, 'out of 400')
    if _on(opts, 'band_pill'):
        lab = s['band']
        w = stringWidth(lab, F['b'], 7) + 14
        c.setFillColor(soft)
        c.roundRect(rcx - w / 2, y - h + 4, w, 13, 6.5, stroke=0, fill=1)
        c.setFillColor(strong)
        c.setFont(F['b'], 7)
        c.drawCentredString(rcx, y - h + 8.2, lab)
    return y - h - 8


def _tiles(c, F, P, s, opts, L, R, y):
    tiles = []
    if _on(opts, 'position') and s['rank']:
        pct = -(-100 * s['rank'] // max(1, s['of']))          # rank 1 of 7 -> top 15%
        sub = ('Top %d%%' % pct) if s['of'] > 1 and pct <= 50 else ''
        tiles.append(('POSITION', _ordinal(s['rank']), 'of %d · %s' % (s['of'], sub) if sub else 'of %d' % s['of'], None))
    if _on(opts, 'class_avg'):
        d = s['total'] - s['avg']
        tiles.append(('CLASS AVERAGE', '%d' % round(s['avg']),
                      ('%+d vs average' % round(d)) if round(d) else 'level with average',
                      '#079455' if d > 0 else '#D92D20' if d < 0 else None))
        tiles.append(('HIGHEST SCORE', str(s['top']), 'in this mock', None))
    if _on(opts, 'change'):
        if s.get('prev'):
            d = s['total'] - s['prev']['total']
            tiles.append(('CHANGE', ('%+d' % d) if d else '0', 'since %s (%d)' % (s['prev']['label'], s['prev']['total']),
                          '#079455' if d > 0 else '#D92D20' if d < 0 else None))
        else:
            tiles.append(('CHANGE', '—', 'first mock on record', None))
    if _on(opts, 'target') and s.get('target') and s['target'].get('cutoff'):
        gap = s['total'] - s['target']['cutoff']
        tiles.append(('TARGET %d' % s['target']['cutoff'], ('%+d' % gap) if gap else 'On mark',
                      s['target']['label'], '#079455' if gap >= 0 else '#D92D20'))
    elif s.get('minutes') and s.get('duration'):
        tiles.append(('TIME USED', '%d min' % s['minutes'], 'of %d minutes' % s['duration'], None))
    tiles = tiles[:5]
    if not tiles:
        return y
    gap = 7
    h = 44
    w = (R - L - gap * (len(tiles) - 1)) / len(tiles)
    for i, (lab, val, sub, tone) in enumerate(tiles):
        x = L + i * (w + gap)
        c.setFillColor(colors.white)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.roundRect(x, y - h, w, h, 8, stroke=1, fill=1)
        _spaced(c, x + 9, y - 12.5, _clip(lab, F['sb'], 5.8, w - 18), F['sb'], 5.8, MUTED, 0.9)
        col = colors.HexColor(tone) if (tone and not P.bw) else INK
        c.setFillColor(col)
        c.setFont(F['xb'], _fit(val, F['xb'], 14.5, w - 18, 9))
        c.drawString(x + 9, y - 28.5, val)
        c.setFont(F['r'], 6.6)
        c.setFillColor(MUTED)
        c.drawString(x + 9, y - 38, _clip(sub, F['r'], 6.6, w - 18))
    return y - h - 11


def _section(c, F, P, title, L, y, right=None, R=None):
    c.setFillColor(P.primary)
    c.roundRect(L, y - 9.5, 3, 11, 1.5, stroke=0, fill=1)
    _spaced(c, L + 9, y - 7.5, title, F['b'], 8, INK, 1.0)
    if right and R:
        c.setFont(F['r'], 6.8)
        c.setFillColor(MUTED)
        c.drawRightString(R, y - 7.5, right)
    return y - 16


def _breakdown(c, F, P, s, opts, L, R, y):
    show_c, show_r, show_a = _on(opts, 'correct'), _on(opts, 'subject_rank'), _on(opts, 'class_avg')
    show_bar = _on(opts, 'score_bar')
    note = ('bar = score out of 100' + ('  ·  tick = class average' if show_a else '')) if show_bar else None
    y = _section(c, F, P, 'SCORE BREAKDOWN', L, y, note, R)
    cols = [('SUBJECT', 132, 'l')]
    if show_c:
        cols.append(('CORRECT', 52, 'c'))
    if show_bar:
        cols.append(('SCORE', 0, 'bar'))
    cols.append(('/100', 34, 'c'))
    if show_a:
        cols.append(('CLASS AVG', 46, 'c'))
    if _on(opts, 'change'):
        cols.append(('CHANGE', 40, 'c'))
    if show_r:
        cols.append(('POSITION', 52, 'c'))
    fixed = sum(w for _, w, _ in cols)
    if show_bar:
        bar_w = (R - L) - fixed
        cols = [(t, (bar_w if k == 'bar' else w), k) for t, w, k in cols]
    else:                          # no bar: spread the other columns across the width
        f = (R - L) / fixed
        cols = [(t, w * f, k) for t, w, k in cols]
    hh, rh = 17, 22
    c.setFillColor(P.primary_soft)
    c.roundRect(L, y - hh, R - L, hh, 5, stroke=0, fill=1)
    x = L
    for t, w, k in cols:
        if k == 'l':
            _spaced(c, x + 9, y - 11.3, t, F['sb'], 6, P.primary_dk, 0.8)
        elif k == 'bar':
            _spaced(c, x + 4, y - 11.3, t, F['sb'], 6, P.primary_dk, 0.8)
        else:
            _spaced(c, x + w / 2, y - 11.3, t, F['sb'], 6, P.primary_dk, 0.8, 'center')
        x += w
    y -= hh
    for i, sub in enumerate(s['subjects']):
        top = y
        if i % 2 == 1:
            c.setFillColor(colors.HexColor('#FAFBFC') if not P.bw else colors.white)
            c.rect(L, y - rh, R - L, rh, stroke=0, fill=1)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(L, y - rh, R, y - rh)
        mid = y - rh / 2 - 3
        x = L
        for t, w, k in cols:
            if t == 'SUBJECT':
                c.setFillColor(INK)
                nm = sub['name']
                fs = _fit(nm, F['sb'], 8.4, w - 40 if sub['core'] else w - 14, 6.5)
                c.setFont(F['sb'], fs)
                c.drawString(x + 9, mid, nm)
                if sub['core']:
                    tx = x + 9 + stringWidth(nm, F['sb'], fs) + 5
                    c.setFillColor(P.gold_soft)
                    c.roundRect(tx, mid - 2, 27, 10, 3, stroke=0, fill=1)
                    c.setFillColor(P.gold)
                    c.setFont(F['b'], 5.6)
                    c.drawCentredString(tx + 13.5, mid + 0.8, 'CORE')
            elif t == 'CORRECT':
                c.setFont(F['m'], 7.8)
                c.setFillColor(BODY)
                v = ('%d/%d' % (sub['correct'], sub['questions'])) if sub['correct'] is not None else '—'
                c.drawCentredString(x + w / 2, mid, v)
            elif k == 'bar':
                bx, bw_ = x + 4, w - 12
                by = y - rh / 2 - 3
                c.setFillColor(P.track)
                c.roundRect(bx, by, bw_, 6, 3, stroke=0, fill=1)
                sc = sub['score'] or 0
                if sc > 0:
                    c.setFillColor(P.tone(sc))
                    c.roundRect(bx, by, max(6, bw_ * min(sc, 100) / 100), 6, 3, stroke=0, fill=1)
                if show_a and sub['avg'] is not None:
                    ax = bx + bw_ * min(sub['avg'], 100) / 100
                    c.setStrokeColor(INK)
                    c.setLineWidth(1.1)
                    c.line(ax, by - 2.5, ax, by + 8.5)
            elif t == '/100':
                c.setFont(F['xb'], 10)
                c.setFillColor(P.tone(sub['score']))
                c.drawCentredString(x + w / 2, mid - 0.5, '—' if sub['score'] is None else str(sub['score']))
            elif t == 'CLASS AVG':
                c.setFont(F['r'], 7.8)
                c.setFillColor(BODY)
                c.drawCentredString(x + w / 2, mid, '—' if sub['avg'] is None else '%d' % round(sub['avg']))
            elif t == 'CHANGE':
                d = None if sub['prev'] is None or sub['score'] is None else sub['score'] - sub['prev']
                c.setFont(F['sb'], 7.8)
                c.setFillColor(MUTED if not d or P.bw else colors.HexColor('#079455' if d > 0 else '#D92D20'))
                c.drawCentredString(x + w / 2, mid, '—' if d is None else ('%+d' % d if d else '0'))
            elif t == 'POSITION':
                c.setFont(F['m'], 7.8)
                c.setFillColor(BODY)
                c.drawCentredString(x + w / 2, mid, '%s / %d' % (_ordinal(sub['rank']), sub['of']) if sub['rank'] else '—')
            x += w
        y = top - rh
    # total row
    c.setFillColor(P.primary)
    c.roundRect(L, y - 20, R - L, 20, 5, stroke=0, fill=1)
    _spaced(c, L + 9, y - 13.2, 'TOTAL', F['b'], 7.4, colors.white, 1.0)
    x = L
    for t, w, k in cols:
        if t == '/100':
            c.setFillColor(colors.white)
            c.setFont(F['xb'], 10.5)
            c.drawCentredString(x + w / 2, y - 13.8, str(s['total']))
            c.setFont(F['r'], 6.6)
            c.drawString(x + w / 2 + stringWidth(str(s['total']), F['xb'], 10.5) / 2 + 2, y - 13.6, '/400')
        if t == 'CLASS AVG':
            c.setFillColor(colors.white)
            c.setFont(F['m'], 7.8)
            c.drawCentredString(x + w / 2, y - 13.4, '%d' % round(s['avg']))
        if t == 'CHANGE' and s.get('prev'):
            d = s['total'] - s['prev']['total']
            c.setFillColor(colors.white)
            c.setFont(F['sb'], 7.8)
            c.drawCentredString(x + w / 2, y - 13.4, ('%+d' % d) if d else '0')
        if t == 'POSITION' and s['rank']:
            c.setFillColor(colors.white)
            c.setFont(F['sb'], 7.8)
            c.drawCentredString(x + w / 2, y - 13.4, '%s / %d' % (_ordinal(s['rank']), s['of']))
        x += w
    return y - 20 - 12


_SOURCE = {'mock': 'from this mock', 'practice': 'from practice',
           'bank': 'most-asked topics'}


def _topics(c, F, P, s, opts, L, R, y, h_avail):
    y = _section(c, F, P, 'TOPICS TO WORK ON', L, y, 'weakest first  ·  correct / asked', R)
    subs = s['subjects'][:4]
    gap = 8
    cw = (R - L - gap) / 2
    rows = 2 if len(subs) > 2 else 1
    ch = min(124, (h_avail - 16 - gap * (rows - 1)) / rows)
    show_strong = _on(opts, 'strengths')
    for i, sub in enumerate(subs):
        col, row = i % 2, i // 2
        x = L + col * (cw + gap)
        top = y - row * (ch + gap)
        c.setFillColor(colors.white)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.roundRect(x, top - ch, cw, ch, 9, stroke=1, fill=1)
        # head
        tone = P.tone(sub['score'])
        c.setFillColor(tone)
        c.roundRect(x, top - 4, cw, 4, 2, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont(F['b'], 8.6)
        c.drawString(x + 10, top - 17, _clip(sub['name'], F['b'], 8.6, cw - 90))
        src = _SOURCE.get(sub['source'] or '', '')
        if src:
            c.setFont(F['r'], 6.2)
            c.setFillColor(FAINT)
            c.drawString(x + 10, top - 25.5, src)
        pill = '%s / 100' % ('—' if sub['score'] is None else sub['score'])
        pw = stringWidth(pill, F['b'], 7.2) + 12
        soft = colors.HexColor('#F2F4F7')
        c.setFillColor(soft)
        c.roundRect(x + cw - 10 - pw, top - 21, pw, 13, 6.5, stroke=0, fill=1)
        c.setFillColor(tone)
        c.setFont(F['b'], 7.2)
        c.drawCentredString(x + cw - 10 - pw / 2, top - 16.8, pill)
        ry = top - 33
        line_h = (ch - 33 - (14 if show_strong else 6)) / TOPICS_PER_SUBJECT
        line_h = min(line_h, 16)
        if not sub['focus']:
            c.setFont(F['r'], 7.2)
            c.setFillColor(MUTED)
            msg = ('No topic data yet — sit the mock online or practise in the student portal.'
                   if sub['source'] is None else 'No missed topics — excellent work.')
            for j, ln in enumerate(_wrap(msg, F['r'], 7.2, cw - 20)[:3]):
                c.drawString(x + 10, ry - 8 - j * 9, ln)
        for j, t in enumerate(sub['focus'][:TOPICS_PER_SUBJECT]):
            ly = ry - j * line_h - line_h / 2 - 2
            # number dot
            c.setFillColor(P.primary_soft)
            c.circle(x + 15, ly + 2.6, 5.4, stroke=0, fill=1)
            c.setFillColor(P.primary)
            c.setFont(F['b'], 6.2)
            c.drawCentredString(x + 15, ly + 0.5, str(j + 1))
            has_rate = t['total'] is not None
            name_w = cw - 26 - (66 if has_rate else 50)
            label = t['topic']
            c.setFillColor(INK)
            c.setFont(F['m'], 7.4)
            c.drawString(x + 25, ly, _clip(label, F['m'], 7.4, name_w))
            if not has_rate:
                c.setFont(F['r'], 6.2)
                c.setFillColor(FAINT)
                c.drawRightString(x + cw - 10, ly, 'often asked')
            if has_rate:
                bx = x + cw - 10 - 30
                c.setFillColor(P.track)
                c.roundRect(bx, ly + 0.6, 30, 4, 2, stroke=0, fill=1)
                if t['correct']:
                    c.setFillColor(P.tone(t['rate']))
                    c.roundRect(bx, ly + 0.6, max(4, 30 * t['correct'] / t['total']), 4, 2, stroke=0, fill=1)
                c.setFont(F['sb'], 6.8)
                c.setFillColor(BODY)
                c.drawRightString(bx - 5, ly, '%d/%d' % (t['correct'], t['total']))
            if j < min(len(sub['focus']), TOPICS_PER_SUBJECT) - 1:
                c.setStrokeColor(colors.HexColor('#F0F2F5'))
                c.setLineWidth(0.5)
                c.line(x + 25, ly - line_h / 2 + 1.5, x + cw - 10, ly - line_h / 2 + 1.5)
        if show_strong and sub['strong']:
            c.setFont(F['sb'], 6.4)
            c.setFillColor(colors.HexColor('#067647') if not P.bw else INK)
            lab = 'Strong in: '
            c.drawString(x + 10, top - ch + 7, lab)
            c.setFont(F['r'], 6.4)
            c.setFillColor(BODY)
            c.drawString(x + 10 + stringWidth(lab, F['sb'], 6.4), top - ch + 7,
                         _clip(', '.join(sub['strong']), F['r'], 6.4, cw - 20 - stringWidth(lab, F['sb'], 6.4)))
    return y - rows * ch - (rows - 1) * gap - 11


def _progress(c, F, P, s, x, y, w, h):
    c.setFillColor(P.card)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.roundRect(x, y - h, w, h, 9, stroke=1, fill=1)
    _spaced(c, x + 10, y - 14, 'PROGRESS ACROSS MOCKS', F['b'], 6.6, INK, 0.9)
    pts = s['history']
    gx, gy, gw, gh = x + 26, y - h + 16, w - 40, h - 40
    c.setStrokeColor(LINE)
    c.setLineWidth(0.4)
    for v in (0, 100, 200, 300, 400):
        yy = gy + gh * v / 400
        c.line(gx, yy, gx + gw, yy)
        c.setFont(F['r'], 5.4)
        c.setFillColor(FAINT)
        c.drawRightString(gx - 3, yy - 1.8, str(v))
    if len(pts) < 2:
        c.setFont(F['r'], 7)
        c.setFillColor(MUTED)
        c.drawCentredString(gx + gw / 2, gy + gh / 2 + 6, 'First mock on record —')
        c.drawCentredString(gx + gw / 2, gy + gh / 2 - 4, 'the trend appears after the next one.')
    inset = 14
    step = (gw - 2 * inset) / max(1, len(pts) - 1)
    xy = [(gx + (inset + i * step if len(pts) > 1 else gw / 2), gy + gh * min(v, 400) / 400)
          for i, (_l, v) in enumerate(pts)]
    if len(xy) > 1:
        if not P.bw:
            p = c.beginPath()
            p.moveTo(xy[0][0], gy)
            for a, b in xy:
                p.lineTo(a, b)
            p.lineTo(xy[-1][0], gy)
            p.close()
            c.setFillColor(colors.HexColor('#E6F3ED'))
            c.drawPath(p, stroke=0, fill=1)
        c.setStrokeColor(P.primary)
        c.setLineWidth(1.6)
        p = c.beginPath()
        p.moveTo(*xy[0])
        for a, b in xy[1:]:
            p.lineTo(a, b)
        c.drawPath(p, stroke=1, fill=0)
    for i, ((a, b), (lab, v)) in enumerate(zip(xy, pts)):
        last = i == len(xy) - 1
        c.setFillColor(colors.white)
        c.setStrokeColor(P.primary)
        c.setLineWidth(1.3)
        c.circle(a, b, 2.8 if last else 2.2, stroke=1, fill=1)
        if last:
            c.setFillColor(P.primary)
            c.circle(a, b, 1.5, stroke=0, fill=1)
        c.setFont(F['b'] if last else F['sb'], 6.4)
        c.setFillColor(INK)
        c.drawCentredString(a, b + 5, str(v))
        c.setFont(F['r'], 5.8)
        c.setFillColor(MUTED)
        c.drawCentredString(a, gy - 8, lab)


def _note(c, F, P, s, x, y, w, h):
    c.setFillColor(P.gold_soft)
    c.roundRect(x, y - h, w, h, 9, stroke=0, fill=1)
    _spaced(c, x + 11, y - 14, 'TEACHER’S NOTE & NEXT STEPS', F['b'], 6.6, P.gold, 0.9)
    lead, steps = s['note']
    yy = y - 26
    c.setFillColor(INK)
    for ln in _wrap(lead, F['m'], 7.4, w - 22)[:3]:
        c.setFont(F['m'], 7.4)
        c.drawString(x + 11, yy, ln)
        yy -= 9.4
    yy -= 2
    for st in steps:
        lines = _wrap(st, F['r'], 7, w - 32)[:2]
        if yy - 9 * (len(lines) - 1) < y - h + 6:
            break
        c.setFillColor(P.gold)
        c.circle(x + 14, yy + 2.3, 1.7, stroke=0, fill=1)
        c.setFillColor(BODY)
        for ln in lines:
            c.setFont(F['r'], 7)
            c.drawString(x + 21, yy, ln)
            yy -= 9
        yy -= 1.5


def _bands_key(c, F, P, x, y, w):
    _spaced(c, x, y, 'SCORE BANDS', F['b'], 6, MUTED, 0.9)
    items = [('300+', 'Excellent'), ('250–299', 'Very Good'), ('200–249', 'Good'), ('180–199', 'Fair'),
             ('< 180', 'Needs Improvement')]
    cx = x + 52
    for rng, name in items:
        soft, strong = P.level(name)
        t = '%s %s' % (rng, name)
        tw = stringWidth(rng, F['b'], 6.2) + stringWidth(' ' + name, F['r'], 6.2) + 12
        c.setFillColor(soft)
        c.roundRect(cx, y - 3.5, tw, 11, 5.5, stroke=0, fill=1)
        c.setFillColor(strong)
        c.setFont(F['b'], 6.2)
        c.drawString(cx + 6, y, rng)
        c.setFont(F['r'], 6.2)
        c.drawString(cx + 6 + stringWidth(rng, F['b'], 6.2), y, ' ' + name)
        cx += tw + 4
        if cx > x + w:
            break


def _signatures(c, F, P, signers, L, R, y):
    labels = {'both': ['Class Teacher', 'Principal'], 'principal': ['Principal'],
              'teacher': ['Class Teacher'], 'none': []}.get(signers, ['Class Teacher', 'Principal'])
    if not labels:
        return
    w = 150
    xs = [L, R - w] if len(labels) == 2 else [R - w]
    for lx, lab in zip(xs, labels):
        c.setStrokeColor(FAINT)
        c.setLineWidth(0.6)
        c.line(lx, y, lx + w, y)
        c.setFont(F['sb'], 6.8)
        c.setFillColor(BODY)
        c.drawString(lx, y - 9, lab)
        c.setFont(F['r'], 6.4)
        c.setFillColor(FAINT)
        c.drawRightString(lx + w, y - 9, 'Signature & date')


def draw_page(c, s, exam, school, opts=None, signers='both', bw=False, issued=None, page=None, pages=None,
              toc_link=False):
    F = _fonts()
    P = _Pal(bw)
    PW, PH = A4
    L, R = 30, PW - 30
    school = school or {}
    y = _header(c, F, P, school, exam, opts, L, R, PH - 24)
    y = _title_band(c, F, P, exam, L, R, y)
    y = _candidate(c, F, P, s, opts, L, R, y)
    y = _tiles(c, F, P, s, opts, L, R, y)
    y = _breakdown(c, F, P, s, opts, L, R, y)
    show_prog, show_note = _on(opts, 'progress'), _on(opts, 'note')
    bottom_h = 104 if (show_prog or show_note) else 0
    sig = signers != 'none' and _on(opts, 'signatures')
    foot = 22 + (30 if sig else 0) + (16 if _on(opts, 'bands') else 0)
    if _on(opts, 'topics'):
        avail = y - (24 + foot + bottom_h + (10 if bottom_h else 0))
        y = _topics(c, F, P, s, opts, L, R, y, avail)
    if bottom_h:
        if show_prog and show_note:
            w1 = (R - L) * 0.42
            _progress(c, F, P, s, L, y, w1, bottom_h)
            _note(c, F, P, s, L + w1 + 8, y, R - L - w1 - 8, bottom_h)
        elif show_prog:
            _progress(c, F, P, s, L, y, R - L, bottom_h)
        else:
            _note(c, F, P, s, L, y, R - L, bottom_h)
        y -= bottom_h + 12
    if _on(opts, 'bands'):
        _bands_key(c, F, P, L, y - 6, R - L)
        y -= 16
    if sig:
        _signatures(c, F, P, signers, L, R, 24 + 30)
    _footer(c, F, school, opts, issued, page, pages, L, R, toc_link=toc_link)
    _watermark(c, school, opts, bw)


def _footer(c, F, school, opts, issued, page, pages, L, R, toc_link=False):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(L, 30, R, 30)
    c.setFont(F['r'], 6.2)
    c.setFillColor(FAINT)
    bits = []
    if _on(opts, 'disclaimer'):
        bits.append('Mock examination result prepared by %s — not an official JAMB result.' % (school.get('name') or 'the school'))
    if _on(opts, 'printed_on') and issued:
        bits.append('Printed %s' % issued.strftime('%d %b %Y').lstrip('0'))
    right_w = 60 + (78 if toc_link else 0)
    c.drawString(L, 20, _clip('  ·  '.join(bits), F['r'], 6.2, R - L - right_w))
    x = R
    if page and pages:
        txt = 'Page %d of %d' % (page, pages)
        c.drawRightString(R, 20, txt)
        x = R - stringWidth(txt, F['r'], 6.2) - 10
    if toc_link:
        txt = 'Back to contents'
        w = stringWidth(txt, F['sb'], 6.2)
        c.setFillColor(PRIMARY)
        c.setFont(F['sb'], 6.2)
        c.drawRightString(x, 20, txt)
        c.linkRect('', 'contents', (x - w - 2, 16, x + 2, 28), relative=0, thickness=0)


_WM_CACHE = {}


def _watermark(c, school, opts, bw):
    """A faint, grey school logo across the middle of the page, drawn on top so
    the white cards don't hide it. Off in black & white (photocopies badly)."""
    if bw or not (opts or {}).get('watermark', True):
        return
    path = (school or {}).get('logo_path')
    if not path or not os.path.exists(path):
        return
    try:
        key = (path, os.path.getmtime(path))
        ir = _WM_CACHE.get(key)
        if ir is None:
            from reportlab.lib.utils import ImageReader
            from utils.mock_waec_pdf import _faint_logo_image
            ir = ImageReader(_faint_logo_image(path, strength=0.075))
            _WM_CACHE.clear()
            _WM_CACHE[key] = ir
        iw, ih = ir.getSize()
        PW, PH = A4
        size = 330
        sc = min(size / iw, size / ih)
        w, h = iw * sc, ih * sc
        c.drawImage(ir, (PW - w) / 2, (PH - h) / 2 - 20, w, h, mask='auto')
    except Exception:
        pass


# ---------------------------------------------------------------------------
# contents page (whole-exam PDF)
# ---------------------------------------------------------------------------

TOC_FIRST, TOC_NEXT, TOC_ROW = 27, 37, 19


def toc_pages(n):
    if n <= TOC_FIRST:
        return 1
    return 1 + -(-(n - TOC_FIRST) // TOC_NEXT)


def _toc_tiles(c, F, P, slips, L, R, y):
    tot = [s['total'] for s in slips]
    n = len(tot)
    tiles = [('STUDENTS', str(n), 'in this PDF'),
             ('CLASS AVERAGE', '%d' % round(slips[0]['avg']) if slips else '—', 'out of 400'),
             ('HIGHEST SCORE', str(max(tot)) if tot else '—', 'out of 400'),
             ('SCORED 200+', str(sum(1 for t in tot if t >= 200)), '%d%% of these students' % round(100 * sum(1 for t in tot if t >= 200) / max(1, n)))]
    gap, h = 7, 42
    w = (R - L - gap * 3) / 4
    for i, (lab, val, sub) in enumerate(tiles):
        x = L + i * (w + gap)
        c.setFillColor(colors.white)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.roundRect(x, y - h, w, h, 8, stroke=1, fill=1)
        _spaced(c, x + 9, y - 12, lab, F['sb'], 5.8, MUTED, 0.9)
        c.setFillColor(INK)
        c.setFont(F['xb'], 14)
        c.drawString(x + 9, y - 27.5, val)
        c.setFont(F['r'], 6.4)
        c.setFillColor(MUTED)
        c.drawString(x + 9, y - 36.5, sub)
    return y - h - 12


def _draw_toc(c, slips, exam, school, opts, bw, issued, total_pages, first_page):
    F = _fonts()
    P = _Pal(bw)
    PW, PH = A4
    L, R = 30, PW - 30
    school = school or {}
    n = len(slips)
    npages = toc_pages(n)
    cols = [('#', 22, 'c'), ('STUDENT', 0, 'l'), ('STUDENT ID', 78, 'l'), ('CLASS', 64, 'l'),
            ('SCORE', 50, 'c'), ('BAND', 84, 'c'), ('POSITION', 52, 'c'), ('PAGE', 38, 'c')]
    if not _on(opts, 'band_pill'):
        cols = [c_ for c_ in cols if c_[0] != 'BAND']
    fixed = sum(w for _, w, _ in cols)
    cols = [(t, w or (R - L - fixed), k) for t, w, k in cols]
    idx = 0
    for pg in range(npages):
        if pg == 0:
            c.bookmarkPage('contents')
            c.addOutlineEntry('Contents', 'contents', level=0)
            y = _header(c, F, P, school, exam, opts, L, R, PH - 24)
            y = _title_band(c, F, P, exam, L, R, y, 'MOCK UTME  ·  CONTENTS')
            y = _toc_tiles(c, F, P, slips, L, R, y)
            c.setFont(F['r'], 7)
            c.setFillColor(MUTED)
            c.drawString(L, y - 4, 'Tap or click a name to go to that student’s result. Each result page links back here.')
            y -= 14
            rows = TOC_FIRST
        else:
            y = _title_band(c, F, P, exam, L, R, PH - 30, 'MOCK UTME  ·  CONTENTS (CONTINUED)')
            rows = TOC_NEXT
        # header row
        hh = 17
        c.setFillColor(P.primary_soft)
        c.roundRect(L, y - hh, R - L, hh, 5, stroke=0, fill=1)
        x = L
        for t, w, k in cols:
            if k == 'l':
                _spaced(c, x + 8, y - 11.3, t, F['sb'], 6, P.primary_dk, 0.8)
            else:
                _spaced(c, x + w / 2, y - 11.3, t, F['sb'], 6, P.primary_dk, 0.8, 'center')
            x += w
        y -= hh
        for _r in range(rows):
            if idx >= n:
                break
            s = slips[idx]
            st = s['student']
            top = y
            if idx % 2 == 1:
                c.setFillColor(colors.HexColor('#FAFBFC') if not bw else colors.white)
                c.rect(L, y - TOC_ROW, R - L, TOC_ROW, stroke=0, fill=1)
            c.setStrokeColor(colors.HexColor('#EEF0F3'))
            c.setLineWidth(0.5)
            c.line(L, y - TOC_ROW, R, y - TOC_ROW)
            mid = y - TOC_ROW / 2 - 2.6
            page_no = first_page + idx
            x = L
            for t, w, k in cols:
                if t == '#':
                    c.setFont(F['r'], 7)
                    c.setFillColor(FAINT)
                    c.drawCentredString(x + w / 2, mid, str(idx + 1))
                elif t == 'STUDENT':
                    name = ' '.join(p for p in ((st.surname or '').upper(), st.first_name or '', st.middle_name or '') if p)
                    c.setFont(F['sb'], 8)
                    c.setFillColor(P.primary if not bw else INK)
                    c.drawString(x + 8, mid, _clip(name, F['sb'], 8, w - 14))
                elif t == 'STUDENT ID':
                    c.setFont(F['r'], 7.4)
                    c.setFillColor(BODY)
                    c.drawString(x + 8, mid, _clip(st.student_id or '', F['r'], 7.4, w - 12))
                elif t == 'CLASS':
                    c.setFont(F['r'], 7.4)
                    c.setFillColor(BODY)
                    c.drawString(x + 8, mid, _clip(s.get('klass') or '—', F['r'], 7.4, w - 12))
                elif t == 'SCORE':
                    c.setFont(F['xb'], 8.6)
                    c.setFillColor(INK)
                    c.drawCentredString(x + w / 2, mid - 0.3, str(s['total']))
                elif t == 'BAND':
                    soft, strong = P.level(s['band'])
                    bw_ = stringWidth(s['band'], F['sb'], 6.2) + 12
                    c.setFillColor(soft)
                    c.roundRect(x + (w - bw_) / 2, mid - 3, bw_, 11, 5.5, stroke=0, fill=1)
                    c.setFillColor(strong)
                    c.setFont(F['sb'], 6.2)
                    c.drawCentredString(x + w / 2, mid - 0.2, s['band'])
                elif t == 'POSITION':
                    c.setFont(F['m'], 7.6)
                    c.setFillColor(BODY)
                    c.drawCentredString(x + w / 2, mid, _ordinal(s['rank']) if s['rank'] else '—')
                elif t == 'PAGE':
                    c.setFont(F['b'], 8)
                    c.setFillColor(P.primary if not bw else INK)
                    c.drawCentredString(x + w / 2, mid, str(page_no))
                x += w
            c.linkRect('', 's%d' % st.id, (L, top - TOC_ROW, R, top), relative=0, thickness=0)
            y -= TOC_ROW
            idx += 1
        _footer(c, F, school, opts, issued, pg + 1, total_pages, L, R)
        _watermark(c, school, opts, bw)
        c.showPage()


def render(slips, exam, school, opts=None, signers='both', bw=False):
    from reportlab.pdfgen import canvas
    from models import local_now
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    title = 'Mock JAMB results — %s' % exam.display_name
    if len(slips) == 1:
        title = 'Mock JAMB result — %s' % slips[0]['student'].full_name
    c.setTitle(title)
    c.setAuthor((school or {}).get('name') or '')
    issued = local_now()
    if not slips:
        F = _fonts()
        c.setFont(F['sb'], 12)
        c.drawCentredString(A4[0] / 2, A4[1] / 2, 'No results yet for this exam.')
        c.showPage()
    toc = len(slips) > 1 and (opts or {}).get('toc', True)
    front = toc_pages(len(slips)) if toc else 0
    total = front + len(slips)
    if toc:
        _draw_toc(c, slips, exam, school, opts, bw, issued, total, front + 1)
    for i, s in enumerate(slips, 1):
        c.bookmarkPage('s%d' % s['student'].id)
        c.addOutlineEntry(s['student'].full_name, 's%d' % s['student'].id, level=0)
        draw_page(c, s, exam, school, opts, signers, bw, issued, front + i, total, toc_link=toc)
        c.showPage()
    c.save()
    buf.seek(0)
    return buf
