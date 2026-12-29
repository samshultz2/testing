"""Physics notes: motion, projectiles, circular motion, S.H.M., gravitation."""

N = {}

N["Newton's laws of motion"] = r"""
## Newton's first law and inertia
- **First law:** a body **continues in its state of rest or of uniform motion in a straight line unless it is acted upon by an external (unbalanced) force**.
- **Inertia** is the **reluctance (tendency) of a body to change its state of rest or uniform motion**. **Mass is the measure of inertia**: the bigger the mass, the bigger the inertia (a loaded lorry is harder to start and to stop than a bicycle).
- The first law is also called the **law of inertia**. Examples:
  - passengers **jerk forward** when a moving bus stops suddenly (their bodies keep moving) and **jerk backward** when a bus starts suddenly;
  - **seat belts** are worn to stop passengers continuing forward in a crash;
  - a coin on a card over a glass drops into the glass when the card is flicked away;
  - dust leaves a carpet when it is beaten; a rider is thrown forward when a horse stops suddenly.
- The first law defines **force**: a force is what **changes** (or tends to change) a body's state of rest or uniform motion.

## Newton's second law, momentum and F = ma
- **Momentum (p)** = **mass × velocity**: **\(p = mv\)**; a **vector**; unit **kg m s⁻¹** (\(= N s\)).
- **Second law:** the **rate of change of momentum** of a body is **directly proportional to the applied (resultant) force** and takes place **in the direction of the force**.
  - \(F \propto (mv - mu) \div t\) → **\(F = m(v - u) \div t = ma\)** (with the unit of force chosen so the constant is 1).
- **The newton (N)** is the force that gives a mass of **1 kg** an acceleration of **1 m s⁻²** (1 N = 1 kg m s⁻²).
- **Worked examples:**
  - a force of 20 N acts on a 4 kg mass: a = F ÷ m = 20 ÷ 4 = **5 m s⁻²**;
  - a 1000 kg car accelerates from 10 m/s to 30 m/s in 5 s: F = m(v − u)/t = 1000 × 20 ÷ 5 = **4000 N**;
  - **resultant force:** a 2 kg box pulled with 15 N against friction of 5 N: a = (15 − 5) ÷ 2 = **5 m s⁻²**.
- **Weight W = mg** is the second law with a = g.
- **Lift (elevator) problems:** for a person of mass m standing on a scale in a lift (reaction R = apparent weight):
  - lift **accelerating upward** (or decelerating while going down): **\(R = m(g + a)\)** (feels heavier);
  - lift **accelerating downward**: **\(R = m(g - a)\)** (feels lighter);
  - lift moving at **constant velocity** or at rest: **\(R = mg\)**;
  - **free fall** (cable breaks, a = g): **R = 0** (weightless).
  - Example: a 50 kg girl in a lift accelerating upward at 2 m s⁻² (g = 10): R = 50(10 + 2) = **600 N**.
- **Connected bodies:** two masses joined by a string over a pulley (Atwood machine): \(a = (m_{1} - m_{2})g \div (m_{1} + m_{2})\); tension T = 2m₁m₂g ÷ (m₁ + m₂).

## Impulse and the force–time graph
- **Impulse** = **force × time** for which it acts = **change in momentum**: **\(Ft = mv - mu\)**; unit **N s**.
- The **area under a force–time graph = impulse = change in momentum**.
- **Examples:**
  - a 0.5 kg ball moving at 20 m/s is stopped in 0.1 s: impulse = 0.5 × 20 = **10 N s**; average force = 10 ÷ 0.1 = **100 N**;
  - a ball of mass 0.2 kg hits a wall at 10 m/s and **rebounds** at 8 m/s: change in momentum = 0.2(8 − (−10)) = **3.6 N s** (directions matter: take one direction as positive).
- **Applications (increasing the time reduces the force for the same change in momentum):** bending the knees when landing from a jump; **crumple zones** and **airbags** in cars; padded gloves in boxing; catching a ball by drawing the hands back; packaging fragile goods in foam; sand pits for long jumpers; shock absorbers.
- Conversely, a short contact time gives a large force: a hammer driving a nail, a karate chop, kicking a football.

## Newton's third law
- **Third law:** **to every action there is an equal and opposite reaction**: if body A exerts a force on body B, then B exerts an **equal and opposite force** on A.
- Action and reaction **act on different bodies**, so they **never cancel each other**; they are of the **same kind** (both contact, both gravitational) and act **at the same time**.
- **Examples:** the **recoil of a gun**; a **rocket or jet engine** (gases pushed backward push the rocket forward); swimming (pushing water backward); walking (the foot pushes the ground backward; the ground pushes the foot forward); a book on a table (the book pushes down on the table, the table pushes up on the book with the **normal reaction**); a balloon released with its neck open.
- **A rocket works in space** because it pushes against its own exhaust gases, not against the air.

## Conservation of linear momentum
- **Principle:** **when two or more bodies act on one another, their total momentum remains constant (conserved) in any direction, provided no external force acts**. Total momentum before = total momentum after: **\(m_{1}u_{1} + m_{2}u_{2} = m_{1}v_{1} + m_{2}v_{2}\)**.
- It follows from the second and third laws (the forces between the bodies are equal and opposite and act for the same time).
- **Collisions:**
  - **elastic collision**: **both momentum and kinetic energy are conserved** (e.g. collisions between gas molecules, ideal billiard balls); the bodies separate after impact;
  - **inelastic collision**: momentum is conserved but **kinetic energy is not** (some is changed into heat, sound, deformation);
  - **perfectly (completely) inelastic collision**: the bodies **stick together** and move with a common velocity: **\(m_{1}u_{1} + m_{2}u_{2} = (m_{1} + m_{2})v\)**.
  - **Momentum is conserved in all collisions** (no external force); kinetic energy only in elastic ones.
- **Worked examples:**
  - a 2 kg trolley moving at 6 m/s hits a stationary 1 kg trolley and they stick: 2 × 6 + 0 = 3v → **v = 4 m/s**; KE before = ½ × 2 × 36 = 36 J; after = ½ × 3 × 16 = 24 J (12 J lost: inelastic);
  - **recoil of a gun:** a 4 kg gun fires a 0.02 kg bullet at 400 m/s: 0 = 0.02 × 400 + 4V → **V = −2 m/s** (recoils backward at 2 m/s);
  - **explosion:** total momentum before = 0, so the pieces fly apart with equal and opposite momenta;
  - two bodies moving towards each other: take one direction as positive and give the other velocity a minus sign.

## Common traps
- **Inertia depends on mass only** (not velocity); mass is the measure of inertia.
- **F = ma uses the resultant (net) force.**
- **Impulse = Ft = change in momentum = area under the F–t graph**; unit N s = kg m s⁻¹.
- **Rebound:** change of velocity = v + u (directions opposite), not v − u.
- **Action and reaction act on different bodies**, so they do not cancel.
- **Momentum is conserved in all collisions; kinetic energy only in elastic collisions.**
- **Lift: up-acceleration R = m(g + a); down-acceleration R = m(g − a); free fall R = 0.**

## Quick revision
- First law: inertia, examples, seat belts; mass measures inertia.
- Second law: \(p = mv\); \(F = m(v - u)/t = ma\); the newton; lift problems; connected bodies.
- Impulse = Ft = Δp; force–time graph; longer impact time → smaller force.
- Third law: action–reaction pairs; rockets, guns, walking.
- Conservation of momentum; elastic, inelastic and perfectly inelastic collisions; recoil and explosions.

=== Easy ways to remember ===
## In one minute
- **1st law: things keep doing what they're doing. 2nd law: F = ma. 3rd law: push back equals push.**
- **Impulse = Ft = change in momentum**; stretch the time to soften the force.
- **Momentum before = momentum after** in every collision.

=== Step: First law and inertia ===
## Inertia 🧠 "Lazy objects: they won't change unless pushed"
- A body stays at rest or keeps moving straight **unless a resultant force acts**.
- **Inertia** = resistance to change; **mass measures it**.
- Bus stops → you jerk **forward**; bus starts → you jerk **back**; hence **seat belts**.
- Card flicked from under a coin → the coin drops into the glass.
- **Key points:** with no net force a body stays at rest or keeps moving in a straight line at a steady speed. Inertia = the tendency to resist change; **mass** is its measure.
- Examples: passengers jerk forward when a bus stops suddenly; a coin on a card drops into a glass when the card is flicked; seat belts.
- **Watch out:** constant velocity means the net force is **zero**, not that no forces act.

=== Step: Second law, F = ma ===
## F = ma 🧠 "Force = Mass × Acceleration = change of momentum ÷ time"
- **Momentum p = mv** (kg m/s). **\(F = m(v - u) \div t = ma\).**
- 20 N on 4 kg → **5 m/s²**; car 1000 kg, 10 → 30 m/s in 5 s → **4000 N**.
- Use the **net** force: (15 − 5) ÷ 2 = 5 m/s².
- **Lift:** up-accel **m(g + a)**, down-accel **m(g − a)**, free fall **0**.
- **Formula:** F = ma = (mv − mu)/t. 1 N gives 1 kg an acceleration of 1 m/s².
- ⚡ 16 N on 4 kg from rest → 4 m/s² → **20 m/s** after 5 s.
- ⚡ Smooth 30° slope → a = g sin 30° = **5 m/s²**.
- ⚡ Lift: 1000 kg going down at 1 m/s² → cable tension = 1000 × 9 = **9000 N**.
- **Watch out:** in lift questions decide first whether the lift accelerates up (g + a) or down (g − a).

=== Step: Impulse ===
## Impulse 🧠 "Bend the knees: more time, less force"
- **Impulse = Ft = mv − mu** (N s) = **area under the F–t graph**.
- 0.5 kg at 20 m/s stopped in 0.1 s: impulse **10 N s**, force **100 N**.
- **Rebound:** 0.2 kg, 10 m/s in, 8 m/s out → Δp = 0.2 × 18 = **3.6 N s**.
- Airbags, crumple zones, sand pits, catching by drawing back: longer time → smaller force.
- **Formula:** impulse = Ft = mv − mu (units N s = kg m/s).
- ⚡ 0.8 kg ball at 5 m/s bounces back at 5 m/s → **8 N s**.
- ⚡ Momentum 12 → 16 kg m/s in 0.2 s → F = **20 N**.
- ⚡ Rocket: 10 kg/s of gas at 5000 m/s → thrust **5 × 10⁴ N**.
- **Watch out:** the area under a force–time graph is the impulse.

=== Step: Third law and conservation of momentum ===
## Action–reaction 🧠 "Gun kicks back, rocket shoots forward"
- Equal and opposite forces on **different bodies**: they never cancel.
- **\(m_{1}u_{1} + m_{2}u_{2} = m_{1}v_{1} + m_{2}v_{2}\)** when no external force acts.
- Stick together: 2 × 6 = 3v → **v = 4 m/s**. Gun recoil: 0.02 × 400 = 4V → **2 m/s backward**.
- **Elastic:** momentum + KE conserved. **Inelastic:** only momentum.
- **Key points:** action and reaction are equal, opposite, and act on different bodies. Total momentum is conserved when no outside force acts.
- ⚡ JAMB 2021: 0.05 kg bullet at 200 m/s into a 0.95 kg block → **10 m/s** together.
- ⚡ 12 kg at 4.2 m/s + 18 kg at rest → **1.68 m/s** together.
- ⚡ WAEC 2019: 800 kg at 80 km/h + 1200 kg at 40 km/h, same way, stuck → **56 km/h**.
- **Watch out:** in an inelastic collision the KE falls, but momentum is still conserved.

## Quick summary
- Newton's three laws and inertia.
- F = ma, momentum, lift problems.
- Impulse and the F–t graph.
- Conservation of momentum and collisions.

## Quick revision: memory hooks
- 🧠 **"Lazy objects" (1st law):** things keep doing what they're doing unless pushed; the heavier, the lazier (more inertia).
- 🧠 **"F = ma, but net F only."**
- 🧠 **"Lift going up feels heavy, lift going down feels light, falling lift feels nothing."** \(R = m(g \pm a)\).
- 🧠 **"Bounce back, add the speeds"** for impulse on rebound.
- 🧠 **"Long time, small force":** bend your knees, crumple zones, padded gloves.
- 🧠 **"Gun kicks back"** (3rd law): action and reaction act on **different** bodies, so they never cancel.
- 🧠 **"Momentum is always saved; KE is saved only if it's elastic."**
- 🧠 **"Stuck together? Add the masses, share the momentum."**

## Quick revision: relationships
- **\(F = ma = (mv - mu)/t\); impulse = Ft = Δp.**
- **R = m(g + a) up, m(g − a) down; a = g sin θ on a smooth slope.**
- **\(m_{1}u_{1} + m_{2}u_{2} = m_{1}v_{1} + m_{2}v_{2}\); stuck: \(v = (m_{1}u_{1} + m_{2}u_{2})/(m_{1} + m_{2})\).**
- **Thrust = (Δm/Δt) × v.**
"""

