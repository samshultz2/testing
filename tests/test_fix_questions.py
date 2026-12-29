"""scripts/fix_questions.py: typing mistakes in the question bank are corrected
by rule (chlorine "CI", aluminium "AI", Roman numerals with a small L, spaced
subscripts, spreadsheet ratios) and by the single-fix list, only where the
old text is still there, and a second run changes nothing."""
import uuid

import pytest

from models import db, Subject, MockJAMBQuestion

from scripts import fix_questions as fq


def test_rules():
    r = fq.rule_fix
    assert r('A mixture of NaCI and HCI') == 'A mixture of NaCl and HCl'
    assert r('CCI₄ and NaCIO₃ and CI⁻') == 'CCl₄ and NaClO₃ and Cl⁻'
    assert r('SPECIFIC HEAT, CIRCUIT, ACID') == 'SPECIFIC HEAT, CIRCUIT, ACID'   # words in capitals stay
    assert r('AI₂O₃ and AICI₃', chemistry=True) == 'Al₂O₃ and AlCl₃'
    assert r('AIR and AI', chemistry=False) == 'AIR and AI'                      # aluminium only in Chemistry
    assert r('AIR is a mixture', chemistry=True) == 'AIR is a mixture'
    assert r('AgCl > AgBr > Agl', chemistry=True) == 'AgCl > AgBr > AgI'
    assert r('copper (ll) tetraoxosulphate (lV)') == 'copper (II) tetraoxosulphate (IV)'
    assert r('l, ll and lll only') == 'I, II and III only'
    assert r('a wire of length l and area A') == 'a wire of length l and area A'  # a length stays
    assert r('H₂O_((l)) and will') == 'H₂O_((l)) and will'
    assert r("I'll go and you’ll see") == "I'll go and you’ll see"
    assert r('C ₆H ₁₂O₆ and Z ₂O ₃') == 'C₆H₁₂O₆ and Z₂O₃'
    assert fq.ratio_fix({'option_a': '4:01', 'option_b': '1:04', 'option_c': None}) == \
        {'option_a': '4:1', 'option_b': '1:4', 'option_c': None}
    assert fq.ratio_fix({'option_a': '4:01', 'option_b': 'four'})['option_a'] == '4:01'


def test_wrong_answer_key_is_corrected_once():
    fixes = [{'field': 'correct_option', 'old': 'C', 'new': 'D'}]
    assert fq.fix_row({'question_text': 'Pan-African Congress 1945?', 'correct_option': 'C'}, fixes, rules=False) == \
        {'correct_option': 'D'}
    # a teacher already changed it to something else: left alone
    assert fq.fix_row({'question_text': 'Pan-African Congress 1945?', 'correct_option': 'B'}, fixes, rules=False) == {}


def test_exact_fix_runs_twice_changes_once():
    grow = {'field': 'option_d', 'old': 'redeemable bond', 'new': 'irredeemable bond', 'exact': True}
    once = fq.apply_one('a redeemable bond', grow)
    assert once == 'a irredeemable bond' and fq.apply_one(once, grow) == once
    shrink = {'field': 'option_a', 'old': 'Governor-General', 'new': 'Governor', 'exact': True}
    once = fq.apply_one('Governor-General', shrink)
    assert once == 'Governor' and fq.apply_one(once, shrink) == 'Governor'


def test_single_fixes():
    row = {'question_text': 'Charles Dawin said', 'option_a': 'Larmarck', 'option_b': 'C.01 T'}
    fixes = [{'field': 'option_a', 'old': 'larmarck', 'new': 'lamarck'},
             {'field': 'question_text', 'old': 'dawin', 'new': 'darwin'},
             {'field': 'option_b', 'old': 'C.01 T', 'new': '0.01 T', 'exact': True}]
    assert fq.fix_row(row, fixes) == {'question_text': 'Charles Darwin said', 'option_a': 'Lamarck',
                                       'option_b': '0.01 T'}
    assert fq.fix_row({'question_text': 'fine'}, fixes) == {}
    assert fq.fix_row({'question_text': 'NaCI', 'option_a': '4:01', 'option_b': '1:02'}, rules=False) == {}   # not a science


def test_fix_reaches_only_the_copy_with_its_options():
    """Same wording, different options: the fix written for one copy (its key
    and explanation) must not be given to the other."""
    one = {'question_text': 'An essential feature of democracy is', 'option_a': 'one party', 'option_b': 'periodic elections',
           'option_c': 'a life president', 'option_d': 'military rule', 'correct_option': 'A'}
    two = dict(one, option_a='free press', option_b='a single party', correct_option='A')
    ofp = fq.row_option_print(one)
    assert ofp != fq.row_option_print(two)
    assert fq.row_option_print(dict(one, option_b='  Periodic   Elections ')) == ofp    # case and spacing don't count
    assert fq.option_print({'A': 'NaCI', 'B': 'KCI'}) == fq.option_print({'A': 'NaCl', 'B': 'KCl'})   # nor the typing rules
    assert fq.option_print({'A': '4:01', 'B': '1:02'}) == fq.option_print({'A': '4:1', 'B': '1:2'})
    fixes = [{'fp': fq.fingerprint(one['question_text']), 'ofp': ofp, 'field': 'correct_option', 'old': 'A', 'new': 'B'},
             {'fp': fq.fingerprint(one['question_text']), 'ofp': ofp, 'field': 'explanation', 'set': True,
              'new': 'Democracy needs regular elections so people can change their leaders.'}]
    assert fq.fix_row(one, fq.for_copy(fixes, one), rules=False)['correct_option'] == 'B'
    assert fq.fix_row(two, fq.for_copy(fixes, two), rules=False) == {}
    untagged = [dict(f) for f in fixes]
    for f in untagged:
        f.pop('ofp')
    assert len(fq.for_copy(untagged, two)) == 2       # an old entry without "ofp" still reaches every copy


