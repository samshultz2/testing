"""Exam shortcuts for each Physics part: quick ways to the answer in the
objective paper. Each becomes the last step of the part's "Easy ways to
remember"."""

S = {}

S['Units'] = """
## Exam shortcuts 🧠 "Break every unit into kg, m, s, A"
- Newton = kg m s⁻², joule = kg m² s⁻², watt = kg m² s⁻³ — write the base units of each option and compare.
- A unit named after a person is lower case in full (newton) but capital as a symbol (N).
- Prefixes: milli 10⁻³, micro 10⁻⁶, nano 10⁻⁹, kilo 10³, mega 10⁶, giga 10⁹ — convert before you calculate.
- 1 cm² = 10⁻⁴ m², 1 cm³ = 10⁻⁶ m³: square or cube the prefix too.
- If an option's unit is wrong, it is wrong — check units before numbers.
"""

S['Measuring instruments'] = """
## Exam shortcuts 🧠 "Main scale + (thimble × 0.01)"
- Vernier calliper reading = main scale + (coinciding vernier mark × 0.01 cm); accuracy 0.01 cm (0.1 mm).
- Micrometer screw gauge reading = sleeve + (thimble mark × 0.01 mm); accuracy 0.01 mm — the most precise for wire diameter.
- Metre rule: 0.1 cm; read at eye level to avoid parallax.
- Zero error: subtract a positive zero error, add a negative one.
- Pick the instrument by size: thin wire → micrometer; tube diameter → vernier; bench length → metre rule or tape.
"""

S['Physical quantities'] = """
## Exam shortcuts 🧠 "Base quantities: M L T I θ N J"
- Seven base quantities: mass, length, time, current, temperature, amount of substance, luminous intensity — everything else is derived.
- A quantity with direction (force, velocity, momentum, displacement, acceleration) is a vector; the rest are scalars.
- Density = mass ÷ volume; relative density has no unit.
- Weight changes with place; mass does not.
- When asked "which is a fundamental quantity", look for length, mass, time, current or temperature among the options.
"""

S['Dimensions and limitations'] = """
## Exam shortcuts 🧠 "Write [M L T] for each side"
- Dimensions: velocity LT⁻¹, acceleration LT⁻², force MLT⁻², energy ML²T⁻², power ML²T⁻³, pressure ML⁻¹T⁻², momentum MLT⁻¹.
- To check an equation, every term must have the same dimensions — an option that adds two different dimensions is wrong.
- To find powers (T ∝ lˣgʸ), equate the powers of M, L and T and solve.
- Pure numbers and angles have no dimensions, so dimensional analysis cannot find constants like 2π.
- Strain, refractive index and relative density are dimensionless.
"""

S['Scalars and vectors'] = """
## Exam shortcuts 🧠 "Range of the resultant: difference to sum"
- The resultant of two forces lies between their difference and their sum: 3 N and 4 N give 1 N to 7 N — reject options outside.
- At right angles: Pythagoras (3, 4 → 5); at 60° use R² = a² + b² + 2ab cos θ.
- Components: horizontal F cos θ, vertical F sin θ (θ from the horizontal).
- Two equal forces at 120° give a resultant equal to either force.
- Equilibrant = equal in size, opposite in direction to the resultant.
"""

S['Position, distance and displacement'] = """
## Exam shortcuts 🧠 "Displacement is straight line from start to finish"
- Around a full circle the distance is 2πr but the displacement is 0; half a circle gives displacement 2r.
- Walk 3 km east then 4 km north: distance 7 km, displacement 5 km.
- Average speed = total distance ÷ total time; average velocity = displacement ÷ time.
- Equal distances at two speeds: average speed = 2uv ÷ (u + v), not (u + v) ÷ 2.
- Bearings of displacement are measured clockwise from north.
"""

S["Newton's laws of motion"] = """
## Exam shortcuts 🧠 "Net force = ma, always the net"
- Lift problems: going up accelerating, R = m(g + a); going down accelerating, R = m(g − a); free fall R = 0.
- Impulse = Ft = change in momentum (mv − mu); the area under a force–time graph.
- Recoil: m₁v₁ = m₂v₂ (gun and bullet); the lighter body moves faster.
- Perfectly inelastic (stick together): v = (m₁u₁ + m₂u₂) ÷ (m₁ + m₂).
- Elastic collisions conserve kinetic energy too; inelastic conserve momentum only.
- Action and reaction act on different bodies, so they never cancel.
"""

