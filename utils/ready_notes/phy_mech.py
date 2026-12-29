"""Physics notes: equilibrium, moments, centre of gravity, friction, machines, elasticity."""

N = {}

N['Equilibrium of particles'] = r"""
## Equilibrium of coplanar forces
- A body (particle) is in **equilibrium** when the **resultant of all the forces acting on it is zero**: it remains **at rest** (static equilibrium) or moves with **uniform velocity** (dynamic equilibrium).
- **Coplanar forces** act in the **same plane**. **Concurrent forces** act through the **same point** (a particle).
- **Condition for a particle:** the vector sum of the forces is zero: **ΣFₓ = 0 and ΣF_y = 0** (the sum of the horizontal components is zero, and so is the sum of the vertical components). Equivalently, the forces up = forces down and forces left = forces right.

## Resultant and equilibrant
- The **resultant** is the single force that has the same effect as all the forces together.
- The **equilibrant** is the single force that, added to the system, keeps it in equilibrium: it is **equal in magnitude but opposite in direction to the resultant** (and acts along the same line).
  - Example: forces of 3 N (east) and 4 N (north) act on a particle: resultant = **5 N** at 53.1° north of east; the equilibrant is **5 N** pointing at 53.1° **south of west**.
- For **three forces in equilibrium**, **each force is the equilibrant of the other two**.

## Parallelogram, triangle and polygon of forces
- **Parallelogram law:** if two forces acting at a point are represented in magnitude and direction by the **adjacent sides of a parallelogram**, their resultant is represented by the **diagonal through that point**: **\(R^{2} = P^{2} + Q^{2} + 2PQ \cos \theta\)**.
- **Triangle of forces:** **if three forces acting at a point are in equilibrium, they can be represented in magnitude and direction by the three sides of a triangle taken in order** (head to tail, forming a closed triangle). Conversely, if three forces can be so represented, they are in equilibrium.
  - **Three forces in equilibrium must be coplanar and concurrent** (their lines of action meet at a point) or parallel.
- **Polygon of forces:** for **more than three** forces in equilibrium, the force vectors drawn head to tail form a **closed polygon**. If the polygon does not close, the closing side (from the tail of the first to the head of the last) gives the **resultant**.

## Lami's theorem
- **Lami's theorem:** **if three forces acting at a point are in equilibrium, each force is proportional to the sine of the angle between the other two**:
  - **\(P \div \sin \alpha = Q \div \sin \beta = R \div \sin \gamma\)**, where α is the angle between Q and R, β the angle between P and R, γ the angle between P and Q.
- **Worked example:** a 20 N weight hangs from two strings making angles of 30° and 60° with the horizontal (the strings are at 90° to each other). The angle between T₁ (at 30° to the horizontal) and the weight is 120°; between T₂ (at 60°) and the weight is 150°; between T₁ and T₂ is 90°.
  - \(T_{1} \div \sin 150^\circ = T_{2} \div \sin 120^\circ = 20 \div \sin 90^\circ\) → **T₁ = 20 × 0.5 = 10 N**; **T₂ = 20 × 0.866 = 17.3 N**.
  - Check by resolving: horizontally T₁ cos 30° = T₂ cos 60° (8.66 = 8.66 ✓); vertically T₁ sin 30° + T₂ sin 60° = 5 + 15 = 20 N ✓.
- **Resolution method (always works):** resolve every force horizontally and vertically; set ΣFₓ = 0 and ΣF_y = 0; solve the equations.
  - Example: a 10 kg mass hangs by two strings each making **60° with the vertical** (symmetrical): 2T cos 60° = 100 N → **T = 100 N** (each string's tension equals the weight here!). For strings at 30° to the vertical: \(2T \cos 30^\circ = 100\) → T = **57.7 N**. The **wider the angle** between the strings, the **greater the tension** (a washing line pulled tight can never be perfectly horizontal).
- **Body on a smooth inclined plane** held by a force parallel to the plane: the force = **W sin θ**; the normal reaction = **W cos θ**.
  - Example: a 50 N box held on a smooth 30° slope: force needed = 50 sin 30° = **25 N**; reaction = 50 cos 30° = **43.3 N**.

## Common traps
- **Equilibrium means the resultant force is zero** (at rest or uniform velocity), not that no forces act.
- **Equilibrant = equal and opposite to the resultant.**
- **Triangle of forces: three forces in equilibrium form a closed triangle (head to tail).**
- **Lami: each force ÷ sin(angle between the other two) is the same.** Use the angle **between the other two forces**, not the angle with the horizontal.
- **Three forces in equilibrium are concurrent** (or parallel).
- **Wider angle between supporting strings → bigger tension.**
- **Inclined plane: W sin θ along the slope, W cos θ perpendicular to it.**

## Quick revision
- Equilibrium of a particle: ΣFₓ = 0, ΣF_y = 0.
- Resultant and equilibrant.
- Parallelogram law; triangle of forces; polygon of forces.
- Lami's theorem; resolution method; symmetric strings; inclined planes.

=== Easy ways to remember ===
## In one minute
- **Equilibrium: all the forces add to zero** (up = down, left = right).
- **Three balanced forces close a triangle** and obey **Lami**.
- **Equilibrant = the resultant turned round.**

=== Step: Resultant and equilibrant ===
## Balanced forces 🧠 "Equilibrant = Equal and opposite"
- Equilibrium: **ΣFₓ = 0 and ΣF_y = 0**.
- 3 N east + 4 N north → resultant **5 N**; equilibrant **5 N** the opposite way.
- In a trio of balanced forces, each is the equilibrant of the other two.

=== Step: Triangle and polygon of forces ===
## Closing shapes 🧠 "Head to tail and back home = balanced"
- **Three forces in equilibrium** → a **closed triangle** taken in order.
- **More forces** → a **closed polygon**.
- If the shape doesn't close, the closing side is the **resultant**.
- Balanced three forces must **meet at a point** (or be parallel).

=== Step: Lami's theorem and resolving ===
## Lami 🧠 "Each force over the sine of the angle Opposite (between the other two)"
- **P/sin α = Q/sin β = R/sin γ.**
- 20 N hung by strings at 30° and 60° → **10 N and 17.3 N**.
- Or resolve: horizontals balance, verticals balance.
- Two strings at 60° to the vertical holding 100 N → **100 N each**; wider angle → bigger tension.

## Quick summary
- Conditions for equilibrium of a particle.
- Resultant and equilibrant.
- Triangle and polygon of forces.
- Lami's theorem and resolution.

## Quick revision: memory hooks
- 🧠 **"Equilibrium = zero resultant"**: up = down, left = right.
- 🧠 **"Equilibrant is the Exact opposite of the resultant."**
- 🧠 **"Same way, biggest; opposite, smallest."**
- 🧠 **"5-12-13 means 90°."**
- 🧠 **Lami: "each force over sine of the angle facing it."**

## Quick revision: relationships
- **\(R^{2} = A^{2} + B^{2} + 2AB \cos \theta\); Lami: F₁/sin α = F₂/sin β = F₃/sin γ.**
"""

