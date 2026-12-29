"""Competition-style shortcuts for each Physics part, shown in the topic's
"Shortcuts" tab: for each thing a question can ask you to find, the fastest
way to the answer, with a flash example (g = 10 m/s² unless told)."""

S = {}

S['Units'] = r"""
## ⚡ Fundamental (base) SI units
- **Seven base units:** metre (length), kilogram (mass), second (time), ampere (current), kelvin (temperature), mole (amount), candela (luminous intensity).
- **Everything else is derived:** newton, joule, watt, pascal, coulomb, volt, ohm, hertz. ⚡ "Which is not fundamental?" → newton, joule, coulomb, etc. Area, thrust and pressure are derived; **mass is not**.
- **SI** = Système International, the internationally agreed system built on **metre, kilogram, second** (MKS).

## ⚡ What derived units stand for
- **Newton = kg m s⁻²; joule = N m = kg m² s⁻²; watt = J s⁻¹; pascal = N m⁻² = kg m⁻¹ s⁻²** (pressure and also **stress**).
- **Coulomb = ampere second** (quantity of electricity). **Hertz = s⁻¹** (frequency). Torque: **N m**. Power: **W**.
- **Flow rate in kg/s:** volume ÷ time × density. ⚡ 540.0 m³ drained in 5.0 h → 540 × 1000 kg ÷ 18 000 s = **30 kg/s**.
"""

S['Measuring instruments'] = r"""
## ⚡ Pick the right length instrument
- **Metre rule:** to 1 mm (0.1 cm) — lengths of tables, rods. **Vernier calipers:** to **0.01 cm (0.1 mm)** — internal and external diameters of tubes, beakers, the length of a glass block. **Micrometer screw gauge:** to **0.01 mm (0.001 cm)** — **thin wires, ball bearings, thickness of paper**.
- ⚡ Internal diameter of a test tube → **vernier calipers** (their inside jaws). ⚡ Diameter of a thin constantan wire → **micrometer screw gauge**.
- ⚡ A paper's thickness or a small ball bearing → micrometer; a measuring cylinder's diameter → vernier calipers; a long bench → metre rule or tape.
- **Reading a vernier:** main-scale reading just before the vernier zero + (the vernier division that lines up × 0.01 cm). Answers have **2 decimal places in cm** (e.g. 2.36 cm).
- **Reading a micrometer:** sleeve reading (mm and half-mm) + thimble division × 0.01 mm. Answers have **2 decimal places in mm** (e.g. 5.73 mm).
- **Parallax:** read with the eye **directly (vertically) above** the mark.

## ⚡ Mass, weight, volume
- **Beam balance / chemical balance** measure **mass**; they work on the **principle of moments**. **Spring balance** measures **weight** (Hooke's law).
- **Irregular solid's volume:** **displacement** in a measuring cylinder or a eureka (overflow) can.
- **Time:** stop-clock or stopwatch.
"""

S['Physical quantities'] = r"""
## ⚡ Fundamental vs derived
- **Fundamental quantities:** **length, mass, time**, electric current, temperature, amount of substance, luminous intensity. They are not defined from others.
- **Derived quantities** come from combining them: **area, volume, velocity, acceleration, force (thrust), pressure, density, work, energy, power, momentum, charge**.
- ⚡ "Area, thrust, pressure, mass — which are derived?" → **area, thrust and pressure** (mass is fundamental).
- ⚡ A set that is all fundamental: **length, mass, time** (or mass, current, temperature).

## ⚡ Same units
- **Work, energy, heat and moment of a force/torque** all have the unit of the joule (N m).
- **PV (pressure × volume) = N m⁻² × m³ = N m = J → the same unit as work/energy.**
"""

S['Dimensions and limitations'] = r"""
## ⚡ Build any dimension from the formula
- **Base dimensions: M (mass), L (length), T (time).** Velocity LT⁻¹; acceleration LT⁻²; force MLT⁻².
- **Momentum = impulse = MLT⁻¹** (impulse has the same dimensions as momentum).
- **Work = energy = moment of a force = torque = ML²T⁻²** → for the joule, a = 1, b = 2, c = −2. (Acceleration is not one of them.)
- **Power = ML²T⁻³. Pressure = force ÷ area = ML⁻¹T⁻².** Density ML⁻³.
- **G** (from F = Gm₁m₂/r²): \(G = Fr^{2}/m^{2}\) → **M⁻¹L³T⁻²** (\(x = -1, y = 3, z = -2\)).
- **e.m.f. (volt) = work ÷ charge = ML²T⁻³A⁻¹.**
- **Dimensionless (no dimensions):** relative density, **efficiency**, strain, refractive index, **dielectric constant** (relative permittivity), angles in radians. Momentum is **not** dimensionless.
- **Length only:** a steel bar's length, width, area (L²) and volume (L³) need length alone; its mass or density do not.
- **Spot the odd one out:** compare each quantity's dimensions, e.g. work, energy and torque match; power differs.

## ⚡ Limitations of measurement
- Every measurement has some **error**: from the **instrument's precision** (least count), **zero error**, **parallax**, the experimenter, and conditions like temperature.
- **Parallax:** an apparent shift of an object against its background when the observer moves. If the object and its image move **together** (same direction), there is **no parallax** → they are in the same place (used to find image positions). Avoid parallax by reading with the eye **vertically above the mark**.
- An **error that is NOT a limitation** of measurement is usually one with nothing to do with the reading (e.g. the colour of the object).
"""

S['Scalars and vectors'] = r"""
## ⚡ Scalar or vector?
- **A vector needs a size (magnitude) and a direction.** Vectors: displacement, velocity, acceleration, force, weight, **momentum**, **torque**, impulse, electric and magnetic field strength.
- **Scalars (size only):** distance, speed, mass, time, temperature, **energy (KE, PE)**, work, power, **electric potential**, density, volume, charge, pressure.
- Two equal vectors acting in the same direction have **0°** between them (they just add).

## ⚡ Adding vectors
- **Same direction: add. Opposite: subtract. At right angles: Pythagoras; direction tan θ = opposite ÷ adjacent.**
- ⚡ JAMB 1994: Boat 40 m/s east across a river flowing 30 m/s south → **50 m/s**, at tan⁻¹(30/40) ≈ **37° south of east**.
- ⚡ Forces 7 N and 3 N at right angles → resultant ≈ 7.6 N at tan⁻¹(3/7) ≈ **23°** to the 7 N force.
- ⚡ Plane heading north at 100 km/h, wind from east to west at 60 km/h → √(100² + 60²) ≈ **117 km/h**, about **31° west of north**.
- **Any angle:** R² = A² + B² + 2AB cos θ (θ = angle between them).
- **By components:** add the x parts and the y parts. ⚡ Q = (−3.0, 5.5) and R = (9.2, 4.4) → Q + R = **(6.2, 9.9)**.
- **Resolving:** F_x = F cos θ, F_y = F sin θ.

## ⚡ Relative velocity
- Same direction → subtract. ⚡ 130 km/h and 100 km/h → the faster is moving at **30 km/h** relative to the slower. Opposite directions → add.
- **Crossing straight over a river:** point the boat **upstream** at an angle with sin θ = river speed ÷ boat speed.
- **Round a full circle:** distance is the whole path, but displacement is **zero** back at the start.
"""

S['Position, distance and displacement'] = r"""
## ⚡ Position
- **Position** is where something is, measured from a chosen **origin** (reference point), e.g. as coordinates (x, y) or a distance and a bearing.

## ⚡ Distance vs displacement
- **Distance** = the length of the whole path travelled → a **scalar** (size only).
- **Displacement** = the straight-line distance **in a stated direction** from the start to the finish → a **vector**.
- ⚡ Walk 3 km east then 4 km north → distance **7 km**, displacement **5 km** at tan⁻¹(4/3) ≈ **53° north of east** (N 37° E).
- ⚡ Round a circular track once → distance = 2πr, displacement = **0**. Half-way round → displacement = **2r** (the diameter).
- ⚡ 10 m forward then 4 m back → distance 14 m, displacement **6 m forward**.
- Displacement can never be **more** than the distance.
"""

S["Newton's laws of motion"] = r"""
## ⚡ F = ma with the net force
- **Net force = the forces in the direction of motion − those against it** (friction, opposite pulls). ⚡ 100 N and 60 N in opposite directions on 10 kg → a = 40 ÷ 10 = **4 m/s²**.
- **Forces at right angles:** add them with Pythagoras first. ⚡ 12 N and 5 N on 5 kg → 13 N → **2.6 m/s²**.
- **Blocks pushed or pulled together:** a = F ÷ (total mass). ⚡ P 27.3 kg and Q 6.2 kg pushed by F → \(a = F \div 33.5\).
- **Ratios:** \(F \propto ma\). ⚡ Masses 3 : 1, accelerations 2 : 9 → forces 6 : 9 = **2 : 3**. ⚡ Mass doubled, force halved → **a/4**.
- **F = ma then v = u + at.** ⚡ 16 N on 4 kg from rest → a = 4 → after 5 s, **20 m/s**.
- **Retarding force = m × deceleration = m(u − v)/t.** ⚡ 25 kg, 20 m/s² → **500 N**. ⚡ 8 kg from 30 m/s to rest in 2.5 s → **96 N**.

## ⚡ Smooth slope
- **\(a = g \sin \theta\)** down a smooth incline (the mass doesn't matter). ⚡ 30° → **5 m/s²**; 60° → 10 × 0.866 ≈ **8.66 m/s²**.
- With friction: a = (mg sin θ − friction) ÷ m.

## ⚡ Lifts, ropes and scales: \(R = m(g \pm a)\)
- **Accelerating up (or slowing while going down): \(R = m(g + a)\)** → you feel heavier.
- **Accelerating down (or slowing while going up): \(R = m(g - a)\)** → you feel lighter. Scale reads less than your weight → the lift **accelerates downwards**.
- **Free fall (a = g): R = 0** → weightless (a man in a falling lift feels no weight).
- ⚡ 1000 kg lift going down at 1.0 m/s² → T = 1000 × (10 − 1) = **9000 N**.
- ⚡ Force to lift 60 kg at 10 m/s² upwards → 60 × (10 + 10) = **1200 N**.
- ⚡ 2 kg speeding up from 10 to 40 m/s in 4 s while rising → a = 7.5 → force = 2 × 17.5 = **35 N**.
- **Apparent loss of weight = ma.** ⚡ 70 kg, going down at 1.5 m/s² → **105 N**.

## ⚡ Momentum and impulse
- **\(p = mv (kg m/s = N s)\).** ⚡ 5.0 kg at 10 m/s → **50 kg m/s**.
- **Impulse = Ft = change in momentum = m(v − u).** ⚡ 5 N for 5 s from rest → **25 kg m/s**.
- **Force = change in momentum ÷ time.** ⚡ 16 → 21 kg m/s in 0.5 s → **10 N**. ⚡ 12 → 16 kg m/s in 0.2 s → **20 N**.
- **Rebound: the velocity changes sign, so add the speeds.** ⚡ 0.8 kg hits a wall at 5 m/s and comes back at 5 m/s → impulse = 0.8 × (5 + 5) = **8 N s**.
- ⚡ Starts at 4 m/s, a = 5 m/s² for 2 s → v = 14 m/s, Δv = 10; impulse 60 → m = **6 kg**.
- **Rocket thrust = (mass of gas per second) × (gas speed).** ⚡ 10 kg/s at 5 × 10³ m/s → **5 × 10⁴ N**.
- **Same force for the same time → the same change of momentum**; the lighter body gets the bigger speed.
- Bending your knees on landing, crumple zones, padded gloves: a **longer time** → a smaller force for the same Δp.

## ⚡ Collisions: total momentum before = total momentum after
- **Stick together:** \(v = (m_{1}u_{1} + m_{2}u_{2}) \div (m_{1} + m_{2})\).
- ⚡ JAMB 2021: 0.05 kg bullet at 200 m/s into a 0.95 kg block → v = 10 ÷ 1.0 = **10 m/s**.
- ⚡ JAMB 1997: 0.1 kg arrow at 15 m/s into a 0.4 kg block → 1.5 ÷ 0.5 = **3 m/s**.
- ⚡ 12 kg at 4.2 m/s hits 18 kg at rest, they join → 50.4 ÷ 30 = **1.68 m/s**.
- ⚡ WAEC 2019: 800 kg at 80 km/h and 1200 kg at 40 km/h, same direction, stick → (64 000 + 48 000) ÷ 2000 = **56 km/h**.
- **Explosions and recoil** (start at rest, total momentum 0): m₁v₁ = m₂v₂ in opposite directions. ⚡ 40 kg boy jumps off at 1.5 m/s → the board gets 60 kg m/s backwards.
- **Elastic:** momentum and KE both conserved. **Inelastic:** momentum conserved, **KE decreases** (to heat, sound). Bodies that stick together = perfectly inelastic.

## ⚡ The three laws in one line each
- **1st:** no net force → rest or steady straight-line motion (inertia; **mass measures inertia**). Constant momentum → **net force = 0**.
- **2nd:** net force = rate of change of momentum (F = ma). Impulse comes from this law.
- **3rd:** every action has an equal and opposite reaction **on the other body**. Rockets, jet engines, gun recoil and walking all use the 3rd law.
- **Towing:** the force the car exerts on the bus equals the force the bus exerts on the car (3rd law), even while they speed up.
"""

S['Types and causes of motion'] = r"""
## ⚡ The four types of motion
- **Translational (linear):** the whole body moves from place to place (a car along a road, a falling stone).
- **Rotational:** turning about an axis (a wheel, a fan, the earth spinning).
- **Oscillatory (vibratory):** moving **to and fro about a fixed point** (a pendulum, a diving board after the diver jumps, the **skin of a talking drum**, a mass on a spring, a swing).
- **Random:** irregular, no fixed path (gas molecules, Brownian motion of smoke particles).
- **A drum rolling down a slope** (and the **wheels of a moving car**) does **translational and rotational** motion together.
- **A couple** (two equal, opposite, parallel, non-collinear forces) produces **rotation** only.

## ⚡ Forces cause motion
- **Contact forces:** tension, friction, normal reaction, push and pull, air resistance, upthrust.
- **Field (non-contact) forces:** gravitational, magnetic and electric (electrostatic) forces.
- **Not a force:** quantities like mass, energy, power, momentum or inertia.
"""

S['Linear motion'] = r"""
## ⚡ Units first
- **km/h → m/s: ÷ 3.6 (× 5/18).** 90 km/h = **25 m/s**, 72 km/h = 20 m/s, 36 km/h = 10 m/s.
- Distance at a steady speed: **s = speed × time** (keep the units matching). ⚡ 120 km/h for 4 min → 120 × 4/60 = **8 km**.

## ⚡ Pick the equation by the missing quantity
- No s: **\(v = u + at\)** · No v: **\(s = ut + \tfrac{1}{2}at^{2}\)** · No t: **\(v^{2} = u^{2} + 2as\)** · No a: **\(s = \tfrac{1}{2}(u + v)t\)**.
- **Average speed = (u + v)/2 only when the acceleration is uniform.**
- ⚡ 15 m/s, accelerating at 4 m/s² for 10 s → s = 150 + 200 = **350 m**.
- ⚡ a = 4 m/s² covers 250 m in 10 s: 250 = 10u + 200 → **u = 5 m/s**.

## ⚡ From rest: ready answers
- **\(s = \tfrac{1}{2}at^{2}\), \(v = at\), \(v^{2} = 2as\).** ⚡ 2 m/s² for 4 s → **16 m**. ⚡ 2 m/s² over 9 m → v = √36 = **6 m/s**. ⚡ 3 m/s² over 24 m → **12 m/s**.
- **a = 2s/t².** ⚡ 40 m in 10 s from rest → a = 80 ÷ 100 = **0.8 m/s²**.
- Distances in successive equal seconds go **1 : 3 : 5 : 7** (odd numbers); total distance ∝ t².
- **Distance in the nth second: \(s_{n} = u + \tfrac{1}{2}a(2n - 1)\).** ⚡ From rest, a = 10 m/s², the 10th second → 5 × 19 = **95 m**.
- Same distance, different accelerations from rest: **\(t \propto 1/\sqrt{a}\)**. ⚡ X has twice Y's acceleration → t_X : t_Y = **1 : √2**.

## ⚡ Stopping
- **Time to stop = u ÷ deceleration.** ⚡ 20 m/s at 2 m/s² → **10 s**.
- **Stopping distance = u² ÷ 2a = (u/2) × t.** ⚡ 90 km/h (25 m/s) stopped in 10 s → 12.5 × 10 = **125 m**.
- Stopping distance ∝ u²: double the speed → **4 ×** the distance.

## ⚡ Graphs
- **s–t: slope = velocity** (a straight line = uniform velocity; flat = at rest). **v–t: slope = acceleration; area = distance.**
- **Slope from two points:** \(a = (v_{2} - v_{1}) \div (t_{2} - t_{1})\). ⚡ (10 s, 15 m/s) and (20 s, 35 m/s) → **2 m/s²**. ⚡ (5, 15) and (20, 60) → **3 m/s²**.
- **Area:** triangle = ½ × base × height; trapezium = ½ × (sum of the parallel sides) × width. Add the pieces for the total distance.
- **Average velocity from a v–t graph** = total area ÷ total time.
- **s against t² graph** (from rest): a straight line with **slope = ½a**.
- Two bodies on a distance–time graph meet where their lines cross.
- **Velocity as a formula:** acceleration = rate of change. ⚡ \(v = 10 + 2t^{2}\) → \(a = 4t\) → at t = 5 s, **20 m/s²**.

## ⚡ Free fall (g = 10 m/s²)
- **Dropped:** v = gt, h = 5t², v = √(2gh), t = √(2h/g).
- ⚡ 3 s → **45 m**. ⚡ 45 m → **3 s**. ⚡ 10 m → v = √200 = **14.1 m/s**. ⚡ 25 m → v = **22.4 m/s**, t = **2.24 s**. ⚡ 50 m → t = √10 = **3.16 s**.
- **Thrown up at u:** time to the top = u/g; maximum height = u²/2g; back to the start after 2u/g. **At the top v = 0, but a = g.**
- ⚡ 15 m/s up → top after **1.5 s**. ⚡ Top after 4 s → u = **40 m/s**. ⚡ Reaches 500 m → u = √(2 × 10 × 500) = **100 m/s**.
- **Thrown up from a height h above the ground:** use −h = ut − 5t² and take the positive root. ⚡ 10 m/s up from 2 m: \(5t^{2} - 10t - 2 = 0\) → t ≈ **2.2 s**.
- **Ball dropped from the top while another is thrown up from the bottom at u:** they meet after **\(t = h \div u\)**.
- With no air resistance, a stone and a feather (or steel and wood) land **together**: g is the same for all.
"""