S['Types and causes of motion'] = """
## Exam shortcuts 🧠 "Name the motion from the path"
- Straight line → translational (rectilinear); spinning → rotational; to and fro → oscillatory (vibratory); random → random (Brownian, gas molecules).
- A pendulum bob or a swing: oscillatory; a wheel: rotational plus translational if it rolls.
- Contact forces need touching (friction, tension, normal reaction); field forces act at a distance (gravity, magnetic, electric).
- Smoke particles in air show random (Brownian) motion.
- The cause of any change in motion is a net (resultant) force.
"""

S['Linear motion'] = """
## Exam shortcuts 🧠 "Pick the equation without the missing letter"
- v = u + at (no s); s = ut + ½at² (no v); v² = u² + 2as (no t); s = ½(u + v)t (no a).
- Velocity–time graph: slope = acceleration, area = distance.
- Starting from rest, distances in successive equal seconds go 1 : 3 : 5 : 7.
- Stopping distance ∝ u²: double the speed → four times the braking distance.
- Free fall from rest: v = gt, h = ½gt²; with g = 10, after 2 s v = 20 m/s, h = 20 m.
- Thrown up at u: time to the top = u ÷ g, max height = u² ÷ 2g.
"""

S['Projectiles'] = """
## Exam shortcuts 🧠 "Horizontal steady, vertical like free fall"
- Time of flight T = 2u sin θ ÷ g; max height H = u² sin² θ ÷ 2g; range R = u² sin 2θ ÷ g.
- Maximum range is at 45°: R = u² ÷ g.
- Angles θ and 90° − θ (30° and 60°) give the same range.
- At the top the vertical velocity is zero; the horizontal velocity u cos θ never changes.
- Thrown horizontally from height h: time = √(2h ÷ g), regardless of the horizontal speed.
"""

S['Motion in a circle'] = """
## Exam shortcuts 🧠 "Centripetal = mv²/r, towards the centre"
- a = v²/r = ω²r; F = mv²/r = mω²r; v = ωr; ω = 2π/T = 2πf.
- Double the speed → four times the force; double the radius (same v) → half the force.
- Revolutions per minute → ω: multiply by 2π, divide by 60.
- If the string breaks, the object flies off along the tangent.
- Bottom of a vertical circle: T = mg + mv²/r (greatest); top: T = mv²/r − mg.
"""

S['Simple harmonic motion (S.H.M)'] = """
## Exam shortcuts 🧠 "Max speed in the middle, max acceleration at the ends"
- a = −ω²x; v max = ωA (at the centre); a max = ω²A (at the ends).
- Pendulum T = 2π√(l/g): length × 4 → period × 2; mass does not matter.
- Spring T = 2π√(m/k): mass × 4 → period × 2.
- Speed at displacement x: v = ω√(A² − x²).
- Energy swaps between KE and PE; total energy ∝ A².
- Resonance: driving frequency = natural frequency → largest amplitude.
"""

S['Gravitational field'] = """
## Exam shortcuts 🧠 "Inverse square: double the distance, quarter the force"
- F = Gm₁m₂/r²; g = GM/R².
- At height h = R above the surface (distance 2R), g becomes g/4.
- Escape velocity = √(2gR) ≈ 11.2 km/s on Earth; orbital speed near the surface = √(gR).
- Weight on the Moon ≈ ⅙ of weight on Earth; mass unchanged.
- Gravitational potential V = −GM/r is negative and zero at infinity.
- Satellites in orbit are in free fall — that is why astronauts feel weightless.
"""

S['Equilibrium of particles'] = """
## Exam shortcuts 🧠 "Three forces in equilibrium make a closed triangle"
- Lami's theorem: each force ÷ sin(angle between the other two) is the same.
- Resolve: sum of horizontal components = 0, sum of vertical components = 0.
- A weight hung from the middle of a rope: 2T sin θ = W (θ from the horizontal) — a nearly straight rope needs huge tension.
- Block on a smooth slope: force along the slope = W sin θ; normal reaction = W cos θ.
- Equilibrant is equal and opposite to the resultant.
"""

S['Principle of moments'] = """
## Exam shortcuts 🧠 "Clockwise moments = anticlockwise moments"
- Take moments about the pivot (or the unknown force) to remove it from the equation.
- Uniform metre rule: its weight acts at the 50 cm mark.
- Moment = force × perpendicular distance; unit N m.
- See-saw: W₁d₁ = W₂d₂; 400 N at 2 m balances 800 N at 1 m.
- Couple moment = one force × the distance between them.
"""

