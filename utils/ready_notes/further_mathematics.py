"""Ready-made Further Mathematics notes, by the coded WAEC syllabus's topics
(data/jamb_syllabi/further_mathematics.json). Maths is written in \\( ... \\)
for MathJax, and worked examples use the Formula / Given / Solution / Answer
layout of the bank's explanations.
"""
from utils.ready_notes import fm_pure1, fm_pure2, fm_pure3, fm_stat_mech
from utils.ready_notes.compose import compose

VERSION = '2'

_PARTS = {}
for _m in (fm_pure1, fm_pure2, fm_pure3, fm_stat_mech):
    _PARTS.update(_m.N)

_TOPICS = ['Sets', 'Surds', 'Binary Operations', 'Logical Reasoning', 'Functions', 'Polynomial Functions',
           'Rational Functions', 'Indices and Logarithmic Functions', 'Permutation and Combinations',
           'Binomial Theorem', 'Sequences and Series', 'Matrices and Linear Transformation', 'Trigonometry',
           'Co-ordinate Geometry', 'Differentiation', 'Integration', 'Statistics', 'Probability', 'Vectors',
           'Statics', 'Dynamics']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Sets': ['sets', 'set theory', 'set', 'venn diagram', 'venn diagrams', 'de morgan', 'subsets',
             'set notation', 'laws of sets'],
    'Surds': ['surds', 'surd', 'rationalisation', 'rationalising', 'rationalizing', 'irrational numbers'],
    'Binary Operations': ['binary operations', 'binary operation', 'closure', 'identity element', 'inverse element',
                          'commutative', 'associative', 'operation table'],
    'Logical Reasoning': ['logical reasoning', 'logic', 'mathematical logic', 'truth table', 'truth tables',
                          'propositions', 'statements', 'implication', 'contrapositive', 'valid arguments'],
    'Functions': ['functions', 'function', 'mappings', 'mapping', 'inverse function', 'inverse functions',
                  'composite function', 'composite functions', 'domain and range', 'one to one', 'onto'],
    'Polynomial Functions': ['polynomial functions', 'polynomials', 'polynomial', 'quadratic functions',
                             'quadratic equations', 'quadratic equation', 'quadratics', 'remainder theorem',
                             'factor theorem', 'roots of equations', 'sum and product of roots', 'cubic',
                             'cubic equations', 'linear programming', 'inequalities', 'quadratic inequalities',
                             'linear functions', 'linear equations', 'simultaneous equations',
                             'completing the square'],
    'Rational Functions': ['rational functions', 'rational function', 'partial fractions', 'partial fraction',
                           'algebraic fractions'],
    'Indices and Logarithmic Functions': ['indices', 'index', 'logarithms', 'logarithm', 'logs',
                                          'logarithmic functions', 'exponential functions', 'exponential equations',
                                          'laws of logarithms', 'change of base', 'indicial equations'],
    'Permutation and Combinations': ['permutation', 'permutations', 'combination', 'combinations',
                                     'permutation and combination', 'permutations and combinations',
                                     'arrangements', 'selections', 'factorial', 'counting'],
    'Binomial Theorem': ['binomial theorem', 'binomial expansion', 'binomial', 'pascal triangle',
                         "pascal's triangle", 'expansion', 'approximation'],
    'Sequences and Series': ['sequences and series', 'sequence and series', 'sequences', 'sequence', 'series',
                             'progression', 'progressions', 'arithmetic progression', 'geometric progression',
                             'ap', 'gp', 'a p', 'g p', 'sum to infinity', 'recurrence', 'linear sequence',
                             'exponential sequence'],
    'Matrices and Linear Transformation': ['matrices', 'matrix', 'determinants', 'determinant',
                                           'linear transformation', 'linear transformations', 'transformation',
                                           'inverse of a matrix', 'cramer'],
    'Trigonometry': ['trigonometry', 'trigonometric ratios', 'trig', 'compound angles', 'multiple angles',
                     'double angles', 'trigonometric equations', 'trigonometric identities', 'sine rule',
                     'cosine rule', 'bearings', 'radians', 'trigonometric functions', 'trigonometric graphs'],
    'Co-ordinate Geometry': ['coordinate geometry', 'co-ordinate geometry', 'co ordinate geometry',
                             'straight lines', 'straight line', 'circle', 'circles', 'equation of a circle', 'loci',
                             'locus', 'parabola', 'conic sections', 'gradient', 'distance between two points',
                             'mid point', 'midpoint'],
    'Differentiation': ['differentiation', 'derivative', 'derivatives', 'differential calculus', 'limits', 'limit',
                        'first principles', 'chain rule', 'product rule', 'quotient rule', 'implicit differentiation',
                        'maxima and minima', 'maximum and minimum', 'rate of change', 'rates of change',
                        'stationary points', 'tangents and normals', 'small changes', 'application of differentiation',
                        'applications of differentiation', 'calculus'],
    'Integration': ['integration', 'integral', 'integrals', 'integral calculus', 'definite integrals',
                    'indefinite integrals', 'area under a curve', 'area under the curve', 'volume of revolution',
                    'trapezium rule', 'application of integration', 'applications of integration'],
    'Statistics': ['statistics', 'frequency distribution', 'histogram', 'histograms', 'cumulative frequency',
                   'ogive', 'mean', 'median', 'mode', 'measures of location', 'measures of central tendency',
                   'measures of dispersion', 'standard deviation', 'variance', 'quartiles', 'correlation',
                   'regression', 'rank correlation', 'spearman', 'scatter diagram', 'data'],
    'Probability': ['probability', 'probabilities', 'binomial distribution', 'poisson distribution', 'poisson',
                    'conditional probability', 'independent events', 'mutually exclusive events', 'sample space',
                    'tree diagram'],
    'Vectors': ['vectors', 'vector', 'vectors in a plane', 'unit vectors', 'position vectors', 'dot product',
                'scalar product', 'cross product', 'vector product', 'resolution of vectors'],
    'Statics': ['statics', 'forces', 'force', 'equilibrium', 'equilibrium of forces', "lami's theorem", 'lami',
                'moments', 'moment', 'friction', 'resultant force', 'resultant of forces'],
    'Dynamics': ['dynamics', 'motion', 'kinematics', 'equations of motion', "newton's laws", 'newtons laws',
                 'momentum', 'impulse', 'collisions', 'projectiles', 'projectile', 'motion under gravity',
                 'velocity and acceleration', 'mechanics'],
}


# competition-style shortcuts, shown in their own tab (not saved in the note)
from utils.ready_notes.fm_shortcuts import S as SHORTCUTS  # noqa: E402


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
