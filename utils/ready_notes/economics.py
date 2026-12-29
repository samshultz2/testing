"""Ready-made Economics notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/economics.json). Each topic's notes are written in the
econ_*.py modules (N = {topic: body}). Home Economics is a different subject
and does not get these notes."""
from utils.ready_notes import econ_basics, econ_firm, econ_macro, econ_nigeria
from utils.ready_notes.compose import compose

VERSION = '3'

_PARTS = {}
for _m in (econ_basics, econ_firm, econ_macro, econ_nigeria):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.econ_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

# real past questions, worked step by step (into the notes) and in seconds (Shortcuts tab)
from utils.ready_notes import econ_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
_add_pq(_PARTS, _pq.PQ, _TRICKS)

_TOPICS = ['Economics as a Science', 'Economic Systems', 'Methods and Tools of Economic Analysis',
           'The Theory of Demand', 'The Theory of Consumer Behaviour', 'The Theory of Supply',
           'The Theory of Price Determination', 'The Theory of Production', 'Theory of Costs and Revenue',
           'Market Structures', 'National Income', 'Money and Inflation', 'Financial Institutions',
           'Public Finance', 'Economic Growth and Development', 'Agriculture in Nigeria',
           'Industry and Industrialization', 'Natural Resources and the Nigerian Economy',
           'Business Organizations', 'Population', 'International Trade',
           'International Economic Organizations', 'Factors of Production and their Theories']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Economics as a Science': ['economics as a science', 'meaning of economics', 'definition of economics',
                               'introduction to economics', 'basic concepts', 'basic economic concepts', 'scarcity',
                               'scarcity and choice', 'opportunity cost', 'scale of preference', 'wants',
                               'production possibility curve', 'production possibility frontier', 'ppc', 'ppf',
                               'economic problems', 'basic economic problems', 'microeconomics', 'macroeconomics'],
    'Economic Systems': ['economic systems', 'economic system', 'capitalism', 'socialism', 'communism',
                         'mixed economy', 'free enterprise', 'market economy', 'command economy',
                         'centrally planned economy', 'planned economy', 'economic reforms', 'deregulation',
                         'cashless policy', 'banking consolidation', 'structural adjustment', 'sap'],
    'Methods and Tools of Economic Analysis': [
        'methods and tools', 'tools of economic analysis', 'economic analysis', 'inductive', 'deductive',
        'positive economics', 'normative economics', 'positive and normative', 'tables charts and graphs',
        'graphs', 'charts', 'measures of central tendency', 'central tendency', 'mean median and mode',
        'measures of dispersion', 'standard deviation', 'variance', 'statistics', 'scientific method'],
    'The Theory of Demand': ['demand', 'theory of demand', 'law of demand', 'demand curve', 'demand schedule',
                             'determinants of demand', 'elasticity of demand', 'price elasticity',
                             'income elasticity', 'cross elasticity', 'elasticity', 'types of demand',
                             'derived demand', 'joint demand', 'composite demand', 'competitive demand',
                             'giffen goods', 'change in demand'],
    'The Theory of Consumer Behaviour': ['consumer behaviour', 'consumer behavior', 'theory of consumer behaviour',
                                         'utility', 'marginal utility', 'diminishing marginal utility',
                                         'indifference curve', 'indifference curves', 'budget line',
                                         'consumer equilibrium', 'consumer surplus', 'total utility',
                                         'cardinal utility', 'ordinal utility'],
    'The Theory of Supply': ['supply', 'theory of supply', 'law of supply', 'supply curve', 'supply schedule',
                             'determinants of supply', 'elasticity of supply', 'types of supply', 'joint supply',
                             'composite supply', 'competitive supply', 'change in supply'],
    'The Theory of Price Determination': ['price determination', 'theory of price', 'theory of price determination',
                                          'equilibrium price', 'price mechanism', 'price system', 'market',
                                          'price control', 'price legislation', 'maximum price', 'minimum price',
                                          'price ceiling', 'price floor', 'demand and supply',
                                          'interaction of demand and supply', 'market equilibrium',
                                          'functions of price'],
    'The Theory of Production': ['production', 'theory of production', 'types of production',
                                 'division of labour', 'specialization', 'specialisation',
                                 'law of variable proportions', 'diminishing returns', 'law of diminishing returns',
                                 'total product', 'average product', 'marginal product', 'economies of scale',
                                 'scale of production', 'returns to scale', 'production function', 'isoquant',
                                 'productivity', 'diseconomies of scale'],
    'Theory of Costs and Revenue': ['cost', 'costs', 'cost and revenue', 'costs and revenue', 'theory of cost',
                                    'theory of costs', 'revenue', 'fixed cost', 'variable cost', 'marginal cost',
                                    'average cost', 'total cost', 'marginal revenue', 'average revenue',
                                    'total revenue', 'short run and long run', 'cost curves'],
    'Market Structures': ['market structure', 'market structures', 'perfect competition', 'perfect market',
                          'imperfect market', 'imperfect competition', 'monopoly', 'monopolistic competition',
                          'oligopoly', 'duopoly', 'price discrimination', 'discriminating monopoly',
                          'break even', 'shut down', 'forms of market'],
    'National Income': ['national income', 'gdp', 'gnp', 'nnp', 'gross domestic product',
                        'gross national product', 'circular flow', 'circular flow of income', 'multiplier',
                        'consumption function', 'savings and investment', 'consumption saving and investment',
                        'income determination', 'national income accounting', 'measurement of national income',
                        'per capita income', 'propensity to consume'],
    'Money and Inflation': ['money', 'inflation', 'deflation', 'money and inflation', 'functions of money',
                            'barter', 'value of money', 'quantity theory', 'quantity theory of money',
                            'fisher equation', 'demand for money', 'supply of money', 'price index',
                            'consumer price index', 'characteristics of money', 'types of money',
                            'evolution of money', 'liquidity preference'],
    'Financial Institutions': ['financial institutions', 'banking', 'banks', 'central bank', 'commercial banks',
                               'deposit money banks', 'merchant banks', 'development banks', 'mortgage banks',
                               'money market', 'capital market', 'stock exchange', 'credit creation',
                               'creation of money', 'monetary policy', 'insurance', 'microfinance',
                               'financial market', 'cbn'],
    'Public Finance': ['public finance', 'taxation', 'tax', 'taxes', 'fiscal policy', 'budget', 'budgets',
                       'government budget', 'public expenditure', 'government expenditure', 'public debt',
                       'national debt', 'revenue allocation', 'resource control', 'tax incidence',
                       'principles of taxation', 'canons of taxation', 'government revenue', 'incidence of tax',
                       'direct and indirect taxes'],
    'Economic Growth and Development': ['economic growth', 'economic development', 'growth and development',
                                        'development planning', 'development plans', 'national development plans',
                                        'underdevelopment', 'developing countries', 'indicators of development',
                                        'human development index', 'problems of development',
                                        'economic planning'],
    'Agriculture in Nigeria': ['agriculture', 'agriculture in nigeria', 'agricultural policies',
                               'agricultural policy', 'problems of agriculture', 'role of agriculture',
                               'subsistence agriculture', 'commercial agriculture', 'instability in agricultural',
                               'agricultural income', 'marketing boards', 'operation feed the nation',
                               'green revolution', 'farming'],
    'Industry and Industrialization': ['industry', 'industrialization', 'industrialisation',
                                       'industrialization in nigeria', 'location of industry',
                                       'localization of industry', 'localisation of industry',
                                       'location of industries', 'import substitution',
                                       'strategies of industrialization', 'indigenisation', 'indigenization',
                                       'industries'],
    'Natural Resources and the Nigerian Economy': ['natural resources', 'mining', 'petroleum', 'oil',
                                                   'oil sector', 'oil and non oil', 'crude oil', 'nnpc',
                                                   'opec', 'linkage effects', 'upstream', 'downstream',
                                                   'solid minerals', 'mineral resources', 'petroleum industry',
                                                   'oil industry', 'nigerian economy'],
    'Business Organizations': ['business organization', 'business organizations', 'business organisation',
                               'business organisations', 'forms of business', 'sole proprietorship',
                               'sole trader', 'partnership', 'joint stock company', 'limited liability company',
                               'limited liability companies', 'public enterprises', 'public corporations',
                               'cooperative', 'cooperatives', 'co operative societies', 'cooperative societies',
                               'privatization', 'privatisation', 'commercialization', 'commercialisation',
                               'size of firms', 'business units', 'firms'],
    'Population': ['population', 'census', 'malthus', 'malthusian theory', 'theories of population',
                   'optimum population', 'over population', 'overpopulation', 'under population',
                   'population growth', 'population structure', 'population policy', 'demographic transition',
                   'dependency ratio', 'distribution of population', 'rural urban migration'],
    'International Trade': ['international trade', 'foreign trade', 'comparative advantage', 'comparative cost',
                            'absolute advantage', 'balance of payments', 'balance of trade', 'terms of trade',
                            'exchange rate', 'exchange rates', 'devaluation', 'protectionism', 'tariffs',
                            'trade', 'nigeria foreign trade'],
    'International Economic Organizations': ['international economic organizations',
                                             'international economic organisations', 'international organizations',
                                             'international organisations', 'ecowas', 'imf', 'world bank',
                                             'ibrd', 'wto', 'african development bank', 'adb', 'afdb', 'unctad',
                                             'oecd', 'eec', 'european union', 'african union', 'eca',
                                             'economic integration', 'international institutions'],
    'Factors of Production and their Theories': ['factors of production', 'factor of production', 'land',
                                                 'labour', 'labor', 'capital', 'entrepreneur', 'entrepreneurship',
                                                 'wages', 'interest', 'rent', 'profit', 'theory of wages',
                                                 'marginal productivity theory', 'liquidity preference theory',
                                                 'unemployment', 'factor mobility', 'mobility of labour',
                                                 'efficiency of labour', 'rewards of factors',
                                                 'theories of distribution', 'distribution theory',
                                                 'economic rent', 'labour market', 'trade unions'],
}

# exam shortcuts for the topics with sums, shown in their own tab (not saved in the note)
from utils.ready_notes.econ_shortcuts import S as _S  # noqa: E402
SHORTCUTS = _with(_S, _pq.FAST, _pq.NEW)


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