S['Equilibrium of rigid bodies'] = """
## Exam shortcuts 🧠 "No net force and no net moment"
- Two conditions: sum of forces = 0 and sum of moments about any point = 0.
- Beam on two supports: take moments about one support to find the other reaction; reactions add to the total weight.
- A plank's weight acts at its centre of gravity (middle if uniform).
- Upward forces = downward forces gives the second unknown quickly.
- Ladder problems: the wall reaction is horizontal if the wall is smooth.
"""

S['Centre of gravity and stability'] = """
## Exam shortcuts 🧠 "Low and wide is stable"
- Stable: centre of gravity rises when tilted (cone on its base); unstable: it falls (cone on its tip); neutral: it stays level (cone on its side, ball).
- A body topples when the vertical line through its centre of gravity falls outside its base.
- Lower centre of gravity and wider base → more stable (buses carry luggage below, racing cars are low).
- Centre of gravity of a lamina: hang it from two points; the plumb lines cross at the C.G.
"""

S['Friction'] = """
## Exam shortcuts 🧠 "μ = F ÷ R"
- Limiting friction F = μR; on the level R = mg, so F = μmg.
- On a slope at the angle of repose, μ = tan θ.
- Static friction > kinetic (sliding) friction > rolling friction.
- Friction does not depend on the area of contact.
- Uniform velocity means applied force = friction (net force zero).
- Reduce friction: lubricants, ball bearings, streamlining; increase it: treads, sand on roads.
"""

S['Simple machines'] = """
## Exam shortcuts 🧠 "VR from distances, MA from forces"
- MA = load ÷ effort; VR = effort distance ÷ load distance; efficiency = MA ÷ VR × 100%.
- Pulleys: VR = number of rope sections supporting the load (block and tackle = total pulleys).
- Inclined plane: VR = 1 ÷ sin θ = length ÷ height.
- Screw jack: VR = 2πr ÷ pitch; wheel and axle: VR = R ÷ r; gears: VR = teeth on driven ÷ teeth on driver.
- Efficiency is always below 100% because of friction and the weight of moving parts; VR never changes, MA does.
"""

S['Elasticity'] = """
## Exam shortcuts 🧠 "Extension ∝ load up to the limit"
- Hooke's law F = ke; energy stored = ½Fe = ½ke².
- Young's modulus E = (F/A) ÷ (e/L) = FL ÷ Ae.
- Springs in series: extensions add (half the stiffness for two equal springs); in parallel: each takes half the load (double the stiffness).
- Same material, double the diameter → area × 4 → extension ÷ 4.
- Beyond the elastic limit the wire doesn't return to its length.
"""

S['Work, energy and power'] = """
## Exam shortcuts 🧠 "Power = work ÷ time = force × velocity"
- W = Fs cos θ; no work when the force is perpendicular to motion (carrying a load horizontally, circular motion).
- PE = mgh; KE = ½mv²; falling from h: v = √(2gh) (mass cancels).
- Double the speed → four times the KE.
- P = Fv: a car at constant speed — power = resisting force × speed.
- 1 kWh = 3.6 × 10⁶ J; 1 hp ≈ 746 W.
- Efficiency = useful output ÷ input × 100%.
"""

S['Energy and society'] = """
## Exam shortcuts 🧠 "Renewable: Sun, Water, Wind, Waves, Biomass, Geothermal"
- Renewable: solar, wind, hydro, tidal, geothermal, biomass; non-renewable: coal, oil, gas, nuclear fuels.
- Fossil fuels → greenhouse gases (CO₂) and acid rain (SO₂).
- Nuclear: no CO₂ but radioactive waste.
- Hydroelectric (Kainji, Jebba, Shiroro) converts PE of water to electrical energy.
- Energy is conserved but degraded — much ends as low-grade heat.
"""

S['Energy production'] = """
## Exam shortcuts 🧠 "Follow the chain of conversions"
- Dynamo/generator: mechanical → electrical; motor: electrical → mechanical.
- Solar cell: light → electrical; battery: chemical → electrical; bulb: electrical → light and heat.
- Thermal power station: chemical → heat → mechanical (turbine) → electrical.
- Microphone: sound → electrical; loudspeaker: electrical → sound.
- Nuclear reactor: nuclear → heat → electrical (fission).
"""

S['Atmospheric pressure'] = """
## Exam shortcuts 🧠 "760 mm Hg ≈ 10 m of water ≈ 1.0 × 10⁵ Pa"
- Mercury barometer height ≈ 76 cm at sea level; it falls with altitude.
- A water barometer would need about 10.3 m — that's why mercury is used.
- Tilting the barometer tube doesn't change the vertical height.
- A simple suction pump can't lift water more than about 10 m.
- Aneroid barometer has no liquid (used as an altimeter).
- Siphons, drinking straws and syringes work because of atmospheric pressure.
"""

