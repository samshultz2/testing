"""A reading plan for the JAMB novel: the chapters spread over the weeks so
the student finishes about 8 weeks before JAMB (when the school has set the
date), leaving time to revise. Each week names the chapters to read; once a
chapter is read its short quiz is offered (the novel's chapter questions).
Chapter questions then come back for revision like any other topic
("Novel · Chapter 3", see english_revision and study_review), and in the
final month every chapter comes back once more.

Worked out from the reading record (novel_reading) — nothing new is stored.
"""
from __future__ import annotations

import math
from datetime import datetime, time as dtime, timedelta

FINISH_WEEKS_BEFORE = 8        # finish reading this long before JAMB
LATE_FINISH_DAYS = 14          # too late for that: finish two weeks before
DEFAULT_PER_WEEK = 2           # no JAMB date: two chapters a week
FINAL_DAYS = 30               # the final month: every chapter comes back once
QUIZ_DONE_AT = 5               # answering this many of a chapter's questions counts as its quiz


def _today(today=None):
    from models import local_now
    return today or local_now().date()


def _week_start(day):
    return day - timedelta(days=day.weekday())


def _book():
    """(title, JambNovel row, [published chapters]) or None."""
    from models import JambNovelChapter
    from utils import study, novels
    title = study.novel_for_students()
    if not title:
        return None
    row = novels.get(title)
    if row is None:
        return None
    chapters = row.chapters.filter_by(published=True).order_by(JambNovelChapter.number).all()
    return (title, row, chapters) if chapters else None


def _finish_by(exam, week):
    if exam is None:
        return None
    target = exam - timedelta(weeks=FINISH_WEEKS_BEFORE)
    if target < week + timedelta(days=6):
        target = exam - timedelta(days=LATE_FINISH_DAYS)
    if target < week + timedelta(days=6):
        target = exam - timedelta(days=1)
    return target


def plan(student, today=None):
    """{title, total, read, left, per_week, finish_by, finished, this_week:
    [{number, title, read, questions, quiz_done}], week_left} or None (no
    novel with chapters to read)."""
    from models import db
    from utils import study, novel_reading, english_revision as er
    today = _today(today)
    try:
        book = _book()
    except Exception:
        db.session.rollback()
        return None
    if book is None:
        return None
    title, row, chapters = book
    reading = novel_reading._load(student.id, row.id)
    marks = reading.get('chapters') or {}
    read = {int(k) for k, v in marks.items() if v.get('done')}
    week = _week_start(today)
    week_ms = int(datetime.combine(week, dtime.min).timestamp() * 1000)
    before = {n for n in read if (marks.get(str(n)) or {}).get('at', 0) < week_ms}
    numbers = [c.number for c in chapters]
    remaining = [n for n in numbers if n not in before]        # as the week began
    exam = study.exam_date()
    if exam is not None and exam < today:
        exam = None
    finish_by = _finish_by(exam, week)
    if finish_by is not None:
        weeks = max(1, math.ceil(((finish_by - week).days + 1) / 7))
        per_week = math.ceil(len(remaining) / weeks) if remaining else 0
    else:
        per_week = min(DEFAULT_PER_WEEK, len(remaining))
    eng = study.english_subject()
    names = {c.number: c.title for c in chapters}
    this_week = []
    for n in remaining[:per_week]:
        ids = er._chapter_ids(eng.id, n) if eng is not None else []
        this_week.append({'number': n, 'title': names.get(n) or '', 'read': n in read,
                          'questions': len(ids), 'quiz_done': _quiz_done(student, ids)})
    final = None
    if exam is not None and (exam - today).days <= FINAL_DAYS and eng is not None:
        final = _final_sweep(student, eng.id, chapters, exam - timedelta(days=FINAL_DAYS))
    return {'final': final, 'title': title, 'total': len(numbers), 'read': len(read & set(numbers)),
            'left': len([n for n in numbers if n not in read]), 'per_week': per_week,
            'finish_by': finish_by.isoformat() if finish_by else None,
            'finished': all(n in read for n in numbers), 'this_week': this_week,
            'week_left': sum(1 for c in this_week if not c['read'])}


def _final_sweep(student, subject_id, chapters, start):
    """The final month: every chapter with questions comes back once.
    [{number, title, questions, done}] where done = practised since ``start``."""
    from models import db, StudyAnswer
    from utils import english_revision as er
    out = []
    since = datetime.combine(start, dtime.min)
    for c in chapters:
        ids = er._chapter_ids(subject_id, c.number)
        if not ids:
            continue
        n = (db.session.query(db.func.count(StudyAnswer.id))
             .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(ids),
                     StudyAnswer.created_at >= since).scalar() or 0)
        out.append({'number': c.number, 'title': c.title or '', 'questions': len(ids), 'done': n > 0})
    return out


def _quiz_done(student, ids):
    from models import db, StudyAnswer
    if not ids:
        return False
    n = (db.session.query(db.func.count(db.distinct(StudyAnswer.question_id)))
         .filter(StudyAnswer.student_id == student.id, StudyAnswer.question_id.in_(ids)).scalar() or 0)
    return n >= min(QUIZ_DONE_AT, len(ids))


