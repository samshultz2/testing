"""Ready-made Government notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/government.json). Each topic's notes are written in the
gov_*.py modules (N = {topic: body})."""
from utils.ready_notes import gov_basics, gov_basics2, gov_nigeria, gov_nigeria2, gov_foreign
from utils.ready_notes.compose import compose

VERSION = '3'

_PARTS = {}
for _m in (gov_basics, gov_basics2, gov_nigeria, gov_nigeria2, gov_foreign):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.gov_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

# real past questions, worked step by step (into the notes) and in seconds (Shortcuts tab)
from utils.ready_notes import gov_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
_add_pq(_PARTS, _pq.PQ, _TRICKS)

_TOPICS = [
    'Definition and Scope of Government', 'Basic Concepts of Government', 'Forms of Government',
    'Arms of Government', 'Structures of Governance', 'Systems of Governance', 'Political Ideologies',
    'Constitution', 'Principles of Democratic Government', 'Processes of Legislation', 'Citizenship',
    'The Electoral Process', 'Political Parties and Party Systems', 'Pressure Groups', 'Public Opinion',
    'The Civil Service / Public Service', 'Pre-Colonial Polities', 'Imperialist Penetration',
    'Process of Decolonization', 'Constitutional Development in Nigeria', 'Post-Independence Constitutions',
    'Institutions of Government in Post-Independence Nigeria',
    'Public Commissions Established by the 1979 and Subsequent Constitutions',
    'Political Parties and Party Politics in Post-Independence Nigeria',
    'The Structure and Workings of Nigerian Federalism', 'Public Corporations and Parastatals',
    'Local Government', 'The Military in Nigerian Politics', 'Foreign Policy', "Nigeria's Foreign Policy",
    "Nigeria's Relations with African Countries", 'Nigeria in International Organizations',
    'International Organizations']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Definition and Scope of Government': ['definition of government', 'meaning of government', 'scope of government',
                                           'government as an institution', 'government as a process',
                                           'introduction to government', 'functions of government',
                                           'government as an academic discipline', 'meaning and scope'],
    'Basic Concepts of Government': ['basic concepts', 'authority', 'influence', 'legitimacy',
                                     'sovereignty', 'state', 'nation', 'nation state', 'society',
                                     'political socialization', 'political socialisation', 'political participation',
                                     'political culture', 'power and authority', 'concepts of government',
                                     'political apathy'],
    'Forms of Government': ['forms of government', 'monarchy', 'aristocracy', 'oligarchy', 'autocracy',
                            'republicanism', 'republic', 'democracy', 'types of government', 'dictatorship',
                            'theocracy', 'plutocracy', 'gerontocracy', 'direct democracy'],
    'Arms of Government': ['arms of government', 'organs of government', 'legislature', 'executive', 'judiciary',
                           'independence of the judiciary', 'bicameral', 'unicameral', 'judicial review',
                           'the legislature', 'the executive', 'the judiciary'],
    'Structures of Governance': ['structures of governance', 'structure of government', 'unitary',
                                 'unitary system', 'unitary government', 'federal system', 'federalism',
                                 'confederal', 'confederation', 'confederal system', 'federal government'],
    'Systems of Governance': ['systems of governance', 'systems of government', 'presidential system',
                              'parliamentary system', 'cabinet system', 'presidential and parliamentary',
                              'monarchical system', 'presidential', 'parliamentary'],
    'Political Ideologies': ['political ideologies', 'political ideology', 'ideologies', 'ideology', 'communalism',
                             'feudalism', 'capitalism', 'socialism', 'communism', 'totalitarianism', 'fascism',
                             'nazism', 'liberalism', 'marxism'],
    'Constitution': ['constitution', 'constitutions', 'types of constitution', 'sources of constitution',
                     'written constitution', 'unwritten constitution', 'rigid constitution', 'flexible constitution',
                     'features of constitution', 'constitutionalism'],
    'Principles of Democratic Government': ['principles of democratic government', 'rule of law',
                                            'separation of powers', 'checks and balances',
                                            'collective responsibility', 'ministerial responsibility',
                                            'representative government', 'centralization', 'decentralization',
                                            'centralisation', 'decentralisation', 'ethics and accountability',
                                            'fundamental human rights', 'human rights', 'democratic principles',
                                            'devolution', 'deconcentration'],
    'Processes of Legislation': ['processes of legislation', 'legislation', 'law making', 'law making process',
                                 'stages of a bill', 'how a bill becomes law', 'delegated legislation', 'decrees',
                                 'edicts', 'bye laws', 'legislative process', 'legislative enactments'],
    'Citizenship': ['citizenship', 'citizen', 'citizens', 'rights and duties', 'rights of citizens',
                    'duties of citizens', 'naturalization', 'naturalisation', 'dual citizenship',
                    'acquisition of citizenship', 'obligations of citizens', 'rights and obligations'],
    'The Electoral Process': ['electoral process', 'elections', 'election', 'suffrage', 'franchise',
                              'electoral system', 'electoral systems', 'electoral commission', 'inec', 'voting',
                              'free and fair election', 'proportional representation', 'referendum',
                              'plebiscite', 'by election', 'primary election', 'universal adult suffrage'],
    'Political Parties and Party Systems': ['political parties', 'political party', 'party systems', 'party system',
                                            'one party system', 'two party system', 'multi party system',
                                            'functions of political parties', 'organization of political parties'],
    'Pressure Groups': ['pressure groups', 'pressure group', 'interest groups', 'interest group', 'lobbying',
                        'trade unions', 'promotional groups'],
    'Public Opinion': ['public opinion', 'opinion polls', 'mass media', 'formation of public opinion',
                       'measurement of public opinion', 'propaganda'],
    'The Civil Service / Public Service': ['civil service', 'public service', 'civil servants', 'public servants',
                                           'bureaucracy', 'civil service commission', 'civil service reforms',
                                           'public administration'],
    'Pre-Colonial Polities': ['pre colonial', 'precolonial', 'pre colonial polities', 'pre colonial administration',
                              'pre colonial political systems', 'hausa fulani', 'hausa fulani political system',
                              'emirate system', 'yoruba political system', 'igbo political system',
                              'tiv political system', 'traditional political systems', 'oyo empire',
                              'traditional political institutions', 'emirate', 'acephalous'],
    'Imperialist Penetration': ['imperialist penetration', 'colonialism', 'colonial rule', 'colonial administration',
                                'indirect rule', 'direct rule', 'assimilation', 'british colonial',
                                'french colonial', 'british colonial administration', 'french colonial policy',
                                'amalgamation', 'royal niger company', 'crown colony', 'protectorate',
                                'impact of colonial rule', 'imperialism', 'colonization', 'colonisation'],
    'Process of Decolonization': ['decolonization', 'decolonisation', 'nationalism', 'nationalist movements',
                                  'nationalist movement', 'nationalists', 'nationalist leaders', 'independence',
                                  'struggle for independence', 'rise of nationalism', 'pan africanism',
                                  'nationalist parties'],
    'Constitutional Development in Nigeria': ['constitutional development', 'constitutional development in nigeria',
                                              'colonial constitutions', 'clifford constitution',
                                              'richards constitution', 'macpherson constitution',
                                              'lyttleton constitution', 'lyttelton constitution',
                                              'independence constitution', '1960 constitution',
                                              'pre independence constitutions'],
    'Post-Independence Constitutions': ['post independence constitutions', 'post independence constitution',
                                        '1963 constitution', '1979 constitution', '1989 constitution',
                                        '1999 constitution', 'republican constitution'],
    'Institutions of Government in Post-Independence Nigeria': [
        'institutions of government', 'national assembly', 'nigerian legislature', 'nigerian judiciary',
        'nigerian executive', 'supreme court', 'senate', 'house of representatives', 'arms of government in nigeria',
        'courts in nigeria'],
    'Public Commissions Established by the 1979 and Subsequent Constitutions': [
        'public commissions', 'commissions', 'efcc', 'icpc', 'public complaints commission', 'ombudsman',
        'national boundary commission', 'code of conduct bureau', 'federal character commission',
        'anti corruption agencies', 'federal executive bodies'],
    'Political Parties and Party Politics in Post-Independence Nigeria': [
        'party politics', 'political parties in nigeria', 'first republic', 'second republic', 'third republic',
        'fourth republic', 'nigerian political parties', 'party politics in nigeria', 'june 12'],
    'The Structure and Workings of Nigerian Federalism': [
        'nigerian federalism', 'federalism in nigeria', 'creation of states', 'states creation', 'state creation',
        'federal character', 'federal character principle', 'tiers of government', 'revenue allocation',
        'problems of nigerian federalism', 'fiscal federalism', 'resource control'],
    'Public Corporations and Parastatals': ['public corporations', 'public corporation', 'parastatals', 'parastatal',
                                            'public enterprises', 'privatization', 'privatisation',
                                            'commercialization', 'commercialisation', 'deregulation',
                                            'government owned companies'],
    'Local Government': ['local government', 'local governments', 'local government reforms',
                         'local government administration', '1976 local government reform',
                         'local government system', 'grassroots government', 'native authority',
                         'traditional rulers'],
    'The Military in Nigerian Politics': ['military', 'military rule', 'military in nigerian politics',
                                          'military intervention', 'military government', 'military regimes',
                                          'coup', 'coups', 'coup d etat', 'military disengagement',
                                          'civil war', 'transition to civil rule'],
    'Foreign Policy': ['foreign policy', 'meaning of foreign policy', 'determinants of foreign policy',
                       'formulation of foreign policy', 'diplomacy', 'international relations',
                       'national interest'],
    "Nigeria's Foreign Policy": ["nigeria's foreign policy", 'nigerian foreign policy', 'nigeria foreign policy',
                                 'non alignment', 'non aligned movement', 'technical aid corps',
                                 'foreign policy of nigeria', 'concentric circles', 'citizen diplomacy'],
    "Nigeria's Relations with African Countries": ['africa as centrepiece', 'africa as centre piece',
                                                   'africa centrepiece', 'nepad', 'nigeria and africa',
                                                   'relations with african countries', 'african peer review',
                                                   'ecomog', 'nigeria and african states'],
    'Nigeria in International Organizations': ['nigeria in international organizations',
                                               'nigeria in international organisations', 'nigeria and the un',
                                               'nigeria and the united nations', 'nigeria and the commonwealth',
                                               'nigeria in the un', 'nigeria and ecowas', 'nigeria and opec',
                                               'nigeria and the au'],
    'International Organizations': ['international organizations', 'international organisations', 'ecowas',
                                    'united nations', 'uno', 'oau', 'african union', 'commonwealth', 'opec',
                                    'appa', 'league of nations', 'security council', 'organisation of african unity',
                                    'organization of african unity', 'un', 'au'],
}

# quick-recall facts (dates, names, numbers), shown in their own Shortcuts tab
from utils.ready_notes.gov_shortcuts import S as _S  # noqa: E402
SHORTCUTS = _with(_S, _pq.FAST, _pq.NEW)


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