S['Pressure in liquids'] = """
## Exam shortcuts 🧠 "P = hρg, shape doesn't matter"
- Pressure at depth h: hρg (plus atmospheric pressure for total pressure).
- 10 m of water ≈ 1 atmosphere extra.
- Pressure depends on depth and density, not on the container's shape or width.
- Hydraulic press: F₁/A₁ = F₂/A₂; area ratio = force ratio; doubling the piston diameter gives 4 times the force.
- Manometer: pressure difference = hρg of the liquid's height difference.
"""

S['Liquids at rest'] = """
## Exam shortcuts 🧠 "Upthrust = weight of fluid displaced"
- Archimedes: upthrust = weight of fluid displaced = apparent loss of weight.
- Floating: upthrust = weight of the body (law of flotation).
- Relative density = weight in air ÷ loss of weight in water.
- Fraction of a floating block below the surface = its density ÷ liquid density (ice: about 0.9).
- A hydrometer floats higher in denser liquids.
- A ship floats higher in sea water than in river water.
"""

S['Temperature and its measurement'] = """
## Exam shortcuts 🧠 "K = °C + 273"
- °F = (9/5)°C + 32; −40 °C = −40 °F.
- Unmarked thermometer: θ = (reading − lower fixed point) ÷ (upper − lower) × 100.
- Clinical thermometer: 35–42 °C, has a constriction; six's thermometer: maximum and minimum.
- Mercury: opaque, good conductor, doesn't wet glass, −39 to 357 °C; alcohol for very low temperatures (freezes at −115 °C).
- Thermocouple: wide range and quick; platinum resistance thermometer: very accurate.
"""

S['Quantity of heat'] = """
## Exam shortcuts 🧠 "Heat lost = heat gained"
- Q = mcθ; heat capacity C = mc.
- Mixtures: m₁c₁(θ₁ − θ) = m₂c₂(θ − θ₂); equal masses of water: final temperature = average.
- Electrical heating: IVt = mcθ (Pt = mcθ).
- Water's high specific heat capacity (4200 J/kg K) makes it a good coolant.
- Rise in temperature ∝ 1 ÷ mass for the same heat.
"""

S['Change of state'] = """
## Exam shortcuts 🧠 "Plateaus mean latent heat"
- Q = mL during a change of state; temperature stays constant.
- Ice at 0 °C to steam at 100 °C: mLf + mcΔθ + mLv — add the stages.
- Steam scalds worse than water at 100 °C because of its latent heat (2.26 × 10⁶ J/kg).
- Impurities lower the melting point and raise the boiling point.
- Higher pressure raises the boiling point (pressure cooker); lower pressure lowers it (mountains).
- Evaporation cools and happens at any temperature, from the surface only.
"""

S['Solids'] = """
## Exam shortcuts 🧠 "Area × 2α, volume × 3α"
- Linear expansivity α = ΔL ÷ (L₀Δθ); β = 2α; γ = 3α.
- New length L = L₀(1 + αΔθ).
- Bimetallic strip bends towards the metal with the smaller α (brass on the outside).
- Gaps in rails, sagging wires, rollers on bridges allow for expansion.
- Tight lid: warm it — the metal expands more than glass.
"""

S['Expansion of liquids'] = """
## Exam shortcuts 🧠 "Real = apparent + container"
- Real expansivity = apparent expansivity + cubic expansivity of the container.
- Water is densest at 4 °C; between 0 and 4 °C it contracts on heating (anomalous expansion).
- Ponds freeze from the top, so fish survive below at about 4 °C.
- Water pipes burst in frost because water expands on freezing.
"""

S['Gas laws'] = """
## Exam shortcuts 🧠 "P₁V₁/T₁ = P₂V₂/T₂, T in kelvin"
- Always convert °C to kelvin before using the gas laws.
- Boyle: PV constant (double P → half V); Charles: V ∝ T; pressure law: P ∝ T.
- Cancel whatever is constant in the general equation.
- Doubling the kelvin temperature at constant volume doubles the pressure.
- PV = nRT; at s.t.p. 1 mole occupies 22.4 dm³.
- Gas law questions: guess the direction (bigger or smaller) first to eliminate options.
"""

S['Vapours'] = """
## Exam shortcuts 🧠 "Boils when s.v.p. = outside pressure"
- Saturated vapour pressure depends only on temperature — not on volume (it doesn't obey Boyle's law).
- Boiling happens when s.v.p. equals the external pressure.
- Relative humidity = s.v.p. at the dew point ÷ s.v.p. at air temperature × 100%.
- Dew point: temperature at which air becomes saturated; wet-and-dry bulb hygrometer: bigger difference → drier air.
- Unsaturated vapour obeys the gas laws approximately.
"""

