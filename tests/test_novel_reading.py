"""Reading aids for the novel: where the student stopped and how far through
each chapter, saved on the server so the website and the app share it."""
import re
import time

from tests.test_novel_library import novel  # noqa: F401  (fixture)
from tests.test_mock_jamb_sitting_save import _portal_login
from tests.test_novel_marks import _chapter
from tests.test_api_v1_staff import school  # noqa: F401  (fixture)


def test_merge_keeps_the_newer_place_and_finished_chapters(app, novel):
    from models import Student
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    with app.app_context():
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        now = int(time.time() * 1000)
        nr.merge(sid, nid, {'chapters': {'1': {'para': 12, 'pct': 0.4, 'at': now}}, 'last': {'chapter': 1, 'para': 12, 'pct': 0.4, 'at': now}})
        # an older place from another device doesn't move them back
        r = nr.merge(sid, nid, {'chapters': {'1': {'para': 3, 'pct': 0.1, 'at': now - 5000}}, 'last': {'chapter': 1, 'para': 3, 'pct': 0.1, 'at': now - 5000}})
        assert r['chapters']['1']['para'] == 12 and r['last']['para'] == 12
        # finishing, then reading from the top again: still finished
        nr.merge(sid, nid, {'chapters': {'1': {'para': 40, 'pct': 0.99, 'at': now + 1}}})
        r = nr.merge(sid, nid, {'chapters': {'1': {'para': 0, 'pct': 0, 'at': now + 2}}})
        assert r['chapters']['1'] == {'para': 0, 'pct': 0.0, 'at': now + 2, 'done': True}
        # junk is ignored, numbers clamped
        r = nr.merge(sid, nid, {'chapters': {'x': {'para': 1}, '2': {'para': -5, 'pct': 7, 'at': 'no'}, '3': 'bad'}, 'last': {'chapter': 'z'}})
        assert '2' not in r['chapters'] and 'x' not in r['chapters'] and r['last']['para'] == 12
        r = nr.merge(sid, nid, {'chapters': {'2': {'para': -5, 'pct': 7, 'at': now}}})
        assert r['chapters']['2'] == {'para': 0, 'pct': 1.0, 'at': now, 'done': True}


def test_place_is_shared_between_website_and_app(app, client, novel):
    from models import db, Student, NovelReading
    nid = _chapter(app, novel)
    with app.app_context():
        NovelReading.query.delete(); db.session.commit()
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert 'id="nrGuide"' in page and 'spot=null' in page.replace(' ', '')
    csrf = re.search(r'csrf-token" content="([^"]+)"', page).group(1)
    now = int(time.time() * 1000)
    r = c.post('/exam/mock-jamb/study/novel/reading', headers={'X-CSRFToken': csrf},
               json={'chapters': {'1': {'para': 2, 'pct': 0.5, 'at': now}}, 'last': {'chapter': 1, 'para': 2, 'pct': 0.5, 'at': now}})
    assert r.status_code == 200 and r.get_json()['reading']['last']['chapter'] == 1
    # the novel page shows where they stopped; the chapter opens there
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'You stopped here' in home and '50% read' in home and 'Continue reading' in home
    assert '"para": 2' in c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)

    # the app sees the same place, and its reading shows on the website
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}
    g = client.get('/api/v1/study/novel/reading', headers=a).get_json()
    assert g['reading']['chapters']['1']['para'] == 2 and g['book']
    client.post('/api/v1/study/novel/reading', headers=a,
                json={'chapters': {'1': {'para': 5, 'pct': 0.99, 'at': now + 10}}, 'last': {'chapter': 1, 'para': 5, 'pct': 0.99, 'at': now + 10}})
    home = c.get('/exam/mock-jamb/study/novel').get_data(as_text=True)
    assert 'Finished' in home and '1 of 1 chapters finished' in home

    # another student has their own (empty) place
    with app.app_context():
        other = Student(first_name='Oth', surname='Er', student_id=novel['student'] + 'Y', gender='Male', is_active=True)
        other.set_portal_password('pass123'); db.session.add(other); db.session.commit()
        oid = other.id
    t2 = client.post('/api/v1/auth/login', json={'student_id': novel['student'] + 'Y', 'password': 'pass123'}).get_json()['token']
    o2 = client.get('/api/v1/study/novel/reading', headers={'Authorization': 'Bearer ' + t2}).get_json()['reading']
    assert (o2['chapters'], o2['last'], o2['bookmarks'], o2['words'], o2['stats']['today_minutes']) == ({}, None, [], [], 0)
    assert client.get('/api/v1/study/novel/reading').status_code == 401
    with app.app_context():
        NovelReading.query.filter_by(novel_id=nid).delete()
        db.session.delete(db.session.get(Student, oid)); db.session.commit()