N['Principle of moments'] = r"""
## Moment of a force
- The **moment of a force** about a point (pivot/fulcrum) is the **turning effect** of the force: **moment = force × perpendicular distance from the pivot to the line of action of the force**: **\(M = F \times d\)**; unit **newton metre (N m)**; a vector (clockwise or anticlockwise).
- The moment is **largest when the force is perpendicular** to the lever; if the force acts at an angle θ to the lever, **moment = F × d sin θ** (only the perpendicular component turns it). A force whose line of action passes **through the pivot** has **zero moment**.
- **Examples:** a door handle is placed **far from the hinges** (large d → large moment for a small force); a long spanner loosens a tight nut more easily; a see-saw; a wheelbarrow; opening a bottle with an opener.
  - Example: a force of 20 N applied perpendicularly 0.5 m from the hinge: moment = **10 N m**. Applied at 30° to the door: 20 × 0.5 × sin 30° = **5 N m**.

## The principle of moments
- **Principle of moments:** **when a body is in equilibrium, the sum of the clockwise moments about any point equals the sum of the anticlockwise moments about the same point**.
- **Worked examples:**
  - a uniform metre rule is balanced at its 50 cm mark; a 2 N weight hangs at the 20 cm mark (30 cm from the pivot). Where must a 3 N weight hang to balance it? 2 × 30 = 3 × d → **d = 20 cm** on the other side, at the **70 cm mark**;
  - **see-saw:** a 400 N boy sits 1.5 m from the pivot; how far from the pivot must a 300 N girl sit on the other side? 400 × 1.5 = 300 × d → **d = 2 m**;
  - **uniform rule balanced off-centre:** a uniform metre rule balances at the 40 cm mark when a 0.5 N weight hangs at the 10 cm mark. Its weight W acts at the 50 cm mark (its centre): 0.5 × 30 = W × 10 → **W = 1.5 N** (this is how to find the weight of a rule);
  - **a beam on two supports:** a uniform 6 m plank weighing 200 N rests on supports at its ends, and a 400 N man stands 2 m from end A. Moments about A: R_B × 6 = 200 × 3 + 400 × 2 = 1400 → **R_B = 233.3 N**; R_A = 600 − 233.3 = **366.7 N** (the nearer support carries more).

## The moment of a couple (torque)
- A **couple** is a pair of **equal, parallel, opposite forces whose lines of action do not coincide**. It produces **rotation only** (no translation, because the resultant force is zero).
- **Moment of a couple (torque) = one of the forces × the perpendicular distance between them**: **\(\tau = F \times d\)**.
  - Example: two forces of 10 N act on opposite ends of a steering wheel of diameter 0.4 m: torque = 10 × 0.4 = **4 N m**.
- **Examples of couples:** turning a **steering wheel**, turning a **tap** or a key, winding a clock, opening a bottle top, a screwdriver, the **coil of an electric motor** in a magnetic field, a compass needle in the earth's field.
- The moment of a couple is the **same about any point**.

## Applications of moments: levers
- A **lever** is a rigid bar that turns about a pivot (fulcrum); a small **effort** overcomes a large **load** when the effort is farther from the pivot. **Load × load distance = effort × effort distance** (ideal lever).
- **Classes of levers:**
  - **first class (fulcrum between load and effort):** see-saw, crowbar, pliers, scissors, pair of pincers, claw hammer pulling a nail, beam balance;
  - **second class (load between fulcrum and effort):** **wheelbarrow**, bottle opener, nutcracker, the oar of a boat, a door;
  - **third class (effort between fulcrum and load):** **forearm (biceps)**, fishing rod, tongs, tweezers, a broom, a sugar tongs (they magnify distance moved, not force: MA < 1).
- **Other applications:** the beam balance and the steelyard; cranes (counterweights); a spanner; the human body's joints; balancing a ladder; door handles far from the hinges.

## Common traps
- **Moment = force × perpendicular distance** from the pivot (N m); a force through the pivot has no moment.
- **At an angle: F × d × sin θ.**
- **Principle of moments: clockwise moments = anticlockwise moments** about any point (for equilibrium).
- **A uniform rule's weight acts at its centre (50 cm mark).**
- **Couple = equal, parallel, opposite, non-coincident forces → rotation only; torque = F × distance between them.**
- **Wheelbarrow = second class; forearm = third class; see-saw/scissors = first class.**
- Use **distances from the pivot**, not the scale readings (70 cm mark − 50 cm = 20 cm).

## Quick revision
- Moment of a force = F × d (perpendicular distance); F d sin θ.
- Principle of moments; metre-rule, see-saw and plank problems; finding the weight of a rule.
- Couples and torque; examples.
- Levers: three classes with examples; other applications.

=== Easy ways to remember ===
## In one minute
- **Moment = Force × perpendicular distance** from the pivot.
- **Balanced: clockwise = anticlockwise.**
- **Couple: two equal opposite forces → pure turning.**

=== Step: Moment of a force ===
## Turning effect 🧠 "Far handle, easy door"
- **Moment = F × d** (perpendicular distance, N m).
- 20 N at 0.5 m → **10 N m**; at 30° → **5 N m** (× sin θ).
- A force through the pivot turns nothing.
- Long spanners and handles far from the hinges give big moments.

=== Step: Principle of moments ===
## Balancing 🧠 "Clockwise = Anticlockwise"
- **Sum of clockwise moments = sum of anticlockwise moments** (in equilibrium).
- 2 N at 30 cm from the pivot balances 3 N at **20 cm** on the other side.
- See-saw: 400 N × 1.5 m = 300 N × **2 m**.
- **Uniform rule's weight acts at 50 cm**: balance at 40 cm with 0.5 N at 10 cm → W = **1.5 N**.

=== Step: Couples and levers ===
## Couples and levers 🧠 "Lever classes 1-2-3: Fulcrum, Load, Effort in the middle (FLE)"
- **Couple:** equal, opposite, parallel forces → rotation; **torque = F × d** (steering wheel, tap, motor coil).
- **1st class (Fulcrum middle):** see-saw, scissors, crowbar, pliers.
- **2nd class (Load middle):** **wheelbarrow**, bottle opener, nutcracker.
- **3rd class (Effort middle):** **forearm**, tongs, tweezers, fishing rod.

## Quick summary
- Moment of a force; perpendicular distance.
- Principle of moments and calculations.
- Couples and torque.
- Levers and their classes.

## Quick revision: memory hooks
- 🧠 **"Moment = Force × perpendicular Distance" (\(M = Fd\)).**
- 🧠 **"Clockwise = Anticlockwise when it balances."**
- 🧠 **"A uniform rule hangs its weight at 50."**
- 🧠 **"A couple turns but never moves":** zero resultant force, non-zero torque.
- 🧠 **"Longer spanner, smaller push."**

## Quick revision: relationships
- **Moment = F × d; equilibrium: Σ clockwise = Σ anticlockwise, Σ up = Σ down.**
- **Couple: torque = F × (distance between the forces).**
"""

