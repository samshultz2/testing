"""Competition-style shortcuts for each Physics part, shown in the topic's
"Shortcuts" tab: for each thing a question can ask you to find, the fastest
way to the answer, with a flash example (g = 10 m/s² unless told)."""

S = {}

S['Units'] = """
## ⚡ Is the unit right?
- Break every unit into **kg, m, s, A**: N = kg m s⁻²; J = kg m² s⁻²; W = kg m² s⁻³; Pa = kg m⁻¹ s⁻²; C = A s; V = kg m² s⁻³ A⁻¹.
- An option with the wrong unit is wrong — check units before numbers.
- **Unit of a constant:** rearrange the formula and put units in: k in F = ke → N m⁻¹; G in F = Gm₁m₂/r² → N m² kg⁻².

## ⚡ Conversions
- 1 cm² = 10⁻⁴ m²; 1 mm² = 10⁻⁶ m²; 1 cm³ = 10⁻⁶ m³; 1 litre = 10⁻³ m³ — square or cube the prefix.
- 72 km/h = **20 m/s** (divide by 3.6); 36 km/h = 10 m/s; 108 km/h = 30 m/s.
- 1 g/cm³ = 1000 kg/m³; 1 kWh = 3.6 × 10⁶ J; 1 eV = 1.6 × 10⁻¹⁹ J.
"""

S['Measuring instruments'] = """
## ⚡ Reading instruments
- **Vernier calliper:** main scale + (coinciding vernier line × 0.01 cm). ⚡ 2.3 cm + 7th line → **2.37 cm**.
- **Micrometer:** sleeve + (thimble line × 0.01 mm). ⚡ 5.5 mm + 28 → **5.78 mm**.
- **Zero error:** subtract a positive error, add a negative one.

## ⚡ Which instrument?
- Accuracy: metre rule 0.1 cm (1 mm) → vernier 0.01 cm (0.1 mm) → micrometer 0.001 cm (0.01 mm).
- Wire or sheet thickness → micrometer; inside/outside diameter of a tube → vernier; length of a bench → metre rule.
- Number of significant figures in a reading tells you the instrument: 2.37 cm → vernier; 5.78 mm → micrometer.
"""

S['Physical quantities'] = """
## ⚡ Fundamental or derived?
- **Seven fundamental:** mass, length, time, current, temperature, amount of substance, luminous intensity. Anything else (force, speed, density, pressure, charge) is derived.
- **Charge is derived** (C = A s) — a favourite trap.

## ⚡ Vector or scalar?
- Vectors: displacement, velocity, acceleration, force, weight, momentum, impulse, electric field.
- Scalars: distance, speed, mass, time, energy, work, power, pressure, temperature, charge, current (in exam answers).

## ⚡ Density questions
- ρ = m ÷ V. **Mixture of equal volumes:** average density = (ρ₁ + ρ₂) ÷ 2. **Equal masses:** 2ρ₁ρ₂ ÷ (ρ₁ + ρ₂).
- **Relative density** = density ÷ 1000 (kg/m³) — no unit.
"""

S['Dimensions and limitations'] = """
## ⚡ Ready dimensions
- Velocity LT⁻¹, acceleration LT⁻², force MLT⁻², momentum/impulse MLT⁻¹, work/energy ML²T⁻², power ML²T⁻³, pressure/stress/Young's modulus ML⁻¹T⁻², density ML⁻³, frequency T⁻¹.
- **Same dimensions, different names:** work and torque (ML²T⁻²); impulse and momentum; pressure, stress and energy per volume.

## ⚡ Find the powers
- Write each side in M, L, T and equate powers. ⚡ T ∝ lˣgʸ: T¹ = Lˣ(LT⁻²)ʸ → y = −½, x = ½ → **T ∝ √(l/g)**.
- **Check a formula:** every added term must have the same dimensions.
- Dimensionless: strain, refractive index, relative density, angle, efficiency.
"""

S['Scalars and vectors'] = """
## ⚡ Resultant of two forces
- **Range:** |a − b| ≤ R ≤ a + b — reject options outside. ⚡ 6 N and 8 N → between 2 N and 14 N.
- **At 90°:** R = √(a² + b²) → use triples: 6 and 8 → **10 N**.
- **Equal forces F at angle θ:** R = 2F cos(θ/2). At 60° → F√3; at 90° → F√2; at **120° → F**.
- **Any angle:** R² = a² + b² + 2ab cos θ.

## ⚡ Components
- Along the angle: F cos θ; across: F sin θ. ⚡ 20 N at 30° to the horizontal → horizontal **10√3 N**, vertical **10 N**.
- **Direction of the resultant:** tan α = (sum of vertical) ÷ (sum of horizontal).

## ⚡ Relative velocity
- Same direction: subtract; opposite: add. **River crossing** straight across: boat heading upstream at sin θ = river speed ÷ boat speed.
"""

S['Position, distance and displacement'] = """
## ⚡ Displacement vs distance
- Full circle: distance 2πr, displacement **0**; half circle: displacement **2r** (the diameter).
- 3 km east + 4 km north → displacement **5 km**, distance 7 km.

## ⚡ Average speed — ready answers
- **Equal distances** at u and v: average = 2uv ÷ (u + v). ⚡ 40 and 60 km/h → **48 km/h** (not 50).
- **Equal times** at u and v: average = (u + v) ÷ 2.
- Average velocity = displacement ÷ time (zero for a round trip).
"""

S["Newton's laws of motion"] = """
## ⚡ Net force
- F = ma always uses the **net** force: applied − friction. ⚡ 50 N pull, 20 N friction, 10 kg → a = **3 m/s²**.
- **Connected bodies** (blocks pulled together): a = F ÷ (total mass); tension on the back block = its mass × a.
- **Atwood machine** (m₁ > m₂ over a pulley): a = (m₁ − m₂)g ÷ (m₁ + m₂); T = 2m₁m₂g ÷ (m₁ + m₂).

## ⚡ Lifts (scale reading)
- Up accelerating or down decelerating: R = m(g + a). Down accelerating or up decelerating: R = m(g − a). Constant speed: R = mg. Free fall: 0.
- ⚡ 60 kg, lift accelerating up at 2 m/s² → **720 N**.

## ⚡ Momentum
- **Stick together:** v = (m₁u₁ + m₂u₂) ÷ (m₁ + m₂). ⚡ 2 kg at 6 m/s hits a still 4 kg and sticks → **2 m/s**.
- **Recoil:** m₁v₁ = m₂v₂. ⚡ 0.02 kg bullet at 400 m/s from a 4 kg gun → gun **2 m/s**.
- **Impulse** = Ft = m(v − u) = area under F–t graph. Ball bouncing back with the same speed: change = **2mv**.
- **Elastic, equal masses, one still:** they swap velocities.
- **Force from momentum rate:** F = (mass per second) × velocity (water jets, rockets).
"""