def test_fix_file_is_valid():
    fixes = fq.load()
    assert len(fixes) > 500
    for fx in fixes:
        if fx['field'] == fq.FILE:        # a drawing an explanation shows: named by its content
            assert set(fx) == {'name', 'field', 'png'} and fx['name'] == fq.figure_name(fq.figure_bytes(fx))
            continue
        if fx['field'] == fq.FIGURE:      # a drawn figure: a sound PNG, small enough for phones
            assert set(fx) <= {'fp', 'field', 'ofp', 'png'} and len(fx['fp']) == 16
            assert fq.figure_bytes(fx) and len(fx['png']) < 200_000, fx['fp']
            continue
        if fx['field'] == fq.FLAG:        # a report for staff: a known reason and a note
            assert set(fx) <= {'fp', 'field', 'new', 'note', 'ofp'} and len(fx['fp']) == 16
            from models import QuestionReport
            assert fx['new'] in dict(QuestionReport.REASONS) and 10 < len(fx['note']) <= 500
            continue
        assert set(fx) <= {'fp', 'field', 'old', 'new', 'exact', 'set', 'on', 'ofp', 'was', 'format_only'} and len(fx['fp']) == 16
        assert 'was' not in fx or len(fx['was']) == 16
        assert 'ofp' not in fx or len(fx['ofp']) == 16
        assert fx['field'] in fq.FIELDS + (fq.ANSWER, fq.REPORT, fq.PICTURE)
        if fx['field'] == fq.PICTURE:
            assert fx['new'] in ('needed', 'not_needed')
            continue
        if fx['field'] == fq.REPORT:
            assert fx['new'] in ('fixed', 'dismissed')
            assert fq.report_cutoff(fx) is not None, fx['fp']     # dated, so later reports stay open
            continue
        if fx.get('set'):
            new = fx['new']
            assert new.strip() == new and new, fx['fp']
            assert fx['field'] not in ('explanation', 'answer_text') or len(new) > 20
            assert not fx['field'].startswith('option_') or len(new) <= 400      # the column's size
            # maths is LaTeX between \( \) or \[ \]: balanced, and never $ (read as money)
            assert new.count('\\(') == new.count('\\)') and new.count('\\[') == new.count('\\]'), fx['fp']
            assert '$' not in new, fx['fp']
            continue
        if fx['field'] == fq.ANSWER:      # old '' gives a key to a question that has none
            assert fx['old'] in ('', 'A', 'B', 'C', 'D', 'E') and fx['new'] in 'ABCDE' and fx['new']
            assert fx['old'] != fx['new']
            continue
        assert fx['old'] and fx['old'] != fx['new']


@pytest.fixture
def chem(app):
    with app.app_context():
        s = Subject(name='Chemistry ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        qs = [MockJAMBQuestion(subject_id=s.id, question_text='FQ The ratio for a machine of MA 4 %s' % uuid.uuid4().hex[:4],
                               option_a='4:01', option_b='1:04', correct_option='A', marks=1),
              MockJAMBQuestion(subject_id=s.id, question_text='FQ Which salt is NaCI? Ask Dawin',
                               option_a='AI₂O₃', option_b='KCI', correct_option='B', marks=1)]
        db.session.add_all(qs); db.session.commit()
        sid, ids = s.id, [q.id for q in qs]
    yield sid, ids
    with app.app_context():
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_(ids)).delete(synchronize_session=False)
        db.session.delete(db.session.get(Subject, sid)); db.session.commit()


def test_apply_to_bank(app, chem):
    sid, (q1, q2) = chem
    fixes = [{'fp': fq.fingerprint('FQ Which salt is NaCI? Ask Dawin'), 'field': 'question_text',
              'old': 'dawin', 'new': 'darwin'}]
    with app.app_context():
        seen = []
        assert fq.apply_fixes(fixes, write=False, log=seen.append, subject_ids=[sid]) == 2 and seen
        assert db.session.get(MockJAMBQuestion, q2).option_b == 'KCI'               # a dry run changes nothing
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 2
        a, b = db.session.get(MockJAMBQuestion, q1), db.session.get(MockJAMBQuestion, q2)
        assert (a.option_a, a.option_b) == ('4:1', '1:4')
        assert b.question_text == 'FQ Which salt is NaCl? Ask Darwin'
        assert (b.option_a, b.option_b) == ('Al₂O₃', 'KCl')
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0   # second run: nothing