S['Molecular nature of matter'] = """
## Exam shortcuts 🧠 "Cohesion high → convex meniscus"
- Mercury: cohesion > adhesion → convex meniscus, falls in a capillary; water: adhesion > cohesion → concave, rises.
- Capillary rise is greater in narrower tubes (h ∝ 1/r).
- Surface tension: needle floats, droplets are spherical; detergent and heat reduce it.
- Brownian motion is evidence for moving molecules.
- Diffusion is fastest in gases, slowest in solids; faster when hotter.
"""

S['Kinetic theory'] = """
## Exam shortcuts 🧠 "Temperature = average KE"
- Average KE of molecules ∝ kelvin temperature; at 0 K motion is minimal.
- Gas pressure comes from molecules hitting the walls; hotter → faster → more and harder collisions.
- Root-mean-square speed ∝ √T: four times the temperature → twice the speed.
- Lighter molecules move faster at the same temperature (H₂ faster than O₂).
- Evaporation cools because the fastest molecules escape.
"""

S['Heat transfer'] = """
## Exam shortcuts 🧠 "Solids conduct, fluids convect, vacuum radiates"
- Conduction: mostly solids (metals best); convection: liquids and gases only; radiation: needs no medium (Sun's heat).
- Dull black surfaces are the best absorbers and emitters; shiny silver the worst (best reflectors).
- Vacuum flask: vacuum stops conduction and convection; silvered walls stop radiation; stopper stops convection and evaporation.
- Sea breeze by day (land hotter), land breeze by night.
- Heating elements at the bottom, freezer compartments at the top — convection.
"""

S['Production and propagation'] = """
## Exam shortcuts 🧠 "v = fλ, and frequency never changes"
- v = fλ; T = 1/f.
- When a wave enters a new medium, its frequency stays the same; speed and wavelength change together.
- Distance between two adjacent crests (or compressions) = λ; crest to next trough = λ/2.
- A wave transfers energy, not matter.
- Mechanical waves need a medium; electromagnetic waves don't.
"""

S['Classification'] = """
## Exam shortcuts 🧠 "Transverse = across, longitudinal = along"
- Transverse: vibrations perpendicular to the direction of travel — light, all EM waves, water waves, waves on a string.
- Longitudinal: vibrations along the direction — sound, compression waves in a spring.
- Only transverse waves can be polarised: polarisation proves light is transverse.
- Mechanical (need a medium): sound, water, seismic; electromagnetic: radio to gamma.
- Stationary waves: nodes don't move; distance between nodes = λ/2.
"""

S['Characteristics/properties'] = """
## Exam shortcuts 🧠 "RRDIP: Reflection, Refraction, Diffraction, Interference, Polarisation"
- All waves reflect, refract, diffract and interfere; only transverse ones polarise.
- Diffraction is greatest when the gap is about the size of the wavelength.
- Constructive interference: path difference = nλ; destructive: (n + ½)λ.
- Young's fringes: separation y = λD ÷ d — bigger D or λ, wider fringes.
- In a ripple tank, waves slow down in shallow water (wavelength shortens).
"""

S['Propagation of sound waves'] = """
## Exam shortcuts 🧠 "Echo: distance = vt ÷ 2"
- Echo: the sound goes there and back, so 2d = vt.
- Sound is fastest in solids, then liquids, slowest in gases; it can't travel in a vacuum (bell-jar experiment).
- Speed in air rises with temperature (v ∝ √T) and humidity; pressure doesn't affect it.
- Speed of sound in air ≈ 330–340 m/s; thunder delay of 3 s ≈ 1 km away.
- Echo needs a reflector at least about 17 m away.
"""

S['Characteristics of sound waves'] = """
## Exam shortcuts 🧠 "Pitch–frequency, loudness–amplitude, quality–overtones"
- Pitch depends on frequency; loudness on amplitude; quality (timbre) on overtones.
- Closed pipe: fundamental λ = 4L, only odd harmonics; open pipe: λ = 2L, all harmonics.
- Resonance tube: l₁ + e = λ/4; l₂ − l₁ = λ/2.
- String: f = (1/2L)√(T/μ) — halve L → double f; T × 4 → f × 2.
- Beats frequency = difference of the two frequencies.
- Doppler: source approaching → higher pitch.
"""