N['Equilibrium of rigid bodies'] = r"""
## Rigid bodies
- A **rigid body** is one whose shape and size do not change under the forces acting on it (the distances between its particles stay fixed). Unlike a particle, a rigid body can **move along (translate)** and **turn (rotate)**, so it needs two conditions for equilibrium.

## Conditions for equilibrium of a rigid body
- **Under parallel forces** (e.g. a beam with weights, a metre rule on a knife-edge):
  1. **the sum of the forces in one direction equals the sum of the forces in the opposite direction** (upward forces = downward forces): the **resultant force is zero**, so no translation;
  2. **the sum of the clockwise moments about any point equals the sum of the anticlockwise moments about that point** (principle of moments): the **resultant moment is zero**, so no rotation.
- **Under non-parallel (coplanar) forces:**
  1. **the vector sum of the forces is zero**: **\(\Sigma F_{x} = 0\)** and **ΣF_y = 0** (resolve forces horizontally and vertically);
  2. **the algebraic sum of the moments about any point is zero**: \(\Sigma M = 0\).
  3. For **three non-parallel forces**, their **lines of action must meet at a point** (be concurrent).
- **Tip:** take moments about a point through which an **unknown force passes** (that force then has zero moment), to reduce the number of unknowns.

## Worked examples
- **Uniform beam on two supports:** a uniform beam 4 m long weighing 100 N rests on two supports, one at each end. A 300 N load is placed 1 m from end A.
  - Upward = downward: R_A + R_B = 400 N.
  - Moments about A: R_B × 4 = 100 × 2 + 300 × 1 = 500 → **R_B = 125 N**; **R_A = 275 N**.
- **Uniform metre rule with weights:** a uniform metre rule of weight 1 N is pivoted at 30 cm, and a weight W hangs at the 10 cm mark to keep it horizontal. Moments about 30 cm: W × 20 = 1 × 20 → **W = 1 N**; the reaction at the pivot = 1 + 1 = **2 N**.
- **Ladder against a smooth wall** (non-parallel forces): a uniform ladder of weight W leans against a smooth wall (reaction S horizontal from the wall) with its foot on rough ground (normal reaction R up, friction F horizontal towards the wall). Then **\(R = W\)**, **\(F = S\)**, and taking moments about the foot: S × (height of the top) = W × (half the horizontal distance of the foot from the wall). A heavier man climbing higher needs **more friction** at the foot, so a ladder is more likely to **slip** when someone climbs near the top.
- **A sign hung from a hinged rod held by a cable:** resolve the cable tension into horizontal and vertical parts, take moments about the hinge to find the tension, then use ΣFₓ = 0 and ΣF_y = 0 for the hinge force.
- **Body hung from a string and a hinge (three forces):** the weight, the tension and the hinge reaction must **meet at one point**.

## Resolution and composition of forces
- **Composition** of forces = finding their **resultant** (combining them): by the **parallelogram law**, the **triangle/polygon** method, or by **components**: R = √((ΣFₓ)² + (ΣF_y)²), tan α = ΣF_y ÷ ΣFₓ.
- **Resolution** = splitting a force into **two perpendicular components**: **F cos θ and F sin θ** (θ measured from the x-axis).
- **Resultant of parallel forces:** for like parallel forces (same direction), the resultant = their sum, acting at a point found by moments; for unlike parallel forces, the difference.
  - Example: forces of 3 N and 5 N act upward 4 m apart: resultant = **8 N**; its position x from the 3 N force: 8x = 5 × 4 → **x = 2.5 m**.
- **Equilibrant:** the force equal and opposite to the resultant (and along the same line), which would keep the body in equilibrium.
- **Example (components):** forces of 10 N east, 6 N north and 2 N west act on a body: ΣFₓ = 10 − 2 = 8 N; ΣF_y = 6 N; resultant = √(64 + 36) = **10 N** at tan⁻¹(6/8) = **36.9° north of east**; the equilibrant is 10 N at 36.9° south of west.

## Common traps
- **Two conditions for a rigid body: resultant force = 0 AND resultant moment = 0.** A particle needs only the first.
- **Take moments about the point where an unknown force acts** to eliminate it.
- **Upward forces = downward forces** for parallel forces (reactions add up to the total weight).
- **The nearer support carries more of a load.**
- **Three non-parallel forces in equilibrium must be concurrent.**
- **Composition = combining into a resultant; resolution = splitting into components.**
- A uniform beam's weight acts at its **midpoint**.

## Quick revision
- Rigid bodies: translation and rotation.
- Conditions: parallel forces (ΣF = 0, ΣM = 0); non-parallel (ΣFₓ = 0, ΣF_y = 0, ΣM = 0; concurrency).
- Beams on supports, pivoted rules, ladders, hinged rods.
- Composition and resolution; resultant of parallel forces; equilibrant.

=== Easy ways to remember ===
## In one minute
- **No sliding (forces balance) and no turning (moments balance).**
- **Take moments where the unknown is** to kill it off.
- **Compose = combine; resolve = split.**

=== Step: The two conditions ===
## Two conditions 🧠 "No Slide, No Spin"
- **1. Resultant force = 0**: up = down (parallel) or ΣFₓ = 0, ΣF_y = 0.
- **2. Resultant moment = 0**: clockwise = anticlockwise about any point.
- Three non-parallel forces in equilibrium **meet at a point**.
- A particle needs only condition 1.

=== Step: Beams and supports ===
## Beam problems 🧠 "Moments about one end, then subtract from the total"
- 4 m beam, 100 N, 300 N load 1 m from A: R_B × 4 = 200 + 300 → **R_B = 125 N**, R_A = **275 N**.
- Uniform beam's weight acts at its **middle**.
- The **nearer support carries more**.
- Ladder: friction at the foot = wall reaction; climbing higher needs more friction.

=== Step: Composition and resolution ===
## Combine and split 🧠 "Compose = Combine, Resolve = Rip apart"
- **Resolve:** F cos θ and F sin θ.
- **Compose:** add components; R = √(ΣFₓ² + ΣF_y²): 8 N east + 6 N north → **10 N at 36.9°**.
- **Like parallel forces:** 3 N + 5 N, 4 m apart → **8 N**, 2.5 m from the 3 N.
- **Equilibrant** = equal and opposite to the resultant.

## Quick summary
- Conditions for equilibrium under parallel and non-parallel forces.
- Beam, rule and ladder problems.
- Composition and resolution; resultant and equilibrant.

## Quick revision: memory hooks
- 🧠 **"No push, no twist":** zero resultant force and zero resultant moment.
- 🧠 **"Supports share the load; moments split it."**
- 🧠 **"Down the slope is sine, into the slope is cosine."**
- 🧠 **"Upper string holds everything below it."**
"""

