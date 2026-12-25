"""Ready-made Mathematics notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/mathematics.json). Maths is written in \\( ... \\) for
MathJax, and worked examples use the Formula / Given / Solution / Answer
layout of the bank's explanations. Further Mathematics is a different subject
and does not get these notes.
"""
from utils.ready_notes import maths_number, maths_algebra, maths_geometry, maths_calcstat
from utils.ready_notes.compose import compose

VERSION = '1'

_PARTS = {}
for _m in (maths_number, maths_algebra, maths_geometry, maths_calcstat):
    _PARTS.update(_m.N)

# facts the real past questions test that the notes above didn't have
try:
    import importlib as _il
    from utils.ready_notes.compose import add_facts as _add
    from utils.topic_notes import TRICKS as _TRICKS
    for _part, _adds in _il.import_module('utils.ready_notes.maths_more').MORE.items():
        if _part in _PARTS:
            _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)
except ImportError:
    pass

# exam shortcuts: the last step of every topic's "Easy ways to remember"
from utils.ready_notes.compose import add_step as _step
from utils.ready_notes.maths_shortcuts import S as _SHORT
from utils.topic_notes import TRICKS as _T
for _part, _md in _SHORT.items():
    if _part in _PARTS:
        _PARTS[_part] = _step(_PARTS[_part], 'Exam shortcuts', _md, _T)

_TOPICS = ['Number bases / Modular Arithmetic', 'Fractions, Decimals, Approximations and Percentages',
           'Indices, Logarithms and Surds', 'Sets', 'Polynomials', 'Variation', 'Inequalities', 'Progression',
           'Binary Operations', 'Matrices and Determinants', 'Euclidean Geometry', 'Mensuration', 'Loci',
           'Coordinate Geometry', 'Trigonometry', 'Differentiation', 'Application of differentiation',
           'Integration', 'Representation of data', 'Measures of Location', 'Measures of Dispersion',
           'Permutation and Combination', 'Probability']

PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Number bases / Modular Arithmetic': ['number bases', 'number base', 'bases', 'binary', 'modular arithmetic',
                                          'modulo', 'modular', 'clock arithmetic', 'number systems',
                                          'conversion of bases', 'base two'],
    'Fractions, Decimals, Approximations and Percentages': [
        'fractions', 'decimals', 'approximation', 'approximations', 'percentages', 'percentage', 'significant figures',
        'decimal places', 'percentage error', 'simple interest', 'compound interest', 'profit and loss', 'ratio',
        'proportion', 'rate', 'ratio and proportion', 'shares', 'vat', 'value added tax', 'commercial arithmetic',
        'discount', 'commission', 'number and numeration', 'rounding', 'estimation'],
    'Indices, Logarithms and Surds': ['indices', 'index', 'logarithm', 'logarithms', 'logs', 'surds', 'surd',
                                      'standard form', 'exponents', 'laws of indices', 'indicial equations'],
    'Sets': ['sets', 'set theory', 'venn diagram', 'venn diagrams', 'subsets', 'set', 'union and intersection'],
    'Polynomials': ['polynomials', 'polynomial', 'quadratic equations', 'quadratic equation', 'quadratics',
                    'factorisation', 'factorization', 'remainder theorem', 'factor theorem', 'change of subject',
                    'subject of formula', 'simultaneous equations', 'algebraic expressions', 'linear equations',
                    'equations', 'roots of equations', 'cubic', 'graphs of functions', 'algebra',
                    'completing the square', 'quadratic formula', 'algebraic fractions', 'expansion'],
    'Variation': ['variation', 'direct variation', 'inverse variation', 'joint variation', 'partial variation',
                  'varies'],
    'Inequalities': ['inequalities', 'inequality', 'linear inequalities', 'quadratic inequalities',
                     'linear programming'],
    'Progression': ['progression', 'progressions', 'sequence', 'sequences', 'series', 'arithmetic progression',
                    'geometric progression', 'ap', 'gp', 'a p', 'g p', 'sequence and series'],
    'Binary Operations': ['binary operations', 'binary operation', 'operations', 'closure', 'identity element',
                          'inverse element'],
    'Matrices and Determinants': ['matrices', 'matrix', 'determinants', 'determinant', 'inverse of a matrix'],
    'Euclidean Geometry': ['euclidean geometry', 'geometry', 'angles', 'triangles', 'polygons', 'polygon',
                           'circle theorems', 'circles', 'circle geometry', 'cyclic quadrilateral', 'construction',
                           'constructions', 'parallel lines', 'quadrilaterals', 'plane geometry', 'pythagoras',
                           'congruent triangles', 'similar triangles', 'similarity'],
    'Mensuration': ['mensuration', 'area', 'areas', 'volume', 'volumes', 'surface area', 'perimeter',
                    'lengths and areas', 'arc length', 'sectors', 'solids', 'latitude', 'longitude',
                    'latitudes and longitudes', 'earth as a sphere', 'longitudes and latitudes', 'cylinder',
                    'cone', 'sphere', 'mensuration of solids', 'plane figures'],
    'Loci': ['loci', 'locus'],
    'Coordinate Geometry': ['coordinate geometry', 'coordinates', 'gradient', 'straight line', 'straight lines',
                            'distance between two points', 'midpoint', 'mid point', 'equation of a line',
                            'equation of a straight line', 'linear graphs', 'cartesian'],
    'Trigonometry': ['trigonometry', 'trigonometric ratios', 'trig', 'bearings', 'bearing',
                     'angles of elevation', 'angle of elevation', 'angles of depression', 'elevation and depression',
                     'sine rule', 'cosine rule', 'sine and cosine', 'trigonometric graphs', 'heights and distances',
                     'trigonometric identities'],
    'Differentiation': ['differentiation', 'derivative', 'derivatives', 'differential calculus', 'limits', 'limit',
                        'calculus', 'chain rule', 'product rule', 'quotient rule', 'first principles'],
    'Application of differentiation': ['application of differentiation', 'applications of differentiation',
                                       'maxima and minima', 'maximum and minimum', 'rate of change', 'rates of change',
                                       'turning points', 'stationary points', 'velocity and acceleration',
                                       'tangents and normals'],
    'Integration': ['integration', 'integral', 'integrals', 'integral calculus', 'area under a curve',
                    'area under the curve', 'definite integrals', 'indefinite integrals', 'antiderivative'],
    'Representation of data': ['representation of data', 'statistics', 'frequency distribution', 'histogram',
                               'histograms', 'bar chart', 'bar charts', 'pie chart', 'pie charts', 'data',
                               'frequency table', 'statistical graphs', 'presentation of data', 'pictogram',
                               'frequency polygon'],
    'Measures of Location': ['measures of location', 'measures of central tendency', 'central tendency', 'mean',
                             'median', 'mode', 'averages', 'average', 'cumulative frequency', 'ogive', 'quartiles',
                             'percentiles', 'mean median and mode'],
    'Measures of Dispersion': ['measures of dispersion', 'dispersion', 'range', 'variance', 'standard deviation',
                               'mean deviation', 'spread', 'interquartile range'],
    'Permutation and Combination': ['permutation', 'permutations', 'combination', 'combinations',
                                    'permutation and combination', 'permutations and combinations', 'arrangements',
                                    'counting', 'factorial'],
    'Probability': ['probability', 'chance', 'probabilities', 'experimental probability', 'tree diagram',
                    'independent events', 'mutually exclusive events'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
