r"""Physics formula sheet: every JAMB syllabus topic (the headings match the
coded topics in utils/ready_notes/physics.py PLAN). Each formula says what its
letters stand for; "⚡ Shortcut:" gives the fastest exam route where one
exists. Maths only in \( \) and \[ \]. Take \( g = 10\,\text{m s}^{-2} \) unless told otherwise.
"""

BODY = r"""
## Units
- **Base SI units:** length metre (m) · mass kilogram (kg) · time second (s) · current ampere (A) · temperature kelvin (K) · amount mole (mol) · luminous intensity candela (cd)
- **Derived units:** newton \( \text{N} = \text{kg m s}^{-2} \) · joule \( \text{J} = \text{N m} \) · watt \( \text{W} = \text{J s}^{-1} \) · pascal \( \text{Pa} = \text{N m}^{-2} \) · coulomb \( \text{C} = \text{A s} \) · volt \( \text{V} = \text{J C}^{-1} \) ⚡ Shortcut: build any unit from its formula: pressure = force ÷ area → \( \text{N m}^{-2} \)
- **Prefixes:** nano \(10^{-9}\) · micro \(10^{-6}\) · milli \(10^{-3}\) · kilo \(10^{3}\) · mega \(10^{6}\) · giga \(10^{9}\) ⚡ Shortcut: \( 1\ \text{cm}^2 = 10^{-4}\ \text{m}^2 \), \( 1\ \text{cm}^3 = 10^{-6}\ \text{m}^3 \) (square or cube the prefix too)

## Measuring instruments
- **Vernier calipers:** reading = main scale + (coinciding vernier division × 0.01 cm) ⚡ Where: least count 0.01 cm (0.1 mm)
- **Micrometer screw gauge:** reading = sleeve reading + (thimble division × 0.01 mm) ⚡ Where: least count 0.01 mm ⚡ Shortcut: wire diameters → micrometer; internal and external diameters of tubes → vernier calipers
- **Other instruments:** metre rule (0.1 cm) · beam/chemical balance (mass) · spring balance (weight) · stop-watch (time) · measuring cylinder (volume of liquids)
- **Volume of an irregular solid:** rise in water level in a measuring cylinder (displacement)

## Physical quantities
- **Fundamental quantities:** length, mass, time, current, temperature, amount of substance, luminous intensity
- **Derived quantities:** made from fundamental ones (area, volume, density, speed, force, pressure, energy …)
- **Density:** \( \rho = \dfrac{m}{V} \) ⚡ Where: \(m\) = mass (kg), \(V\) = volume (m³) ⚡ Shortcut: \( 1\ \text{g cm}^{-3} = 1000\ \text{kg m}^{-3} \)
- **Relative density:** \( \dfrac{\text{density of substance}}{\text{density of water}} = \dfrac{\text{weight in air}}{\text{loss of weight in water}} \)

## Dimensions and limitations
- **Dimensions:** mass [M], length [L], time [T] · velocity \( [LT^{-1}] \) · acceleration \( [LT^{-2}] \) · force \( [MLT^{-2}] \) · energy \( [ML^2T^{-2}] \) · power \( [ML^2T^{-3}] \) · pressure \( [ML^{-1}T^{-2}] \)
- **Use:** both sides of a correct equation have the same dimensions ⚡ Shortcut: to find powers, write each side in M, L, T and match the powers of each
- **Limitations:** dimensions cannot find pure numbers (like \(\tfrac12\) or \(2\pi\)), and cannot check equations with added terms of different kinds
- **Dimensionless quantities:** strain, relative density, refractive index, angles (radian)

## Scalars and vectors
- **Scalars** have size only (mass, speed, distance, energy, time) · **vectors** have size and direction (force, velocity, displacement, acceleration, momentum)
- **Two vectors at angle \(\theta\):** \( R = \sqrt{P^2 + Q^2 + 2PQ\cos\theta} \) ⚡ Where: \(P, Q\) = the two vectors, \(\theta\) = angle between them ⚡ Shortcut: same direction \( R = P + Q \); opposite \( R = |P - Q| \); at right angles \( R = \sqrt{P^2 + Q^2} \)
- **Resolving:** horizontal part \( F\cos\theta \), vertical part \( F\sin\theta \) ⚡ Where: \(\theta\) = angle with the horizontal
- **Relative velocity:** \( v_{AB} = v_A - v_B \) ⚡ Shortcut: moving towards each other → add the speeds; same direction → subtract

## Position, distance and displacement
- **Distance** = length of path (scalar) · **displacement** = straight-line distance in a stated direction (vector)
- **Position:** given by coordinates \( (x, y) \) or a distance and bearing from a reference point
- **Displacement between two points:** \( \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \) ⚡ Shortcut: one full lap of a track: distance = circumference, displacement = 0

## Newton's laws of motion
- **First law:** a body stays at rest or in uniform motion unless a resultant force acts (inertia)
- **Second law:** \( F = ma = \dfrac{mv - mu}{t} \) ⚡ Where: \(F\) = resultant force, \(m\) = mass, \(a\) = acceleration, \(u, v\) = initial and final velocity ⚡ Shortcut: force = rate of change of momentum
- **Third law:** action and reaction are equal and opposite, acting on different bodies
- **Momentum and impulse:** \( p = mv \) · impulse \( = Ft = mv - mu \) ⚡ Shortcut: impulse = area under a force–time graph
- **Conservation of momentum:** \( m_1u_1 + m_2u_2 = m_1v_1 + m_2v_2 \) · sticking together: \( v = \dfrac{m_1u_1 + m_2u_2}{m_1 + m_2} \) ⚡ Shortcut: gun recoil \( Mv_{\text{gun}} = mv_{\text{bullet}} \)
- **Lift:** reading \( R = m(g + a) \) going up faster, \( R = m(g - a) \) going down faster ⚡ Shortcut: free fall → reading 0

## Types and causes of motion
- **Types:** translational (straight line), rotational (spinning), oscillatory (to and fro), random (gas molecules)
- **Causes:** forces: contact forces (friction, tension, push) and field forces (gravity, electric, magnetic)
- **Relative motion and inertia:** mass is a measure of inertia ⚡ Shortcut: passengers jerk forward when a bus stops suddenly (inertia)

## Linear motion
- **Equations of motion:** \( v = u + at \) · \( s = ut + \tfrac12 at^2 \) · \( v^2 = u^2 + 2as \) · \( s = \dfrac{(u + v)}{2}t \) ⚡ Where: \(u\) = initial velocity, \(v\) = final velocity, \(a\) = acceleration, \(s\) = displacement, \(t\) = time ⚡ Shortcut: pick the equation without the quantity you are not given and not asked for
- **Graphs:** gradient of a distance–time graph = speed · gradient of a velocity–time graph = acceleration · area under a velocity–time graph = distance ⚡ Shortcut: area of a trapezium for "accelerates, steady, decelerates" graphs
- **Free fall:** \( v = gt \), \( h = \tfrac12 gt^2 \), \( v = \sqrt{2gh} \) ⚡ Shortcut: thrown up at \(u\): maximum height \( \dfrac{u^2}{2g} \), time to top \( \dfrac{u}{g} \), time of flight \( \dfrac{2u}{g} \)
- **Distance in the nth second:** \( s_n = u + \tfrac{a}{2}(2n - 1) \)

## Projectiles
- **Time of flight:** \( T = \dfrac{2u\sin\theta}{g} \) ⚡ Where: \(u\) = launch speed, \(\theta\) = angle above the horizontal
- **Greatest height:** \( H = \dfrac{u^2\sin^2\theta}{2g} \)
- **Range:** \( R = \dfrac{u^2\sin 2\theta}{g} \) ⚡ Shortcut: greatest range at \(45^\circ\), \( R_{\max} = \dfrac{u^2}{g} \); angles \(\theta\) and \(90^\circ - \theta\) give the same range
- **Thrown horizontally from height h:** time \( t = \sqrt{\dfrac{2h}{g}} \), horizontal distance \( = ut \) ⚡ Shortcut: horizontal speed never changes; only the vertical motion feels gravity

## Motion in a circle
- **Angular speed:** \( \omega = \dfrac{\theta}{t} = \dfrac{2\pi}{T} = 2\pi f \) · \( v = \omega r \) ⚡ Where: \(T\) = period, \(f\) = frequency, \(r\) = radius
- **Centripetal acceleration and force:** \( a = \dfrac{v^2}{r} = \omega^2 r \) · \( F = \dfrac{mv^2}{r} = m\omega^2 r \) ⚡ Shortcut: double the speed → four times the force; the force points to the centre
- **Vertical circle (string):** tension at the bottom \( T = \dfrac{mv^2}{r} + mg \), at the top \( T = \dfrac{mv^2}{r} - mg \)
- **Banking / bends:** friction or the horizontal part of the normal reaction supplies the centripetal force

## Simple harmonic motion (S.H.M)
- **Definition:** \( a = -\omega^2 x \) (acceleration proportional to displacement, towards the centre) ⚡ Where: \(x\) = displacement from the centre, \(\omega\) = angular frequency
- **Speed:** \( v = \omega\sqrt{A^2 - x^2} \) · maximum speed \( v_{\max} = \omega A \) · maximum acceleration \( \omega^2 A \) ⚡ Where: \(A\) = amplitude ⚡ Shortcut: speed greatest at the centre, acceleration greatest at the ends
- **Simple pendulum:** \( T = 2\pi\sqrt{\dfrac{l}{g}} \) ⚡ Where: \(l\) = length ⚡ Shortcut: mass and amplitude do not matter; four times the length → twice the period
- **Mass on a spring:** \( T = 2\pi\sqrt{\dfrac{m}{k}} \) ⚡ Where: \(k\) = spring constant
- **Energy in SHM:** total \( E = \tfrac12 m\omega^2 A^2 \) (swaps between kinetic and potential)
- **Resonance:** large amplitude when the driving frequency equals the natural frequency

## Gravitational field
- **Newton's law:** \( F = \dfrac{Gm_1m_2}{r^2} \) ⚡ Where: \( G = 6.67 \times 10^{-11}\ \text{N m}^2\text{kg}^{-2} \), \(r\) = distance between centres ⚡ Shortcut: double the distance → a quarter of the force
- **Field strength:** \( g = \dfrac{GM}{r^2} = \dfrac{F}{m} \) ⚡ Shortcut: at height \(h\) above the Earth, \( g' = g\left(\dfrac{R}{R + h}\right)^2 \)
- **Potential:** \( V = -\dfrac{GM}{r} \) · potential energy \( = -\dfrac{GMm}{r} \)
- **Escape velocity:** \( v_e = \sqrt{2gR} = \sqrt{\dfrac{2GM}{R}} \) ⚡ Shortcut: Earth ≈ \( 11.2\ \text{km s}^{-1} \)
- **Satellites:** orbital speed \( v = \sqrt{\dfrac{GM}{r}} \) · Kepler's third law \( T^2 \propto r^3 \) ⚡ Shortcut: a geostationary satellite has a period of 24 hours
- **Weight:** \( W = mg \) (mass stays the same everywhere, weight changes)

## Equilibrium of particles
- **Conditions:** resultant force = 0 (sum of forces in any direction = 0)
- **Lami's theorem (three forces):** \( \dfrac{F_1}{\sin\alpha} = \dfrac{F_2}{\sin\beta} = \dfrac{F_3}{\sin\gamma} \) ⚡ Where: each angle is the one between the other two forces ⚡ Shortcut: or draw the triangle of forces: three forces in equilibrium form a closed triangle
- **Equilibrant:** equal in size and opposite in direction to the resultant
- **Inclined plane:** along the slope \( mg\sin\theta \), into the slope \( mg\cos\theta \) ⚡ Where: \(\theta\) = angle of the slope

## Principle of moments
- **Moment:** \( \text{moment} = F \times d \) ⚡ Where: \(d\) = perpendicular distance from the pivot to the line of the force
- **Principle:** sum of clockwise moments = sum of anticlockwise moments (in equilibrium) ⚡ Shortcut: take moments about the unknown force you do not want, so it drops out
- **Couple:** two equal, opposite, parallel forces; moment of couple \( = F \times \) distance between them
- **Uniform rule:** its weight acts at its centre (the 50 cm mark of a metre rule)

## Equilibrium of rigid bodies
- **Conditions:** resultant force = 0 and resultant moment about any point = 0
- **Parallel forces:** upward forces = downward forces ⚡ Shortcut: plank on two supports: take moments about one support to get the other reaction
- **Types of equilibrium:** stable (returns), unstable (falls further), neutral (stays in the new position)

## Centre of gravity and stability
- **Centre of gravity:** the point where the whole weight seems to act
- **Stability:** low centre of gravity and wide base → more stable ⚡ Shortcut: a body topples when the vertical line through its centre of gravity falls outside its base
- **Finding it:** hang the lamina from two points; the plumb lines cross at the centre of gravity

## Friction
- **Limiting friction:** \( F = \mu R \) ⚡ Where: \(\mu\) = coefficient of friction, \(R\) = normal reaction
- **On a slope at the point of slipping:** \( \mu = \tan\theta \) ⚡ Where: \(\theta\) = angle of repose ⚡ Shortcut: \(\mu\) does not depend on the area of contact
- **Static vs kinetic:** static (starting) friction > kinetic (sliding) friction > rolling friction
- **Reducing friction:** lubricants, ball bearings, streamlining, smooth surfaces

## Work, energy and power
- **Work:** \( W = Fs\cos\theta \) ⚡ Where: \(s\) = distance moved, \(\theta\) = angle between force and motion ⚡ Shortcut: no movement, or force at \(90^\circ\) to the motion → no work
- **Energy:** kinetic \( E_k = \tfrac12 mv^2 \) · potential \( E_p = mgh \) · spring \( \tfrac12 ke^2 \) ⚡ Shortcut: dropped from height \(h\): \( v = \sqrt{2gh} \) (mass cancels)
- **Power:** \( P = \dfrac{W}{t} = Fv \) ⚡ Shortcut: lifting at steady speed: \( P = mgv \)
- **Kinetic energy and momentum:** \( E_k = \dfrac{p^2}{2m} \) ⚡ Shortcut: doubling the speed quadruples the kinetic energy
- **Efficiency:** \( \dfrac{\text{useful output}}{\text{input}} \times 100\% \)
- **Work–energy:** work done by the resultant force = change in kinetic energy

## Energy and society
- **Sources:** non-renewable (coal, oil, natural gas, nuclear) · renewable (solar, wind, water/hydro, biomass, geothermal, tidal)
- **Nigeria:** hydro at Kainji, Jebba and Shiroro; gas-fired thermal stations
- **Effects of energy use:** pollution, greenhouse gases and global warming, oil spills, acid rain ⚡ Shortcut: renewable = it will not run out (the sun, wind and water keep coming)
- **Conservation of energy:** energy is neither created nor destroyed, only changed from one form to another

## Energy production
- **Power stations:** chemical (fuel) → heat → steam → kinetic (turbine) → electrical (generator)
- **Hydro:** potential energy of water → kinetic → electrical ⚡ Shortcut: power from falling water \( P = \dfrac{mgh}{t} \) (× efficiency)
- **Solar cells:** light → electrical · **nuclear:** mass → energy, \( E = mc^2 \) ⚡ Where: \(c = 3 \times 10^8\ \text{m s}^{-1}\)
- **Cells and batteries:** chemical → electrical

## Simple machines
- **Mechanical advantage:** \( MA = \dfrac{\text{load}}{\text{effort}} \) · **velocity ratio** \( VR = \dfrac{\text{distance moved by effort}}{\text{distance moved by load}} \) · **efficiency** \( = \dfrac{MA}{VR} \times 100\% \)
- **Velocity ratios:** pulley system = number of supporting strands · inclined plane \( = \dfrac{1}{\sin\theta} = \dfrac{\text{length}}{\text{height}} \) · screw jack \( = \dfrac{2\pi r}{p} \) · wheel and axle \( = \dfrac{R}{r} \) ⚡ Where: \(p\) = pitch, \(r\) or \(R\) = radius of the handle/wheel, \(r\) = radius of the axle
- **Gears:** \( VR = \dfrac{\text{teeth on driven wheel}}{\text{teeth on driving wheel}} \)
- **Levers:** 1st class (pivot in the middle: see-saw), 2nd class (load in the middle: wheelbarrow), 3rd class (effort in the middle: forearm, tongs) ⚡ Shortcut: "FLE 123" — Fulcrum, Load, Effort in the middle for classes 1, 2, 3
- **Ideal machine:** efficiency 100% so \( MA = VR \) ⚡ Shortcut: efficiency is always less than 100% because of friction and the weight of moving parts

## Elasticity
- **Hooke's law:** \( F = ke \) ⚡ Where: \(k\) = force constant, \(e\) = extension (up to the elastic limit)
- **Stress, strain, Young's modulus:** stress \( = \dfrac{F}{A} \) · strain \( = \dfrac{e}{l} \) · \( E = \dfrac{Fl}{Ae} \) ⚡ Where: \(A\) = cross-section area, \(l\) = original length
- **Energy stored:** \( W = \tfrac12 Fe = \tfrac12 ke^2 \) (area under the force–extension graph)
- **Springs:** in series \( \dfrac1k = \dfrac1{k_1} + \dfrac1{k_2} \) · in parallel \( k = k_1 + k_2 \) ⚡ Shortcut: two equal springs: series → half as stiff (double extension), parallel → twice as stiff (half extension)
- **Graph:** proportional limit → elastic limit → yield point → breaking point

## Atmospheric pressure
- **Value:** about \( 1.01 \times 10^5\ \text{Pa} = 760\ \text{mmHg} \) at sea level
- **Barometer:** \( P = \rho gh \) ⚡ Where: \(h\) = height of the mercury column ⚡ Shortcut: a water barometer would need about 10 m of water
- **Pressure falls with height** — used in altimeters; siphon, syringe, drinking straw and rubber sucker all work by atmospheric pressure
- **Aneroid barometer:** no liquid; a partly emptied metal box

## Pressure in liquids
- **Pressure at depth:** \( P = h\rho g \) ⚡ Where: \(h\) = depth, \(\rho\) = density of the liquid ⚡ Shortcut: total pressure under water \( = P_{\text{atm}} + h\rho g \)
- **Facts:** pressure acts equally in all directions, rises with depth, does not depend on the shape of the container
- **Pascal's principle (hydraulic press):** \( \dfrac{F_1}{A_1} = \dfrac{F_2}{A_2} \) ⚡ Shortcut: force ratio = (diameter ratio)²
- **Manometer:** pressure difference \( = h\rho g \)
- **U-tube with two liquids:** \( h_1\rho_1 = h_2\rho_2 \)

## Liquids at rest
- **Archimedes' principle:** upthrust = weight of fluid displaced \( = V\rho g \) ⚡ Where: \(V\) = volume submerged
- **Floating:** weight of the body = upthrust (weight of fluid displaced) ⚡ Shortcut: fraction submerged \( = \dfrac{\rho_{\text{body}}}{\rho_{\text{liquid}}} \)
- **Relative density:** \( \dfrac{\text{weight in air}}{\text{weight in air} - \text{weight in water}} \)
- **Hydrometer:** floats higher in denser liquids

## Temperature and its measurement
- **Kelvin:** \( T = \theta + 273 \) ⚡ Where: \(\theta\) = temperature in °C
- **Thermometer scale:** \( \theta = \dfrac{X_\theta - X_0}{X_{100} - X_0} \times 100 \) ⚡ Where: \(X\) = the thermometric property (length, resistance …) at the ice point (0), steam point (100) and θ ⚡ Shortcut: "fraction of the way from ice point to steam point × 100"
- **Fahrenheit:** \( F = \tfrac95 C + 32 \) ⚡ Shortcut: −40 is the same on both scales
- **Types:** mercury (−39 to 357 °C), alcohol (low temperatures), thermocouple (very high, quick changes), resistance, constant-volume gas (standard), clinical (35–43 °C, has a constriction)

## Quantity of heat
- **Heat:** \( Q = mc\Delta\theta \) ⚡ Where: \(c\) = specific heat capacity, \(\Delta\theta\) = temperature change
- **Heat capacity:** \( C = mc \)
- **Method of mixtures:** heat lost by hot body = heat gained by cold body ⚡ Shortcut: equal masses of the same liquid → final temperature is the average
- **Electrical heating:** \( IVt = mc\Delta\theta \) ⚡ Shortcut: power × time = heat
- **Water:** \( c = 4200\ \text{J kg}^{-1}\text{K}^{-1} \) (high — good coolant)

## Change of state
- **Latent heat:** \( Q = mL \) ⚡ Where: \(L\) = specific latent heat (fusion for melting, vaporisation for boiling)
- **Ice to steam:** \( Q = mL_f + mc\Delta\theta + mL_v \) ⚡ Shortcut: temperature stays constant while the state changes
- **Values:** ice \( L_f \approx 3.36 \times 10^5\ \text{J kg}^{-1} \) · steam \( L_v \approx 2.26 \times 10^6\ \text{J kg}^{-1} \)
- **Impurities and pressure:** impurities lower the melting point and raise the boiling point; higher pressure raises the boiling point (pressure cooker)
- **Evaporation:** happens at any temperature at the surface, and cools

## Solids
- **Linear expansivity:** \( \alpha = \dfrac{\Delta l}{l_0\Delta\theta} \) · new length \( l = l_0(1 + \alpha\Delta\theta) \) ⚡ Where: \(l_0\) = original length
- **Area and volume:** \( \beta = 2\alpha \) · \( \gamma = 3\alpha \) ⚡ Shortcut: area expansivity twice, volume expansivity three times the linear
- **Uses and problems:** bimetallic strip (thermostat), gaps in rails, loose telegraph wires, rivets
- **Crystalline vs amorphous:** crystals have a sharp melting point and regular arrangement

## Liquids
- **Real and apparent expansivity:** \( \gamma_{\text{real}} = \gamma_{\text{apparent}} + \gamma_{\text{container}} \)
- **Anomalous expansion of water:** water contracts from 0 to 4 °C, so it is densest at 4 °C ⚡ Shortcut: ponds freeze from the top; fish live in the 4 °C water below
- **Surface tension:** explains floating needles, round drops, capillary rise · detergents and heat reduce it
- **Capillarity:** water rises in a narrow tube (adhesion > cohesion); mercury falls (cohesion > adhesion)
- **Viscosity:** internal friction; falls as temperature rises · terminal velocity when drag + upthrust = weight

## Gas laws
- **Boyle's law (T constant):** \( P_1V_1 = P_2V_2 \)
- **Charles' law (P constant):** \( \dfrac{V_1}{T_1} = \dfrac{V_2}{T_2} \) · **pressure law (V constant):** \( \dfrac{P_1}{T_1} = \dfrac{P_2}{T_2} \) ⚡ Where: \(T\) = temperature in kelvin ⚡ Shortcut: always change °C to K first
- **General gas law:** \( \dfrac{P_1V_1}{T_1} = \dfrac{P_2V_2}{T_2} \) · ideal gas \( PV = nRT \) ⚡ Where: \(n\) = moles, \( R = 8.31\ \text{J mol}^{-1}\text{K}^{-1} \)
- **Cubic expansivity of a gas:** \( \tfrac{1}{273}\ \text{K}^{-1} \)

## Vapours
- **Saturated vapour pressure (SVP):** the pressure of a vapour in contact with its liquid; rises with temperature, does not depend on volume
- **Boiling:** when SVP = external pressure ⚡ Shortcut: lower pressure (mountain top) → lower boiling point
- **Relative humidity:** \( \dfrac{\text{SVP at dew point}}{\text{SVP at air temperature}} \times 100\% \)
- **Dew point:** the temperature at which the air becomes saturated · unsaturated vapours obey the gas laws (roughly), saturated ones do not

## Molecular nature of matter
- **Evidence for molecules:** Brownian motion, diffusion ⚡ Shortcut: smoke particles in air dance randomly → air molecules hit them
- **Forces:** cohesion (like molecules), adhesion (unlike molecules)
- **States:** solid (fixed positions, vibrate), liquid (close, move around), gas (far apart, fast, random)
- **Size of a molecule (oil film):** thickness \( = \dfrac{\text{volume of drop}}{\text{area of film}} \)

## Kinetic theory
- **Gas pressure:** molecules hit the walls and change momentum · \( P = \tfrac13 \rho\overline{c^2} \) ⚡ Where: \( \overline{c^2} \) = mean square speed
- **Temperature:** average kinetic energy \( \tfrac12 m\overline{c^2} = \tfrac32 kT \) ⚡ Shortcut: r.m.s. speed \( \propto \sqrt{T} \); four times the kelvin temperature → twice the speed
- **Explains:** Boyle's law (smaller volume → more hits), evaporation cooling (fastest molecules leave), diffusion

## Heat transfer
- **Conduction:** through solids, particle to particle (metals best) · **convection:** fluids move (land and sea breezes) · **radiation:** no medium needed (sun's heat)
- **Thermal conduction rate:** \( \dfrac{Q}{t} = \dfrac{kA\Delta\theta}{l} \) ⚡ Where: \(k\) = thermal conductivity, \(l\) = thickness
- **Radiation:** dull black surfaces absorb and emit best; shiny white surfaces reflect ⚡ Shortcut: vacuum flask stops all three: vacuum (conduction and convection), silvering (radiation), stopper
- **Sea breeze** by day (land hotter), land breeze at night

## Production and propagation
- **Wave equation:** \( v = f\lambda \) · \( f = \dfrac1T \) ⚡ Where: \(v\) = wave speed, \(f\) = frequency, \(\lambda\) = wavelength, \(T\) = period ⚡ Shortcut: frequency never changes when a wave enters a new medium; speed and wavelength do
- **Waves carry energy, not matter** — the particles only vibrate about fixed positions
- **Progressive wave equation:** \( y = A\sin\left(\omega t - \dfrac{2\pi x}{\lambda}\right) \)
- **Phase difference:** \( \dfrac{2\pi x}{\lambda} \) ⚡ Where: \(x\) = distance between the two points

## Classification
- **Mechanical waves** need a medium (sound, water, waves on strings) · **electromagnetic waves** do not (light, radio, X-rays)
- **Transverse:** vibration at right angles to the direction of travel (light, water, strings) · **longitudinal:** vibration along the direction (sound, spring pushed and pulled) ⚡ Shortcut: longitudinal waves have compressions and rarefactions; only transverse waves can be polarised
- **Stationary waves:** nodes and antinodes; distance between neighbouring nodes \( = \dfrac{\lambda}{2} \)

## Characteristics/properties
- **Properties:** reflection, refraction, diffraction, interference, polarisation (transverse only)
- **Diffraction:** most spread when the gap is about the wavelength
- **Interference:** constructive when the path difference is \( n\lambda \), destructive when \( \left(n + \tfrac12\right)\lambda \)
- **Young's double slit:** fringe spacing \( y = \dfrac{\lambda D}{d} \) ⚡ Where: \(D\) = slit–screen distance, \(d\) = slit separation ⚡ Shortcut: closer slits or longer waves → wider fringes
- **Diffraction grating:** \( d\sin\theta = n\lambda \)

## Propagation of sound waves
- **Needs a medium:** fastest in solids, slowest in gases; cannot travel in a vacuum (bell-jar experiment)
- **Speed in air** ≈ \( 330\text{–}340\ \text{m s}^{-1} \); rises with temperature, \( v \propto \sqrt{T} \) (kelvin), not affected by pressure
- **Echo:** \( v = \dfrac{2d}{t} \) ⚡ Where: \(d\) = distance to the reflector, \(t\) = time for the echo ⚡ Shortcut: the sound goes there AND back, so double the distance
- **Uses of echoes:** sonar (depth of sea), ultrasound scans

## Characteristics of sound waves
- **What we hear:** pitch ↔ frequency · loudness ↔ amplitude · quality (timbre) ↔ overtones
- **Strings:** \( f = \dfrac{1}{2l}\sqrt{\dfrac{T}{\mu}} \) ⚡ Where: \(l\) = vibrating length, \(T\) = tension, \(\mu\) = mass per unit length ⚡ Shortcut: four times the tension → double the frequency; half the length → double the frequency
- **Closed pipe:** fundamental \( f_0 = \dfrac{v}{4l} \), only odd harmonics (\( f_0, 3f_0, 5f_0 \)) · **open pipe:** \( f_0 = \dfrac{v}{2l} \), all harmonics
- **Resonance tube:** \( v = 2f(l_2 - l_1) \) ⚡ Where: \(l_1, l_2\) = first and second resonance lengths; end correction \( c = \dfrac{l_2 - 3l_1}{2} \)
- **Beats:** beat frequency \( = |f_1 - f_2| \)
- **Doppler effect:** pitch rises as the source comes closer, falls as it moves away

## Sources of light
- **Luminous** bodies make their own light (sun, lamp) · **non-luminous** bodies reflect light (moon, book)
- **Natural and artificial sources:** sun, stars · lamps, candles, lasers
- **Light travels** at \( 3 \times 10^8\ \text{m s}^{-1} \) in a vacuum ⚡ Shortcut: light from the sun takes about 8 minutes to reach the Earth

## Propagation of light
- **Rectilinear propagation:** light travels in straight lines → shadows, eclipses, pinhole camera
- **Pinhole camera:** magnification \( = \dfrac{\text{image height}}{\text{object height}} = \dfrac{\text{image distance}}{\text{object distance}} \) ⚡ Shortcut: the image is real, inverted and gets blurred when the hole is widened
- **Shadows:** a point source gives an umbra only; an extended source gives umbra and penumbra
- **Eclipses:** solar (moon between sun and earth) · lunar (earth between sun and moon)

## Reflection of light
- **Laws:** angle of incidence = angle of reflection; both rays and the normal lie in one plane
- **Plane mirror image:** virtual, upright, same size, laterally inverted, as far behind as the object is in front ⚡ Shortcut: mirror turned through \(\theta\) → reflected ray turns through \(2\theta\)
- **Two mirrors at angle \(\theta\):** number of images \( n = \dfrac{360^\circ}{\theta} - 1 \) ⚡ Shortcut: parallel mirrors → endless images
- **Curved mirrors:** \( \dfrac1f = \dfrac1u + \dfrac1v \) · \( f = \dfrac r2 \) · magnification \( m = \dfrac vu \) ⚡ Where: \(u\) = object distance, \(v\) = image distance, \(f\) = focal length, \(r\) = radius of curvature ("real is positive")
- **Uses:** concave (shaving, torch and headlamp reflectors, dentists) · convex (driving mirrors: wide view)

## Refraction
- **Snell's law:** \( n = \dfrac{\sin i}{\sin r} = \dfrac{v_1}{v_2} = \dfrac{\lambda_1}{\lambda_2} \) ⚡ Where: \(i\) = angle in the first medium, \(r\) = angle in the second
- **Real and apparent depth:** \( n = \dfrac{\text{real depth}}{\text{apparent depth}} \) ⚡ Shortcut: displacement of the image \( = \text{real depth}\left(1 - \dfrac1n\right) \)
- **Critical angle:** \( \sin C = \dfrac1n \) ⚡ Shortcut: glass (\(n = 1.5\)) → \(C \approx 42^\circ\); total internal reflection when light goes from dense to less dense at more than \(C\)
- **Between two media:** \( n_1\sin\theta_1 = n_2\sin\theta_2 \)
- **Effects:** mirages, pools looking shallow, sticks looking bent

## Glass prism and lenses
- **Lens formula:** \( \dfrac1f = \dfrac1u + \dfrac1v \) · magnification \( m = \dfrac vu = \dfrac{\text{image height}}{\text{object height}} \) ⚡ Where: real distances positive; a diverging (concave) lens has negative \(f\)
- **Power:** \( P = \dfrac1f \) (f in metres, unit dioptre) ⚡ Shortcut: \( f = 25\ \text{cm} \to P = +4\ \text{D} \)
- **Converging lens images:** object beyond 2F → small, real, inverted · at 2F → same size · between F and 2F → magnified, real · inside F → magnified, virtual, upright (magnifying glass) ⚡ Shortcut: object at 2F gives image at 2F, so \( u = v = 2f \)
- **Prism:** \( A + D = i_1 + i_2 \) · minimum deviation \( n = \dfrac{\sin\frac{A + D_{\min}}{2}}{\sin\frac A2} \) ⚡ Where: \(A\) = angle of the prism, \(D\) = deviation
- **Lenses in contact:** \( \dfrac1F = \dfrac1{f_1} + \dfrac1{f_2} \) (powers add)

## Optical instruments
- **Simple magnifier:** \( m = \dfrac Df + 1 \) (image at the near point) ⚡ Where: \(D = 25\ \text{cm}\) = least distance of distinct vision
- **Compound microscope:** \( M = m_{\text{objective}} \times m_{\text{eyepiece}} \)
- **Astronomical telescope (normal adjustment):** \( M = \dfrac{f_o}{f_e} \), tube length \( f_o + f_e \) ⚡ Shortcut: long-focus objective, short-focus eyepiece
- **Eye defects:** short sight (myopia) → diverging (concave) lens · long sight (hypermetropia) → converging (convex) lens · presbyopia → bifocals
- **Camera vs eye:** the camera moves the lens to focus; the eye changes the shape of the lens (accommodation)

## Dispersion of light and colours
- **Spectrum:** red, orange, yellow, green, blue, indigo, violet ("ROYGBIV") · red is deviated least, violet most ⚡ Shortcut: violet has the shortest wavelength and the biggest refractive index
- **Primary colours of light:** red, green, blue · red + green = yellow · red + blue = magenta · blue + green = cyan · all three = white
- **Complementary colours** give white when added: red–cyan, green–magenta, blue–yellow
- **Coloured objects:** a body looks the colour it reflects ⚡ Shortcut: a red shirt under blue light looks black
- **Pigments** subtract: yellow paint + blue paint = green

## Electromagnetic spectrum
- **Order (long wavelength to short):** radio, microwaves, infrared, visible, ultraviolet, X-rays, gamma rays ⚡ Shortcut: "Rich Men In Vegas Use eXpensive Gadgets"; frequency and energy rise along the list
- **All travel at \( 3 \times 10^8\ \text{m s}^{-1} \) in a vacuum:** \( c = f\lambda \)
- **Uses:** radio (communication) · microwaves (cooking, radar) · infrared (remote controls, heating) · ultraviolet (sterilising, vitamin D) · X-rays (bones) · gamma (killing cancer cells, sterilising)

## Electrostatics
- **Coulomb's law:** \( F = \dfrac{kq_1q_2}{r^2} = \dfrac{q_1q_2}{4\pi\varepsilon_0 r^2} \) ⚡ Where: \( k = 9 \times 10^9\ \text{N m}^2\text{C}^{-2} \) ⚡ Shortcut: double the distance → a quarter of the force
- **Electric field:** \( E = \dfrac Fq = \dfrac{kQ}{r^2} \) · uniform field between plates \( E = \dfrac Vd \)
- **Potential:** \( V = \dfrac{kQ}{r} \) · work to move a charge \( W = qV \) ⚡ Shortcut: \( 1\ \text{eV} = 1.6 \times 10^{-19}\ \text{J} \)
- **Charging:** by friction, contact, induction; like charges repel · charge gathers at sharp points (lightning conductor)
- **Gold-leaf electroscope:** detects charge and its sign

## Capacitors
- **Capacitance:** \( C = \dfrac QV \) · parallel plates \( C = \dfrac{\varepsilon A}{d} \) ⚡ Where: \(A\) = plate area, \(d\) = separation, \(\varepsilon\) = permittivity of the material between the plates
- **Series:** \( \dfrac1C = \dfrac1{C_1} + \dfrac1{C_2} \) · **parallel:** \( C = C_1 + C_2 \) ⚡ Shortcut: the opposite of resistors; two equal in series → half, in parallel → double
- **Energy stored:** \( W = \tfrac12 CV^2 = \tfrac12 QV = \dfrac{Q^2}{2C} \)
- **Series capacitors** carry the same charge; parallel ones have the same voltage

## Electric cells
- **e.m.f. and internal resistance:** \( E = I(R + r) \) · terminal p.d. \( V = E - Ir \) ⚡ Where: \(E\) = e.m.f., \(r\) = internal resistance, \(R\) = external resistance ⚡ Shortcut: lost volts \( = Ir \); on open circuit \( V = E \)
- **Cells in series:** e.m.f.s add, internal resistances add · **identical cells in parallel:** e.m.f. = one cell, \( r_{\text{total}} = \dfrac rn \)
- **Primary cells** (Leclanché, dry cell: not rechargeable) · **secondary cells** (lead–acid, nickel–iron: rechargeable)
- **Defects of simple cells:** polarisation (hydrogen bubbles; cured by manganese(IV) oxide) and local action (impure zinc; cured by amalgamating)
- **Maximum power** is given to the load when \( R = r \)

## Current electricity
- **Charge and current:** \( Q = It \) · **Ohm's law** \( V = IR \)
- **Resistivity:** \( R = \dfrac{\rho l}{A} \) ⚡ Where: \(\rho\) = resistivity, \(l\) = length, \(A\) = cross-section area ⚡ Shortcut: stretch a wire to double length → resistance × 4 (length doubles, area halves)
- **Series:** \( R = R_1 + R_2 + \dots \) · **parallel:** \( \dfrac1R = \dfrac1{R_1} + \dfrac1{R_2} + \dots \) ⚡ Shortcut: two in parallel \( = \dfrac{R_1R_2}{R_1 + R_2} \) ("product over sum"); \(n\) equal resistors in parallel \( = \dfrac Rn \)
- **Meters:** shunt for an ammeter \( r_s = \dfrac{I_g r_g}{I - I_g} \) · multiplier for a voltmeter \( R_m = \dfrac{V}{I_g} - r_g \) ⚡ Where: \(I_g, r_g\) = galvanometer full-scale current and resistance
- **Wheatstone bridge / metre bridge:** \( \dfrac PQ = \dfrac RS \) · \( \dfrac{R_1}{R_2} = \dfrac{l_1}{100 - l_1} \)
- **Potentiometer:** \( \dfrac{E_1}{E_2} = \dfrac{l_1}{l_2} \)
- **Temperature coefficient:** \( R_\theta = R_0(1 + \alpha\theta) \)

## Electrical energy and power
- **Energy:** \( W = IVt = I^2Rt = \dfrac{V^2}{R}t \) · **power** \( P = IV = I^2R = \dfrac{V^2}{R} \) ⚡ Shortcut: same voltage (parallel at home) → lower resistance gives more power
- **Cost:** energy (kWh) = power (kW) × time (h); cost = kWh × price per unit ⚡ Shortcut: 1 kWh \( = 3.6 \times 10^6\ \text{J} \)
- **Fuse rating:** \( I = \dfrac PV \), choose the next fuse above ⚡ Shortcut: a 2 kW kettle on 240 V takes 8.3 A → use a 13 A fuse
- **Heating effect uses:** electric iron, kettle, fuse, filament lamp
- **Power lines:** transmitted at high voltage (small current) to cut \( I^2R \) losses

## Magnets and magnetic fields
- **Poles:** like poles repel, unlike attract · field lines go from N to S outside the magnet · the test for a magnet is repulsion
- **Earth's field:** angle of dip (between the field and the horizontal) · declination (between magnetic and geographic north)
- **Magnetisation:** stroking, electric current (solenoid with d.c.) · **demagnetisation:** heating, hammering, a.c. in a solenoid
- **Soft iron vs steel:** soft iron magnetises and loses it easily (electromagnets, transformer cores); steel keeps it (permanent magnets) ⚡ Shortcut: domain theory: magnetising lines the domains up
- **Field of a straight wire:** right-hand grip rule gives the direction; \( B = \dfrac{\mu_0 I}{2\pi r} \)
- **Solenoid:** \( B = \mu_0 nI \) ⚡ Where: \(n\) = turns per metre

## Force on a current-carrying conductor
- **Force on a wire:** \( F = BIl\sin\theta \) ⚡ Where: \(B\) = magnetic flux density, \(l\) = length in the field, \(\theta\) = angle between wire and field ⚡ Shortcut: wire parallel to the field → no force
- **Fleming's left-hand rule (motors):** First finger = Field, seCond finger = Current, thuMb = Motion
- **Force on a moving charge:** \( F = qvB\sin\theta \)
- **Parallel wires:** currents in the same direction attract, opposite directions repel
- **D.C. motor:** split-ring commutator reverses the current each half-turn · moving-coil galvanometer uses the same force

## Electromagnetic induction
- **Faraday's law:** \( E = -N\dfrac{\Delta\Phi}{\Delta t} \) · flux \( \Phi = BA\cos\theta \) ⚡ Where: \(N\) = number of turns, \(\Phi\) = magnetic flux
- **Lenz's law:** the induced current opposes the change that causes it
- **Moving rod:** \( E = Blv \) ⚡ Where: \(v\) = speed of the rod at right angles to the field
- **Fleming's right-hand rule (generators):** same finger meanings as the left-hand rule
- **A.C. generator:** slip rings · peak e.m.f. \( E_0 = NBA\omega \)
- **Transformer:** \( \dfrac{V_s}{V_p} = \dfrac{N_s}{N_p} = \dfrac{I_p}{I_s} \) (ideal) · efficiency \( = \dfrac{V_sI_s}{V_pI_p} \times 100\% \) ⚡ Shortcut: step-up raises voltage and lowers current; power in = power out (ideal); works only with a.c.

## Inductance
- **Self-inductance:** \( E = -L\dfrac{\Delta I}{\Delta t} \) ⚡ Where: \(L\) = inductance (henry, H)
- **Energy stored:** \( W = \tfrac12 LI^2 \)
- **Mutual inductance:** a changing current in one coil induces an e.m.f. in a nearby coil (the basis of transformers)
- **Inductors** oppose changes in current; a spark appears when an inductive circuit is broken ⚡ Shortcut: an inductor blocks a.c. more at high frequency, passes d.c. easily

## Eddy current
- **Eddy currents:** currents induced inside solid metal in a changing field; they waste energy as heat
- **Reducing them:** laminated (thin, insulated sheets) transformer cores ⚡ Shortcut: laminate the core to cut eddy-current loss
- **Uses:** induction furnaces and cookers, metal detectors, electromagnetic braking, damping of meters
- **Transformer losses:** eddy currents, hysteresis (soft iron cuts it), copper (I²R: thick wires), flux leakage

## Simple a.c. circuits
- **r.m.s. values:** \( I_{\text{rms}} = \dfrac{I_0}{\sqrt2} \approx 0.707I_0 \) · \( V_{\text{rms}} = \dfrac{V_0}{\sqrt2} \) ⚡ Where: \(I_0, V_0\) = peak values ⚡ Shortcut: mains 240 V r.m.s. has a peak of about 340 V
- **Reactance:** inductive \( X_L = 2\pi fL \) · capacitive \( X_C = \dfrac{1}{2\pi fC} \)
- **Impedance (series RLC):** \( Z = \sqrt{R^2 + (X_L - X_C)^2} \) · \( I = \dfrac VZ \) · phase angle \( \tan\phi = \dfrac{X_L - X_C}{R} \)
- **Resonance:** \( X_L = X_C \), \( f_0 = \dfrac{1}{2\pi\sqrt{LC}} \), \( Z = R \) (current greatest) ⚡ Shortcut: at resonance the circuit behaves like the resistor alone
- **Phase:** in an inductor the voltage leads the current by 90°; in a capacitor the current leads by 90° ("CIVIL": C — I leads V, V leads I — L)
- **Power:** \( P = I_{\text{rms}}V_{\text{rms}}\cos\phi \); pure L or C use no average power

## Gases
- **Conduction through gases:** gases conduct at low pressure and high voltage (discharge tubes)
- **Cathode rays:** streams of electrons; travel in straight lines, bent by electric and magnetic fields, cause fluorescence
- **Uses:** fluorescent tubes, neon signs, cathode-ray oscilloscope (CRO), old TV tubes
- **Electron energy:** \( eV = \tfrac12 mv^2 \) ⚡ Where: \(V\) = accelerating voltage, \(e = 1.6 \times 10^{-19}\ \text{C}\) ⚡ Shortcut: \( v = \sqrt{\dfrac{2eV}{m}} \)

## Elementary modern physics
- **Photon energy:** \( E = hf = \dfrac{hc}{\lambda} \) ⚡ Where: \( h = 6.6 \times 10^{-34}\ \text{J s} \)
- **Photoelectric effect:** \( hf = W_0 + \tfrac12 mv_{\max}^2 \) · threshold \( f_0 = \dfrac{W_0}{h} \) · stopping potential \( eV_s = \tfrac12 mv_{\max}^2 \) ⚡ Where: \(W_0\) = work function ⚡ Shortcut: brighter light → more electrons; higher frequency → faster electrons
- **Energy levels:** \( hf = E_2 - E_1 \) (atom emits a photon when an electron drops) · hydrogen \( E_n = -\dfrac{13.6}{n^2}\ \text{eV} \)
- **Radioactivity:** alpha (He nucleus, stopped by paper, most ionising) · beta (fast electron, stopped by aluminium) · gamma (e.m. wave, reduced by lead) ⚡ Shortcut: alpha decay: mass − 4, atomic number − 2; beta decay: mass same, atomic number + 1
- **Half-life:** \( N = N_0\left(\tfrac12\right)^{t/T} \) ⚡ Where: \(T\) = half-life ⚡ Shortcut: after 3 half-lives \(\tfrac18\) is left; \( \lambda T = 0.693 \)
- **Nuclear energy:** \( E = \Delta m c^2 \); 1 u ≈ 931 MeV · fission (splitting uranium: reactors) · fusion (joining light nuclei: the sun)
- **X-rays:** made when fast electrons hit a metal target · \( eV = hf_{\max} \)
- **Wave–particle duality:** \( \lambda = \dfrac hp = \dfrac{h}{mv} \)

## Introductory electronics
- **Semiconductors:** silicon, germanium; n-type (donor impurity, e.g. phosphorus: extra electrons) · p-type (acceptor, e.g. boron: holes) ⚡ Shortcut: resistance of a semiconductor falls as temperature rises
- **p–n diode:** conducts in forward bias only → rectification (half-wave: one diode; full-wave: bridge of four)
- **Transistor:** \( I_E = I_B + I_C \) · current gain \( \beta = \dfrac{I_C}{I_B} \) ⚡ Shortcut: a small base current controls a large collector current (amplifier and switch)
- **Logic gates:** AND (1 only if both 1) · OR (1 if either 1) · NOT (reverses) · NAND, NOR = AND, OR followed by NOT
- **Capacitor smoothing:** a capacitor across the output smooths rectified d.c.

## Fibre optics and lasers
- **Optical fibre:** light travels by total internal reflection; core has a higher refractive index than the cladding ⚡ Shortcut: needs angle of incidence > critical angle, \( \sin C = \dfrac{n_{\text{cladding}}}{n_{\text{core}}} \)
- **Uses of fibres:** telephone and internet signals, endoscopes (seeing inside the body)
- **Laser:** Light Amplification by Stimulated Emission of Radiation · light is monochromatic (one colour), coherent (in step), parallel and intense
- **Uses of lasers:** surgery, cutting metals, CD/DVD readers, barcode scanners, measuring distances
"""