S['Types and causes of motion'] = """
## ⚡ Name the motion
- Straight line → translational; spinning about an axis → rotational; to-and-fro about a point → oscillatory; zigzag unpredictable → random.
- Pendulum, swing, vibrating string → oscillatory; wheel, fan, Earth on its axis → rotational; smoke particles, gas molecules → random.
- A rolling wheel → both translational and rotational.

## ⚡ Forces
- **Contact:** friction, tension, normal reaction, air resistance, upthrust. **Field (non-contact):** gravitational, magnetic, electric, nuclear.
- No net force → no change in motion (rest or uniform velocity).
"""

S['Linear motion'] = """
## ⚡ Pick the equation by the missing quantity
- No s: v = u + at · No v: s = ut + ½at² · No t: v² = u² + 2as · No a: s = ½(u + v)t.

## ⚡ From rest — ready answers
- Distances in successive equal seconds go **1 : 3 : 5 : 7**; total distances 1 : 4 : 9 : 16.
- Distance in the nth second: sₙ = u + ½a(2n − 1). ⚡ From rest, a = 4: 5th second → 2 × 9 = **18 m**.

## ⚡ Graphs
- v–t: slope = acceleration; area = distance. s–t: slope = velocity.
- Triangle area = ½ × base × height; trapezium = average of parallel sides × width.

## ⚡ Braking and free fall
- Stopping distance ∝ u²: double speed → **4×** distance.
- Dropped: v = gt, h = 5t² (g = 10). ⚡ 3 s → v = 30 m/s, h = **45 m**.
- Thrown up at u: time to top u/g, max height u²/2g, time of flight 2u/g, returns at the same speed. ⚡ u = 20 → top in 2 s, height **20 m**, back in 4 s.
- Dropped from h: v = √(2gh). ⚡ 20 m → **20 m/s**.
"""

S['Projectiles'] = """
## ⚡ The four formulas
- Time of flight T = 2u sin θ/g · Max height H = u² sin²θ/2g · Range R = u² sin 2θ/g · Time to top = u sin θ/g.
- ⚡ u = 20 m/s at 30°: T = **2 s**, H = **5 m**, R = 400 × 0.866 ÷ 10 ≈ **34.6 m**.

## ⚡ Quick facts
- Maximum range at **45°**: R = u²/g.
- **Complementary angles** (θ and 90° − θ) give the same range.
- At the top: vertical velocity 0, speed = u cos θ.
- R = 4H cot θ; at 45°, R = 4H.

## ⚡ Thrown horizontally from height h
- Time = √(2h/g) (same as dropping). Range = u × time. ⚡ 45 m cliff, 10 m/s → 3 s → **30 m** away.
"""

S['Motion in a circle'] = """
## ⚡ Formulas in one line
- v = ωr · ω = 2π/T = 2πf · a = v²/r = ω²r · F = mv²/r = mω²r.
- **rev/min to ω:** × 2π ÷ 60. ⚡ 300 rpm → 10π rad/s.

## ⚡ Ratio answers
- F ∝ v²: double speed → **4×** force. Same v, double r → half the force. Same ω, double r → double the force.

## ⚡ Vertical circle and banking
- Bottom: T = mg + mv²/r; top: T = mv²/r − mg. Minimum speed at the top: √(gr).
- Car over a hump: R = mg − mv²/r; leaves the road when v = √(gr).
- Banked road (no friction): tan θ = v²/rg.
- Conical pendulum: tan θ = v²/rg.
"""

S['Simple harmonic motion (S.H.M)'] = """
## ⚡ Speeds and accelerations
- v max = ωA (at the centre); a max = ω²A (at the ends); v at x = ω√(A² − x²); a = −ω²x.
- ⚡ A = 0.1 m, ω = 10 rad/s → v max **1 m/s**, a max **10 m/s²**.

## ⚡ Periods — ratio answers
- Pendulum T = 2π√(l/g): l × 4 → T × 2; mass and amplitude don't matter; on the Moon (g ÷ 6) T × √6.
- Spring T = 2π√(m/k): m × 4 → T × 2.
- **Seconds pendulum** (T = 2 s) has l ≈ **1 m**.
- From a reading: f = oscillations ÷ time; T = time ÷ oscillations.

## ⚡ Energy
- Total E = ½kA² = ½mω²A²; KE = PE when x = A/√2.
"""

S['Gravitational field'] = """
## ⚡ Inverse square in one move
- F and g ∝ 1/r² (r from the centre). At height R above the surface (r = 2R): g/4; at 3R above (r = 4R): g/16.
- **g at depth** falls linearly to 0 at the centre.

## ⚡ Planets — ratio answers
- g = GM/R²: planet with twice the mass and twice the radius → g/2.
- Weight on the Moon ≈ ⅙ of Earth weight; mass unchanged.

## ⚡ Satellites and escape
- Escape speed v = √(2gR) ≈ 11.2 km/s; orbital speed near the surface √(gR) ≈ 7.9 km/s → escape = √2 × orbital.
- Kepler: T² ∝ r³. Geostationary orbit: T = 24 h, above the equator.
- Gravitational potential V = −GM/r (zero at infinity).
"""

S['Equilibrium of particles'] = """
## ⚡ Three forces
- **Lami:** each force ÷ sine of the angle between the other two is the same.
- Three equal forces in equilibrium are at **120°** to each other.
- Forces in equilibrium form a closed triangle — use triples (3, 4, 5).

## ⚡ Hanging weights
- Weight W from the middle of a string making θ with the horizontal: T = W ÷ (2 sin θ). θ small → T huge.
- Two strings at angles α and β to the vertical: resolve horizontally first (T₁ sin α = T₂ sin β).

## ⚡ Slopes
- Along the slope W sin θ; normal reaction W cos θ. ⚡ 10 kg on 30° slope → **50 N** down the slope.
- Force to push up a smooth slope at constant speed = W sin θ.
"""