N['Types and causes of motion'] = r"""
## Motion
- **Motion** is a **change of position of a body with time** relative to a reference point. A body is at **rest** if its position does not change relative to the reference point. Rest and motion are **relative**: a seated passenger is at rest relative to the bus but moving relative to a tree by the road.

## Types of motion
- **Translational (linear/rectilinear) motion:** the whole body moves from one point to another so that every part moves through the same distance in the same direction; e.g. a car moving along a straight road, a falling stone, a sliding box, a train on a straight track. **Curvilinear** translation follows a curved path (a thrown ball).
- **Rotational motion:** the body **turns about a fixed axis**; every point moves in a circle about the axis; e.g. a rotating ceiling fan, the wheel of a car, a merry-go-round, the earth rotating about its axis, a spinning top about its axis (spin), the hands of a clock.
  - **Spin motion** is rotation of a body **about an axis through itself** (e.g. a spinning top, the earth spinning on its axis, a spinning ball).
  - **Circular motion** (rotation about an external point): the earth revolving round the sun, a stone whirled on a string, a satellite orbiting the earth.
- **Oscillatory (vibratory) motion:** **repeated to-and-fro motion about a fixed (equilibrium/mean) position**; e.g. a **simple pendulum**, a mass on a spring, the balance wheel of a watch, a vibrating guitar string, a child on a swing, the prongs of a tuning fork, the pistons of an engine, a loaded test tube bobbing in water. (See "Simple harmonic motion".)
- **Random motion:** **irregular, zig-zag motion in no definite direction**; e.g. the **Brownian motion** of smoke particles in air or pollen grains in water, the movement of gas molecules, the motion of a housefly, the movement of dust particles in a sunbeam, the motion of people in a busy market.
- A body can have **more than one type at once**: a rolling wheel has translational and rotational motion; the earth spins (rotation) and revolves round the sun (circular); a moving bicycle has both linear and rotational parts.

## Relative motion
- Motion is always described **relative to a frame of reference**. The **velocity of A relative to B** is v_A − v_B (vector subtraction): two cars moving in the same direction at 60 and 80 km/h have a relative speed of 20 km/h; in opposite directions, 140 km/h. (See "Scalars and vectors".)

## Causes of motion: force
- **Motion is caused (started, stopped or changed) by a force.** A **force** is a **push or a pull** that **changes or tends to change the state of rest or uniform motion of a body**, or its **shape or size**. Force is a **vector**; its SI unit is the **newton (N)**.
- **Effects of a force:** it can start a body moving, stop a moving body, change its speed (accelerate or decelerate it), change its direction, change its shape or size (stretching, compressing, bending), or turn it about a pivot (moment).
- A body moves with **uniform velocity** or stays at rest if the **resultant (net) force is zero** (balanced forces, Newton's first law). An **unbalanced (resultant) force** produces **acceleration**: \(F = ma\).
- **Other causes in everyday life:** muscular effort (people, animals), engines (burning fuel), wind and water currents, gravity (falling bodies, rivers), magnetic and electric forces (motors), and elastic forces (springs, catapults).

## Types of force
- **Contact forces** act only when bodies **touch**:
  - **frictional force** (opposes relative motion between surfaces in contact);
  - **normal reaction** (the perpendicular push of a surface on a body resting on it);
  - **tension** (the pull in a stretched string, rope or cable);
  - **thrust/push**, **upthrust** (the upward force of a fluid on an immersed body);
  - **viscous drag/air resistance** (friction in fluids);
  - **elastic (restoring) force** in springs;
  - **impulsive forces** (collisions, a kick).
- **Field (non-contact, action-at-a-distance) forces** act **without contact**, through a **field of force** (a region in which a force is felt):
  - **gravitational force** (attraction between masses; weight; holds planets in orbit) acting in a **gravitational field**;
  - **electric (electrostatic) force** (between charges; attraction or repulsion) in an **electric field**;
  - **magnetic force** (between magnets, or on currents and moving charges) in a **magnetic field**;
  - **nuclear forces** (strong and weak forces inside the nucleus; act over very short distances).
- **Fundamental forces of nature:** gravitational (weakest), electromagnetic, strong nuclear (strongest), weak nuclear.
- **Balanced and unbalanced forces:** when forces on a body cancel (resultant zero), the body is in **equilibrium** (at rest or uniform velocity); an unbalanced force changes its velocity.

## Common traps
- **Oscillatory = to and fro about a mean position** (pendulum, spring, swing); **random = no fixed direction** (Brownian motion, gas molecules).
- **Rotational = about an axis**; spin = about an axis through the body itself; a rolling wheel has rotation **and** translation.
- **Rest and motion are relative** to a frame of reference.
- **Gravitational, electric, magnetic and nuclear forces are field forces**; friction, tension, normal reaction, upthrust and air resistance are **contact** forces.
- **A body moving at constant velocity has zero resultant force** on it (not "no forces").
- Force changes shape, size, speed or direction; unit newton.

## Quick revision
- Definition of motion; rest and motion are relative.
- Types: translational, rotational (incl. spin and circular), oscillatory, random, with examples; combined motion.
- Relative motion.
- Causes: force (definition, effects, balanced and unbalanced).
- Contact forces vs field forces; fundamental forces.

=== Easy ways to remember ===
## In one minute
- **Four types: Straight (translational), Turning (rotational), Swinging (oscillatory), Scattering (random).**
- **Force causes motion changes**; a resultant force means acceleration.
- **Touch forces vs field forces** (gravity, electric, magnetic, nuclear).

=== Step: The types of motion ===
## Types 🧠 "TROR: Translate, Rotate, Oscillate, Random"
- **Translational:** whole body moves along a line: car on a straight road, falling stone.
- **Rotational:** turns about an axis: fan, wheel, earth spinning (**spin**); earth round the sun (**circular**).
- **Oscillatory:** to and fro about a mean position: pendulum, spring, swing, tuning fork.
- **Random:** zig-zag, no direction: **Brownian motion** of smoke, gas molecules, a housefly.

=== Step: Force, the cause of motion ===
## Force 🧠 "Push or Pull that changes Speed, Shape, Size or Steering"
- A **force** changes (or tends to change) a body's state of rest or motion, or its shape/size; unit **newton**.
- **Balanced** forces (resultant 0): rest or constant velocity.
- **Unbalanced** force: acceleration, **\(F = ma\)**.
- Motion is **relative** to a frame of reference (passenger at rest in a moving bus).

=== Step: Contact and field forces ===
## Two families 🧠 "Touch forces: Friction, Tension, Normal, Upthrust. Field forces: Gravity, Electric, Magnetic, Nuclear"
- **Contact:** friction, normal reaction, tension, thrust, upthrust, air resistance, spring force.
- **Field (action at a distance):** gravitational, electrostatic, magnetic, nuclear.
- A **field** is a region where a force is felt.
- Strongest: **strong nuclear**; weakest: **gravity**.

## Quick summary
- Translational, rotational, oscillatory, random motion.
- Force as the cause of changes in motion.
- Contact and field forces.

## Quick revision: memory hooks
- 🧠 **"TROR": Translational, Rotational, Oscillatory, Random.**
- 🧠 **"Rolling = going along + spinning."**
- 🧠 **"To and fro = oscillatory"** (pendulum, drum skin, diving board).
- 🧠 **"Touch forces vs field forces"** (gravity, magnetic and electric act at a distance).
"""

