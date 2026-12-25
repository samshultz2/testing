"""Ready-made Biology notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/biology.json): what students see as their topics.

Part notes are written in the bio_*.py modules (N = {part title: body}); a topic
made of several parts is put together by compose.compose.
"""
from utils.ready_notes import bio_cells, bio_nutrition, bio_form, bio_form2, bio_structure
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (bio_cells, bio_nutrition, bio_form, bio_form2, bio_structure):
    _PARTS.update(_m.N)

# coded topic -> its parts, in order (only topics whose parts are all written are offered)
PLAN = {
    'Living organisms': ['Characteristics of living things', 'Cell structure & functions',
                         'Levels of organisation (cells, tissues, organs, systems)'],
    'Evolution among groups of organisms': ['Classification of living organisms'],
    'Nutrition': ['Autotrophic nutrition & photosynthesis', 'Heterotrophic nutrition',
                  'Mineral requirements & deficiencies', 'Digestion in mammals', 'Food tests'],
    'Transport': ['Cell reactions & the internal environment', 'Transport in plants and animals'],
    'Respiration': ['Respiration'],
    'Excretion': ['Excretion'],
    'Support and movement': ['Support and movement'],
    'Reproduction': ['Reproduction'],
    'Growth': ['Growth'],
    'Co-ordination and control': ['Co-ordination and control'],
    'Internal structure of plant and mammal': ['Internal structure of plant and mammal'],
    'Structural, functional and behavioural adaptations': ['Structural, functional and behavioural adaptations'],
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
    'Transport': ['transport', 'circulation', 'circulatory system', 'blood', 'heart', 'blood vessels', 'lymph',
                  'blood groups', 'transpiration', 'xylem', 'phloem', 'osmosis', 'diffusion', 'active transport',
                  'plasmolysis', 'cell reactions', 'internal environment', 'translocation'],
    'Respiration': ['respiration', 'gaseous exchange', 'breathing', 'respiratory system', 'respiratory organs',
                    'aerobic', 'anaerobic', 'fermentation', 'lungs', 'gills'],
    'Excretion': ['excretion', 'excretory', 'kidney', 'kidneys', 'urinary system', 'nephron'],
    'Support and movement': ['support', 'movement', 'skeleton', 'skeletal system', 'joints', 'bones', 'muscles',
                             'locomotion', 'tropism', 'tropisms', 'tropic', 'nastic', 'tactic', 'supporting tissues',
                             'vertebrae', 'skeletal'],
    'Reproduction': ['reproduction', 'reproductive', 'asexual', 'sexual reproduction', 'flower', 'flowers',
                     'pollination', 'fertilisation', 'fertilization', 'fruits', 'seed dispersal', 'dispersal',
                     'vegetative propagation', 'menstrual cycle', 'pregnancy', 'placenta'],
    'Growth': ['growth', 'germination', 'seed germination', 'seeds', 'growth curve', 'dormancy'],
    'Co-ordination and control': ['coordination', 'co ordination', 'nervous system', 'nervous coordination',
                                  'hormones', 'hormonal', 'endocrine', 'sense organs', 'the eye', 'eye', 'ear',
                                  'reflex', 'reflex action', 'brain', 'homeostasis', 'temperature regulation',
                                  'osmoregulation', 'control'],
    'Internal structure of plant and mammal': ['internal structure', 'anatomy', 'root structure', 'stem structure',
                                               'leaf structure', 'monocot', 'dicot', 'internal organs'],
    'Structural, functional and behavioural adaptations': ['adaptation', 'adaptations', 'adaptive colouration',
                                                           'camouflage', 'mimicry', 'social insects', 'termites',
                                                           'bees', 'behaviour', 'behavioural adaptation'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