S['Principle of moments'] = """
## ⚡ Balance in one line
- Take moments **about the unknown force** to remove it.
- **Uniform rule:** its weight acts at the 50 cm mark.
- ⚡ Rule pivoted at 40 cm balances with 0.5 N at 10 cm → W × (50 − 40) = 0.5 × 30 → W = **1.5 N**.

## ⚡ Couples
- Moment of a couple = one force × perpendicular distance between them. Steering wheel: F × diameter.
"""

S['Equilibrium of rigid bodies'] = """
## ⚡ Beam on two supports
- Moments about one support give the other reaction; then reactions add to the total load.
- ⚡ 4 m uniform 200 N plank on supports at the ends, 400 N person 1 m from the left: right support = (200 × 2 + 400 × 1) ÷ 4 = **200 N**; left = 600 − 200 = **400 N**.
- **Load at the centre** → each support takes half.

## ⚡ Two conditions
- Sum of forces = 0 and sum of moments = 0 (about any point).
"""

S['Centre of gravity and stability'] = """
## ⚡ Stable, unstable, neutral
- **Stable:** C.G. rises when tilted (cone on its base). **Unstable:** C.G. falls (cone on its tip). **Neutral:** C.G. stays level (ball, cone on its side).
- Topples when the vertical through the C.G. falls outside the base.
- Improve stability: lower C.G., wider base.

## ⚡ Locating C.G.
- Uniform rod or rectangle: centre. Triangle: where the medians meet (⅓ of the height from the base). Lamina: crossing of plumb lines from two suspension points.
"""

S['Friction'] = """
## ⚡ Coefficient of friction
- μ = F ÷ R. On the level F = μmg. ⚡ 5 kg, μ = 0.4 → **20 N** to start it moving.
- **On a slope at the point of slipping:** μ = tan θ.
- **Constant velocity** → applied force = friction.
- **Acceleration on a rough level:** a = (F − μmg) ÷ m. **Sliding to rest:** deceleration = μg.

## ⚡ Facts
- Static > kinetic > rolling friction. Friction doesn't depend on contact area.
"""

S['Simple machines'] = """
## ⚡ Velocity ratio (VR) — read it off
- **Pulley system:** VR = number of rope sections holding the load (block and tackle = total number of pulleys).
- **Inclined plane:** VR = length ÷ height = 1 ÷ sin θ.
- **Lever:** effort arm ÷ load arm. **Wheel and axle:** R ÷ r. **Screw jack:** 2π × arm length ÷ pitch. **Gears:** teeth on driven ÷ teeth on driver.

## ⚡ MA and efficiency
- MA = load ÷ effort; efficiency = MA ÷ VR × 100%.
- **Effort from efficiency:** E = load ÷ (VR × efficiency). ⚡ VR 4, 80%, load 800 N → effort = 800 ÷ 3.2 = **250 N**.
- **Work wasted** = effort × effort distance − load × load distance.
"""

S['Elasticity'] = """
## ⚡ Hooke's law
- F = ke. ⚡ 4 N stretches 2 cm → k = 200 N/m; 10 N stretches **5 cm**.
- **Energy stored** = ½Fe = ½ke².
- **Springs:** n equal springs in series → k/n (extension × n); in parallel → nk (extension ÷ n).

## ⚡ Young's modulus
- E = FL ÷ (Ae). **Ratio answers:** same load and material, double the length → double extension; double the diameter → extension ÷ 4.
- Stress = F/A (Pa); strain = e/L (no unit).
"""

S['Work, energy and power'] = """
## ⚡ Work
- W = Fs cos θ. No work if the force is perpendicular to motion (carrying a box horizontally, circular motion).
- Work against gravity = mgh, independent of the path.

## ⚡ Energy
- KE = ½mv²; double speed → 4× KE. **KE from momentum:** KE = p²/2m.
- Falling: v = √(2gh). ⚡ 5 m drop → **10 m/s**.
- Height reached when thrown up at u: h = u²/2g.

## ⚡ Power
- P = W/t = Fv. ⚡ Car at 20 m/s against 500 N resistance → **10 kW**.
- Pump lifting water: P = mgh/t (mass per second × g × h).
- Efficiency = output ÷ input × 100%.
"""

S['Energy and society'] = """
## ⚡ Sort sources fast
- **Renewable:** solar, wind, hydro, tidal, wave, geothermal, biomass. **Non-renewable:** coal, oil, natural gas, nuclear fuel.
- Fossil fuels → CO₂ (global warming) and SO₂ (acid rain). Nuclear → radioactive waste, no CO₂.
- Nigeria's hydro stations: Kainji, Jebba, Shiroro (PE of water → electrical).
"""

S['Energy production'] = """
## ⚡ Energy changes — one line each
- Generator: mechanical → electrical · Motor: electrical → mechanical · Battery: chemical → electrical · Solar cell: light → electrical.
- Microphone: sound → electrical · Loudspeaker: electrical → sound · Bulb: electrical → light + heat.
- Thermal station: chemical → heat → mechanical → electrical · Nuclear station: nuclear → heat → mechanical → electrical.
- Photosynthesis: light → chemical.
"""

S['Atmospheric pressure'] = """
## ⚡ Numbers to know
- 1 atm ≈ 1.0 × 10⁵ Pa = 76 cm Hg = about **10 m of water**.
- Barometer height h = P ÷ ρg. Liquid ratio: heights inversely as densities (mercury 13.6 × water).

## ⚡ Quick facts
- Tilting the tube: vertical height unchanged. Air in the space above: reading too low.
- Pressure falls with altitude (≈ 1 cm Hg per 100 m near the ground).
- Lift pump: maximum about 10 m. Siphon, straw, syringe, rubber sucker work by atmospheric pressure.
"""

S['Pressure in liquids'] = """
## ⚡ Pressure at depth
- P = hρg (add atmospheric pressure for total). ⚡ 20 m of water → 2 × 10⁵ Pa extra (≈ 2 atm).
- Every 10 m of water adds about 1 atm.
- Depends only on depth and density — not on shape or area.

## ⚡ Hydraulic press
- F₁/A₁ = F₂/A₂. Area ratio = force ratio; diameter ratio squared. ⚡ Pistons of radius 1 cm and 10 cm → force × **100**.

## ⚡ U-tube with two liquids
- h₁ρ₁ = h₂ρ₂ (measured from the interface). ⚡ 10 cm oil balances 8 cm water → oil density **800 kg/m³**.
"""

