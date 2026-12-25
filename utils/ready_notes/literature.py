"""Ready-made Literature in English notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/literature_in_english.json). The syllabus repeats "Types"
under Drama, Prose and Poetry; one "Types" note covers all three. Each topic's
notes are written in the lit_*.py modules (N = {topic: body}), checked against
the question bank's real past questions."""
from utils.ready_notes import lit_drama, lit_novels, lit_plays, lit_poems, lit_poetry, lit_prose, lit_terms, lit_types
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (lit_types, lit_drama, lit_plays, lit_prose, lit_novels, lit_poetry, lit_poems, lit_terms):
    _PARTS.update(_m.N)

from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.lit_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

_TOPICS = [t for t in _PARTS]
PLAN = {t: [t] for t in _TOPICS}

_PLAYS = ['hamlet', 'othello', 'macbeth', 'tempest', 'the tempest', 'romeo and juliet', 'julius caesar',
          'twelfth night', 'merchant of venice', 'the merchant of venice', "a midsummer night's dream",
          'midsummer nights dream', 'as you like it', 'antony and cleopatra', 'she stoops to conquer',
          'arms and the man', 'look back in anger', 'the lion and the jewel', 'lion and the jewel',
          'trials of brother jero', 'the trials of brother jero', 'kongi s harvest', 'the gods are not to blame',
          'gods are not to blame', 'ovonramwen nogbaisi', 'marriage of anansewa', 'the marriage of anansewa',
          'wives revolt', 'the wives revolt', 'morountodun', 'women of owu', 'harvest of corruption', 'attahiru',
          'drama texts', 'prescribed plays', 'set plays']
_NOVELS = ['kossoh town boy', 'tell freedom', 'things fall apart', 'animal farm', 'nineteen eighty four', '1984',
           'great expectations', 'native son', 'mine boy', 'lonely days', 'second class citizen', 'faceless',
           'unexpected joy at dawn', 'path of lucas', 'redemption road', 'so the path does not die',
           'the old man and the sea', 'zambia shall be free', 'prose texts', 'prescribed novels', 'set novels']

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Types': ['types', 'types of drama', 'types of prose', 'types of poetry', 'genres', 'genre', 'tragedy', 'comedy',
              'farce', 'melodrama', 'sonnet', 'ode', 'elegy', 'ballad', 'epic', 'novel', 'biography',
              'autobiography', 'poetry', 'forms of poetry', 'kinds of poetry', 'prose fiction'],
    'Dramatic Techniques': ['dramatic techniques', 'dramatic devices', 'drama', 'drama techniques', 'soliloquy',
                            'stagecraft'],
    'Interpretation of the Prescribed Texts': ['interpretation of the prescribed texts', 'prescribed texts',
                                               'set texts'] + _PLAYS,
    'Narrative Techniques / Devices': ['narrative techniques devices', 'narrative techniques', 'narrative devices',
                                       'point of view', 'characterisation', 'characterization', 'prose'],
    'Textual Analysis': ['textual analysis'] + _NOVELS,
    'Poetic Devices': ['poetic devices', 'poetic techniques', 'sound devices', 'rhyme', 'rhythm', 'metre',
                       'imagery'],
    'Appreciation': ['appreciation', 'poetry appreciation', 'appreciation of poetry', 'african poetry',
                     'non african poetry', 'poems', 'set poems'],
    'Literary Terms': ['literary terms', 'figures of speech', 'general literary terms and principles',
                       'literary principles', 'general literary principles', 'literary terms appreciation',
                       'literary devices'],
    'Literary Appreciation': ['literary appreciation', 'unseen', 'unseen poetry', 'unseen prose',
                              'general literary appreciation', 'comprehension of literary extracts'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
