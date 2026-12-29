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
## ⚡ F = ma with the net force
- **Net force = the forces in the direction of motion − those against it** (friction, opposite pulls). ⚡ 100 N and 60 N in opposite directions on 10 kg → a = 40 ÷ 10 = **4 m/s²**.
- **Forces at right angles:** add them with Pythagoras first. ⚡ 12 N and 5 N on 5 kg → 13 N → **2.6 m/s²**.
- **Blocks pushed or pulled together:** a = F ÷ (total mass). ⚡ P 27.3 kg and Q 6.2 kg pushed by F → a = F ÷ 33.5.
- **Ratios:** F ∝ ma. ⚡ Masses 3 : 1, accelerations 2 : 9 → forces 6 : 9 = **2 : 3**. ⚡ Mass doubled, force halved → **a/4**.
- **F = ma then v = u + at.** ⚡ 16 N on 4 kg from rest → a = 4 → after 5 s, **20 m/s**.
- **Retarding force = m × deceleration = m(u − v)/t.** ⚡ 25 kg, 20 m/s² → **500 N**. ⚡ 8 kg from 30 m/s to rest in 2.5 s → **96 N**.

## ⚡ Smooth slope
- **a = g sin θ** down a smooth incline (the mass doesn't matter). ⚡ 30° → **5 m/s²**; 60° → 10 × 0.866 ≈ **8.66 m/s²**.
- With friction: a = (mg sin θ − friction) ÷ m.

## ⚡ Lifts, ropes and scales: R = m(g ± a)
- **Accelerating up (or slowing while going down): R = m(g + a)** → you feel heavier.
- **Accelerating down (or slowing while going up): R = m(g − a)** → you feel lighter. Scale reads less than your weight → the lift **accelerates downwards**.
- **Free fall (a = g): R = 0** → weightless (a man in a falling lift feels no weight).
- ⚡ 1000 kg lift going down at 1.0 m/s² → T = 1000 × (10 − 1) = **9000 N**.
- ⚡ Force to lift 60 kg at 10 m/s² upwards → 60 × (10 + 10) = **1200 N**.
- ⚡ 2 kg speeding up from 10 to 40 m/s in 4 s while rising → a = 7.5 → force = 2 × 17.5 = **35 N**.
- **Apparent loss of weight = ma.** ⚡ 70 kg, going down at 1.5 m/s² → **105 N**.

## ⚡ Momentum and impulse
- **p = mv (kg m/s = N s).** ⚡ 5.0 kg at 10 m/s → **50 kg m/s**.
- **Impulse = Ft = change in momentum = m(v − u).** ⚡ 5 N for 5 s from rest → **25 kg m/s**.
- **Force = change in momentum ÷ time.** ⚡ 16 → 21 kg m/s in 0.5 s → **10 N**. ⚡ 12 → 16 kg m/s in 0.2 s → **20 N**.
- **Rebound: the velocity changes sign, so add the speeds.** ⚡ 0.8 kg hits a wall at 5 m/s and comes back at 5 m/s → impulse = 0.8 × (5 + 5) = **8 N s**.
- ⚡ Starts at 4 m/s, a = 5 m/s² for 2 s → v = 14 m/s, Δv = 10; impulse 60 → m = **6 kg**.
- **Rocket thrust = (mass of gas per second) × (gas speed).** ⚡ 10 kg/s at 5 × 10³ m/s → **5 × 10⁴ N**.
- **Same force for the same time → the same change of momentum**; the lighter body gets the bigger speed.
- Bending your knees on landing, crumple zones, padded gloves: a **longer time** → a smaller force for the same Δp.

## ⚡ Collisions: total momentum before = total momentum after
- **Stick together:** v = (m₁u₁ + m₂u₂) ÷ (m₁ + m₂).
- ⚡ 0.05 kg bullet at 200 m/s into a 0.95 kg block → v = 10 ÷ 1.0 = **10 m/s**.
- ⚡ 0.1 kg arrow at 15 m/s into a 0.4 kg block → 1.5 ÷ 0.5 = **3 m/s**.
- ⚡ 12 kg at 4.2 m/s hits 18 kg at rest, they join → 50.4 ÷ 30 = **1.68 m/s**.
- ⚡ 800 kg at 80 km/h and 1200 kg at 40 km/h, same direction, stick → (64 000 + 48 000) ÷ 2000 = **56 km/h**.
- **Explosions and recoil** (start at rest, total momentum 0): m₁v₁ = m₂v₂ in opposite directions. ⚡ 40 kg boy jumps off at 1.5 m/s → the board gets 60 kg m/s backwards.
- **Elastic:** momentum and KE both conserved. **Inelastic:** momentum conserved, **KE decreases** (to heat, sound). Bodies that stick together = perfectly inelastic.

## ⚡ The three laws in one line each
- **1st:** no net force → rest or steady straight-line motion (inertia; **mass measures inertia**). Constant momentum → **net force = 0**.
- **2nd:** net force = rate of change of momentum (F = ma). Impulse comes from this law.
- **3rd:** every action has an equal and opposite reaction **on the other body**. Rockets, jet engines, gun recoil and walking all use the 3rd law.
- **Towing:** the force the car exerts on the bus equals the force the bus exerts on the car (3rd law), even while they speed up.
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
## ⚡ Units first
- **km/h → m/s: ÷ 3.6 (× 5/18).** 90 km/h = **25 m/s**, 72 km/h = 20 m/s, 36 km/h = 10 m/s.
- Distance at a steady speed: **s = speed × time** (keep the units matching). ⚡ 120 km/h for 4 min → 120 × 4/60 = **8 km**.

## ⚡ Pick the equation by the missing quantity
- No s: **v = u + at** · No v: **s = ut + ½at²** · No t: **v² = u² + 2as** · No a: **s = ½(u + v)t**.
- **Average speed = (u + v)/2 only when the acceleration is uniform.**
- ⚡ 15 m/s, accelerating at 4 m/s² for 10 s → s = 150 + 200 = **350 m**.
- ⚡ a = 4 m/s² covers 250 m in 10 s: 250 = 10u + 200 → **u = 5 m/s**.

## ⚡ From rest: ready answers
- **s = ½at², v = at, v² = 2as.** ⚡ 2 m/s² for 4 s → **16 m**. ⚡ 2 m/s² over 9 m → v = √36 = **6 m/s**. ⚡ 3 m/s² over 24 m → **12 m/s**.
- **a = 2s/t².** ⚡ 40 m in 10 s from rest → a = 80 ÷ 100 = **0.8 m/s²**.
- Distances in successive equal seconds go **1 : 3 : 5 : 7** (odd numbers); total distance ∝ t².
- **Distance in the nth second: sₙ = u + ½a(2n − 1).** ⚡ From rest, a = 10 m/s², the 10th second → 5 × 19 = **95 m**.
- Same distance, different accelerations from rest: **t ∝ 1/√a**. ⚡ X has twice Y's acceleration → t_X : t_Y = **1 : √2**.

## ⚡ Stopping
- **Time to stop = u ÷ deceleration.** ⚡ 20 m/s at 2 m/s² → **10 s**.
- **Stopping distance = u² ÷ 2a = (u/2) × t.** ⚡ 90 km/h (25 m/s) stopped in 10 s → 12.5 × 10 = **125 m**.
- Stopping distance ∝ u²: double the speed → **4 ×** the distance.

## ⚡ Graphs
- **s–t: slope = velocity** (a straight line = uniform velocity; flat = at rest). **v–t: slope = acceleration; area = distance.**
- **Slope from two points:** a = (v₂ − v₁) ÷ (t₂ − t₁). ⚡ (10 s, 15 m/s) and (20 s, 35 m/s) → **2 m/s²**. ⚡ (5, 15) and (20, 60) → **3 m/s²**.
- **Area:** triangle = ½ × base × height; trapezium = ½ × (sum of the parallel sides) × width. Add the pieces for the total distance.
- **Average velocity from a v–t graph** = total area ÷ total time.
- **s against t² graph** (from rest): a straight line with **slope = ½a**.
- Two bodies on a distance–time graph meet where their lines cross.
- **Velocity as a formula:** acceleration = rate of change. ⚡ v = 10 + 2t² → a = 4t → at t = 5 s, **20 m/s²**.

## ⚡ Free fall (g = 10 m/s²)
- **Dropped:** v = gt, h = 5t², v = √(2gh), t = √(2h/g).
- ⚡ 3 s → **45 m**. ⚡ 45 m → **3 s**. ⚡ 10 m → v = √200 = **14.1 m/s**. ⚡ 25 m → v = **22.4 m/s**, t = **2.24 s**. ⚡ 50 m → t = √10 = **3.16 s**.
- **Thrown up at u:** time to the top = u/g; maximum height = u²/2g; back to the start after 2u/g. **At the top v = 0, but a = g.**
- ⚡ 15 m/s up → top after **1.5 s**. ⚡ Top after 4 s → u = **40 m/s**. ⚡ Reaches 500 m → u = √(2 × 10 × 500) = **100 m/s**.
- **Thrown up from a height h above the ground:** use −h = ut − 5t² and take the positive root. ⚡ 10 m/s up from 2 m: 5t² − 10t − 2 = 0 → t ≈ **2.2 s**.
- **Ball dropped from the top while another is thrown up from the bottom at u:** they meet after **t = h ÷ u**.
- With no air resistance, a stone and a feather (or steel and wood) land **together**: g is the same for all.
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
## ⚡ Density: ρ = m/V
- **1 g/cm³ = 1000 kg/m³.** ⚡ 540 g in 200 cm³ → **2.7 g/cm³**. Sphere: ρ = m ÷ (πd³/6) = **6m/(πd³)**.
- **Mass stays the same when the volume changes.** ⚡ 400 cm³ of oil at 0.9 g/cm³ (360 g) becomes 0.6 g/cm³ → V = **600 cm³**. ⚡ 90 g of ice (0.9 g/cm³) = 100 cm³ melts to 90 cm³ of water → volume falls by **10 cm³**.
- **Mixture density = total mass ÷ total volume** (never average the densities). ⚡ 2 m³ at 1000 + 3 m³ at 8000 → 26 000 ÷ 5 = **5200 kg/m³**.
- **Length of a rod:** L = m ÷ (ρA). ⚡ 1.76 kg at 7000 kg/m³, A = 0.001257 m² → **0.2 m**.
- ⚡ 60 L tank (10 kg) full of fuel of RD 0.72 → 10 + 60 × 0.72 = **53.2 kg**.

## ⚡ Relative density (no unit)
- **RD = density of substance ÷ density of water = weight in air ÷ loss of weight in water.**
- ⚡ 45 N in air, 15 N in water → 45 ÷ 30 = **1.5**.
- **Liquid's RD = loss in the liquid ÷ loss in water.** ⚡ 10 N, 6 N in water, 7 N in X → 3 ÷ 4 = **0.75**. ⚡ 60.0, 44.9 (water), 48.2 (X) → 11.8 ÷ 15.1 ≈ **0.78**.
- **Density bottle:** RD = (mass of liquid) ÷ (mass of the same volume of water). ⚡ Empty 15.2 g, kerosene 24.8 g, water 27.2 g → 9.6 ÷ 12 = **0.8**. ⚡ Empty 2 N, water 5 N, oil 4 N → 2 ÷ 3 ≈ **0.67**.
- **Hare's apparatus:** RD = height of water ÷ height of liquid. ⚡ 26.5 cm and 20.4 cm → **1.30**.
- RD is measured with a **hydrometer** (liquids) or a density bottle.
- ⚡ Solid 4.8 g in air, 2.8 g in water, 3.2 g in kerosene → solid RD 4.8/2 = 2.4, kerosene 1.6/2 = 0.8 → ratio **3 : 1**.

## ⚡ Upthrust (Archimedes)
- **Upthrust = weight of fluid displaced = V × ρ × g = loss of weight.**
- ⚡ 50 cm³ in water → 50 × 10⁻⁶ × 1000 × 10 = **0.5 N**. ⚡ A 0.1 m cube in water → 10⁻³ × 1000 × 10 = **10 N**. ⚡ 4.2 × 10⁻⁴ m³ in 1028 kg/m³ → **≈ 4.3 N**.
- ⚡ Displaces 0.3 kg of water → upthrust **3 N**.
- **Volume from loss of weight:** V = loss ÷ (ρg). ⚡ 96 N in air, 32 N in water → V = 64 ÷ 10 000 = **6.4 × 10⁻³ m³**.
- **Weight in water = weight − upthrust.** ⚡ RD 5, 60 N in air → upthrust 60/5 = 12 → **48 N**.
- **Part immersed:** use only the immersed volume. ⚡ 400 cm³ at 2.5 g/cm³, half in water → 10 N − 2 N = **8 N** on the balance. ⚡ 20 cm³ at 2.5, half in → 0.5 N − 0.1 N = **0.4 N**.
- **Apparent weight = mg − Vρg.** ⚡ 1 m³, 2 kg, in a liquid of 1 kg/m³ → 20 − 10 = **10 N**.

## ⚡ Floating
- **A floating body displaces its own weight of fluid.** Forces on it: **weight down, upthrust up**, and they are equal.
- **Fraction submerged = ρ_body ÷ ρ_liquid.** ⚡ 700 g cube of side 10 cm → ρ = 0.7 → floats **70 % submerged**.
- **Same body in two liquids: ρ₁ × fraction₁ = ρ₂ × fraction₂.** ⚡ 0.5 submerged in water, 0.4 in oil → ρ_oil = 1000 × 0.5/0.4 = **1250 kg/m³**.
- Floats in P (RD 2.0) and Q (RD 1.5): it sinks **deeper in Q** (the less dense liquid); the upthrust is the same in both.
- **Just floats fully immersed → ρ_liquid = ρ_body.** ⚡ 2 kg, 500 cm³ → **4000 kg/m³**.
- **Cylindrical hydrometer:** ρ = m ÷ (A × depth). ⚡ 20 g, 0.54 cm², 25 cm deep → 20 ÷ 13.5 ≈ **1.48 g/cm³**.
- **Ship from sea water to fresh water:** fresh water is less dense, so it **sinks lower**: less of it shows above the water.
- Submarine: fills ballast tanks to sink, blows them out to rise. Balloon: rises while the upthrust from the air is greater than its weight.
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
## ⚡ Latent heat: Q = mL (temperature stays the same)
- Usual values: **Lf (ice) = 3.36 × 10⁵ J/kg = 336 J/g; Lv (water) = 2.26 × 10⁶ J/kg ≈ 2260 J/g; c (water) = 4200 J/kg K = 4.2 J/g K.** Always use the values the question gives.
- "Lv of lead = 8.7 × 10⁵ J/kg" means **8.7 × 10⁵ J turns 1 kg of liquid lead at its boiling point into vapour**, with no change in temperature.
- ⚡ 0.05 kg of ice melted by 70 % of the heat supplied → needed 0.05 × 3.36 × 10⁵ = 16 800 J → supplied = 16 800 ÷ 0.7 = **24 000 J**.

## ⚡ Electrical heating: Pt = mL (or I²Rt = mL)
- ⚡ 2 A through 5 Ω for 30 s → 2² × 5 × 30 = 600 J evaporates 5 g → L = 600 ÷ 0.005 = **1.2 × 10⁵ J/kg**.
- ⚡ 100 g of ice at 0 °C melts in 60 s → P = 0.1 × 3.36 × 10⁵ ÷ 60 = **560 W**.
- ⚡ A 1500 W kettle boils away 0.3 kg in 300 s → L = 1500 × 300 ÷ 0.3 = **1.5 × 10⁶ J/kg**.
- **Time to boil off: t = mL ÷ P.** ⚡ 1000 W, 2 kg, L = 2.3 × 10⁶ J/kg → **4600 s**.

## ⚡ Several stages: add one term per stage
- **Warm (mcΔθ) → melt (mLf) → warm (mcΔθ) → boil (mLv).** Flat parts of a heating curve = changes of state.
- ⚡ 50 g of water at 80 °C to steam (c = 4.2 J/g K, L = 2260 J/g): 50 × 4.2 × 20 + 50 × 2260 = 4200 + 113 000 = **117 200 J**.
- ⚡ 2 kg of ice at −2 °C to water at 0 °C: 2 × 2090 × 2 + 2 × 3.36 × 10⁵ = 8360 + 672 000 = **680 360 J**.
- Steam condensing and cooling: mLv + mcΔθ. ⚡ 0.02 kg condensing then cooling to 97 °C → 0.02 × Lv + 0.02 × 4200 × 3.

## ⚡ Heat lost = heat gained (mixtures)
- **Water needed to melt ice:** m_w × c × θ = m_ice × Lf. ⚡ 42 g of ice, water at 17 °C (c = 4.2, L = 336 J/g) → m = 42 × 336 ÷ (4.2 × 17) ≈ **198 g**.
- **Hot metal on ice:** m_ice = m c Δθ ÷ Lf. ⚡ 1 kg of copper (c = 400 J/kg K) from boiling water (100 °C) → 40 000 ÷ 3.36 × 10⁵ ≈ **0.12 kg** of ice melts; 2 kg → **0.24 kg**.

## ⚡ Why questions
- **Steam scalds worse than boiling water:** it gives out its large **latent heat** as it condenses on the skin, then the heat of the hot water as well.
- **Melting ice cools a drink better than ice-cold water:** it takes in latent heat of fusion as it melts.
- **Petrol (or spirit) cools a finger more than water:** it evaporates faster and takes latent heat from the skin.
- **A liquid cools as it evaporates:** the most energetic (fastest) molecules escape, so the average KE of those left falls.
- While ice is melting (even half melted), **the temperature stays at 0 °C**.
- **Melting point = freezing point** of the same substance. **Boiling point** = the steady temperature at which a liquid turns into vapour.
- **Solid straight to gas = sublimation** (iodine, naphthalene, dry ice, ammonium chloride).
- A red-hot metal dropped into boiling water makes it **boil more vigorously**, but the temperature stays **100 °C**.

## ⚡ Evaporation vs boiling
- **Evaporation:** at **any** temperature, from the **surface** only, quietly, causes cooling. **Boiling:** at **one** temperature (when SVP = external pressure), throughout the liquid, with bubbles.
- **Faster evaporation:** higher temperature, larger surface, wind (draught), dry air, lower pressure, more volatile liquid. **Slower:** humid air, still air, small surface, cold.

## ⚡ Pressure and impurities
- **Impurities (salt): melting point down, boiling point up.** Salt on ice → it melts below 0 °C.
- **More pressure: boiling point up** (pressure cooker cooks faster, saving time and fuel). **Less pressure: boiling point down** (water boils below 100 °C on a mountain, so food cooks slowly).
- **More pressure lowers the melting point of ice → regelation:** a loaded wire cuts through a block of ice but the ice freezes again behind it; skating and snowballs work the same way.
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
## ⚡ Pitch, loudness, quality
- **Pitch ↔ frequency. Loudness ↔ amplitude (intensity). Quality (timbre) ↔ the overtones present.**
- Two instruments playing the same note (same frequency) are told apart by their **quality**, because they give **different overtones**.
- Pitch is **not** affected by amplitude or loudness.
- **Octave = twice the frequency.** A **tuning fork** gives an almost pure note (no overtones).
- A fork sounds louder pressed on a table: the table is set into **forced vibration** and moves more air.
- **Siren frequency = holes × revolutions per second.** ⚡ 32 holes at 25 rev/s → **800 Hz**.
- Wind instruments (flute, trumpet, organ pipe) sound by a **vibrating air column**; string instruments (guitar, violin, piano) by a string; drums by a skin (membrane).

## ⚡ Strings: f = (1/2L)√(T/μ), μ = mass per unit length
- **f ∝ 1/L, f ∝ √T, f ∝ 1/√μ.**
- ⚡ Tension × 4 → f × 2: 14 Hz → **28 Hz**; 50 Hz → **100 Hz**.
- ⚡ 225 Hz at 225 N, tension raised to 324 N → 225 × √(324/225) = 225 × 18/15 = **270 Hz**.
- **To halve f:** double the length or quarter the tension. **One octave up:** halve the length or × 4 the tension.
- Load hanging in water → less tension (upthrust) → **lower** frequency.
- ⚡ Piano wire 0.5 m, 10 g, 800 N → μ = 0.02 kg/m → v = √(800/0.02) = 200 m/s → f₀ = 200 ÷ 1 = **200 Hz**.
- ⚡ Same length and tension, frequencies 4 : 1 → masses 1 : 16 (f ∝ 1/√m).
- **Speed on a string: v = 2Lf₀.** ⚡ 0.50 m, 200 Hz → **200 m/s**. ⚡ 0.6 m, 220 Hz → **264 m/s**.
- **Harmonics:** a string gives all of them: f₀, 2f₀, 3f₀… The **nth overtone = (n + 1)th harmonic.** ⚡ 450 Hz, 5th overtone → 6 × 450 = **2700 Hz**.
- **n loops:** λ = 2L/n. ⚡ 1.0 m in 10 loops, μ = 10⁻³ kg/m, T = 10 N → v = 100 m/s, λ = 0.2 m → **500 Hz**.
- ⚡ 24 cm string, 2nd overtone (3 loops) → λ = 2 × 24/3 = **16 cm**.

## ⚡ Pipes
- **Closed pipe:** node at the closed end, **antinode at the open end**; λ = 4L; f₀ = v/4L; **odd harmonics only** (f₀, 3f₀, 5f₀…). nth overtone = **(2n + 1)f₀**.
- ⚡ 4th overtone of a closed pipe = 9f₀ = 900 Hz → **f₀ = 100 Hz**.
- ⚡ Closed pipe 80 cm with v = 340 m/s → 340 ÷ 3.2 ≈ **106 Hz**.
- **Open pipe:** antinodes at both ends; λ = 2L; f₀ = v/2L; **all harmonics**. nth overtone = (n + 1)f₀.
- Open pipe, 3rd overtone (4th harmonic): **4 nodes and 5 antinodes**.
- An open pipe of the same length gives a fundamental **twice** that of a closed pipe.
- **Distance between two neighbouring nodes (or antinodes) = λ/2**; node to the next antinode = λ/4.

## ⚡ Resonance tube (closed at one end)
- **First resonance: L₁ + e = λ/4; second: L₂ + e = 3λ/4 → λ = 2(L₂ − L₁), e = (L₂ − 3L₁)/2** (end correction).
- **Speed: v = 4f(L₁ + e) = 2f(L₂ − L₁).**
- ⚡ 340 Hz fork, v = 340 m/s → λ = 1 m → first resonance at a column of about **25 cm**, second at **75 cm**.
- The sound gets louder at resonance because the air column's natural frequency **equals** the fork's frequency.
- Higher-frequency forks resonate with **shorter** air columns.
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
## ⚡ Plane mirror angles
- **Angle with the mirror = 90° − angle of incidence.** ⚡ i = 55° → the reflected ray makes **35°** with the mirror.
- **Glancing angle g** (the angle between the ray and the mirror): **deviation = 2g**. ⚡ g = 60° → deviation **120°**.
- **Deviation = 180° − 2i.** ⚡ To turn a ray through 120°: 180 − 2i = 120 → **i = 30°**.
- **Mirror turned through θ → the reflected ray turns through 2θ.** ⚡ Mirror turned 30° → the ray turns **60°**.
- **Two mirrors at 90°:** the ray comes back parallel to where it started (turned through 180°). Angle at M₂ = 90° − (angle at M₁).
- Two mirrors at angle θ: the total deviation after reflecting once from each = **360° − 2θ**.

## ⚡ Plane mirror images
- Image is as far **behind** the mirror as the object is in front. Object–image distance = **2 × object distance**. ⚡ 2 m in front → **4 m** apart.
- Moving the object x further away: the image moves x further back too. ⚡ 10 cm, then 8 cm further → the object is 18 cm away, the image **36 cm** from the object.
- **Speeds:** you move at v → your image moves at **v** (relative to the mirror) and at **2v** relative to you. ⚡ Walking at 4 m/s towards it → the gap closes at **8 m/s**. ⚡ Walking away at 3 m/s → the image moves at **3 m/s** away from the mirror (**6 m/s** relative to the boy).
- **Magnification of a plane mirror = 1** (same size), so a 2 cm object gives a 2 cm image.
- Number of images between two mirrors at θ: **n = 360/θ − 1**. ⚡ 60° → **5**; 90° → **3**; n = 7 → θ = 360/8 = **45°**. Parallel mirrors (0°) → infinitely many.
- **Smallest mirror to see your whole height = half your height.**
- Plane mirror image: virtual, upright, same size, same distance behind, **laterally inverted** (left–right swapped). It is never real and never magnified.

## ⚡ Curved mirrors: the numbers
- **f = r/2.** ⚡ r = 36 cm → f = 18 cm; r = 20 cm → f = 10 cm; r = 1 m → f = 0.5 m.
- **1/f = 1/u + 1/v; m = v/u = image height ÷ object height.** (Real is positive: a convex mirror has a negative f and a virtual image a negative v.)
- **Object at C (u = 2f) → image at C, real, inverted, same size, m = 1.** ⚡ u = 20 cm, f = 10 cm → m = **1**, a 2.5 cm object gives a **2.5 cm** image. ⚡ u = 1 m, r = 4 m (f = 2 m): the object is inside F → v = −2 m, virtual, **m = 2**.
- **Real image the same size as the object → put the object at C (u = r).** ⚡ r = 36 cm → **36 cm**.
- ⚡ u = 15 cm, f = 10 cm → v = 30 cm, **m = 2**.
- ⚡ u = 10 cm, f = 5 cm → u = 2f → the image is at **10 cm**, real, inverted, same size.
- **From m and v:** u = v/m, then f from the formula. ⚡ Real image 3 × size at 24 cm → u = 8 cm → 1/f = 1/8 + 1/24 = 4/24 → **f = 6 cm**.
- **Dentist's mirror** (virtual, m = 4, u = 2 cm): v = −8 cm → 1/f = 1/2 − 1/8 = 3/8 → **f ≈ 2.67 cm**.
- **Convex mirror** (f negative): ⚡ r = 1 m → f = −0.5 m; car 4 m away → 1/v = −2 − 0.25 → v = **−0.44 m** (behind the mirror). ⚡ u = 25 cm, v = −5 cm → 1/f = 1/25 − 1/5 → **f = −6.25 cm** (6.25 cm, virtual focus).

## ⚡ Where to put the object (concave mirror)
- **Beyond C** → real, inverted, smaller, between F and C.
- **At C** → real, inverted, same size, at C.
- **Between F and C** → real, inverted, **magnified**, beyond C.
- **At F** → image at **infinity** (parallel beam: the lamp of a headlamp or torch sits at F).
- **Between F and the pole** → **virtual, upright, magnified**, behind the mirror (shaving and make-up mirror; the boy whose face looked bigger).
- A ray through **C** comes straight back along itself (it hits the mirror along a normal). A ray parallel to the axis goes through F; a ray through F comes out parallel.
- Sun's rays converge at the **principal focus**.
- **Convex mirror:** always virtual, upright, diminished, between the pole and F, whatever u is.

## ⚡ Uses
- **Concave:** shaving/make-up, dentist's mirror, reflector in headlamps, torches and searchlights (bulb at F), solar concentrators, telescopes.
- **Convex:** driving (rear-view) mirror and shop-security mirror: upright image and a **wide field of view**. Its drawback: the image is **smaller**, so cars look farther away than they are.
- **Plane:** periscope (two mirrors at 45°), kaleidoscope (mirrors usually at **60°**), looking-glass, sextant. Not a car headlamp (that is concave).
- **Real image** → can be put on a screen; **virtual image** → cannot.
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
## ⚡ Which charge?
- **Rubbing:** ebonite (or polythene) with fur → **ebonite negative**, fur positive. Glass with silk → **glass positive**, silk negative. Only **electrons** move.
- An atom that loses or gains electrons becomes an **ion**. Charge comes from moving electrons (electron theory), never from moving protons.
- **Contact gives the same sign; induction gives the opposite sign.**
- **Charging by induction:** bring the charged rod near → earth the far side (touch with a finger) → remove the finger → **then** remove the rod. A positive rod leaves the sphere **negative**.
- A charged rod attracts an **uncharged** conductor (it induces the opposite charge on the near side). Only **repulsion** proves a body is charged.
- A dry comb picks up paper because it was **charged by friction** and induces opposite charges on the paper.
- Excess electrons = charge ÷ 1.6 × 10⁻¹⁹ C. ⚡ 4.0 × 10⁻¹⁸ C → **25 electrons**.

## ⚡ The gold-leaf electroscope
- **Same sign brought near → leaves diverge more; opposite sign → divergence falls.** ⚡ +rod near +electroscope → **increases**; −rod near +electroscope → **decreases**.
- A **sharp pin** near the cap → the leaves **collapse** (action of points discharges it).
- Earthing a positive conductor: **electrons flow up from the earth** to neutralise it.
- A charged conductor on an insulating stand slowly loses charge to damp air: **leakage**.

## ⚡ Where charges sit
- On a conductor, charge lies on the **outer surface** and crowds at **sharp points** (highest surface density there).
- **Action of points:** a sharp point ionises the air and discharges a body → **lightning conductor** (a pointed rod joined to an earthed copper strip).
- **Petrol tanker chain:** it leads the charge built up by friction to **earth**, so no spark ignites the fuel.
- Two connected conductors share charge until they reach the **same potential** (not the same charge).
- **Electrophorus:** gives many similar charges by induction from one charged plate.

## ⚡ Coulomb's law: F = kq₁q₂/r², k = 1/(4πε₀) = 9 × 10⁹
- Distance doubled → **F/4**; tripled → F/9; halved → 4F. Both charges doubled → **4F**.
- ⚡ Two 1.0 × 10⁻⁶ C charges 0.2 m apart: F = 9 × 10⁹ × 10⁻¹² ÷ 0.04 = **0.225 N**.
- ⚡ 5 µC and 8 µC 0.02 m apart: F = 9 × 10⁹ × 40 × 10⁻¹² ÷ 4 × 10⁻⁴ = **900 N**.
- **Touching identical spheres share equally:** +6 and −2 → each +2.

## ⚡ Field: E = F/q = kQ/r² = V/d
- ⚡ 4 N on 0.2 C → E = **20 N/C**. ⚡ 40 N on 1.0 × 10⁻⁵ C → **4 × 10⁶ N/C**.
- ⚡ F = qE: 1.6 × 10⁻¹⁰ C in 2.0 × 10⁵ N/C → **3.2 × 10⁻⁵ N**; 1.6 × 10⁻⁸ C in 5 × 10⁵ N/C → **8 × 10⁻³ N**.
- **Between plates: E = V/d.** ⚡ 6.5 V across 35 cm → 6.5 ÷ 0.35 ≈ **18.6 V/m**. ⚡ 600 V across 8.0 × 10⁻³ m → **7.5 × 10⁴ V/m**.
- **E ∝ Q at the same point.** ⚡ 50 µC gives 360 N/C → 120 µC gives 360 × 120/50 = **864 N/C**.
- **Acceleration of a charge: a = qE/m.** ⚡ An electron in 1200 V/m: 1.6 × 10⁻¹⁹ × 1200 ÷ 9.1 × 10⁻³¹ ≈ **2.1 × 10¹⁴ m/s²**.
- Field lines go from **+ to −**. Lines leaving both charges and bending apart → **like charges**; lines joining them → **unlike**.

## ⚡ Potential: V = W/q = kQ/r = Q/(4πε₀r)
- ⚡ 8 × 10⁻² J moves 100 µC → V = 0.08 ÷ 10⁻⁴ = **800 V**.
- **Electron accelerated through V gains KE = eV.** ⚡ 40 kV → 1.6 × 10⁻¹⁹ × 4 × 10⁴ = **6.4 × 10⁻¹⁵ J**. ⚡ KE 4.8 × 10⁻¹⁷ J → V = **300 V**.
- **Speed: v = √(2eV/m).** ⚡ 70 kV → √(2 × 1.6 × 10⁻¹⁹ × 7 × 10⁴ ÷ 9.1 × 10⁻³¹) ≈ **1.6 × 10⁸ m/s**.
- Potential is a **scalar** (add with signs); field is a **vector**. Potential falls as 1/r, field as 1/r².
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
## ⚡ Charge and electrons
- **Q = It** (I in A, t in s). ⚡ 100 mA for 2 min = 0.1 × 120 = **12 C**.
- Number of electrons = Q ÷ 1.6 × 10⁻¹⁹. ⚡ 16 mA for 1 s → 0.016 ÷ 1.6 × 10⁻¹⁹ = **1 × 10¹⁷**.
- **Ratio questions:** I = V/R. R halved and V tripled → I × 3 ÷ ½ = **6 times**.

## ⚡ Resistors fast
- Series: add. Two in parallel: **product ÷ sum**. ⚡ 6 Ω ∥ 3 Ω = **2 Ω**. n equal resistors R in parallel → **R/n** (three 3 Ω → 1 Ω).
- Parallel: **1/R = 1/R₁ + 1/R₂ + …**, always less than the smallest. ⚡ 2, 4 and 12 Ω → 1/R = 6/12 + 3/12 + 1/12 = 10/12 → **1.2 Ω**; on 12 V, I = **10 A**.
- **What to add to get a smaller total:** a resistor X in **parallel**, with 1/X = 1/R_new − 1/R_old. ⚡ 200 Ω → 40 Ω: 1/X = 1/40 − 1/200 = 4/200 → **50 Ω in parallel**. 200 → 120 Ω needs **300 Ω in parallel**.
- **Current divides inversely:** in 6 Ω ∥ 3 Ω the 3 Ω takes ⅔. The p.d. is the same across parallel branches.

## ⚡ e.m.f. and internal resistance
- **E = I(R + r)**; terminal p.d. **V = E − Ir = IR**; lost volts = Ir.
- **Open-circuit reading = E.** ⚡ 3.0 V open, 2.6 V with load R → lost volts 0.4 V; **r = R × (E − V) ÷ V**.
- **Efficiency = V ÷ E = R ÷ (R + r).** ⚡ r = 2 Ω, 75% → R ÷ (R + 2) = 0.75 → **R = 6 Ω**.
- **Two readings, one unknown:** write E = I(R + x) twice and equate. ⚡ 5 A with 8 Ω, 7 A with 5 Ω: 5(8 + x) = 7(5 + x) → **x = 2.5 Ω**. ⚡ 3 A with 5 Ω, 6 A with 2 Ω → 15 + 3x = 12 + 6x → **x = 1 Ω**.
- ⚡ A cell gives 0.4 A through 4 Ω and 0.2 A through 10 Ω: 0.4(4 + r) = 0.2(10 + r) → **r = 2 Ω** (E = 2.4 V).
- ⚡ 1.5 V, r = 1 Ω, with 2 Ω and 3 Ω in series: I = 1.5 ÷ 6 = **0.25 A**.

## ⚡ Cells together
- **n identical cells in series:** e.m.f. nE, internal resistance nr.
- **n identical cells in parallel:** e.m.f. **E (unchanged)**, internal resistance **r/n**.
- ⚡ Two 1.5 V, 1 Ω cells in parallel with 2 Ω: I = 1.5 ÷ (2 + 0.5) = **0.6 A**. ⚡ Three 1.5 V, 1 Ω cells in parallel with 2.67 Ω: I = 1.5 ÷ (2.67 + 0.33) = **0.5 A**.
- Cells facing opposite ways in series: e.m.f.s subtract.

## ⚡ Resistivity and conductivity
- **R = ρL ÷ A → ρ = RA ÷ L, A = ρL ÷ R, L = RA ÷ ρ.** Convert cm² → m² (× 10⁻⁴) and mm² → m² (× 10⁻⁶).
- ⚡ 10 Ω, 100 cm, 0.005 cm² → ρ = 10 × 5 × 10⁻⁷ ÷ 1 = **5 × 10⁻⁶ Ω m**. ⚡ 15 m, ρ = 1.8 × 10⁻⁶ Ω m, R = 0.27 Ω → A = **1 × 10⁻⁴ m²**.
- **Conductivity σ = 1/ρ = L ÷ (RA)** (S/m). ⚡ 10 Ω, 5 m, 4.0 × 10⁻³ m² → σ = 5 ÷ 0.04 = **125 S/m**. ⚡ 0.1 Ω, 1.0 m, 2.0 × 10⁻⁷ m² → **5 × 10⁷ S/m**.
- Stretched to n × the length (same volume) → **n² × R**. Recast into another shape → R changes, **ρ does not** (it belongs to the material and the temperature).

## ⚡ Bridges and potentiometers
- **Metre bridge:** R_left ÷ R_right = l ÷ (100 − l), l measured from the left. ⚡ 4 Ω on the left, balance at 40 cm → R = 4 × 60 ÷ 40 = **6 Ω**.
- **Wheatstone bridge (null galvanometer):** P/Q = R/S; no current flows through G.
- **Potentiometer:** E₁ ÷ E₂ = l₁ ÷ l₂. ⚡ 3.06 V at 75 cm → 2.295 V balances at 75 × 2.295 ÷ 3.06 = **56.25 cm**.
- With a potential gradient k (V/cm): **E = k × l**. ⚡ 0.02 V/cm × 75 cm = **1.5 V**.
- Shunt for an ammeter (low, in parallel): S = IgRg ÷ (I − Ig). Multiplier for a voltmeter (high, in series): R = V/Ig − Rg.

## ⚡ Fuse resistance and house circuits
- R = V/I. ⚡ 3 A fuse on 12 V → **4 Ω**.
- Lamps at home are in **parallel**: each gets the full mains voltage and works on its own.
"""

S['Electrical energy and power'] = """
## ⚡ Power three ways
- **P = IV = I²R = V²/R.** Pick the one with the two quantities you know.
- **Resistance of an appliance = V² ÷ P.** ⚡ 240 V, 60 W → **960 Ω**; 240 V, 40 W → **1440 Ω**; 1000 W, 230 V → **52.9 Ω**.
- **Current = P ÷ V.** ⚡ 500 W on 220 V → **2.27 A**. ⚡ Three 100 W lamps in parallel on 250 V → 300 ÷ 250 = **1.2 A**.
- **Current from P and R: I = √(P/R).** ⚡ 1500 W, 375 Ω → **2 A**. 1000 W, 250 V → I = 4 A, R = **62.5 Ω**.
- ⚡ 50 Ω heater drawing 4 A → P = I²R = **800 W**. 12 V across 6 Ω for 10 min → P = 24 W, heat = **14 400 J**.
- **Same appliance on half the voltage** → quarter of the power (P ∝ V²).
- **Heat rate against current:** H ∝ I² (a parabola through the origin).

## ⚡ Ratios between resistors
- **Parallel (same V): P ∝ 1/R.** ⚡ 6 Ω and 3 Ω in parallel → **1 : 2**.
- **Series (same I): P ∝ R.** ⚡ 6 Ω and 3 Ω in series → **2 : 1**. The lower-watt bulb is brighter in series.

## ⚡ Cost
- **Cost = kW × hours × rate.** Change W to kW (÷ 1000) and days to hours (× 24).
- ⚡ 200 W fridge for 20 days at 5 k/kWh: 0.2 × 480 = 96 kWh → **480 k = N4.80**.
- ⚡ 40 W lamp for 72 h at N2.50 → 2.88 kWh → **N7.20**. ⚡ 100 W for 5 h at N5 → **N2.50**.
- **Many appliances:** add the powers first. ⚡ Five 60 W + four 100 W = 700 W for 20 h at N10 → 14 kWh → **N140**. Five 50 W + four 100 W for 10 h at 2 k → **13 k**.
- **1 kWh = 3.6 × 10⁶ J.** The house meter counts **kWh**.

## ⚡ Heating water
- **IVt = mcΔθ** (c = 4200 J kg⁻¹ K⁻¹). Solve for whichever is missing.
- **Time:** t = mcΔθ ÷ P. ⚡ 4 kg from 30 °C to 65 °C on 5 A, 240 V: 4 × 4200 × 35 ÷ 1200 = **490 s**. ⚡ 750 W heater, 1 kg, 20 → 50 °C → **168 s**.
- **Power:** P = mcΔθ ÷ t. ⚡ 10 kg warmed 15 K in 10 min → 630 000 ÷ 600 = **1050 W**.
- **Temperature rise:** Δθ = IVt ÷ mc. ⚡ 3.5 A, 200 V, 2 min, 2 kg → 84 000 ÷ 8400 = **10 °C**.
- **Same water, coils changed (fixed V):** time ∝ R. Two equal coils in series → twice the time; in parallel → half the time.
- ⚡ Kettle gives 6.0 × 10⁵ J in 5 min on 240 V → P = **2000 W**, I = 8.3 A, R = V²/P = **28.8 Ω**.

## ⚡ Transmission loss
- **Loss = I²R, with I = P ÷ V of the line.** ⚡ 12 kW at 2 kV through 20 Ω: I = 6 A → loss = **720 W**. ⚡ 40 kW at 800 V through 2 Ω: I = 50 A → **5 kW**. ⚡ 3.0 kW at 1.5 kV through 20 Ω → I = 2 A → **80 W**.
- Higher voltage → smaller current → much smaller I²R loss. That is why power is sent at **high tension** and stepped down near homes.
- **Generator with internal resistance:** terminal V = E − Ir. ⚡ 240 V, 1 Ω, 20 A → **220 V**; power delivered 4400 W, 400 W lost inside.

## ⚡ Fuses
- **Fuse rating: just above I = P ÷ V.** ⚡ 1.06 kW kettle on 220 V → 4.8 A → **5 A fuse**. 3 kW on 240 V → 12.5 A → **13 A fuse**.
- The fuse (and the switch) go in the **live** wire. Fuse wire has a **low melting point** (tin–lead alloy).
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
## ⚡ Peak, r.m.s. and period
- **I_rms = I₀/√2 ≈ 0.707 I₀; I₀ = √2 × I_rms ≈ 1.414 I_rms** (the same for voltage). The r.m.s. value is the **d.c. equivalent** (same heating).
- ⚡ 240 V r.m.s. → peak ≈ **339 V**. ⚡ I = 2 sin ωt → **1.41 A**. ⚡ I = 10 sin ωt → **7.07 A**.
- **Power in a resistor uses r.m.s.:** P = I_rms²R = I₀²R/2. ⚡ Peak 5 A in 10 Ω → 25 × 10 ÷ 2 = **125 W**.
- ⚡ 120 W lamp on 240 V r.m.s. → R = V²/P = **480 Ω**.
- **T = 1/f.** ⚡ 50 Hz → **0.02 s**; half a cycle (e.g. P to R on a full wave PQRST) = **0.01 s**.
- A.c. meters: **moving-iron** or **hot-wire** (a moving-coil meter needs a rectifier).

## ⚡ Reactance
- **Inductor: X_L = 2πfL** (grows with f). **Capacitor: X_C = 1/(2πfC)** (falls with f). Unit: **ohm**.
- **f given as "something/π"** makes the π cancel: 2πf = 2 × something.
- ⚡ L = 2 H at 50/π Hz → X_L = 100 × 2 = **200 Ω**. ⚡ L = 0.9 H at 500/π Hz → 1000 × 0.9 = **900 Ω**.
- ⚡ C = 25 µF at 200/π Hz → X_C = 1 ÷ (400 × 25 × 10⁻⁶) = **100 Ω**.
- ⚡ 30.0 mH at 1.3 × 10³ Hz → 2π × 1300 × 0.03 ≈ **245 Ω**.
- ⚡ X_L = 1 Ω at 100 Hz → L = 1 ÷ 628 ≈ **1.6 × 10⁻³ H**.
- ⚡ A 2.5 µF capacitor has X_C = 250 Ω at f = 1 ÷ (2π × 2.5 × 10⁻⁶ × 250) ≈ **255 Hz**.

## ⚡ Phase
- **Resistor:** V and I in phase. **Inductor:** current **lags** voltage by 90°. **Capacitor:** current **leads** voltage by 90° (voltage lags current by 90°).
- A pure capacitor or inductor uses **no power** on average: V and I are 90° out of phase.

## ⚡ Impedance: Pythagoras
- **Z = √(R² + (X_L − X_C)²); V = √(V_R² + (V_L − V_C)²); I = V/Z.**
- ⚡ R = 12 Ω, X_L = 16 Ω on 100 V → Z = **20 Ω** → I = **5 A** (a 3-4-5 triangle).
- ⚡ V_R = 80 V, V_C = 110 V, V_L = 40 V → √(80² + 70²) ≈ **106 V**.
- ⚡ Coil of 0.12 H and 4 Ω on 240 V, 50 Hz → X_L ≈ 37.7 Ω, Z ≈ 37.9 Ω → I ≈ **6.3 A**.
- The opposition of a C–R (or any) series circuit to a.c. is its **impedance**.

## ⚡ Power
- **Average power = V_rms × I_rms × cos φ; power factor cos φ = R/Z.** ⚡ 240 V, 5 A, power factor 0.8 → **960 W**.
- Only the **resistor** uses power: P = I²R.

## ⚡ Resonance
- **At resonance X_L = X_C → Z = R (smallest), current greatest, phase angle 0, power factor 1.**
- **f₀ = 1/(2π√(LC)).** Halving both L and C quarters LC → f₀ **doubles**. ⚡ 1000 kHz → **2000 kHz**.
- At resonance **V_L and V_C cancel**, so the supply voltage = V_R. ⚡ V_R = 30 V, V_L = 40 V → supply **30 V** (and V_C = 40 V).
- Tuning a radio = changing C until f₀ equals the station's frequency.
"""

S['Elementary modern physics'] = """
## ⚡ Nuclide arithmetic
- **A (top) = protons + neutrons; Z (bottom) = protons.** Neutrons = A − Z; electrons in a neutral atom = Z.
- **Balance any nuclear equation:** tops add up on both sides, bottoms add up on both sides. ⚡ ²⁷₁₃Al + ¹₀n → ²⁴₁₁Na + X: top 28 − 24 = 4, bottom 13 − 11 = 2 → X = ⁴₂He, an **α-particle**.
- α: A − 4, Z − 2. β⁻: A same, Z + 1. γ: no change. ⚡ β emission from proton number X gives **Y = X + 1**.
- **Count α and β from A and Z:** α = ΔA ÷ 4; β = 2α − ΔZ. ⚡ U-238 (92) → Pb-206 (82): α = 8, β = 16 − 10 = **6**.
- **Final product from given α and β:** A = A₀ − 4α; Z = Z₀ − 2α + β. ⚡ ²³⁸₉₂U, 8α and 6β → A = 206, Z = 82 → **²⁰⁶₈₂Pb** (nucleon number 206).
- **Name the particle in a chain:** A same and Z same → γ; A − 4, Z − 2 → α; A same, Z + 1 → β. ⚡ ²³⁵₉₂ → ²³⁵₉₂ → ²³¹₉₀ → ²³¹₉₁ is **γ, α, β**.

## ⚡ Half-life
- **Fraction left = (½)ⁿ, n = time ÷ half-life.** Fraction decayed = 1 − (½)ⁿ. ⚡ 3 half-lives → ⅛ left, **⅞ decayed**.
- **Count the halvings:** 64 g → 32 → 16 → 8 → 4 → 2 is 5 halvings in 24 days → T½ = 24 ÷ 5 = **4.8 days**.
- ⚡ 1 kg, T½ = 6 h, after 24 h (4 halvings) → 1/16 kg left → **15/16 kg = 0.94 kg decayed**.
- ⚡ 4 g, T½ = 10 days: to lose 3.5 g, 0.5 g must remain = ⅛ → 3 half-lives = **30 days**.
- **Decay constant: λ = 0.693 ÷ T½** (and T½ = 0.693 ÷ λ). ⚡ T½ = 2 s → λ = **0.35 s⁻¹**; λ = 0.231 s⁻¹ → T½ = **3 s**; λ = 0.077 s⁻¹ → **9 s**.
- **Two samples, equal start:** after time t, ratio left = (½)^(t/T₁) ÷ (½)^(t/T₂). ⚡ T = 100 y and 50 y, after 200 y → ¼ : 1/16 = **4 : 1**.
- Count rates halve the same way (subtract background count first).

## ⚡ Photoelectric effect
- **KEmax = hf − W₀ = photon energy − work function.** ⚡ 6.88 eV photon, KE 1.50 eV → W₀ = **5.38 eV**. ⚡ W₀ = 4.65 eV, photon 6.86 eV → KE = **2.21 eV**.
- **Threshold frequency f₀ = W₀ ÷ h** (work function in joules: eV × 1.6 × 10⁻¹⁹). Below f₀, no electrons however bright the light.
- **Stopping potential: eV₀ = KEmax**, so V₀ in volts = KE in eV. ⚡ KE 2 eV → V₀ = **2 V**.
- Graph of V₀ (or KE) against f: a straight line; **slope = h/e** (or h); it cuts the f-axis at **f₀**.
- **Number of electrons per second depends on intensity; their energy depends on frequency.** f₀ depends on the metal only.
- **Photon energy in eV ≈ 1240 ÷ λ in nm.** ⚡ 620 nm → **2 eV**.

## ⚡ Energy levels
- **hf = E_high − E_low**, λ = hc ÷ ΔE. Hydrogen: **Eₙ = −13.6 ÷ n² eV** (−13.6, −3.4, −1.51, −0.85 …).
- The biggest jump (largest energy, shortest λ) ends on the lowest level. ⚡ n = 2 → n = 1 gives **10.2 eV**.
- Ionisation energy of hydrogen from the ground state = **13.6 eV**. The minimum energy to remove an electron = the ionisation energy (for a metal surface: the work function).

## ⚡ Mass and energy
- **E = mc²**, with m in kg. ⚡ 0.5 kg → 0.5 × 9 × 10¹⁶ = **4.5 × 10¹⁶ J**.
- **Percentage mass loss:** m = % × mass. ⚡ 0.1% of 0.1 g = 1 × 10⁻⁷ kg → E = **9 × 10⁹ J**. ⚡ 0.02% of 1.0 × 10⁻² kg = 2 × 10⁻⁶ kg → **1.8 × 10¹¹ J**.
- **Binding energy:** mass defect = (Z × m_p + N × m_n) − mass of nucleus; **1 u ≡ 931 MeV**. ⚡ Defect 0.0304 u → **28.3 MeV** (helium-4).
- Fusion of four protons into X: energy = (4m_p − m_X)c².

## ⚡ Matter waves and uncertainty
- **λ = h ÷ mv = h ÷ √(2mE).** For an electron accelerated through V volts: **λ ≈ 1.23 ÷ √V nm**. ⚡ 100 eV → λ ≈ 0.123 nm = **1.2 × 10⁻¹⁰ m**.
- **Δx Δp ≥ h ÷ 4π** → Δp = h ÷ (4πΔx). Complementary pairs: **position & momentum**, **energy & time**.

## ⚡ X-rays
- Shortest wavelength: **λ_min = hc ÷ eV** (V = tube voltage). Higher voltage → harder (more penetrating) X-rays; hotter filament → more X-rays (intensity).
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