def test_question_sent_to_needs_images(app, chem):
    sid, (q1, q2) = chem
    with app.app_context():
        text = db.session.get(MockJAMBQuestion, q1).question_text
    fixes = [{'fp': fq.fingerprint(text), 'field': 'picture', 'new': 'needed'}]
    with app.app_context():
        assert fq.apply_fixes(fixes, write=False, log=lambda *_: None, subject_ids=[sid]) == 2
        assert not db.session.get(MockJAMBQuestion, q1).needs_image                 # a dry run changes nothing
        fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid])
        a = db.session.get(MockJAMBQuestion, q1)
        assert a.needs_image and a.image_required and not a.image_not_needed
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0   # second run: nothing


def _png(colour=(30, 120, 90)):
    import base64
    import io
    from PIL import Image
    buf = io.BytesIO(); Image.new('RGB', (40, 30), colour).save(buf, 'PNG')
    return base64.b64encode(buf.getvalue()).decode()


def test_drawn_figure_is_attached(app, chem, tmp_path):
    sid, (q1, q2) = chem
    with app.app_context():
        a = db.session.get(MockJAMBQuestion, q1)
        a.needs_image = a.image_required = True
        b = db.session.get(MockJAMBQuestion, q2)
        b.image_url = 'https://example.org/theirs.png'          # has a picture: left alone
        texts = (a.question_text, b.question_text)
        db.session.commit()
    fixes = [{'fp': fq.fingerprint(t), 'field': fq.FIGURE, 'png': _png()} for t in texts]
    fixes.append({'fp': fq.fingerprint(texts[0]), 'field': 'picture', 'new': 'needed'})
    with app.app_context():
        seen = []
        fq.apply_fixes(fixes, write=False, log=seen.append, subject_ids=[sid], figure_dir=str(tmp_path))
        assert any('#%d drawn figure' % q1 in x for x in seen) and not any('#%d drawn' % q2 in x for x in seen)
        assert not list(tmp_path.iterdir()) and not db.session.get(MockJAMBQuestion, q1).image_url   # dry run
        fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid], figure_dir=str(tmp_path))
        a = db.session.get(MockJAMBQuestion, q1)
        assert a.image_url.startswith('/static/uploads/mock_jamb/fig-') and a.image_url.endswith('.png')
        assert not a.needs_image and not a.image_required and not a.image_not_needed
        assert (tmp_path / a.image_url.rsplit('/', 1)[1]).read_bytes()[:4] == b'\x89PNG'
        assert db.session.get(MockJAMBQuestion, q2).image_url.endswith('theirs.png')
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid],
                              figure_dir=str(tmp_path)) == 0          # second run: nothing
    assert fq.figure_bytes({'png': 'bm90IGEgcGljdHVyZQ=='}) is None    # not a PNG: never saved
    import base64
    data = base64.b64decode(_png((200, 10, 10)))
    extra = [{'field': fq.FILE, 'name': fq.figure_name(data), 'png': _png((200, 10, 10))},
             {'field': fq.FILE, 'name': 'fig-wrongname.png', 'png': _png((1, 2, 3))}]
    with app.app_context():
        fq.apply_fixes(extra, write=True, log=lambda *_: None, subject_ids=[sid], figure_dir=str(tmp_path))
    assert (tmp_path / fq.figure_name(data)).exists() and not (tmp_path / 'fig-wrongname.png').exists()


def test_picture_not_needed_takes_it_off_the_list(app, chem, tmp_path):
    sid, (q1, q2) = chem
    with app.app_context():
        a = db.session.get(MockJAMBQuestion, q1); a.needs_image = a.image_required = True
        b = db.session.get(MockJAMBQuestion, q2); b.image_url = '/static/uploads/mock_jamb/fig-0123456789abcdef.png'
        texts = (a.question_text, b.question_text); db.session.commit()
    fixes = [{'fp': fq.fingerprint(t), 'field': 'picture', 'new': 'not_needed'} for t in texts]
    fixes.append({'fp': fq.fingerprint(texts[0]), 'field': 'picture', 'new': 'needed'})       # not_needed wins
    fixes.append({'fp': fq.fingerprint(texts[0]), 'field': fq.FIGURE, 'png': _png()})
    with app.app_context():
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid], figure_dir=str(tmp_path)) == 2
        a, b = db.session.get(MockJAMBQuestion, q1), db.session.get(MockJAMBQuestion, q2)
        assert not a.needs_image and not a.image_required and a.image_not_needed and not a.image_url
        assert not b.image_url and b.image_not_needed            # our table picture is taken away
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid], figure_dir=str(tmp_path)) == 0
        b.image_url = 'https://example.org/theirs.png'; db.session.commit()
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid], figure_dir=str(tmp_path)) == 0
        assert db.session.get(MockJAMBQuestion, q2).image_url == 'https://example.org/theirs.png'   # theirs stays


