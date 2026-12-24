"""Word of the day: one synonym / antonym word a day from the school's own
English past questions, the same for everyone that day; then its real question."""
from datetime import date, timedelta

from models import db, Subject, MockJAMBQuestion
from tests.test_api_v1_study_more import _tok
from tests.test_study_more import four, _items  # noqa: F401  (fixture)
from tests.test_api_v1_auth import _h


def test_word_of_the_day(app, client, four, monkeypatch):
    from utils import study, word_of_day as wd
    c, sids, stid = four
    eng = sids[0]
    with app.app_context():
        words = [('candid', 'frank'), ('timid', 'shy'), ('frugal', 'thrifty'), ('lucid', 'clear')]
        for w, a in words:
            db.session.add(MockJAMBQuestion(subject_id=eng, section='synonyms', correct_option='A', marks=1,
                                            question_text='Choose the option nearest in meaning to the word underlined. '
                                                          'The witness was <u>%s</u> in court.' % w,
                                            option_a=a, option_b='loud', option_c='late', option_d='old'))
        db.session.add(MockJAMBQuestion(subject_id=eng, section='antonyms', correct_option='B', marks=1,
                                        question_text='Choose the word opposite in meaning to <b>generous</b>.',
                                        option_a='kind', option_b='stingy', option_c='rich', option_d='open'))
        # a second antonym, so whichever word today falls on has others like it to practise
        db.session.add(MockJAMBQuestion(subject_id=eng, section='antonyms', correct_option='C', marks=1,
                                        question_text='Choose the word opposite in meaning to <b>ancient</b>.',
                                        option_a='old', option_b='grey', option_c='modern', option_d='slow'))
        db.session.commit()
    monkeypatch.setattr(study, 'english_subject', lambda: db.session.get(Subject, eng))
    with app.app_context():
        d0 = date(2027, 1, 5)
        w0 = wd.today(d0)
        assert w0 and w0 == wd.today(d0)                       # the same all day
        seen = {wd.today(d0 + timedelta(days=k))['word'] for k in range(6)}
        assert seen == {'candid', 'timid', 'frugal', 'lucid', 'generous', 'ancient'}   # each once before any comes back
        anto = [wd.today(d0 + timedelta(days=k)) for k in range(6)]
        g = next(x for x in anto if x['word'] == 'generous')
        assert g['kind'] == 'antonym' and g['answer'] == 'stingy' and g['link'] == 'is the opposite of'
        s = next(x for x in anto if x['word'] == 'candid')
        assert s['sentence'] == 'The witness was candid in court.' and s['answer'] == 'frank'
    home = c.get('/exam/mock-jamb/study').get_data(as_text=True)
    assert 'Word of the day' in home and 'Answer the real JAMB question' in home
    with app.app_context():
        w = wd.today()
    items = _items(c.get('/exam/mock-jamb/study/%d/go?mode=practice&word=%d' % (eng, w['question_id'])).get_data(as_text=True))
    assert items[0]['id'] == w['question_id'] and 1 < len(items) <= 5
    t = _tok(app, client, stid)
    r = client.get('/api/v1/study', headers=_h(t)).get_json()
    assert r['word']['question_id'] == w['question_id']
    r = client.get('/api/v1/study/subjects/%d/questions?mode=practice&word=%d' % (eng, w['question_id']), headers=_h(t)).get_json()
    assert r['items'][0]['id'] == w['question_id']
