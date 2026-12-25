"""Ready-made Chemistry notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/chemistry.json): what students see as their topics.
Each topic's notes are written in the chem_*.py modules (N = {topic: body})."""
import importlib

from utils.ready_notes.compose import compose

VERSION = '4'

_MODULES = ('chem_matter', 'chem_atoms', 'chem_solutions', 'chem_change', 'chem_nonmetals', 'chem_metals',
            'chem_organic')

_PARTS = {}
for _name in _MODULES:
    try:
        _PARTS.update(importlib.import_module('utils.ready_notes.' + _name).N)
    except ImportError:
        pass

# facts the real past questions test that the notes above didn't have (from the
# question bank), each put into its section: {part: {heading: markdown}}
try:
    from utils.ready_notes.compose import add_facts as _add
    from utils.topic_notes import TRICKS as _TRICKS
    for _part, _adds in importlib.import_module('utils.ready_notes.chem_more').MORE.items():
        if _part in _PARTS:
            _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)
except ImportError:
    pass

# every coded topic, in syllabus order (only topics whose notes are written are offered)
PLAN = {t: [t] for t in [
    'Separation and purification', 'Chemical combination', 'Kinetic theory of matter', 'Gas laws',
    'Atomic structure', 'Periodicity', 'Chemical bonding', 'Radioactivity', 'Solubility', 'Air', 'Pollution',
    'Acids, bases and salts', 'Redox', 'Electrolysis', 'Energy changes', 'Rates of reaction',
    'Chemical equilibria', 'Hydrogen', 'Halogens', 'Oxygen and Sulphur', 'Nitrogen', 'Carbon',
    'General and alkali metals', 'Alkaline-earth metals and aluminium', 'Tin and transition metals',
    'Aliphatic hydrocarbons', 'Aromatic hydrocarbons', 'Oxygen-containing organic compounds']}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Separation and purification': ['separation', 'separation of mixtures', 'purification', 'mixtures',
                                    'elements compounds and mixtures', 'chromatography', 'distillation',
                                    'filtration', 'crystallization', 'crystallisation', 'sublimation',
                                    'physical and chemical changes', 'purity'],
    'Chemical combination': ['chemical combination', 'laws of chemical combination', 'mole concept', 'mole',
                             'stoichiometry', 'chemical equations', 'chemical formulae', 'empirical formula',
                             'molecular formula', 'relative atomic mass', 'symbols formulae and equations'],
    'Kinetic theory of matter': ['kinetic theory', 'states of matter', 'brownian motion', 'diffusion',
                                 'change of state', 'particulate nature of matter'],
    'Gas laws': ['gas laws', 'gases', 'boyle', 'charles', 'graham', 'dalton', 'avogadro', 'ideal gas',
                 'gay lussac', 'vapour density', 'molar volume'],
    'Atomic structure': ['atomic structure', 'atoms', 'structure of the atom', 'electronic configuration',
                         'electron configuration', 'isotopes', 'quantum numbers', 'orbitals',
                         'atomic theory'],
    'Periodicity': ['periodic table', 'periodicity', 'periodic properties', 'periodic trends',
                    'ionization energy', 'ionisation energy', 'electronegativity'],
    'Chemical bonding': ['chemical bonding', 'bonding', 'bonds', 'ionic bonding', 'covalent bonding',
                         'electrovalency', 'covalency', 'metallic bonding', 'hydrogen bonding',
                         'shapes of molecules', 'intermolecular forces', 'van der waals'],
    'Radioactivity': ['radioactivity', 'nuclear chemistry', 'half life', 'nuclear reactions', 'fission',
                      'fusion', 'radioisotopes', 'radiation'],
    'Solubility': ['solubility', 'solutions', 'solubility curves', 'colloids', 'suspensions',
                   'saturated solution', 'stain removal'],
    'Air': ['air', 'composition of air', 'noble gases', 'rare gases', 'constituents of air'],
    'Pollution': ['pollution', 'environmental pollution', 'air pollution', 'water pollution',
                  'soil pollution', 'pollutants', 'environmental chemistry'],
    'Acids, bases and salts': ['acids', 'bases', 'salts', 'acids bases and salts', 'ph', 'indicators',
                               'titration', 'volumetric analysis', 'acid base', 'hydrolysis of salts',
                               'neutralization', 'neutralisation', 'buffer'],
    'Redox': ['redox', 'oxidation', 'reduction', 'oxidation and reduction', 'oxidation number',
              'oxidizing agents', 'reducing agents', 'oxidising agents', 'iupac nomenclature'],
    'Electrolysis': ['electrolysis', 'electrochemistry', 'electrochemical cells', 'electrochemical series',
                     'faraday', 'corrosion', 'electrolytes', 'electrode potentials', 'rusting'],
    'Energy changes': ['energy changes', 'thermochemistry', 'enthalpy', 'heat of reaction', 'exothermic',
                       'endothermic', 'entropy', 'free energy', 'energetics'],
    'Rates of reaction': ['rates of reaction', 'rate of reaction', 'reaction rates', 'chemical kinetics',
                          'catalysts', 'catalysis', 'activation energy', 'collision theory'],
    'Chemical equilibria': ['equilibrium', 'equilibria', 'chemical equilibrium', 'le chatelier',
                            'reversible reactions', 'equilibrium constant'],
    'Hydrogen': ['hydrogen'],
    'Halogens': ['halogens', 'chlorine', 'hydrogen chloride', 'hydrochloric acid', 'group vii', 'group 7'],
    'Oxygen and Sulphur': ['oxygen', 'sulphur', 'sulfur', 'oxides', 'water', 'hardness of water',
                           'hard water', 'ozone', 'sulphuric acid', 'tetraoxosulphate', 'hydrogen sulphide',
                           'sulphur dioxide'],
    'Nitrogen': ['nitrogen', 'ammonia', 'nitric acid', 'trioxonitrate', 'nitrogen cycle', 'oxides of nitrogen',
                 'ammonium salts'],
    'Carbon': ['carbon', 'allotropes', 'allotropes of carbon', 'carbon dioxide', 'carbon iv oxide',
               'carbon ii oxide', 'carbon monoxide', 'coal', 'trioxocarbonate', 'carbonates'],
    'General and alkali metals': ['metals', 'alkali metals', 'sodium', 'properties of metals', 'group i',
                                  'group 1', 'sodium hydroxide', 'sodium chloride'],
    'Alkaline-earth metals and aluminium': ['alkaline earth metals', 'calcium', 'aluminium', 'aluminum',
                                            'magnesium', 'group ii', 'group 2', 'cement', 'bauxite'],
    'Tin and transition metals': ['transition metals', 'transition elements', 'iron', 'copper', 'tin',
                                  'alloys', 'extraction of metals', 'metallurgy', 'complex ions'],
    'Aliphatic hydrocarbons': ['hydrocarbons', 'alkanes', 'alkenes', 'alkynes', 'petroleum', 'crude oil',
                               'isomerism', 'homologous series', 'organic chemistry', 'polymerization',
                               'polymerisation', 'cracking'],
    'Aromatic hydrocarbons': ['benzene', 'aromatic hydrocarbons', 'aromatic compounds', 'arenes'],
    'Oxygen-containing organic compounds': ['alkanols', 'alcohols', 'ethanol', 'alkanals', 'aldehydes',
                                            'alkanones', 'ketones', 'alkanoic acids', 'carboxylic acids',
                                            'esters', 'fats and oils', 'soap', 'soaps and detergents',
                                            'carbohydrates', 'proteins', 'polymers', 'fermentation'],
}


# competition-style shortcuts, shown in their own tab (not saved in the note)
from utils.ready_notes.chem_shortcuts import S as SHORTCUTS  # noqa: E402


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