S['Projectiles'] = r"""
## ⚡ Two separate motions
- **Horizontal: steady speed u cos θ (no acceleration). Vertical: free fall with g downwards all the time.**
- At the top the vertical velocity is **zero**, but the body still moves horizontally at **u cos θ** (its speed is **not** zero) and its acceleration is still **g**.

## ⚡ Fired at θ to the horizontal (g = 10 unless told)
- **Time to the top = u sin θ/g; time of flight T = 2u sin θ/g; maximum height H = u² sin² θ/2g; range R = u² sin 2θ/g.**
- ⚡ 300 m/s at 30° → T = 2 × 300 × 0.5 ÷ 10 = **30 s**. ⚡ 80 m/s at 30° → H = 6400 × 0.25 ÷ 20 = **80 m**.
- ⚡ 15 m/s at 45° → H = 225 × 0.5 ÷ 20 ≈ **5.6 m**, R = **22.5 m**.
- ⚡ 75 m/s at 22° → R = 5625 × sin 44° ÷ 10 ≈ **391 m**.
- **"θ to the vertical" → use 90° − θ to the horizontal.** ⚡ 100 m/s at 60° to the vertical (30° to the horizontal) → T = **10 s**, time to the top **5 s**.
- **Greatest range at 45°: R_max = u²/g.** ⚡ R_max = 36 m, g = 9.8 → u = √(36 × 9.8) ≈ **18.8 m/s**.
- **Complementary angles give the same range** (30° and 60°, 15° and 75°); the steeper one goes higher and stays up longer.
- **\(R/H = 4 \cot \theta\).** ⚡ \(R/H = 4\) → \(\cot \theta = 1\) → **θ = 45°**.

## ⚡ Fired horizontally from a height h
- **Time: t = √(2h/g)** (as if simply dropped); **range = u × t**.
- ⚡ 15 m/s off a 20 m tower → t = **2 s**, lands **30 m** out. ⚡ 20 m/s, lands after 4 s → hill **80 m** high, range **80 m**.
- ⚡ WAEC 2010: Cliff 45 m, lands 30 m out → t = 3 s → u = **10 m/s**. ⚡ 7 m/s for 0.3 s → **2.1 m**.
- **Fired at an angle from a height:** solve −h = (u sin θ)t − ½gt². ⚡ 40 m/s at 30° from 80 m → \(-80 = 20t - 5t^{2}\) → **t ≈ 6.5 s**.
"""

S['Motion in a circle'] = r"""
## ⚡ Angular quantities
- **\(v = \omega r\); \(\omega = 2\pi f = 2\pi /T\).** ⚡ r = 4 m, v = 10 m/s → **ω = 2.5 rad/s**. ⚡ 50 cycles/s → ω = 100π ≈ **314 rad/s**.
- **Frequency from speed: \(f = v/(2\pi r)\).** ⚡ r = 0.02 m, v = 0.88 m/s → 0.88 ÷ 0.1257 ≈ **7 Hz**.
- ⚡ Wheel 1.2 m across at 1 rev/s → v = π × 1.2 ≈ **3.8 m/s**. ⚡ Seconds hand 0.1 m long → v = 2π × 0.1 ÷ 60 ≈ **0.0105 m/s**.

## ⚡ Centripetal force: \(F = mv^{2}/r = m\omega^{2}r\)
- ⚡ 2 kg at 10 m/s, r = 4 m → **50 N**. ⚡ JAMB 2007: 1500 kg car at 40 m/s round r = 50 m → **48 000 N**. ⚡ 100 N body (10 kg) at 5 m/s, r = 5 m → **50 N**. ⚡ 5 kg at 7 m/s, r = 3.5 m → **70 N**.
- **Acceleration a = v²/r = ω²r.** ⚡ r = 2.5 m, ω = 5 rad/s → **62.5 m/s²**. ⚡ 3.6 × 10⁻⁶ kg with a = 4.3 × 10⁷ m/s² → F ≈ **155 N**.
- **Speed doubled → force (string tension) × 4.** Force doubled at the same radius → speed × √2.
- The acceleration and the force point **towards the centre**; the velocity is along the **tangent**.
- **Constant speed but accelerating = circular motion** (the direction keeps changing). The **momentum changes** (its direction does) even though its size is steady; the KE stays the same.
- **String cut → the stone flies off along the tangent** at that point (no more centripetal force).

## ⚡ Centrifugal effects
- Uses: cream separators, spin driers, centrifuges, banked roads and tracks (friction or banking supplies the centripetal force), the "wall of death".
"""

S['Simple harmonic motion (S.H.M)'] = r"""
## ⚡ What S.H.M. is
- **Acceleration ∝ displacement and always directed towards the equilibrium (rest) position: \(a = -\omega^{2}x\).**
- A displaced pendulum or spring swings back because a **restoring force** (a component of its weight, or the spring's tension) pulls it towards the rest position.
- **Period = time for one complete oscillation; \(f = 1/T\); \(\omega = 2\pi f = 2\pi /T\).**
- ⚡ 10 oscillations in 8.0 s → T = 0.8 s → **f = 1.25 Hz**. ⚡ 20 in 38 s → **T = 1.9 s**.
- ⚡ 30 oscillations timed as 70 s, 72 s, 67 s → mean 69.67 s → **T ≈ 2.32 s**.

## ⚡ Where things peak
- **Speed and KE are greatest at the centre (the lowest point of a pendulum); zero at the ends.** **Acceleration and PE are greatest at the ends; zero at the centre.**
- Between the centre and an end the body has **both KE and PE**; the total stays the same.
- **v_max = ωA; a_max = ω²A; \(v at x = \omega \sqrt{A^{2} - x^{2}}\).** ⚡ T = 0.02 s, A = 0.25 m → \(\omega = 100\pi\) → v_max = **25π ≈ 78.5 m/s**.
- KE against displacement is an **upside-down parabola** (greatest at x = 0); PE is a U-shaped parabola.
- Displacement and acceleration are always in **opposite** directions (antiphase).

## ⚡ Pendulums and springs
- **Simple pendulum: \(T = 2\pi \sqrt{L/g}\)** (it does not depend on the mass or, for small swings, the amplitude). **Spring: \(T = 2\pi \sqrt{m/k}\).**
- **\(T \propto \sqrt{L}\):** length doubled → T × √2. ⚡ 2.0 s → **2.83 s**. Length × 4 → T doubles.
- ⚡ L = 120 cm, g = 10 → T = 2 × 22/7 × √0.12 ≈ 2.18 s → **f ≈ 0.46 Hz**.
- **Two pendulums in the same time:** T ∝ 1/(number of swings). ⚡ 400 and 500 swings, T_x = 1.5 s → T_y = 1.5 × 400/500 = **1.2 s**.
- **Shortened pendulum:** \((T_{1}/T_{2})^{2} = L/(L - d)\). ⚡ 17.0 s → 8.5 s when 1.5 m shorter → \(4 = L/(L - 1.5)\) → **L = 2 m**. ⚡ 5.77 s → 4.60 s when 3 m shorter → L ≈ 8.23 m, new length **≈ 5.23 m**.
- **Assumptions:** a light, inextensible string; a small (point-like) bob; small swings (under about 10°); no air resistance.

## ⚡ Resonance
- **Resonance:** a body forced to vibrate at its **own natural frequency** swings with a large amplitude.
- **Barton's pendulums:** the one with the **same length** as the driver P resonates.
- **Soldiers break step on a bridge** so their marching does not match the bridge's natural frequency (resonance could damage it). Other examples: tuning a radio, a wine glass shattered by a note, the resonance tube.
"""

S['Gravitational field'] = r"""
## ⚡ F = Gm₁m₂/r² (G = 6.67 × 10⁻¹¹ N m²/kg²)
- **Distance halved → 4F; tripled → F/9.** ⚡ 10 N, distance halved → **40 N**. ⚡ 10⁻⁴ N at 0.18 m → at 0.06 m (⅓) → **9 × 10⁻⁴ N**.
- ⚡ 10²⁴ kg and 10²⁷ kg, 10²⁰ m apart → 6.67 × 10⁻¹¹ × 10⁵¹ ÷ 10⁴⁰ = **6.67 N**.
- ⚡ Earth 6.0 × 10²⁴ kg and moon 7.0 × 10²² kg, 4.0 × 10⁸ m apart → **≈ 1.75 × 10²⁰ N**.
- **Ratios:** ⚡ a planet 10 × the mass at 2 × the distance → force × 10/4 = **2.5 ×**.
- **G is the same everywhere** (a universal constant); g is not. F against r is a curve falling as 1/r².

## ⚡ \(g = GM/R^{2}\)
- ⚡ G = 6.7 × 10⁻¹¹, M = 6 × 10²⁴ kg, R = 6.4 × 10⁶ m → **g ≈ 9.8 N/kg**.
- **Field strength = weight ÷ mass.** ⚡ 60.0 kg feels 100.2 N on the moon → **1.67 N/kg** (about g/6).
- **Mass never changes; weight = mg changes.** ⚡ 8 kg taken where g is one-third → mass **8 kg**, weight ≈ **26.7 N**. ⚡ 6.0 N on the moon (g/6) → **36 N** on earth. ⚡ 2.5 × 10³ N on earth → **≈ 417 N** on the moon.
- **Above the surface: \(g \propto 1/r^{2}\).** ⚡ Height = R (r = 2R) → g/4, so a 400 N missile weighs **100 N**. ⚡ Orbit radius 4R → **g/16**.
- **g is greatest at the poles** and least at the equator (the earth bulges at the equator and spins). It does **not** depend on the mass of the falling body.

## ⚡ Escape and orbits
- **Escape velocity v = √(2gR) = √(2GM/R).** ⚡ g = 10, R = 6.4 × 10⁶ m → √(1.28 × 10⁸) ≈ **1.1 × 10⁴ m/s (11.2 km/s)**. It does not depend on the body's mass.
- **Orbital speed v = √(gR) = √(GM/r)** for a low orbit (≈ 8 km/s); the escape speed is **√2 ×** the orbital speed.
- In orbit, gravity provides the **centripetal force**; astronauts feel **weightless** because they and the craft fall together.
- **Geostationary satellite:** period 24 h, above the equator, moving the same way as the earth spins (communications).
"""

S['Equilibrium of particles'] = r"""
## ⚡ Conditions
- **A particle is in equilibrium when the sum (resultant) of all the forces on it is zero.** Resolving: Σ horizontal = 0 and Σ vertical = 0.
- **The equilibrant** is equal and opposite to the resultant. ⚡ A 10 N force at P → a **10 N** force in the opposite direction stops it moving.

## ⚡ Resultant of two forces
- **\(R^{2} = A^{2} + B^{2} + 2AB \cos \theta\).** Greatest when θ = **0°** (\(R = A + B\)); least when θ = 180° (R = A − B).
- ⚡ 12 N and 5 N give 13 N → 12² + 5² = 13², so the angle between them is **90°**.
- ⚡ JAMB 2013: Resultant 50 N of two perpendicular forces, one at 30° to it → the forces are 50 cos 30° ≈ **43.3 N** and 50 sin 30° = **25 N**.

## ⚡ Three forces (strings holding a weight)
- **Lami's theorem:** each force ÷ the sine of the angle **opposite** it (between the other two) is the same: T₁/sin α = T₂/sin β = W/sin γ.
- **Triangle of forces:** three forces in equilibrium can be drawn nose to tail as a closed triangle.
- ⚡ A 162 N bag held by two students whose arms make 60° with each other (each 30° to the vertical) → \(2T \cos 30^\circ = 162\) → **T ≈ 93.5 N**.
- **Symmetrical strings at θ to the vertical:** \(2T \cos \theta = W\). **One horizontal string and one at θ to the vertical:** T cos θ = W, horizontal pull = T sin θ = W tan θ.
- **A rope at 30° to the vertical** pulling with force F → the horizontal (useful) part is **\(F \sin 30^\circ = F/2\)**.
"""

S['Principle of moments'] = r"""
## ⚡ Moments
- **Moment = force × perpendicular distance from the pivot (N m).** ⚡ 5 N acting 2 m from X at right angles → **10 N m**.
- **Principle of moments:** in equilibrium, **sum of clockwise moments = sum of anticlockwise moments** (and the upward forces = the downward forces). A **beam balance** works on it.
- **Two forces on opposite sides:** the resultant moment is the difference. ⚡ 50 N at 3 m and 80 N at 4 m → 320 − 150 = **170 N m** (turning the 80 N way).

## ⚡ The metre-rule questions
- **A uniform rule's weight acts at its centre (50 cm).** Take moments about the pivot.
- ⚡ WAEC 2016: 120 g at the 10 cm mark balances the rule on a pivot at 35 cm → 120 × 25 = M × 15 → rule's mass **M = 200 g**.
- ⚡ JAMB 1998: Rule of 0.5 N pivoted at 30 cm: its weight acts 20 cm away (10 N cm) → a 2 N force must be 5 cm on the other side, at the **25 cm mark**.
- ⚡ 22 g hanging 10 cm from A balances a uniform metre rule on a knife-edge 60 cm from B (40 cm from A) → 22 × 30 = M × 10 → **M = 66 g**.
- ⚡ 90 cm uniform lever, pivot at its centre (45 cm), 30 N load 15 cm from one end (30 cm from the pivot) → effort at the other end = 30 × 30 ÷ 45 = **20 N**.
- **A string or support holding a rule:** the upward force(s) = the total weight; take moments about one support to find the other.

## ⚡ Couples
- **A couple = two equal, opposite, parallel forces** not in line. Its **resultant force is zero**, but it turns: **moment of a couple (torque) = one force × the perpendicular distance between them**.
- **Torque** means the **turning effect** of a force or couple (opening a tap, steering wheel, a screwdriver).
- **Unit of moment: newton metre (N m).**
"""

S['Equilibrium of rigid bodies'] = r"""
## ⚡ Two conditions
- **1. The resultant force is zero:** upward forces = downward forces, left = right.
- **2. The resultant moment about any point is zero:** clockwise moments = anticlockwise moments.
- Three non-parallel forces in equilibrium must be **concurrent** (pass through one point); for parallel forces that is not needed.

## ⚡ Beams on two supports
- **Supports share the load:** R₁ + R₂ = total weight; take moments about one support to find the other.
- ⚡ Uniform 10 m beam weighing 200 N on supports at both ends, a 1000 N man 2 m from one end → moments about that end: R_far × 10 = 1000 × 2 + 200 × 5 → R_far = **300 N**, R_near = **900 N**.
- ⚡ Uniform metre rule of 90 g pivoted at 40 cm → its weight acts 10 cm from the pivot (900 g cm); a mass m balancing it at the 20 cm mark gives m = 900 ÷ 20 = **45 g**.

## ⚡ Components of forces
- **Down a slope: mg sin θ. Into the slope (normal): mg cos θ.**
- **A pull at θ to the direction of motion:** the useful part is F cos θ. ⚡ 60° → F/2.
- ⚡ String pulling a nail at 60° to the wall with force F → the part straight out from the wall is **\(F \cos 30^\circ = F \sin 60^\circ\)**, the part along the wall is F cos 60°.
- **Several forces at a point:** resolve each into x and y parts, add them, then R = √(X² + Y²).
- **Hanging masses on one string:** the upper tension carries both: \(T = (M_{1} + M_{2})g\); the lower one only M₂g.
"""

S['Centre of gravity and stability'] = r"""
## ⚡ Centre of gravity
- **The point where the whole weight seems to act.** For a uniform rod it is at the middle; a uniform circle its centre.
- **Two masses on a light rod:** take moments: x̄ = (m₁x₁ + m₂x₂) ÷ (m₁ + m₂). ⚡ 40 g at 0 cm and 60 g at 100 cm → x̄ = 6000 ÷ 100 = **60 cm** from the 40 g end.
- **A piece cut out:** treat the hole as a negative mass. For a disc with a disc of half its diameter cut out (area ¼), the centre of gravity moves **away from the hole** by r/6 from the centre.

## ⚡ The three kinds of equilibrium
- **Stable:** when tilted slightly, it **returns**; its centre of gravity **rises** when displaced, so its PE is at a **minimum** (a cone on its base, a ball at the **bottom of a hollow**).
- **Unstable:** when tilted, it falls further; its centre of gravity **falls**, so its PE is at a **maximum** (a cone on its tip, a ball on **top of a hump**).
- **Neutral:** it stays where it is put; its centre of gravity stays at the **same height** (a cone or cylinder **lying on its side**, a ball on a **flat surface**).
- **To make a body more stable:** a **low centre of gravity** and a **wide base**.
"""

S['Friction'] = r"""
## ⚡ μ = F/R (R = normal reaction = mg on a level surface)
- **Limiting (static) friction F = μR.** ⚡ 40 kg crate, μ = 0.25 → F = 0.25 × 400 = **100 N** to start it moving. ⚡ 80 kg just moved by 500 N → μ = 500 ÷ 800 = **0.625**.
- **A body that doesn't move:** friction equals the applied force (up to the limit). ⚡ 8 N on a 5 kg block that stays put → friction = **8 N**.
- **Moving with acceleration:** friction = applied force − ma. ⚡ 10 N drags 10 kg at 0.2 m/s² → friction = 10 − 2 = 8 N → **μ = 0.08**.
- **Sliding to a stop:** a = u²/2s, friction = ma, μ = a/g. ⚡ 45 kg at 5 m/s stops in 3 m → a ≈ 4.17 m/s² → friction ≈ **188 N**, μ ≈ **0.42**.
- **Force at an angle θ (steady speed):** friction = P cos θ; R = W ± P sin θ (+ when pushing down, − when pulling up). ⚡ 400 N box pushed at 30° by 100 N → friction ≈ **86.6 N**, R = 450 N → **μ ≈ 0.19**.
- **Hanging mass just moving a block on a table:** \(\mu = m_{2}/m_{1}\).
- **On a slope: \(\mu = \tan \theta\)** when the body is just about to slide; θ is then the **angle of friction** (angle of repose).

## ⚡ Laws of solid friction
- Friction **opposes motion**; it depends on the **nature of the surfaces** and the **normal reaction**; it is **independent of the area of contact** (and, for sliding, roughly of the speed).
- **Static (limiting) friction > dynamic (sliding) friction > rolling friction.**

## ⚡ Good and bad
- **Useful:** walking, car tyres and brakes, belts and conveyor belts (made rough so goods don't slip), striking a match, writing, nails holding.
- **A nuisance:** wear and heat in engine parts, lost efficiency in machines.
- **Reduce it:** lubricants (oil, grease), ball bearings and rollers, smooth polished surfaces, streamlining, air cushions (hovercraft). **Increase it:** treads, sand on roads, rough surfaces.

## ⚡ Viscosity and terminal velocity
- **Viscosity** = friction inside a fluid. It **falls as the temperature rises** (honey runs when warm) and rises with pressure; it depends on the fluid's nature, not on the container.
- **A ball falling through a liquid** feels its **weight** (down), **upthrust** and **viscous drag** (up). **Terminal velocity:** weight = upthrust + drag → **no acceleration, constant speed**.
"""

S['Simple machines'] = r"""
## ⚡ The three numbers
- **MA = load ÷ effort; VR = distance moved by the effort ÷ distance moved by the load; efficiency = MA/VR × 100 % = work out ÷ work in × 100 %.**
- **MA = efficiency × VR.** **Effort = load ÷ MA.**
- ⚡ 800 N raised with 250 N → MA = **3.2**.
- ⚡ 1000 J of work raises 500 N through 1.5 m → 750 ÷ 1000 = **75 %**.
- ⚡ Lever with an effort arm twice the load arm (VR 2) at 90 % → MA 1.8 → effort for 180 N = **100 N**.
- **Power input = useful power ÷ efficiency.** ⚡ 75 kg raised 3 m in 30 s at 80 % → useful 2250 ÷ 30 = 75 W → input **93.75 W**.
- ⚡ 1.44 × 10⁵ J in, a quarter wasted → useful **1.08 × 10⁵ J** (efficiency 75 %).
- Efficiency is always **less than 100 %** (friction, the weight of moving parts). VR does **not** change with friction; MA does.

## ⚡ Velocity ratios to read off
- **Pulley block and tackle:** VR = **number of rope sections holding the lower block** (= number of pulleys). Single fixed pulley: \(\text{VR} = 1\).
- **Inclined plane: VR = length ÷ height = 1/sin θ.** 30° → **\(\text{VR} = 2\)**; VR 10 → **\(\sin \theta = 0.1\)**. A barrel rolled up 30° → VR **2**.
- **Inclined plane, finding the effort:** ⚡ 7.5 kg (75 N) up 30° at 75 % → \(\text{MA} = 1.5\) → **50 N**. ⚡ 30° at 50 % → \(\text{MA} = 1\) → effort = the load. ⚡ 120 N up 30° at 60 % → MA 1.2 → **100 N**.
- The MA of an inclined plane depends on its **angle** and on **friction**.
- **Wheel and axle: VR = R/r (or D/d).** ⚡ Wheel 40 cm, axle 8 cm → VR 5; at 80 % → MA **4**. ⚡ Radii 30 cm and 6 cm → VR 5 → ideal effort for 120 N = **24 N**. Ideal MA = **R/r**.
- **Screw jack: VR = 2πL ÷ pitch.** ⚡ Handle 35 cm, pitch 0.5 cm → 2 × 22/7 × 35 ÷ 0.5 = **440**.
- Spanners turning the same screw: VR ∝ length. ⚡ 15 cm and 20 cm → R_X : R_Y = **3 : 4**.
- **Gears:** VR = teeth on the driven gear ÷ teeth on the driving gear.

## ⚡ Levers
- **1st class: fulcrum in the middle** (see-saw, crowbar, scissors, pliers, beam balance).
- **2nd class: load in the middle** (wheelbarrow, nutcracker, bottle opener): MA > 1.
- **3rd class: effort in the middle** (tweezers, fishing rod, the forearm, sugar tongs): MA < 1, but it gains distance and speed.
- **Not levers:** the inclined plane, the screw and the wedge.
- A **machine** is a device that lets a force applied at one point overcome a load at another, usually more conveniently.
"""