def test_export_questions_waiting_for_a_picture(app):
    from scripts import export_unexplained_questions as uq
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        db.session.add_all([
            MockJAMBQuestion(subject_id=s.id, question_text='NP waiting', option_a='a', correct_option='A',
                             explanation='Staff words', explanation_source='staff', needs_image=True, marks=1),
            MockJAMBQuestion(subject_id=s.id, question_text='NP has one', option_a='a', correct_option='A',
                             needs_image=True, image_url='/static/x.png', marks=1),
            MockJAMBQuestion(subject_id=s.id, question_text='NP ruled out', option_a='a', correct_option='A',
                             needs_image=True, image_not_needed=True, marks=1),
            MockJAMBQuestion(subject_id=s.id, question_text='NP none', option_a='a', correct_option='A', marks=1)])
        db.session.commit()
        rows, total = uq.export(s.name, needs_pictures=True)
        assert total == 1 and rows[0]['q'] == 'NP waiting' and rows[0]['why'] == 'Staff words'
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete(); db.session.delete(s); db.session.commit()


def test_phone_copies_only_for_pictures_phones_can_shrink():
    from utils.phone_pics import phone_url, phone_html
    assert phone_url('/static/uploads/mock_jamb/a.png') == '/api/v1/pic/mock_jamb/a.png'
    assert phone_url('/static/uploads/mock_jamb/a.svg') == '/static/uploads/mock_jamb/a.svg'
    html = '<img src="/static/uploads/a.svg"><img src="/static/uploads/b.jpg">'
    assert phone_html(html) == '<img src="/static/uploads/a.svg"><img src="/api/v1/pic/b.jpg">'


def test_cleaned_up_question_and_options_are_written_in_full():
    fx = [{'field': 'question_text', 'set': True, 'new': r'Evaluate \(\frac{2}{3} + \frac{1}{6}\).'},
          {'field': 'option_a', 'set': True, 'new': r'\(\frac{5}{6}\)'}]
    row = {'question_text': 'Evaluate 2/3 +  1/6 .', 'option_a': '5/6 '}
    assert fq.fix_row(row, fx, rules=False) == {'question_text': fx[0]['new'], 'option_a': fx[1]['new']}


def test_new_explanation_replaces_the_old_one():
    fx = [{'field': 'explanation', 'set': True, 'new': 'Because the gas law says so, step by step.'}]
    row = {'question_text': 'Q', 'explanation': 'old AI words', 'explanation_source': 'ai'}
    assert fq.fix_row(row, fx, rules=False) == {'explanation': fx[0]['new']}
    assert fq.fix_row(dict(row, explanation=None, explanation_source=None), fx, rules=False) == \
        {'explanation': fx[0]['new']}
    assert fq.fix_row(dict(row, explanation_source='staff'), fx, rules=False) == {'explanation': fx[0]['new']}
    assert fq.fix_row(dict(row, explanation=fx[0]['new'], explanation_source='staff'), fx, rules=False) == {}


def test_reported_question_is_corrected_and_its_reports_closed(app, chem):
    from models import QuestionReport
    from scripts import export_reported_questions as ex
    sid, (q1, q2) = chem
    with app.app_context():
        text = db.session.get(MockJAMBQuestion, q2).question_text
        db.session.add_all([QuestionReport(question_id=q2, reason='wrong_answer', note='should be A'),
                            QuestionReport(question_id=q1, reason='typo')])
        db.session.commit()
        rows = [r for r in ex.export(db.session.get(Subject, sid).name) if r['id'] in (q1, q2)]
        assert {r['id'] for r in rows} == {q1, q2}
        r2 = next(r for r in rows if r['id'] == q2)
        assert r2['ans'] == 'B' and r2['reports'] == [{'reason': 'wrong_answer', 'note': 'should be A', 'by': 'ai'}]
        fp = fq.fingerprint(text)
        why = 'Common salt is sodium chloride, NaCl, so option A is the salt asked for.'
        fixes = [{'fp': fp, 'field': 'correct_option', 'old': 'B', 'new': 'A'},
                 {'fp': fp, 'field': 'explanation', 'set': True, 'new': why},
                 {'fp': fp, 'field': 'report', 'new': 'fixed'}]
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 2
        b = db.session.get(MockJAMBQuestion, q2)
        assert (b.correct_option, b.explanation, b.explanation_source) == ('A', why, 'staff')
        assert {r.status for r in QuestionReport.query.filter_by(question_id=q2)} == {'fixed'}
        assert {r.status for r in QuestionReport.query.filter_by(question_id=q1)} == {'open'}   # not in the list
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0
        QuestionReport.query.filter(QuestionReport.question_id.in_([q1, q2])).delete(synchronize_session=False)
        db.session.commit()


def test_flag_opens_one_report_for_staff(app, chem):
    """A "flag" entry reports the question once; after staff dismiss it, it stays dismissed."""
    from models import QuestionReport
    sid, (q1, q2) = chem
    with app.app_context():
        text = db.session.get(MockJAMBQuestion, q2).question_text
        fq.apply_fixes([], write=True, log=lambda *_: None, subject_ids=[sid])       # the spelling rules first
        text = db.session.get(MockJAMBQuestion, q2).question_text
        fixes = [{'fp': fq.fingerprint(text), 'field': 'flag', 'new': 'wrong_answer', 'note': 'The table does not give any of the options.'}]
        assert fq.apply_fixes(fixes, write=False, log=lambda *_: None, subject_ids=[sid]) == 1
        assert not QuestionReport.query.filter_by(question_id=q2).count()        # a dry run makes none
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 1
        r = QuestionReport.query.filter_by(question_id=q2).one()
        assert (r.reason, r.status, r.student_id) == ('wrong_answer', 'open', None)
        assert not QuestionReport.query.filter_by(question_id=q1).count()
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0    # once
        r.status = 'dismissed'; db.session.commit()
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0    # not reopened
        QuestionReport.query.filter_by(question_id=q2).delete(); db.session.commit()


