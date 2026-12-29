"""Ready-made Biology notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/biology.json): what students see as their topics.

Part notes are written in the bio_*.py modules (N = {part title: body}); a topic
made of several parts is put together by compose.compose.
"""
from utils.ready_notes import bio_cells, bio_nutrition, bio_form, bio_form2, bio_structure, bio_ecology, bio_ecology2, bio_heredity
from utils.ready_notes.compose import compose

VERSION = '8'

_PARTS = {}
for _m in (bio_cells, bio_nutrition, bio_form, bio_form2, bio_structure, bio_ecology, bio_ecology2, bio_heredity):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
try:
    import importlib as _il
    from utils.ready_notes.compose import add_facts as _add
    from utils.topic_notes import TRICKS as _TRICKS
    for _part, _adds in _il.import_module('utils.ready_notes.bio_more').MORE.items():
        if _part in _PARTS:
            _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)
except ImportError:
    pass

# real past questions worked step by step (in the notes) and answered in seconds
# (in Shortcuts), from the question bank
from utils.ready_notes import bio_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
# memory lines (mnemonics, phrases) at the end of the section they help recall
from utils.ready_notes import bio_mn as _mn  # noqa: E402
from utils.ready_notes.compose import add_facts as _add_mn  # noqa: E402
for _part, _adds in _mn.MN.items():
    _PARTS[_part] = _add_mn(_PARTS[_part], _adds, _TRICKS)
_add_pq(_PARTS, _pq.PQ, _TRICKS)
SHORTCUTS = _with({}, _pq.FAST, _pq.NEW)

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
    'Factors affecting distribution of organisms': ['Factors affecting distribution of organisms'],
    'Symbiotic interactions of plants and animals': ['Symbiotic interactions of plants and animals'],
    'Natural habitats': ['Natural habitats'],
    'Local (Nigerian) biomes': ['Local (Nigerian) biomes'],
    'The ecology of populations': ['The ecology of populations'],
    'Soil': ['Soil'],
    'Humans and environment': ['Humans and environment'],
    'Variation in population': ['Variation in population'],
    'Heredity': ['Heredity'],
    'Biotechnology': ['Biotechnology'],
    'Theories of evolution': ['Theories of evolution'],
    'Evidence of evolution': ['Evidence of evolution'],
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
    'Factors affecting distribution of organisms': ['ecology', 'ecological factors', 'abiotic', 'biotic',
                                                    'ecosystem', 'ecological instruments', 'quadrat', 'transect',
                                                    'distribution of organisms', 'ecological terms', 'sampling'],
    'Symbiotic interactions of plants and animals': ['symbiosis', 'symbiotic', 'food chain', 'food chains',
                                                     'food web', 'food webs', 'energy flow', 'trophic levels',
                                                     'nutrient cycling', 'carbon cycle', 'nitrogen cycle',
                                                     'water cycle', 'ecological pyramids', 'pyramid of numbers',
                                                     'feeding relationships', 'parasitism', 'commensalism',
                                                     'mutualism', 'associations'],
    'Natural habitats': ['habitat', 'habitats', 'aquatic habitat', 'terrestrial habitat', 'arboreal',
                         'mangrove', 'marine habitat', 'freshwater habitat', 'pond', 'seashore', 'plankton'],
    'Local (Nigerian) biomes': ['biome', 'biomes', 'rainforest', 'rain forest', 'savanna', 'savannah',
                                'desert', 'montane', 'vegetation zones', 'nigerian vegetation', 'sahel'],
    'The ecology of populations': ['population', 'populations', 'population density', 'overcrowding', 'succession', 'ecological succession', 'growth curve', 'carrying capacity', 'competition'],
    'Soil': ['soil', 'soils', 'soil fertility', 'soil erosion', 'loam', 'sandy soil', 'clay soil', 'humus', 'weathering'],
    'Humans and environment': ['diseases', 'disease', 'drug abuse', 'drugs', 'pollution', 'conservation', 'game reserves', 'national parks', 'sanitation', 'sewage', 'immunity', 'vaccination', 'environment'],
    'Variation in population': ['variation', 'variations', 'continuous variation', 'discontinuous variation', 'fingerprints', 'tongue rolling', 'blood groups'],
    'Heredity': ['heredity', 'genetics', 'inheritance', 'mendel', 'chromosomes', 'genes', 'sex determination', 'sex linked', 'sex-linked', 'genotype', 'monohybrid', 'dna'],
    'Biotechnology': ['biotechnology', 'genetic engineering', 'cloning', 'tissue culture', 'gmo', 'fermentation'],
    'Theories of evolution': ['evolution', 'lamarck', 'darwin', 'natural selection', 'origin of life', 'theories of evolution'],
    'Evidence of evolution': ['evidence of evolution', 'fossils', 'fossil', 'homologous', 'analogous', 'vestigial'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