S['Liquids at rest'] = """
## ⚡ Upthrust and relative density
- Upthrust = loss of weight = weight of liquid displaced.
- **Relative density** = weight in air ÷ loss of weight in water. ⚡ 12 N in air, 8 N in water → **3**.
- **R.D. of a liquid** = loss in liquid ÷ loss in water.

## ⚡ Floating
- Floats when upthrust = weight. **Fraction submerged** = body density ÷ liquid density. ⚡ Wood 600 kg/m³ in water → **60%** under.
- **Load to sink a block to the brim** = (liquid density − body density) × V × g.
"""

S['Temperature and its measurement'] = """
## ⚡ Conversions
- K = °C + 273. °F = 1.8 °C + 32. **−40° is the same on both** Celsius and Fahrenheit.

## ⚡ Uncalibrated thermometer
- θ = (reading − ice point) ÷ (steam point − ice point) × 100.
- ⚡ Mercury length 4 cm at 0 °C, 24 cm at 100 °C, 9 cm now → (5 ÷ 20) × 100 = **25 °C**.
- Same for resistance thermometers and thermocouples.
"""

S['Quantity of heat'] = """
## ⚡ Q = mcθ
- ⚡ 2 kg water, 4200 J/kg K, 10 K rise → **84 kJ**.
- **Mixing:** heat lost = heat gained. Equal masses of the same liquid → final temperature = average. Unequal: θ = (m₁θ₁ + m₂θ₂) ÷ (m₁ + m₂).
- **Electrical heating:** Pt = mcθ → t = mcθ ÷ P. ⚡ 1 kW heater, 1 kg water, 20 °C → 100 °C: t = 336 s.
- **Falling water heats up:** mgh = mcθ → θ = gh/c (mass cancels).
"""

S['Change of state'] = """
## ⚡ Latent heat
- Q = mL (no temperature change). ⚡ 0.5 kg ice, Lf = 3.36 × 10⁵ J/kg → **1.68 × 10⁵ J**.
- **Ice at 0 °C to water at θ:** mLf + mcθ. Add every stage on a heating curve.
- **Mixing ice and water:** heat to melt the ice comes from the water cooling — check whether all the ice melts.

## ⚡ Boiling and melting
- Impurities: melting point down, boiling point up. Higher pressure: boiling point up (pressure cooker).
- Flat parts of a heating graph = changes of state.
"""

S['Solids'] = """
## ⚡ Expansion
- ΔL = αLΔθ. ⚡ 10 m steel, α = 1.2 × 10⁻⁵ /K, 50 K → **6 mm**.
- β = 2α, γ = 3α.
- **Gap needed in rails** = αLΔθ.
- Bimetallic strip curves with the higher-α metal on the outside.
"""

S['Expansion of liquids'] = """
## ⚡ Real and apparent
- γ_real = γ_apparent + γ_container.
- Water: densest at **4 °C**; contracts from 0 to 4 °C; ice floats; ponds freeze from the top.
- **Apparent expansion** is what you see in a flask: the liquid's real expansion minus the flask's.
- Volume rise: ΔV = γVΔθ. ⚡ 1000 cm³ of a liquid, γ = 5 × 10⁻⁴ /K, 20 K → **10 cm³**.
- Pipes burst in frost because water expands by about 9% on freezing.
"""

S['Gas laws'] = """
## ⚡ One equation for all
- P₁V₁/T₁ = P₂V₂/T₂ with **T in kelvin**; cross out whatever stays constant.
- ⚡ 27 °C to 327 °C at constant volume: 300 K → 600 K → pressure **doubles**.
- ⚡ Boyle: 200 cm³ at 1 atm → at 4 atm: **50 cm³**.

## ⚡ Direction first
- Decide whether the answer should be bigger or smaller, then reject options going the wrong way.
- Doubling °C does not double anything — convert to kelvin.

## ⚡ Moles
- PV = nRT; 1 mole at s.t.p. = 22.4 dm³. Density of a gas ∝ P/T.
"""

S['Vapours'] = """
## ⚡ Saturated vapour pressure
- Depends only on temperature — **not** on volume (no Boyle's law).
- Boiling when s.v.p. = external pressure.

## ⚡ Humidity
- Relative humidity = s.v.p. at dew point ÷ s.v.p. at air temperature × 100%.
- Wet-and-dry bulb: big difference → dry air; no difference → saturated (100%).
"""

S['Molecular nature of matter'] = """
## ⚡ Meniscus and capillarity
- Water: adhesion > cohesion → concave, rises. Mercury: cohesion > adhesion → convex, falls.
- Capillary rise h ∝ 1/r: half the radius → twice the rise.

## ⚡ Surface tension
- Lowered by soap, detergent and heating. Explains floating needles, spherical drops, insects walking on water.
- Brownian motion (smoke, pollen) proves molecules move.
"""

S['Kinetic theory'] = """
## ⚡ Ratio answers
- Average KE ∝ absolute temperature: T × 2 (in kelvin) → KE × 2.
- r.m.s. speed ∝ √T and ∝ 1/√M: four times T → twice the speed; hydrogen (M = 2) is 4× faster than oxygen (M = 32).
- Graham's law: rate of diffusion ∝ 1/√M.

## ⚡ Explanations
- Pressure: molecules hitting the walls. Evaporation cools: fastest molecules escape.
"""

S['Heat transfer'] = """
## ⚡ Which method?
- Solids → conduction; liquids and gases → convection; vacuum → radiation only.
- Dull black: best absorber and emitter. Shiny white/silver: best reflector.

## ⚡ Vacuum flask in one line
- Vacuum: stops conduction and convection. Silvering: stops radiation. Cork: stops convection and evaporation.
- Sea breeze by day (land hotter); land breeze at night.
"""

