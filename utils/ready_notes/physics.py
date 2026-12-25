"""Ready-made Physics notes, by the coded JAMB syllabus's topics
(data/jamb_syllabi/physics.json): what students see as their topics.
Each part's notes are written in the phy_*.py modules (N = {part: body}).
The syllabus uses "Liquids" twice (thermal expansion, and conduction of
electricity), so that one topic is made of two parts."""
import importlib

from utils.ready_notes.compose import compose

VERSION = '5'

_MODULES = ('phy_measure', 'phy_motion', 'phy_mech', 'phy_energy', 'phy_fluids', 'phy_heat', 'phy_heat2',
            'phy_waves', 'phy_light', 'phy_elec', 'phy_magnet', 'phy_modern')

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
    for _part, _adds in importlib.import_module('utils.ready_notes.phy_more').MORE.items():
        if _part in _PARTS:
            _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)
except ImportError:
    pass

# exam shortcuts: the last step of every part's "Easy ways to remember"
from utils.ready_notes.compose import add_step as _step
from utils.ready_notes.phy_shortcuts import S as _SHORT
from utils.topic_notes import TRICKS as _T
for _part, _md in _SHORT.items():
    if _part in _PARTS:
        _PARTS[_part] = _step(_PARTS[_part], 'Exam shortcuts', _md, _T)

_TOPICS = [
    'Units', 'Measuring instruments', 'Physical quantities', 'Dimensions and limitations', 'Scalars and vectors',
    'Position, distance and displacement', "Newton's laws of motion", 'Types and causes of motion', 'Linear motion',
    'Projectiles', 'Motion in a circle', 'Simple harmonic motion (S.H.M)', 'Gravitational field',
    'Equilibrium of particles', 'Principle of moments', 'Equilibrium of rigid bodies', 'Centre of gravity and stability',
    'Friction', 'Work, energy and power', 'Energy and society', 'Energy production', 'Simple machines', 'Elasticity',
    'Atmospheric pressure', 'Pressure in liquids', 'Liquids at rest', 'Temperature and its measurement',
    'Quantity of heat', 'Change of state', 'Solids', 'Liquids', 'Gas laws', 'Vapours', 'Molecular nature of matter',
    'Kinetic theory', 'Heat transfer', 'Production and propagation', 'Classification', 'Characteristics/properties',
    'Propagation of sound waves', 'Characteristics of sound waves', 'Sources of light', 'Propagation of light',
    'Reflection of light', 'Refraction', 'Glass prism and lenses', 'Optical instruments',
    'Dispersion of light and colours', 'Electromagnetic spectrum', 'Electrostatics', 'Capacitors', 'Electric cells',
    'Current electricity', 'Electrical energy and power', 'Magnets and magnetic fields',
    'Force on a current-carrying conductor', 'Electromagnetic induction', 'Inductance', 'Eddy current',
    'Simple a.c. circuits', 'Gases', 'Elementary modern physics', 'Introductory electronics', 'Fibre optics and lasers']

