"""Quick check: real past questions under the notes section they test."""
from types import SimpleNamespace as NS

from utils import quick_check
from utils import topic_notes as tn

BODY = '''## Photosynthesis
- Green plants make glucose from carbon dioxide and water using light energy; chlorophyll traps the light.
- Oxygen is given off as a by-product.

## Respiration
- Glucose is broken down in the mitochondria to release energy as ATP.
- Anaerobic respiration in yeast gives ethanol and carbon dioxide.

=== EASY WAYS TO REMEMBER ===
- 🧠 PhotoSynthesis = Plants Store sunlight.
'''


def q(i, text, a, b, c, d, right='A', why='', img=''):
    return NS(id=i, question_text=text, options=[('A', a), ('B', b), ('C', c), ('D', d)], correct_option=right,
              explanation=why, image_url=img, exam_body='JAMB', exam_year=2019 + i % 4, passage_id=None)


QS = [q(1, 'Which pigment traps light energy in photosynthesis?', 'Chlorophyll', 'Haemoglobin', 'Keratin', 'Melanin',
        why='Chlorophyll absorbs light.'),
      q(2, 'The gas given off during photosynthesis is', 'Oxygen', 'Nitrogen', 'Hydrogen', 'Argon'),
      q(3, 'Anaerobic respiration in yeast produces', 'Ethanol and carbon dioxide', 'Lactic acid', 'Oxygen', 'Starch'),
      q(4, 'Energy released in the mitochondria is stored as', 'ATP', 'DNA', 'RNA', 'Glycogen'),
      q(5, 'Read the passage and answer: the author means', 'x', 'y', 'z', 'w'),
      q(6, 'Who won the 1966 World Cup?', 'England', 'Brazil', 'Italy', 'Spain')]


def test_questions_go_under_the_section_they_test():
    html = str(tn.render_checked(BODY, 1, 'Plants', qs=QS))
    lesson, tricks = html.split('<!--tn-tricks-->')
    photo, resp = lesson.split('<h3>Respiration</h3>')
    assert 'traps light energy' in photo and 'given off during photosynthesis' in photo
    assert 'yeast produces' in resp and 'mitochondria is stored' in resp
    assert 'yeast produces' not in photo and 'Read the passage' not in html and 'World Cup' not in html
    assert 'tn-qc' not in tricks                                     # never inside the memory tricks
    assert resp.rstrip().endswith('</div>') and resp.count('<div class="tn-qc">') == 1
    import re
    cards = re.findall(r'<div class="tn-qq" data-right="([A-E])">(.*?)<div class="tn-qw" hidden><b>Answer: ([A-E])\.</b> (\w+)', html, re.S)
    assert len(cards) == 4
    for card in cards:
        right, body, said, word = card                               # shuffled, but the key still points at the right text
        assert right == said and re.search(r'data-l="%s"><b>%s\.</b> %s' % (right, right, word), body)
    assert 'Chlorophyll absorbs light.' in photo and '2019' not in resp.split('yeast')[0][-5:]


def test_no_matching_questions_leaves_the_notes_alone():
    plain = str(tn.render(BODY))
    assert str(tn.render_checked(BODY, 1, 'Plants', qs=[QS[5]])) == plain
    assert 'tn-qc' not in str(tn.render_parts_checked(BODY, 1, 'Plants', qs=[])[0])


def test_app_copy_of_quick_check_script_is_up_to_date():
    import subprocess, sys
    assert subprocess.run([sys.executable, 'scripts/build_note_select.py', '--check']).returncode == 0
    from pathlib import Path
    assert 'QUICK_CHECK_JS' in Path('mobile/src/screens/StudyMoreScreens.tsx').read_text()
    assert 'js/quick_check.js' in Path('templates/mock_jamb/study_topic_notes.html').read_text()