S['Production and propagation'] = """
## ⚡ v = fλ in one line
- Cover what you want: **v = fλ, f = v/λ, λ = v/f**, and **T = 1/f = λ/v**. ⚡ v = 360 m/s, λ = 60 m → T = 60/360 = **0.17 s**.
- Change units first: cm → m, kHz × 10³, MHz × 10⁶.
- Radio and light: λ = 3 × 10⁸ ÷ f. ⚡ 800 kHz → **375 m**; 600 kHz → **500 m**.
- **Same speed, new frequency:** λ ∝ 1/f. ⚡ 1500 m at 200 kHz → at 1000 kHz (× 5) λ = 1500 ÷ 5 = **300 m**.

## ⚡ Wave drawn against distance (find λ, then f or v)
- Count **complete waves** (one crest + one trough = 1 cycle) across the marked distance: **λ = distance ÷ number of cycles**. ⚡ 2½ waves across 50 cm → λ = **20 cm**.
- Straight to frequency: **f = (v × number of cycles) ÷ distance shown**. ⚡ 3 cycles in 3.6 m, v = 300 m/s → f = 300 × 3 ÷ 3.6 = **250 Hz**.
- Straight to speed (f given): **v = f × distance ÷ cycles**.
- Crest to next crest (or trough to trough) = λ; crest to the next trough = λ/2; one crossing of the centre line to the next = λ/2.
- **n successive crests (or troughs) are (n − 1) wavelengths apart.** ⚡ 3 successive troughs 15 m apart → λ = 15 ÷ 2 = **7.5 m**.
- Amplitude = centre line to the top of a crest. Crest-to-trough height is **2A** (halve it).

## ⚡ Wave drawn against time (find T, then f or λ)
- The length of one cycle on the time axis is the **period T**; f = 1/T. ⚡ one cycle takes 0.2 s → f = **5 Hz**.
- n cycles shown in time t: **f = n ÷ t**. ⚡ 5 waves from A to B in 2.5 × 10⁻³ s → f = **2.0 × 10³ Hz**.
- Speed given too: **λ = v × T** (λ is also "the distance between two particles in phase"). ⚡ T = 0.02 s, v = 330 m/s → λ = **6.6 m**.
- **Two waves on the same axes:** count cycles of each over the same width; f_Y = f_X × (cycles of Y ÷ cycles of X). ⚡ X shows 2 cycles, Y shows 5, f_X = 30 Hz → f_Y = **75 Hz**.

## ⚡ Waves passing a point or a boat
- **n waves pass in t seconds → f = n/t.** ⚡ 60 waves in 4 s → f = 15 Hz; with λ = 7.5 m → v = 15 × 7.5 = **112.5 m/s**.
- A particle (or cork) makes n full up-and-down movements a second → that is f. ⚡ 4 a second, crests 0.25 m apart → v = 4 × 0.25 = **1 m/s**.
- Wave goes distance d in time t → v = d/t, then f = v/λ. ⚡ 50 cm in 2 s, crests 5 cm apart → v = 25 cm/s, f = **5 Hz**.
- "How often does a crest hit the boat?" = **T = λ/v**. "At what rate does it receive waves?" = **f = v/λ**. ⚡ Crests 100 m apart at 25 m/s → every **4 s**; crests 10 m apart at 30 m/s → **3 per second**.

## ⚡ Wave equation y = A sin(ωt − kx)
- Read it off: **A** = number in front; **ω** = number with t; **k** = number with x.
- **f = ω ÷ 2π, λ = 2π ÷ k, v = ω ÷ k** (v needs neither f nor λ). ⚡ y = 4 sin(100πt − 50πx): f = **50 Hz**, λ = **0.04 m**, v = 100π ÷ 50π = **2 m/s**.
- Wave number k = 2π/λ. ⚡ f = 16 Hz, v = 20 m/s → λ = 1.25 m → k = 2π ÷ 1.25 ≈ **5**.
- **Form y = A sin 2π(t/T − x/λ):** T and λ are read straight off. ⚡ y = 2 sin 2π(t/0.01 − x/30) → T = **0.01 s**, λ = 30 cm.
- **Form y = A sin (2π/λ)(vt − x):** λ and v are read straight off. ⚡ y = 15 sin (2π/5)(60t − x) → λ = **5 m**, v = 60 m/s.
- (ωt − kx) moves in the +x direction; (ωt + kx) moves in the −x direction.
- **Writing the equation:** y = A sin 2π(ft − x/λ). ⚡ A = 0.15 m, f = 550 Hz, λ = 0.01 m → y = 0.15 sin 2π(550t − 100x).

## ⚡ Phase difference
- **φ = 2πx ÷ λ** radians (= 360° × x/λ). ⚡ λ = 50 cm, x = 20 cm → φ = **4π/5**. ⚡ x = 0.05 m, λ = 0.10 m → **π**.
- From an equation: **φ = k × x** (then take away whole 2π's). ⚡ y = 10 sin(1000πt − πx/34), x = 153 cm → φ = 4.5π → same as 0.5π = **90°**.
- In phase: a whole λ apart (crest and next crest). Half a λ apart (crest and trough) → **π, 180° out of phase**.

## ⚡ What changes, what doesn't
- **Frequency is fixed by the source**: entering a new medium, f stays; v and λ change together (λ ∝ v).
- A wave carries **energy**, not the medium.
"""

S['Classification'] = """
## ⚡ Transverse or longitudinal?
- **Transverse:** light and all EM waves, water ripples, waves on a string, S-waves. **Longitudinal:** sound, P-waves, compressions on a slinky pushed along its length.
- Slinky: displaced **sideways** → transverse; pushed **along its length** → longitudinal.
- **Polarisation** tells them apart: only transverse waves can be polarised (sound and spring compressions cannot).
- **Mechanical** waves need a medium (sound, water, string). **EM waves** travel through a vacuum at 3 × 10⁸ m/s. Transverse **and** mechanical → water waves, string waves.
- Sound is **not** electromagnetic; radio, microwaves, infrared, light, UV, X-rays and γ-rays are.

## ⚡ Stationary (standing) waves
- Made by **two equal waves travelling in opposite directions** (a wave and its reflection).
- **Node to node = λ/2; node to antinode = λ/4; antinode to antinode = λ/2.** ⚡ f = 10 Hz, v = 20 cm/s → λ = 2 cm → nodes **1 cm** apart.
- **From a diagram of a wire:** count the loops; each loop is λ/2 → λ = 2L ÷ loops. ⚡ 125 cm wire with 5 loops → λ = 50 cm; v = 120 m/s → f = 120 ÷ 0.5 = **240 Hz**.
- String fixed at both ends: λₙ = 2L/n, fₙ = nv/2L. Air in a resonance tube forms stationary **longitudinal** waves.
- Speed from node spacing: **v = f × 2 × (node gap)**. ⚡ 60 Hz, nodes 45 cm apart → v = 60 × 0.9 = **54 m/s**.

## ⚡ Progressive wave graph (y against x)
- Period given: f = 1/T, then λ from the graph and v = λ/T. ⚡ T = 0.125 s → f = **8 Hz**.
"""