PLAN = {t: [t] for t in _TOPICS}
PLAN['Liquids'] = ['Expansion of liquids', 'Conduction of electricity through liquids']

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'Units': ['units', 'si units', 'fundamental units', 'derived units', 'units and measurements'],
    'Measuring instruments': ['measuring instruments', 'vernier caliper', 'vernier calipers', 'micrometer',
                              'micrometer screw gauge', 'metre rule', 'measurement of length', 'measurements'],
    'Physical quantities': ['physical quantities', 'fundamental quantities', 'derived quantities'],
    'Dimensions and limitations': ['dimensions', 'dimensional analysis', 'errors', 'significant figures',
                                   'accuracy', 'standard form', 'errors in measurement'],
    'Scalars and vectors': ['scalars', 'vectors', 'scalar and vector', 'scalars and vectors', 'resolution of vectors',
                            'relative velocity', 'resultant', 'addition of vectors', 'vector'],
    'Position, distance and displacement': ['position', 'displacement', 'distance and displacement',
                                            'frame of reference', 'coordinates'],
    "Newton's laws of motion": ['newton', 'newtons laws', 'laws of motion', 'momentum', 'impulse', 'inertia',
                                'conservation of momentum', 'conservation of linear momentum', 'collisions',
                                'dynamics'],
    'Types and causes of motion': ['types of motion', 'causes of motion', 'motion', 'types of force',
                                   'force field', 'relative motion'],
    'Linear motion': ['linear motion', 'kinematics', 'equations of motion', 'speed', 'velocity', 'acceleration',
                      'motion under gravity', 'free fall', 'velocity time graph', 'distance time graph',
                      'uniformly accelerated motion', 'rectilinear motion'],
    'Projectiles': ['projectile', 'projectiles', 'projectile motion', 'range', 'time of flight'],
    'Motion in a circle': ['circular motion', 'motion in a circle', 'centripetal force', 'angular velocity',
                           'centripetal acceleration', 'centrifugal'],
    'Simple harmonic motion (S.H.M)': ['simple harmonic motion', 'shm', 's h m', 'oscillation', 'oscillations',
                                       'simple pendulum', 'pendulum', 'resonance', 'forced vibration'],
    'Gravitational field': ['gravitation', 'gravitational field', 'gravity', 'universal gravitation',
                            'escape velocity', 'satellites', 'satellite', 'weightlessness', 'acceleration due to gravity',
                            'mass and weight', 'keplers laws', 'gravitational potential'],
    'Equilibrium of particles': ['equilibrium of particles', 'triangle of forces', 'lamis theorem', 'lami',
                                 'parallelogram of forces', 'polygon of forces', 'equilibrium of forces'],
    'Principle of moments': ['moments', 'moment of a force', 'principle of moments', 'couple', 'torque', 'lever'],
    'Equilibrium of rigid bodies': ['equilibrium of rigid bodies', 'conditions of equilibrium', 'equilibrant',
                                    'parallel forces', 'rigid body', 'rigid bodies'],
    'Centre of gravity and stability': ['centre of gravity', 'center of gravity', 'stability', 'centre of mass',
                                        'stable equilibrium', 'states of equilibrium'],
    'Friction': ['friction', 'coefficient of friction', 'viscosity', 'terminal velocity', 'stokes law',
                 'limiting friction'],
    'Work, energy and power': ['work', 'energy', 'power', 'work energy and power', 'kinetic energy',
                               'potential energy', 'conservation of energy', 'mechanical energy'],
    'Energy and society': ['energy and society', 'sources of energy', 'renewable energy', 'energy crisis',
                           'non renewable energy', 'energy resources'],
    'Energy production': ['energy production', 'hydroelectric', 'hydroelectricity', 'dams', 'solar energy',
                          'solar panel', 'nuclear energy', 'power generation'],
    'Simple machines': ['machines', 'simple machines', 'mechanical advantage', 'velocity ratio', 'efficiency',
                        'pulley', 'pulleys', 'inclined plane', 'screw jack', 'wheel and axle', 'levers'],
    'Elasticity': ['elasticity', 'hookes law', 'young modulus', 'youngs modulus', 'elastic limit', 'stress',
                   'strain', 'springs', 'spring'],
    'Atmospheric pressure': ['atmospheric pressure', 'barometer', 'manometer', 'pressure', 'barometers'],
    'Pressure in liquids': ['pressure in liquids', 'liquid pressure', 'pascal', 'pascals principle',
                            'hydraulic press', 'hydraulic', 'fluid pressure'],
    'Liquids at rest': ['liquids at rest', 'archimedes', 'archimedes principle', 'upthrust', 'flotation',
                        'floatation', 'law of flotation', 'density', 'relative density', 'hydrometer',
                        'hydrostatics', 'specific gravity'],
    'Temperature and its measurement': ['temperature', 'thermometer', 'thermometers', 'thermometry',
                                        'temperature scales', 'thermometric properties', 'measurement of temperature'],
    'Quantity of heat': ['quantity of heat', 'heat capacity', 'specific heat capacity', 'method of mixtures',
                         'calorimetry', 'newtons law of cooling', 'heat energy'],
    'Change of state': ['change of state', 'latent heat', 'specific latent heat', 'melting', 'boiling',
                        'evaporation', 'fusion', 'vaporization', 'vaporisation', 'melting point'],
    'Solids': ['expansion', 'thermal expansion', 'linear expansivity', 'expansivity', 'expansion of solids',
               'bimetallic strip', 'cubic expansivity', 'area expansivity'],
    'Liquids': ['expansion of liquids', 'apparent expansivity', 'real expansivity', 'anomalous expansion',
                'anomalous expansion of water', 'conduction through liquids', 'electrolysis',
                'conduction of electricity through liquids', 'faradays laws of electrolysis', 'electroplating'],
    'Gas laws': ['gas laws', 'boyles law', 'charles law', 'pressure law', 'general gas law', 'ideal gas',
                 'gas law', 'expansion of gases'],
    'Vapours': ['vapour', 'vapours', 'vapor', 'saturated vapour pressure', 'svp', 'humidity', 'relative humidity',
                'dew point', 'hygrometer', 'hygrometry'],
    'Molecular nature of matter': ['molecular nature of matter', 'surface tension', 'capillarity', 'adhesion',
                                   'cohesion', 'structure of matter', 'brownian motion', 'diffusion',
                                   'angle of contact', 'particulate nature of matter'],
    'Kinetic theory': ['kinetic theory', 'kinetic theory of gases', 'kinetic theory of matter',
                       'molecular theory'],
    'Heat transfer': ['heat transfer', 'conduction', 'convection', 'radiation', 'thermal conductivity',
                      'vacuum flask', 'thermos flask', 'land and sea breeze', 'transmission of heat'],
    'Production and propagation': ['waves', 'wave motion', 'wave equation', 'progressive wave',
                                   'production of waves', 'propagation of waves', 'wave'],
    'Classification': ['types of waves', 'classification of waves', 'transverse waves', 'longitudinal waves',
                       'stationary waves', 'mechanical waves', 'standing waves', 'transverse and longitudinal'],
    'Characteristics/properties': ['properties of waves', 'interference', 'diffraction', 'polarization',
                                   'polarisation', 'superposition', 'beats', 'doppler effect', 'wave properties',
                                   'characteristics of waves'],
    'Propagation of sound waves': ['sound', 'sound waves', 'echo', 'echoes', 'speed of sound', 'reverberation',
                                   'propagation of sound'],
    'Characteristics of sound waves': ['characteristics of sound', 'pitch', 'loudness', 'quality of sound',
                                       'musical notes', 'harmonics', 'overtones', 'resonance tube', 'pipes',
                                       'vibrating strings', 'closed pipe', 'open pipe', 'resonance in pipes',
                                       'musical instruments', 'noise'],
    'Sources of light': ['sources of light', 'luminous', 'non luminous', 'light'],
    'Propagation of light': ['propagation of light', 'rectilinear propagation', 'shadows', 'eclipse',
                             'eclipses', 'pinhole camera', 'pin hole camera', 'speed of light'],
    'Reflection of light': ['reflection', 'reflection of light', 'plane mirror', 'plane mirrors', 'mirrors',
                            'curved mirrors', 'concave mirror', 'convex mirror', 'spherical mirrors',
                            'mirror formula'],
    'Refraction': ['refraction', 'refraction of light', 'refractive index', 'snells law', 'critical angle',
                   'total internal reflection', 'real and apparent depth', 'apparent depth'],
    'Glass prism and lenses': ['lenses', 'lens', 'prism', 'prisms', 'lens formula', 'converging lens',
                               'diverging lens', 'convex lens', 'concave lens', 'minimum deviation',
                               'refraction through prism', 'magnification'],
    'Optical instruments': ['optical instruments', 'microscope', 'telescope', 'camera', 'the eye',
                            'human eye', 'defects of vision', 'sight defects', 'projector', 'power of a lens'],
    'Dispersion of light and colours': ['dispersion', 'dispersion of light', 'colours', 'colour', 'colors',
                                        'spectrum', 'rainbow', 'colour mixing', 'colour filters'],
    'Electromagnetic spectrum': ['electromagnetic spectrum', 'electromagnetic waves', 'em spectrum',
                                 'x rays', 'gamma rays', 'infrared', 'ultraviolet', 'radio waves', 'microwaves'],
    'Electrostatics': ['electrostatics', 'static electricity', 'electric charges', 'charges', 'coulombs law',
                       'electric field', 'electric potential', 'electroscope', 'lightning', 'electric field intensity'],
    'Capacitors': ['capacitor', 'capacitors', 'capacitance', 'parallel plate capacitor'],
    'Electric cells': ['electric cells', 'cells', 'cell', 'batteries', 'battery', 'accumulator',
                       'accumulators', 'primary cells', 'secondary cells', 'leclanche cell', 'daniel cell'],
    'Current electricity': ['current electricity', 'electric current', 'ohms law', "ohm's law", 'ohm law', 'resistance', 'resistivity',
                            'resistors', 'potentiometer', 'wheatstone bridge', 'metre bridge', 'emf',
                            'internal resistance', 'electric circuits', 'circuits', 'kirchhoff'],
    'Electrical energy and power': ['electrical energy', 'electric power', 'electrical power',
                                    'power transmission', 'heating effect', 'fuses', 'fuse', 'house wiring',
                                    'kilowatt hour', 'electrical energy and power'],
    'Magnets and magnetic fields': ['magnet', 'magnets', 'magnetism', 'magnetic field', 'magnetic fields',
                                    'earths magnetic field', 'magnetic flux', 'angle of dip', 'declination',
                                    'solenoid', 'electromagnet', 'electromagnetism'],
    'Force on a current-carrying conductor': ['force on a conductor', 'motor', 'd c motor', 'dc motor',
                                              'electric motor', 'galvanometer', 'moving coil', 'shunt', 'multiplier',
                                              'force on a current carrying conductor', 'flemings left hand rule',
                                              'force on a moving charge'],
    'Electromagnetic induction': ['electromagnetic induction', 'induction', 'faradays law', 'lenzs law',
                                  'generator', 'generators', 'dynamo', 'transformer', 'transformers',
                                  'induction coil', 'induced emf'],
    'Inductance': ['inductance', 'inductor', 'inductors', 'self induction', 'mutual induction'],
    'Eddy current': ['eddy current', 'eddy currents'],
    'Simple a.c. circuits': ['alternating current', 'a c', 'ac circuits', 'a c circuits', 'reactance',
                             'impedance', 'rms', 'r m s', 'peak value', 'rlc', 'resonant frequency',
                             'power factor', 'capacitive reactance', 'inductive reactance'],
    'Gases': ['conduction through gases', 'discharge tube', 'conduction of electricity through gases',
              'gas discharge', 'cathode rays'],
    'Elementary modern physics': ['modern physics', 'atomic physics', 'photoelectric effect', 'photoelectric',
                                  'radioactivity', 'nuclear physics', 'thermionic emission', 'x ray', 'half life',
                                  'atomic structure', 'models of the atom', 'energy levels', 'wave particle duality',
                                  'binding energy', 'fission', 'fusion', 'nuclear reactions', 'radioactive decay',
                                  'quantum'],
    'Introductory electronics': ['electronics', 'semiconductors', 'semiconductor', 'diode', 'diodes',
                                 'transistor', 'transistors', 'rectification', 'p n junction', 'logic gates'],
    'Fibre optics and lasers': ['fibre optics', 'fiber optics', 'optical fibre', 'optical fiber', 'laser',
                                'lasers', 'optical fibres'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