def week_chapters(student, today=None):
    """Chapters to ask about now: this week's chapters already read, else the
    two read most recently."""
    p = plan(student, today)
    if not p:
        return []
    done = [c['number'] for c in p['this_week'] if c['read']]
    if done:
        return done
    from models import db
    from utils import novel_reading
    try:
        title, row, _ch = _book()
        marks = novel_reading._load(student.id, row.id).get('chapters') or {}
    except Exception:
        db.session.rollback()
        return []
    recent = sorted(((v.get('at', 0), int(k)) for k, v in marks.items() if v.get('done')), reverse=True)
    return [n for _at, n in recent[:2]]


def line(p):
    """One plain sentence for Study home and the weekly plan."""
    if not p:
        return ''
    if p['finished']:
        return 'Novel read ✓ — its chapters now come back for revision.'
    nums = [c['number'] for c in p['this_week']]
    if not nums:
        return '%d of %d chapters read.' % (p['read'], p['total'])
    rng = ('chapter %d' % nums[0]) if len(nums) == 1 else ('chapters %d–%d' % (nums[0], nums[-1])
                                                           if nums == list(range(nums[0], nums[-1] + 1))
                                                           else 'chapters ' + ', '.join(map(str, nums)))
    out = 'This week: read %s' % rng
    if p['finish_by']:
        out += ' · finish by %s' % datetime.fromisoformat(p['finish_by']).strftime('%d %b')
    return out + '.'


def teacher_view(student, today=None):
    """How far a student has got in the current novel, for the activity page:
    {title, total, finished, overall (% of the book), place: {chapter, title,
    pct, at} (where they last stopped), furthest (the highest chapter
    started), chapters: [{number, title, pct, done}], week: this week's
    plan, minutes_week, streak, today_minutes, plan_note}. None when there is
    no novel with chapters to read."""
    from datetime import datetime as _dt, timezone
    from models import db
    from utils import novel_reading
    try:
        book = _book()
    except Exception:
        db.session.rollback()
        return None
    if book is None:
        return None
    title, row, chapters = book
    d = novel_reading._load(student.id, row.id)
    marks = d.get('chapters') or {}
    rows = []
    for c in chapters:
        m = marks.get(str(c.number)) or {}
        pct = 100 if m.get('done') else int(round(100 * (m.get('pct') or 0)))
        rows.append({'number': c.number, 'title': c.title or '', 'pct': pct, 'done': bool(m.get('done'))})
    total = len(rows)
    finished = sum(1 for r in rows if r['done'])
    overall = int(round(sum(r['pct'] for r in rows) / total)) if total else 0
    names = {c.number: c.title or '' for c in chapters}

    def when(ms):
        if not ms:
            return None
        try:
            from zoneinfo import ZoneInfo
            from utils.timeutil import get_timezone
            t = _dt.fromtimestamp(ms / 1000, tz=timezone.utc).astimezone(ZoneInfo(get_timezone() or 'UTC'))
            return t.replace(tzinfo=None)
        except Exception:
            return _dt.fromtimestamp(ms / 1000)
    last = d.get('last')
    place = None
    if last and last.get('chapter') in names:
        n = last['chapter']
        m = marks.get(str(n)) or {}
        place = {'chapter': n, 'title': names[n], 'at': when(last.get('at') or m.get('at')),
                 'pct': 100 if m.get('done') else int(round(100 * (last.get('pct') or m.get('pct') or 0)))}
    # a chapter summary read after the last place in the full text
    seen, last_at = d.get('seen'), when((last or {}).get('at'))
    summary = None
    if seen and seen.get('chapter') in names and (not last or seen['at'] > (last.get('at') or 0)):
        summary = {'chapter': seen['chapter'], 'title': names[seen['chapter']], 'at': when(seen['at'])}
        last_at = summary['at']
    started = [r['number'] for r in rows if r['pct'] > 0]
    st = novel_reading.stats(d)
    try:
        p = plan(student, today)
    except Exception:
        db.session.rollback()
        p = None
    week, note = [], ''
    if p:
        week = [{'number': c['number'], 'title': c['title'], 'read': c['read']} for c in p['this_week']]
        if p['finished']:
            note = 'Finished the novel.'
        elif not week:
            note = ''
        elif p['week_left']:
            note = '%d of this week\'s %d chapter%s still to read' % (p['week_left'], len(week), '' if len(week) == 1 else 's')
        else:
            note = "This week's chapters read: on track."
        if p.get('finish_by') and not p['finished']:
            note += (' · ' if note else '') + 'plan: finish by %s' % _dt.fromisoformat(p['finish_by']).strftime('%-d %b')
    return {'title': title, 'total': total, 'finished': finished, 'overall': overall, 'place': place,
            'furthest': max(started) if started else None, 'chapters': rows, 'week': week, 'plan_note': note,
            'minutes_week': st['week_minutes'], 'today_minutes': st['today_minutes'], 'streak': st['streak'],
            'started': bool(started), 'summary': summary, 'last_at': last_at}
