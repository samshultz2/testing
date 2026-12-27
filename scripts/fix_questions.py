#!/usr/bin/env python3
"""Correct typing mistakes in the past-question bank.

Two kinds of correction:

* Rules, for Biology, Chemistry and Physics, for mistakes that repeat across
  many questions: chlorine typed as "CI" (capital i) in formulas such as NaCI
  or HCI, aluminium typed as "AI", Roman numerals typed with a small L ("lV", "lll"), a space before a
  subscript ("C ₆H ₁₂"), and ratios a spreadsheet turned into times
  ("4:01" for 4:1).
* A list of single corrections in data/question_fixes.json: a misspelt word
  or a broken formula in one question, or a wrong answer key (field
  "correct_option": the letter it is now and the right letter), a new
  "Why the answer is correct" (field "explanation" with "set": the whole
  text, replacing whatever explanation the question had), a theory
  question's model answer (field "answer_text" with "set"), a cleaned-up
  question or option written out in full ("set" on question_text or an
  option: tidied wording, and maths in LaTeX between \\( \\) or \\[ \\]), or
  closing the question's open reports (field "report": "fixed" or
  "dismissed", with "on": when the entry was written; only reports made
  by then are closed, so a later report on the same question stays open), or sending a question that cannot be answered without its
  missing picture to the Needs images list (field "picture": "needed"), or
  reporting a question for staff to check by hand (field "flag": the
  report's reason, e.g. "wrong_answer", with "note": what is wrong; made
  once, never again after staff fix or dismiss it), or
  taking it off that list because its table or figure is now written in the
  question ("picture": "not_needed"; a drawing this script attached earlier
  is removed). A text fix never loses a picture: any "[img: …]" the old
  question, option, explanation or model answer had is put back.
  Drawn figures for questions that need a picture are in
  data/question_figures.json (field "figure", "png": the PNG file in
  base64); one is attached only to a question that has no picture yet,
  and takes it off the Needs images list. An entry with "name" and no
  "fp" is a drawing an explanation or model answer shows ("[img: …]"):
  it is only saved, under that name.
  Each names its question by a
  fingerprint of the question's wording (a hash, so the file holds no
  questions) and the text it replaces, so a correction is made only where
  that text is still there. The same question can be in the bank more than
  once with different options (and so a different answer); an entry with
  "ofp", a fingerprint of the options it was written for, is made only on
  the copies that have those options, so it never reaches the others.
  An entry with "was", a fingerprint of the whole text of its field as it
  was written for, is made only while the field is still exactly that text,
  so it never overwrites a question or option that has changed since. An
  entry with "format_only" only tidies how the text is written (LaTeX,
  units, tables): an explanation or model answer it touches keeps its
  source (the AI's stays marked as the AI's).

Syllabus codes for questions not yet coded are in data/question_codes.json:
each entry has "fp" (the fingerprints of the question's wording it was
written for), "code" (the syllabus item, e.g. "FMAT.PURE.6.B") and "sec"
(codes for its other parts). A code is given only to a question that has
none (a code staff or the AI tagger gave is never changed), only in a
subject whose syllabus has that code, and it also sets the question's topic,
sub-topic and paper section. A subject with no syllabus yet gets its bundled
one (data/jamb_syllabi) first, when an entry needs it.

Running it twice changes nothing the second time. Without --apply it only
shows what it would change.

    python scripts/fix_questions.py                  # every school: show the changes
    python scripts/fix_questions.py --apply          # make them
    python scripts/fix_questions.py --subdomain pioneer --apply
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FIXES = os.path.join(ROOT, 'data', 'question_fixes.json')
OPTION_FIELDS = ('option_a', 'option_b', 'option_c', 'option_d', 'option_e')
FIELDS = ('question_text',) + OPTION_FIELDS + ('explanation', 'answer_text')   # answer_text: a theory model answer
ANSWER = 'correct_option'          # a wrong key: changed only while it is still the old letter
REPORT = 'report'                  # close the question's open reports: 'fixed' | 'dismissed'
FLAG = 'flag'                      # open a report for staff to check by hand: new = reason, note = what is wrong
PICTURE = 'picture'                # 'needed': send it to the Needs images list; 'not_needed': take it off
FIGURE = 'figure'                  # a drawn figure ("png": base64) for a question with no picture
FILE = 'file'                      # a drawing shown in an explanation or model answer: just saved
FIGURES = os.path.join(ROOT, 'data', 'question_figures.json')
FIGURE_DIR = os.path.join(ROOT, 'static', 'uploads', 'mock_jamb')
CODES = os.path.join(ROOT, 'data', 'question_codes.json')
SYLLABI = os.path.join(ROOT, 'data', 'jamb_syllabi')


def fingerprint(text):
    return hashlib.sha1((text or '').strip().encode('utf-8')).hexdigest()[:16]


def option_print(options):
    """Fingerprint of a question's options, {letter: text}, in order: case and
    spacing don't count. Copies of one question with different options get
    different prints. The typing rules are run first, so a copy still to be
    tidied by them ("NaCI") and one already tidied ("NaCl") print the same."""
    tidy = ratio_fix({k: rule_fix(options.get(k) or '', chemistry=True) for k in 'ABCDE'})
    return fingerprint('\n'.join(' '.join((tidy.get(k) or '').split()).lower() for k in 'ABCDE'))


def row_option_print(row):
    return option_print({f[-1].upper(): row.get(f) for f in OPTION_FIELDS})


def for_copy(fixes, row):
    """The entries meant for this copy: those without "ofp", and those whose
    "ofp" is this copy's options."""
    ofp = None
    out = []
    for fx in fixes:
        if fx.get('ofp'):
            ofp = ofp or row_option_print(row)
            if fx['ofp'] != ofp:
                continue
        out.append(fx)
    return out