S['Characteristics/properties'] = """
## ⚡ Which property?
- **All waves:** reflection, refraction, diffraction, interference. **Only transverse:** polarisation (so longitudinal waves and sound don't polarise).
- Depth of the sea (echo sounding) → **reflection**. Light bending round an edge (no sharp shadow) → **diffraction**. Colours in soap bubbles and oil films → **interference**.
- Direction changes because the speed changes in a new medium → **refraction**.
- Ripple tank shows reflection, refraction, diffraction and interference.
- Interference needs **coherent** sources: same frequency, constant phase difference (and similar amplitude).

## ⚡ Interference
- Bright (constructive): path difference nλ; dark (destructive): (n + ½)λ.
- Young's fringe spacing **y = λD/d**: wider with longer λ (red), bigger D, smaller slit gap d. ⚡ λ = 600 nm, D = 1 m, d = 0.5 mm → y = **1.2 mm**.

## ⚡ Refraction of water waves
- Shallow water is slower: **f stays**, so v ∝ λ. ⚡ 3.6 cm at 18 cm/s, then λ = 2.0 cm → v = 18 × 2.0 ÷ 3.6 = **10 cm/s**.
- Waves bend towards the normal going into shallow water.

## ⚡ Diffraction
- Most spreading when the gap ≈ the wavelength. Longer λ diffracts more (you hear round corners, you don't see round them).

## ⚡ Beats
- Beat frequency = |f₁ − f₂|; **beat period = 1 ÷ |f₁ − f₂|**. ⚡ 12 Hz and 10 Hz → 2 beats/s → period **0.5 s**.

## ⚡ Doppler effect
- **f' = f (v ± v_o) ÷ (v ∓ v_s)**. Top: **+** if the observer moves **towards** the source. Bottom: **−** if the source moves **towards** the observer.
- ⚡ Horn 1200 Hz on a car at 20 m/s chasing a car at 15 m/s (v = 340 m/s): f' = 1200 × (340 − 15) ÷ (340 − 20) ≈ **1219 Hz**.
- Approaching → higher pitch; moving away → lower pitch.
"""

S['Propagation of sound waves'] = """
## ⚡ Echoes
- 2d = vt. ⚡ Echo after 2 s, v = 330 m/s → cliff **330 m** away.
- **Between two cliffs:** first echo t₁, second t₂ → distance between cliffs = v(t₁ + t₂)/2.
- Thunder: distance ≈ 330 × delay (3 s ≈ 1 km).

## ⚡ Speed of sound
- Solids > liquids > gases; no sound in a vacuum.
- v ∝ √T (kelvin): 0 °C → 331 m/s, rises about 0.6 m/s per °C. Pressure has no effect.
"""

S['Characteristics of sound waves'] = """
## ⚡ Pipes
- Closed pipe: fundamental λ = 4L, f = v/4L, only odd harmonics (f, 3f, 5f).
- Open pipe: λ = 2L, f = v/2L, all harmonics.
- **Resonance tube:** l₂ − l₁ = λ/2 (end correction cancels); e = (l₂ − 3l₁)/2.
- ⚡ First resonance 17 cm, second 51 cm → λ = 68 cm.

## ⚡ Strings
- f = (1/2L)√(T/μ): halve L → double f; tension × 4 → f × 2.
- **Beats** = |f₁ − f₂|. ⚡ 256 Hz and 260 Hz → **4 beats/s**.
- Pitch ↔ frequency; loudness ↔ amplitude; quality ↔ overtones.
"""

S['Sources of light'] = """
## ⚡ Sort them fast
- Luminous (make light): Sun, stars, flames, bulbs, fireflies. Non-luminous (reflect light): Moon, planets, people, paper.
- The Moon shines by reflected sunlight.
- **Natural** sources: Sun, stars, lightning, glow-worms. **Artificial:** lamps, candles, torches, LEDs.
- **Incandescent** sources glow because they are hot (filament bulb, flame); **luminescent** ones are cold (fluorescent tube, LED, firefly).
"""

S['Propagation of light'] = """
## ⚡ Pinhole camera
- Magnification = image distance ÷ object distance = image height ÷ object height.
- ⚡ 20 m tree, 50 m away, screen 10 cm behind → image **4 cm** high.
- Image real and inverted; larger hole → brighter, blurred.

## ⚡ Shadows and eclipses
- Point source → umbra only; extended source → umbra + penumbra.
- Solar eclipse: Moon between Sun and Earth. Lunar eclipse: Earth between Sun and Moon.
"""

S['Reflection of light'] = """
## ⚡ Plane mirrors
- Images between two mirrors at angle θ: n = 360/θ − 1. ⚡ 60° → **5 images**.
- Mirror turned through θ → reflected ray turns **2θ**.
- Walk towards a mirror at v → you approach your image at **2v**.
- Minimum mirror height to see yourself fully = half your height.

## ⚡ Curved mirrors
- f = r/2; 1/f = 1/u + 1/v; m = v/u.
- Object at C (2f) → image at C, same size. Object at f → image at infinity.
- Convex mirror: always virtual, upright, smaller (driving mirror). Concave: shaving, dentist, torch reflector (bulb at F).
"""

S['Refraction'] = """
## ⚡ Refractive index four ways
- n = sin i/sin r = c/v = real depth/apparent depth = 1/sin c.
- ⚡ Pool 2 m deep, n = 4/3 → looks **1.5 m** deep; object appears raised by d(1 − 1/n).
- ⚡ Glass n = 1.5 → speed = 3 × 10⁸ ÷ 1.5 = **2 × 10⁸ m/s**; critical angle ≈ 42°.

## ⚡ Total internal reflection
- Needs denser → less dense and i > c. Water c ≈ 49°, glass ≈ 42°, diamond ≈ 24° (sparkles).
- **Between two media:** ₁n₂ = n₂/n₁.
"""