N['Centre of gravity and stability'] = r"""
## Centre of gravity
- The **centre of gravity (c.g.)** of a body is the **point through which the resultant weight of the body acts**, whatever its position. (The **centre of mass** is the point where the whole mass may be considered concentrated; in a uniform gravitational field the two coincide.)
- **Regular (uniform) bodies:** the c.g. is at the **geometric centre**:
  - uniform rod/metre rule: **at its midpoint**;
  - rectangle, square or parallelogram: at the **intersection of the diagonals**;
  - circle, sphere or ring: at the **centre** (for a ring, the c.g. is in empty space, not on the material);
  - **triangle: at the intersection of the medians** (the centroid), **one-third of the way up from each side**;
  - cylinder: at the midpoint of its axis; **cone: on the axis, one-quarter of the height from the base**.
- The c.g. may lie **outside the material** of the body (a ring, a horseshoe, a bent wire, a hollow ball, a chair).
- **Finding the c.g. of an irregular lamina (plumb-line method):** suspend the lamina freely from a hole near its edge, hang a **plumb line** from the same point and mark the vertical line on the lamina; repeat from **two or three other holes**. The c.g. is where the lines **intersect**. (A freely suspended body comes to rest with its **c.g. vertically below the point of suspension**.)
- **Balancing method:** balance a rod or lamina on a knife-edge: the c.g. lies above the edge.
- **By moments:** for a composite body, Σ(weight × distance) = total weight × position of the c.g.
  - Example: a uniform 1 m rod of weight 2 N with a 3 N load fixed at one end: c.g. from that end: 5x = 2 × 0.5 → **x = 0.2 m**.

## States of equilibrium
- **Stable equilibrium:** when the body is **slightly displaced** (tilted), **its c.g. rises** and it **returns to its original position** when released. E.g. a cone standing on its **base**, a ball in a bowl, a book lying flat, a pendulum bob at rest, a racing car, a Bunsen burner.
- **Unstable equilibrium:** when slightly displaced, **its c.g. falls** (lowers) and it **moves further away** from its original position (topples). E.g. a cone balanced on its **apex (tip)**, a pencil on its point, a ball on top of an inverted bowl, a stick balanced upright on a finger.
- **Neutral equilibrium:** when displaced, **its c.g. stays at the same height** and it **remains in its new position**. E.g. a cone lying on its **side (curved surface)**, a ball (sphere) on a flat table, a cylinder lying on its side, a rolling egg on its side.
- **Rule of toppling:** a body **topples** when the **vertical line through its c.g. falls outside its base**; it returns while the line stays within the base.

## Stability
- **Stability** is the ability of a body to remain in (or return to) stable equilibrium when displaced. A body is **more stable** when:
  1. its **centre of gravity is low**;
  2. its **base is wide (broad)**.
- **Applications:**
  - **racing cars** are built low and wide; **buses** carry heavy luggage low, not on the roof (a loaded roof raises the c.g. and makes buses topple on bends);
  - **Bunsen burners, table lamps, standing fans, wine glasses** have heavy, broad bases;
  - **tightrope walkers** carry long poles (to control their balance);
  - a man carrying a heavy bucket in one hand leans the other way (to keep his c.g. above his feet);
  - **boats and ships** carry **ballast** low in the hull; passengers should not stand up in a canoe;
  - a **double-decker bus** is tilt-tested: it should not topple at an angle of 28° with the top deck loaded;
  - a person stands with feet apart on a moving bus; a toddler falls easily (high c.g., small base);
  - **"balancing toys"** (the weighted bird or tumbler doll) have their c.g. **below** the pivot, so they always return upright;
  - **pregnant women and porters** lean backward to keep the c.g. above the feet.

## Common traps
- **The c.g. is where the whole weight seems to act**; it can be **outside** the body (ring, horseshoe).
- **Triangle: intersection of medians**; uniform rod: midpoint; cone: ¼ of the height from the base.
- **Plumb line: c.g. is where the vertical lines from two or more suspension points cross.**
- **Stable: c.g. rises when tilted, returns. Unstable: c.g. falls, topples. Neutral: c.g. stays level, stays put.**
- **Cone on base = stable; on apex = unstable; on side = neutral.**
- **Low c.g. + wide base = more stable.**
- **Topples when the vertical through the c.g. falls outside the base.**

## Quick revision
- Definition of c.g. (and centre of mass); positions for regular shapes.
- Plumb-line method; balancing; calculation by moments.
- Stable, unstable and neutral equilibrium (cone examples); the toppling rule.
- Stability factors (low c.g., wide base) and applications.

=== Easy ways to remember ===
## In one minute
- **c.g. = the point where all the weight acts.**
- **Tilt it: c.g. up → stable; c.g. down → unstable; c.g. level → neutral.**
- **Low and wide = steady.**

=== Step: Finding the centre of gravity ===
## Centre of gravity 🧠 "Hang it twice, where the lines cross is the spot"
- **Regular shapes:** geometric centre; rod midpoint; **triangle = medians cross**; cone ¼ up from the base.
- **Irregular lamina:** hang from 2–3 points with a **plumb line**; lines cross at the c.g.
- Can lie **outside the material** (ring, horseshoe).
- By moments: 2 N rod + 3 N at one end → c.g. **0.2 m** from that end.

=== Step: The three kinds of equilibrium ===
## Equilibrium 🧠 "Cone: Base = Stable, Apex = Unstable, Side = Neutral"
- **Stable:** tilt → c.g. **rises** → comes back (book flat, ball in a bowl).
- **Unstable:** tilt → c.g. **falls** → topples (pencil on its point).
- **Neutral:** tilt → c.g. **level** → stays (ball on a table, cone on its side).
- Topples when the **vertical from the c.g. leaves the base**.

=== Step: Making things stable ===
## Stability 🧠 "Low and Wide wins"
- **Low c.g. + wide base** → more stable.
- Racing cars low and wide; Bunsen burners and lamps with heavy bases.
- Don't pile luggage on bus roofs; ships carry **ballast** low.
- Balancing toys have the c.g. **below** the pivot.

## Quick summary
- Centre of gravity: definition and finding it.
- Stable, unstable and neutral equilibrium.
- Stability and its applications.

## Quick revision: memory hooks
- 🧠 **"Stable: rises and returns. Unstable: falls and fails. Neutral: stays the same."**
- 🧠 **"Valley stable, hilltop unstable, flat neutral."**
- 🧠 **"Cone: on its base stable, on its tip unstable, on its side neutral."**
- 🧠 **"Low and wide is hard to tip."**
- 🧠 **"Stable PE is least; unstable PE is most."**
"""

