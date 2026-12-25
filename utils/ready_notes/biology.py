"""Ready-made Biology notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/biology.json): what students see as their topics.

Part notes are written in the bio_*.py modules (N = {part title: body}); a topic
made of several parts is put together by compose.compose.
"""
from utils.ready_notes import bio_cells, bio_nutrition
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (bio_cells, bio_nutrition):
    _PARTS.update(_m.N)

# coded topic -> its parts, in order (only topics whose parts are all written are offered)
PLAN = {
    'Living organisms': ['Characteristics of living things', 'Cell structure & functions',
                         'Levels of organisation (cells, tissues, organs, systems)'],
    'Evolution among groups of organisms': ['Classification of living organisms'],
    'Nutrition': ['Autotrophic nutrition & photosynthesis', 'Heterotrophic nutrition',
                  'Mineral requirements & deficiencies', 'Digestion in mammals', 'Food tests'],
}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Living organisms': ['living things', 'living organisms', 'characteristics of life', 'cell', 'cells',
                         'cell structure', 'cell biology', 'organelles', 'levels of organisation',
                         'levels of organization', 'tissues', 'organisation of life', 'unicellular', 'multicellular'],
    'Evolution among groups of organisms': ['classification', 'taxonomy', 'kingdom', 'kingdoms', 'monera',
                                            'protista', 'fungi', 'plantae', 'animalia', 'invertebrates',
                                            'vertebrates', 'variety of organisms', 'binomial'],
    'Nutrition': ['nutrition', 'photosynthesis', 'autotrophic', 'heterotrophic', 'digestion', 'food tests',
                  'food test', 'teeth', 'dentition', 'alimentary canal', 'enzymes', 'mineral requirements',
                  'vitamins', 'balanced diet', 'food classes', 'classes of food', 'mineral salts', 'chemosynthesis'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