N['Linear motion'] = r"""
## Speed, velocity and acceleration
- **Speed** = **distance ÷ time**; a **scalar**; unit m s⁻¹. **Average speed = total distance ÷ total time.**
  - Example: a car travels 120 km in 2 h, then 60 km in 1 h: average speed = 180 ÷ 3 = **60 km/h** (not the average of the two speeds).
- **Velocity** = **displacement ÷ time** (rate of change of displacement); a **vector**. **Uniform velocity**: equal displacements in equal time intervals in a fixed direction.
- **Acceleration (a)** = **rate of change of velocity** = (v − u) ÷ t; a **vector**; unit **m s⁻²**. **Deceleration (retardation)** is negative acceleration (velocity decreasing).
  - Example: a car goes from 5 m/s to 25 m/s in 4 s: a = 20 ÷ 4 = **5 m s⁻²**. A train slows from 30 m/s to rest in 10 s: a = −3 m s⁻² (retardation 3 m s⁻²).
- **Instantaneous velocity** is the velocity at a particular instant: the **slope (gradient) of the tangent** to the displacement–time graph at that point. **Instantaneous acceleration** is the slope of the tangent to the velocity–time graph at that point.

## Equations of uniformly accelerated motion
- For **constant acceleration a**, with u = initial velocity, v = final velocity, s = displacement, t = time:
  1. **\(v = u + at\)**
  2. **\(s = ut + \tfrac{1}{2}at^{2}\)**
  3. **\(v^{2} = u^{2} + 2as\)**
  4. **\(s = (u + v)t \div 2\)** (average velocity × time)
  5. \(s = vt - \tfrac{1}{2}at^{2}\)
- **Choosing an equation:** list the known and wanted quantities, then pick the equation without the quantity you don't know and don't need.
- **Worked examples:**
  - a car starts from rest and accelerates at 2 m s⁻² for 10 s: v = 0 + 2 × 10 = **20 m/s**; s = ½ × 2 × 100 = **100 m**;
  - a car moving at 20 m/s brakes and stops in 40 m: 0 = 400 + 2a(40) → a = **−5 m s⁻²**; time = (0 − 20) ÷ (−5) = **4 s**;
  - a body moving at 10 m/s accelerates at 3 m s⁻² for 4 s: s = 10 × 4 + ½ × 3 × 16 = **64 m**;
  - **distance in the nth second:** \(s_{n} = u + \tfrac{1}{2}a(2n - 1)\); e.g. from rest at 4 m s⁻², distance in the 3rd second = 0 + 2(5) = **10 m**.

## Motion under gravity
- All bodies falling freely near the earth's surface (no air resistance) have the **same acceleration**, the **acceleration due to gravity g ≈ 9.8 m s⁻²** (often **10 m s⁻²** in exams), directed **vertically downward**, whatever their mass (Galileo; a feather and a coin fall together in a vacuum).
- Use the same equations with **\(a = g\)** (taking downward as positive) or **\(a = -g\)** for upward motion.
- **Body dropped from rest (u = 0):** \(v = gt\); \(h = \tfrac{1}{2}gt^{2}\); \(v^{2} = 2gh\).
  - Example: a stone dropped from a cliff reaches the ground in 3 s: height = ½ × 10 × 9 = **45 m**; speed on impact = 10 × 3 = **30 m/s**.
- **Body thrown vertically upward with speed u:**
  - at the **maximum height, v = 0** (but the acceleration is still g downward);
  - **time to reach maximum height t = u ÷ g**; **maximum height H = u² ÷ 2g**;
  - **total time of flight** (back to the point of projection) **\(T = 2u \div g\)**; it returns with the **same speed u** (no air resistance); time up = time down.
  - Example: a ball thrown up at 20 m/s (g = 10): time to the top = **2 s**; max height = 400 ÷ 20 = **20 m**; back in **4 s**.
- **With air resistance:** a falling body speeds up until the air resistance equals its weight; it then falls at a constant **terminal velocity** (see "Friction").

## Motion graphs
- **Distance/displacement–time (s–t) graph:**
  - **slope (gradient) = velocity (speed)**;
  - **horizontal line → at rest**; **straight sloping line → uniform velocity**; a **curve getting steeper → acceleration**; a curve flattening → deceleration.
- **Velocity–time (v–t) graph:**
  - **slope (gradient) = acceleration** (a negative slope = deceleration);
  - **area under the graph = displacement (distance travelled)**;
  - **horizontal line → uniform velocity** (zero acceleration); **straight sloping line → uniform acceleration**; a **curve → non-uniform acceleration**.
- **Example:** a car accelerates uniformly from rest to 20 m/s in 10 s, moves steadily for 20 s, then decelerates uniformly to rest in 5 s. Acceleration = 20 ÷ 10 = **2 m s⁻²**; deceleration = 20 ÷ 5 = **4 m s⁻²**; total distance = area of the trapezium = ½(10 × 20) + (20 × 20) + ½(5 × 20) = 100 + 400 + 50 = **550 m**; average speed = 550 ÷ 35 ≈ **15.7 m/s**.
- **Acceleration–time graph:** the area under it = change in velocity.
- **Ticker-tape timer:** dots equally spaced → uniform velocity; spacing increasing → acceleration. With a 50 Hz timer, the time between dots is 0.02 s.
- **Velocity–time graph for a ball thrown up and caught:** a straight line of **negative slope (−g)** crossing the time axis at the top of the flight (v changes from +u to −u).

## Common traps
- **Average speed = total distance ÷ total time**, not the average of the speeds.
- **v–t graph: slope = acceleration, area = distance. s–t graph: slope = velocity.**
- **At the highest point, v = 0 but a = g** (still accelerating downward).
- **Time up = time down; returns with the same speed** (no air resistance).
- **H = u²/2g, t = u/g, T = 2u/g.**
- **All bodies fall with the same g** (no air resistance), regardless of mass.
- **Deceleration gives a negative a** in the equations.
- **Speed is scalar, velocity vector**: a body moving in a circle at constant speed is accelerating.

## Quick revision
- Speed, velocity, acceleration; average speed; instantaneous values.
- The equations: \(v = u + at\), \(s = ut + \tfrac{1}{2}at^{2}\), \(v^{2} = u^{2} + 2as\), \(s = (u + v)t/2\).
- Free fall and vertical projection: g, H = u²/2g, T = 2u/g.
- s–t and v–t graphs: slopes and areas; trapezium examples; ticker tape.

=== Easy ways to remember ===
## In one minute
- **Three equations do everything: \(v = u + at\), \(s = ut + \tfrac{1}{2}at^{2}\), \(v^{2} = u^{2} + 2as\).**
- **On a v–t graph: Slope = acceleration, Area = distance.**
- **At the top of a throw: velocity 0, acceleration still g.**

=== Step: Speed, velocity and acceleration ===
## Definitions 🧠 "Speed is Scalar; Velocity has a Vector arrow"
- **Speed = distance ÷ time**; **velocity = displacement ÷ time**.
- **Acceleration a = (v − u) ÷ t**: 5 → 25 m/s in 4 s = **5 m/s²**.
- **Average speed = total distance ÷ total time**: 180 km in 3 h = **60 km/h**.
- Slowing down = negative acceleration (**retardation**).
- **Key points:** speed = distance ÷ time (scalar); velocity = displacement ÷ time (vector); acceleration = change in velocity ÷ time (m/s²). Uniform speed = equal distances in equal times; uniform acceleration = equal changes of velocity in equal times.
- A body accelerates when its **speed or its direction** changes.
- ⚡ 120 km/h for 4 min → 120 × 4 ÷ 60 = **8 km**. km/h ÷ 3.6 → m/s: 90 km/h = **25 m/s**.
- ⚡ \(v = 10 + 2t^{2}\) → a = 4t = **20 m/s²** at t = 5 s.
- **Watch out:** "rectilinear acceleration" = rate of increase of velocity along a straight line; the slope of a displacement–time graph is the **velocity**.

=== Step: The equations of motion ===
## The equations 🧠 "VUAT, SUT-half-AT-squared, V-squared U-squared 2AS"
- **\(v = u + at\)**; **\(s = ut + \tfrac{1}{2}at^{2}\)**; **\(v^{2} = u^{2} + 2as\)**; \(s = (u + v)t \div 2\).
- From rest at 2 m/s² for 10 s → **20 m/s, 100 m**.
- 20 m/s stopping in 40 m → a = **−5 m/s²**, t = 4 s.
- Pick the equation that leaves out what you don't know.
- **Pick by the missing quantity:** no s → \(v = u + at\); no v → \(s = ut + \tfrac{1}{2}at^{2}\); no t → \(v^{2} = u^{2} + 2as\); no a → \(s = \tfrac{1}{2}(u + v)t\).
- ⚡ 20 m/s braked at 2 m/s² → stops in **10 s**, after 20²/(2 × 2) = **100 m**.
- ⚡ From rest, 3 m/s² over 24 m → v = √(2 × 3 × 24) = **12 m/s**.
- ⚡ From rest, 40 m in 10 s → a = 2s/t² = **0.8 m/s²**.
- ⚡ Distance in the 10th second from rest at 10 m/s²: ½ × 10 × (2 × 10 − 1) = **95 m**.
- **Watch out:** a deceleration goes in as a negative a; average speed = (u + v)/2 only for uniform acceleration.

=== Step: Falling and throwing ===
## Gravity 🧠 "Up and down take the same time"
- Free fall: **a = g = 10 m/s²** for every mass (no air).
- Dropped for 3 s: **h = ½gt² = 45 m**, v = **30 m/s**.
- Thrown up at u: **t(top) = u/g, H = u²/2g, T = 2u/g**: 20 m/s → 2 s, **20 m**, 4 s.
- At the top **\(v = 0, a = g\)**.
- **Key points (g = 10 m/s²):** dropped → v = gt, h = ½gt², v = √(2gh). Thrown up at u → time to top u/g, height u²/2g, back down after 2u/g.
- ⚡ Fruit falls 45 m → t = √(2 × 45 ÷ 10) = **3 s**; from 10 m it lands at √200 ≈ **14 m/s**.
- ⚡ A bullet reaching 500 m left the gun at √(2 × 10 × 500) = **100 m/s**; reaching its top in 4 s → u = **40 m/s**.
- At the top: **\(v = 0, a = g\)** (still pulled down). Potential energy is greatest there.
- **Watch out:** thrown from a height above the ground, the time is longer than 2u/g: solve −h = ut − ½gt².

=== Step: Motion graphs ===
## Graphs 🧠 "s–t: Slope is Speed. v–t: Slope is Acceleration, Area is Distance"
- s–t: flat = rest; straight slope = steady speed; curve = accelerating.
- v–t: flat = steady speed; straight slope = steady acceleration.
- **Area under v–t = distance**: 0 → 20 m/s in 10 s, 20 s steady, stop in 5 s → **550 m**.
- Ticker tape (50 Hz): **0.02 s** between dots.
- **Key points:** s–t slope = velocity; v–t slope = acceleration (negative slope = retardation); v–t area = distance; a horizontal v–t line = constant velocity.
- ⚡ JAMB 2009: Points (10 s, 15 m/s) and (20 s, 35 m/s) on a v–t line → a = 20 ÷ 10 = **2 m/s²**.
- ⚡ A v–t trapezium: 0 → 20 m/s in 4 s, steady for 6 s, stops in 2 s → area = ½(12 + 6) × 20 = **180 m**.
- **Average velocity** = total area ÷ total time.
- **Watch out:** on a distance against t² graph (from rest) the slope is **½a**, not a.

## Quick summary
- Speed, velocity, acceleration.
- The equations of uniformly accelerated motion.
- Motion under gravity.
- Distance–time and velocity–time graphs.

## Quick revision: memory hooks
- 🧠 **"Missing letter, matching equation":** cross out the quantity you are not given and not asked for; use the equation without it.
- 🧠 **"Slope speeds, Area goes":** the slope of a graph gives the rate (velocity on s–t, acceleration on v–t); the area under v–t gives the distance gone.
- 🧠 **"Odd numbers from rest":** 1, 3, 5, 7 … metres-units in successive seconds.
- 🧠 **"Top: stopped but still pulled":** at the highest point v = 0, while a = g downwards.
- 🧠 **"Up time = down time"** (same level, no air resistance).
- 🧠 **"Feather and hammer fall together"** in a vacuum: free fall doesn't depend on mass.
- 🧠 **"Divide by 3.6 to go from km/h to m/s."**
- 🧠 **"Double the speed, four times the stopping distance."**
- 🧠 **Scalar vs vector: Speed has Size only; Velocity has a Vector (direction).** Distance is scalar, displacement is vector.

## Quick revision: relationships
- **\(v = u + at\); \(s = ut + \tfrac{1}{2}at^{2}\); \(v^{2} = u^{2} + 2as\); \(s = \tfrac{1}{2}(u + v)t\).**
- **Free fall: \(h = \tfrac{1}{2}gt^{2}\), \(v = \sqrt{2gh}\); thrown up: H = u²/2g, T = 2u/g.**
- **nth second: \(s_{n} = u + \tfrac{1}{2}a(2n - 1)\).**
- **Stopping distance = u²/2a.**
"""