def test_a_report_made_after_the_fix_stays_open(app, chem):
    """The fix file closes only the reports it was written for: a student
    who reports the same question later has found something new."""
    from datetime import datetime, timedelta
    from models import QuestionReport
    sid, (q1, _q2) = chem
    with app.app_context():
        text = db.session.get(MockJAMBQuestion, q1).question_text
        cut = datetime(2026, 1, 1, 12, 0)
        old = QuestionReport(question_id=q1, reason='typo', created_at=cut - timedelta(days=1))
        db.session.add(old); db.session.commit()
        fixes = [{'fp': fq.fingerprint(text), 'field': 'report', 'new': 'fixed', 'on': cut.isoformat()}]
        fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid])
        assert db.session.get(QuestionReport, old.id).status == 'fixed'
        new = QuestionReport(question_id=q1, reason='wrong_answer', created_at=cut + timedelta(days=30))
        db.session.add(new); db.session.commit()
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[sid]) == 0
        assert db.session.get(QuestionReport, new.id).status == 'open'
        QuestionReport.query.filter_by(question_id=q1).delete(); db.session.commit()


def test_model_answer_for_a_theory_question(app):
    with app.app_context():
        s = Subject(name='Government ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        text = 'FQ Explain two functions of a constitution %s' % uuid.uuid4().hex[:4]
        q = MockJAMBQuestion(subject_id=s.id, question_text=text, question_type='theory',
                             answer_text='AI guess', answer_source='ai', marks=1)
        db.session.add(q); db.session.commit()
        fixes = [{'fp': fq.fingerprint(text), 'field': 'answer_text', 'set': True,
                  'new': 'It limits the powers of government and protects the rights of citizens.'}]
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[s.id]) == 1
        q = db.session.get(MockJAMBQuestion, q.id)
        assert q.answer_text == fixes[0]['new'] and q.answer_source is None
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[s.id]) == 0
        db.session.delete(q); db.session.delete(s); db.session.commit()


