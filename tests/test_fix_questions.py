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


def test_fix_file_is_valid():
    fixes = fq.load()
    assert len(fixes) > 500
    for fx in fixes:
        assert set(fx) <= {'fp', 'field', 'old', 'new', 'exact'} and len(fx['fp']) == 16
        assert fx['field'] in fq.FIELDS + (fq.ANSWER,) and fx['old'] and fx['old'] != fx['new']
        if fx['field'] == fq.ANSWER:
            assert fx['old'] in 'ABCDE' and fx['new'] in 'ABCDE'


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