N['Friction'] = r"""
## What friction is
- **Friction** is the **force that opposes the relative motion (or attempted motion) between two surfaces in contact**. It acts **parallel to the surfaces** and **opposite to the direction of motion** (or of the tendency to move).
- It arises because surfaces are **rough at the microscopic level**: their tiny irregularities interlock, and the molecules at the points of contact attract one another (adhesion).

## Static and dynamic friction
- **Static friction:** the friction that acts when a body is **at rest** but a force tries to move it; it grows to match the applied force up to a maximum.
- **Limiting friction:** the **maximum static friction**, acting when the body is **just about to move** (on the point of sliding).
- **Dynamic (kinetic/sliding) friction:** the friction acting when the body **is sliding**; it is **slightly less than limiting friction** (it is easier to keep a body moving than to start it moving).
- **Rolling friction** (balls, wheels) is **much less than sliding friction**, which is why wheels and ball bearings are used.

## Laws of solid friction
1. Friction **opposes relative motion** between surfaces in contact.
2. Friction **depends on the nature of the surfaces** (rough or smooth; the materials).
3. Friction is **independent of the area of contact** (for the same normal reaction).
4. **Limiting friction is directly proportional to the normal reaction** between the surfaces: **\(F \propto R\)**.
5. **Dynamic friction is (almost) independent of the speed** of sliding (for moderate speeds), and is less than limiting friction.

## Coefficient of friction
- The **coefficient of limiting (static) friction μ = limiting friction ÷ normal reaction**: **\(\mu = F \div R\)**; it has **no unit** and is usually less than 1. The **coefficient of dynamic (kinetic) friction** μₖ = dynamic friction ÷ normal reaction (slightly less than μ).
- On a horizontal surface, **\(R = mg\)** (weight), so **\(F = \mu mg\)**.
- **Worked examples:**
  - a 5 kg block needs a horizontal force of 20 N to just start moving (g = 10): μ = 20 ÷ 50 = **0.4**;
  - a 10 kg box on a floor with μ = 0.3 is pushed with 50 N: friction = 0.3 × 100 = 30 N; resultant = 20 N; a = 20 ÷ 10 = **2 m s⁻²**;
  - a 2000 kg car brakes on a road with μ = 0.5: maximum deceleration = μg = **5 m s⁻²**.
- **Inclined plane method:** place a block on a plane and **raise the plane slowly until the block just begins to slide**; at that angle θ (the **angle of friction/repose**), **\(\mu = \tan \theta\)**.
  - Proof: down the plane, mg sin θ = F; perpendicular, R = mg cos θ → μ = F/R = **tan θ**.
  - Example: a block just slides when the plane is at 30°: μ = tan 30° = **0.58**.
- **Horizontal-plane method:** pull a block with a spring balance (or by a string over a pulley with weights) and read the force at which it just starts moving; plot F against R for different loads: the slope = μ.
- **Body pulled up a rough slope:** the force needed = mg sin θ + μmg cos θ; down the slope, friction acts upward.

## Advantages and disadvantages of friction
- **Advantages (friction is useful):**
  - **walking and running** (without friction we would slip);
  - **brakes** of vehicles and bicycles; tyres gripping the road (treads);
  - **writing** with a pen, pencil or chalk;
  - **holding** objects; **nails and screws** stay in wood; knots in ropes hold;
  - **belts and pulleys**, the clutch of a car, matches lighting (heat from friction), sandpaper and grinding;
  - stopping cars on ice by spreading sand.
- **Disadvantages:**
  - **wear and tear** of moving parts (tyres, shoe soles, engine parts);
  - produces **heat** in machines (wasted energy, overheating);
  - **reduces efficiency** of machines (extra effort is needed);
  - causes noise; makes it harder to move things.

## Reducing friction
- **Lubrication** (oil, grease, graphite) between moving parts.
- **Ball bearings and roller bearings** (rolling friction is smaller than sliding friction); **wheels** and rollers.
- **Polishing/smoothing** surfaces.
- **Streamlining** (aerodynamic shapes of cars, aeroplanes, boats, fish and birds) to reduce air and water resistance.
- **Air cushions** (hovercraft) and magnetic levitation; using **soapy water** or talc; using PTFE (Teflon) coatings.

## Viscosity and terminal velocity
- **Viscosity** is the **internal friction in a fluid (liquid or gas)**: the friction between its layers that opposes their relative motion. **Thick liquids** (honey, glycerine, engine oil, tar) are **very viscous**; water and petrol have low viscosity. Viscosity of liquids **decreases as temperature rises** (warm honey flows faster); that of gases increases.
- **A body falling through a fluid** experiences: its **weight (down)**, **upthrust (up)** and **viscous drag (up)**. Initially it accelerates; as its speed increases, the viscous drag increases, until **weight = upthrust + viscous drag**: the resultant force is zero and the body then falls at a **constant maximum velocity** called the **terminal velocity**.
  - Examples: a steel ball falling through glycerine; **raindrops** (which is why rain doesn't hurt); a **parachutist** (opening the parachute increases the drag and gives a lower terminal velocity, about 5 m/s, for a safe landing); dust particles settling.
- **Stokes' law:** the **viscous force on a small sphere** of radius r moving with velocity v through a fluid of viscosity η is **\(F = 6\pi \eta rv\)**.
  - At terminal velocity: weight − upthrust = 6πηrv → **\(v = 2r^{2}(\rho - \sigma )g \div 9\eta\)** (ρ = density of the sphere, σ = density of the fluid). Terminal velocity **∝ r²**: bigger drops fall faster.
- **Velocity–time graph** of a falling ball in a liquid: the velocity rises steeply at first, then levels off at the terminal velocity (the curve flattens; acceleration falls to zero).

## Common traps
- **Friction opposes relative motion**; it acts parallel to the surfaces.
- **Limiting friction is the maximum static friction; dynamic friction is a little smaller.**
- **Friction is independent of the area of contact** and proportional to the **normal reaction**.
- **μ = F/R, no unit; on a slope at the angle of slipping, μ = tan θ.**
- **Rolling friction < sliding friction** (ball bearings).
- **Terminal velocity: weight = upthrust + drag → zero acceleration.**
- **Stokes' law F = 6πηrv**; terminal velocity ∝ r².
- Viscosity of liquids **falls** with temperature.

## Quick revision
- Definition and cause of friction.
- Static, limiting, dynamic and rolling friction; laws of friction.
- \(\mu = F/R\); \(F = \mu mg\); inclined-plane method (μ = tan θ); worked examples.
- Advantages, disadvantages and reduction of friction.
- Viscosity; terminal velocity; Stokes' law; parachutes and raindrops.

=== Easy ways to remember ===
## In one minute
- **Friction always fights the motion.**
- **\(\mu = F \div R\)**; on a slope that just slips, **\(\mu = \tan \theta\)**.
- **Falling through a fluid: speed up until drag + upthrust = weight → terminal velocity.**

=== Step: Kinds of friction and the laws ===
## Friction 🧠 "Starting is harder than Sliding; Rolling is easiest"
- Opposes relative motion; due to rough, interlocking surfaces.
- **Static → limiting (just moving) → dynamic (sliding, slightly less) → rolling (least)**.
- Depends on the **surfaces** and the **normal reaction**; **not on the area**.
- Dynamic friction is roughly independent of speed.

=== Step: Coefficient of friction ===
## μ 🧠 "Mu = Friction over Reaction"
- **\(\mu = F \div R\)** (no unit); level ground: F = **μmg**.
- 5 kg needs 20 N to start → μ = **0.4**.
- Slope just slipping at θ → **\(\mu = \tan \theta\)** (30° → 0.58).
- 10 kg, μ = 0.3, pushed with 50 N → a = **2 m/s²**.
- **Formula:** \(\mu = F/R\); on a slope at the point of slipping μ = tan θ.
- ⚡ 40 kg crate, μ = 0.25 → **100 N** to start it. ⚡ 10 N pulls 10 kg at 0.2 m/s² → **μ = 0.08**.
- **Watch out:** when the pull is at an angle, R is no longer just mg.

=== Step: Friction: good, bad and reduced ===
## Uses 🧠 "Walk, Write, Brake, Hold: friction helps; Wear, Waste, Warm: friction hurts"
- **Useful:** walking, writing, brakes, tyre grip, nails, belts, matches.
- **Harmful:** wear, heat, lower efficiency, noise.
- **Reduce:** **lubricants, ball bearings, wheels, polishing, streamlining, air cushions**.

=== Step: Viscosity and terminal velocity ===
## Fluids 🧠 "Weight = Upthrust + Drag → steady fall"
- **Viscosity** = fluid friction (honey high, water low); falls when liquids are warmed.
- Falling ball: speeds up, drag grows, then **terminal velocity** (a = 0).
- **Stokes: \(F = 6\pi \eta rv\)**; \(v \propto r^{2}\).
- **Parachute** → big drag → low, safe terminal velocity; raindrops reach terminal velocity.

## Quick summary
- Static, limiting, dynamic and rolling friction; laws.
- Coefficient of friction and its measurement.
- Advantages, disadvantages, reduction.
- Viscosity, terminal velocity, Stokes' law.

## Quick revision: memory hooks
- 🧠 **"Mu is F over R."**
- 🧠 **"Friction ignores the Area, cares about the Surfaces and the Squeeze (R)."**
- 🧠 **"Static > Sliding > Rolling."**
- 🧠 **"Slope just slipping: \(\mu = \tan \theta\)."**
- 🧠 **"Oil, Balls and Polish" reduce friction.**
- 🧠 **"Terminal = Balanced = constant speed."**
- 🧠 **"Warm honey runs":** viscosity falls with temperature.
"""