def test_export_questions_with_no_explanation(app):
    from scripts import export_unexplained_questions as uq
    with app.app_context():
        s = Subject(name='Economics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        qs = [MockJAMBQuestion(subject_id=s.id, question_text='UQ none', option_a='a', option_b='b', correct_option='A', marks=1),
              MockJAMBQuestion(subject_id=s.id, question_text='UQ ai', option_a='a', option_b='b', correct_option='A',
                               explanation='AI words', explanation_source='ai', marks=1),
              MockJAMBQuestion(subject_id=s.id, question_text='UQ done', option_a='a', option_b='b', correct_option='A',
                               explanation='Staff words', explanation_source='staff', marks=1),
              MockJAMBQuestion(subject_id=s.id, question_text='UQ theory', question_type='theory', marks=1),
              MockJAMBQuestion(subject_id=s.id, question_text='UQ picture', option_a='a', correct_option='A',
                               needs_image=True, marks=1)]
        db.session.add_all(qs); db.session.commit()
        assert uq.counts(s.id) == {'missing': 2, 'ai': 1}
        rows, total = uq.export(s.name)
        assert total == 2 and {r['q'] for r in rows} == {'UQ none', 'UQ theory'}
        assert all('reports' not in r and 'model' in r for r in rows)
        rows, total = uq.export(s.name, include_ai=True)
        assert total == 3 and 'UQ ai' in {r['q'] for r in rows}
        rows, total = uq.export(s.name, size=1, part=2)
        assert total == 2 and [r['q'] for r in rows] == ['UQ theory']
        s2 = Subject(name='Geography ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s2); db.session.flush()
        db.session.add(MockJAMBQuestion(subject_id=s2.id, question_text='UQ geo', option_a='a', correct_option='A', marks=1))
        db.session.commit()
        rows, total = uq.export('%s, %s' % (s.name, s2.name))
        skipped, _ = uq.export('%s, %s' % (s.name, s2.name), skip=s2.name)
        assert skipped and all(r['subject'] == s.name for r in skipped)
        assert total == 3 and {r['subject'] for r in rows} == {s.name, s2.name}
        rows, total = uq.export(None)
        assert {'UQ none', 'UQ theory', 'UQ geo'} <= {r['q'] for r in rows} or total > len(rows)
        for x in (s, s2):
            MockJAMBQuestion.query.filter_by(subject_id=x.id).delete(); db.session.delete(x)
        db.session.commit()


def test_recent_reports_lists_and_reopens(app, chem, capsys):
    """scripts/recent_reports.py: where a report went, and putting it back."""
    from datetime import datetime
    from models import QuestionReport
    from scripts import recent_reports as rr
    _sid, (q1, _q2) = chem
    with app.app_context():
        r = QuestionReport(question_id=q1, reason='typo', status='dismissed',
                           created_at=datetime(2026, 1, 1), resolved_at=datetime(2026, 1, 2))
        db.session.add(r); db.session.commit()
        rr.show(5, None)
        out = capsys.readouterr().out
        assert ('report %-6d' % r.id) in out and 'dismissed' in out
        assert rr.reopen(r.id) and db.session.get(QuestionReport, r.id).status == 'open'
        assert db.session.get(QuestionReport, r.id).resolved_at is None
        QuestionReport.query.filter_by(question_id=q1).delete(); db.session.commit()


def test_repeated_question_copies_kept_apart(app):
    """Two copies, same wording, different options and answers: a fix for one
    leaves the other alone, and the repeated-questions export lists both."""
    from scripts import export_repeated_questions as rp
    text = 'RP An essential feature of democracy is %s' % uuid.uuid4().hex[:4]
    with app.app_context():
        s = Subject(name='Government ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        a = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='one party', option_b='periodic elections',
                             correct_option='A', marks=1)
        b = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='free press', option_b='a life president',
                             correct_option='A', explanation='A free press lets citizens judge their rulers.',
                             explanation_source='staff', marks=1)
        db.session.add_all([a, b]); db.session.commit()
        ofp = fq.row_option_print({'option_a': 'one party', 'option_b': 'periodic elections'})
        why = 'Democracy needs regular elections so people can change their leaders.'
        fixes = [{'fp': fq.fingerprint(text), 'ofp': ofp, 'field': 'correct_option', 'old': 'A', 'new': 'B'},
                 {'fp': fq.fingerprint(text), 'ofp': ofp, 'field': 'explanation', 'set': True, 'new': why}]
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[s.id]) == 1
        a, b = db.session.get(MockJAMBQuestion, a.id), db.session.get(MockJAMBQuestion, b.id)
        assert (a.correct_option, a.explanation) == ('B', why)
        assert (b.correct_option, b.explanation) == ('A', 'A free press lets citizens judge their rulers.')
        # a later fix written for the options an earlier fix gave lands in the same run
        later = [{'fp': fq.fingerprint(text), 'ofp': ofp, 'field': 'option_b', 'set': True, 'new': 'regular elections'},
                 {'fp': fq.fingerprint(text), 'field': 'explanation', 'set': True, 'new': why + ' Voters choose freely.',
                  'ofp': fq.row_option_print({'option_a': 'one party', 'option_b': 'regular elections'})}]
        c = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='one party', option_b='periodic elections',
                             correct_option='B', marks=1)
        db.session.add(c); db.session.commit()
        fq.apply_fixes(later, write=True, log=lambda *_: None, subject_ids=[s.id])
        c = db.session.get(MockJAMBQuestion, c.id)
        assert (c.option_b, c.explanation) == ('regular elections', why + ' Voters choose freely.')
        db.session.delete(c); db.session.commit()
        found = [g for g in rp.groups(touched_only=False) if g[0].id in (a.id, b.id)]
        assert len(found) == 1 and {q.id for q in found[0]} == {a.id, b.id}
        rows, total, parts = rp.export(size=100000, touched_only=False)
        mine = [r for r in rows if r['id'] in (a.id, b.id)]
        assert len(mine) == 2 and len({r['group'] for r in mine}) == 1 and len({r['ofp'] for r in mine}) == 2
        assert all('reports' not in r and r['fixed_for'] is False for r in mine)
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete(); db.session.delete(s); db.session.commit()


def test_restore_repeated_copies_from_backup(app):
    from scripts import restore_repeated_from_backup as rb
    sql = ('SET x;\nCOPY public.mock_jamb_questions (id, question_text, option_a, option_b, correct_option, explanation) FROM stdin;\n'
           '7\tA title\\tfor it\tSnakes as reptiles\t\\N\tA\tOld\\nwhy\n\\.\n')
    assert rb.rows_from_sql(sql) == {7: {'option_a': 'Snakes as reptiles', 'option_b': None, 'correct_option': 'A',
                                         'explanation': 'Old\nwhy', 'text': 'A title\tfor it'}}
    text = 'RB A suitable title for this passage is %s' % uuid.uuid4().hex[:4]
    with app.app_context():
        s = Subject(name='English ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        a = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='Fashion craze', option_b='Snakes',
                             correct_option='A', explanation='Fashion.', marks=1)
        b = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='Fashion craze', option_b='Bird flu',
                             correct_option='A', explanation='Fashion.', marks=1)     # damaged: a's option and answer
        db.session.add_all([a, b]); db.session.commit()
        old = {b.id: {'option_a': 'Nuclear war', 'option_b': 'Bird flu', 'correct_option': 'B', 'explanation': None,
                      'explanation_source': None, 'text': text}}
        wrong = {b.id: dict(old[b.id], text='Which gas turns limewater milky?')}
        assert rb.restore(wrong, write=True, log=lambda *_: None, touched_only=False) is None    # another school's backup
        assert sum(rb.restore(old, write=True, log=lambda *_: None, only={'0000000000000000'}).values()) == 0  # other wordings only
        assert sum(rb.restore(old, write=True, log=lambda *_: None, touched_only=False).values()) == 1
        b = db.session.get(MockJAMBQuestion, b.id)
        assert (b.option_a, b.correct_option, b.explanation, b.question_text) == ('Nuclear war', 'B', None, text)
        assert db.session.get(MockJAMBQuestion, a.id).option_a == 'Fashion craze'      # not in the backup: left alone
        assert sum(rb.restore(old, write=True, log=lambda *_: None, touched_only=False).values()) == 0      # twice changes once
        MockJAMBQuestion.query.filter_by(subject_id=s.id).delete(); db.session.delete(s); db.session.commit()


