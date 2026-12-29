"""Ready-made Agricultural Science notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/agricultural_science.json). Each topic's notes are written
in the agr_*.py modules (N = {topic: body}), checked against the question
bank's real past questions."""
from utils.ready_notes import (agr_general, agr_general2, agr_soil, agr_crops, agr_crops2, agr_protect,
                               agr_animals, agr_animals2, agr_econ, agr_tech)
from utils.ready_notes.compose import compose

VERSION = '2'

_PARTS = {}
for _m in (agr_general, agr_general2, agr_soil, agr_crops, agr_crops2, agr_protect,
           agr_animals, agr_animals2, agr_econ, agr_tech):
    _PARTS.update(_m.N)

# memory lines (mnemonics, phrases) at the end of the section they help recall,
# then real past questions worked step by step (in the notes) and answered in
# seconds (in Shortcuts), from the question bank
from utils.ready_notes import agr_mn as _mn, agr_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_facts as _add_mn, add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _mn.MN.items():
    _PARTS[_part] = _add_mn(_PARTS[_part], _adds, _TRICKS)
_add_pq(_PARTS, _pq.PQ, _TRICKS)
SHORTCUTS = _with({}, _pq.FAST, _pq.NEW)

_TOPICS = [
    # General Agriculture
    'Meaning and Scope of Agriculture', 'Importance of Agriculture', 'Agricultural Ecology',
    'Agricultural Genetics', 'Farm Inputs', 'History of Agricultural Development in West Africa',
    'Roles of Government and NGOs in Agricultural Development',
    # Agronomy
    'Rocks and Soil Formation', 'Soil Water and Soil Conservation', 'Soil Fertility',
    'Land Preparation and Soil Tillage', 'Plant Forms and Functions', 'Growth, Development and Reproduction',
    'Plant Propagation Methods', 'Cropping Systems, Planting Patterns and Plant Densities', 'Crop Husbandry',
    'Pasture and Forage Crops', 'Floriculture', 'Weeds', 'Crop Diseases', 'Crop Pests',
    'Forest Management (Silviculture)',
    # Animal Production
    'Forms and Classification of Major Farm Animals in West Africa', 'General Terminologies in Animal Production',
    'Anatomy and Physiology of Farm Animals', 'Reproduction in Farm Animals', 'Animal Nutrition',
    'Livestock Management', 'Animal Health', 'Fisheries and Wildlife', 'Bee-keeping (Apiculture)',
    # Agricultural Economics and Extension
    'Factors of Agricultural Production', 'Basic Economic Principles', 'Labour Management', 'Farm Management',
    'Marketing of Agricultural Produce', 'Agricultural Extension',
    # Agricultural Technology
    'Farm Surveying and Farmstead Planning', 'Simple Farm Tools', 'Farm Machinery and Implements',
    'Mechanization and Sources of Farm Power', 'Processing and Storage', 'Introduction to Biotechnology',
    'Application of ICT in Agriculture', 'Introduction to Agricultural Research and Statistics']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic; the
