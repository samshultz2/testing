"""Ready-made Commerce notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/commerce.json). Each topic's notes are written in the
com_*.py modules (N = {topic: body}), checked against the question bank's
real past questions."""
from utils.ready_notes import com_basics, com_business
from utils.ready_notes.compose import compose

VERSION = '3'

_PARTS = {}
for _m in (com_basics, com_business):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.com_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

# real past questions worked step by step (in the notes) and answered in seconds
# (in Shortcuts), from the question bank
from utils.ready_notes import com_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
# memory lines (mnemonics, phrases) at the end of the section they help recall
from utils.ready_notes import com_mn as _mn  # noqa: E402
from utils.ready_notes.compose import add_facts as _add_mn  # noqa: E402
for _part, _adds in _mn.MN.items():
    _PARTS[_part] = _add_mn(_PARTS[_part], _adds, _TRICKS)
_add_pq(_PARTS, _pq.PQ, _TRICKS)
SHORTCUTS = _with({}, _pq.FAST, _pq.NEW)

_TOPICS = [
    'Commerce', 'Occupation', 'Production', 'Trade', 'Purchase and Sale of Goods', 'Aids-to-Trade',
    'Business Units', 'Financing Business', 'Trade Associations', 'Money', 'Stock Exchange',
    'Elements of Business Management', 'Elements of Marketing', 'Legal Aspects of Business',
    'Commodity Exchange', 'Business Environment and Social Responsibility']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Commerce': ['commerce', 'introduction to commerce', 'meaning of commerce', 'scope of commerce',
                 'e commerce', 'e business', 'functions of commerce', 'history of commerce',
                 'development of commerce', 'characteristics of commerce'],
    'Occupation': ['occupation', 'occupations', 'types of occupation', 'choice of occupation',
                   'industrial occupation', 'commercial occupation', 'extractive occupation', 'direct services',
                   'indirect services', 'services'],
    'Production': ['production', 'factors of production', 'division of labour', 'specialization',
                   'specialisation', 'types of production', 'stages of production', 'primary production',
                   'secondary production', 'tertiary production', 'entrepreneur', 'entrepreneurship',
                   'utility'],
    'Trade': ['trade', 'home trade', 'retail trade', 'retailing', 'retailer', 'retailers', 'wholesale',
              'wholesale trade', 'wholesaler', 'wholesalers', 'foreign trade', 'international trade',
              'balance of trade', 'balance of payments', 'counter trade', 'entrepot', 'entrepot trade',
              'import trade', 'export trade', 'tariffs', 'customs', 'channels of distribution', 'middlemen',
              'documents in foreign trade', 'ecowas', 'export promotion', 'large scale retailing',
              'small scale retailing'],
    'Purchase and Sale of Goods': ['purchase and sale of goods', 'purchase and sale', 'documents used in trade',
                                   'business documents', 'commercial documents', 'invoice', 'invoices',
                                   'terms of trade', 'terms of payment', 'means of payment', 'methods of payment',
                                   'cheques', 'cheque', 'bill of exchange', 'bills of exchange', 'credit',
                                   'trade discount', 'cash discount', 'e payment', 'legal tender',
                                   'buying and selling'],
    'Aids-to-Trade': ['aids to trade', 'aids-to-trade', 'auxiliary services', 'advertising', 'banking', 'banks',
                      'commercial banks', 'central bank', 'communication', 'communications', 'postal services',
                      'insurance', 'principles of insurance', 'assurance', 'tourism', 'transportation',
                      'transport', 'warehousing', 'warehouse', 'warehouses', 'e banking', 'bonded warehouse'],
    'Business Units': ['business units', 'business unit', 'forms of business', 'business organisations',
                       'business organizations', 'types of business', 'sole proprietorship', 'sole trader',
                       'sole proprietor', 'partnership', 'partnerships', 'limited liability company',
                       'limited liability companies', 'joint stock company', 'joint stock companies',
                       'public corporations', 'public enterprises', 'cooperative societies',
                       'co operative societies', 'cooperative society', 'co operatives', 'cooperatives',
                       'privatization', 'privatisation', 'nationalization', 'nationalisation',
                       'commercialization', 'commercialisation', 'indigenization', 'indigenisation',
                       'registration of business', 'liquidation', 'dissolution'],
    'Financing Business': ['financing business', 'business finance', 'business finance institutions',
                           'sources of finance', 'sources of capital', 'capital', 'types of capital',
                           'working capital', 'share capital', 'turnover', 'profit', 'gross profit', 'net profit',
                           'bureau de change', 'bureaux de change', 'loans', 'overdraft', 'debentures',
                           'calculation of capital'],
    'Trade Associations': ['trade associations', 'trade association', 'chamber of commerce',
                           'chambers of commerce', 'manufacturers association', 'business combinations',
                           'business combination', 'merger', 'mergers', 'amalgamation', 'integration',
                           'holding company', 'consumers association', 'take over', 'cartel'],
    'Money': ['money', 'evolution of money', 'history of money', 'functions of money', 'qualities of money',
              'characteristics of money', 'forms of money', 'barter', 'money market', 'types of money'],
    'Stock Exchange': ['stock exchange', 'stock market', 'capital market', 'securities', 'shares', 'stocks',
                       'stocks and shares', 'speculation', 'speculators', 'bulls and bears',
                       'second tier securities market', 'nigerian stock exchange', 'sec'],
    'Elements of Business Management': ['business management', 'management', 'functions of management',
                                        'principles of management', 'organizational structure',
                                        'organisational structure', 'organization chart', 'organisation chart',
                                        'span of control', 'delegation', 'functional areas of business',
                                        'staffing', 'planning', 'elements of management'],
    'Elements of Marketing': ['marketing', 'elements of marketing', 'marketing mix', 'marketing concept',
                              'market segmentation', 'public relations', 'customer service', 'e marketing',
                              'functions of marketing', 'branding', 'packaging', 'market research',
                              'sales promotion'],
    'Legal Aspects of Business': ['legal aspects of business', 'business law', 'commercial law', 'contract',
                                  'contracts', 'law of contract', 'agency', 'agent', 'principal and agent',
                                  'sale of goods act', 'hire purchase', 'hire purchase act',
                                  'contract of employment', 'consumer protection', 'patents', 'trademarks',
                                  'trade marks', 'copyright', 'copyrights', 'nafdac', 'son',
                                  'regulatory agencies', 'government regulation of business'],
    'Commodity Exchange': ['commodity exchange', 'commodity exchanges', 'commodity market', 'commodity markets',
                           'commodities', 'hedging', 'futures', 'open outcry'],
    'Business Environment and Social Responsibility': ['business environment', 'social responsibility',
                                                       'corporate social responsibility', 'pollution',
                                                       'environment of business', 'business ethics',
                                                       'external environment', 'internal environment'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