N['Projectiles'] = r"""
## What a projectile is
- A **projectile** is any body **thrown (projected) into the air** that then moves **under the action of gravity alone** (air resistance ignored); e.g. a kicked football, a thrown javelin or stone, a bullet from a gun, a bomb dropped from a moving plane, water from a hose, a long jumper.
- Its path (**trajectory**) is a **parabola**.
- **Key idea:** the **horizontal and vertical motions are independent**:
  - **horizontally**: **no force** (no air resistance), so the **horizontal velocity is constant**: **\(u_{x} = u \cos \theta\)** throughout; horizontal acceleration = 0;
  - **vertically**: **acceleration = g downward**; vertical velocity starts at **u_y = u sin θ**, decreases to **zero at the highest point**, then increases downward.
  - At the **highest point**, the velocity is **horizontal (= u cos θ)**, not zero; the acceleration is still **g downward** everywhere.

## Projectile fired at an angle θ to the horizontal (with speed u)
- **Time to reach maximum height:** t = **u sin θ ÷ g**.
- **Time of flight** (back to the same level): **\(T = 2u \sin \theta \div g\)**.
- **Maximum height:** **H = u² sin²θ ÷ 2g**.
- **Horizontal range:** **\(R = u^{2} \sin 2\theta \div g\)** (= horizontal velocity × time of flight = u cos θ × 2u sin θ/g).
- **Maximum range** occurs when sin 2θ = 1, i.e. **θ = 45°**: **R_max = u² ÷ g**.
- **Complementary angles** (θ and 90° − θ, e.g. 30° and 60°) give the **same range** (but different heights and times; the larger angle goes higher and stays longer).
- **Position at time t:** \(x = (u \cos \theta )t\); \(y = (u \sin \theta )t - \tfrac{1}{2}gt^{2}\).
- **Velocity at time t:** \(v_{x} = u \cos \theta\); v_y = u sin θ − gt; speed = √(vₓ² + v_y²).
- **Worked example:** a ball is kicked at 20 m/s at 30° to the horizontal (g = 10):
  - horizontal component = 20 cos 30° = **17.3 m/s**; vertical = 20 sin 30° = **10 m/s**;
  - time to the top = 10 ÷ 10 = **1 s**; time of flight = **2 s**;
  - maximum height = 10² ÷ (2 × 10) = **5 m**;
  - range = 400 × sin 60° ÷ 10 = 40 × 0.866 = **34.6 m** (= 17.3 × 2 ✓);
  - at 45°, the maximum range = 400 ÷ 10 = **40 m**.
- **Example:** a projectile fired at 40 m/s at 60°: T = 2 × 40 × 0.866 ÷ 10 = **6.93 s**; H = 1600 × 0.75 ÷ 20 = **60 m**.

## Projectile fired horizontally from a height h
- E.g. a stone thrown horizontally off a cliff, a ball rolling off a table, a bomb released from an aircraft flying horizontally (the bomb keeps the plane's horizontal velocity).
- **Initial vertical velocity = 0**, horizontal velocity = u (constant).
- **Time to reach the ground: \(h = \tfrac{1}{2}gt^{2}\) → t = √(2h ÷ g)** (the same as for a body **dropped** from the same height, whatever u is).
- **Horizontal distance (range) = u × t = u√(2h/g)**.
- **Vertical velocity on landing = gt**; resultant speed = √(u² + (gt)²); angle with the horizontal tan α = gt ÷ u.
- **Worked example:** a ball is thrown horizontally at 15 m/s from a cliff 80 m high (g = 10): t = √(160 ÷ 10) = **4 s**; horizontal distance = 15 × 4 = **60 m**; vertical velocity on landing = 40 m/s; speed = √(225 + 1600) ≈ **42.7 m/s**.
- **A bullet fired horizontally and one dropped at the same moment from the same height hit the ground at the same time.**
- A bomb dropped from a plane lands **ahead** of the release point, directly **below the plane** (if air resistance is ignored).

## Applications of projectile motion
- Sports: football, basketball shots, javelin, shot put, long jump (the best launch angle is near 45°), golf, cricket.
- Military: firing shells, missiles and bullets; dropping bombs and relief supplies from aircraft (released before the target).
- Water jets from hoses and fountains; firefighting; spraying farms.
- In real life, **air resistance** reduces the range and height, and the best angle is a little below 45°.

## Common traps
- **Horizontal velocity is constant (u cos θ); vertical acceleration is g.**
- **At the highest point: vertical velocity = 0, but speed = u cos θ (not zero) and acceleration = g.**
- **\(T = 2u \sin \theta /g\); H = u² sin²θ/2g; \(R = u^{2} \sin 2\theta /g\).**
- **Maximum range at 45°: \(R = u^{2}/g\).**
- **30° and 60° give the same range.**
- **Fired horizontally: time depends only on height: t = √(2h/g)**, the same as dropping.
- Don't forget **sin 2θ** in the range formula (sin 60° for θ = 30°).

## Quick revision
- Definition; parabolic path; independence of horizontal and vertical motion.
- At an angle: components, time to top, time of flight, maximum height, range; maximum range at 45°; complementary angles.
- Horizontal projection from a height: t = √(2h/g), range = ut.
- Applications; effect of air resistance.

=== Easy ways to remember ===
## In one minute
- **Split it: across = steady (u cos θ), up/down = like a thrown stone (g).**
- **Time of flight 2u sin θ/g; height u² sin²θ/2g; range u² sin 2θ/g.**
- **45° goes farthest.**

=== Step: Two separate motions ===
## Split the motion 🧠 "Across stays the Same, Up/down feels the Gravity"
- Path = **parabola**, gravity only.
- **Horizontal: u cos θ, constant** (no acceleration).
- **Vertical: starts u sin θ, a = g downward**, zero at the top.
- At the top: velocity = **u cos θ (horizontal)**, acceleration still **g**.

=== Step: The angle formulas ===
## Angle formulas 🧠 "Two-u-sin over g; u-squared sin-squared over 2g; u-squared sin 2θ over g"
- **Time of flight T = 2u sin θ ÷ g.**
- **Max height H = u² sin²θ ÷ 2g.**
- **Range R = u² sin 2θ ÷ g**; **max at 45°: \(R = u^{2}/g\)**.
- 20 m/s at 30°: T = **2 s**, H = **5 m**, R = **34.6 m**. 30° and 60° → same range.

=== Step: Fired sideways from a height ===
## Horizontal launch 🧠 "Falls like it was dropped"
- Vertical start = 0, so **t = √(2h/g)**, whatever the horizontal speed.
- **Range = u × t**: 15 m/s off an 80 m cliff → 4 s, **60 m**.
- A dropped and a fired bullet land **together**.
- Bombs from planes land **under the plane**, ahead of the release point.

## Quick summary
- Independent horizontal (constant) and vertical (g) motions.
- Time of flight, maximum height, range; 45°.
- Horizontal projection from a height.
- Applications.

## Quick revision: memory hooks
- 🧠 **"Across steady, down accelerating"** (two separate motions).
- 🧠 **"Top: still moving sideways, still pulled down."**
- 🧠 **"Sine for the time and height, sine 2θ for the range."**
- 🧠 **"45 for the most."**
- 🧠 **"Complements share a range"** (30° & 60°).
- 🧠 **"Sideways launch falls like a drop."** t = √(2h/g).

## Quick revision: relationships
- **\(T = 2u \sin \theta /g\); H = u² sin² θ/2g; \(R = u^{2} \sin 2\theta /g\); R_max = u²/g.**
"""

