"""Ready-made Geography notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/geography.json). Each topic's notes are written in the
geo_*.py modules (N = {topic: body}), checked against the question bank's
real past questions."""
from utils.ready_notes import geo_practical, geo_earth, geo_climate, geo_env, geo_human, geo_regional
from utils.ready_notes.compose import compose

VERSION = '2'

_PARTS = {}
for _m in (geo_practical, geo_earth, geo_climate, geo_env, geo_human, geo_regional):
    _PARTS.update(_m.N)

# memory lines (mnemonics, phrases) at the end of the section they help recall,
# then real past questions worked step by step (in the notes) and answered in
# seconds (in Shortcuts), from the question bank
from utils.ready_notes import geo_mn as _mn, geo_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_facts as _add_mn, add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _mn.MN.items():
    _PARTS[_part] = _add_mn(_PARTS[_part], _adds, _TRICKS)
_add_pq(_PARTS, _pq.PQ, _TRICKS)
SHORTCUTS = _with({}, _pq.FAST, _pq.NEW)

_TOPICS = [
    'Maps', 'Scale and Measurement', 'Map Reading and Interpretation', 'Interpretation of Statistical Data',
    'Elementary Surveying', 'Geographic Information System (GIS)',
    'The Earth as a Planet', "The Earth's Crust", 'Volcanism and Earthquakes', 'Denudation Processes in the Tropics',
    'Water Bodies', 'Weather and Climate', 'Vegetation', 'Soils',
    'Environmental Resources', 'Environmental Interaction', 'Environmental Hazards', 'Environmental Conservation',
    'Population', 'Settlement', 'Selected Economic Activities',
    'Broad Outline of Nigeria', 'Economic and Human Geography of Nigeria', 'ECOWAS']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Maps': ['maps', 'map', 'types of maps', 'map work', 'mapwork', 'practical geography', 'map projection',
             'map projections', 'topographical maps', 'atlas maps', 'cartography'],
    'Scale and Measurement': ['scale and measurement', 'scale', 'scales', 'map scale', 'map scales',
                              'measurement of distance', 'measuring distance', 'measurement of area',
                              'representative fraction', 'linear scale', 'statement scale'],
    'Map Reading and Interpretation': ['map reading and interpretation', 'map reading', 'map interpretation',
                                       'relief representation', 'contours', 'contour lines', 'gradient',
                                       'intervisibility', 'cross section', 'cross sections', 'bearing', 'bearings',
                                       'direction', 'grid reference', 'grid references', 'conventional signs',
                                       'topographic map interpretation'],
    'Interpretation of Statistical Data': ['interpretation of statistical data', 'statistical data',
                                           'statistical maps', 'statistical diagrams', 'graphs', 'bar graphs',
                                           'pie chart', 'pie charts', 'choropleth', 'isopleth', 'isopleths',
                                           'dot maps', 'flow maps', 'charts and graphs', 'statistics'],
    'Elementary Surveying': ['elementary surveying', 'surveying', 'survey', 'chain survey', 'chain surveying',
                             'prismatic compass', 'plane table', 'plane table survey', 'open traverse',
                             'compass survey', 'levelling'],
    'Geographic Information System (GIS)': ['geographic information system', 'geographic information systems',
                                            'gis', 'remote sensing', 'gps', 'global positioning system',
                                            'aerial photographs', 'satellite imagery'],
    'The Earth as a Planet': ['the earth as a planet', 'earth as a planet', 'the earth', 'solar system',
                              'the solar system', 'planets', 'rotation', 'revolution', 'rotation and revolution',
                              'latitude', 'latitudes', 'longitude', 'longitudes', 'latitude and longitude',
                              'time zones', 'local time', 'international date line', 'seasons', 'eclipse',
                              'eclipses', 'shape of the earth', 'equinox', 'solstice', 'universe',
                              'physical geography'],
    "The Earth's Crust": ["the earth's crust", 'earths crust', 'earth crust', 'structure of the earth',
                          'rocks', 'types of rocks', 'igneous rocks', 'sedimentary rocks', 'metamorphic rocks',
                          'earth movements', 'folding', 'faulting', 'plate tectonics', 'continental drift',
                          'mountains', 'landforms', 'rock cycle', 'tectonic forces', 'rift valley'],
    'Volcanism and Earthquakes': ['volcanism and earthquakes', 'volcanism', 'vulcanicity', 'volcanoes', 'volcano',
                                  'volcanic landforms', 'earthquakes', 'earthquake', 'intrusive landforms',
                                  'extrusive landforms', 'seismology'],
    'Denudation Processes in the Tropics': ['denudation processes in the tropics', 'denudation', 'weathering',
                                            'mass wasting', 'mass movement', 'erosion', 'running water',
                                            'work of rivers', 'river', 'rivers', 'wind action', 'work of wind',
                                            'desert landforms', 'arid landforms', 'coastal landforms', 'waves',
                                            'karst', 'limestone landforms', 'glaciation', 'work of ice',
                                            'underground water', 'landforms of the tropics', 'deposition'],
    'Water Bodies': ['water bodies', 'oceans', 'oceans and seas', 'ocean currents', 'currents', 'tides',
                     'lakes', 'hydrosphere', 'hydrological cycle', 'water cycle', 'salinity', 'ocean floor',
                     'drainage', 'drainage patterns'],
    'Weather and Climate': ['weather and climate', 'weather', 'climate', 'climatology', 'elements of weather',
                            'elements of climate', 'atmosphere', 'rainfall', 'temperature', 'pressure and winds',
                            'winds', 'humidity', 'clouds', 'air masses', 'climate classification',
                            'climatic regions', 'weather instruments', 'weather station', 'climate change',
                            'global warming', 'climatic types'],
    'Vegetation': ['vegetation', 'natural vegetation', 'vegetation belts', 'vegetation zones', 'forests',
                   'rainforest', 'tropical rainforest', 'savanna', 'savannah', 'grasslands', 'biomes',
                   'vegetation of nigeria', 'world vegetation'],
    'Soils': ['soils', 'soil', 'soil formation', 'soil profile', 'soil types', 'soil erosion',
              'soil conservation', 'tropical soils', 'pedology'],
    'Environmental Resources': ['environmental resources', 'resources', 'natural resources', 'mineral resources',
                                'minerals', 'energy resources', 'water resources', 'forest resources',
                                'renewable resources', 'non renewable resources'],
    'Environmental Interaction': ['environmental interaction', 'ecosystem', 'ecosystems', 'ecology',
                                  'man and environment', 'human environment interaction', 'food chain',
                                  'environmental balance', 'biosphere', 'land degradation'],
    'Environmental Hazards': ['environmental hazards', 'hazards', 'natural hazards', 'disasters',
                              'natural disasters', 'pollution', 'desertification', 'drought', 'floods',
                              'flooding', 'gully erosion', 'ozone depletion', 'environmental problems'],
    'Environmental Conservation': ['environmental conservation', 'conservation', 'conservation of resources',
                                   'environmental protection', 'environmental management', 'afforestation',
                                   'reforestation', 'sustainable development', 'game reserves',
                                   'national parks', 'wildlife conservation'],
    'Population': ['population', 'world population', 'population distribution', 'population density',
                   'population growth', 'migration', 'census', 'population structure', 'population pyramid',
                   'human geography', 'demography'],
    'Settlement': ['settlement', 'settlements', 'rural settlement', 'rural settlements', 'urban settlement',
                   'urban settlements', 'urbanization', 'urbanisation', 'settlement patterns',
                   'functions of settlements', 'towns and cities'],
    'Selected Economic Activities': ['selected economic activities', 'economic activities', 'agriculture',
                                     'farming', 'agricultural systems', 'fishing', 'lumbering', 'mining',
                                     'manufacturing', 'manufacturing industry', 'industry', 'industries',
                                     'transport', 'transportation', 'transport and communication',
                                     'communication', 'trade', 'world trade', 'international trade', 'tourism',
                                     'economic geography'],
    'Broad Outline of Nigeria': ['broad outline of nigeria', 'nigeria', 'geography of nigeria',
                                 'location of nigeria', 'relief of nigeria', 'drainage of nigeria',
                                 'climate of nigeria', 'vegetation of nigeria', 'physical setting of nigeria',
                                 'regional geography of nigeria', 'regional geography', 'physical geography of nigeria'],
    'Economic and Human Geography of Nigeria': ['economic and human geography of nigeria',
                                                'economic geography of nigeria', 'human geography of nigeria',
                                                'agriculture in nigeria', 'industries in nigeria',
                                                'minerals of nigeria', 'mineral resources of nigeria',
                                                'population of nigeria', 'transport in nigeria',
                                                'trade in nigeria', 'power in nigeria', 'tourism in nigeria'],
    'ECOWAS': ['ecowas', 'economic community of west african states', 'west africa', 'regional cooperation',
               'regional geography of west africa', 'regional integration'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