N['Simple machines'] = r"""
## What a machine is
- A **machine** is a **device by which a force (effort) applied at one point is used to overcome a force (load) at another point**. Machines make work easier: they let a **small effort move a large load** (force magnifiers), change the **direction** of a force, or increase **speed/distance** moved.
- **A machine cannot give out more work than is put into it**: it saves effort (force), not work.
- **Types of simple machines:** **levers**, **pulleys**, **inclined plane**, **wedge**, **screw** (screw jack), **wheel and axle** (windlass, steering wheel, door knob), **gears**, the **hydraulic press** (a liquid machine).

## Mechanical advantage, velocity ratio and efficiency
- **Mechanical advantage (M.A.)** = **load ÷ effort** (L ÷ E). No unit. It is reduced by friction and the weight of moving parts.
- **Velocity ratio (V.R.)** = **distance moved by the effort ÷ distance moved by the load** (in the same time). No unit. It depends **only on the design (geometry)** of the machine, not on friction.
- **Efficiency (η)** = **(work output ÷ work input) × 100%** = (load × load distance ÷ effort × effort distance) × 100% = **(M.A. ÷ V.R.) × 100%**.
  - **Efficiency is always less than 100%** in practice because of **friction** and the **weight of moving parts** (e.g. the lower pulley block, the rope); energy is wasted as heat.
  - For an **ideal (perfect, frictionless) machine**: efficiency = 100% and **\(\text{M.A.} = V.R\).**
  - Efficiency increases with the load (the losses become a smaller fraction).
- **Work input = effort × distance moved by effort; work output = load × distance moved by load; wasted work = input − output.**
- **Worked example:** a machine raises a load of 600 N through 2 m when an effort of 200 N moves 8 m:
  - M.A. = 600 ÷ 200 = **3**; V.R. = 8 ÷ 2 = **4**; efficiency = 3 ÷ 4 × 100 = **75%**;
  - work output = 1200 J; work input = 1600 J; wasted = **400 J**.

## The machines and their velocity ratios

| Machine | Velocity ratio |
|---|---|
| **Lever** | effort arm ÷ load arm (distances from the fulcrum) |
| **Pulley system** (block and tackle) | **number of pulleys** = number of rope sections supporting the movable block |
| Single fixed pulley | 1 (only changes the direction of the force) |
| Single movable pulley | 2 |
| **Inclined plane** | **length of the slope ÷ height = 1 ÷ sin θ** |
| **Wheel and axle** | **radius of the wheel ÷ radius of the axle (R ÷ r)** |
| **Screw jack** | **2π × length of the tommy bar (handle) ÷ pitch of the screw = 2πr ÷ p** |
| **Gears** | number of teeth on the driven (load) gear ÷ teeth on the driving (effort) gear |
| **Hydraulic press** | (area of the large piston ÷ area of the small piston) = (R ÷ r)² |
| Wedge | length ÷ thickness |

- **Pulleys:**
  - a **single fixed pulley** (V.R. = 1) is used to raise flags, buckets from wells; it only changes the direction of the effort (pulling down is easier);
  - a **block and tackle** with **n pulleys** has **\(\text{V.R.} = n\)**; e.g. a system of **4 pulleys** (2 in each block) has V.R. = 4; if its efficiency is 80%, M.A. = 0.8 × 4 = 3.2, so a 640 N load needs an effort of **200 N**.
  - The efficiency of pulleys is lowered by friction in the pulleys and the **weight of the lower (movable) block**.
- **Inclined plane:** e.g. a plank 5 m long used to raise a load to a lorry 1 m high: V.R. = 5 ÷ 1 = **5**; pushing a 500 N drum up it with 125 N: \(\text{M.A.} = 4\); efficiency = **80%**. Examples: ramps, staircases, winding mountain roads.
- **Screw jack:** e.g. a tommy bar of length 0.35 m and pitch 0.5 cm (0.005 m): V.R. = 2π × 0.35 ÷ 0.005 ≈ **440**: a very large V.R. lets a person lift a car. The **pitch** is the distance between adjacent threads (= the distance the screw advances in one turn).
- **Wheel and axle:** e.g. a windlass with a wheel (handle) of radius 40 cm and an axle of radius 8 cm: V.R. = 40 ÷ 8 = **5**. Examples: windlass for wells, steering wheel, screwdriver, door knob, spanner, bicycle pedal and crank.
- **Gears:** a small gear driving a large gear increases the force (and reduces speed): e.g. a driving gear of 20 teeth turning a driven gear of 60 teeth: V.R. = **3**. Bicycles use gears to change the V.R.
- **Levers:** V.R. = effort arm ÷ load arm; e.g. a crowbar with the effort 1.2 m and the load 0.2 m from the fulcrum: V.R. = **6** (see "Principle of moments" for the three classes).
- **Hydraulic press/brake/jack:** pressure is transmitted equally (Pascal's principle): F₁/A₁ = F₂/A₂, so a small force on a small piston gives a large force on a large piston.

## Common traps
- **M.A. = load ÷ effort; V.R. = effort distance ÷ load distance; efficiency = M.A. ÷ V.R. × 100%.**
- **Machines save effort, never work**: work output ≤ work input.
- **Efficiency < 100%** because of **friction and the weight of moving parts**; ideal machine: \(\text{M.A.} = V.R\).
- **V.R. depends only on the design**; M.A. depends on friction and the load.
- **Pulley V.R. = number of pulleys (supporting rope sections)**; a single fixed pulley has V.R. 1.
- **Inclined plane V.R. = length ÷ height = 1/sin θ.**
- **Screw jack V.R. = 2πr ÷ pitch** (use the same units for r and the pitch).
- **Wheel and axle V.R. = R/r.**

## Quick revision
- Definition and uses of machines; types.
- M.A., V.R., efficiency; work input, output and waste; ideal machines.
- Velocity ratios: lever, pulleys, inclined plane, wheel and axle, screw jack, gears, hydraulic press.
- Worked examples.

=== Easy ways to remember ===
## In one minute
- **MA = Load ÷ Effort; VR = Effort distance ÷ Load distance; Efficiency = MA ÷ VR × 100%.**
- **Machines trade distance for force**: you never get more work out.
- **Friction and moving parts make efficiency < 100%.**

=== Step: MA, VR and efficiency ===
## The three numbers 🧠 "MA = Load/Effort, VR = Distances, Eff = MA/VR"
- **\(\text{M.A.} = L \div E\)**; **V.R. = d(effort) ÷ d(load)**; **η = M.A./V.R. × 100%**.
- 600 N raised 2 m by 200 N moving 8 m → M.A. **3**, V.R. **4**, η **75%**, 400 J wasted.
- **Ideal:** η = 100%, M.A. = V.R.
- Losses: **friction** and **weight of moving parts**.
- **Formula:** MA = load/effort, VR = effort distance/load distance, efficiency = MA/VR × 100 %.
- ⚡ 500 N raised 1.5 m for 1000 J of work → **75 %**. ⚡ VR 2 at 90 % → MA 1.8 → 180 N needs **100 N**.
- **Watch out:** a mass in kg must become a weight in N (× 10) before finding MA.

=== Step: Pulleys and inclined planes ===
## Pulleys and slopes 🧠 "Count the pulleys; Length over height"
- **Pulley V.R. = number of pulleys** (single fixed = 1, single movable = 2).
- 4 pulleys at 80% → M.A. 3.2: 640 N needs **200 N**.
- **Inclined plane V.R. = length ÷ height = 1/sin θ**: 5 m plank to 1 m → **5**.
- Ramps and winding roads are inclined planes.

=== Step: Screw jack, wheel and axle, gears ===
## Turning machines 🧠 "Screw: 2πr over pitch; Wheel: R over r; Gears: driven over driver teeth"
- **Screw jack V.R. = 2πr ÷ p**: r = 0.35 m, p = 0.005 m → **≈ 440**.
- **Wheel and axle V.R. = R ÷ r**: 40 cm/8 cm → **5** (windlass, steering wheel).
- **Gears:** 60 teeth driven by 20 → V.R. **3**.
- **Hydraulic press:** F₁/A₁ = F₂/A₂ (Pascal).

## Quick summary
- Machines and their purpose.
- M.A., V.R. and efficiency.
- Velocity ratios of levers, pulleys, inclined plane, wheel and axle, screw jack, gears.

## Quick revision: memory hooks
- 🧠 **"MA = Load over Effort; VR = Distance over distance; Efficiency = MA over VR."**
- 🧠 **"Count the ropes"** holding the lower block for a pulley's VR.
- 🧠 **"Slope VR = 1 over sin θ" (30° gives 2).**
- 🧠 **"Wheel over axle"** for a wheel and axle; **"2πL over pitch"** for a screw jack.
- 🧠 **Lever classes "FLE" (1-2-3): Fulcrum, Load, Effort in the middle.**
- 🧠 **"Friction lowers MA, never VR."**

## Quick revision: relationships
- **\(\text{MA} = L/E\); VR = d_E/d_L; efficiency = MA/VR × 100 %.**
- **Incline VR = l/h = 1/sin θ; wheel and axle VR = R/r; screw VR = 2πL/p.**
"""