S['Glass prism and lenses'] = """
## ⚡ Lens formula fast
- 1/f = 1/u + 1/v (real positive); m = v/u.
- **Object at 2f → image at 2f, same size.** ⚡ f = 10 cm, u = 20 cm → v = 20 cm, m = 1.
- **u = 15, f = 10:** 1/v = 1/10 − 1/15 = 1/30 → v = **30 cm**, m = 2.
- **Power** = 1/f in metres: 25 cm → **4 D**; −50 cm → −2 D. Lenses in contact: add powers.

## ⚡ Image types
- Convex: object beyond F → real, inverted; inside F → virtual, upright, magnified (magnifier).
- Concave: always virtual, upright, diminished.
- **Minimum distance** between object and real image = 4f.

## ⚡ Prism
- n = sin((A + D)/2) ÷ sin(A/2). ⚡ A = 60°, D = 30° → n = sin 45°/sin 30° = **√2**.
"""

S['Optical instruments'] = """
## ⚡ Eye defects
- Short sight → can't see far → **concave** (diverging) lens. Long sight → can't see near → **convex** lens.
- Lens for short sight: f = −(far point). For long sight: 1/f = 1/25 − 1/(near point) (in cm).

## ⚡ Telescope and microscope
- Astronomical telescope, normal adjustment: length = f₀ + fₑ; M = f₀/fₑ. ⚡ 100 cm and 5 cm → M = **20**, length 105 cm.
- Microscope: M = m₀ × mₑ. Magnifying glass: M = 1 + 25/f (image at near point).
- Camera ↔ eye: diaphragm ↔ iris, film ↔ retina, focusing by moving lens ↔ by changing lens shape.
"""

S['Dispersion of light and colours'] = """
## ⚡ Colours in one look
- ROYGBIV: red deviates least (longest λ), violet most.
- Light adds: R + G = yellow, R + B = magenta, G + B = cyan, R + G + B = white.
- **Object colour under coloured light:** shows its colour only if that colour is in the light; otherwise black. ⚡ Red rose under blue light → **black**; white shirt under green light → green.
- Filters pass their own colour; red filter + green filter → black.
"""

S['Electromagnetic spectrum'] = """
## ⚡ Order
- Increasing frequency: **R**adio, **M**icrowave, **I**nfrared, **V**isible, **U**ltraviolet, **X**-rays, **G**amma ("Raging Martians Invaded Venus Using X-ray Guns"). Wavelength runs the other way.
- All travel at 3 × 10⁸ m/s in a vacuum. E = hf: gamma has the most energy.

## ⚡ Uses and detectors
- IR: remotes, heaters, night vision (detector: thermopile, blackened thermometer). UV: sterilising, fluorescence (fluorescent paper). X-rays: bones (photographic film). Gamma: cancer treatment (G-M tube). Microwaves: cooking, radar.
"""

S['Electrostatics'] = """
## ⚡ Coulomb's law ratios
- F ∝ q₁q₂/r²: distance doubled → F/4; both charges doubled → 4F.
- **Touching identical spheres** share charge equally: +6 and −2 → each **+2**.

## ⚡ Field and potential
- E = F/q = kQ/r²; between plates E = V/d. ⚡ 100 V across 2 cm → **5000 V/m**.
- Work moving charge: W = qV. Electron accelerated through V gains eV.

## ⚡ Facts
- Induction gives the opposite charge; contact gives the same. Charge collects at sharp points. Repulsion is the only sure test of charge type.
"""

S['Capacitors'] = """
## ⚡ Combinations (opposite of resistors)
- Parallel: C = C₁ + C₂. Series: 1/C = 1/C₁ + 1/C₂ → two in series: C₁C₂/(C₁ + C₂). n equal in series: C/n.
- ⚡ 2 μF and 3 μF: series **1.2 μF**, parallel **5 μF**.

## ⚡ Charge and energy
- Q = CV; W = ½CV² = ½QV = Q²/2C.
- Series: same Q on each; parallel: same V on each.
- C = εA/d: double the area → 2C; double the gap → C/2; dielectric of constant k → kC.
- **Battery stays connected:** V fixed. **Disconnected:** Q fixed.
"""

S['Electric cells'] = """
## ⚡ Internal resistance
- E = I(R + r); terminal p.d. V = E − Ir = IR.
- ⚡ E = 12 V, r = 1 Ω, R = 5 Ω → I = **2 A**, V = **10 V**, lost volts 2 V.
- **Find r from two readings:** r = (E − V)/I.
- Short circuit current = E/r. Maximum power to R when R = r.

## ⚡ Cells together
- n in series: nE and nr. n identical in parallel: E and r/n.

## ⚡ Facts
- Polarisation (H₂ bubbles) → depolariser MnO₂. Local action (impure zinc) → amalgamate. Lead–acid: 2 V per cell, rechargeable.
"""

S['Current electricity'] = """
## ⚡ Resistors fast
- Two in parallel: **product ÷ sum**. ⚡ 6 Ω ∥ 3 Ω = **2 Ω**. n equal R in parallel: R/n. Parallel total is smaller than the smallest.
- Series: add.
- **Current divides inversely:** in 6 Ω ∥ 3 Ω, the 3 Ω takes ⅔ of the current.

## ⚡ Resistivity
- R = ρL/A: wire stretched to twice the length (same volume) → **4R**; double the diameter → R/4.

## ⚡ Bridges and meters
- Metre bridge balance: R₁/R₂ = l/(100 − l). Potentiometer: E₁/E₂ = l₁/l₂.
- **Shunt** for an ammeter: S = IgRg/(I − Ig). **Multiplier** for a voltmeter: R = V/Ig − Rg.

## ⚡ Charge and electrons
- Q = It. Number of electrons = Q ÷ (1.6 × 10⁻¹⁹). ⚡ 1 A for 1 s → 6.25 × 10¹⁸ electrons.
"""

S['Electrical energy and power'] = """
## ⚡ Power three ways
- P = IV = I²R = V²/R. Pick the one with the two quantities you know.
- **Resistance of an appliance** = V²/P. ⚡ 240 V, 60 W bulb → **960 Ω**.
- **Same appliance on half the voltage** → quarter of the power.

## ⚡ Cost and fuses
- Cost = kW × hours × rate. ⚡ 2 kW for 5 h at ₦50/kWh → **₦500**.
- Fuse just above I = P/V. ⚡ 3 kW on 240 V → 12.5 A → 13 A fuse.

## ⚡ Brightness
- Series bulbs: higher-resistance (lower-watt) bulb is brighter. Parallel: higher-watt bulb is brighter.
"""