def test_bookmarks_words_reading_time_goal_and_streak(app, novel):
    from datetime import timedelta
    from models import Student
    from utils import novel_reading as nr, timeutil
    nid = _chapter(app, novel)
    with app.app_context():
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        from models import db, NovelReading
        NovelReading.query.filter_by(student_id=sid).delete(); db.session.commit()
        now = int(time.time() * 1000)
        r = nr.merge(sid, nid, {'bookmarks': [{'id': 'b1', 'chapter': 1, 'para': 2, 'text': 'The lamp was out.', 'at': now}],
                                'words': [{'word': 'lamp', 'meaning': 'a light', 'chapter': 1, 'at': now}]})
        assert r['bookmarks'][0]['id'] == 'b1' and r['words'][0]['word'] == 'lamp'
        # removed on one device: a device that still has it doesn't bring it back
        nr.merge(sid, nid, {'bookmarks_gone': {'b1': now + 5}, 'words_gone': {'lamp': now + 5}})
        r = nr.merge(sid, nid, {'bookmarks': [{'id': 'b1', 'chapter': 1, 'para': 2, 'at': now}],
                                'words': [{'word': 'Lamp', 'meaning': 'x', 'at': now}]})
        assert r['bookmarks'] == [] and r['words'] == []
        # reading time adds up; the streak counts days in a row with a minute or more
        today = timeutil.today()
        d = lambda n: (today - timedelta(days=n)).isoformat()
        nr.merge(sid, nid, {'add_seconds': {d(1): 600, d(2): 120, d(4): 900}})
        r = nr.merge(sid, nid, {'add_seconds': {d(0): 300}})
        st = r['stats']
        assert st['today_minutes'] == 5 and st['streak'] == 3 and st['goal'] == nr.DEFAULT_GOAL and not st['goal_met']
        r = nr.merge(sid, nid, {'add_seconds': {d(0): 300}, 'goal': 10, 'goal_at': now})
        assert r['stats']['goal_met'] and r['stats']['week_minutes'] == 10 + 10 + 2 + 15
        assert nr.merge(sid, nid, {'add_seconds': {d(0): 99999}})['days'][d(0)] == 600 + 3600   # one post adds an hour at most


def test_word_meanings_are_looked_up_once_and_characters_come_from_summaries(app, client, novel, monkeypatch):
    from models import JambNovelChapter
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    asked = []
    monkeypatch.setattr(nr, '_ask_ai', lambda w, s, t: asked.append((w, s)) or 'turned off')
    monkeypatch.setattr(nr, 'ai_ready', lambda: True)
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert 'id="nrSay"' in page and 'id="nrBm"' in page and "Who's who" in page
    csrf = re.search(r'csrf-token" content="([^"]+)"', page).group(1)
    h = {'X-CSRFToken': csrf}
    j = c.post('/exam/mock-jamb/study/novel/define', headers=h, json={'word': 'out', 'sentence': 'The lamp was out.'}).get_json()
    assert j['ok'] and j['meaning'] == 'turned off' and j['saved'] is False
    c.post('/exam/mock-jamb/study/novel/define', headers=h, json={'word': 'Out', 'sentence': 'x'})
    assert asked == [('out', 'The lamp was out.')]           # only the word and its sentence are sent, once
    assert c.post('/exam/mock-jamb/study/novel/define', headers=h, json={'word': 'two words'}).status_code == 400
    c.post('/exam/mock-jamb/study/novel/reading', headers=h, json={'words': [{'word': 'out', 'meaning': 'turned off', 'chapter': 1, 'at': int(time.time() * 1000)}]})
    assert 'turned off' in c.get('/exam/mock-jamb/study/novel/words').get_data(as_text=True)
    people = c.get('/exam/mock-jamb/study/novel/people').get_data(as_text=True)
    assert 'Narrator (Ade)' in people and 'Reflective, principled' in people and 'Napoleon' not in people
    # the app gets the same
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}
    assert client.get('/api/v1/study/novel/characters', headers=a).get_json()['characters'][0]['name'] == 'Narrator (Ade)'
    j = client.post('/api/v1/study/novel/define', headers=a, json={'word': 'out', 'sentence': 's'}).get_json()
    assert j['meaning'] == 'turned off' and j['saved'] is True and len(asked) == 1