S['Elasticity'] = r"""
## ⚡ Hooke's law: F = ke (within the elastic limit)
- **Extension ∝ load.** ⚡ 10 g gives 5 cm → 15 g gives **7.5 cm**. ⚡ 50 N stretches a 20 m wire by 0.01 m → 0.02 m needs **100 N**.
- ⚡ 10 N extends a 1 m spring by 0.02 m → 40 N extends it 0.08 m → length **1.08 m**.
- **Natural length from two total lengths:** find k from the differences, then subtract the first extension.
  - ⚡ 20 g → 14 cm, 30 g → 16 cm: 10 g per 2 cm → 20 g gives 4 cm → natural **10 cm**.
  - ⚡ 100 N → 20 cm, 200 N → 25 cm: 100 N per 5 cm → natural **15 cm**.
  - ⚡ 15 N → 30 cm, 25 N → 35 cm: 2 N/cm → natural 30 − 7.5 = **22.5 cm**.
  - ⚡ 40 N → 36 cm, 60 N → 45 cm: 20 N per 9 cm → natural 36 − 18 = **18 cm**.
- On a load–extension graph, **k = slope** (F against e), and the line is straight only up to the **proportional limit**.

## ⚡ The graph in order
- **Proportional limit → elastic limit → yield point → (maximum stress / breaking stress) → breaking point.** Beyond the elastic limit the wire is **permanently** stretched (plastic).
- **Elastic** materials return to their shape when the stress is removed. A **rigid body** does not deform at all under a force.

## ⚡ Stress, strain, Young's modulus
- **Stress = F/A (N/m² = Pa); strain = e/L (no unit); Young's modulus E = stress ÷ strain.**
- ⚡ 500 N on 0.2 m² → **2500 Pa**.
- ⚡ Wire of radius 0.3 cm (A = π × 0.003² ≈ 2.83 × 10⁻⁵ m²) holds 1.5 kg (15 N) → stress ≈ **5.3 × 10⁵ Pa**.
- ⚡ Tendon 0.01 m long stretched 2.0 × 10⁻⁵ m → strain = **2 × 10⁻³**.
- ⚡ Stress 10⁷ Pa, 10.00 → 10.05 (cm or m: the ratio is the same) → strain 0.005 → E = **2 × 10⁹ Pa**.
- An elastic modulus in general = **stress ÷ strain**.

## ⚡ Energy stored = ½Fe = ½ke² = F²/2k
- ⚡ k = 500 N/m compressed 5 cm → ½ × 500 × 0.05² = **0.625 J**. ⚡ k = 2000 N/m, 4 cm → **1.6 J**.
- ⚡ k = 1500 N/m with 75 N → e = 0.05 m → ½ × 75 × 0.05 = **1.875 J**.
- ⚡ 300 N stretches 30 cm to 30.5 cm → ½ × 300 × 0.005 = **0.75 J**.
- ⚡ Spring of 30.0 cm, k = 20 N/m, squeezed to 20.0 cm → ½ × 20 × 0.1² = **0.1 J**.
- **Energy ∝ F² (and ∝ e²):** ⚡ 200 N stores 0.16 J → 400 N stores **0.64 J**.
- Area under the force–extension graph = energy stored.
"""

S['Work, energy and power'] = r"""
## ⚡ Work: W = Fs cos θ (joule)
- ⚡ 80 N at 60° to the motion over 5 m → 80 × 5 × 0.5 = **200 J**. A 100 N pull at 60° does **50 J per metre**.
- **No work if there is no movement, or the force is ⟂ to the motion** (carrying a load across a level floor, a satellite in a circular orbit).
- **Work = area under a force–distance graph.** (The area under a force–**velocity** graph is not work: F × v = **power**.)
- **Work against gravity = mgh** (whatever the path). Gravity does no work on a pendulum bob between two points at the same height.
- **Work by a gas at constant pressure: \(W = P\Delta V\).** ⚡ 2 × 10⁻⁶ m³ expanding to 6 times at 2 × 10⁵ Pa → 2 × 10⁵ × 10⁻⁵ = **2 J**.
- **F = ma then W = Fs.** ⚡ 40 N gives 0.1 m/s² from rest for 4 s → s = 0.8 m → **32 J**.
- **Work = change in KE.** ⚡ 10 N raises KE from 20 J to 60 J → s = 40 ÷ 10 = **4 m**.

## ⚡ Energy
- **\(\text{KE} = \tfrac{1}{2}mv^{2}\); \(\text{PE} = mgh\).** ⚡ 4 kg at 40 m → **1600 J**.
- **Falling freely, PE turns into KE; the total stays the same.** ⚡ 300 g from 100 m → KE at the bottom **300 J**. ⚡ 20 kg from 10 m → **2000 J**. ⚡ 1 kg from 10 m, KE at 5 m → **50 J**.
- ⚡ 100 g moving at 20 m/s at 10 m height → total = 10 J + 20 J = **30 J**.
- ⚡ 0.1 kg thrown up at 10 m/s from a 10 m tower → KE on hitting the ground = 5 + 10 = **15 J**.
- **PE = KE at half the maximum height: h = u²/4g.**
- **Stretched catapult or spring: energy = ½Fe = ½ke².** ⚡ 500 g stone leaves at 40 m/s (400 J) after a 0.20 m stretch → F = 2 × 400 ÷ 0.2 = **4000 N**.
- A body at rest at a height has **potential energy**. A diver falling: PE **decreases**, KE **increases**.
- Mechanical energy is **kinetic or potential**.

## ⚡ Energy changes
- **Hydroelectric:** PE of the water → KE → electrical → (in the lamp) light and heat.
- **Telephone earpiece / loudspeaker:** electrical → sound. **Microphone:** sound → electrical.
- Into **light directly**: chemical (burning, a glow-worm), electrical (a lamp). Sound cannot be turned into light directly.

## ⚡ Power: P = W/t = Fv (watt)
- ⚡ 50 N moving a body 500 cm (5 m) in 1 s → **250 W**.
- ⚡ Pump lifts 200 kg through 6 m in 10 s → 12 000 ÷ 10 = **1200 W**. ⚡ 120 kg through 2 m in 30 s → **80 W**.
- ⚡ JAMB 2022: 1600 kg train from rest to 25 m/s in 20 s → KE 500 000 J ÷ 20 = **25 kW**.
- ⚡ 20 N over 500 m at 0.4 kW → t = 10 000 ÷ 400 = **25 s**.
- **Efficiency = useful output ÷ input × 100 %.** ⚡ 20 N lifted 10 m (200 J) at 40 % efficiency → input **500 J**.
"""

S['Energy and society'] = r"""
## ⚡ Renewable or not
- **Renewable (never run out):** solar, wind, hydroelectric, **tidal**, geothermal, biomass.
- **Non-renewable (exhaustible):** **fossil fuels** (coal, oil, natural gas) and nuclear fuel (uranium).
- ⚡ "Solar, fossil fuels, tidal — which are exhaustible?" → **fossil fuels only**.

## ⚡ Converters
- **Heat → electrical:** the **thermocouple** (and power stations, via turbines). **Light → electrical:** the solar (photovoltaic) cell. **Chemical → electrical:** a cell or battery. **Electrical → mechanical:** a motor; **mechanical → electrical:** a generator (dynamo).

## ⚡ Effects on society
- Burning fossil fuels causes **air pollution, acid rain and global warming** (CO₂). Nuclear power leaves **radioactive waste**. Dams can flood land.
- Save energy: insulation, efficient bulbs, switching off appliances, public transport.
"""

S['Energy production'] = r"""
## ⚡ Nuclear reactor
- **Order:** fission in the fuel (uranium) gives **heat** → heat makes **steam** → steam turns the **turbine** → the turbine drives the **generator** → **electricity**.
- **Moderator** (graphite or heavy water) **slows down fast neutrons** so they cause more fission. The graphite around the fuel rods is a moderator.
- **Control rods** (boron or cadmium) **absorb neutrons** to control the rate of the chain reaction; they don't change the kind of fuel or the energy per fission.
- **Coolant** (water, CO₂) carries the heat away; thick **concrete shielding** stops radiation.
- Safety: shielding, remote handling, film badges, safe disposal of waste. (Working close to the core without protection is **not** a precaution.)

## ⚡ Other sources
- **Hydroelectric (Kainji dam):** PE of water → KE → electrical energy. **Efficiency = useful output ÷ input × 100 %.** Multiply the stage efficiencies along the chain.
- **A dam wall is thicker at the bottom** because water pressure increases with depth.
- **Solar:** a **concave mirror** (or converging lens) concentrates the sun's rays; **solar cells (photovoltaic cells)** convert light directly to electricity.
"""

S['Atmospheric pressure'] = r"""
## ⚡ Barometers
- **Normal atmospheric pressure = 760 mm (76 cm) of mercury ≈ 1.01 × 10⁵ Pa ≈ 10.3 m of water.**
- **Least tube length for a liquid barometer:** h = P ÷ (ρg), or by ratio: h = 76 cm × 13.6 ÷ (density in g/cm³). ⚡ Liquid of 16.2 g/cm³ → 76 × 13.6 ÷ 16.2 ≈ **64 cm**.
- **Why mercury:** it is **very dense** (short tube), does not wet the glass, is opaque and easy to see, and has a low vapour pressure.
- **The reading does not depend on** the tube's cross-section, its length (if long enough) or its tilt; only the **vertical height** counts.
- **Air let into the vacuum above the mercury → the column falls** (the trapped air pushes down).
- **Aneroid barometer** (no liquid; a partly evacuated metal box) → used as an **altimeter** by pilots, because **pressure falls with height**.
- A barometer can find the **height of a mountain** and the **depth of a mine**, and forecast weather; it does **not** measure the dew point.
- ⚡ Plane reads 63 cmHg, ground 76 cmHg → Δh = 13 cmHg; height = (0.13 × 13 600 × 10) ÷ (ρ_air × g) — with air of 1.25 kg/m³ ≈ **1.4 km**.

## ⚡ Manometers and gas pressure
- **A manometer measures gas pressure** (a Bourdon gauge too). **Gas pressure = atmospheric + h** (if the liquid is pushed down on the gas side, the gas is at the higher pressure).
- ⚡ Atmospheric 760 mm, gas side 40 mm lower → gas = **800 mmHg**; 40 mm higher → **720 mmHg**.
- **Trapped air in a capillary (Boyle's law):** tube open end up → air pressure = H + h; open end down → H − h; horizontal → H.

## ⚡ Pressure on solids
- **P = weight ÷ area in contact.** ⚡ 10 × 5 × 2 cm block: greatest pressure on the **smallest face** (5 × 2 cm), least on the biggest (10 × 5 cm).
"""

S['Pressure in liquids'] = r"""
## ⚡ \(P = h\rho g\)
- **Pressure in a liquid depends on the depth and the density only** (not on the shape of the vessel or the surface area), and acts **equally in all directions** at a point.
- ⚡ 12 m of water → 12 × 1000 × 10 = **1.2 × 10⁵ Pa** (from the water). **Total pressure = atmospheric + hρg.**
- ⚡ Divers at 20 m and 40 m: water alone → P₂ = **2P₁**; including the atmosphere (≈ 10 m of water) → 3 atm and 5 atm, **\(P_{2} = 5P_{1}/3\)**.
- **Depth for a given pressure:** \(h = P \div (\rho g)\). ⚡ Density 2000 kg/m³ → each 10⁴ Pa needs **0.5 m**.
- **Blood pressure head to feet:** \(h = \Delta P \div (\rho g)\). ⚡ 1.65 × 10⁴ Pa with blood ≈ 1060 kg/m³ → **≈ 1.56 m** tall.
- **Bubbles grow as they rise** because the pressure falls nearer the surface (Boyle's law).

## ⚡ U-tubes and Hare's apparatus
- **Balanced columns: \(\rho_{1}h_{1} = \rho_{2}h_{2}\).** ⚡ 8 cm of a liquid of 1000 kg/m³ balances h₂ of the other: \(h_{2} = 8000 \div \rho_{2}\).
- **Hare's apparatus:** RD = h_water ÷ h_liquid.

## ⚡ Pressure on solids: \(P = F/A\)
- **Smallest area → greatest pressure:** a man standing on **one foot** (or on pointed heels) presses hardest; lying down the least.

## ⚡ Pascal's principle and the hydraulic press
- **Pressure applied to an enclosed liquid is passed on equally throughout it.**
- **Hydraulic press: \(F_{1}/A_{1} = F_{2}/A_{2}\) → \(F \propto d^{2}\).** ⚡ 40 N on 10 cm² with a 200 cm² large piston → **800 N**. ⚡ 100 Pa on the small piston → the large piston also gets **100 Pa**, so F₂ = 100 × A₂.
- Uses: hydraulic brakes, jacks, lifts, presses.
- **Lift pump:** on the **down-stroke** the piston valve opens and the bottom valve closes; on the up-stroke the bottom valve opens and water is pushed up by atmospheric pressure (it can only lift water about 10 m).
"""

S['Liquids at rest'] = r"""
## ⚡ Density: \(\rho = m/V\)
- **1 g/cm³ = 1000 kg/m³.** ⚡ 540 g in 200 cm³ → **2.7 g/cm³**. Sphere: ρ = m ÷ (πd³/6) = **6m/(πd³)**.
- **Mass stays the same when the volume changes.** ⚡ 400 cm³ of oil at 0.9 g/cm³ (360 g) becomes 0.6 g/cm³ → V = **600 cm³**. ⚡ 90 g of ice (0.9 g/cm³) = 100 cm³ melts to 90 cm³ of water → volume falls by **10 cm³**.
- **Mixture density = total mass ÷ total volume** (never average the densities). ⚡ 2 m³ at 1000 + 3 m³ at 8000 → 26 000 ÷ 5 = **5200 kg/m³**.
- **Length of a rod:** \(L = m \div (\rho A)\). ⚡ 1.76 kg at 7000 kg/m³, A = 0.001257 m² → **0.2 m**.
- ⚡ JAMB 1997: 60 L tank (10 kg) full of fuel of RD 0.72 → 10 + 60 × 0.72 = **53.2 kg**.

## ⚡ Relative density (no unit)
- **RD = density of substance ÷ density of water = weight in air ÷ loss of weight in water.**
- ⚡ 45 N in air, 15 N in water → 45 ÷ 30 = **1.5**.
- **Liquid's RD = loss in the liquid ÷ loss in water.** ⚡ 10 N, 6 N in water, 7 N in X → 3 ÷ 4 = **0.75**. ⚡ WAEC 2004: 60.0, 44.9 (water), 48.2 (X) → 11.8 ÷ 15.1 ≈ **0.78**.
- **Density bottle:** RD = (mass of liquid) ÷ (mass of the same volume of water). ⚡ JAMB 1994: Empty 15.2 g, kerosene 24.8 g, water 27.2 g → 9.6 ÷ 12 = **0.8**. ⚡ Empty 2 N, water 5 N, oil 4 N → 2 ÷ 3 ≈ **0.67**.
- **Hare's apparatus:** RD = height of water ÷ height of liquid. ⚡ 26.5 cm and 20.4 cm → **1.30**.
- RD is measured with a **hydrometer** (liquids) or a density bottle.
- ⚡ JAMB 2020: Solid 4.8 g in air, 2.8 g in water, 3.2 g in kerosene → solid RD 4.8/2 = 2.4, kerosene 1.6/2 = 0.8 → ratio **3 : 1**.

## ⚡ Upthrust (Archimedes)
- **Upthrust = weight of fluid displaced = V × ρ × g = loss of weight.**
- ⚡ 50 cm³ in water → 50 × 10⁻⁶ × 1000 × 10 = **0.5 N**. ⚡ A 0.1 m cube in water → 10⁻³ × 1000 × 10 = **10 N**. ⚡ 4.2 × 10⁻⁴ m³ in 1028 kg/m³ → **≈ 4.3 N**.
- ⚡ Displaces 0.3 kg of water → upthrust **3 N**.
- **Volume from loss of weight:** V = loss ÷ (ρg). ⚡ 96 N in air, 32 N in water → V = 64 ÷ 10 000 = **6.4 × 10⁻³ m³**.
- **Weight in water = weight − upthrust.** ⚡ RD 5, 60 N in air → upthrust 60/5 = 12 → **48 N**.
- **Part immersed:** use only the immersed volume. ⚡ WAEC 2016: 400 cm³ at 2.5 g/cm³, half in water → 10 N − 2 N = **8 N** on the balance. ⚡ 20 cm³ at 2.5, half in → 0.5 N − 0.1 N = **0.4 N**.
- **Apparent weight = mg − Vρg.** ⚡ 1 m³, 2 kg, in a liquid of 1 kg/m³ → 20 − 10 = **10 N**.

## ⚡ Floating
- **A floating body displaces its own weight of fluid.** Forces on it: **weight down, upthrust up**, and they are equal.
- **Fraction submerged = ρ_body ÷ ρ_liquid.** ⚡ 700 g cube of side 10 cm → ρ = 0.7 → floats **70 % submerged**.
- **Same body in two liquids: ρ₁ × fraction₁ = ρ₂ × fraction₂.** ⚡ JAMB 1992: 0.5 submerged in water, 0.4 in oil → ρ_oil = 1000 × 0.5/0.4 = **1250 kg/m³**.
- Floats in P (RD 2.0) and Q (RD 1.5): it sinks **deeper in Q** (the less dense liquid); the upthrust is the same in both.
- **Just floats fully immersed → ρ_liquid = ρ_body.** ⚡ 2 kg, 500 cm³ → **4000 kg/m³**.
- **Cylindrical hydrometer:** ρ = m ÷ (A × depth). ⚡ 20 g, 0.54 cm², 25 cm deep → 20 ÷ 13.5 ≈ **1.48 g/cm³**.
- **Ship from sea water to fresh water:** fresh water is less dense, so it **sinks lower**: less of it shows above the water.
- Submarine: fills ballast tanks to sink, blows them out to rise. Balloon: rises while the upthrust from the air is greater than its weight.
"""