def test_bank_export_row_is_full_and_has_no_student_data():
    from types import SimpleNamespace as N
    from scripts.export_bank_questions import _row
    long_why = 'x' * 5000
    q = N(id=7, question_text='Solve \\(x^2=4\\)', options={'A': '2', 'B': '-2', 'C': None}, correct_option='a',
          explanation=long_why, explanation_source='manual', answer_text='', answer_source='', exam_body='WAEC',
          exam_year='2020', topic='Algebra', question_type='objective', section='', image_url='', needs_image=False,
          image_required=False, passage=None)
    r = _row(q, 'Mathematics')
    assert r['why'] == long_why and r['opts'] == {'A': '2', 'B': '-2'} and r['ans'] == 'A'
    assert set(r) == {'id', 'subject', 'q', 'opts', 'ans', 'why', 'why_by', 'model', 'model_by', 'exam', 'year',
                      'topic', 'type', 'section', 'picture', 'picture_url', 'needs_picture', 'passage'}
    assert r['picture_url'] == ''                 # the question's own picture path, for checking it by hand


def test_text_fix_never_drops_a_picture():
    row = {'question_text': 'A ray at 30o', 'explanation': 'See [img: /static/a.png] so 30o.',
           'answer_text': '(a) Draw [img: /static/b.png][br](b) 3 x 108'}
    fixes = [{'field': 'explanation', 'set': True, 'new': 'So \\(30^{\\circ}\\).'},
             {'field': 'answer_text', 'old': '(a) Draw [img: /static/b.png][br]', 'new': '(a) Draw[br]', 'exact': True},
             {'field': 'question_text', 'old': '30o', 'new': '\\(30^{\\circ}\\)', 'exact': True}]
    out = fq.fix_row(row, fixes, rules=False)
    assert out['question_text'] == 'A ray at \\(30^{\\circ}\\)'
    assert '[img: /static/a.png]' in out['explanation'] and '\\(30^{\\circ}\\)' in out['explanation']
    assert '[img: /static/b.png]' in out['answer_text']


def test_tidy_applies_only_to_the_text_it_was_written_for(app):
    """A "was" entry changes a field only while it is still exactly the text
    it was written for; a "format_only" one keeps an AI explanation the AI's."""
    with app.app_context():
        s = Subject(name='Physics ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.flush()
        text = 'FQ A car moves at 20 ms-1 for 5 s %s' % uuid.uuid4().hex[:4]
        why = 'Distance = speed x time = 20 ms^-1 x 5 s = 100 m.'
        a = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='100 m', option_b='4 m',
                             correct_option='A', explanation=why, explanation_source='ai', marks=1)
        b = MockJAMBQuestion(subject_id=s.id, question_text=text, option_a='100 m', option_b='25 m',
                             correct_option='A', explanation='Edited by a teacher since.', explanation_source='staff', marks=1)
        db.session.add_all([a, b]); db.session.commit()
        fp = fq.fingerprint(text)
        new_why = 'Distance = speed × time = \\(20\\ \\mathrm{m\\ s^{-1}} \\times 5\\ \\mathrm{s} = 100\\ \\mathrm{m}\\).'
        fixes = [{'fp': fp, 'field': 'explanation', 'set': True, 'format_only': True, 'was': fq.fingerprint(why), 'new': new_why},
                 {'fp': fp, 'field': 'option_b', 'set': True, 'format_only': True, 'was': fq.fingerprint('4 m'),
                  'new': '\\(4\\ \\mathrm{m}\\)'}]
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[s.id]) == 1
        a, b = db.session.get(MockJAMBQuestion, a.id), db.session.get(MockJAMBQuestion, b.id)
        assert a.explanation == new_why and a.explanation_source == 'ai' and a.option_b == '\\(4\\ \\mathrm{m}\\)'
        assert b.explanation == 'Edited by a teacher since.' and b.option_b == '25 m'    # not the text it was for
        assert fq.apply_fixes(fixes, write=True, log=lambda *_: None, subject_ids=[s.id]) == 0
        db.session.delete(a); db.session.delete(b); db.session.delete(s); db.session.commit()


