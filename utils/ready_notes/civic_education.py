"""Ready-made Civic Education notes, by the coded WAEC syllabus's topics
(data/jamb_syllabi/civic_education.json). Each topic's notes are written in
the civ_*.py modules (N = {topic: body}), with real past questions from the
Civic Education question bank worked step by step."""
from utils.ready_notes import civ_ethics, civ_issues, civ_gov
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (civ_ethics, civ_issues, civ_gov):
    _PARTS.update(_m.N)

_TOPICS = [
    'Values', 'Citizenship and Nationalism', 'Human Rights', 'Law and Order', 'Responsible Parenthood',
    'Traffic Regulations', 'Inter-Personal Relationships', 'Cultism', 'Drugs and Drug Abuse',
    'Human Trafficking', 'HIV/AIDS', 'Youth Empowerment', 'Structure and Functions of Government',
    'Democracy, Rule of Law and National Development', 'Political Apathy',
    'Civil Society and Popular Participation', 'Public Service in Democracy']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Values': ['values', 'value', 'honesty', 'integrity', 'contentment', 'discipline', 'courage', 'justice',
               'fair play', 'cooperation', 'self reliance', 'tolerance', 'types of values', 'importance of values',
               'moral values', 'societal values'],
    'Citizenship and Nationalism': ['citizenship', 'citizen', 'citizens', 'citizenship education', 'civic education',
                                    'duties of citizens', 'duties and obligations', 'obligations of citizens',
                                    'nationalism', 'nationalist', 'nationalists', 'national consciousness',
                                    'national integration', 'national unity', 'patriotism', 'civic problems',
                                    'national symbols', 'acquisition of citizenship'],
    'Human Rights': ['human rights', 'human right', 'fundamental human rights', 'fundamental rights', 'udhr',
                     'universal declaration of human rights', 'seven core freedoms', 'core freedoms', 'rights',
                     'limitations of human rights', 'categories of human rights'],
    'Law and Order': ['law and order', 'law', 'laws', 'constituted authority', 'authority', 'orderliness',
                      'obedience to law', 'legitimacy', 'types of authority', 'traditional rulers',
                      'law enforcement'],
    'Responsible Parenthood': ['responsible parenthood', 'parenthood', 'parenting', 'responsible parenting',
                               'parents', 'roles of parents', 'family', 'family planning', 'family life'],
    'Traffic Regulations': ['traffic regulations', 'traffic regulation', 'traffic', 'road safety', 'road signs',
                            'traffic signs', 'traffic lights', 'frsc', 'federal road safety', 'road accidents',
                            'road users', 'zebra crossing'],
    'Inter-Personal Relationships': ['inter personal relationships', 'interpersonal relationships',
                                     'inter-personal relationships', 'interpersonal relationship',
                                     'inter communal relationships', 'inter-communal relationships',
                                     'intercommunal relationships', 'inter communal conflicts', 'inter-communal conflicts',
                                     'communal conflicts', 'conflict resolution', 'conflict', 'conflicts',
                                     'peer pressure', 'relationships'],
    'Cultism': ['cultism', 'cult', 'cults', 'secret cults', 'secret cult', 'cult groups', 'confraternity',
                'confraternities'],
    'Drugs and Drug Abuse': ['drugs and drug abuse', 'drug abuse', 'drugs', 'drug', 'drug addiction',
                             'substance abuse', 'drug trafficking', 'ndlea', 'nafdac', 'drug misuse'],
    'Human Trafficking': ['human trafficking', 'trafficking', 'trafficking in persons', 'naptip', 'wotclef',
                          'child trafficking', 'child labour', 'modern slavery'],
    'HIV/AIDS': ['hiv aids', 'hiv/aids', 'hiv', 'aids', 'stigmatisation', 'stigmatization', 'plwha',
                 'people living with hiv'],
    'Youth Empowerment': ['youth empowerment', 'empowerment', 'youth', 'youths', 'skill acquisition',
                          'skills acquisition', 'self reliance', 'vocational skills', 'entrepreneurship',
                          'unemployment', 'nysc', 'n power'],
    'Structure and Functions of Government': ['structure and functions of government', 'government',
                                              'structure of government', 'functions of government',
                                              'arms of government', 'tiers of government', 'levels of government',
                                              'legislature', 'executive', 'judiciary', 'local government',
                                              'federal government', 'state government', 'constitution'],
    'Democracy, Rule of Law and National Development': ['democracy', 'democratic', 'rule of law',
                                                        'national development', 'pillars of democracy',
                                                        'features of democracy', 'types of democracy',
                                                        'representative democracy', 'direct democracy',
                                                        'problems of democracy', 'elections', 'free and fair elections'],
    'Political Apathy': ['political apathy', 'apathy', 'leaders and followers', 'leadership', 'followership',
                         'voter apathy'],
    'Civil Society and Popular Participation': ['civil society', 'civil societies', 'popular participation',
                                                'political participation', 'participation', 'ngos', 'ngo',
                                                'non governmental organisations', 'pressure groups',
                                                'civil society organisations'],
    'Public Service in Democracy': ['public service', 'civil service', 'public servants', 'civil servants',
                                    'public service in democracy', 'public corporations', 'parastatals',
                                    'bureaucracy'],
}


# competition-style shortcuts, shown in their own tab (not saved in the note)
from utils.ready_notes.civ_shortcuts import S as SHORTCUTS  # noqa: E402


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
