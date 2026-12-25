"""Ready-made History notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/history.json). Each topic's notes are written in the
hist_*.py modules (N = {topic: body}), checked against the question bank's
real past questions."""
from utils.ready_notes import hist_africa, hist_colonial, hist_early, hist_indep
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (hist_early, hist_colonial, hist_indep, hist_africa):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.hist_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

_TOPICS = [
    # Part I - the Nigeria area up to 1800
    'Land and Peoples of the Nigeria Area', 'Early Centres of Civilization',
    'Origins and Formation of States in the Nigeria Area', 'Economic Activities and Growth of States',
    'External Influences',
    # 1800-1900
    'The Sokoto Caliphate', 'Kanem-Borno', 'Yorubaland', 'Benin', 'Nupe', 'Igbo', 'Efik',
    'European Penetration and Impact', 'British Conquest of the Nigeria Area',
    # 1900-1960
    'The Establishment of Colonial Rule up to 1914', 'The Amalgamation of 1914',
    'Colonial Administration After the Amalgamation', 'The Colonial Economy',
    'Social Development under Colonial Rule', 'Constitutional Developments, Nationalism and Independence',
    # since independence
    'The Politics of the First Republic and Military Intervention', 'The Nigerian Civil War',
    'The Gowon Regime', 'Murtala/Obasanjo Regime', 'The Second Republic', 'The Buhari Regime',
    'The Babangida Regime', 'The Interim National Government (ING)', 'The Abacha Regime',
    'Transition to the Fourth Republic', 'Nigeria in International Organizations',
    # Part II - Africa
    'Islamic Reform Movements and State Building in West Africa',
    'Sierra Leone, Liberia and Christian Missionary Activities in West Africa',
    'Egypt under Mohammed Ali and Khedive Ismail', 'Ethiopia in the 19th Century', 'The Mfecane',
    'The Great Trek', 'The New Imperialism and European Occupation of Africa',
    'Patterns of Colonial Rule in Africa', 'The Politics of Decolonization', 'Apartheid in South Africa',
    'Problems of Nation-Building in Africa']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Land and Peoples of the Nigeria Area': [
        'land and peoples of the nigeria area', 'land and peoples', 'peoples of nigeria', 'geographical zones',
        'nigeria area', 'physical features', 'vegetation zones', 'environment and people',
        'inter group relations', 'intergroup relations'],
    'Early Centres of Civilization': [
        'early centres of civilization', 'early centres of civilisation', 'early civilization', 'early civilisation',
        'nok', 'nok culture', 'igbo ukwu', 'iwo eleru', 'daima', 'archaeology', 'prehistory', 'stone age',
        'iron age', 'sources of history', 'historiography', 'oral tradition', 'monuments'],
    'Origins and Formation of States in the Nigeria Area': [
        'origins and formation of states', 'formation of states', 'origin of states', 'state formation',
        'hausa states', 'hausa bakwai', 'bayajidda', 'jukun', 'kwararafa', 'igala', 'tiv', 'idoma', 'ebira',
        'ijo', 'itsekiri', 'urhobo', 'oduduwa', 'ibibio', 'pre colonial states', 'pre colonial nigeria',
        'pre colonial administration', 'central sudan', 'niger benue valley', 'forest belt', 'niger delta states'],
    'Economic Activities and Growth of States': [
        'economic activities and growth of states', 'economic activities', 'growth of states',
        'pre colonial economy', 'trade routes', 'local industries', 'iron smelting', 'salt making',
        'pre colonial trade'],
    'External Influences': [
        'external influences', 'trans saharan trade', 'trans-saharan trade', 'spread of islam',
        'islam in nigeria', 'trans atlantic slave trade', 'trans-atlantic slave trade', 'slave trade',
        'arabs', 'tuaregs', 'north africans'],
    'The Sokoto Caliphate': [
        'sokoto caliphate', 'sokoto jihad', 'sokoto', 'jihad', 'fulani jihad', 'usman dan fodio',
        'uthman dan fodio', 'emirate system', 'emirates', 'caliphate'],
    'Kanem-Borno': [
        'kanem borno', 'kanem-borno', 'kanem bornu', 'borno', 'bornu', 'kanem', 'saifawa', 'el kanemi',
        'al kanemi', 'shehus', 'rabeh', 'rabih', 'mai idris alooma'],
    'Yorubaland': [
        'yorubaland', 'yoruba', 'oyo', 'old oyo', 'oyo empire', 'yoruba wars', 'yoruba civil wars',
        'kiriji', 'ekitiparapo', 'ibadan', 'ijaye', 'abeokuta', 'egba', 'treaty of 1886', 'alaafin'],
    'Benin': ['benin', 'benin kingdom', 'benin empire', 'oba of benin', 'edo', 'ovonramwen', 'benin massacre'],
    'Nupe': ['nupe', 'nupe kingdom', 'nupe imperialism', 'bida', 'tsoede', 'etsu nupe'],
    'Igbo': ['igbo', 'igboland', 'igbo society', 'aro', 'arochukwu', 'long juju', 'umunna', 'ozo title',
             'acephalous societies'],
    'Efik': ['efik', 'calabar', 'old calabar', 'ekpe', 'ekpe society', 'house system', 'efik kingdom'],
    'European Penetration and Impact': [
        'european penetration and impact', 'european penetration', 'european exploration', 'exploration',
        'explorers', 'mungo park', 'lander brothers', 'abolition of the slave trade', 'suppression of slave trade',
        'legitimate trade', 'palm oil trade', 'consular authority', 'consuls', 'missionary activities',
        'christian missions', 'missionaries', 'trading companies', 'royal niger company', 'jaja of opobo',
        'nana of itsekiri'],
    'British Conquest of the Nigeria Area': [
        'british conquest of the nigeria area', 'british conquest', 'conquest of nigeria', 'british occupation',
        'resistance to british', 'annexation of lagos', 'bombardment of lagos', 'conquest'],
    'The Establishment of Colonial Rule up to 1914': [
        'establishment of colonial rule', 'colonial rule up to 1914', 'pacification', 'ekumeku', 'satiru',
        'protectorates', 'protectorate of northern nigeria', 'protectorate of southern nigeria',
        'colonial conquest'],
    'The Amalgamation of 1914': ['amalgamation of 1914', 'amalgamation', '1914 amalgamation', 'lugard'],
    'Colonial Administration After the Amalgamation': [
        'colonial administration after the amalgamation', 'colonial administration', 'indirect rule',
        'native authority', 'native authorities', 'warrant chiefs', 'legislative council', 'executive council',
        'aba womens war', 'aba riot', 'aba women riot', 'egba uprising', 'resistance to colonial rule',
        'colonial government'],
    'The Colonial Economy': [
        'colonial economy', 'colonial economic policies', 'cash crops', 'forced labour', 'taxation',
        'colonial taxation', 'marketing boards', 'colonial currency', 'railways', 'colonial infrastructure',
        'mining', 'expatriate firms'],
    'Social Development under Colonial Rule': [
        'social development under colonial rule', 'social development', 'colonial education', 'western education',
        'urbanization', 'urbanisation', 'colonial health', 'social changes', 'social services'],
    'Constitutional Developments, Nationalism and Independence': [
        'constitutional developments', 'constitutional development', 'nationalism and independence',
        'nationalism', 'nationalist movement', 'nationalist movements', 'nigerian nationalism',
        'independence', 'nigerian independence', 'clifford constitution', 'richards constitution',
        'macpherson constitution', 'lyttleton constitution', 'lyttelton constitution', 'political parties',
        'nigerian youth movement', 'nncamp', 'nncn', 'ncnc', 'action group', 'npc', 'constitutional conferences',
        'press and nationalism', 'decolonization of nigeria', 'road to independence', 'colonial constitutions'],
    'The Politics of the First Republic and Military Intervention': [
        'politics of the first republic', 'first republic', 'military intervention', 'military rule',
        'military coups', 'coup', 'coups', '1966 coup', 'ironsi', 'ironsi regime', 'census crisis',
        'action group crisis', 'western region crisis', '1964 election', 'mid west region', 'republican constitution',
        '1963 constitution', 'military in politics'],
    'The Nigerian Civil War': [
        'nigerian civil war', 'civil war', 'biafra', 'nigeria biafra war', 'aburi', 'aburi accord'],
    'The Gowon Regime': ['gowon regime', 'gowon', 'yakubu gowon', 'twelve states', '12 states'],
    'Murtala/Obasanjo Regime': [
        'murtala obasanjo regime', 'murtala obasanjo', 'murtala', 'murtala mohammed', 'obasanjo regime',
        'obasanjo', 'operation feed the nation', 'local government reform', '1976 local government reform',
        'festac', 'land use decree', '1979 constitution', 'universal primary education'],
    'The Second Republic': ['second republic', 'shagari', 'shehu shagari', 'presidential system', 'fedeco',
                            'npn', 'upn', 'npp', 'gnpp', 'prp'],
    'The Buhari Regime': ['buhari regime', 'buhari', 'buhari idiagbon', 'war against indiscipline', 'wai'],
    'The Babangida Regime': ['babangida regime', 'babangida', 'ibb', 'structural adjustment programme', 'sap',
                             'june 12', 'june 12 1993', 'annulment', 'sdp and nrc', 'two party system'],
    'The Interim National Government (ING)': [
        'interim national government', 'interim national government ing', 'ing', 'shonekan',
        'ernest shonekan', 'interim government'],
    'The Abacha Regime': ['abacha regime', 'abacha', 'sani abacha', 'nadeco', 'ptf',
                          'petroleum trust fund', 'ken saro wiwa', 'saro wiwa'],
    'Transition to the Fourth Republic': [
        'transition to the fourth republic', 'fourth republic', 'abdulsalami', 'abdulsalami abubakar',
        'transition programme', 'return to civil rule', 'return to civilian rule', 'democratic transition',
        'democracy in nigeria', 'inec', '1999 constitution'],
    'Nigeria in International Organizations': [
        'nigeria in international organizations', 'nigeria in international organisations',
        'international organizations', 'international organisations', 'united nations', 'uno', 'un',
        'commonwealth', 'oau', 'organization of african unity', 'organisation of african unity', 'african union',
        'au', 'ecowas', 'ecomog', 'opec', 'league of nations', 'nigerian foreign policy', 'foreign policy',
        'pan africanism'],
    'Islamic Reform Movements and State Building in West Africa': [
        'islamic reform movements', 'islamic reform movements and state building in west africa',
        'jihads in west africa', 'west african jihads', 'state building in west africa', 'masina',
        'seku ahmadu', 'ahmad lobbo', 'al hajj umar', 'tukulor', 'tukulor empire', 'samori', 'samori toure',
        'samory toure', 'mandinka empire', 'mahdi', 'mahdiyya', 'mahdist', 'sudan', 'part ii west and north africa',
        'west and north africa'],
    'Sierra Leone, Liberia and Christian Missionary Activities in West Africa': [
        'sierra leone', 'liberia', 'sierra leone and liberia', 'freetown', 'monrovia',
        'christian missionary activities in west africa', 'missionary activities in west africa',
        'freed slaves', 'recaptives', 'fourah bay college', 'american colonization society'],
    'Egypt under Mohammed Ali and Khedive Ismail': [
        'egypt under mohammed ali and khedive ismail', 'egypt', 'mohammed ali', 'muhammad ali', 'khedive ismail',
        'khedive', 'suez canal', 'urabi', 'arabi pasha', 'mamluks', 'north africa'],
    'Ethiopia in the 19th Century': [
        'ethiopia in the 19th century', 'ethiopia', 'abyssinia', 'tewodros', 'theodore', 'menelik', 'menelik ii',
        'battle of adwa', 'adwa', 'yohannes', 'treaty of wuchale', 'horn of africa'],
    'The Mfecane': ['mfecane', 'the mfecane', 'difaqane', 'shaka', 'shaka zulu', 'zulu', 'zulu kingdom',
                    'ndebele', 'mzilikazi', 'moshoeshoe', 'nguni'],
    'The Great Trek': ['great trek', 'the great trek', 'boers', 'boer', 'voortrekkers', 'afrikaners',
                       'anglo boer war', 'boer war', 'boer republics', 'cape colony', 'south africa 19th century',
                       'southern africa'],
    'The New Imperialism and European Occupation of Africa': [
        'new imperialism', 'imperialism', 'european occupation of africa', 'scramble for africa',
        'partition of africa', 'berlin conference', 'colonization of africa', 'colonisation of africa',
        'african resistance', 'resistance to european occupation'],
    'Patterns of Colonial Rule in Africa': [
        'patterns of colonial rule in africa', 'patterns of colonial rule', 'colonial rule in africa',
        'colonial policies', 'assimilation', 'association', 'french colonial policy', 'british colonial policy',
        'portuguese colonial policy', 'belgian colonial policy', 'german colonial policy', 'paternalism',
        'colonialism'],
    'The Politics of Decolonization': [
        'politics of decolonization', 'politics of decolonisation', 'decolonization', 'decolonisation',
        'african nationalism', 'nationalism in africa', 'independence movements', 'independence of african states',
        'mau mau', 'liberation movements', 'pan african congress', 'atlantic charter'],
    'Apartheid in South Africa': [
        'apartheid in south africa', 'apartheid', 'south africa', 'anc', 'african national congress',
        'nelson mandela', 'mandela', 'sharpeville', 'soweto', 'bantustans', 'truth and reconciliation commission'],
    'Problems of Nation-Building in Africa': [
        'problems of nation building in africa', 'problems of nation-building in africa', 'nation building',
        'nation-building', 'problems of nation building', 'neo colonialism', 'neocolonialism',
        'boundary disputes', 'post independence africa', 'african crises', 'rwanda genocide', 'ogaden war',
        'part ii imperialism colonialism and problems of nation building in africa'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