def test_teachers_see_how_students_are_read(app, auth_client, novel):
    from models import Student
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    with app.app_context():
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        nr.merge(sid, nid, {'chapters': {'1': {'para': 9, 'pct': 1, 'at': int(time.time() * 1000)}}})
    r = auth_client.get('/mock-jamb/novels/reading')
    assert r.status_code == 200 and 'How students are reading' in r.get_data(as_text=True)
    j = auth_client.get('/mock-jamb/novels/reading?json=1').get_json()
    assert 'students' in j and j['total'] >= 1



def test_staff_app_opens_the_reading_page(app, client, novel, school):
    from tests.test_api_v1_staff_site import _hdr
    _chapter(app, novel)
    h = _hdr(client, 'sapp_admin')
    r = client.get('/api/v1/staff/site/mock-jamb/novels/reading', headers=h)
    assert r.status_code == 200, r.get_data(as_text=True)[:300]
    j = r.get_json()
    assert 'rows' in j and 'total' in j



def test_without_ai_credits_meanings_come_from_the_dictionary_and_improve_later(app, auth_client, novel, monkeypatch):
    """No AI key or no credits: the offline dictionary answers at once, the word
    waits, and the AI (when it works again) or a teacher replaces the meaning,
    also in the words students saved."""
    from models import db, NovelWordMeaning
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    with app.app_context():
        NovelWordMeaning.query.delete(); db.session.commit()

    def broke(w, s, t):
        raise RuntimeError('Your credit balance is too low to access the Anthropic API.')
    monkeypatch.setattr(nr, '_ask_ai', broke)
    monkeypatch.setattr(nr, '_ai_down_until', 0)
    monkeypatch.setattr(nr, 'ai_ready', lambda: __import__('time').time() >= nr._ai_down_until)
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    h = {'X-CSRFToken': re.search(r'csrf-token" content="([^"]+)"', page).group(1)}
    j = c.post('/exam/mock-jamb/study/novel/define', headers=h, json={'word': 'groaned', 'sentence': 'The bus groaned into the park.'}).get_json()
    assert j['ok'] and j['source'] == 'dict' and 'groan' in j['meaning'] and 'verb' in j['meaning'] and j['note']
    assert nr._ai_down_until > 0              # a credit error: the AI isn't asked again for a while
    j = c.post('/exam/mock-jamb/study/novel/define', headers=h, json={'word': 'Tola', 'sentence': 'Tola came home.'}).get_json()
    assert j['ok'] and j['pending'] and j['meaning'] == ''
    now = int(time.time() * 1000)
    c.post('/exam/mock-jamb/study/novel/reading', headers=h, json={'words': [
        {'word': 'groaned', 'meaning': j['meaning'] or 'x', 'chapter': 1, 'at': now}, {'word': 'Tola', 'meaning': '', 'chapter': 1, 'at': now}]})
    words = c.get('/exam/mock-jamb/study/novel/words').get_data(as_text=True)
    assert 'Meaning coming soon' in words

    # a teacher writes a meaning; the student's saved word picks it up
    t = auth_client.get('/mock-jamb/novels/words').get_data(as_text=True)
    assert 'Word meanings' in t and 'tola' in t and 'No meaning yet' in t
    tok = re.search(r'name="_csrf_token" value="([^"]+)"', t).group(1)
    auth_client.post('/mock-jamb/novels/words/save', data={'_csrf_token': tok, 'word': 'Tola', 'meaning': 'The girl at the centre of the story.'})
    got = c.get('/exam/mock-jamb/study/novel/reading').get_json()['reading']['words']
    assert {w['word']: w['meaning'] for w in got}['Tola'] == 'The girl at the centre of the story.'

    # credits again: the waiting dictionary meaning is improved in context
    monkeypatch.setattr(nr, '_ai_down_until', 0)
    monkeypatch.setattr(nr, '_ask_ai', lambda w, s, t: 'made a long low sound, like an old engine')
    with app.app_context():
        assert nr.upgrade() == (1, 0)
    got = c.get('/exam/mock-jamb/study/novel/reading').get_json()['reading']['words']
    assert {w['word']: w['meaning'] for w in got}['groaned'] == 'made a long low sound, like an old engine'