S['Sources of light'] = """
## Exam shortcuts 🧠 "Luminous makes light, non-luminous reflects it"
- Luminous: Sun, stars, candle flame, bulb filament; non-luminous: Moon, planets, paper — they reflect light.
- Natural sources: Sun, stars, glow-worms; artificial: lamps, torches, candles.
- Incandescent sources glow because they are hot; fluorescent sources don't need to be hot.
- The Moon is seen by reflected sunlight.
"""

S['Propagation of light'] = """
## Exam shortcuts 🧠 "Straight lines: shadows, eclipses, pinhole"
- Light travels in straight lines — that explains shadows and eclipses.
- Pinhole camera: image is real and inverted; magnification = image distance ÷ object distance = image height ÷ object height.
- Bigger hole → brighter but blurred image; more holes → several overlapping images.
- Point source → sharp shadow (umbra only); extended source → umbra and penumbra.
- Solar eclipse: Moon between Sun and Earth; lunar eclipse: Earth between Sun and Moon.
"""

S['Reflection of light'] = """
## Exam shortcuts 🧠 "Mirror rotates θ, ray rotates 2θ"
- Angle of incidence = angle of reflection.
- Rotating a plane mirror by θ turns the reflected ray by 2θ.
- Images in two mirrors at angle θ: n = (360/θ) − 1; parallel mirrors → infinitely many.
- Plane mirror image is as far behind as the object in front; walking towards it at v, you approach your image at 2v.
- Curved mirrors: f = r/2; 1/f = 1/u + 1/v; m = v/u.
- Convex mirror: always virtual, upright, diminished (driving mirrors); concave: shaving and dentist mirrors, headlamp reflectors.
"""

S['Refraction'] = """
## Exam shortcuts 🧠 "n = real depth ÷ apparent depth"
- Snell: n = sin i ÷ sin r; n = c ÷ v (speed in vacuum ÷ speed in medium).
- Apparent depth = real depth ÷ n; for water (n = 4/3) a 4 m pool looks 3 m deep.
- Critical angle: sin c = 1/n; glass (n = 1.5) c ≈ 42°.
- Total internal reflection needs light going from denser to less dense and i > c.
- Light bends towards the normal entering a denser medium.
- Examples of TIR: mirages, optical fibres, sparkling diamonds, periscopes with prisms.
"""

S['Glass prism and lenses'] = """
## Exam shortcuts 🧠 "1/f = 1/u + 1/v, power = 1/f in metres"
- Power P = 1/f (f in metres): f = 25 cm → 4 D; converging +, diverging −.
- Object at 2F → image at 2F, same size, inverted; object inside F of a convex lens → virtual, magnified (magnifying glass).
- Magnification m = v/u = image height ÷ object height.
- Real is positive convention: for a diverging lens f is negative.
- Minimum deviation in a prism: n = sin((A + D)/2) ÷ sin(A/2).
- Concave (diverging) lens: always virtual, upright, diminished.
"""

S['Optical instruments'] = """
## Exam shortcuts 🧠 "Short sight concave, long sight convex"
- Short sight (myopia): can't see far, corrected with a diverging (concave) lens; long sight (hypermetropia): convex lens.
- Astronomical telescope in normal adjustment: length = f₀ + fₑ; magnifying power = f₀ ÷ fₑ.
- Compound microscope: objective and eyepiece both short focal length; magnification = m₀ × mₑ.
- Simple magnifier: M = 1 + D/f with D = 25 cm.
- Camera vs eye: aperture ↔ pupil, film/sensor ↔ retina, focusing by moving lens ↔ changing lens shape.
"""

S['Dispersion of light and colours'] = """
## Exam shortcuts 🧠 "ROYGBIV — red bends least, violet most"
- White light disperses into red, orange, yellow, green, blue, indigo, violet; violet deviates most, red least.
- Primary colours of light: red, green, blue; red + green = yellow; red + blue = magenta; green + blue = cyan; all three = white.
- An object's colour = the colour it reflects: a red shirt in green light looks black.
- Filters pass their own colour: a red filter then a green filter → nothing (black).
- Pigment mixing is subtractive (yellow + blue paint → green).
"""

S['Electromagnetic spectrum'] = """
## Exam shortcuts 🧠 "Raging Martians Invaded Venus Using X-ray Guns"
- Order (increasing frequency): radio, microwave, infrared, visible, ultraviolet, X-rays, gamma rays.
- Wavelength runs the other way: radio longest, gamma shortest.
- All travel at 3 × 10⁸ m/s in a vacuum; energy E = hf rises with frequency.
- Uses: radio — communication; microwave — cooking, radar; IR — remote controls, heat; UV — sterilising, fluorescence; X-rays — bones; gamma — cancer treatment.
- Infrared is detected by a thermopile or blackened thermometer.
"""