S['Conduction of electricity through liquids'] = """
## ⚡ Faraday's law
- m = zIt. ⚡ z = 3.3 × 10⁻⁷ kg/C, 2 A for 1000 s → **0.66 g**.
- **Two cells in series** (same charge): masses ∝ molar mass ÷ charge on ion. Copper (63.5, 2+) vs silver (108, 1+).
- Moles of electrons = It ÷ 96 500.

## ⚡ Electroplating
- Object = cathode; plating metal = anode; electrolyte contains the plating metal's ions.
"""

S['Gases'] = """
## ⚡ Discharge tubes
- Need low pressure and high voltage. Cathode rays = electrons: negative, straight lines, deflected by E and B fields, cause fluorescence, have momentum.
- Cathode rays hitting a metal target → X-rays.
- **Electron speed** after accelerating through V: ½mv² = eV. ⚡ Energy gained = e × V joules.
- Uses of gas discharge: neon signs, fluorescent tubes, sodium street lamps (yellow), lightning is natural discharge.
"""

S['Magnets and magnetic fields'] = """
## ⚡ Facts that settle questions
- Only **repulsion** proves a magnet. Field lines N → S outside, never cross.
- Soft iron: temporary (electromagnets, cores). Steel: permanent.
- Demagnetise: heat, hammer, or withdraw slowly from a coil carrying a.c.
- Dip 0° at the magnetic equator, 90° at the poles. Declination: angle between true and magnetic north.
- **Field of a solenoid:** right-hand grip — fingers along the current, thumb points to N.
"""

S['Force on a current-carrying conductor'] = """
## ⚡ Size of the force
- F = BIL sin θ. ⚡ 0.5 T, 4 A, 0.2 m at 90° → **0.4 N**. Parallel to the field → 0.
- Moving charge: F = Bqv; circular path radius r = mv/(Bq).

## ⚡ Direction
- **Fleming's left-hand rule** (motors): thumb Force, first finger Field, second finger Current.
- Parallel wires: same direction attract, opposite repel.
- Motor speed up: more current, more turns, stronger magnet.
"""

S['Electromagnetic induction'] = """
## ⚡ Transformers
- Vs/Vp = Ns/Np = Ip/Is. ⚡ 240 V to 12 V with 2000 primary turns → **100 secondary turns**.
- Efficiency = VsIs/VpIp × 100%. Works only on a.c.
- High-voltage transmission: same power at higher V → lower I → I²R loss falls with the square.

## ⚡ Induced e.m.f.
- E = BLv for a moving rod; E = NΔΦ/Δt for a coil. Generator peak e.m.f. = NBAω.
- **Fleming's right-hand rule** (generators). Lenz: opposes the change.
- a.c. generator: slip rings; d.c. generator: split ring.
"""

S['Inductance'] = """
## ⚡ Formulas
- E = −L ΔI/Δt; energy = ½LI²; Xₗ = 2πfL.
- ⚡ L = 0.5 H, current falls 4 A in 0.1 s → e.m.f. **20 V**.
- Inductance rises with more turns and an iron core; inductors oppose changes in current (sparks at switches).
"""

S['Eddy current'] = """
## ⚡ Facts
- Induced in solid metal in a changing field; waste energy as heat.
- Reduced by **laminating** cores.
- Useful in induction cookers, metal detectors, magnetic braking, damping of meter needles.
- **Magnet through a copper tube** falls slowly: the eddy currents oppose its motion (Lenz's law).
- Transformer energy losses to know: eddy currents (laminate), hysteresis (soft iron), copper I²R (thick wires), flux leakage (good core design).
"""

S['Simple a.c. circuits'] = """
## ⚡ r.m.s. and peak
- Vrms = V₀/√2 ≈ 0.707V₀; V₀ = 1.414Vrms. ⚡ 240 V mains → peak ≈ **339 V**.

## ⚡ Reactance and impedance
- Xc = 1/(2πfC) (falls with f); Xₗ = 2πfL (rises with f).
- Z = √(R² + (Xₗ − Xc)²). ⚡ R = 3, Xₗ − Xc = 4 → Z = **5 Ω**.
- **Resonance:** Xₗ = Xc → f₀ = 1/(2π√(LC)); Z = R, current maximum.
- Phase: **CIVIL** — in C, I leads V; in L, V leads I (by 90°).
- Power factor = cos φ = R/Z; power used only in R.
"""

S['Elementary modern physics'] = """
## ⚡ Decay bookkeeping
- α: A − 4, Z − 2. β⁻: A same, Z + 1. γ: no change.
- **Count α and β from A and Z:** number of α = ΔA ÷ 4; number of β = 2 × (number of α) − ΔZ.
- ⚡ U-238 (92) → Pb-206 (82): α = 32 ÷ 4 = **8**; β = 16 − 10 = **6**.

## ⚡ Half-life
- Fraction left = (½)ⁿ where n = time ÷ half-life. ⚡ 3 half-lives → ⅛ left, ⅞ decayed.
- 1/16 left → **4** half-lives.

## ⚡ Photoelectric and energy levels
- hf = W₀ + KEmax; threshold f₀ = W₀/h; stopping potential eV = KEmax.
- Photon energy E = hc/λ; quick: E (eV) ≈ 1240 ÷ λ (nm). ⚡ 620 nm → **2 eV**.
- Energy-level jump: hf = E₂ − E₁. de Broglie: λ = h/mv. E = mc².
"""

S['Introductory electronics'] = """
## ⚡ Diodes and rectifiers
- Conducts when forward-biased (p to +, arrow in the direction of current).
- Half-wave: 1 diode; full-wave: 4 diodes (bridge) or 2 with a centre tap; capacitor smooths.

## ⚡ Semiconductors
- n-type: pentavalent dopant (P, As) → electrons. p-type: trivalent dopant (B, Ga, In) → holes.
- Resistance of a semiconductor falls when heated (metals rise).
- Transistor current gain β = Ic/Ib; Ie = Ib + Ic.
"""

S['Fibre optics and lasers'] = """
## ⚡ Facts
- Optical fibre works by **total internal reflection**; core has a higher refractive index than cladding.
- LASER: Light Amplification by Stimulated Emission of Radiation. Light is monochromatic, coherent, directional, intense.
- Uses: communication cables, endoscopes; laser surgery, cutting, CD readers, barcode scanners.
"""