N['Motion in a circle'] = r"""
## Uniform circular motion
- A body moving in a **circle at constant speed** has **uniform circular motion**: e.g. a stone whirled on a string, a car going round a bend, a satellite in orbit, the earth round the sun (approximately), electrons round a nucleus (Bohr model), clothes in a spin drier.
- Its **speed is constant** but its **velocity is changing** (direction changes continuously), so it **is accelerating**. Its velocity at any point is along the **tangent** to the circle.

## Angular quantities
- **Angular displacement (θ):** the angle swept out at the centre, in **radians**: **\(\theta = s \div r\)** (arc length ÷ radius). **\(2\pi rad = 360^\circ\)**; 1 rad ≈ 57.3°.
- **Angular velocity (ω):** the **rate of change of angular displacement**: **\(\omega = \theta \div t\)**; unit **rad s⁻¹**.
  - **\(\omega = 2\pi \div T = 2\pi f\)** (T = period, the time for one revolution; f = frequency in revolutions per second, Hz).
- **Linear (tangential) speed v = ωr**.
  - Example: a wheel of radius 0.5 m makes 10 revolutions per second: ω = 2π × 10 = **62.8 rad s⁻¹**; v = 62.8 × 0.5 = **31.4 m/s**.
  - Example: converting 120 revolutions per minute: f = 2 Hz → ω = 4π = **12.6 rad s⁻¹**.
- **Angular acceleration (α):** the rate of change of angular velocity: **\(\alpha = (\omega_{2} - \omega_{1}) \div t\)**; unit rad s⁻². Linear (tangential) acceleration a = αr.
- **Equations for uniform angular acceleration** (like the linear ones): \(\omega_{2} = \omega_{1} + \alpha t\); \(\theta = \omega_{1}t + \tfrac{1}{2}\alpha t^{2}\); \(\omega_{2}^{2} = \omega_{1}^{2} + 2\alpha \theta\).

## Centripetal acceleration and force
- A body in circular motion has an acceleration **directed towards the centre** of the circle: the **centripetal acceleration**: **\(a = v^{2} \div r = \omega^{2}r = v\omega\)**.
- By F = ma, there must be a **resultant force towards the centre**, the **centripetal force**: **\(F = mv^{2} \div r = m\omega^{2}r\)**.
- **The centripetal force is not a new kind of force**: it is provided by an existing force:
  - **tension** in the string (stone whirled on a string);
  - **friction** between the tyres and the road (car rounding a flat bend);
  - **gravitational attraction** (planets round the sun, satellites round the earth, the moon round the earth);
  - **electrostatic attraction** (electron round the nucleus);
  - **component of the normal reaction** on a **banked** road or track;
  - **magnetic force** (charged particles in a magnetic field, as in a cyclotron or a mass spectrometer).
- **Worked examples:**
  - a 0.5 kg stone whirled on a 2 m string at 4 m/s: F = 0.5 × 16 ÷ 2 = **4 N** (the tension);
  - a 1000 kg car rounds a bend of radius 50 m at 10 m/s: F = 1000 × 100 ÷ 50 = **2000 N** (provided by friction); if the road is slippery and friction is less than this, the car **skids outward**;
  - a body of mass 2 kg moving in a circle of radius 0.5 m at ω = 4 rad s⁻¹: F = 2 × 16 × 0.5 = **16 N**.
- **If the string breaks** (the centripetal force is removed), the body flies off **along the tangent** at that point (Newton's first law), not outward along the radius.
- **Work done by the centripetal force = 0**, because the force is always perpendicular to the motion; the speed (and KE) stays constant.

## Centrifugal force and applications
- **Centrifugal force** is the **apparent outward force** felt by a body in a rotating frame (e.g. a passenger in a car turning a corner feels pushed outward). It is a **fictitious (pseudo) force**: really, the body tends to continue in a straight line (inertia) while the car turns. It is equal in size to the centripetal force but opposite in direction.
- **Applications of circular motion:**
  - **centrifuge** (separating cream from milk, blood cells from plasma, solids from liquids: the denser particles move outward);
  - **spin drier** (water leaves through the holes in the drum because there's not enough force to keep it moving in a circle);
  - **banking of roads and race tracks**: the outer edge is raised so that a component of the normal reaction provides the centripetal force, reducing reliance on friction: **\(\tan \theta = v^{2} \div rg\)**;
  - **a cyclist leans inwards** when rounding a bend;
  - **vertical circle:** a bucket of water swung in a vertical circle does not spill if it moves fast enough: at the top, the minimum speed is **\(v = \sqrt{rg}\)** (gravity alone provides the centripetal force); tension is greatest at the bottom (T = mg + mv²/r) and least at the top (T = mv²/r − mg);
  - **satellites:** gravity provides the centripetal force (see "Gravitational field");
  - the **conical pendulum**, the governor of a steam engine, the **merry-go-round**, the "wall of death", the speedometer and the cream separator.

## Common traps
- **Uniform circular motion: constant speed, changing velocity → acceleration towards the centre.**
- **\(a = v^{2}/r = \omega^{2}r\); \(F = mv^{2}/r = m\omega^{2}r\)**, directed **towards the centre**.
- **\(v = \omega r\); \(\omega = 2\pi /T = 2\pi f\)**; convert rpm to rev/s (÷ 60) first.
- **If the string breaks, the body moves along the tangent.**
- **Centrifugal force is fictitious**; the real force is centripetal (inward).
- **The centripetal force does no work** (it's perpendicular to the velocity).
- **Doubling the speed quadruples the centripetal force** (\(F \propto v^{2}\)); halving the radius doubles it (at the same v).

## Quick revision
- Uniform circular motion; tangential velocity; acceleration despite constant speed.
- Angular displacement (radians), angular velocity ω = θ/t = 2πf, v = ωr; angular acceleration and its equations.
- Centripetal acceleration and force: \(a = v^{2}/r = \omega^{2}r\); \(F = mv^{2}/r\); what provides it.
- Breaking string → tangent; no work done.
- Centrifugal force (apparent); applications: centrifuge, spin drier, banking, vertical circle, satellites.

=== Easy ways to remember ===
## In one minute
- **Steady speed in a circle still means acceleration, pointing to the centre.**
- **\(F = mv^{2}/r\)**: something real (tension, friction, gravity) must supply it.
- **Cut the string → off along the tangent.**

=== Step: Angular velocity ===
## Angles and turns 🧠 "One turn = 2π radians"
- **\(\theta = s/r\)** (radians); \(2\pi rad = 360^\circ\).
- **\(\omega = \theta /t = 2\pi /T = 2\pi f\)** (rad/s).
- **\(v = \omega r\)**: radius 0.5 m, 10 rev/s → ω = **62.8 rad/s**, v = **31.4 m/s**.
- 120 rpm = 2 rev/s → ω = **4π rad/s**.

=== Step: Centripetal force ===
## Centripetal 🧠 "Centre-Seeking: mv² over r"
- **\(a = v^{2}/r = \omega^{2}r\)**, towards the centre.
- **\(F = mv^{2}/r = m\omega^{2}r\)**: 0.5 kg, 4 m/s, 2 m string → **4 N** of tension.
- Supplied by: **tension, friction, gravity, electric attraction, banking, magnetic force**.
- **\(F \propto v^{2}\)**: double the speed → four times the force. No work done.

=== Step: Centrifugal effects and uses ===
## Uses 🧠 "Spin dries, Separates, and Satellites stay up"
- **Centrifugal force** is only apparent (inertia); string cut → **tangent**.
- **Centrifuge, cream separator, spin drier**: dense bits/water go outward.
- **Banked roads**: \(\tan \theta = v^{2}/rg\); cyclists lean in.
- **Vertical circle:** at the top, minimum speed **√(rg)**; tension biggest at the bottom.

## Quick summary
- Angular displacement, velocity and acceleration; \(v = \omega r\).
- Centripetal acceleration and force.
- Centrifugal force; applications.

## Quick revision: memory hooks
- 🧠 **"\(v = \omega r\)" — "very wide road."**
- 🧠 **"Centripetal = Centre-seeking."**
- 🧠 **"Double the speed, four times the pull."**
- 🧠 **"Cut the string, off on the tangent."**
- 🧠 **"Steady speed, changing velocity":** circular motion is accelerated motion.

## Quick revision: relationships
- **\(v = \omega r\); \(\omega = 2\pi /T = 2\pi f\).**
- **\(a = v^{2}/r = \omega^{2}r\); \(F = mv^{2}/r = m\omega^{2}r\).**
"""