def load():
    """The single corrections and the drawn figures, as one list."""
    with open(FIXES, encoding='utf-8') as f:
        fixes = json.load(f)
    if os.path.exists(FIGURES):
        with open(FIGURES, encoding='utf-8') as f:
            fixes += [dict(fx, field=FIGURE if fx.get('fp') else FILE) for fx in json.load(f)]
    return fixes


def figure_bytes(fx):
    """The PNG of a figure entry, or None when it is not a sound PNG."""
    import base64
    import io
    try:
        data = base64.b64decode(fx.get('png') or '', validate=True)
    except ValueError:
        return None
    if not data.startswith(b'\x89PNG') or len(data) > 2_000_000:
        return None
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
    except Exception:  # noqa: BLE001
        return None
    return data


def figure_name(data):
    return 'fig-%s.png' % hashlib.sha1(data).hexdigest()[:16]


def save_figure(data, folder=None):
    """Keep the figure under static/uploads/mock_jamb, named by its content (so
    running again, or for another school, writes nothing new). Returns its URL."""
    folder = folder or FIGURE_DIR
    name = figure_name(data)
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        os.makedirs(folder, exist_ok=True)
        with open(path + '.tmp', 'wb') as f:
            f.write(data)
        os.replace(path + '.tmp', path)
    return '/static/uploads/mock_jamb/' + name


# --- single corrections -----------------------------------------------------

def swap_word(text, old, new):
    """Replace old by new where it stands as a whole word or phrase, ignoring
    case; a capitalised old keeps a capital first letter."""
    pat = re.compile(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(old), re.I)

    def rep(m):
        w = m.group(0)
        if w[:1].isupper() and not new[:1].isupper():
            return new[:1].upper() + new[1:]
        return new
    return pat.sub(rep, text or '')


def apply_one(text, fx):
    if fx.get('exact'):
        text = text or ''
        # Run twice, change once: when the new text holds the old one
        # ("redeemable" -> "irredeemable"), a second replace would grow it.
        if fx['old'] in fx['new'] and fx['new'] in text:
            return text
        return text.replace(fx['old'], fx['new'])
    return swap_word(text, fx['old'], fx['new'])


# --- rules ------------------------------------------------------------------

# English words in capitals that hold "CI" or "AI"; the element rules skip them.
_WORDS = {
    'air', 'aid', 'aim', 'aids', 'aims', 'acid', 'acidic', 'cite', 'city', 'civil', 'specific', 'circle',
    'circuit', 'decide', 'decimal', 'principle', 'precise', 'science', 'efficient', 'sufficient',
    'deficient', 'special', 'social', 'facial', 'official', 'cinema', 'artificial', 'electricity',
    'conscious', 'cilia', 'ciliary', 'ciliate', 'mail', 'main', 'pain', 'rain', 'gain', 'chain', 'drain',
    'grain', 'train', 'brain', 'again', 'said', 'paid', 'laid', 'fair', 'hair', 'pair', 'chair', 'stair',
    'repair', 'contain', 'maintain', 'obtain', 'remain', 'calcium', 'specimen', 'species', 'precipitate',
}