S['Electrostatics'] = """
## Exam shortcuts 🧠 "Like charges repel, inverse square"
- Coulomb's law F = kq₁q₂/r²: double the distance → force ÷ 4.
- Electric field E = F/q = V/d (between plates).
- Charging by induction gives the opposite charge; by contact the same charge.
- Gold-leaf electroscope: leaf rises more for the same charge; collapses for opposite or earthing.
- Charge collects at sharp points (lightning conductors).
- Repulsion is the only sure test of the type of charge.
"""

S['Capacitors'] = """
## Exam shortcuts 🧠 "Capacitors: series like parallel resistors"
- Q = CV; energy W = ½CV² = ½QV = Q²/2C.
- Parallel: C = C₁ + C₂; series: 1/C = 1/C₁ + 1/C₂ (two equal ones in series give half).
- Parallel-plate C = εA/d: bigger area or closer plates → bigger C; a dielectric multiplies C.
- In series all capacitors carry the same charge; in parallel they share the same voltage.
- 1 μF = 10⁻⁶ F.
"""

S['Electric cells'] = """
## Exam shortcuts 🧠 "E = I(R + r)"
- Terminal voltage V = E − Ir; on open circuit V = E.
- Cells in series: e.m.f.s add, internal resistances add; identical cells in parallel: same e.m.f., resistance r/n.
- Short-circuit current = E/r.
- Primary cells (Leclanché, dry cell) can't be recharged; secondary (lead–acid, Ni–Cd) can.
- Defects of a simple cell: polarisation (hydrogen bubbles, cured by a depolariser such as MnO₂) and local action (impure zinc, cured by amalgamating).
- Lead–acid: 2 V per cell; relative density of acid drops on discharge.
"""

S['Current electricity'] = """
## Exam shortcuts 🧠 "Series add, parallel product over sum"
- V = IR; two in parallel: R = R₁R₂ ÷ (R₁ + R₂); n equal resistors R in parallel: R/n.
- Series: same current; parallel: same voltage.
- R = ρL/A: double the length → double R; double the diameter → R ÷ 4.
- Wheatstone bridge / metre bridge balanced: R₁/R₂ = l₁/l₂.
- Potentiometer compares e.m.f.s: E₁/E₂ = l₁/l₂.
- Ammeter in series (low resistance); voltmeter in parallel (high resistance).
- Shunt for an ammeter (small parallel resistor); multiplier for a voltmeter (big series resistor).
"""

S['Electrical energy and power'] = """
## Exam shortcuts 🧠 "P = IV = I²R = V²/R"
- Energy W = IVt; cost = kW × hours × rate.
- A 2 kW heater for 3 hours = 6 kWh.
- Fuse rating: just above I = P/V (a 1 kW kettle on 240 V draws about 4.2 A → 5 A fuse).
- Bulbs in series: the higher resistance (lower-power) bulb glows brighter; in parallel the higher-power bulb is brighter.
- Same voltage: P ∝ 1/R; same current: P ∝ R.
- Fuse and switch go in the live wire.
"""

S['Conduction of electricity through liquids'] = """
## Exam shortcuts 🧠 "m = zIt, Faraday's first law"
- Mass deposited m = zIt (z = electrochemical equivalent).
- Double the current or the time → double the mass.
- Cations go to the cathode, anions to the anode.
- Electroplating: object to be plated is the cathode; plating metal is the anode; electrolyte has its ions.
- Electrolytes: acids, bases and salt solutions conduct; sugar solution doesn't.
- 96 500 C deposits one mole of a singly charged ion.
"""

S['Gases'] = """
## Exam shortcuts 🧠 "Gases conduct only at low pressure and high voltage"
- Gases conduct when ionised; discharge tubes need low pressure and high p.d.
- Cathode rays: fast electrons — negative, deflected by electric and magnetic fields, travel in straight lines, cause fluorescence.
- X-rays are produced when cathode rays hit a metal target.
- Neon signs and fluorescent tubes use gas discharge.
- Lightning is discharge through air.
"""

S['Magnets and magnetic fields'] = """
## Exam shortcuts 🧠 "Repulsion is the true test"
- Like poles repel; only repulsion proves a bar is a magnet (attraction happens to unmagnetised iron too).
- Field lines run from N to S outside the magnet; they never cross; closeness shows strength.
- Soft iron: easily magnetised and demagnetised (electromagnets, transformer cores); steel: permanent magnets.
- Demagnetise by heating, hammering or an alternating current in a coil.
- Angle of dip is 0° at the magnetic equator, 90° at the magnetic poles; declination is the angle between geographic and magnetic north.
- Neutral points: where the magnet's field cancels the Earth's.
"""