def test_practice_only_has_questions_on_chapters_read(app, client, novel):
    """English practice leaves out novel questions on chapters the student
    hasn't finished; an untagged question waits until every chapter is read."""
    from models import db, Student, MockJAMBQuestion, JambNovelChapter, NovelReading
    from utils import novel_reading as nr
    nid = _chapter(app, novel)
    with app.app_context():
        db.session.add(JambNovelChapter(novel_id=nid, number=2, title='Two', published=True, words=9, body='More text here.'))
        q1 = MockJAMBQuestion(subject_id=novel['eng'], section='novel', topic=novel['full'], subtopic='Chapter 1',
                              question_text='On chapter one?', option_a='a', option_b='b', option_c='c', option_d='d',
                              correct_option='A', source='practice')
        q2 = MockJAMBQuestion(subject_id=novel['eng'], section='novel', topic=novel['full'], subtopic='Chapter 2',
                              question_text='On chapter two?', option_a='a', option_b='b', option_c='c', option_d='d',
                              correct_option='A', source='practice')
        db.session.add_all([q1, q2]); db.session.commit()
        ids = {'c1': q1.id, 'c2': q2.id, 'any': novel['real']}
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        NovelReading.query.filter_by(novel_id=nid).delete(); db.session.commit()
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}

    def got():
        r = client.get('/api/v1/study/novel/questions?n=60', headers=a)
        return set() if r.status_code == 404 else {i['id'] for i in r.get_json()['items']}

    assert got() == set()                                           # nothing read yet
    now = int(time.time() * 1000)
    with app.app_context():
        nr.merge(sid, nid, {'chapters': {'1': {'para': 3, 'pct': 1, 'at': now}}})
    assert got() == {ids['c1']}                                     # chapter 1 only
    # a chapter's own quiz still works before it is finished
    r = client.get('/api/v1/study/novel/questions?ch=2&n=5', headers=a).get_json()
    assert {i['id'] for i in r['items']} == {ids['c2']}
    with app.app_context():
        nr.merge(sid, nid, {'chapters': {'2': {'para': 1, 'pct': 1, 'at': now + 1}}})
    assert got() == set(ids.values())                               # all read: everything, untagged too
    with app.app_context():
        NovelReading.query.filter_by(novel_id=nid).delete()
        MockJAMBQuestion.query.filter(MockJAMBQuestion.id.in_([ids['c1'], ids['c2']])).delete(synchronize_session=False)
        db.session.commit()