def _symbol_ok(text, start, end):
    """text[start:end] is an element symbol, not part of an English word."""
    a, b = start, end
    while a > 0 and text[a - 1].isalpha():
        a -= 1
    while b < len(text) and text[b].isalpha():
        b += 1
    run = text[a:b]
    if run.lower() in _WORDS:
        return False
    # A long run of capitals with no lower-case letter is a word in capitals.
    return not (len(run) >= 5 and run.isupper())


_ROMAN = {'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'XI', 'XII'}


def rule_fix(text, chemistry=False):
    """The repeating mistakes, fixed by rule. Returns the corrected text."""
    if not text:
        return text
    out = text

    # Chlorine: "CI" as an element symbol (NaCI, HCI, CI₂, CCI₄, NaCIO₃) -> Cl.
    out = re.sub(r'CI(?![a-z])', lambda m: 'Cl' if _symbol_ok(m.string, m.start(), m.end()) else m.group(0), out)
    if chemistry:
        # Aluminium: "AI" as an element symbol (AI₂O₃, 2AI, AICl₃) -> Al.
        out = re.sub(r'(?<![A-Za-z])AI(?![a-z])',
                     lambda m: 'Al' if _symbol_ok(m.string, m.start(), m.end()) else m.group(0), out)
        out = re.sub(r'(?<![A-Za-z])Agl(?![A-Za-z])', 'AgI', out)

    # Roman numerals typed with a small L: "lV", "ll", "lll", "Vl" -> IV, II, III, VI.
    def roman(m):
        fixed = m.group(0).replace('l', 'I')
        return fixed if fixed in _ROMAN else m.group(0)
    out = re.sub(r"(?<![A-Za-z'’])(?=[IVX]*l)[IVXl]{2,4}(?![A-Za-z'’])", roman, out)
    # ... and a lone "l" for I, but only in an option that is just a list of
    # numerals ("l and III only", "l, II and IV"), where it cannot be a length.
    if re.fullmatch(r'[\sIVXl,&]*(?:(?:and|only|&|,)[\sIVXl,&]*)*', out) and re.search(r'(?<![A-Za-z])[IVX]{1,4}(?![A-Za-z])', out):
        out = re.sub(r'(?<![A-Za-z])l(?![A-Za-z])', 'I', out)

    # A space before a subscript: "C ₆H ₁₂", "Z ₂O ₃" -> C₆H₁₂, Z₂O₃.
    out = re.sub(r'(?<=[A-Za-z)\]]) +(?=[₀-₉])', '', out)
    return out


def ratio_fix(options):
    """Options a spreadsheet turned into times ("4:01", "1:04") -> 4:1, 1:4,
    only when every option has that shape."""
    vals = [v for v in options.values() if v]
    if len(vals) < 2 or not all(re.fullmatch(r'\s*\d{1,2}:0\d\s*', v) for v in vals):
        return options
    return {k: (re.sub(r':0(\d)', r':\1', v.strip()) if v else v) for k, v in options.items()}


# --- running ----------------------------------------------------------------

def fix_row(row, fixes_for=(), chemistry=False, rules=True):
    """Correct one question given as {field: text}. Returns {field: new text}
    for just the fields that change. The rules run only for the sciences."""
    new = dict(row)
    for fx in fixes_for:
        f = fx['field']
        if f == ANSWER:
            if (new.get(f) or '').strip().upper() == fx['old'].upper():
                new[f] = fx['new'].upper()
            continue
        if f in (REPORT, PICTURE, FIGURE, FLAG):
            continue
        if fx.get('was') and fingerprint(new.get(f)) != fx['was']:
            continue                      # the field has changed since the entry was written
        if fx.get('set'):
            new[f] = fx['new']            # a whole new text (the question is matched by its old wording)
            continue
        if new.get(f):
            new[f] = apply_one(new[f], fx)
    if rules:
        for f in FIELDS:
            if new.get(f):
                new[f] = rule_fix(new[f], chemistry=chemistry)
        new.update(ratio_fix({f: new.get(f) for f in OPTION_FIELDS}))
    # A tidied text never loses a picture: any [img: …] the old text had is put
    # back (in the same part of a model answer), unless a fix says to drop it.
    if not any(fx.get('drop_pictures') for fx in fixes_for):
        from utils.mathtext import keep_pictures
        for f in FIELDS:
            if new.get(f) != row.get(f) and '[img:' in (row.get(f) or ''):
                new[f] = keep_pictures(row.get(f), new.get(f))
    return {f: v for f, v in new.items() if v != row.get(f) and f != 'explanation_source'}


def report_cutoff(fx):
    """When a "report" entry was written (its "on", e.g. "2026-12-25T21:20"),
    or None for an entry without one."""
    from datetime import datetime
    try:
        return datetime.fromisoformat(fx['on']) if fx.get('on') else None
    except ValueError:
        return None


def _no_picture(q, folder=None):
    """True when the question has no picture, or its picture's file is gone."""
    url = (q.image_url or '').strip()
    if not url:
        return True
    if url.startswith('/static/uploads/mock_jamb/fig-'):          # one of ours
        return not os.path.exists(os.path.join(folder or FIGURE_DIR, url.rsplit('/', 1)[1]))
    from utils.mock_figures import local_missing
    return local_missing(url)


def apply_fixes(fixes, write=False, log=print, subject_ids=None, figure_dir=None):
    """Correct the current school's bank (or just these subjects), and close
    the open reports the list settles. Returns the number of questions changed."""
    from models import db, Subject, MockJAMBQuestion as Q, QuestionReport
    by_print, files = {}, 0
    for fx in fixes:
        if fx['field'] == FILE:            # a drawing for an explanation: saved, named by its content
            data = figure_bytes(fx)
            if data and fx.get('name') == figure_name(data):
                files += 1
                if write:
                    save_figure(data, figure_dir)
            continue
        by_print.setdefault(fx['fp'], []).append(fx)
    if files:
        log('  %d drawing%s for explanations %s' % (files, '' if files == 1 else 's', 'saved' if write else 'to save'))
    names = {s.id: (s.name or '').lower() for s in Subject.query.all()}
    science = {i for i, n in names.items() if any(k in n for k in ('biol', 'chem', 'phys'))}
    chem = {i for i in science if 'chem' in names[i]}
    # open reports, with the time each question was first reported
    reported = {}
    for r in QuestionReport.query.filter_by(status='open').all():
        if r.question_id not in reported or (r.created_at and r.created_at < reported[r.question_id]):
            reported[r.question_id] = r.created_at
    changed, rekey, settle = 0, [], []
    query = Q.query if subject_ids is None else Q.query.filter(Q.subject_id.in_(subject_ids))
    for q in query.order_by(Q.id).all():
        row = {f: getattr(q, f) for f in FIELDS + (ANSWER,)}
        every = by_print.get(fingerprint(q.question_text), ())
        mine = for_copy(every, row)
        row['explanation_source'] = q.explanation_source
        diff = fix_row(row, mine, chemistry=q.subject_id in chem, rules=q.subject_id in science)
        for _ in range(3):
            # an early fix that rewrote an option makes the copy match a later
            # fix written for the new options: make those in the same run
            more = [fx for fx in for_copy(every, dict(row, **diff)) if fx not in mine]
            if not more:
                break
            mine = mine + more
            diff = fix_row(row, mine, chemistry=q.subject_id in chem, rules=q.subject_id in science)
        rep = next((fx for fx in mine if fx['field'] == REPORT), None) if q.id in reported else None
        cut = report_cutoff(rep) if rep else None
        # a report made after the entry was written is a new problem: leave it open
        close = rep['new'] if rep and (cut is None or reported[q.id] is None or reported[q.id] <= cut) else None
        ours = (q.image_url or '').startswith('/static/uploads/mock_jamb/fig-')
        unneeded = any(fx['field'] == PICTURE and fx['new'] == 'not_needed' for fx in mine)
        drop = unneeded and (ours or ((q.needs_image or q.image_required) and not (q.image_url or '').strip())
                             or (not q.image_not_needed and not (q.image_url or '').strip()))
        fig = next((fx for fx in mine if fx['field'] == FIGURE), None) if not unneeded else None
        fig = figure_bytes(fig) if fig and _no_picture(q, figure_dir) else None
        picture = (not fig and not unneeded and any(fx['field'] == PICTURE and fx['new'] == 'needed' for fx in mine)
                   and not (q.image_url or '').strip()
                   and not (q.needs_image and q.image_required and not q.image_not_needed))
        # a report for staff, made once: not again once they fixed or dismissed it
        flags = [fx for fx in mine if fx['field'] == FLAG
                 and not QuestionReport.query.filter_by(question_id=q.id, note=fx['note'][:500]).first()]
        if not diff and not close and not picture and not fig and not drop and not flags:
            continue
        changed += 1
        for fx in flags:
            log('  #%d reported for staff to check: %s' % (q.id, _short(fx['note'])))
            if write:
                db.session.add(QuestionReport(question_id=q.id, reason=fx['new'], note=fx['note'][:500]))
        if drop:
            log('  #%d no picture needed: taken off the Needs images list' % q.id)
            if write:
                if ours:
                    q.image_url = None          # the drawing this script attached (a table now written out)
                q.needs_image = q.image_required = False     # as "not needed" on the Needs images page
                q.image_not_needed = True
        if fig:
            log('  #%d drawn figure attached' % q.id)
            if write:
                q.image_url = save_figure(fig, figure_dir)
                q.needs_image = q.image_required = q.image_not_needed = False   # as an upload on Needs images
        if picture:
            log('  #%d sent to the Needs images list' % q.id)
            if write:
                q.needs_image = q.image_required = True     # as the report page's "Needs picture" button
                q.image_not_needed = False
        for f, v in diff.items():
            if f == 'answer_text':
                log('  #%d model answer: %s' % (q.id, _short(v)))
            elif f != 'explanation':
                log('  #%d %s: %s  ->  %s' % (q.id, f.replace('_', ' '), _short(row[f]), _short(v)))
            else:
                log('  #%d why the answer is correct: %s' % (q.id, _short(v)))
            if write:
                setattr(q, f, v)
        if close:
            log('  #%d reports: marked %s' % (q.id, close))
        if not write:
            continue
        # a fix that only tidies the writing leaves the text's source as it was
        tidy_only = {f for f in ('explanation', 'answer_text')
                     if any(fx['field'] == f and fx.get('format_only') for fx in mine)
                     and not any(fx['field'] == f and not fx.get('format_only') for fx in mine)}
        if 'explanation' in diff and 'explanation' not in tidy_only:
            q.explanation_source = 'staff'
        if 'answer_text' in diff and 'answer_text' not in tidy_only:
            q.answer_source = None          # a checked model answer, no longer the AI's
        if ANSWER in diff:
            q.ai_answer_check = q.ai_answer = q.ai_checked_at = None    # a new key: check it afresh
            rekey.append(q)
        if close:
            if q.ai_answer_check == 'differ':
                if close == 'dismissed':
                    q.ai_answer_check = 'kept'      # the key stays: don't report it again
                else:
                    q.ai_answer_check = q.ai_answer = q.ai_checked_at = None
            settle.append((q.id, close, cut))
    if write and changed:
        db.session.commit()
        from utils import study_work
        for qid, status, cut in settle:
            study_work.resolve_reports(qid, status, before=cut)
        db.session.commit()
        if rekey:
            # saved answers to a question whose key changed are marked again
            from utils import mock_running
            for q in rekey:
                try:
                    mock_running.remark(q)
                except Exception as e:  # noqa: BLE001
                    db.session.rollback()
                    log('  #%d could not re-mark saved answers: %s' % (q.id, e))
    return changed


def load_codes(path=None):
    """The syllabus codes for questions not yet coded: {fingerprint: entry}."""
    path = path or CODES
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        entries = json.load(f)
    out = {}
    for e in entries:
        for fp in e.get('fp') or ():
            out[fp] = e
    return out


def _bundled_for(prefix, folder=None):
    """{subject, text} of the bundled syllabus whose codes start with prefix."""
    folder = folder or SYLLABI
    for fn in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        if not fn.endswith('.json'):
            continue
        try:
            with open(os.path.join(folder, fn), encoding='utf-8') as f:
                text = f.read()
            data = json.loads(text)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and (data.get('prefix') or '').strip().upper() == prefix:
            return {'subject': data.get('subject') or '', 'text': text}
    return None


def apply_codes(codes, write=False, log=print, subject_ids=None, syllabi_dir=None):
    """Give each uncoded question its syllabus code from the list. A subject
    with no syllabus gets its bundled one first. Returns the number coded."""
    if not codes:
        return 0
    from models import db, Subject, MockJAMBSyllabus, MockJAMBSyllabusNode, MockJAMBQuestion as Q
    from utils.jamb_blueprint import norm_subject, sections_for
    from utils.mock_bank_coded_retag import place_section
    prefixes = {e['code'].split('.')[0] for e in codes.values()}
    subjects = Subject.query.all() if subject_ids is None else Subject.query.filter(Subject.id.in_(subject_ids)).all()
    # the questions that need a code, by subject
    wanted = {}
    query = Q.query.filter((Q.syllabus_item_code.is_(None)) | (Q.syllabus_item_code == ''))
    if subject_ids is not None:
        query = query.filter(Q.subject_id.in_(subject_ids))
    for q in query.order_by(Q.id).all():
        e = codes.get(fingerprint(q.question_text))
        if e:
            wanted.setdefault(q.subject_id, []).append((q, e))
    coded = 0
    for subject in subjects:
        rows = wanted.get(subject.id)
        if not rows:
            continue
        syll = MockJAMBSyllabus.query.filter_by(subject_id=subject.id).first()
        if syll is None:
            # the bundled syllabus for this subject, when one has these codes
            b = next((b for b in (_bundled_for(p, syllabi_dir) for p in sorted(prefixes)) if b
                      and norm_subject(b['subject']) == norm_subject(subject.name)), None)
            if not b:
                continue
            log('  %s: coded syllabus %s' % (subject.name, 'imported' if write else 'to import'))
            if not write:
                coded += len(rows)
                for q, e in rows:
                    log('  #%d syllabus code %s' % (q.id, e['code']))
                continue
            from utils.jamb_syllabus_import import import_syllabus
            import_syllabus(subject, b['text'], fmt='json')
            syll = MockJAMBSyllabus.query.filter_by(subject_id=subject.id).first()
            if syll is None:
                continue
        nodes = MockJAMBSyllabusNode.query.filter_by(syllabus_id=syll.id).all()
        by_code = {n.code: n for n in nodes}
        by_id = {n.id: n for n in nodes}
        valid_sections = {s['section'] for s in sections_for(subject.name)}
        for q, e in rows:
            node = by_code.get(e['code'])
            if node is None:            # not this subject's syllabus: leave it
                continue
            coded += 1
            log('  #%d syllabus code %s' % (q.id, e['code']))
            if not write:
                continue
            q.syllabus_item_code = e['code']
            sec = [c for c in e.get('sec') or () if c in by_code and c != e['code']][:5]
            q.syllabus_secondary_codes = ','.join(sec) or None
            parent = by_id.get(node.parent_id)
            q.subtopic = (node.name or '')[:120] or None
            q.topic = ((parent.name if parent else node.name) or '')[:100] or None
            place_section(q, subject.name, node, by_id, valid_sections)
        if write:
            db.session.commit()
    return coded


def _short(s, n=90):
    s = (s or '').replace('\n', ' ')
    return s if len(s) <= n else s[:n - 1] + '…'


def main(argv=None):
    ap = argparse.ArgumentParser(description='Correct typing mistakes in the past-question bank.')
    ap.add_argument('--subdomain', help='Only this school.')
    ap.add_argument('--apply', action='store_true', help='Make the changes (default: only show them).')
    ap.add_argument('--quiet', action='store_true', help='Print totals only.')
    args = ap.parse_args(argv)
    fixes = load()
    codes = load_codes()
    from utils import tenancy, tenant_admin
    tenancy.init_control_plane()
    if args.subdomain:
        t = tenancy.get_tenant(args.subdomain)
        targets = [t] if t and t.status == 'active' and t.database_url else []
    else:
        targets = tenant_admin.active_tenants()
    if not targets:
        print('No active school found.')
        return 1
    for t in targets:
        app = tenant_admin.tenant_app(t.database_url)
        with app.app_context():
            log = (lambda *_: None) if args.quiet else print
            n = apply_fixes(fixes, write=args.apply, log=log)
            c = apply_codes(codes, write=args.apply, log=log)
            if args.apply:
                try:
                    from utils import question_variants as qv
                    qv.upgrade_saved(log=log)
                except Exception as e:           # never stops the question fixes
                    print('  new numbers: not brought up to date (%s)' % type(e).__name__)
        print('%s %s: %d question%s %s' % ('✓' if args.apply else '·', t.subdomain, n, '' if n == 1 else 's',
                                          'corrected' if args.apply else 'to correct')
              + (', %d given a syllabus code' % c if c else ''))
    if not args.apply:
        print('\nNothing was changed yet. Run again with --apply to make these corrections.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
