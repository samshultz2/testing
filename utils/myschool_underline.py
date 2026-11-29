"""Put back the underlines (and bold words) English questions lost on import.

Questions such as "Choose the option that has the same vowel sound as the one
represented by the letters underlined: b[u]ea[/u]t" were imported before the
importer kept underlines, so the word showed with nothing underlined. This
re-reads each affected question's own page on myschool.ng (we know its number)
and, when the downloaded text matches what is in the bank, saves the version
with ``[u]…[/u]`` marks (drawn as a real underline everywhere).
"""
import difflib
import re
import time

_CURSOR = 'mock_underline_restored_to_id'


def _norm(t):
    from utils.mathtext import strip_underline
    t = strip_underline(t or '').lower()
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def _same(old, new):
    a, b = _norm(old), _norm(new)
    return a == b or (a and b and difflib.SequenceMatcher(None, a, b).ratio() >= 0.9)


def candidates(after_id=0):
    """English myschool questions (with a known page) whose wording, or their
    passage / instruction, mentions an underline and that haven't got both
    their underline and bold marks yet."""
    from sqlalchemy import or_
    from models import MockJAMBQuestion as Q, MockJAMBPassage as P, Subject
    from utils.myschool import norm_subject
    eng = [s.id for s in Subject.query.all() if norm_subject(s.name) == 'english language']
    if not eng:
        return Q.query.filter(Q.id < 0)
    under = '%underline%'
    return (Q.query.outerjoin(P, Q.passage_id == P.id)
            .filter(Q.subject_id.in_(eng), Q.mock_exam_id.is_(None), Q.source == 'myschool',
                    Q.source_ref.isnot(None), Q.id > after_id,
                    # not yet re-read: no underline, or no bold (kept since)
                    or_(~Q.question_text.like('%[u]%'), ~Q.question_text.like('%[b]%')),
                    or_(Q.question_text.ilike(under), P.body.ilike(under)))
            .order_by(Q.id))


def restore(limit=None, budget_s=None, delay=0.6, restart=False, report=print, fetch=None):
    """Re-read up to ``limit`` questions (or for ``budget_s`` seconds). Returns
    counts. Resumes where the last run stopped unless ``restart``."""
    from models import db, SchoolSettings
    from utils import myschool as ms
    from utils.mock_figures import source_link
    since = 0 if restart else int(SchoolSettings.get(_CURSOR, 0) or 0)
    rows = candidates(since).all()
    total = len(rows)
    out = {'checked': 0, 'fixed': 0, 'no_underline': 0, 'changed_text': 0, 'not_found': 0, 'left': total}
    session = ms._session()
    get = fetch or (lambda url: ms.fetch(url, session))
    start = time.monotonic()
    for i, q in enumerate(rows, 1):
        if (limit and out['checked'] >= limit) or (budget_s and time.monotonic() - start > budget_s):
            break
        url, exact = source_link(q)
        html = get(url) if (url and exact) else None
        p = ms.parse_detail(html) if html else None
        out['checked'] += 1
        if not p:
            out['not_found'] += 1
        else:
            opts = list(p.get('options') or [])
            new = {'question_text': p['stem']}
            for k, col in enumerate(('option_a', 'option_b', 'option_c', 'option_d')):
                if k < len(opts) and opts[k]:
                    new[col] = opts[k]
            marked = [c for c, v in new.items()
                      if ('[u]' in (v or '') or '[b]' in (v or '')) and v != getattr(q, c)]
            if not marked:
                out['no_underline'] += 1
            elif not all(_same(getattr(q, c), new[c]) for c in marked):
                out['changed_text'] += 1      # our copy was edited: leave it for a person
                report('  #%d skipped: the text in the bank differs from myschool.ng' % q.id)
            else:
                for c in marked:
                    setattr(q, c, new[c])
                out['fixed'] += 1
        SchoolSettings.set(_CURSOR, q.id, 'int')
        db.session.commit()
        if i % 25 == 0:
            report('  %d of %d checked, %d fixed' % (i, total, out['fixed']))
        if delay and fetch is None:
            time.sleep(delay)
    out['left'] = total - out['checked']
    return out
