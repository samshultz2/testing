"""The novel reader: summaries and chapters keep their headings and lists;
students highlight and note text (website and app), each only their own."""
import re

from tests.test_novel_library import novel  # noqa: F401  (fixture)
from tests.test_mock_jamb_sitting_save import _portal_login

SUMMARY = '''Ade reflects on his WAEC result.

Themes
* Self-worth: Ade encourages Jerry to focus on
their potential.
* Parental Devotion and Mentorship: Ade's father models attentive guidance.
Characters to Note for JAMB Comprehension
* Narrator (Ade): Reflective, principled, and poetic.
### Key Quotes
1. Napoleon: "Impossible is a word..."
2. **Ara**: steady daily discipline.'''


def test_summary_keeps_headings_and_lists():
    from utils.novels import summary_html
    h = str(summary_html(SUMMARY))
    assert '<h3 class="nr-h">Themes</h3>' in h and '<h3 class="nr-h">Characters to Note for JAMB Comprehension</h3>' in h
    assert '<li><strong>Self-worth:</strong> Ade encourages Jerry to focus on their potential.</li>' in h   # wrapped line joined
    assert '<h3 class="nr-h">Key Quotes</h3>' in h and '<ol>\n<li><strong>Napoleon:</strong>' in h
    assert '* ' not in h and '###' not in h
    # script in pasted text stays text
    assert '<script>' not in str(summary_html('Note\n* <script>alert(1)</script>'))


def test_chapter_formatting_is_careful_with_story_text():
    from utils.novels import chapter_html
    h = str(chapter_html('“Come here,” she said.\n\nSilence\n\n– Where are you going?\n– Home.\n\n***\n\nThe end.'))
    assert '<h3' not in h                                   # a lone short line in a story is not a heading
    assert '<ul>' not in h and '– Where are you going?' in h  # dialogue dashes are not a list
    assert '<hr class="nr-break">' in h
    h = str(chapter_html('Things Tola packed\n* a lamp\n* bread\n\n# Part Two\n\nShe left.'))
    assert '<h3 class="nr-h">Things Tola packed</h3><ul><li>a lamp</li><li>bread</li></ul>' in h.replace('\n', '')
    assert '<h3 class="nr-h">Part Two</h3>' in h
    # no blank lines at all: every line is still its own paragraph
    assert str(chapter_html('Line one.\nLine two.')).count('<p>') == 2


def _chapter(app, novel):
    from models import db, JambNovel, JambNovelChapter
    from utils import novels
    with app.app_context():
        row = JambNovel.query.filter_by(key=novel['key']).first() or novels.get(novel['full'], create=True)
        db.session.add(JambNovelChapter(novel_id=row.id, number=1, title='Arrival', published=True, words=9,
                                        body='Tola came home late. The lamp was out. Tola came home late again.',
                                        summary=SUMMARY))
        db.session.commit()
        return row.id


def test_highlights_and_notes_on_the_website_and_in_the_app(app, client, novel):
    from models import db, NovelMark, Student
    nid = _chapter(app, novel)
    c = app.test_client()
    _portal_login(c, novel['student'])
    page = c.get('/exam/mock-jamb/study/novel/read/1?view=summary').get_data(as_text=True)
    assert '<h3 class="nr-h">Themes</h3>' in page and 'novel_marks.js' in page and 'My highlights' in page
    csrf = re.search(r'csrf-token" content="([^"]+)"', page).group(1)
    h = {'X-CSRFToken': csrf}
    r = c.post('/exam/mock-jamb/study/novel/marks', json={'chapter': 1, 'view': 'full', 'quote': 'Tola came home late',
                                                           'prefix': 'The lamp was out.', 'color': 'quote'}, headers=h).get_json()
    assert r['ok'] and r['mark']['color'] == 'quote' and r['mark']['prefix'] == 'The lamp was out.'
    mid = r['mark']['id']
    r = c.post('/exam/mock-jamb/study/novel/marks', json={'id': mid, 'color': 'theme', 'note': 'Shows his habit.'}, headers=h).get_json()
    assert r['mark']['color'] == 'theme' and r['mark']['note'] == 'Shows his habit.'
    assert c.post('/exam/mock-jamb/study/novel/marks', json={'chapter': 1, 'quote': ' '}, headers=h).status_code == 400
    full = c.get('/exam/mock-jamb/study/novel/read/1').get_data(as_text=True)
    assert 'Shows his habit.' in full                     # the page gets its marks to draw
    mine = c.get('/exam/mock-jamb/study/novel/marks').get_data(as_text=True)
    assert 'Tola came home late' in mine and 'Shows his habit.' in mine and 'Theme or lesson (1)' in mine

    # the app sees the same marks, and its own
    tok = client.post('/api/v1/auth/login', json={'student_id': novel['student'], 'password': 'pass123'}).get_json()['token']
    a = {'Authorization': 'Bearer ' + tok}
    ch = client.get('/api/v1/study/novel/chapters/1', headers=a).get_json()
    assert [m['id'] for m in ch['marks']] == [mid] and '<h3 class="nr-h">Themes</h3>' in ch['summary_html']
    r = client.post('/api/v1/study/novel/marks', json={'chapter': 1, 'view': 'summary', 'quote': 'Self-worth', 'color': 'key'},
                    headers=a).get_json()
    assert r['ok']
    allm = client.get('/api/v1/study/novel/marks', headers=a).get_json()
    assert len(allm['marks']) == 2 and allm['colors']['char'] == 'Character'

    # another student can't see or change them
    with app.app_context():
        other = Student(first_name='Oth', surname='Er', student_id=novel['student'] + 'X', gender='Male', is_active=True)
        other.set_portal_password('pass123'); db.session.add(other); db.session.commit()
        oid = other.id
    t2 = client.post('/api/v1/auth/login', json={'student_id': novel['student'] + 'X', 'password': 'pass123'}).get_json()['token']
    b = {'Authorization': 'Bearer ' + t2}
    assert client.get('/api/v1/study/novel/marks', headers=b).get_json()['marks'] == []
    assert client.post('/api/v1/study/novel/marks', json={'id': mid, 'note': 'mine now'}, headers=b).status_code == 400
    assert client.post(f'/api/v1/study/novel/marks/{mid}/delete', headers=b).get_json()['ok'] is False

    assert client.post(f'/api/v1/study/novel/marks/{mid}/delete', headers=a).get_json()['ok'] is True
    assert c.post(f'/exam/mock-jamb/study/novel/marks/{allm["marks"][1]["id"]}/delete', headers=h).get_json()['ok'] is True
    with app.app_context():
        assert NovelMark.query.filter_by(novel_id=nid).count() == 0
        db.session.delete(db.session.get(Student, oid)); db.session.commit()


def test_app_copy_of_the_highlighter_is_up_to_date():
    import importlib.util, os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec = importlib.util.spec_from_file_location('snm', os.path.join(root, 'scripts', 'sync_novel_marks.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert open(m.DST, encoding='utf-8').read() == m.generated(), 'run: python3 scripts/sync_novel_marks.py'