N['Simple harmonic motion (S.H.M)'] = r"""
## What S.H.M. is
- **Simple harmonic motion (S.H.M.)** is the **oscillatory motion of a body whose acceleration is always directed towards a fixed point (the equilibrium position) and is directly proportional to its displacement from that point**: **\(a = -\omega^{2}x\)** (the minus sign: the acceleration is opposite to the displacement).
- The **restoring force** is proportional to the displacement: \(F = -kx\).
- **Examples:** a **simple pendulum** (small swings), a **mass on a spring** (vertical or horizontal), a **loaded test tube** floating and bobbing in water, a liquid oscillating in a U-tube, the **prongs of a tuning fork**, a vibrating string, the balance wheel of a watch, atoms vibrating in a solid, the motion of the projection of a body moving in a circle onto a diameter.

## Terms
- **Amplitude (A or r):** the **maximum displacement** from the equilibrium position (m).
- **Period (T):** the time for **one complete oscillation** (s). **\(T = 2\pi \div \omega\)**.
- **Frequency (f):** the number of complete oscillations per second (Hz): **\(f = 1 \div T\)**; **\(\omega = 2\pi f\)** (angular frequency).
- **Displacement (x):** the distance from the equilibrium position at any time: **\(x = A \sin \omega t\)** (or A cos ωt).
- **Phase:** the stage of an oscillation (how far through its cycle).
- Example: a pendulum makes 20 oscillations in 40 s: T = 40 ÷ 20 = **2 s**, f = **0.5 Hz**.

## Velocity and acceleration in S.H.M.
- **Velocity: \(v = \omega \sqrt{A^{2} - x^{2}}\)**.
  - **Maximum velocity v_max = ωA**, at the **equilibrium position** (x = 0);
  - **zero velocity at the extreme positions** (\(x = \pm A\)).
- **Acceleration: \(a = -\omega^{2}x\)**.
  - **Maximum acceleration a_max = ω²A**, at the **extreme positions**;
  - **zero acceleration at the equilibrium position**.
- **Worked example:** a body moves in S.H.M. with amplitude 0.1 m and period 2 s: \(\omega = 2\pi \div 2 = \pi rad s^{-1}\); v_max = π × 0.1 = **0.314 m/s**; a_max = π² × 0.1 = **0.987 m s⁻²**; speed at x = 0.06 m: v = π√(0.01 − 0.0036) = π × 0.08 = **0.251 m/s**.
- **Relation to circular motion:** S.H.M. is the projection, on a diameter, of a body moving round a circle with uniform angular velocity ω.

## Period of a simple pendulum and of a spring
- **Simple pendulum** (a small bob on a light inextensible string, small angles < about 10°): **\(T = 2\pi \sqrt{l \div g}\)**.
  - T depends **only on the length l and g**: **not on the mass of the bob** or the amplitude (for small swings).
  - **\(T \propto \sqrt{l}\)**: making the length **four times** as long **doubles** the period; T² ∝ l, so a graph of **T² against l** is a straight line through the origin with **slope 4π²/g** → **g = 4π² ÷ slope** (the experiment to measure g).
  - Example: l = 1.0 m, g = 9.8 m s⁻²: T = 2π√(1/9.8) ≈ **2.0 s** (a "seconds pendulum", which takes 1 s for each swing across).
  - A pendulum clock **loses time** (runs slow) in hot weather (length increases), at the equator or high altitudes (g smaller), and on the moon (g is one-sixth: T is √6 ≈ 2.45 times longer).
- **Mass on a spring:** **\(T = 2\pi \sqrt{m \div k}\)** (k = spring constant, N/m): depends on the **mass and the stiffness**, not on g.
  - Example: a 0.4 kg mass on a spring of k = 40 N/m: T = 2π√(0.01) = **0.628 s**.
  - For a vertical spring, k = mg ÷ e (e = static extension), so T = 2π√(e ÷ g).

## Energy in S.H.M.
- The energy changes continuously between **kinetic** and **potential**, and (without damping) the **total energy is constant**:
  - **kinetic energy is maximum at the equilibrium position** (maximum speed), zero at the extremes;
  - **potential energy is maximum at the extreme positions**, minimum at the equilibrium position;
  - **total energy E = ½mω²A² = ½kA²** (proportional to the **square of the amplitude**).
  - \(\text{KE} = \tfrac{1}{2}m\omega^{2}(A^{2} - x^{2})\); PE = ½mω²x² (for a spring, ½kx²).
- **Damping:** in practice, friction and air resistance remove energy, so the **amplitude decreases** gradually with time (**damped oscillation**); the period remains almost the same. Heavy damping is used in car shock absorbers and in moving-coil meters (so the needle settles quickly).

## Forced vibration and resonance
- **Free (natural) vibration:** a body oscillates at its own **natural frequency** when disturbed and left alone (a plucked string, a struck tuning fork).
- **Forced vibration:** a body is made to vibrate by a **periodic external force** at the frequency of that force (the **driving/forcing frequency**); e.g. a table top vibrating when a struck tuning fork is pressed on it; a car's body vibrating with the engine.
- **Resonance:** when the **driving frequency equals the natural frequency** of the body, it vibrates with **maximum (very large) amplitude**.
- **Examples and applications:**
  - pushing a child on a swing at the right moments;
  - **resonance tube** (an air column resonating with a tuning fork; used to find the speed of sound);
  - tuning a **radio** (the circuit's natural frequency is adjusted to match the station's);
  - musical instruments (the sound box resonates);
  - microwave ovens (water molecules resonate);
  - glasses shattered by a singer's note.
- **Dangers:** bridges can collapse when the wind or marching soldiers drive them at their natural frequency (soldiers **break step** when crossing a bridge; the Tacoma Narrows bridge collapse of 1940); machinery and building parts can be damaged; resonance in car parts causes rattles.

## Common traps
- **S.H.M.: acceleration ∝ displacement and directed towards the equilibrium point (a = −ω²x).**
- **Maximum speed (ωA) at the centre; maximum acceleration (ω²A) at the extremes.** At the centre a = 0; at the extremes v = 0.
- **Pendulum period T = 2π√(l/g): independent of the mass and of small amplitudes.**
- **\(T \propto \sqrt{l}\)**: four times the length → twice the period.
- **Spring T = 2π√(m/k)**: does not depend on g.
- **Energy ∝ amplitude²**; damping reduces the amplitude, not the period (much).
- **Resonance: driving frequency = natural frequency → maximum amplitude.**

## Quick revision
- Definition (a = −ω²x) and examples.
- Amplitude, period, frequency, ω = 2πf, x = A sin ωt.
- v = ω√(A² − x²), v_max = ωA; a_max = ω²A.
- \(T = 2\pi \sqrt{l/g}\); T² vs l graph to find g; \(T = 2\pi \sqrt{m/k}\).
- Energy interchange; \(E = \tfrac{1}{2}m\omega^{2}A^{2}\); damping.
- Free and forced vibration; resonance; uses and dangers.

=== Easy ways to remember ===
## In one minute
- **S.H.M. = pulled back to the middle, harder the further you go** (\(a = -\omega^{2}x\)).
- **Fast in the middle, stopped at the ends.**
- **Pendulum: T = 2π√(l/g), mass doesn't matter.**

=== Step: What S.H.M. means ===
## Definition 🧠 "Always pulled Home, and harder the farther away"
- **\(a = -\omega^{2}x\)**: acceleration ∝ displacement, towards the centre.
- Examples: **pendulum, mass on a spring, tuning fork, bobbing test tube, U-tube liquid**.
- **Amplitude** = max displacement; **period T** = time for one oscillation; **\(f = 1/T\)**; **\(\omega = 2\pi f\)**.
- 20 swings in 40 s → T = **2 s**, f = **0.5 Hz**.
- **Key points:** in S.H.M. the acceleration is proportional to the displacement and points back to the centre. Amplitude = the largest displacement; period = time for one full swing.
- ⚡ 10 oscillations in 8.0 s → T = **0.8 s**, f = **1.25 Hz**.
- **Watch out:** one oscillation is there **and back**, not just from one end to the other.

=== Step: Speed and acceleration ===
## Where things peak 🧠 "Speed Centre, Acceleration Ends"
- **\(v = \omega \sqrt{A^{2} - x^{2}}\)**; **v_max = ωA** at the centre; **v = 0** at the ends.
- **\(a = -\omega^{2}x\)**; **a_max = ω²A** at the ends; **a = 0** at the centre.
- A = 0.1 m, T = 2 s → ω = π, v_max = **0.314 m/s**, a_max = **0.99 m/s²**.
- **Formula:** v_max = ωA at the centre; a_max = ω²A at the ends; \(\omega = 2\pi /T\).
- ⚡ T = 0.02 s, A = 0.25 m → **≈ 78.5 m/s** at the centre.
- **Watch out:** at the ends the speed is zero but the acceleration is greatest.

=== Step: Pendulums and springs ===
## Periods 🧠 "Pendulum: Length over g. Spring: Mass over k"
- **Pendulum T = 2π√(l/g)**: no mass, small angles; l = 1 m → **2 s**.
- **4 × length → 2 × period**; plot **T² vs l**, g = 4π²/slope.
- **Spring T = 2π√(m/k)**: 0.4 kg, 40 N/m → **0.63 s**.
- Clock slow in heat (longer l), at the equator or on the moon (smaller g).
- **Formula:** \(T = 2\pi \sqrt{L/g}\); \(T = 2\pi \sqrt{m/k}\).
- ⚡ Length doubled → 2.0 s becomes **2.83 s**. ⚡ 17.0 s → 8.5 s after shortening 1.5 m → L = **2 m**.
- **Watch out:** the bob's mass does not change a pendulum's period.

=== Step: Energy and resonance ===
## Energy and resonance 🧠 "KE in the middle, PE at the ends; Match the frequency, Max the amplitude"
- KE max at the centre, PE max at the ends; **\(E = \tfrac{1}{2}kA^{2}\)** (∝ A²).
- **Damping** shrinks the amplitude (shock absorbers).
- **Forced vibration** follows the driver; **resonance** when driving f = natural f → huge amplitude.
- Uses: radio tuning, resonance tube, instruments. Dangers: bridges (soldiers **break step**).

## Quick summary
- Definition and terms of S.H.M.
- Velocity and acceleration; v_max and a_max.
- Pendulum and spring periods.
- Energy, damping, forced vibration and resonance.

## Quick revision: memory hooks
- 🧠 **"Always pulled home, harder the further":** \(a = -\omega^{2}x\).
- 🧠 **"Speed at the Centre, Stop at the ends; Acceleration at the ends."**
- 🧠 **"Pendulum: Length Leads, mass doesn't matter."** \(T = 2\pi \sqrt{L/g}\).
- 🧠 **"Four times the length, twice the period."**
- 🧠 **"Same length, same swing"** (Barton's pendulums resonate).
- 🧠 **"Break step on the bridge."**

## Quick revision: relationships
- **\(T = 1/f\); \(\omega = 2\pi /T\); \(a = -\omega^{2}x\); v_max = ωA; a_max = ω²A.**
- **Pendulum T = 2π√(L/g); spring T = 2π√(m/k).**
"""