S['Temperature and its measurement'] = r"""
## ⚡ Conversions
- **K = °C + 273. A rise of 120 °C = a rise of 120 K** (the degree is the same size). Ice point = **273 K**; steam point = 373 K.
- **°F = 1.8 °C + 32.** −40 is the same on both scales.

## ⚡ One formula for every uncalibrated thermometer
- **\(\theta /100 = (X - X_{0}) \div (X_{100} - X_{0})\)**, where X is any thermometric property (length, resistance, e.m.f., a reading on a faulty scale).
- ⚡ JAMB 1997: Mercury thread 25 mm, 225 mm, 175 mm → θ = 150/200 × 100 = **75 °C**.
- ⚡ 4 cm at ice, 29 cm at steam → each cm = 4 °C → length L gives (L − 4) × 4.
- **Length for a given temperature:** \(L = L_{0} + (\theta /100)(L_{100} - L_{0})\). ⚡ At 20 °C the thread is a fifth of the way from the ice mark to the steam mark.
- ⚡ Fixed points 210 mm apart → each mm = 100/210 °C.
- **Resistance thermometer:** ⚡ 3.0 Ω at 0 °C, 8.0 Ω at 100 °C, reads 6.0 Ω → 3/5 × 100 = **60 °C**. ⚡ 3.5 Ω and 10.52 Ω → \(\theta = (R - 3.5) \div 7.02 \times 100\). ⚡ 5 Ω and 5.5 Ω → each 0.005 Ω = 1 °C.
- **Faulty or arbitrary scale:** convert both ways with the same ratio: (S − S_ice)/(S_steam − S_ice) = θ/100.
- ⚡ Reads −20 at ice, 100 at steam (120 divisions) → a reading R means θ = (R + 20) × 100/120.
- ⚡ Scale S: −30 °S at ice, +90 °S at steam → \(\theta = (S + 30) \times 100/120\).
- ⚡ Lower point reads 2 °C, upper 100 °C → true θ = (reading − 2) × 100/98.

## ⚡ Kinds of thermometer and their properties
- **Liquid-in-glass:** expansion of the liquid. **Resistance:** change in electrical resistance. **Thermocouple (thermoelectric):** the **e.m.f.** between two junctions of different metals. **Constant-volume gas:** pressure. **Thermistor:** a semiconductor resistor whose resistance falls sharply as it warms. **Pyrometer:** radiation (very hot bodies).
- **Clinical thermometer:** a **constriction** (kink) keeps the mercury from falling back, and a **short range** (35–43 °C) with fine divisions.
- For −50 °C to 50 °C use a **mercury or alcohol** thermometer (not a clinical one). Alcohol works down to about −115 °C (mercury freezes at −39 °C).
- **Water is a poor thermometric liquid:** it wets the glass, needs colouring, expands unevenly (anomalous below 4 °C) and freezes at 0 °C.
- **Sensitivity** of a liquid thermometer = how far the thread moves per degree: a **narrow bore** and a **thin-walled bulb** make it more sensitive.
- **Thermostats** control the temperature of irons, ovens, refrigerators, fish tanks (a bimetallic strip). They are not used in a clinical thermometer.

## ⚡ Heat and temperature
- **Temperature** decides the **direction** of heat flow (hot to cold) and is proportional to the **average KE of the molecules**. **Heat** is the energy that flows (joules).
- Bodies in **thermal equilibrium** are at the **same temperature**; no net heat flows between them.
"""

S['Quantity of heat'] = r"""
## ⚡ Q = mcΔθ and C = mc
- **Heat capacity C = Q/Δθ (J/K) = mc**: depends on the **mass and the material**. **Specific heat capacity c** = heat to raise **1 kg by 1 K** (J/kg K).
- "c = 36.4 J/kg K" means **36.4 J raises 1 kg of it by 1 K**.
- ⚡ JAMB 2026: 0.50 kg of water from 20 °C to 80 °C → 0.5 × 4200 × 60 = **126 000 J**.
- ⚡ 48 kJ for a 53 °C rise → C = 48 000 ÷ 53 ≈ **906 J/K**.
- ⚡ 500 J into 100 g of water → Δθ = 500 ÷ (0.1 × 4200) ≈ **1.2 K**.
- ⚡ 20 g of ice from −5 °C to 0 °C (c = 2100) → 0.02 × 2100 × 5 = **210 J**.
- **Heat per minute:** ⚡ 0.5 kg from 30 °C to 72 °C in 7 min → 88 200 J ÷ 7 = **12 600 J/min**.
- **Same heat, twice the temperature rise → half the heat capacity.** ⚡ P rises twice as much as Q → C_P = **½ C_Q**.
- Equal masses at the same temperature: the one with the **smaller c** cools (and heats) faster. Copper (c ≈ 400) cools faster than rubber.

## ⚡ Mixing: heat lost = heat gained
- **Same liquid, no losses: \(\theta = (m_{1}\theta_{1} + m_{2}\theta_{2}) \div (m_{1} + m_{2})\).**
- ⚡ 200 g at 90 °C + 100 g at 30 °C → (18 000 + 3000) ÷ 300 = **70 °C**.
- ⚡ JAMB 2018: 150 g at 60 °C + 300 g at 20 °C → 15 000 ÷ 450 ≈ **33.3 °C**. ⚡ Equal masses at 25 °C and 35 °C → **30 °C**.
- **Mass ratio from the temperatures:** m_cold ÷ m_hot = (θ_hot − θ) ÷ (θ − θ_cold). ⚡ 30 °C and 70 °C giving 45 °C → cold : \(hot = 25\) : 15 = **5 : 3**.
- **Hot metal into water:** m_m c_m (θ_m − θ) = m_w c_w (θ − θ_w). ⚡ JAMB 1982: 250 g of lead at 170 °C into 100 g of water at 0 °C, final 12 °C → c = (0.1 × 4200 × 12) ÷ (0.25 × 158) ≈ **128 J/kg K**.
- A good calorimeter is made of a **good conductor with a low specific heat capacity** (copper), polished and lagged to cut losses.

## ⚡ Other energy into heat
- **Electrical: \(IVt = I^{2}Rt = Pt = mc\Delta \theta\).** ⚡ 3 A through 20 Ω → **180 W**. ⚡ WAEC 2010: 400 W drill for 20 s into 400 g of copper (c = 400) → Δθ = 8000 ÷ 160 = **50 K**.
- ⚡ JAMB 1998: 500 W heater, 0.6 kg from 25 °C to 100 °C → t = 0.6 × 4200 × 75 ÷ 500 = **378 s**; 1000 W for 0.2 kg through the same rise → **63 s** (ratio 6 : 1).
- **Falling water: \(mgh = mc\Delta \theta\) → \(\Delta \theta = gh/c\)** (mass cancels). ⚡ 50 m fall → 500 ÷ 4200 ≈ **0.12 K**.

## ⚡ Newton's law of cooling
- **Rate of heat loss ∝ the excess temperature** (body − surroundings). Valid for **small temperature excesses** (with a steady draught).
- A cooling curve is steep at first and flattens as the body nears room temperature.
"""

S['Change of state'] = r"""
## ⚡ Latent heat: Q = mL (temperature stays the same)
- Usual values: **Lf (ice) = 3.36 × 10⁵ J/kg = 336 J/g; Lv (water) = 2.26 × 10⁶ J/kg ≈ 2260 J/g; c (water) = 4200 J/kg K = 4.2 J/g K.** Always use the values the question gives.
- "Lv of lead = 8.7 × 10⁵ J/kg" means **8.7 × 10⁵ J turns 1 kg of liquid lead at its boiling point into vapour**, with no change in temperature.
- ⚡ 0.05 kg of ice melted by 70 % of the heat supplied → needed 0.05 × 3.36 × 10⁵ = 16 800 J → supplied = 16 800 ÷ 0.7 = **24 000 J**.

## ⚡ Electrical heating: Pt = mL (or I²Rt = mL)
- ⚡ 2 A through 5 Ω for 30 s → 2² × 5 × 30 = 600 J evaporates 5 g → L = 600 ÷ 0.005 = **1.2 × 10⁵ J/kg**.
- ⚡ 100 g of ice at 0 °C melts in 60 s → P = 0.1 × 3.36 × 10⁵ ÷ 60 = **560 W**.
- ⚡ WAEC 1994: A 1500 W kettle boils away 0.3 kg in 300 s → L = 1500 × 300 ÷ 0.3 = **1.5 × 10⁶ J/kg**.
- **Time to boil off: \(t = mL \div P\).** ⚡ 1000 W, 2 kg, L = 2.3 × 10⁶ J/kg → **4600 s**.

## ⚡ Several stages: add one term per stage
- **Warm (mcΔθ) → melt (mLf) → warm (mcΔθ) → boil (mLv).** Flat parts of a heating curve = changes of state.
- ⚡ WAEC 2002: 50 g of water at 80 °C to steam (c = 4.2 J/g K, L = 2260 J/g): 50 × 4.2 × 20 + 50 × 2260 = 4200 + 113 000 = **117 200 J**.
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

S['Solids'] = r"""
## ⚡ One rule: \(\beta = 2\alpha\), \(\gamma = 3\alpha\)
- **Linear: ΔL = αLΔθ. Area: ΔA = 2αAΔθ. Volume: \(\Delta V = 3\alpha V\Delta \theta\).** ⚡ γ = 6.3 × 10⁻⁶ K⁻¹ → β = ⅔γ = **4.2 × 10⁻⁶ K⁻¹**.
- ⚡ 10 cm cube (1000 cm³), α = 1.2 × 10⁻⁵, heated 50 K → ΔV = 3 × 1.2 × 10⁻⁵ × 1000 × 50 = **1.8 cm³**.
- ⚡ 40 cm³, α = 2.0 × 10⁻⁵, from 30 °C to 90 °C → ΔV = 3 × 2 × 10⁻⁵ × 40 × 60 = **0.144 cm³**.
- ⚡ 10⁻⁶ m³ from 273 K to 573 K, α = 1.2 × 10⁻⁵ → ΔV = **1.08 × 10⁻⁸ m³**.
- ⚡ Glass bottle 2 × 10⁴ cm³, α = 9 × 10⁻⁶, heated 30 K → ΔV = **16.2 cm³**.
- **A hole (bore) expands like the solid around it.** Cooling uses a negative Δθ (it shrinks).
- **Same temperature rise, same length:** expansions are in the ratio of the α's. ⚡ α_P : α_Q = 2 : 3 → expansions **2 : 3**.
- **Temperature for a given change:** \(\Delta \theta = \Delta L \div (\alpha L)\). ⚡ A 1 cm³ ball grows 0.0018 cm³ → \(3\alpha \theta = 0.0018\).
- **Finding α from data:** α = ΔL ÷ (L × Δθ) (units K⁻¹).