S['Force on a current-carrying conductor'] = """
## Exam shortcuts 🧠 "Fleming's left hand: FBI — thumb Force, first finger B, second I"
- F = BIL sin θ; maximum when the wire is perpendicular to the field, zero when parallel.
- Charge moving in a field: F = Bqv.
- Two parallel wires: currents the same way attract, opposite ways repel.
- Moving-coil galvanometer and d.c. motor use this force; split-ring commutator reverses the current each half turn in a motor.
- Increase motor speed: more current, more turns, stronger magnet.
"""

S['Electromagnetic induction'] = """
## Exam shortcuts 🧠 "Right hand for generators, left hand for motors"
- Induced e.m.f. = rate of change of flux linkage (Faraday); E = BLv for a moving rod.
- Lenz: the induced current opposes the change that causes it.
- Transformer: Vs/Vp = Ns/Np = Ip/Is (ideal); step-up has more secondary turns.
- Transformers work only on a.c.
- Power is transmitted at high voltage to reduce I²R loss in the cables.
- a.c. generator uses slip rings; d.c. generator uses a split-ring commutator.
"""

S['Inductance'] = """
## Exam shortcuts 🧠 "Inductors resist changes in current"
- Self-induced e.m.f. E = −L(dI/dt); unit of L: henry (H).
- Energy stored in an inductor = ½LI².
- Inductive reactance Xₗ = 2πfL: grows with frequency (an inductor blocks high-frequency a.c.).
- Inductance rises with more turns and an iron core.
- Sparks at switches when breaking inductive circuits come from the large self-induced e.m.f.
"""

S['Eddy current'] = """
## Exam shortcuts 🧠 "Laminate to stop eddies"
- Eddy currents are induced in solid metal in a changing field; they waste energy as heat.
- Transformer cores are laminated (thin insulated sheets) to reduce eddy currents.
- Useful eddy currents: induction cookers and furnaces, metal detectors, electromagnetic braking, damping of meter needles.
- They oppose motion (Lenz's law) — a magnet falls slowly through a copper tube.
"""

S['Simple a.c. circuits'] = """
## Exam shortcuts 🧠 "r.m.s. = peak ÷ √2"
- V(rms) = V₀ ÷ √2 ≈ 0.707 V₀; 240 V mains has a peak of about 340 V.
- Xc = 1/(2πfC) falls with frequency; Xₗ = 2πfL rises with frequency.
- Impedance Z = √(R² + (Xₗ − Xc)²).
- Resonance when Xₗ = Xc: f = 1/(2π√(LC)); current is largest, Z = R.
- Current leads voltage by 90° in a capacitor, lags by 90° in an inductor ("CIVIL").
- Power is used only in the resistance: P = I²R (rms).
"""

S['Elementary modern physics'] = """
## Exam shortcuts 🧠 "Alpha −4/−2, beta 0/+1, gamma no change"
- α decay: mass number − 4, atomic number − 2; β⁻ decay: mass number same, atomic number + 1; γ: no change.
- Half-life: after n half-lives, fraction left = (½)ⁿ; 3 half-lives → ⅛.
- Penetration: α (paper stops it) < β (aluminium) < γ (thick lead); ionising power the reverse.
- Photoelectric: hf = W₀ + ½mv²; below the threshold frequency no electrons, however bright the light.
- E = mc²; energy levels: hf = E₂ − E₁.
- de Broglie wavelength λ = h ÷ mv.
"""

S['Introductory electronics'] = """
## Exam shortcuts 🧠 "Arrow points the way current flows"
- A diode conducts only when forward-biased (p to +); used as a rectifier.
- Half-wave rectification uses one diode; full-wave uses four (bridge) or two with a centre-tap; a capacitor smooths.
- Intrinsic semiconductors: pure silicon/germanium; n-type doped with pentavalent atoms (electrons), p-type with trivalent atoms (holes).
- Semiconductor resistance falls as temperature rises (metals rise).
- Transistor: small base current controls large collector current — an amplifier or a switch.
"""

S['Fibre optics and lasers'] = """
## Exam shortcuts 🧠 "Fibres work by total internal reflection"
- Optical fibres carry light by total internal reflection: the core has a higher refractive index than the cladding.
- Uses: telephone and internet cables, endoscopes; advantages: more data, no electrical interference, low loss.
- LASER = Light Amplification by Stimulated Emission of Radiation.
- Laser light is monochromatic, coherent, highly directional and intense.
- Uses of lasers: surgery, cutting, CD/DVD readers, barcode scanners, range finding.
"""