N['Gravitational field'] = r"""
## Newton's law of universal gravitation
- **Law:** **every particle of matter in the universe attracts every other particle with a force that is directly proportional to the product of their masses and inversely proportional to the square of the distance between their centres**:
  - **\(F = G m_{1}m_{2} \div r^{2}\)**
  - **G = universal gravitational constant = 6.67 × 10⁻¹¹ N m² kg⁻²**.
- Gravitational force is **always attractive**, acts along the line joining the centres, and is the **weakest** of the fundamental forces (noticeable only for very large masses like planets).
- **Inverse square law:** doubling the distance makes the force **one quarter**; tripling it makes it one ninth; halving it makes it four times.
  - Example: two 1000 kg masses 1 m apart: F = 6.67 × 10⁻¹¹ × 10⁶ ÷ 1 = **6.67 × 10⁻⁵ N** (tiny).

## Gravitational field and field strength
- A **gravitational field** is the **region around a mass in which another mass experiences a gravitational force**. **Field lines** around the earth point radially **inward** (towards its centre).
- **Gravitational field strength (g)** at a point is the **force per unit mass** placed there: **\(g = F \div m\)**; unit **N kg⁻¹** (equivalent to m s⁻²); it is the same as the **acceleration due to gravity**.
- At the earth's surface: \(mg = GMm \div R^{2}\) → **\(g = GM \div R^{2}\)** (M = mass of the earth ≈ 6 × 10²⁴ kg; R = radius ≈ 6.4 × 10⁶ m) → **g ≈ 9.8 m s⁻²**.
  - So **\(GM = gR^{2}\)** (a useful substitution).
  - **Mass of the earth M = gR² ÷ G** ≈ 9.8 × (6.4 × 10⁶)² ÷ 6.67 × 10⁻¹¹ ≈ **6.0 × 10²⁴ kg** ("weighing the earth").
- **Above the earth's surface** (height h): **\(g' = GM \div (R + h)^{2}\)** → g decreases with height; at a distance **2R from the centre** \((h = R)\), \(g' = g \div 4\).
- **Inside the earth**, g decreases towards the centre and is **zero at the centre**.

## Variation of g on the earth's surface
- **g is greater at the poles (≈ 9.83 m s⁻²) than at the equator (≈ 9.78 m s⁻²)** because:
  - the earth is **flattened at the poles** (an oblate spheroid): the polar radius is smaller, so the poles are nearer the centre;
  - the **earth's rotation**: at the equator, part of the gravitational pull provides the centripetal force for the rotation, reducing the effective g; at the poles there's no such effect.
- g also **decreases with altitude** (mountains) and **with depth** (mines), and varies slightly with local rocks (used in mineral prospecting).
- So a body **weighs more at the poles** than at the equator; its **mass is the same everywhere**.

## Mass and weight

| Mass | Weight |
|---|---|
| Quantity of matter in a body | Force of gravity on a body (W = mg) |
| Scalar | Vector (acts towards the centre of the earth) |
| Unit: kilogram (kg) | Unit: newton (N) |
| Constant everywhere | Varies with g (less on the moon, at the equator, at altitude) |
| Measured with a beam balance | Measured with a spring balance |
| Measure of inertia | Can be zero (in free fall/orbit) |

- On the **moon**, g ≈ 1.6 m s⁻² (about **one-sixth** of the earth's): a 60 kg astronaut has a mass of 60 kg but weighs about 100 N instead of 600 N.

## Gravitational potential and conservative fields
- **Gravitational potential (V)** at a point is the **work done in bringing a unit mass from infinity to that point**: **\(V = -GM \div r\)**; unit **J kg⁻¹**. It is **negative** (work is done by the field as the mass is brought in; potential is zero at infinity and decreases towards the mass).
- **Potential energy** of mass m at distance r: **\(U = -GMm \div r\)**. Near the surface, the change in PE when raised through h is **mgh**.
- **Conservative fields:** a field in which the **work done in moving a body between two points is independent of the path taken** (and the work done round a closed path is zero); mechanical energy is conserved. **Gravitational and electrostatic fields are conservative.**
- **Non-conservative forces:** the work done **depends on the path**; energy is lost as heat; e.g. **friction, air resistance, viscous drag**.

## Escape velocity
- The **escape velocity** is the **minimum velocity with which a body must be projected from the earth's surface so that it escapes completely from the earth's gravitational field** (never returns).
- KE = the work needed to reach infinity: \(\tfrac{1}{2}mv^{2} = GMm \div R\) → **v_e = √(2GM ÷ R) = √(2gR)**.
  - For the earth: v_e = √(2 × 9.8 × 6.4 × 10⁶) ≈ **11.2 km/s** (1.12 × 10⁴ m/s).
  - It **does not depend on the mass** of the body.
  - The moon's escape velocity (≈ 2.4 km/s) is so low that gas molecules escape easily, so the **moon has no atmosphere**.

## Satellites, orbits and weightlessness
- For a satellite of mass m orbiting at radius r, gravity provides the centripetal force: **\(GMm \div r^{2} = mv^{2} \div r\)** → **orbital speed v = √(GM ÷ r)**; for a low orbit near the surface (r ≈ R), **v = √(gR) ≈ 7.9 km/s**.
- **Period of the orbit:** T = 2πr ÷ v = **2π√(r³ ÷ GM)**: so **\(T^{2} \propto r^{3}\)** (**Kepler's third law**).
- **Kepler's laws:** (1) planets move in **ellipses** with the sun at one focus; (2) the line joining a planet to the sun **sweeps out equal areas in equal times**; (3) **\(T^{2} \propto r^{3}\)**.
- A **parking (geostationary) orbit** is an orbit in which a satellite has a **period of 24 hours**, the same as the earth's rotation, and moves **in the same direction (west to east) over the equator**, so it **stays above the same point** on the earth: radius about **42 000 km** from the centre (≈ 36 000 km above the surface). Used for **communication (telephone, TV broadcasting, internet)** and weather satellites.
- **Weightlessness:** an astronaut in an orbiting spacecraft (or in a freely falling lift) feels **weightless** because she and the craft are **falling freely together** with the same acceleration (g), so there is **no reaction force** from the floor. Gravity still acts (it provides the centripetal force); the **apparent weight is zero**. Similar effects: a person in a lift whose cable has broken; a diver at the top of a dive.
- **Uses of satellites:** communication, weather forecasting, navigation (GPS), surveying and mapping, spying/military, scientific research (telescopes in space).

## Common traps
- **F = Gm₁m₂/r²: inverse square**; double r → F ÷ 4.
- **G = 6.67 × 10⁻¹¹ N m² kg⁻²** is universal; **g** varies.
- **\(g = GM/R^{2}\)**; \(GM = gR^{2}\); **g is zero at the centre of the earth**.
- **g is greater at the poles** (smaller radius, no rotation effect).
- **Mass is constant; weight = mg changes.**
- **Gravitational potential is negative** (zero at infinity).
- **Escape velocity = √(2gR) ≈ 11.2 km/s**, independent of mass; orbital speed near the surface = √(gR) ≈ 7.9 km/s.
- **Geostationary: period 24 h, over the equator, west to east.**
- **Weightlessness is due to free fall, not to the absence of gravity.**
- **Gravitational and electrostatic fields are conservative; friction is non-conservative.**

## Quick revision
- Newton's law of gravitation; G; the inverse square law.
- Field, field strength g = F/m; \(g = GM/R^{2}\); variation of g with height, depth, latitude.
- Mass vs weight table.
- Gravitational potential V = −GM/r; conservative and non-conservative fields.
- Escape velocity √(2gR); orbital speed √(GM/r); \(T^{2} \propto r^{3}\); Kepler's laws.
- Parking orbits; weightlessness; uses of satellites.

=== Easy ways to remember ===
## In one minute
- **F = Gm₁m₂/r²**: twice as far → a quarter of the pull.
- **\(g = GM/R^{2}\)**: biggest at the poles, zero at the centre.
- **Escape 11.2 km/s; geostationary 24 h; weightless because falling.**

=== Step: The law of gravitation ===
## Gravitation 🧠 "Masses multiply, distance squared divides"
- **\(F = Gm_{1}m_{2} \div r^{2}\)**, G = **6.67 × 10⁻¹¹ N m² kg⁻²**, always attractive.
- **Inverse square:** 2r → F/4; 3r → F/9; r/2 → 4F.
- Field strength **\(g = F/m\)** (N/kg) = acceleration due to gravity.
- **g = GM/R² ≈ 9.8 m/s²**; \(GM = gR^{2}\); mass of the earth ≈ 6 × 10²⁴ kg.

=== Step: How g varies ===
## g changes 🧠 "Poles are Plump with g"
- **g is larger at the poles** (closer to the centre, no rotation effect) than at the equator.
- g falls with **height**: \(g' = GM/(R + h)^{2}\); \(at h = R, g/4\).
- g falls with **depth**: **zero at the centre**.
- **Mass constant; weight = mg changes**; the moon's g ≈ 1/6 of the earth's.

=== Step: Potential and escape ===
## Escape 🧠 "Root 2gR to get free"
- **\(V = -GM/r\)** (J/kg), negative, zero at infinity.
- **Conservative fields** (gravity, electric): work doesn't depend on the path; **friction** is non-conservative.
- **Escape velocity v = √(2gR) ≈ 11.2 km/s**, mass doesn't matter.
- The moon's low escape velocity → **no atmosphere**.

=== Step: Satellites and weightlessness ===
## Orbits 🧠 "Gravity is the string that whirls the satellite"
- GMm/r² = mv²/r → **\(v = \sqrt{GM/r}\)**; near the surface **√(gR) ≈ 7.9 km/s**.
- **\(T^{2} \propto r^{3}\)** (Kepler's third law); planets move in ellipses; equal areas in equal times.
- **Parking orbit:** **24 h**, over the equator, west → east, ≈ 36 000 km up: TV and phone satellites.
- **Weightless** in orbit because astronaut and craft **fall freely together**, not because gravity is gone.

## Quick summary
- Newton's law of gravitation; field strength g.
- Variation of g; mass vs weight.
- Potential, conservative fields, escape velocity.
- Satellites, geostationary orbits, weightlessness.

## Quick revision: memory hooks
- 🧠 **"Double the distance, quarter the pull."**
- 🧠 **"G is Global, g is local."**
- 🧠 **"Mass stays, weight weighs":** mass is the same on the moon; weight is a sixth.
- 🧠 **"Poles pull hardest."**
- 🧠 **"Escape is root two g R" (≈ 11 km/s).**
- 🧠 **"Orbiting = falling forever"** (weightlessness).

## Quick revision: relationships
- **F = Gm₁m₂/r²; \(g = GM/R^{2}\); \(W = mg\).**
- **g at height h: \(g' = g R^{2}/(R + h)^{2}\).**
- **Escape v = √(2gR); orbital v = √(GM/r).**
"""