## ⚡ Problems and remedies
- **Gaps** in railway lines, **rollers** under bridges, expansion joints in roads, loops in pipes, **sagging overhead wires** (left slack in hot weather so they don't snap when they contract in the cold).
- **Thick glass cracks** with hot water: glass is a **poor conductor**, so the inside expands before the outside (**unequal expansion**). Thin glass or Pyrex (low α) survives.
- Concrete is reinforced with steel because both have **nearly the same α**; platinum is sealed into glass for the same reason.

## ⚡ Useful expansion
- **Bimetallic strip** (two metals with different α, e.g. brass and iron): it bends towards the metal that expands **less**. Used in **thermostats** (irons, ovens, refrigerators), fire alarms, flashing indicators, bimetallic thermometers.
- Shrink-fitting (iron tyres on wheels), riveting, opening a tight lid with hot water.
- A **simple pendulum** does **not** need expansion (a long pendulum clock actually loses time when it expands).
"""

S['Expansion of liquids'] = r"""
## ⚡ Real and apparent expansion
- A liquid is always held in a vessel that expands too, so **real expansivity = apparent expansivity + cubic expansivity of the vessel** (γ_r = γ_a + γ_v, with γ_v = 3α of the vessel).
- **Apparent expansivity = mass expelled ÷ (mass left × temperature rise)** (density-bottle method; volumes can be used in the same way).
- ⚡ 50 cm³ bottle, 30 °C → 80 °C, 0.7 cm³ overflows → γ_a ≈ 0.7 ÷ (49.3 × 50) ≈ **2.8 × 10⁻⁴ K⁻¹**.
- ⚡ WAEC 2014: Empty bottle 30 g, full 40 g (10 g of liquid); if m g overflows on heating through Δθ → γ_a = m ÷ ((10 − m) × Δθ).
- **Glass vessel of mercury:** the apparent expansion of the mercury = its real expansion − the expansion of the glass.

## ⚡ Water's odd behaviour (anomalous expansion)
- From **0 °C to 4 °C water contracts** as it warms; above 4 °C it expands. So **water has its smallest volume and greatest density at 4 °C**.
- Heated from 0 °C to 30 °C, its density **first rises (up to 4 °C), then falls**.
- **Ponds freeze from the top:** water at 4 °C (densest) sinks to the bottom, so fish survive under the ice. Water **expands on freezing**, which bursts pipes and breaks rocks.
- Pure water freezes at **0 °C** at normal pressure.
- **Water is a poor thermometric liquid:** it wets the glass, is colourless, expands unevenly (anomalously) and has a small range (0–100 °C).
- **Floating wood:** as the water warms above 4 °C it gets less dense, so the wood **sinks a little deeper**.
"""

S['Gas laws'] = r"""
## ⚡ One equation for all: P₁V₁/T₁ = P₂V₂/T₂ (T in kelvin)
- Cross out whatever stays constant: **T constant → Boyle (P₁V₁ = P₂V₂); P constant → Charles (V/T); V constant → pressure law (P/T).**
- **Boyle:** ⚡ 10 cm³ at 400 cmHg → 200 cmHg → **20 cm³**. ⚡ 20 m³ at 10⁵ Pa → 4 × 10⁵ Pa → **5 m³**.
- **Bubble rising in water** (10 m of water ≈ 1 atm): ⚡ 2 cm³ at 20 m (3 atm) → at the surface (1 atm) **6 cm³**.
- **Charles:** ⚡ 300 cm³ at 27 °C → 54 °C: 300 × 327/300 = **327 cm³**. ⚡ 283 cm³ at 10 °C → 30 °C → **303 cm³**. ⚡ 546 cm³ at 0 °C → 10 °C → 546 × 283/273 = **566 cm³**.
- ⚡ 100 cm³ at 27 °C (300 K) grows to 120 cm³ → T = 360 K = **87 °C**. ⚡ Volume tripled from 27 °C → 900 K = **627 °C**.
- **To s.t.p. (273 K, 76 cmHg = 760 mmHg):**
  - ⚡ JAMB 2012: 2000 cm³ at 27 °C, 700 mmHg → 2000 × 700/760 × 273/300 ≈ **1676 cm³**.
  - ⚡ 900 cm³ at 114 cmHg, 27 °C → 900 × 114/76 × 273/300 ≈ **1229 cm³**.
  - ⚡ 2667 cm³ at 546 K, 114 cmHg → 2667 × 1.5 × 0.5 = **2000 cm³**.
  - ⚡ JAMB 2015: 76 cm³ at 27 °C, 800 mmHg → **≈ 72.8 cm³**.
  - ⚡ WAEC 2003: 40 cm³ at 327 K, 9.52 × 10⁴ Pa → 273 K, 1.034 × 10⁵ Pa → **≈ 30.7 cm³**.
- **Cubic expansivity of a gas = 1/273 per K** (at constant pressure, from 0 °C).

## ⚡ PV = nRT (R = 8.31 J/mol K)
- ⚡ 3 mol at 27 °C in 10⁻³ m³ → P = 3 × 8.31 × 300 ÷ 10⁻³ ≈ **7.5 × 10⁶ Pa**.
- ⚡ 8.3 mol at 17 °C in 4.5 m³ → P = 8.3 × 8.31 × 290 ÷ 4.5 ≈ **4.4 × 10³ Pa**.
- **PV has the unit of work (energy).**
- Ideal-gas behaviour is best at **high temperature and low pressure**.

## ⚡ Graphs and meanings
- **P against 1/V (constant T): a straight line through the origin.** P against V: a curve (hyperbola). PV against P: a flat line.
- **V against T (K) at constant P:** a straight line through the origin (through −273 °C on a °C axis).
- **At −273 °C (0 K) the pressure (and volume) of an ideal gas would be zero.**
- "Volume varies inversely as pressure at constant temperature" = **Boyle's law**.

## ⚡ Molecules
- **Compressing at constant T:** the molecules hit the walls **more often**, so the pressure rises; their speed and KE stay the same.
- **Expanding at constant T:** the **distance between molecules (mean free path)** grows; their average KE does not change.
- **Heating at constant volume:** faster molecules hit harder and more often → pressure rises.
- A helium balloon rising through air at a steady temperature **expands** (the outside pressure falls).
"""

S['Vapours'] = r"""
## ⚡ Saturated vapour
- A vapour is **saturated** when it is in **dynamic equilibrium** with its liquid: as many molecules leave the liquid as return, so the space holds the **most vapour it can** at that temperature.
- **S.V.P. depends only on the temperature (and the nature of the liquid)**, not on the volume or the amount of liquid. It **rises with temperature**. A saturated vapour **does not obey Boyle's law**; an unsaturated one roughly does.
- **Boiling point** = the temperature at which the **S.V.P. equals the external (atmospheric) pressure**. ⚡ Vapour pressure equal to atmospheric pressure → the liquid is at its **boiling point**.

## ⚡ Humidity
- **Relative humidity = S.V.P. at the dew point ÷ S.V.P. at the air temperature × 100 %.**
- ⚡ JAMB 2024: S.V.P. 13.5 mmHg at 33 °C (air) and 7.3 mmHg at 7 °C (dew point) → 7.3 ÷ 13.5 ≈ **54 %**.
- Measured with a **hygrometer**: the **wet-and-dry-bulb hygrometer** (or a hair hygrometer, or a dew-point hygrometer). A manometer or barometer does not measure humidity.
- **A big difference between the wet and dry bulbs = dry air (low humidity)**, because water evaporates fast from the wet bulb and cools it.
- **Low humidity → fast evaporation:** a pool dries quickly and sweat evaporates fast. **High humidity → sweat evaporates slowly** (you feel sticky).
- Factors that do **not** speed evaporation: high humidity, still air, cold.

## ⚡ Dew, mist, clouds
- **Dew point** = the temperature at which the water vapour in the air **just saturates** it and starts to condense.
- **Dew:** droplets on grass in the early morning, when the ground cools below the dew point. **Frost** forms if the dew point is below 0 °C.
- **Clouds** form when rising air **cools** (expands) below its dew point and the vapour **condenses** on dust. **Mist/fog:** the same near the ground. **Rain:** droplets grow and fall.
"""

S['Molecular nature of matter'] = r"""
## ⚡ Evidence that matter is particles in motion
- **Brownian motion** (smoke or pollen jiggling under a microscope) is the direct evidence that molecules **keep moving at random**.
- **Diffusion** = molecules of different substances spreading and mixing by their random motion. A leaking gas is smelt far away because of **diffusion**.
- **Diffusion is faster** for lighter (less massive, less dense) molecules and at **higher temperature**; it depends on the nature of the substance too.
- Evidence of the particle nature: diffusion, Brownian motion, melting, boiling, evaporation, conduction, crushing a solid (cassava) into powder, dissolving. **Not evidence:** refraction or reflection of light.
- **States:** solids – particles close, fixed places, vibrate (strong forces); liquids – close, slide past each other; gases – far apart, fast, random (weak forces). The differences come from the **spacing and forces between the molecules**.
- **Crystalline solids** have a **regular arrangement** and a **sharp melting point**; **amorphous** solids (glass, wax, rubber) have no regular pattern and soften over a range.
- A molecule of table salt (NaCl) has **2 atoms**.
- **Size of a molecule (oil film):** thickness = volume ÷ area. ⚡ 1000 drops weigh 5 × 10⁻⁴ kg (density 500 kg/m³) → one drop 5 × 10⁻⁷ kg → \(V = 10^{-9} m^{3}\) → on 0.5 m², thickness **2 × 10⁻⁹ m**.

## ⚡ Cohesion, adhesion, surface tension
- **Cohesion:** attraction between **like** molecules. **Adhesion:** between **unlike** molecules (a liquid and a solid).
- **Water wets glass** (spreads, concave meniscus, rises in a tube): **adhesion > cohesion**. **Mercury** doesn't wet glass (convex meniscus, falls): **cohesion > adhesion**.
- **Surface tension:** the surface acts like a stretched skin. A greased needle, a razor blade or a **wire gauze** floats; insects walk on water; drops are round.
- **Surface tension falls** when the liquid is **heated** or when **soap/detergent** is added → hot soapy water spreads into the oil and cleans better.
- **Mercury** has the highest surface tension of the usual liquids.
- A thin liquid film between two glass plates: it is harder to pull them apart when the **film is thinner** or the **area wetted is bigger**.

## ⚡ Capillarity
- **The rise (or fall) of a liquid in a narrow tube**, caused by **surface tension** (adhesion vs cohesion). A **narrower** tube → a **higher** rise; hot water rises less.
- **Applications:** a lamp wick, blotting paper, a towel drying you, water rising in soil and plant stems, a sponge. **Not capillarity:** drinking through a straw (air pressure), a siphon.
- **Angle of contact:** the angle between the tube wall and the **tangent to the liquid surface** where it meets the wall (water ≈ 0°, mercury ≈ 140°).
"""

S['Kinetic theory'] = r"""
## ⚡ The model
- **All matter is made of tiny particles in constant random motion.** That is the one thing solids, liquids and gases share.
- **Solids:** particles close together, held by strong forces, **vibrating about fixed positions**. **Liquids:** close but able to slide past each other. **Gases:** far apart, very weak forces, moving fast at random.
- **Gas pressure = the force per unit area from molecules hitting the walls** (rate of change of momentum at the walls).
- **Mean free path** = the average distance a molecule moves between collisions.
- **Assumptions for an ideal gas:** molecules are tiny compared with the gaps; collisions are **perfectly elastic**; no forces between molecules except during collisions; the collision time is tiny.

## ⚡ Temperature and the kinetic theory
- **The average KE of the molecules ∝ the absolute (kelvin) temperature.** Temperature is a measure of this average KE.
- **At absolute zero** the molecular motion (and the average velocity) is at a minimum, taken as **zero**.
- **Heating a gas at constant volume:** molecules move faster → they hit the walls **more often and harder** → pressure rises. **Cooling at constant volume:** pressure falls because the molecules **move more slowly** and strike the walls less often.
- **Compressing a gas at constant temperature:** the speed of the molecules is unchanged, but there are more hits per second on each unit of wall area → higher pressure.
- **Evaporation:** the fastest molecules escape from the surface, so the liquid that's left **cools**; a liquid left in an open dish slowly disappears this way.
"""

S['Heat transfer'] = r"""
## ⚡ Which mode?
- **Conduction:** through solids, by **vibrating molecules** (and **free electrons** in metals); the medium itself doesn't move. It is like a wave in that energy passes along without the particles travelling.
- **Convection:** in fluids, by the **movement of the fluid** (warm, less dense fluid rises). Land and sea breezes, a car radiator's cooling air, the hot-water tank, the air above a fire.
- **Radiation:** **no medium needed** (crosses a vacuum), as **infrared** electromagnetic waves. Sunlight; a person standing **away from** a fire is warmed mainly by **radiation**.
- **A hot ball hanging in air** cools by **convection and radiation**. A sweating athlete loses heat by **evaporation**.
- **A hot object inside a closed box:** the thermometer **above** it gets hottest (convection carries heat up); those at the sides and below get heat by radiation only.

## ⚡ Conduction facts
- **Good conductors:** metals (copper, aluminium, silver) → pots and pans. **Poor (insulators):** wood, plastic, cork, wool, **air** (very low conductivity), water.
- **Metal feels colder than wood at the same temperature** because the metal **conducts heat away from your hand faster**.
- **Temperature gradient = Δθ ÷ length.** ⚡ JAMB 2025: A 0.2 m lagged rod with 416 K/m and one end at 233 °C → the other end is 233 − 83.2 ≈ **150 °C**.
- **Rate: \(Q/t = kA(\Delta \theta /l)\).** A ÷ the gradient: A = (Q/t) ÷ (k × gradient).

## ⚡ Radiation facts
- **Dull black surfaces are the best absorbers and best emitters**; shiny white or silvered surfaces are the worst (they reflect).
- What changes radiation: the **temperature** of the surface, its **colour and texture**, and its **area**.
- Leslie's cube shows this; a greenhouse traps the long-wave infrared.

## ⚡ The vacuum flask
- **Vacuum** between the double walls → stops **conduction and convection**. **Silvered** walls → cut **radiation**. **Cork stopper / airtight cover** → stops **convection** (and evaporation). Felt pads/cork support → cut conduction.
- The heat that still escapes leaks mainly by **conduction through the stopper and the glass at the neck**.
"""

S['Production and propagation'] = r"""
## ⚡ v = fλ in one line
- Cover what you want: **\(v = f\lambda\), \(f = v/\lambda\), \(\lambda = v/f\)**, and **\(T = 1/f = \lambda /v\)**. ⚡ v = 360 m/s, λ = 60 m → T = 60/360 = **0.17 s**.
- Change units first: cm → m, kHz × 10³, MHz × 10⁶.
- Radio and light: \(\lambda = 3 \times 10^{8} \div f\). ⚡ 800 kHz → **375 m**; 600 kHz → **500 m**.
- **Same speed, new frequency:** \(\lambda \propto 1/f\). ⚡ 1500 m at 200 kHz → at 1000 kHz (× 5) λ = 1500 ÷ 5 = **300 m**.

## ⚡ Wave drawn against distance (find λ, then f or v)
- Count **complete waves** (one crest + one trough = 1 cycle) across the marked distance: **λ = distance ÷ number of cycles**. ⚡ 2½ waves across 50 cm → λ = **20 cm**.
- Straight to frequency: **f = (v × number of cycles) ÷ distance shown**. ⚡ 3 cycles in 3.6 m, v = 300 m/s → f = 300 × 3 ÷ 3.6 = **250 Hz**.
- Straight to speed (f given): **v = f × distance ÷ cycles**.
- Crest to next crest (or trough to trough) = λ; crest to the next trough = λ/2; one crossing of the centre line to the next = λ/2.
- **n successive crests (or troughs) are (n − 1) wavelengths apart.** ⚡ 3 successive troughs 15 m apart → λ = 15 ÷ 2 = **7.5 m**.
- Amplitude = centre line to the top of a crest. Crest-to-trough height is **2A** (halve it).

## ⚡ Wave drawn against time (find T, then f or λ)
- The length of one cycle on the time axis is the **period T**; \(f = 1/T\). ⚡ one cycle takes 0.2 s → f = **5 Hz**.
- n cycles shown in time t: **\(f = n \div t\)**. ⚡ 5 waves from A to B in 2.5 × 10⁻³ s → f = **2.0 × 10³ Hz**.
- Speed given too: **\(\lambda = v \times T\)** (λ is also "the distance between two particles in phase"). ⚡ T = 0.02 s, v = 330 m/s → λ = **6.6 m**.
- **Two waves on the same axes:** count cycles of each over the same width; f_Y = f_X × (cycles of Y ÷ cycles of X). ⚡ X shows 2 cycles, Y shows 5, f_X = 30 Hz → f_Y = **75 Hz**.

## ⚡ Waves passing a point or a boat
- **n waves pass in t seconds → \(f = n/t\).** ⚡ 60 waves in 4 s → f = 15 Hz; with λ = 7.5 m → v = 15 × 7.5 = **112.5 m/s**.
- A particle (or cork) makes n full up-and-down movements a second → that is f. ⚡ 4 a second, crests 0.25 m apart → v = 4 × 0.25 = **1 m/s**.
- Wave goes distance d in time t → v = d/t, then f = v/λ. ⚡ 50 cm in 2 s, crests 5 cm apart → v = 25 cm/s, f = **5 Hz**.
- "How often does a crest hit the boat?" = **\(T = \lambda /v\)**. "At what rate does it receive waves?" = **\(f = v/\lambda\)**. ⚡ Crests 100 m apart at 25 m/s → every **4 s**; crests 10 m apart at 30 m/s → **3 per second**.

## ⚡ Wave equation y = A sin(ωt − kx)
- Read it off: **A** = number in front; **ω** = number with t; **k** = number with x.
- **\(f = \omega \div 2\pi\), \(\lambda = 2\pi \div k\), \(v = \omega \div k\)** (v needs neither f nor λ). ⚡ y = 4 sin(100πt − 50πx): f = **50 Hz**, λ = **0.04 m**, v = 100π ÷ 50π = **2 m/s**.
- Wave number k = 2π/λ. ⚡ f = 16 Hz, v = 20 m/s → λ = 1.25 m → k = 2π ÷ 1.25 ≈ **5**.
- **Form y = A sin 2π(t/T − x/λ):** T and λ are read straight off. ⚡ \(y = 2 \sin 2\pi (t/0.01 - x/30)\) → T = **0.01 s**, λ = 30 cm.
- **Form y = A sin (2π/λ)(vt − x):** λ and v are read straight off. ⚡ \(y = 15 \sin (2\pi /5)(60t - x)\) → λ = **5 m**, v = 60 m/s.
- (ωt − kx) moves in the +x direction; (ωt + kx) moves in the −x direction.
- **Writing the equation:** \(y = A \sin 2\pi (ft - x/\lambda )\). ⚡ A = 0.15 m, f = 550 Hz, λ = 0.01 m → \(y = 0.15 \sin 2\pi (550t - 100x)\).

## ⚡ Phase difference
- **\(\phi = 2\pi x \div \lambda\)** radians (= 360° × x/λ). ⚡ λ = 50 cm, x = 20 cm → φ = **4π/5**. ⚡ x = 0.05 m, λ = 0.10 m → **π**.
- From an equation: **\(\phi = k \times x\)** (then take away whole 2π's). ⚡ y = 10 sin(1000πt − πx/34), x = 153 cm → \(\phi = 4.5\pi\) → same as 0.5π = **90°**.
- In phase: a whole λ apart (crest and next crest). Half a λ apart (crest and trough) → **π, 180° out of phase**.

## ⚡ What changes, what doesn't
- **Frequency is fixed by the source**: entering a new medium, f stays; v and λ change together (λ ∝ v).
- A wave carries **energy**, not the medium.
"""

S['Classification'] = r"""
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

S['Characteristics/properties'] = r"""
## ⚡ Which property?
- **All waves:** reflection, refraction, diffraction, interference. **Only transverse:** polarisation (so longitudinal waves and sound don't polarise).
- Depth of the sea (echo sounding) → **reflection**. Light bending round an edge (no sharp shadow) → **diffraction**. Colours in soap bubbles and oil films → **interference**.
- Direction changes because the speed changes in a new medium → **refraction**.
- Ripple tank shows reflection, refraction, diffraction and interference.
- Interference needs **coherent** sources: same frequency, constant phase difference (and similar amplitude).

## ⚡ Interference
- Bright (constructive): path difference nλ; dark (destructive): (n + ½)λ.
- Young's fringe spacing **\(y = \lambda D/d\)**: wider with longer λ (red), bigger D, smaller slit gap d. ⚡ λ = 600 nm, D = 1 m, d = 0.5 mm → y = **1.2 mm**.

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

S['Propagation of sound waves'] = r"""
## ⚡ Sound needs a medium
- Sound is a **mechanical, longitudinal** wave: it passes through solids, liquids and gases but **not a vacuum**. A bell in a jar fades as the air is pumped out.
- **Fastest in solids, then liquids, slowest in gases** (steel ≈ 5000 m/s, water ≈ 1400–1500 m/s, air ≈ 330–340 m/s).
- **In a solid rod: \(v = \sqrt{E/\rho }\).** ⚡ Aluminium, E = 7.0 × 10¹⁰ Pa, ρ = 2.7 × 10³ kg/m³ → v ≈ **5.1 × 10³ m/s**.

## ⚡ What changes the speed in air
- **Changes it:** temperature (hotter → faster), humidity (damper → faster), wind.
- **Does not change it:** pressure (at a constant temperature), pitch/frequency, loudness/amplitude.
- **v ∝ √T (kelvin).** ⚡ 340 m/s at 16 °C (289 K), heated to 127 °C (400 K), pressure doubled → 340 × √(400/289) = 340 × 20/17 = **400 m/s**.
- ⚡ At −10 °C: v ≈ 331√(263/273) ≈ 325 m/s → sound from 312 m up takes **≈ 0.96 s**.

## ⚡ Distance = speed × time (one way)
- ⚡ 4.95 km at 330 m/s → **15 s**. ⚡ Thunder 4 s after the flash at 330 m/s → **1320 m** (light arrives almost at once, so you see lightning first).
- **Echo: \(2d = vt\)** (the sound goes there and back).
- ⚡ Sea: echo after 4 s at 1500 m/s → **3000 m** deep. ⚡ 2.5 s at 1400 m/s → **1750 m**. ⚡ Echo after 1 s → depth = **v/2**.
- ⚡ Echo after 2 s, v = 330 m/s → cliff **330 m** away.
- **Clapping in time with the echo:** the gap between claps t = 2d/v. ⚡ Cliff 165 m away, v = 330 m/s → t = 330 ÷ 330 = **1 s** between claps (60 claps a minute).
- **Two cliffs:** standing between them, the echoes come at t₁ and t₂ → distance apart = v(t₁ + t₂)/2.
- **Layers in the earth:** echoes at t₁ and t₂ → the layers are **v(t₂ − t₁)/2** apart.

## ⚡ Echo vs reverberation
- **Echo:** a **separate**, distinct repeat of a sound, heard at least ~0.1 s later (reflector at least ~17 m away).
- **Reverberation:** many quick reflections **blend** and the sound **persists** after the source stops.
- Concert halls and auditoriums line the walls and ceilings with **perforated, absorbent** pads to **cut reverberation** (and echoes).
- **Uses of echoes:** depth sounding (sonar, echo sounder), finding fish shoals, ultrasound scans, oil prospecting, bats and dolphins finding their way.
"""

S['Characteristics of sound waves'] = r"""
## ⚡ Pitch, loudness, quality
- **Pitch ↔ frequency. Loudness ↔ amplitude (intensity). Quality (timbre) ↔ the overtones present.**
- Two instruments playing the same note (same frequency) are told apart by their **quality**, because they give **different overtones**.
- Pitch is **not** affected by amplitude or loudness.
- **Octave = twice the frequency.** A **tuning fork** gives an almost pure note (no overtones).
- A fork sounds louder pressed on a table: the table is set into **forced vibration** and moves more air.
- **Siren frequency = holes × revolutions per second.** ⚡ 32 holes at 25 rev/s → **800 Hz**.
- Wind instruments (flute, trumpet, organ pipe) sound by a **vibrating air column**; string instruments (guitar, violin, piano) by a string; drums by a skin (membrane).

## ⚡ Strings: f = (1/2L)√(T/μ), μ = mass per unit length
- **\(f \propto 1/L\), \(f \propto \sqrt{T}\), \(f \propto 1/\sqrt{\mu }\).**
- ⚡ Tension × 4 → f × 2: 14 Hz → **28 Hz**; 50 Hz → **100 Hz**.
- ⚡ 225 Hz at 225 N, tension raised to 324 N → 225 × √(324/225) = 225 × 18/15 = **270 Hz**.
- **To halve f:** double the length or quarter the tension. **One octave up:** halve the length or × 4 the tension.
- Load hanging in water → less tension (upthrust) → **lower** frequency.
- ⚡ JAMB 1988: Piano wire 0.5 m, 10 g, 800 N → μ = 0.02 kg/m → v = √(800/0.02) = 200 m/s → f₀ = 200 ÷ 1 = **200 Hz**.
- ⚡ Same length and tension, frequencies 4 : 1 → masses 1 : \(16 (f \propto 1/\sqrt{m})\).
- **Speed on a string: \(v = 2Lf_{0}\).** ⚡ 0.50 m, 200 Hz → **200 m/s**. ⚡ 0.6 m, 220 Hz → **264 m/s**.
- **Harmonics:** a string gives all of them: f₀, 2f₀, 3f₀… The **nth overtone = (n + 1)th harmonic.** ⚡ 450 Hz, 5th overtone → 6 × 450 = **2700 Hz**.
- **n loops:** \(\lambda = 2L/n\). ⚡ 1.0 m in 10 loops, μ = 10⁻³ kg/m, T = 10 N → v = 100 m/s, λ = 0.2 m → **500 Hz**.
- ⚡ 24 cm string, 2nd overtone (3 loops) → λ = 2 × 24/3 = **16 cm**.

## ⚡ Pipes
- **Closed pipe:** node at the closed end, **antinode at the open end**; \(\lambda = 4L\); \(f_{0} = v/4L\); **odd harmonics only** (f₀, 3f₀, 5f₀…). nth overtone = **(2n + 1)f₀**.
- ⚡ 4th overtone of a closed pipe = 9f₀ = 900 Hz → **f₀ = 100 Hz**.
- ⚡ JAMB 1990: Closed pipe 80 cm with v = 340 m/s → 340 ÷ 3.2 ≈ **106 Hz**.
- **Open pipe:** antinodes at both ends; \(\lambda = 2L\); \(f_{0} = v/2L\); **all harmonics**. nth overtone = (n + 1)f₀.
- Open pipe, 3rd overtone (4th harmonic): **4 nodes and 5 antinodes**.
- An open pipe of the same length gives a fundamental **twice** that of a closed pipe.
- **Distance between two neighbouring nodes (or antinodes) = λ/2**; node to the next antinode = λ/4.

## ⚡ Resonance tube (closed at one end)
- **First resonance: \(L_{1} + e = \lambda /4\); second: \(L_{2} + e = 3\lambda /4\) → \(\lambda = 2(L_{2} - L_{1})\), \(e = (L_{2} - 3L_{1})/2\)** (end correction).
- **Speed: \(v = 4f(L_{1} + e) = 2f(L_{2} - L_{1})\).**
- ⚡ 340 Hz fork, v = 340 m/s → λ = 1 m → first resonance at a column of about **25 cm**, second at **75 cm**.
- The sound gets louder at resonance because the air column's natural frequency **equals** the fork's frequency.
- Higher-frequency forks resonate with **shorter** air columns.
"""

S['Sources of light'] = r"""
## ⚡ Luminous or non-luminous
- **Luminous objects produce their own light:** the sun, stars, a candle flame, a lit bulb, a firefly.
- **Non-luminous objects** don't make light; we see them because they **reflect light** into our eyes: the **moon**, planets, a book, a mirror.
- ⚡ "Which is not self-luminous?" → **the moon**.

## ⚡ Natural or artificial
- **Natural:** the sun, the stars, lightning, fireflies. (The moon only reflects sunlight.)
- **Artificial:** bulbs, street lights, candles, lamps, torches.

## ⚡ Incandescent sources
- **Incandescent** = gives light because it is **very hot**: a filament (tungsten) bulb, a candle flame, the sun, a hot iron.
- Fluorescent tubes and LEDs are **not** incandescent.
"""

S['Propagation of light'] = r"""
## ⚡ Light travels in straight lines (rectilinear propagation)
- Evidence: **shadows, eclipses, the pinhole camera**, a beam through dust. The path light takes is a **ray**; many rays a **beam**.
- **All electromagnetic waves travel at the same speed in a vacuum** (3 × 10⁸ m/s). ⚡ UV of 400 nm → f = 3 × 10⁸ ÷ 4 × 10⁻⁷ = **7.5 × 10¹⁴ Hz**.
- The **frequency (wavelength)** of light decides its **colour**.

## ⚡ Pinhole camera
- Image is **real and inverted**. **Magnification = image height ÷ object height = image distance ÷ object distance.**
- ⚡ JAMB 2013: Man 1.5 m tall, 3 m away, camera 0.1 m long → image = 1.5 × 0.1/3 = **5 cm**.
- ⚡ 4 cm object gives a 2 cm image in a 6 cm camera → object is **12 cm** away.
- ⚡ 12 cm camera, object 60 cm away → image is **⅕** of the object's height.
- **Smaller hole → sharper but dimmer. Bigger hole → brighter but blurred.** Several holes → several images.

## ⚡ Shadows and eclipses
- A point source gives a sharp **umbra**; an extended source gives an umbra plus a **penumbra**.
- **Solar eclipse:** the **moon** is between the sun and the earth. **Lunar eclipse:** the **earth** is between the sun and the moon.
- **Annular eclipse:** the moon is far enough away to look **smaller than the sun**, leaving a bright ring.
- An observer in the umbra sees a **total** eclipse; in the penumbra a **partial** one.
- Eclipses are explained by straight-line travel of light and the **relative motion of the earth, sun and moon**.
- An upright object casts **no shadow** when the sun is **directly overhead**.
"""

S['Reflection of light'] = r"""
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
- Number of images between two mirrors at θ: **\(n = 360/\theta - 1\)**. ⚡ 60° → **5**; 90° → **3**; n = 7 → θ = 360/8 = **45°**. Parallel mirrors (0°) → infinitely many.
- **Smallest mirror to see your whole height = half your height.**
- Plane mirror image: virtual, upright, same size, same distance behind, **laterally inverted** (left–right swapped). It is never real and never magnified.

## ⚡ Curved mirrors: the numbers
- **\(f = r/2\).** ⚡ r = 36 cm → f = 18 cm; r = 20 cm → f = 10 cm; r = 1 m → f = 0.5 m.
- **\(1/f = 1/u + 1/v\); m = v/u = image height ÷ object height.** (Real is positive: a convex mirror has a negative f and a virtual image a negative v.)
- **Object at C (u = 2f) → image at C, real, inverted, same size, m = 1.** ⚡ u = 20 cm, f = 10 cm → m = **1**, a 2.5 cm object gives a **2.5 cm** image. ⚡ u = 1 m, r = 4 m (f = 2 m): the object is inside F → v = −2 m, virtual, **m = 2**.
- **Real image the same size as the object → put the object at C (u = r).** ⚡ r = 36 cm → **36 cm**.
- ⚡ u = 15 cm, f = 10 cm → v = 30 cm, **m = 2**.
- ⚡ u = 10 cm, f = 5 cm → \(u = 2f\) → the image is at **10 cm**, real, inverted, same size.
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

S['Refraction'] = r"""
## ⚡ Refractive index: four ways
- **n = sin i / sin r = c/v = λ_air/λ_medium = real depth ÷ apparent depth = 1/sin C.**
- **Going into a denser medium: speed and wavelength fall, frequency stays the same**, and the ray bends **towards** the normal (r < i). ⚡ Air into water at 30° → refracted at less than 30°.
- ⚡ 6.0 × 10¹⁴ Hz in air → still **6.0 × 10¹⁴ Hz** in glass. ⚡ 589 nm into quartz → f = c/λ = 3 × 10⁸ ÷ 589 × 10⁻⁹ ≈ **5.1 × 10¹⁴ Hz** (unchanged).
- **Wavelength in a medium = λ ÷ n.** ⚡ 5.9 × 10⁻⁷ m into n = 1.54 → **3.83 × 10⁻⁷ m**.
- **Speed in a medium = c ÷ n.** ⚡ Glass n = 1.5 → **2 × 10⁸ m/s**.
- **From medium 1 to medium 2: \(_{1}n_{2} = n_{2} \div n_{1}\); \(n_{1} \sin \theta_{1} = n_{2} \sin \theta_{2}\).** ⚡ Glass 3/2 and water 4/3 → water-to-glass index = (3/2) ÷ (4/3) = **9/8 = 1.125**.
- Normal incidence (i = 0) → the ray goes straight through, **undeviated**.
- A ray meeting the surface at 50° to the surface has **i = 40°** (measure from the normal).
- Yellow has a bigger n than red in glass because **yellow travels more slowly** in glass.

## ⚡ Real and apparent depth
- **Apparent depth = real depth ÷ n. Shift (how much it seems raised) = t(1 − 1/n).**
- ⚡ Pool looks 1.00 m deep, n = 4/3 → real depth **1.33 m**.
- ⚡ Glass block 3.0 cm, n = 1.5 → the object seems raised by 3(1 − 2/3) = **1.0 cm**. ⚡ 18.0 cm block → the microscope is raised **6.0 cm**.
- ⚡ Submarine rises from 80 m to 60 m (n = 4/3) → apparent depth 60 m → 45 m: a change of **15 m**.
- Coin under glass of thickness t → appears at **t/μ** below the top.
- A fish (or a coin in a well) looks **nearer the surface** than it is, because of refraction.

## ⚡ Critical angle and total internal reflection
- **\(\sin C = 1/n\).** n = 2 → **30°**; n = √2 → **45°**; n = 1.5 → **41.8°**; water 4/3 → **48.6°**; diamond 2.42 → **≈ 24°**.
- ⚡ C = 34° → n = 1/sin 34° ≈ **1.79**.
- **TIR needs both:** light going from the **denser** to the **less dense** medium, **and** i > C. It never happens going from air into glass or water.
- At i = C the refracted ray **grazes** along the surface (r = 90°).
- **Uses:** prisms in periscopes and binoculars (light meets the inner face at 45° > 42°), optical fibres, diamonds sparkle, **mirage** (hot air near the road is less dense, so light from the sky is totally internally reflected and looks like water).

## ⚡ Glass block
- The ray leaves a parallel-sided block **parallel to the incident ray**, shifted sideways (lateral displacement); a thicker block or a bigger angle gives a bigger shift.
"""

S['Glass prism and lenses'] = r"""
## ⚡ Prisms
- **Minimum deviation:** n = sin((A + D)/2) ÷ sin(A/2). For a 60° prism: **\(\sin ((60 + D)/2) = n/2\)**.
- ⚡ n = 1.5 → \(\sin ((60 + D)/2) = 0.75\) → (60 + D)/2 = 49° → **D = 38°**. ⚡ n = 1.4 → 0.7 → 44.4° → **D ≈ 29°**.
- Minimum deviation happens when the ray passes through **symmetrically** (angle of incidence = angle of emergence; inside an equilateral prism the ray runs **parallel to the base**).
- A prism bends light **towards its base**. **Angular dispersion** depends on the **material** (how n differs between colours) and the prism's angle; violet is deviated most, red least.

## ⚡ Lens formula: 1/f = 1/u + 1/v, m = v/u (real is positive)
- Convex (converging) f is **+**; concave (diverging) f is **−**; a virtual image has a **−** v.
- ⚡ f = 20 cm camera, object 100 cm → v = **25 cm** from the film. ⚡ Object at **2f** → image at **2f**, same size.
- ⚡ 3.0 cm object 60 cm from f = 20 cm → v = 30 cm, m = 0.5 → **1.5 cm** image.
- ⚡ WAEC 2008: Object 20 cm from the lens, screen 80 cm from the object → v = 60 cm → 1/f = 1/20 + 1/60 → **f = 15 cm**.
- **Real image n times bigger: \(v = nu\), \(so u = f(n + 1)/n\).** ⚡ f = 15 cm, 3 × → u = **20 cm**, v = 60 cm. ⚡ f = 10 cm, 2 × → u = 15 cm, v = **30 cm**.
- **Virtual (upright) image n times bigger: \(v = -nu\), \(so u = f(n - 1)/n\).** ⚡ f = 15 cm, 3 × → u = **10 cm**. ⚡ f = 20 cm, 2 × → u = **10 cm**. ⚡ f = 12 cm, 3 × → u = 8 cm, v = −24 cm → object and image **16 cm** apart (same side).
- ⚡ Object 10 cm from f = 15 cm → v = −30 cm, **m = 3** (virtual). ⚡ Virtual image 3 × with u = 10 cm → **f = 15 cm**.
- **Magnifier:** ⚡ image 5 × the size at 20 cm (virtual) → u = 20/5 = **4 cm**.
- **Projector:** m = image size ÷ slide size, u = v/m. ⚡ 3 m picture from a 7.62 cm slide on a screen 10 m away → m ≈ 39.4 → u ≈ 25.4 cm → **f ≈ 24.8 cm**.
- **Graph of 1/v against 1/u:** a straight line whose intercepts on both axes are **1/f**.

## ⚡ Images
- **Converging lens:** beyond 2F → smaller, real, inverted (camera); at 2F → same size; between F and 2F → bigger, real (projector); at F → at infinity; **inside F → virtual, upright, magnified** (magnifying glass).
- **Diverging lens:** always **virtual, upright, diminished**, between F and the lens. ⚡ u = 4 cm, f = 12 cm → v = −3 cm, m = 0.75. A concave lens **cannot** give a real image of a real object.
- A ray through the **optical centre** goes straight on, **undeviated**.
- Power **P = 1/f (m)**; lenses in contact add their powers.
"""

S['Optical instruments'] = r"""
## ⚡ Power of a lens
- **P = 1/f with f in metres (dioptres).** Converging = +, diverging = −. ⚡ f = 5 cm → **+20 D**. ⚡ +2.5 D → f = **40 cm**.

## ⚡ Sight defects
- **Short sight (myopia):** sees near, not far; the eyeball is too long, so the image forms **in front of** the retina → **concave (diverging) lens with f = −(far point)**. ⚡ Far point 95 cm → concave lens, **f = 95 cm**.
- **Long sight (hypermetropia):** sees far, not near; image **behind** the retina → **convex (converging) lens**. **1/f = 1/25 − 1/(near point)** (cm).
- ⚡ Near point 75 cm → 1/f = 1/25 − 1/75 = 2/75 → **f = 37.5 cm**, convex. ⚡ Near point 100 cm → 1/f = 1/25 − 1/100 → **f ≈ 33.3 cm**, convex.
- **Working back from the glasses:** ⚡ convex f = 30 cm corrects to 25 cm → 1/d = 1/25 − 1/30 = 1/150 → his near point is **150 cm**.
- **Presbyopia:** the lens hardens and the ciliary muscles weaken with **old age**, so the eye loses its **accommodation** → bifocal or convex reading lenses.
- **Astigmatism:** an uneven cornea → **cylindrical** lens.

## ⚡ The eye and the camera
- **Accommodation** = the eye's power to focus near and far objects by changing the **focal length** of its lens, using the **ciliary muscles**.
- **Iris** controls how much light enters (like the camera's **diaphragm**); the **pupil** is the hole (the aperture). **Retina** = the film/sensor. **Sclera** = the tough white outer coat. **Cornea** does most of the bending. **Choroid** is black (like the camera's black inside).
- **Difference:** the eye focuses by **changing the lens shape (f)**; a camera by **moving the lens** (changing the image distance). Both give a real, inverted, diminished image.

## ⚡ Microscopes and magnifiers
- **Simple microscope (magnifying glass):** object **between F and the lens** → image **virtual, upright, magnified**, at the near point (25 cm) in normal use. ⚡ f = 15 cm → it magnifies when **u < 15 cm**. **\(M = 1 + D/f\)** (D = 25 cm).
- For viewing **small nearby** objects → a microscope; the **compound microscope** has a short-f objective and a short-f eyepiece, **M = M_o × M_e**.

## ⚡ Telescopes and projectors
- **Astronomical telescope in normal adjustment: final image at infinity; M = f_o/f_e; length = f_o + f_e.** ⚡ f_o = 3.5 m, f_e = 5 cm → **M = 70**.
- **Galilean / terrestrial telescopes** give an upright image; prism binoculars use total internal reflection.
- **Projector:** the slide sits **just beyond F** (between f and 2f), **upside down**, giving a large, real image on the screen. **Magnification = v/u.** ⚡ Image 24 × the slide → \(v = 24u\); the screen distance is v, so u = v/24, then f from 1/f = 1/u + 1/v (f = v/25).
- **Camera:** object beyond 2F → real, inverted, diminished image on the film.
"""

S['Dispersion of light and colours'] = r"""
## ⚡ Dispersion
- **White light is a mixture of colours: ROYGBIV** (red, orange, yellow, green, blue, indigo, violet). A prism separates them (dispersion).
- **Why:** each colour travels at a **different speed in glass**, so each has a different refractive index. **Red** is fastest in glass (lowest n) → deviated **least**; **violet** slowest (highest n) → deviated **most**. Deviation increases **red → violet**.
- **Red has the lowest frequency (longest wavelength); violet the highest frequency (shortest wavelength).**
- **Pure spectrum (no overlapping colours):** source → narrow **slit** → **converging lens** → **prism at minimum deviation** → **converging lens** → screen. (A spectrometer does this.)
- **Rainbow:** sunlight in raindrops is **refracted, dispersed and totally internally reflected**. Primary bow: **one** reflection inside each drop (red outside); secondary bow: **two** reflections (colours reversed, fainter).
- **Chromatic aberration** (coloured fringes from a lens) is cured by an **achromatic doublet**: a convex crown-glass lens with a concave flint-glass lens.

## ⚡ Adding coloured lights
- **Primary colours of light: red, green, blue.** Red + green = **yellow**; red + blue = **magenta**; green + blue = **cyan**; all three = **white**.
- **Complementary colours** add together to give **white**: yellow + blue, magenta + green, cyan + red.

## ⚡ Colours of objects and filters
- An object **reflects its own colour and absorbs the rest**. A green leaf reflects green and absorbs the other colours.
- **Magenta (red + blue) absorbs green.** Yellow (red + green) absorbs blue. Cyan absorbs red.
- **A filter lets through only its own colour(s).**
- ⚡ A yellow card seen through blue glass → **black** (the card reflects red and green; the blue glass passes only blue).
- ⚡ A red object in green light → **black**; a white object in red light → **red**; a blue object in white light seen through a blue filter → **blue**.
"""

S['Electromagnetic spectrum'] = r"""
## ⚡ The order
- **Increasing wavelength (decreasing frequency): gamma rays → X-rays → ultraviolet → visible (violet … red) → infrared → microwaves → radio waves.**
- **Gamma rays** have the **shortest wavelength, highest frequency and most energy**; **radio waves** the longest wavelength.
- Every part travels at **3 × 10⁸ m/s in a vacuum**, carries no charge, needs no medium and is **transverse**. **Sound, ultrasound and cathode rays (electrons) are not** in the spectrum.
- Placing a band from its wavelength: visible 400–700 nm; infrared 10⁻⁶–10⁻³ m (longer); gamma rays well below 10⁻¹¹ m.

## ⚡ Uses and detectors
- **Radio:** broadcasting. **Microwaves:** radar, cooking, **satellite communication** and mobile phones.
- **Infrared:** detected by its **heating effect** (thermometer with a blackened bulb, thermopile); used in remote controls, night vision, heat treatment. It is invisible and called heat radiation; its frequency is **lower** than visible light.
- **Visible:** sight, photography. **Ultraviolet:** sun-tanning, sterilising, detected by fluorescence; it causes skin cancer.
- **X-rays:** pictures of bones, crystal structure, security scans. They penetrate matter, blacken photographic film, ionise gases and are **not deflected** by electric or magnetic fields.
- **Gamma rays:** killing cancer cells, sterilising instruments.
"""

S['Electrostatics'] = r"""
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

## ⚡ Field: \(E = F/q = kQ/r^{2} = V/d\)
- ⚡ 4 N on 0.2 C → E = **20 N/C**. ⚡ 40 N on 1.0 × 10⁻⁵ C → **4 × 10⁶ N/C**.
- ⚡ \(F = qE\): 1.6 × 10⁻¹⁰ C in 2.0 × 10⁵ N/C → **3.2 × 10⁻⁵ N**; 1.6 × 10⁻⁸ C in 5 × 10⁵ N/C → **8 × 10⁻³ N**.
- **Between plates: \(E = V/d\).** ⚡ 6.5 V across 35 cm → 6.5 ÷ 0.35 ≈ **18.6 V/m**. ⚡ 600 V across 8.0 × 10⁻³ m → **7.5 × 10⁴ V/m**.
- **E ∝ Q at the same point.** ⚡ 50 µC gives 360 N/C → 120 µC gives 360 × 120/50 = **864 N/C**.
- **Acceleration of a charge: \(a = qE/m\).** ⚡ An electron in 1200 V/m: 1.6 × 10⁻¹⁹ × 1200 ÷ 9.1 × 10⁻³¹ ≈ **2.1 × 10¹⁴ m/s²**.
- Field lines go from **+ to −**. Lines leaving both charges and bending apart → **like charges**; lines joining them → **unlike**.

## ⚡ Potential: \(V = W/q = kQ/r = Q/(4\pi \varepsilon_{0}r)\)
- ⚡ 8 × 10⁻² J moves 100 µC → V = 0.08 ÷ 10⁻⁴ = **800 V**.
- **Electron accelerated through V gains KE = eV.** ⚡ 40 kV → 1.6 × 10⁻¹⁹ × 4 × 10⁴ = **6.4 × 10⁻¹⁵ J**. ⚡ KE 4.8 × 10⁻¹⁷ J → V = **300 V**.
- **Speed: v = √(2eV/m).** ⚡ 70 kV → √(2 × 1.6 × 10⁻¹⁹ × 7 × 10⁴ ÷ 9.1 × 10⁻³¹) ≈ **1.6 × 10⁸ m/s**.
- Potential is a **scalar** (add with signs); field is a **vector**. Potential falls as 1/r, field as 1/r².
"""

S['Capacitors'] = r"""
## ⚡ \(Q = CV\)
- ⚡ 2.0 µF on a 5 V battery → **10 µC**. ⚡ Two 2 µF in parallel at 120 V → each has **240 µC**.
- ⚡ WAEC 2005: 0.4 µF and 0.5 µF in parallel at 50 V → 0.9 µF × 50 = **45 µC** in total.
- A capacitor = **two conductors with equal and opposite charges separated by a dielectric**. A d.c. current cannot pass because the **dielectric is an insulator** (current flows only while it charges).

## ⚡ Combinations (the opposite of resistors)
- **Parallel: \(C = C_{1} + C_{2} +\) …** (same p.d.; charges add). **Series: \(1/C = 1/C_{1} + 1/C_{2} +\) …** (same charge on each; p.d.s add).
- **Two in series: C₁C₂/(C₁ + C₂).** n equal ones in series: C/n. ⚡ Three 1.5 µF → **0.5 µF**; three 18 µF → **6 µF**.
- **Smallest total = all in series; largest = all in parallel.** ⚡ 0.3, 0.5 and 0.2 µF in series → 1/C = 10.33 → **≈ 0.097 µF**.
- **Series charge:** ⚡ 3 µF and 6 µF in series on 400 V → C = 2 µF → **Q = 800 µC** on each.
- **Series p.d. splits in inverse ratio to C:** the **smaller** capacitor takes the **bigger** p.d. (3 µF takes 267 V, 6 µF takes 133 V above).

## ⚡ The parallel-plate capacitor: \(C = \varepsilon A/d\)
- **\(C \propto A\), \(C \propto \varepsilon\), \(C \propto 1/d\).** It increases if the plates come **closer**, the **overlap area** grows, or a **dielectric** is put in.
- **Dielectric constant = C with dielectric ÷ C in air.** ⚡ 20 µF → 60 µF → **3**.
- ⚡ Circular plates, r = 6 cm, d = 0.12 cm → \(A = \pi \times 0.06^{2} \approx 0.0113 m^{2}\) → C = 8.85 × 10⁻¹² × 0.0113 ÷ 0.0012 ≈ **8.3 × 10⁻¹¹ F**.
- ⚡ Plate gap from C: d = εA/C. 10 cm² (10⁻³ m²), 10⁻² µF (10⁻⁸ F), ε = 9 × 10⁻¹² → d = **9 × 10⁻⁷ m**.
- A **variable** capacitor (radio tuning) changes the **overlapping area** of its plates.
- A **mica** capacitor has **mica** as its dielectric. Solid dielectrics raise C, keep the plates apart and resist breakdown; they do **not** make the capacitor conduct.

## ⚡ Energy: W = ½CV² = ½QV = Q²/2C
- ⚡ 8 µF at 100 V → ½ × 8 × 10⁻⁶ × 10⁴ = **0.04 J**. ⚡ 20 µF at 40 V → **0.016 J**.
- ⚡ 0.2 J from a 110 V supply → C = 2W/V² = 0.4 ÷ 12 100 ≈ **33 µF**.
"""

S['Electric cells'] = r"""
## ⚡ Combining cells
- **Series: e.m.f.s add, internal resistances add** (a reversed cell **subtracts** its e.m.f.).
- **n identical cells in parallel: e.m.f. = one cell's E; internal resistance = r/n.**
- ⚡ Three 1.5 V, 1.0 Ω cells in parallel → **1.5 V, ⅓ Ω**. ⚡ Four 1.5 V, 4 Ω cells in parallel → **1.5 V, 1 Ω**.
- ⚡ Three 1.0 V, 2 Ω cells in parallel across 3 Ω → E = 1.0 V, r = ⅔ Ω → I = 1 ÷ 3.67 ≈ **0.27 A**.
- **\(I = E/(R + r)\); terminal p.d. V = IR = E − Ir.** ⚡ r = 1 Ω with R = 3 Ω → V = **¾E**, and the cell's efficiency is **75 %**.

## ⚡ Primary cells
- **Simple cell:** copper (+) and zinc (−) in dilute sulphuric acid. Its energy is stored as **chemical energy**.
- **Defects:** **polarisation** = hydrogen bubbles on the **copper** plate (they raise the internal resistance and set up a back e.m.f., so the current falls; cured by a depolariser like MnO₂ or potassium dichromate). **Local action** = impurities in the zinc eating it away (cured by amalgamating it with mercury).
- **Leclanché cell:** zinc and carbon rod, electrolyte **ammonium chloride**, depolariser manganese(IV) oxide. The dry cell uses ammonium chloride paste.
- **The e.m.f. depends on the materials of the plates and the electrolyte**, not on the size of the plates or how far apart they are.
- A good cell has a **high e.m.f. and a low internal resistance**, and does not polarise.

## ⚡ Secondary cells (accumulators)
- **Lead–acid:** plates of **lead (−) and lead(IV) oxide (+)** in **dilute sulphuric acid**; about 2 V per cell; its electrolyte's relative density shows the charge.
- **Nickel–iron (NiFe, alkaline):** electrolyte **potassium hydroxide**; about 1.2 V; tougher and lighter, but lower e.m.f.
- Capacity is measured in **ampere-hours**: ⚡ a 40 Ah battery gives 2 A for **20 h**.
"""

S['Current electricity'] = r"""
## ⚡ Charge and electrons
- **\(Q = It\)** (I in A, t in s). ⚡ 100 mA for 2 min = 0.1 × 120 = **12 C**.
- Number of electrons = Q ÷ 1.6 × 10⁻¹⁹. ⚡ 16 mA for 1 s → 0.016 ÷ 1.6 × 10⁻¹⁹ = **1 × 10¹⁷**.
- **Ratio questions:** I = V/R. R halved and V tripled → I × 3 ÷ ½ = **6 times**.

## ⚡ Resistors fast
- Series: add. Two in parallel: **product ÷ sum**. ⚡ 6 Ω ∥ 3 Ω = **2 Ω**. n equal resistors R in parallel → **R/n** (three 3 Ω → 1 Ω).
- Parallel: **\(1/R = 1/R_{1} + 1/R_{2} +\) …**, always less than the smallest. ⚡ 2, 4 and 12 Ω → 1/R = 6/12 + 3/12 + 1/12 = 10/12 → **1.2 Ω**; on 12 V, I = **10 A**.
- **What to add to get a smaller total:** a resistor X in **parallel**, with 1/X = 1/R_new − 1/R_old. ⚡ 200 Ω → 40 Ω: 1/X = 1/40 − 1/200 = 4/200 → **50 Ω in parallel**. 200 → 120 Ω needs **300 Ω in parallel**.
- **Current divides inversely:** in 6 Ω ∥ 3 Ω the 3 Ω takes ⅔. The p.d. is the same across parallel branches.

## ⚡ e.m.f. and internal resistance
- **\(E = I(R + r)\)**; terminal p.d. **\(V = E - Ir = IR\)**; lost volts = Ir.
- **Open-circuit reading = E.** ⚡ 3.0 V open, 2.6 V with load R → lost volts 0.4 V; **\(r = R \times (E - V) \div V\)**.
- **Efficiency = V ÷ E = R ÷ (R + r).** ⚡ r = 2 Ω, 75% → \(R \div (R + 2) = 0.75\) → **R = 6 Ω**.
- **Two readings, one unknown:** write E = I(R + x) twice and equate. ⚡ 5 A with 8 Ω, 7 A with 5 Ω: \(5(8 + x) = 7(5 + x)\) → **x = 2.5 Ω**. ⚡ 3 A with 5 Ω, 6 A with 2 Ω → \(15 + 3x = 12 + 6x\) → **x = 1 Ω**.
- ⚡ A cell gives 0.4 A through 4 Ω and 0.2 A through 10 Ω: \(0.4(4 + r) = 0.2(10 + r)\) → **r = 2 Ω** (E = 2.4 V).
- ⚡ 1.5 V, r = 1 Ω, with 2 Ω and 3 Ω in series: I = 1.5 ÷ 6 = **0.25 A**.

## ⚡ Cells together
- **n identical cells in series:** e.m.f. nE, internal resistance nr.
- **n identical cells in parallel:** e.m.f. **E (unchanged)**, internal resistance **r/n**.
- ⚡ Two 1.5 V, 1 Ω cells in parallel with 2 Ω: I = 1.5 ÷ (2 + 0.5) = **0.6 A**. ⚡ JAMB 1990: Three 1.5 V, 1 Ω cells in parallel with 2.67 Ω: I = 1.5 ÷ (2.67 + 0.33) = **0.5 A**.
- Cells facing opposite ways in series: e.m.f.s subtract.

## ⚡ Resistivity and conductivity
- **\(R = \rho L \div A\) → \(\rho = RA \div L\), \(A = \rho L \div R\), \(L = RA \div \rho\).** Convert cm² → m² (× 10⁻⁴) and mm² → m² (× 10⁻⁶).
- ⚡ 10 Ω, 100 cm, 0.005 cm² → ρ = 10 × 5 × 10⁻⁷ ÷ 1 = **5 × 10⁻⁶ Ω m**. ⚡ 15 m, ρ = 1.8 × 10⁻⁶ Ω m, R = 0.27 Ω → A = **1 × 10⁻⁴ m²**.
- **Conductivity σ = 1/ρ = L ÷ (RA)** (S/m). ⚡ 10 Ω, 5 m, 4.0 × 10⁻³ m² → σ = 5 ÷ 0.04 = **125 S/m**. ⚡ 0.1 Ω, 1.0 m, 2.0 × 10⁻⁷ m² → **5 × 10⁷ S/m**.
- Stretched to n × the length (same volume) → **n² × R**. Recast into another shape → R changes, **ρ does not** (it belongs to the material and the temperature).

## ⚡ Bridges and potentiometers
- **Metre bridge:** R_left ÷ R_right = l ÷ (100 − l), l measured from the left. ⚡ 4 Ω on the left, balance at 40 cm → R = 4 × 60 ÷ 40 = **6 Ω**.
- **Wheatstone bridge (null galvanometer):** \(P/Q = R/S\); no current flows through G.
- **Potentiometer:** \(E_{1} \div E_{2} = l_{1} \div l_{2}\). ⚡ 3.06 V at 75 cm → 2.295 V balances at 75 × 2.295 ÷ 3.06 = **56.25 cm**.
- With a potential gradient k (V/cm): **\(E = k \times l\)**. ⚡ 0.02 V/cm × 75 cm = **1.5 V**.
- Shunt for an ammeter (low, in parallel): S = IgRg ÷ (I − Ig). Multiplier for a voltmeter (high, in series): \(R = V/Ig - Rg\).

## ⚡ Fuse resistance and house circuits
- \(R = V/I\). ⚡ 3 A fuse on 12 V → **4 Ω**.
- Lamps at home are in **parallel**: each gets the full mains voltage and works on its own.
"""

S['Electrical energy and power'] = r"""
## ⚡ Power three ways
- **\(P = IV = I^{2}R = V^{2}/R\).** Pick the one with the two quantities you know.
- **Resistance of an appliance = V² ÷ P.** ⚡ 240 V, 60 W → **960 Ω**; 240 V, 40 W → **1440 Ω**; 1000 W, 230 V → **52.9 Ω**.
- **Current = P ÷ V.** ⚡ 500 W on 220 V → **2.27 A**. ⚡ Three 100 W lamps in parallel on 250 V → 300 ÷ 250 = **1.2 A**.
- **Current from P and R: \(I = \sqrt{P/R}\).** ⚡ 1500 W, 375 Ω → **2 A**. 1000 W, 250 V → I = 4 A, R = **62.5 Ω**.
- ⚡ 50 Ω heater drawing 4 A → P = I²R = **800 W**. 12 V across 6 Ω for 10 min → P = 24 W, heat = **14 400 J**.
- **Same appliance on half the voltage** → quarter of the power (P ∝ V²).
- **Heat rate against current:** H ∝ I² (a parabola through the origin).

## ⚡ Ratios between resistors
- **Parallel (same V): \(P \propto 1/R\).** ⚡ 6 Ω and 3 Ω in parallel → **1 : 2**.
- **Series (same I): \(P \propto R\).** ⚡ 6 Ω and 3 Ω in series → **2 : 1**. The lower-watt bulb is brighter in series.

## ⚡ Cost
- **Cost = kW × hours × rate.** Change W to kW (÷ 1000) and days to hours (× 24).
- ⚡ 200 W fridge for 20 days at 5 k/kWh: \(0.2 \times 480 = 96 kWh\) → **\(480 k = N4.80\)**.
- ⚡ WAEC 2005: 40 W lamp for 72 h at N2.50 → 2.88 kWh → **N7.20**. ⚡ 100 W for 5 h at N5 → **N2.50**.
- **Many appliances:** add the powers first. ⚡ Five 60 W + four 100 W = 700 W for 20 h at N10 → 14 kWh → **N140**. Five 50 W + four 100 W for 10 h at 2 k → **13 k**.
- **1 kWh = 3.6 × 10⁶ J.** The house meter counts **kWh**.

## ⚡ Heating water
- **\(IVt = mc\Delta \theta\)** (c = 4200 J kg⁻¹ K⁻¹). Solve for whichever is missing.
- **Time:** \(t = mc\Delta \theta \div P\). ⚡ 4 kg from 30 °C to 65 °C on 5 A, 240 V: 4 × 4200 × 35 ÷ 1200 = **490 s**. ⚡ 750 W heater, 1 kg, 20 → 50 °C → **168 s**.
- **Power:** \(P = mc\Delta \theta \div t\). ⚡ 10 kg warmed 15 K in 10 min → 630 000 ÷ 600 = **1050 W**.
- **Temperature rise:** \(\Delta \theta = IVt \div mc\). ⚡ 3.5 A, 200 V, 2 min, 2 kg → 84 000 ÷ 8400 = **10 °C**.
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

S['Conduction of electricity through liquids'] = r"""
## ⚡ Electrolytes
- **Electrolytes** (conduct, and are decomposed): solutions of acids, bases and salts (salt water, dilute H₂SO₄, CuSO₄ solution), molten salts. **Non-electrolytes:** distilled water, paraffin, alcohol, sugar solution, oil.
- In a liquid the current is carried by **ions**; in a metal, by electrons. Positive ions go to the **cathode** (−), negative ions to the **anode** (+).
- **Electrolysis** is studied with a **voltameter** (two electrodes in an electrolyte).

## ⚡ Faraday's first law: \(m = zIt = zQ\)
- ⚡ z = 1.3 × 10⁻⁷ kg/C, Q = 2.0 × 10⁴ C → **2.6 × 10⁻³ kg**.
- ⚡ Platinum, z = 5.0 × 10⁻⁷ kg/C: 1.0 kg at 100 A → t = 1 ÷ (5 × 10⁻⁷ × 100) = **2 × 10⁴ s**.
- ⚡ Silver (z ≈ 1.12 × 10⁻⁶ kg/C), 0.8 A for 25 min (1200 C) → **≈ 1.34 g**.
- ⚡ Copper (z ≈ 3.3 × 10⁻⁷ kg/C), 4 A for 2 h (28 800 C) → **≈ 9.5 g**.
- **z from an experiment:** \(z = m \div (It)\). ⚡ Cathode 5.00 g → 5.01 g with 5 A for 50 s → z = 0.01 g ÷ 250 C = **4 × 10⁻⁵ g/C** (4 × 10⁻⁸ kg/C). ⚡ 1.8 g in 3 h at 2.5 A → z = 1.8 ÷ 27 000 ≈ **6.7 × 10⁻⁵ g/C**.
- **Current from the mass (calibrating an ammeter):** \(I = m \div (zt)\); compare with the meter reading.
- **Mass ∝ It:** ⚡ 2.0 g with 0.5 A for 3 h → double the current for the same time gives **4.0 g**.
- A graph of mass against time at steady current is a **straight line through the origin**.

## ⚡ Faraday's second law
- **The same charge deposits masses in proportion to the chemical equivalents** (relative atomic mass ÷ valency). Ag: 108/1 = 108; Cu: 63.5/2 = 31.75.
- ⚡ Silver and copper voltameters in series: 34.28 g of silver → copper = 34.28 × 31.75/108 ≈ **10.1 g**.
- ⚡ JAMB 2025: 0.2 g of copper and 1.2 g of silver in series → their chemical equivalents are in the ratio 1 : 6.

## ⚡ Uses
- **Electroplating metal X with metal Y:** X is the **cathode**, Y is the **anode**, and the electrolyte is a **salt of Y**.
- Also: refining copper, extracting aluminium and sodium, anodising, making chlorine and hydrogen.
"""

S['Gases'] = r"""
## ⚡ When gases conduct
- At normal pressure a gas is an **insulator**. It conducts at **low pressure** with a **high p.d.** across it (in a discharge tube), or when it is **ionised** (by flames, X-rays, radioactivity).
- ⚡ "I. Low pressure, II. High pressure, III. High p.d., IV. Low p.d." → the true combination is **low pressure and high p.d.**
- Pumping most of the gas out of a discharge tube lets electricity pass at **low pressure**.

## ⚡ The discharge tube as the pressure falls
- First **sparks/streamers**, then a glow fills the tube (colour depends on the gas: **neon gives red**, sodium yellow, mercury blue-green), then dark spaces appear and the glow breaks into bands.
- At **very low pressure** the glow disappears, and the glass opposite the cathode **fluoresces (green glow)** — hit by **cathode rays**.
- **Cathode rays = a stream of fast electrons** from the cathode. They travel in straight lines, carry negative charge, are deflected by electric and magnetic fields, make some substances glow, and produce **X-rays** when stopped by a metal target.
- **Cold-cathode emission** at low pressure (from positive-ion bombardment) vs **thermionic emission** (from a heated cathode).

## ⚡ Uses
- **Fluorescent tubes, neon signs, sodium and mercury street lamps**, cathode-ray tubes and X-ray tubes. Lightning is a natural discharge.
"""

S['Magnets and magnetic fields'] = r"""
## ⚡ Facts that settle questions
- **Only repulsion proves that a bar is a magnet** (attraction happens with any iron too).
- A freely suspended magnet settles **roughly north–south**, in the **magnetic meridian**.
- **Breaking a magnet gives smaller complete magnets**, each with its own N and S; the two faces at a break are **opposite** poles.
- **Ferromagnetic** materials (iron, nickel, cobalt and their alloys) are strongly attracted and can be magnetised. **Ferrites** are metal oxides: magnetic but very high resistance (used in transformer and radio cores).
- **Soft iron:** magnetised and demagnetised **easily** → electromagnets, relays, transformer cores, keepers. **Steel:** harder to magnetise but **keeps** its magnetism → permanent magnets (a horseshoe magnet is a permanent, artificial magnet).

## ⚡ Making and destroying magnets
- **Making:** stroking (single or divided touch), a **d.c.** solenoid, hammering a bar lying north–south in the earth's field.
- **Stroking rule: the end the stroke finishes at gets the pole opposite to the stroking pole.** ⚡ A south pole stroked from P to Q → **Q is N**. Two south poles stroking outwards from the middle → **both ends N**.
- **Destroying:** heating (red hot), hammering a bar lying east–west, **a.c.** in a solenoid while the bar is pulled out slowly.
- A freshly demagnetised bar is laid **east–west** so the earth's field cannot magnetise it again.
- **Storing:** in pairs, **opposite poles side by side**, with soft-iron **keepers** across the ends: the keepers close the loop and stop self-demagnetisation.
- **Electromagnet:** its polarity is set by the **direction of the current**; its strength rises with **more current, more turns and a soft-iron core**.

## ⚡ Fields
- A field exists where a **magnetic pole (or a moving charge) feels a force**. Lines run **N → S outside** the magnet and never cross.
- Two like poles facing each other → the lines push apart and there is a **neutral point** between them (no resultant field). Unlike poles → lines join straight across.
- **Neutral point of a bar magnet in the earth's field:** N pole pointing north → the neutral points lie **east and west** of the magnet; N pole pointing south → they lie on the **axis**, north and south of it.
- **Straight wire (right-hand grip):** thumb along the current, fingers curl the field. ⚡ Current flowing **up** a vertical wire → seen from above the field goes anticlockwise → at a point due **north** of the wire it points **west**.
- **Solenoid:** like a bar magnet; looking at an end, current **clockwise = S**, **anticlockwise = N**.
- **Flux density B** = flux per unit area (Wb/m² = tesla) = the force per unit current per unit length on a wire at right angles (B = F/IL).

## ⚡ The earth's field
- **Declination:** angle between geographic north and magnetic north. **Dip (inclination):** angle between the field and the **horizontal**.
- **Dip is 0° at the magnetic equator and 90° at the magnetic poles.**
- **True bearing = compass reading + east declination (− west declination).** ⚡ Declination 10° E, compass N40°E → **N50°E**.
- The magnetic north of the earth behaves like a magnet's **south** pole (it attracts the compass's N pole).
"""

S['Force on a current-carrying conductor'] = r"""
## ⚡ The size of the force
- **On a wire: F = BIL sin θ. On a moving charge: \(F = Bqv \sin \theta\).** Biggest at 90°; **zero when the wire or the charge moves parallel to the field**.
- ⚡ 0.5 T, 4 A, 0.2 m at 90° → **0.4 N**.
- ⚡ Alpha particle (q = 2e) at 2 × 10⁵ m/s in 5 T → 2 × 1.6 × 10⁻¹⁹ × 2 × 10⁵ × 5 = **3.2 × 10⁻¹³ N**.
- ⚡ Proton at 1.0 × 10⁶ m/s in 1.0 T feeling 8.0 × 10⁻¹⁴ N → \(\sin \theta = 8 \times 10^{-14} \div 1.6 \times 10^{-13} = 0.5\) → **θ = 30°**.
- **B from the force:** \(B = F \div (qv \sin \theta )\). ⚡ 5 µC at 45° and 3 × 10⁴ m/s → \(B = F \div (5 \times 10^{-6} \times 3 \times 10^{4} \times 0.707)\).
- **Fleming's left-hand rule:** First finger = Field, seCond finger = Current, thuMb = Motion (force).
- The force arises because the conductor's own field **interacts with** the magnet's field.

## ⚡ Charges in fields
- A charge moving **across** a field goes in a **circle**: r = mv/(qB), so **v = qBr/m** (mass spectrometer).
- The magnetic force is always ⟂ to the velocity, so it **changes the direction but not the speed** (no work done).
- **Crossed E and B fields (velocity selector):** the ion goes straight when **\(v = E/B\)**.

## ⚡ Two parallel wires
- **Same direction → attract; opposite directions → repel.**
- The forces on the two wires are **equal and opposite** (Newton's 3rd law) even if the currents differ. ⚡ 3 A and 5 A, 5 × 10⁻⁵ N per metre on X → also **5 × 10⁻⁵ N/m** on Y.

## ⚡ Motors and devices
- **A motor turns electrical energy into mechanical (kinetic) energy.** Parts: coil (armature), magnets, **split-ring commutator**, carbon brushes. (Slip rings belong to an **a.c. generator**, not a d.c. motor.)
- More turning effect: more current, more turns, stronger magnet, bigger coil, soft-iron core.
- Devices using the magnetic effect of a current: electric bell, relay, telephone earpiece, loudspeaker, moving-coil meter, electromagnet, circuit breaker.
- **Relay:** a small current in one circuit switches on a large or dangerous current in another.
- An electromagnet's core is **soft iron** (easily magnetised and demagnetised), not steel.

## ⚡ Meters
- **Moving-coil meter:** works by the force on a current-carrying coil; **d.c. only**, even (linear) scale, very sensitive. **Moving-iron and hot-wire meters** measure both **a.c. and d.c.**
- **More sensitive moving-coil meter:** more turns, stronger magnet, bigger coil area, weaker hairsprings.
- **Ammeter: a small shunt in PARALLEL. S = I_g R_g ÷ (I − I_g).**
- ⚡ 0–10 mA, 30 Ω → 0–10 A: S = 0.01 × 30 ÷ 9.99 ≈ **0.03 Ω** in parallel.
- ⚡ 10 mA, 5 Ω → 1 A: S = 0.05 ÷ 0.99 ≈ **0.0505 Ω**.
- ⚡ A 5 Ω meter with a 0.05 Ω shunt reads (5 + 0.05)/0.05 = **101 ×** its old range.
- **Voltmeter: a large multiplier in SERIES. R = V/I_g − R_g.** ⚡ 10 mA, 5 Ω → 15 V: R = 1500 − 5 = **1495 Ω**.
- An ammeter has a **very low** resistance; a voltmeter a **very high** one. A voltmeter measures the p.d. between two points.
"""

S['Electromagnetic induction'] = r"""
## ⚡ Faraday and Lenz
- **An e.m.f. is induced whenever the magnetic flux linking a circuit changes** (relative motion, or a changing current nearby). A magnet **at rest** beside a coil → **no deflection**.
- **Faraday: \(E = N \Delta \Phi /\Delta t = N A \Delta B/\Delta t\).** ⚡ 500 loops of 20 cm × 20 cm (0.04 m²), B falls from 1.0 T to 0.4 T in t seconds → E = 500 × 0.04 × 0.6 ÷ t = **12/t volts**.
- **Moving wire: \(E = BLv\).**
- **More e.m.f.:** faster motion, more turns, stronger magnet, soft-iron core, bigger coil area.
- **Lenz: the induced current flows so as to oppose the change causing it** → a statement of **conservation of energy**.
- What is generated is an **induced e.m.f.** (a voltage); a current flows only if the circuit is closed.
- **A.c. can induce a voltage** because it gives a **changing** magnetic field; steady d.c. cannot (except when switched on or off).

## ⚡ Generators
- **A generator (dynamo) changes mechanical energy into electrical energy** (motion + a magnetic field).
- **A.c. generator: slip rings. D.c. generator: split-ring commutator.** To turn an a.c. dynamo into a d.c. one (or back), **swap the slip rings for a split ring** (or the other way).
- E.m.f. is greatest when the coil's plane is **parallel** to the field (cutting fastest), zero when it is ⟂ to it.

## ⚡ Transformers: Vs/Vp = Ns/Np = Ip/Is
- ⚡ 240 V, 3000 : 500 turns → **40 V**. ⚡ 300 : 30, 100 V in → **10 V**. ⚡ 240 V → 12 V with 4000 primary turns → **200** secondary turns.
- ⚡ 2.2 kV → 110 V with 25 secondary turns → 25 × 20 = **500** primary turns.
- ⚡ 400 : 200 turns → the secondary current is **twice** the primary current.
- **Ns < Np → step-down** (voltage down, current up). ⚡ WAEC 2020: 50 primary, 20 secondary → a **step-down transformer**.
- **100 % efficient: VpIp = VsIs. Efficiency = VsIs ÷ VpIp × 100 %** (power out ÷ power in).
- **Cutting losses:** **laminated** soft-iron core (eddy currents), **soft iron** (hysteresis), **thick copper** wire (heating, I²R), the secondary wound on the primary (flux leakage).
- A transformer works only on **a.c.** In a radio it **steps the mains voltage down**.

## ⚡ The induction coil
- Works by **mutual induction**: a few primary turns, very many secondary turns, a make-and-break → a very high e.m.f. from a low d.c. supply.
- Its core is a **bundle of soft-iron wires**.
- A **capacitor** across the make-and-break stops sparking (saving the contacts) and makes the break quicker, reducing the back e.m.f.'s effect.
- Uses: car ignition (spark plugs), gas lighters, X-ray and discharge tubes.
"""

S['Inductance'] = r"""
## ⚡ Energy in an inductor: \(E = \tfrac{1}{2}LI^{2}\)
- ⚡ 5 mH with 6 A → ½ × 0.005 × 36 = **0.09 J**. ⚡ 0.2 H with 5 A → **2.5 J**. ⚡ 10 H with 0.2 A → **0.2 J**.
- **Current for a given energy:** \(I = \sqrt{2E/L}\). ⚡ 2.5 J in 3 H → I = √(5/3) ≈ **1.29 A**.
- **Series inductors add:** \(L = L_{1} + L_{2} +\) … ⚡ \(4 H + 8 H = 12 H\); with 10 A → E = ½ × 12 × 100 = **600 J**. ⚡ 5 + 10 + 20 mH = **35 mH**. ⚡ \(5 mH + 15 mH = 20 mH\); with 5 A → **0.25 J**.
- **Unit of inductance: the henry (H).**

## ⚡ Reactance and back e.m.f.
- **Inductive reactance X_L = 2πfL.** ⚡ X_L = 1 Ω at f = 50/π Hz → L = 1 ÷ (2π × 50/π) = **0.01 H**.
- **Back e.m.f. E = L × (ΔI/Δt)**, so **\(L = E \div (\Delta I/\Delta t)\)**. An inductor opposes **changes** in current (Lenz's law).
- ⚡ A back e.m.f. of 3 V while the current rises to 2 A in 0.4 s → L = 3 ÷ (2/0.4) = **0.6 H**, stored energy ½ × 0.6 × 4 = **1.2 J**.
"""

S['Eddy current'] = r"""
## ⚡ What they are
- **Eddy currents** are currents **induced in a solid block of metal** when it moves in a magnetic field or sits in a changing one. They swirl in loops, **waste energy as heat**, and oppose the motion (Lenz's law).
- **A coil on a metal frame:** the induced currents in the frame **damp (slow) its motion** — used to make meter needles settle quickly (damping).

## ⚡ Reducing them
- **Laminate the iron core** (thin sheets insulated from each other) or use **bundles of insulated soft-iron wires** (as in an induction coil). This raises the resistance in the eddy paths, so the **eddy currents and the heat loss are reduced**. That's why a transformer core is laminated.

## ⚡ Useful eddy currents
- **Induction furnaces and cookers**, **electromagnetic brakes** (trains), **damping** in moving-coil meters, metal detectors, the speedometer of a car.
- A device that does **not** use eddy currents: e.g. an ordinary electric bulb or a simple cell.
"""

S['Simple a.c. circuits'] = r"""
## ⚡ Peak, r.m.s. and period
- **I_rms = I₀/√2 ≈ 0.707 I₀; I₀ = √2 × I_rms ≈ 1.414 I_rms** (the same for voltage). The r.m.s. value is the **d.c. equivalent** (same heating).
- ⚡ 240 V r.m.s. → peak ≈ **339 V**. ⚡ \(I = 2 \sin \omega t\) → **1.41 A**. ⚡ \(I = 10 \sin \omega t\) → **7.07 A**.
- **Power in a resistor uses r.m.s.:** P = I_rms²R = I₀²R/2. ⚡ Peak 5 A in 10 Ω → 25 × 10 ÷ 2 = **125 W**.
- ⚡ 120 W lamp on 240 V r.m.s. → R = V²/P = **480 Ω**.
- **\(T = 1/f\).** ⚡ 50 Hz → **0.02 s**; half a cycle (e.g. P to R on a full wave PQRST) = **0.01 s**.
- A.c. meters: **moving-iron** or **hot-wire** (a moving-coil meter needs a rectifier).

## ⚡ Reactance
- **Inductor: X_L = 2πfL** (grows with f). **Capacitor: X_C = 1/(2πfC)** (falls with f). Unit: **ohm**.
- **f given as "something/π"** makes the π cancel: 2πf = 2 × something.
- ⚡ \(L = 2 H at 50/\pi Hz\) → X_L = 100 × 2 = **200 Ω**. ⚡ \(L = 0.9 H at 500/\pi Hz\) → 1000 × 0.9 = **900 Ω**.
- ⚡ C = 25 µF at 200/π Hz → X_C = 1 ÷ (400 × 25 × 10⁻⁶) = **100 Ω**.
- ⚡ 30.0 mH at 1.3 × 10³ Hz → 2π × 1300 × 0.03 ≈ **245 Ω**.
- ⚡ X_L = 1 Ω at 100 Hz → L = 1 ÷ 628 ≈ **1.6 × 10⁻³ H**.
- ⚡ A 2.5 µF capacitor has X_C = 250 Ω at f = 1 ÷ (2π × 2.5 × 10⁻⁶ × 250) ≈ **255 Hz**.

## ⚡ Phase
- **Resistor:** V and I in phase. **Inductor:** current **lags** voltage by 90°. **Capacitor:** current **leads** voltage by 90° (voltage lags current by 90°).
- A pure capacitor or inductor uses **no power** on average: V and I are 90° out of phase.

## ⚡ Impedance: Pythagoras
- **Z = √(R² + (X_L − X_C)²); V = √(V_R² + (V_L − V_C)²); \(I = V/Z\).**
- ⚡ R = 12 Ω, X_L = 16 Ω on 100 V → Z = **20 Ω** → I = **5 A** (a 3-4-5 triangle).
- ⚡ V_R = 80 V, V_C = 110 V, V_L = 40 V → √(80² + 70²) ≈ **106 V**.
- ⚡ WAEC 2013: Coil of 0.12 H and 4 Ω on 240 V, 50 Hz → X_L ≈ 37.7 Ω, Z ≈ 37.9 Ω → I ≈ **6.3 A**.
- The opposition of a C–R (or any) series circuit to a.c. is its **impedance**.

## ⚡ Power
- **Average power = V_rms × I_rms × cos φ; power factor cos φ = R/Z.** ⚡ JAMB 2026: 240 V, 5 A, power factor 0.8 → **960 W**.
- Only the **resistor** uses power: \(P = I^{2}R\).

## ⚡ Resonance
- **At resonance X_L = X_C → Z = R (smallest), current greatest, phase angle 0, power factor 1.**
- **\(f_{0} = 1/(2\pi \sqrt{LC})\).** Halving both L and C quarters LC → f₀ **doubles**. ⚡ 1000 kHz → **2000 kHz**.
- At resonance **V_L and V_C cancel**, so the supply voltage = V_R. ⚡ V_R = 30 V, V_L = 40 V → supply **30 V** (and V_C = 40 V).
- Tuning a radio = changing C until f₀ equals the station's frequency.
"""

S['Elementary modern physics'] = r"""
## ⚡ Nuclide arithmetic
- **A (top) = protons + neutrons; Z (bottom) = protons.** Neutrons = A − Z; electrons in a neutral atom = Z.
- **Balance any nuclear equation:** tops add up on both sides, bottoms add up on both sides. ⚡ ²⁷₁₃Al + ¹₀n → ²⁴₁₁Na + X: top 28 − 24 = 4, bottom 13 − 11 = 2 → \(X =^{4}_{2}He, an\) **α-particle**.
- α: A − 4, Z − 2. β⁻: A same, Z + 1. γ: no change. ⚡ β emission from proton number X gives **\(Y = X + 1\)**.
- **Count α and β from A and Z:** \(\alpha = \Delta A \div 4\); \(\beta = 2\alpha - \Delta Z\). ⚡ U-238 (92) → Pb-206 (82): α = 8, β = 16 − 10 = **6**.
- **Final product from given α and β:** \(A = A_{0} - 4\alpha\); \(Z = Z_{0} - 2\alpha + \beta\). ⚡ ²³⁸₉₂U, 8α and 6β → \(A = 206, Z = 82\) → **²⁰⁶₈₂Pb** (nucleon number 206).
- **Name the particle in a chain:** A same and Z same → γ; A − 4, Z − 2 → α; A same, Z + 1 → β. ⚡ ²³⁵₉₂ → ²³⁵₉₂ → ²³¹₉₀ → ²³¹₉₁ is **γ, α, β**.

## ⚡ Half-life
- **Fraction left = (½)ⁿ, n = time ÷ half-life.** Fraction decayed = 1 − (½)ⁿ. ⚡ 3 half-lives → ⅛ left, **⅞ decayed**.
- **Count the halvings:** 64 g → 32 → 16 → 8 → 4 → 2 is 5 halvings in 24 days → T½ = 24 ÷ 5 = **4.8 days**.
- ⚡ 1 kg, T½ = 6 h, after 24 h (4 halvings) → 1/16 kg left → **15/16 kg = 0.94 kg decayed**.
- ⚡ 4 g, T½ = 10 days: to lose 3.5 g, 0.5 g must remain = ⅛ → 3 half-lives = **30 days**.
- **Decay constant: \(\lambda = 0.693 \div T\tfrac{1}{2}\)** (and T½ = 0.693 ÷ λ). ⚡ T½ = 2 s → λ = **0.35 s⁻¹**; λ = 0.231 s⁻¹ → T½ = **3 s**; λ = 0.077 s⁻¹ → **9 s**.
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
- **\(E = mc^{2}\)**, with m in kg. ⚡ 0.5 kg → 0.5 × 9 × 10¹⁶ = **4.5 × 10¹⁶ J**.
- **Percentage mass loss:** m = % × mass. ⚡ 0.1% of 0.1 g = 1 × 10⁻⁷ kg → E = **9 × 10⁹ J**. ⚡ 0.02% of 1.0 × 10⁻² kg = 2 × 10⁻⁶ kg → **1.8 × 10¹¹ J**.
- **Binding energy:** mass defect = (Z × m_p + N × m_n) − mass of nucleus; **1 u ≡ 931 MeV**. ⚡ Defect 0.0304 u → **28.3 MeV** (helium-4).
- Fusion of four protons into X: energy = (4m_p − m_X)c².

## ⚡ Matter waves and uncertainty
- **\(\lambda = h \div mv = h \div \sqrt{2mE}\).** For an electron accelerated through V volts: **\(\lambda \approx 1.23 \div \sqrt{V} nm\)**. ⚡ 100 eV → λ ≈ 0.123 nm = **1.2 × 10⁻¹⁰ m**.
- **Δx Δp ≥ h ÷ 4π** → Δp = h ÷ (4πΔx). Complementary pairs: **position & momentum**, **energy & time**.

## ⚡ X-rays
- Shortest wavelength: **λ_min = hc ÷ eV** (V = tube voltage). Higher voltage → harder (more penetrating) X-rays; hotter filament → more X-rays (intensity).
"""

S['Introductory electronics'] = r"""
## ⚡ Conductors, insulators, semiconductors
- **Band theory** explains all three: conductors have overlapping bands (free electrons); insulators a **wide** energy gap; semiconductors a **narrow** gap.
- **Metals** conduct by **free mobile electrons**. Insulators: rubber, glass, plastic, dry wood, mica. Graphite **does** conduct.
- **Semiconductors** (silicon, germanium) carry current by **electrons and holes**. Their atoms are joined by **covalent bonds**.
- **Heating a semiconductor lowers its resistance** (more electrons freed) — the opposite of a metal.

## ⚡ Doping
- **Doping** = adding a tiny controlled amount of impurity → conductivity **rises**.
- **n-type:** a **pentavalent** impurity (5 outer electrons: **phosphorus, arsenic, antimony**) → extra electrons; electrons are the majority carriers.
- **p-type:** a **trivalent** impurity (3 outer electrons: **boron, aluminium, gallium, indium**) → holes are the majority carriers.
- ⚡ Silicon + aluminium → **p-type**; germanium + arsenic → **n-type**.

## ⚡ The p–n junction diode
- **Forward bias** (p to +, n to −): the depletion layer **narrows** and a large current flows. **Reverse bias:** the depletion layer **widens**; only a tiny current of **minority carriers** flows.
- A diode lets current flow **one way only** → used as a **rectifier** (a.c. to d.c.). Half-wave: one diode; full-wave: two diodes or a bridge of four.
- **Ripple** is the left-over variation in rectified d.c.; a **smoothing capacitor** reduces it.
- **Zener diode:** used in reverse bias to keep a **steady (regulated) voltage**.
- **LED** gives light; **photodiode/LDR** respond to light; **thermistor** responds to heat.

## ⚡ The transistor
- Three parts: **emitter, base, collector**; n-p-n or p-n-p (the arrow on the emitter points **out** for n-p-n).
- It works mainly as an **amplifier** or a **switch**. With **zero base current** it is **cut off** (switched off). A small base current controls a large collector current (current gain β = I_C/I_B).
"""

S['Fibre optics and lasers'] = r"""
## ⚡ Optical fibres
- **Work by total internal reflection:** light enters a thin glass core with a higher refractive index than its cladding and strikes the boundary at more than the critical angle each time, so it stays inside even round bends.
- **Uses:** telephone and internet cables (huge data, little loss, no electrical interference), **endoscopes** for seeing inside the body, decorative lamps.
- Other total-internal-reflection uses: **prism periscopes and binoculars**, cat's-eye road reflectors, the sparkle of diamonds, mirages.
- **Fibre-optic connector:** the **ferrule** holds and lines up the fibre end; the connector body/housing fixes it.

## ⚡ Lasers
- **LASER = Light Amplification by Stimulated Emission of Radiation.**
- Laser light is **monochromatic** (one wavelength), **coherent** (all waves in step), **highly directional** (narrow beam) and very intense.
- **Uses:** eye and other surgery, cutting and welding, barcode readers, CD/DVD players, range-finding, fibre-optic communication, light shows.
- **Safety:** never look into a laser beam.
"""