N['Elasticity'] = r"""
## Elasticity
- **Elasticity** is the property of a material that enables it to **return to its original shape and size after the deforming force (load) is removed**. Examples of elastic materials: rubber, steel springs, catapults. **Plastic** materials (clay, putty, plasticine, dough) stay deformed.

## Hooke's law
- **Hooke's law:** **provided the elastic limit is not exceeded, the extension of an elastic material (spring or wire) is directly proportional to the applied force (load)**: **\(F = ke\)** (\(F \propto e\)).
  - **k = the spring constant (force constant/stiffness)**: the force per unit extension; unit **N/m** (N m⁻¹). A **stiffer** spring has a **larger k**.
- **Worked examples:**
  - a spring stretches 4 cm under a load of 2 N: k = 2 ÷ 0.04 = **50 N/m**; under 5 N it stretches 5 ÷ 50 = 0.1 m = **10 cm** (if within the elastic limit);
  - a spring of natural length 20 cm is 24 cm long under 6 N: extension = 4 cm; the length under 9 N = 20 + 6 = **26 cm** (extension 6 cm). (Always work with the **extension**, not the total length.)
- **Springs in series and parallel:**
  - **series:** each spring carries the full load; total extension = e₁ + e₂; effective constant 1/k = 1/k₁ + 1/k₂ (two identical springs: **k/2**, twice the extension);
  - **parallel:** the load is shared; extensions are equal; **\(k = k_{1} + k_{2}\)** (two identical springs: **2k**, half the extension).

## The load–extension graph
- When a wire is loaded gradually until it breaks:
  - **O to P (proportional limit):** a **straight line through the origin**: **Hooke's law is obeyed** (extension ∝ load);
  - **elastic limit (E):** the **maximum load that can be applied and still allow the wire to return to its original length** when the load is removed (just beyond the proportional limit). Up to here the deformation is **elastic**;
  - **yield point (Y):** beyond the elastic limit, the wire **suddenly stretches a lot for a small increase in load**: the molecules slide over each other; deformation is **plastic** (permanent: the wire does not return to its original length);
  - **plastic region:** the wire extends greatly, may form a "neck" (thinning);
  - **breaking point (B):** the wire **breaks** (fractures). The maximum stress before breaking is the **ultimate tensile stress (breaking stress)**.
- **Ductile** materials (copper, mild steel) stretch a lot plastically before breaking (can be drawn into wires); **brittle** materials (glass, cast iron, chalk) break soon after the elastic limit without plastic deformation.
- **The slope of the force–extension graph = k** (in the Hooke's law region).

## Stress, strain and Young's modulus
- **Tensile stress** = **force ÷ cross-sectional area**: **\(\sigma = F \div A\)**; unit **N/m² (Pa)**.
- **Tensile strain** = **extension ÷ original length**: **\(\varepsilon = e \div l\)**; **no unit** (a ratio).
- **Young's modulus (E)** = **stress ÷ strain** = **\((F \div A) \div (e \div l) = Fl \div Ae\)**; unit **N/m² (Pa)**. It is a property of the **material** (not of the shape): steel ≈ 2 × 10¹¹ Pa; copper ≈ 1.2 × 10¹¹ Pa; rubber ≈ 10⁶ Pa. A larger E means a **stiffer** material.
- **Worked example:** a steel wire 2 m long with a cross-sectional area of 1 × 10⁻⁶ m² stretches by 1 mm under a load of 100 N:
  - stress = 100 ÷ 10⁻⁶ = **1 × 10⁸ N/m²**;
  - strain = 0.001 ÷ 2 = **5 × 10⁻⁴**;
  - Young's modulus = 10⁸ ÷ 5 × 10⁻⁴ = **2 × 10¹¹ N/m²**.
- For a wire of diameter d: A = πd²/4 = πr² (use radius in metres).
- **Determining Young's modulus:** **Searle's apparatus** (two identical wires hung from the same support, a spirit level and a micrometer to measure small extensions; the reference wire cancels temperature effects and support sag). A **long, thin** wire is used to give a measurable extension.

## The spring balance
- A **spring balance (newton meter)** uses **Hooke's law** to measure **force (weight)**: the extension of the spring is proportional to the force, so the scale is **evenly (uniformly) graduated** in newtons.
- It measures **weight**, which varies with g (on the moon it reads about 1/6 as much); it must not be loaded beyond its elastic limit or it will be permanently stretched and read wrongly.
- Other applications of elasticity: spring mattresses, car suspensions and shock absorbers, catapults, the springs in watches and toys, bows, trampolines, the design of bridges and buildings (materials kept within their elastic limit).

## Work done in stretching (elastic potential energy)
- The **work done in stretching** a spring or wire (stored as **elastic potential energy**) = **area under the force–extension graph** = **\(\tfrac{1}{2}Fe = \tfrac{1}{2}ke^{2}\)** (within Hooke's law).
  - Example: a spring with k = 200 N/m stretched by 0.1 m stores ½ × 200 × 0.01 = **1 J**; a load of 20 N stretching a wire by 2 mm: work = ½ × 20 × 0.002 = **0.02 J**.
- **Work done per unit volume (energy density) = ½ × stress × strain** (J/m³): since volume = A × l, work ÷ volume = ½Fe ÷ (Al) = ½(F/A)(e/l).
  - Example: stress 1 × 10⁸ Pa and strain 5 × 10⁻⁴ → energy per unit volume = ½ × 10⁸ × 5 × 10⁻⁴ = **2.5 × 10⁴ J/m³**.

## Common traps
- **Hooke's law: F = ke, only up to the elastic (proportional) limit.**
- **Use the extension (new length − natural length)**, not the total length.
- **k in N/m**: stiffer spring, bigger k; series springs → softer (k/2), parallel → stiffer (2k).
- **Elastic limit** = the largest load after which it still returns; **yield point** = sudden large stretch, permanent deformation.
- **Stress = F/A (Pa); strain = e/l (no unit); Young's modulus = stress ÷ strain = Fl/Ae.**
- **Energy stored = ½Fe = ½ke²**; per unit volume = ½ stress × strain.
- **Spring balance measures weight** and has an even scale (because of Hooke's law).

## Quick revision
- Elastic and plastic materials.
- Hooke's law F = ke; spring constant; springs in series and parallel.
- Load–extension graph: proportional limit, elastic limit, yield point, plastic region, breaking point; ductile and brittle.
- Stress, strain, Young's modulus; worked example; Searle's apparatus.
- The spring balance; uses of elasticity.
- Work done = ½Fe = ½ke²; energy per unit volume = ½ stress × strain.

=== Easy ways to remember ===
## In one minute
- **Hooke: double the load, double the stretch**, until the elastic limit.
- **Young's modulus = stress ÷ strain = Fl ÷ Ae.**
- **Energy stored = ½Fe** (the triangle under the graph).

=== Step: Hooke's law ===
## Hooke 🧠 "F equals K E: Force = stiffness × extension"
- **\(F = ke\)** (within the elastic limit); k in **N/m**.
- 2 N stretches 4 cm → k = **50 N/m**; 5 N → **10 cm**.
- Always use **extension = new length − natural length**: 20 cm → 24 cm under 6 N, so 9 N → **26 cm**.
- **Series:** k/2 (stretch more). **Parallel:** 2k (stretch less).
- **Formula:** \(F = ke\); \(k = F/e (N/m)\).
- ⚡ 10 g → 5 cm, so 15 g → **7.5 cm**. ⚡ 20 g → 14 cm, 30 g → 16 cm → natural length **10 cm**.
- **Watch out:** e is the **extension** (new length − natural length), not the total length.

=== Step: Loading to breaking point ===
## The graph 🧠 "Proportional, Elastic, Yield, Break: PEYB"
- **Straight line** = Hooke's law (slope = k).
- **Elastic limit:** beyond it, no full return.
- **Yield point:** big stretch for a small extra load → **plastic** (permanent).
- **Breaking point.** Ductile (copper) stretch first; brittle (glass) snap.

=== Step: Stress, strain and Young's modulus ===
## Young's modulus 🧠 "Stress is Force per Area; Strain is Stretch per Length"
- **Stress = F/A** (Pa); **strain = e/l** (no unit).
- **E = stress/strain = Fl/(Ae)**.
- Steel: 100 N, 10⁻⁶ m², 2 m, 1 mm → stress 10⁸, strain 5 × 10⁻⁴, **E = 2 × 10¹¹ Pa**.
- Measured with **Searle's apparatus** (long thin wire, reference wire).
- **Formula:** E = stress/strain = FL/(Ae).
- ⚡ Stress 10⁷ Pa, strain 0.005 → **2 × 10⁹ Pa**. ⚡ 0.3 cm radius wire with 15 N → **≈ 5.3 × 10⁵ Pa**.
- **Watch out:** use the cross-sectional area πr², with r in metres.

=== Step: Spring balance and energy stored ===
## Energy 🧠 "Half F times e"
- **Spring balance** = Hooke's law, even scale, measures **weight** (N).
- **Work done = ½Fe = ½ke²** = area under the graph: k = 200, e = 0.1 m → **1 J**.
- **Per unit volume = ½ × stress × strain** (J/m³).
- Uses: suspensions, mattresses, catapults, trampolines.
- **Formula:** energy = ½Fe = ½ke².
- ⚡ k = 500 N/m, 5 cm → **0.625 J**. ⚡ 200 N stores 0.16 J → 400 N stores **0.64 J**.
- **Watch out:** change cm to m before squaring.

## Quick summary
- Elasticity; Hooke's law; spring constant.
- Elastic limit, yield point, breaking point.
- Stress, strain, Young's modulus.
- Spring balance; energy stored in a stretched spring.

## Quick revision: memory hooks
- 🧠 **"F equals K E":** Force = k × Extension (only until the elastic limit).
- 🧠 **"Two lengths? Difference gives k, then step back to natural."**
- 🧠 **"Proportional, Elastic, Yield, Break" — "Please Eat Your Breakfast"** for the graph in order.
- 🧠 **"Stress is Force per Area, Strain is Stretch per Length."**
- 🧠 **"Half F times e"** for the energy stored.
- 🧠 **"Double the force, four times the energy."**

## Quick revision: relationships
- **\(F = ke\); stress = F/A; strain = e/L; E = (F/A)/(e/L) = FL/(Ae).**
- **Energy = ½Fe = ½ke².**
"""