def test_reading_time_uses_the_students_own_pace(app, client, novel):
    from models import db, Student, JambNovelChapter, NovelReading
    from utils import novel_reading as nr, novels
    nid = _chapter(app, novel)
    with app.app_context():
        for n in (2, 3):
            db.session.add(JambNovelChapter(novel_id=nid, number=n, title='Ch', published=True, words=3000, body='x'))
        JambNovelChapter.query.filter_by(novel_id=nid, number=1).update({'words': 3000})
        db.session.commit()
        sid = Student.query.filter_by(student_id=novel['student']).first().id
        NovelReading.query.filter_by(novel_id=nid).delete(); db.session.commit()
        assert novels.read_minutes(3000) == 20                      # 150 words a minute before we know them
        row = db.session.get(__import__('models').JambNovel, nid)
        assert nr.student_pace(sid, row) == nr.DEFAULT_WPM
        now = int(time.time() * 1000)
        # two chapters of 3000 words, 30 minutes each: 100 words a minute
        for ch in ('1', '2'):
            nr.merge(sid, nid, {'add_chapter_seconds': {ch: 1800}, 'chapters': {ch: {'para': 9, 'pct': 0.5, 'at': now}}})
            nr.merge(sid, nid, {'chapters': {ch: {'para': 30, 'pct': 1, 'at': now + 1}}})
        # time on a chapter after it is finished (re-reading) doesn't count
        nr.merge(sid, nid, {'add_chapter_seconds': {'1': 3000}})
        assert nr.student_pace(sid, row) == 100
        assert 'chsec' not in nr.get(sid, nid)
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}
    d = client.get('/api/v1/study/novel', headers=a).get_json()
    assert d['wpm'] == 100 and [c['minutes'] for c in d['chapters']] == [30, 30, 30]
    c3 = client.get('/api/v1/study/novel/chapters/3', headers=a).get_json()
    assert c3['minutes'] == 30 and c3['wpm'] == 100 and c3['words'] == 3000
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/3').get_data(as_text=True)
    assert 'wpm=100' in page.replace(' ', '')
    with app.app_context():
        NovelReading.query.filter_by(novel_id=nid).delete(); db.session.commit()


def test_reading_a_summary_shows_on_the_activity_page(app, novel):
    """Reading a chapter summary counts: the minutes, and teachers see which summary and when."""
    from models import Student
    from utils import novel_reading as nr, novel_plan, timeutil
    nid = _chapter(app, novel)
    with app.app_context():
        st = Student.query.filter_by(student_id=novel['student']).first()
        now = int(time.time() * 1000)
        nr.merge(st.id, nid, {'chapters': {'1': {'para': 0, 'pct': 0, 'at': now - 86400000}},
                              'last': {'chapter': 1, 'para': 0, 'pct': 0, 'at': now - 86400000}})
        nr.merge(st.id, nid, {'seen': {'chapter': 1, 'at': now}, 'add_seconds': {timeutil.today().isoformat(): 300}})
        nr.merge(st.id, nid, {'seen': {'chapter': 1, 'at': now - 5000}})          # older: ignored
        v = novel_plan.teacher_view(st)
        assert v['today_minutes'] == 5 and v['summary']['chapter'] == 1
        assert v['last_at'] and v['last_at'] > v['place']['at']
        # reading the full chapter again afterwards: the summary line goes, last read moves on
        nr.merge(st.id, nid, {'last': {'chapter': 1, 'para': 1, 'pct': 0.2, 'at': now + 1000}})
        v = novel_plan.teacher_view(st)
        assert v['summary'] is None and v['last_at'] == v['place']['at']


def test_chapter_pasted_from_a_pdf_is_split_into_paragraphs():
    """A blank line only after the title used to make the whole chapter one paragraph."""
    from utils import novels
    pdf = 'REALITY CHECK\n\n' + '\n'.join(['Tola walked home slowly through the busy market and thought',
                                            'about everything his father had said that morning before',
                                            'he left for work.'] * 6)
    h = novels.chapter_html(pdf)
    assert h.count('<p>') == 7 and 'thought about everything' in h
    word = 'TITLE\n\n' + '\n'.join(['A long paragraph pasted from a word processor that goes on and on, '
                                     'well past a hundred characters, as whole paragraphs do.'] * 14)
    assert novels.chapter_html(word).count('<p>') == 15
    assert novels.chapter_html('One.\nline two.\n\nPara two.').count('<p>') == 2   # short chapters unchanged


def test_readers_measure_progress_inside_a_long_paragraph():
    import pathlib
    app_js = pathlib.Path('mobile/src/components/novelReader.ts').read_text()
    web = pathlib.Path('templates/mock_jamb/study_novel_read.html').read_text()
    assert 'inside(para,70)' in app_js and "type:'act'" in app_js
    assert '(70-br.top)/br.height' in web