def test_syllabus_codes_go_only_to_uncoded_questions(app, tmp_path):
    """A subject with no syllabus gets its bundled one; each uncoded question in
    the list gets its code, topic, sub-topic and section; a question already
    coded keeps its code; a second run changes nothing."""
    import json
    from models import MockJAMBSyllabus
    with app.app_context():
        name = 'Elective Sums ' + uuid.uuid4().hex[:6]
        s = Subject(name=name, is_active=True)
        db.session.add(s); db.session.flush()
        syll = {'subject': name, 'code': 'T-ES', 'prefix': 'TES', 'version': '1', 'total': 2,
                'blueprint': [{'section': 'pure', 'label': 'Pure', 'count': 1},
                              {'section': 'mechanics', 'label': 'Mechanics', 'count': 1}],
                'sections': [{'code': 'PURE', 'name': 'Pure', 'blueprint_section': 'pure', 'topics': [
                    {'code': 'PURE.1', 'name': 'Surds', 'items': [{'code': 'PURE.1.A', 'name': 'Rationalising'}]}]},
                             {'code': 'MECH', 'name': 'Mechanics', 'blueprint_section': 'mechanics', 'topics': [
                    {'code': 'MECH.1', 'name': 'Statics', 'items': [{'code': 'MECH.1.A', 'name': 'Moments'}]}]}]}
        (tmp_path / 'elective.json').write_text(json.dumps(syll))
        t1, t2, t3 = ('Rationalise 1/(2 - root 3) %s' % uuid.uuid4().hex[:4],
                      'A beam rests on two supports %s' % uuid.uuid4().hex[:4],
                      'Already coded %s' % uuid.uuid4().hex[:4])
        qs = [MockJAMBQuestion(subject_id=s.id, question_text=t, option_a='1', option_b='2',
                               correct_option='A', marks=1) for t in (t1, t2, t3)]
        qs[2].syllabus_item_code = 'TES.PURE.1.A'
        db.session.add_all(qs); db.session.commit()
        entries = [{'fp': [fq.fingerprint(t1)], 'code': 'TES.PURE.1.A', 'sec': ['TES.MECH.1.A', 'TES.NOPE.9.Z']},
                   {'fp': ['0' * 16, fq.fingerprint(t2)], 'code': 'TES.MECH.1.A'},
                   {'fp': [fq.fingerprint(t3)], 'code': 'TES.MECH.1.A'}]
        (tmp_path / 'codes.json').write_text(json.dumps(entries))
        codes = fq.load_codes(str(tmp_path / 'codes.json'))
        quiet = lambda *_: None
        # a dry run shows them and changes nothing
        assert fq.apply_codes(codes, log=quiet, subject_ids=[s.id], syllabi_dir=str(tmp_path)) == 2
        assert MockJAMBSyllabus.query.filter_by(subject_id=s.id).first() is None
        assert fq.apply_codes(codes, write=True, log=quiet, subject_ids=[s.id], syllabi_dir=str(tmp_path)) == 2
        assert MockJAMBSyllabus.query.filter_by(subject_id=s.id).first() is not None
        a, b, c = (db.session.get(MockJAMBQuestion, q.id) for q in qs)
        assert (a.syllabus_item_code, a.syllabus_secondary_codes, a.topic, a.subtopic, a.section) == \
            ('TES.PURE.1.A', 'TES.MECH.1.A', 'Surds', 'Rationalising', 'pure')
        assert (b.syllabus_item_code, b.topic, b.section) == ('TES.MECH.1.A', 'Statics', 'mechanics')
        assert c.syllabus_item_code == 'TES.PURE.1.A'          # already coded: kept
        assert fq.apply_codes(codes, write=True, log=quiet, subject_ids=[s.id], syllabi_dir=str(tmp_path)) == 0


def test_bundled_question_codes_are_in_their_syllabus():
    """Every code in data/question_codes.json is an item of a bundled syllabus,
    and no fingerprint is given two different codes."""
    import json
    import os
    items = set()
    for fn in os.listdir(fq.SYLLABI):
        if fn.endswith('.json'):
            d = json.load(open(os.path.join(fq.SYLLABI, fn), encoding='utf-8'))
            for sec in d.get('sections') or ():
                for t in sec.get('topics') or ():
                    for it in t.get('items') or ():
                        items.add('%s.%s' % (d.get('prefix'), it['code']))
    seen = {}
    for e in json.load(open(fq.CODES, encoding='utf-8')):
        assert e['code'] in items, e
        assert all(c in items for c in e.get('sec') or ()), e
        for fp in e['fp']:
            assert seen.setdefault(fp, e['code']) == e['code'], fp


def test_bank_export_keeps_only_the_exams_and_objective_questions_asked_for(app):
    from models import db, Subject, MockJAMBQuestion
    from scripts.export_bank_questions import export
    with app.app_context():
        s = Subject(name='Englishx ' + uuid.uuid4().hex[:4], is_active=True)
        db.session.add(s); db.session.commit()
        for body, kind in (('WAEC', 'objective'), ('JAMB', None), ('Both', 'objective'), ('NECO', 'objective'),
                           ('WAEC', 'theory'), ('jamb ', 'objective')):
            db.session.add(MockJAMBQuestion(subject_id=s.id, question_text='EX %s %s' % (body, kind), option_a='a',
                                            correct_option='A', exam_body=body, question_type=kind))
        db.session.commit()
        try:
            rows, total = export(s.name, exams=['WAEC', 'JAMB'], objective=True)
            assert sorted(r['q'] for r in rows) == ['EX Both objective', 'EX JAMB None', 'EX WAEC objective',
                                                     'EX jamb  objective'] and total == 4
            assert len(export(s.name)[0]) == 6                      # no filters: everything, as before
        finally:
            MockJAMBQuestion.query.filter_by(subject_id=s.id).delete(); db.session.delete(s); db.session.commit()