# question bank's broad names ('Agronomy', 'Animal Production', ...) go to the
# topic that opens that part of the syllabus
KEYWORDS = {
    'Meaning and Scope of Agriculture': ['meaning and scope of agriculture', 'meaning of agriculture',
                                         'definition of agriculture', 'scope of agriculture',
                                         'branches of agriculture', 'types of agriculture',
                                         'subsistence agriculture', 'commercial agriculture',
                                         'subsistence and commercial agriculture', 'introduction to agriculture',
                                         'general agriculture', 'problems of agriculture'],
    'Importance of Agriculture': ['importance of agriculture', 'roles of agriculture',
                                  'agriculture and industry', 'contributions of agriculture',
                                  'agriculture and national development'],
    'Agricultural Ecology': ['agricultural ecology', 'agro ecology', 'agroecology', 'ecology',
                             'agricultural ecology & soil', 'agricultural ecology and soil',
                             'factors affecting agricultural production', 'climatic factors',
                             'biotic factors', 'environmental factors', 'vegetation zones',
                             'ecosystem', 'agro-ecosystem'],
    'Agricultural Genetics': ['agricultural genetics', 'genetics', 'heredity', 'crop improvement',
                              'animal improvement', 'plant breeding', 'animal breeding', 'mendelian genetics',
                              'inbreeding', 'cross breeding', 'crossbreeding', 'hybridization', 'selection'],
    'Farm Inputs': ['farm inputs', 'agricultural inputs', 'inputs', 'agrochemicals', 'planting materials',
                    'fertilizers', 'fertilisers', 'fertilizer'],
    'History of Agricultural Development in West Africa': ['history of agricultural development',
                                                           'agricultural development', 'agricultural programmes',
                                                           'operation feed the nation', 'green revolution',
                                                           'farm settlement', 'farm settlements',
                                                           'shifting cultivation', 'bush fallowing',
                                                           'problems of agricultural development'],
    'Roles of Government and NGOs in Agricultural Development': ['roles of government',
                                                                 'role of government in agriculture',
                                                                 'government and agriculture', 'ngos',
                                                                 'non governmental organisations',
                                                                 'non-governmental organizations',
                                                                 'agricultural laws', 'agricultural policies',
                                                                 'land use act', 'agricultural finance',
                                                                 'subsidies'],
    'Rocks and Soil Formation': ['rocks and soil formation', 'soil formation', 'rocks', 'weathering',
                                 'soil profile', 'soil texture', 'soil structure', 'soil properties',
                                 'physical properties of soil', 'chemical properties of soil', 'soil ph',
                                 'soil', 'soils', 'soil science', 'types of soil'],
    'Soil Water and Soil Conservation': ['soil water and soil conservation', 'soil water', 'soil conservation',
                                         'irrigation', 'drainage', 'soil erosion', 'erosion',
                                         'irrigation and drainage', 'leaching'],
    'Soil Fertility': ['soil fertility', 'plant nutrients', 'nutrient elements', 'macronutrients',
                       'micronutrients', 'nitrogen cycle', 'carbon cycle', 'nutrient cycles', 'manures',
                       'organic manure', 'soil organisms', 'deficiency symptoms', 'maintenance of soil fertility'],
    'Land Preparation and Soil Tillage': ['land preparation and soil tillage', 'land preparation', 'tillage',
                                          'soil tillage', 'land clearing', 'pre-planting operations',
                                          'seedbed preparation', 'minimum tillage'],
    'Plant Forms and Functions': ['plant forms and functions', 'plant forms', 'classification of crops',
                                  'crop classification', 'monocots and dicots', 'parts of a plant',
                                  'plant structure', 'photosynthesis', 'plant physiology'],
    'Growth, Development and Reproduction': ['growth development and reproduction', 'plant growth',
                                             'germination', 'pollination', 'fertilization in plants',
                                             'photoperiodism', 'plant reproduction', 'seed dormancy',
                                             'flowering'],
    'Plant Propagation Methods': ['plant propagation methods', 'plant propagation', 'propagation',
                                  'vegetative propagation', 'sexual propagation', 'nursery', 'nursery practice',
                                  'budding', 'grafting', 'layering', 'seed rate'],
    'Cropping Systems, Planting Patterns and Plant Densities': ['cropping systems', 'planting patterns',
                                                               'plant densities', 'plant population',
                                                               'crop rotation', 'mixed cropping',
                                                               'monocropping', 'intercropping', 'spacing',
                                                               'ley farming'],
    'Crop Husbandry': ['crop husbandry', 'crop production', 'cultural practices', 'post-planting operations',
                       'agronomy', 'cereals', 'legumes', 'tuber crops', 'root and tuber crops', 'tree crops',
                       'cash crops', 'food crops', 'vegetables', 'fibre crops', 'oil crops', 'maize production',
                       'yam production', 'cassava production', 'cocoa production', 'botanical names'],
    'Pasture and Forage Crops': ['pasture and forage crops', 'pasture', 'pastures', 'forage crops', 'forage',
                                 'rangeland', 'range management', 'grazing', 'grazing systems', 'hay and silage',
                                 'pasture management'],
    'Floriculture': ['floriculture', 'ornamental plants', 'ornamentals', 'flowers', 'landscaping', 'lawns',
                     'hedges', 'horticulture'],
    'Weeds': ['weeds', 'weed', 'weed control', 'weed management', 'parasitic weeds', 'herbicides'],
    'Crop Diseases': ['crop diseases', 'plant diseases', 'diseases of crops', 'crop disease',
                      'viral diseases of crops', 'fungal diseases', 'pathogens', 'crop protection'],
    'Crop Pests': ['crop pests', 'pests of crops', 'insect pests', 'pests', 'pest control',
                   'integrated pest management', 'storage pests', 'entomology'],
    'Forest Management (Silviculture)': ['forest management', 'silviculture', 'forestry', 'forests',
                                         'agroforestry', 'taungya', 'deforestation', 'afforestation',
                                         'forest conservation', 'forest products'],
    'Forms and Classification of Major Farm Animals in West Africa': ['forms and classification of farm animals',
                                                                      'classification of farm animals',
                                                                      'farm animals', 'breeds of farm animals',
                                                                      'breeds of cattle', 'livestock breeds',
                                                                      'animal production', 'animal science',
                                                                      'ruminants', 'types of farm animals'],
    'General Terminologies in Animal Production': ['general terminologies in animal production',
                                                   'terminologies in animal production', 'animal terminologies',
                                                   'terms in animal production', 'livestock terminology',
                                                   'animal husbandry terms', 'culling', 'castration'],
    'Anatomy and Physiology of Farm Animals': ['anatomy and physiology of farm animals', 'anatomy and physiology',
                                               'animal anatomy', 'animal physiology', 'digestive system',
                                               'digestive system of farm animals', 'ruminant stomach',
                                               'reproductive system'],
    'Reproduction in Farm Animals': ['reproduction in farm animals', 'animal reproduction', 'oestrus',
                                     'oestrous cycle', 'gestation', 'gestation period', 'artificial insemination',
                                     'incubation', 'hormones of reproduction', 'parturition'],
    'Animal Nutrition': ['animal nutrition', 'livestock nutrition', 'feeds and feeding', 'animal feeds',
                         'livestock feeds', 'rations', 'feed nutrients', 'nutritional deficiency',
                         'feed conversion'],
    'Livestock Management': ['livestock management', 'management of farm animals', 'animal management',
                             'poultry management', 'poultry production', 'pig production', 'cattle production',
                             'rabbit production', 'housing of farm animals', 'brooding',
                             'systems of livestock management', 'livestock production'],
    'Animal Health': ['animal health', 'livestock diseases', 'diseases of farm animals', 'animal diseases',
                      'parasites of farm animals', 'parasites', 'ectoparasites', 'endoparasites',
                      'disease control in animals', 'animal hygiene', 'vaccination'],
    'Fisheries and Wildlife': ['fisheries and wildlife', 'fisheries', 'fish farming', 'aquaculture',
                               'fish pond', 'fish ponds', 'wildlife', 'wildlife conservation', 'game reserves',
                               'fish preservation'],
    'Bee-keeping (Apiculture)': ['bee-keeping', 'bee keeping', 'beekeeping', 'apiculture', 'honey bees',
                                 'honeybees', 'bees'],
    'Factors of Agricultural Production': ['factors of agricultural production', 'factors of production',
                                           'land tenure', 'land tenure system', 'land tenure systems',
                                           'land', 'capital', 'entrepreneurship', 'agricultural economics',
                                           'land availability'],
    'Basic Economic Principles': ['basic economic principles', 'economic principles', 'demand and supply',
                                  'demand', 'supply', 'elasticity', 'law of diminishing returns',
                                  'diminishing returns', 'production function', 'cost concepts',
                                  'opportunity cost'],
    'Labour Management': ['labour management', 'labor management', 'farm labour', 'farm labor', 'labour',
                          'types of labour'],
    'Farm Management': ['farm management', 'farm records', 'farm records and accounts', 'farm accounts',
                        'book keeping', 'depreciation', 'farm credit', 'agricultural credit',
                        'agricultural insurance', 'risk management', 'farm planning'],
    'Marketing of Agricultural Produce': ['marketing of agricultural produce', 'agricultural marketing',
                                          'marketing', 'marketing channels', 'marketing functions',
                                          'middlemen', 'commodity boards'],
    'Agricultural Extension': ['agricultural extension', 'extension', 'extension services',
                               'extension methods', 'extension teaching methods', 'adoption of innovations',
                               'agricultural education', 'cooperatives', 'co-operatives'],
    'Farm Surveying and Farmstead Planning': ['farm surveying and farmstead planning', 'farm surveying',
                                              'surveying', 'farmstead planning', 'farmstead', 'farm layout',
                                              'survey equipment'],
    'Simple Farm Tools': ['simple farm tools', 'farm tools', 'hand tools', 'tools',
                          'care of farm tools', 'maintenance of farm tools'],
    'Farm Machinery and Implements': ['farm machinery and implements', 'farm machinery', 'farm implements',
                                      'implements', 'tractor', 'tractors', 'agricultural technology',
                                      'maintenance of farm machinery', 'ploughs'],
    'Mechanization and Sources of Farm Power': ['mechanization and sources of farm power', 'mechanization',
                                                'mechanisation', 'farm mechanization', 'farm mechanisation',
                                                'sources of farm power', 'farm power', 'power on the farm'],
    'Processing and Storage': ['processing and storage', 'processing', 'storage', 'crop processing',
                               'crop storage', 'storage of farm produce', 'preservation', 'food preservation',
                               'post harvest', 'post-harvest'],
    'Introduction to Biotechnology': ['introduction to biotechnology', 'biotechnology',
                                      'agricultural biotechnology', 'genetic engineering', 'tissue culture',
                                      'gmo', 'genetically modified organisms'],
    'Application of ICT in Agriculture': ['application of ict in agriculture', 'ict in agriculture', 'ict',
                                          'information and communication technology', 'computers in agriculture',
                                          'precision agriculture'],
    'Introduction to Agricultural Research and Statistics': ['introduction to agricultural research and statistics',
                                                             'agricultural research', 'research',
                                                             'agricultural statistics', 'statistics',
                                                             'research institutes', 'experimental design',
                                                             'scientific method'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
