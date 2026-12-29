"""Physics notes: magnets, force on conductors, electromagnetic induction,
inductance, eddy currents, a.c. circuits."""

N = {}

N['Magnets and magnetic fields'] = r"""
## Natural and artificial magnets
- A **magnet** is a body that **attracts magnetic materials** (iron, steel, nickel, cobalt) and **points north–south** when freely suspended.
- **Natural magnets:** **lodestone (magnetite, Fe₃O₄)**, a naturally magnetic iron ore; the earth itself behaves like a huge magnet.
- **Artificial magnets:** made by people from magnetic materials: **bar magnets, horseshoe (U-shaped) magnets, compass needles, ring magnets, electromagnets**; made of steel or alloys such as **alnico** (aluminium, nickel, cobalt) and **ferrites** (ceramic magnets), and neodymium (rare-earth) magnets.
- **Magnetic materials:** **ferromagnetic** substances (**iron, steel, nickel, cobalt** and their alloys) are strongly attracted and can be magnetised. **Non-magnetic materials:** copper, aluminium, brass, gold, silver, wood, glass, plastic, paper.
- **Properties of magnets:**
  - the **magnetic effect is strongest at the ends (poles)**: iron filings cling mainly to the ends; the poles are the **north-seeking (N)** and **south-seeking (S)** poles;
  - a freely suspended magnet comes to rest pointing **north–south** (the N-pole points to the geographic north);
  - **law of magnetism: like poles repel; unlike poles attract**; **repulsion is the sure test** of a magnet (both a magnet and unmagnetised iron are attracted to a magnet);
  - magnetic poles **always occur in pairs** (breaking a magnet gives two smaller magnets, each with N and S poles: no isolated poles);
  - magnets **attract magnetic materials** through non-magnetic materials (paper, wood, glass).

## Magnetic properties of soft iron and steel

| Soft iron | Steel |
|---|---|
| **Easily magnetised** | Harder to magnetise |
| **Easily loses its magnetism** (temporary magnet) | **Retains its magnetism** (permanent magnet) |
| High susceptibility/permeability, low retentivity | Lower susceptibility, high retentivity |
| Used in **electromagnets, transformer cores, relays, electric bells, the cores of motors and generators, magnetic shields** | Used for **permanent magnets**: compass needles, loudspeakers, moving-coil meters, fridge door magnets |

- **Domain theory of magnetism:** a magnetic material consists of tiny regions called **domains**, each a tiny magnet. In an **unmagnetised** material, the domains point in **random directions** (their effects cancel). **Magnetising** aligns (lines up) the domains in **one direction**. When all are aligned, the magnet is **saturated** (it can't be made stronger). Heating or hammering shakes the domains out of line (demagnetising). This explains: breaking a magnet gives smaller magnets; saturation; the loss of magnetism on heating; and why soft iron (domains easily turned) magnetises and demagnetises easily.
- **Magnetic induction:** a piece of iron placed near (or touching) a magnet **becomes a magnet** itself (an induced magnet, with a pole **opposite** to the near magnet pole at its near end), so it is attracted. A chain of iron nails can hang from a magnet; the nails fall when the magnet is removed (soft iron loses its magnetism); steel pins stay magnetised.

## Methods of making magnets
1. **Stroking (touching) method:**
   - **single touch:** stroke the steel bar **from one end to the other** several times, **in the same direction**, with **one pole** of a magnet, lifting the magnet well clear between strokes; the end where the stroke **finishes** gets the **opposite** pole to the stroking pole (stroking with an N-pole leaves an S-pole at the finishing end);
   - **double (divided) touch:** stroke the bar **from the middle outwards** with **two magnets** (opposite poles) simultaneously; gives a **stronger**, more symmetrical magnet.
2. **Electrical method (the best and quickest):** place the steel bar **inside a solenoid** (a long coil of insulated wire) and pass a **direct current (d.c.)** through it for a short time; the polarity follows the **right-hand grip rule** (or the clock rule: looking at an end, if the current flows **anticlockwise**, that end is a **North** pole; **clockwise** → South).
3. **Induction:** placing steel near a strong magnet.
4. **Hammering** a steel bar while it lies in the **north–south direction** (in the earth's field), or heating and cooling it in that direction.

## Methods of demagnetising
1. **Electrical method (the best):** place the magnet in a solenoid (pointing **east–west**) carrying **alternating current (a.c.)**, and **slowly withdraw** it from the coil (or reduce the a.c. gradually to zero): the domains are jumbled into random directions.
2. **Heating** the magnet strongly (above the **Curie temperature**, about 770 °C for iron) and letting it cool while pointing **east–west**.
3. **Hammering** it while it lies in the **east–west** direction.
4. Rough handling, dropping it repeatedly.
- **Storing magnets:** bar magnets are stored **in pairs with unlike poles side by side**, with **soft-iron keepers** across their ends; the keepers become induced magnets and form a closed loop of domains, preventing self-demagnetisation.

## Magnetic fields
- A **magnetic field** is the **region around a magnet (or a current-carrying conductor) in which a magnetic force is experienced** (by a magnetic pole or a magnetic material).
- **Magnetic field lines (lines of force)** show the direction and strength of the field: a field line is the path a **free north pole** would take; they run **from the N-pole to the S-pole outside the magnet**; they **never cross**; they are **closest where the field is strongest** (near the poles).
- **Plotting fields:** with **iron filings** sprinkled on paper over the magnet (and tapped), or with a **plotting compass** moved step by step.
- **Field patterns:**
  - **single bar magnet:** lines from N curving round to S;
  - **two like poles (N–N) facing:** the lines repel and turn away; a **neutral point** (where the fields cancel and the field is zero) lies midway between them;
  - **two unlike poles (N–S):** the lines go straight across from N to S (a strong, nearly uniform field between them);
  - **a bar magnet in the earth's field:** **neutral points** where the magnet's field cancels the earth's horizontal field (with the N-pole pointing north, they are on the east–west line; with the N-pole pointing south, on the axis).

## Magnetic field of currents (electromagnetism)
- **Oersted (1820)** discovered that an **electric current produces a magnetic field** (a compass needle near a current-carrying wire is deflected).
- **Straight conductor:** the field lines are **concentric circles** around the wire, in planes perpendicular to it; the field is **stronger nearer the wire** and with a larger current. Direction: **Maxwell's right-hand grip (corkscrew) rule**: grip the wire with the **right hand**, **thumb pointing in the direction of the current**; the **curled fingers show the direction of the field lines**. B = μ₀I ÷ (2πr).
- **Circular coil (loop):** the field lines are circles near the wire, and the field at the centre is **straight (perpendicular to the plane of the coil)** and strongest there. B = μ₀NI ÷ (2r) at the centre.
- **Solenoid** (a long coil of many turns): the field **inside is strong and uniform** (parallel lines) and outside it is like that of a **bar magnet**, with N and S poles at the ends. The pole at an end is given by the **right-hand grip rule** (fingers curl in the direction of the current; the **thumb points to the N-pole**) or the **clock rule** (anticlockwise current = North end). B = μ₀nI (n = turns per metre).
  - The field strength increases with: **more current**, **more turns per unit length**, and a **soft-iron core** (which greatly concentrates the field).
- **Electromagnets:** a solenoid wound on a **soft-iron core**: a **strong, temporary magnet** that can be switched on and off and whose strength can be controlled. Uses: **electric bells**, **relays**, **circuit breakers**, **telephone earpieces**, **loudspeakers** (with permanent magnets), **lifting scrap iron** (cranes), **magnetic separators**, **MRI scanners**, maglev trains, **door locks**, removing iron splinters from eyes.

## The earth's magnetic field
- The earth behaves as if a **huge bar magnet** were inside it, with its **S-pole near the geographic North Pole** (which is why a compass's N-pole points north) and its N-pole near the geographic South Pole. The field is thought to be due to **electric currents in the molten iron outer core**.
- **Magnetic meridian:** the **vertical plane containing the axis of a freely suspended magnet** (the direction a compass points: magnetic north–south). **Geographic meridian:** the vertical plane containing the true (geographic) north–south line through the earth's axis.
- **Angle of declination (variation):** the **angle between the magnetic meridian and the geographic meridian** at a place (the angle between magnetic north and true north). It varies from place to place and slowly with time; it must be allowed for in navigation with compasses.
- **Angle of dip (inclination):** the **angle between the direction of the earth's magnetic field (resultant) and the horizontal** at a place (the angle a freely pivoted magnetic needle makes with the horizontal); measured with a **dip circle (dip needle)**. It is **0° at the magnetic equator** (the needle is horizontal) and **90° at the magnetic poles** (the needle is vertical); in Nigeria it is small (a few degrees).
- **Components of the earth's field:** **horizontal component H = B cos θ**; **vertical component V = B sin θ** (θ = angle of dip); **\(\tan \theta = V \div H\)**; **\(B = \sqrt{H^{2} + V^{2}}\)**.
  - Example: at a place where B = 5 × 10⁻⁵ T and the dip is 60°: H = 5 × 10⁻⁵ × 0.5 = **2.5 × 10⁻⁵ T**; V = 5 × 10⁻⁵ × 0.866 = **4.3 × 10⁻⁵ T**.
  - At the equator, the field is horizontal (V = 0); at the poles, vertical (H = 0). The total field is **strongest near the poles**.

## Magnetic flux and flux density
- **Magnetic flux density (B)** (the magnetic field strength/induction) is the **force on a conductor of unit length carrying unit current at right angles to the field**: **\(B = F \div (IL)\)**; unit the **tesla (T)** = 1 N A⁻¹ m⁻¹. It is a vector. (The earth's field ≈ 5 × 10⁻⁵ T; a strong lab magnet ≈ 1 T.)
- **Magnetic flux (Φ)** through an area A is the **product of the flux density and the area perpendicular to the field**: **\(\Phi = BA\)** (or BA cos θ if the area's normal makes an angle θ with the field); unit the **weber (Wb)** = 1 T m². **\(B = \Phi /A\)** is the **flux per unit area** (Wb/m² = T). Flux linkage for N turns = NΦ.
  - Example: a coil of area 0.02 m² in a field of 0.5 T, perpendicular to it: Φ = 0.5 × 0.02 = **0.01 Wb**; with 100 turns, the flux linkage = **1 Wb-turn**. Tilted so its normal is at 60° to the field: \(\Phi = 0.01 \times \cos 60^\circ = 0.005 Wb\).
- **Variation of the magnetic field over the earth's surface:** B is **largest near the magnetic poles** (about 6–7 × 10⁻⁵ T) and smallest near the magnetic equator (about 3 × 10⁻⁵ T); the dip increases from 0° at the magnetic equator to 90° at the poles; the declination varies from place to place (charts of **isogonals** (lines of equal declination), **isoclinals** (equal dip) and isodynamic lines are used by navigators). The magnetic poles **drift slowly**, and the field has reversed many times in the earth's history (recorded in rocks).

## Applications of the earth's magnetic field
- **Navigation:** the **magnetic compass** (a magnetised needle pivoted to swing freely) points along the magnetic meridian; with the **declination** correction, sailors, pilots, soldiers, hikers and surveyors find **true north** and their direction; the **gyrocompass** and **GPS** are modern aids. Migratory birds, turtles and some bacteria use the earth's field to navigate.
- **Mineral exploration (geophysical prospecting):** **magnetometers** detect **local variations (anomalies) in the earth's magnetic field** caused by underground deposits of **magnetic ores** (iron ores such as magnetite, nickel) and rock structures (used in searching for minerals and oil); surveys are done from aircraft, ships or on the ground.
- **Other uses:** studying the **history of the earth** (palaeomagnetism and continental drift); the field **shields the earth from charged particles** of the solar wind and cosmic rays (the **aurora** near the poles); archaeology (locating buried objects).

## Common traps
- **Magnetic materials: iron, steel, nickel, cobalt**; copper, aluminium and brass are **non-magnetic**.
- **Like poles repel; repulsion is the sure test for a magnet.**
- **Soft iron: easily magnetised and demagnetised (electromagnets, cores); steel: permanent magnets.**
- **Domains line up when magnetised**; heating or hammering jumbles them.
- **Making magnets: d.c. in a solenoid (best); demagnetising: a.c. and slow withdrawal, east–west.**
- **Field lines run N → S outside the magnet; never cross; neutral points have zero field.**
- **Right-hand grip rule**: thumb = current (wire) or thumb = N-pole (solenoid).
- **Declination = angle between magnetic and geographic meridians; dip = angle between the field and the horizontal (0° at the equator, 90° at the poles).**
- **Φ = BA (weber); B in tesla (Wb/m²).**

## Quick revision
- Natural and artificial magnets; magnetic materials; properties; law of poles.
- Soft iron vs steel; domain theory; induced magnetism.
- Making magnets (stroking, electrical, induction, hammering) and demagnetising; keepers.
- Magnetic fields: field lines, plotting, patterns, neutral points.
- Fields of a straight wire, a coil and a solenoid; right-hand grip rule; electromagnets and their uses.
- The earth's field: meridians, declination, dip, horizontal and vertical components.
- Flux and flux density; variation over the earth; navigation and mineral exploration.

=== Easy ways to remember ===
## In one minute
- **Like poles repel; only repulsion proves a magnet.**
- **Soft iron = Temporary (electromagnets); Steel = Stays (permanent magnets).**
- **Declination = magnetic vs true north; Dip = field vs horizontal.**

=== Step: Magnets and materials ===
## Magnets 🧠 "Iron, Nickel, Cobalt: the INC of magnets"
- Natural: **lodestone**; artificial: bar, horseshoe, alnico, ferrite.
- **Like repel, unlike attract**; poles come in pairs; strongest at the ends.
- **Soft iron:** easy in, easy out → **electromagnets, transformer cores**. **Steel:** keeps it → **permanent magnets**.
- **Domains** line up when magnetised; saturation when all are lined up.

=== Step: Making and destroying magnets ===
## Making magnets 🧠 "D.c. makes, A.c. Abolishes"
- **Single touch** (one pole, same direction), **double touch** (from the middle, two magnets).
- **Best: d.c. in a solenoid**; anticlockwise end = **North** (clock rule).
- **Demagnetise:** a.c. solenoid + **slow withdrawal** (east–west), **heating**, **hammering** east–west.
- Store with **soft-iron keepers**, unlike poles side by side.

=== Step: Magnetic fields ===
## Fields 🧠 "Lines leave North, enter South, never cross"
- Field = region where a magnetic force acts; plotted with **iron filings or a compass**.
- **Neutral point:** zero field (between like poles).
- **Straight wire:** circles; **right-hand grip** (thumb = current).
- **Solenoid:** like a bar magnet; thumb = **N-pole**; stronger with more current, more turns, a **soft-iron core** (electromagnet: bells, relays, cranes).

=== Step: The earth's field, flux and uses ===
## Earth's magnetism 🧠 "Declination = Direction difference; Dip = Downward angle"
- Earth's **S-pole is near geographic north** (so a compass N-pole points north).
- **Declination:** magnetic vs geographic meridian; **dip:** field vs horizontal, **0° at the equator, 90° at the poles**.
- **\(H = B \cos \theta\), \(V = B \sin \theta\)**; **\(\Phi = BA\)** (weber), B in **tesla**.
- Uses: **compass navigation** (correct for declination), **magnetometer mineral prospecting**.

## Quick summary
- Magnets, magnetic materials, soft iron vs steel.
- Making and demagnetising magnets.
- Magnetic fields of magnets and currents; electromagnets.
- The earth's field; flux and flux density; applications.

## Quick revision: memory hooks
- 🧠 **"Repulsion is the real test."**
- 🧠 **"Iron, Nickel, Cobalt: the ferromagnetic trio."**
- 🧠 **"Soft iron Swings (easy on, easy off); Steel Stays."**
- 🧠 **"Finish opposite":** the end a stroke finishes at gets the pole opposite to the stroking pole.
- 🧠 **"D.c. makes, a.c. breaks."**
- 🧠 **"Lines leave North, enter South, never cross."**
- 🧠 **"Clockwise South, anticlockwise North"** for a solenoid end.
- 🧠 **"Declination is sideways, Dip is downwards."**
- 🧠 **"Dip zero at the equator, ninety at the poles."**

## Quick revision: relationships
- **B = Φ/A = F/(IL) (tesla = Wb/m²).**
- **True bearing = magnetic bearing ± declination (add east, subtract west).**
"""

N['Force on a current-carrying conductor'] = r"""
## The force on a conductor in a magnetic field (the motor effect)
- A **current-carrying conductor placed in a magnetic field** (not parallel to it) **experiences a force**: the **motor effect**. It happens because the magnetic field of the current interacts with the external field (the "catapult field": the field is strengthened on one side of the wire and weakened on the other, pushing the wire towards the weaker side).
- **Magnitude: \(F = BIL \sin \theta\)** (B = flux density in T, I = current in A, L = length of conductor in the field in m, θ = angle between the conductor and the field).
  - **Maximum force F = BIL** when the conductor is **perpendicular** to the field (θ = 90°); **zero force** when it is **parallel** to the field (θ = 0°).
  - Example: a wire 0.2 m long carrying 5 A at right angles to a field of 0.3 T: F = 0.3 × 5 × 0.2 = **0.3 N**; at 30° to the field: **0.15 N**.
- **The force increases with:** a **stronger field**, a **larger current**, a **longer conductor** in the field.
- **Direction: Fleming's left-hand rule (motor rule):** hold the **thumb, first finger and second finger** of the **left hand mutually at right angles**: the **First finger** points in the direction of the **Field** (N → S), the **seCond finger** in the direction of the **Current** (conventional), and the **thuMb** gives the direction of the **Motion (force)**.
  - **Reversing either the current or the field reverses the force**; reversing both leaves it unchanged.

## Force between two parallel current-carrying conductors
- Two **parallel wires** carrying currents **in the same direction attract** each other; currents in **opposite directions repel** each other. (Each wire lies in the magnetic field of the other.)
- **Magnitude** (force per unit length): **\(F/L = \mu_{0}I_{1}I_{2} \div (2\pi r)\)** (μ₀ = 4π × 10⁻⁷ H/m; r = separation).
  - Example: two wires 0.1 m apart carrying 10 A and 5 A: F/L = 4π × 10⁻⁷ × 10 × 5 ÷ (2π × 0.1) = **1 × 10⁻⁴ N/m**.
- **Definition of the ampere (from this effect):** 1 ampere is the constant current which, flowing in two straight parallel conductors of infinite length and negligible cross-section placed 1 m apart in a vacuum, produces a force of **2 × 10⁻⁷ N per metre** of length between them.

## Force on a charge moving in a magnetic field
- A **charged particle moving across a magnetic field** experiences a force: **\(F = qvB \sin \theta\)** (q = charge, v = velocity, θ = the angle between v and B); maximum **\(F = qvB\)** when moving perpendicular to the field; **zero** when moving parallel to the field or at rest.
  - Direction by Fleming's left-hand rule (the current direction is the direction of motion of **positive** charges; for **electrons**, the current is **opposite** to their motion).
  - Example: an electron (1.6 × 10⁻¹⁹ C) moving at 2 × 10⁶ m/s perpendicular to a field of 0.5 T: F = 1.6 × 10⁻¹⁹ × 2 × 10⁶ × 0.5 = **1.6 × 10⁻¹³ N**.
- Because the force is **always perpendicular to the velocity**, it does **no work**: the speed stays constant, but the particle moves in a **circle**: **\(qvB = mv^{2}/r\) → \(r = mv \div (qB)\)**.
- **Applications:** deflection of **electron beams** in **cathode-ray tubes** (TV and oscilloscopes, using deflecting coils); **mass spectrometers**; **cyclotrons** (particle accelerators); the **aurora** (charged particles spiralling in the earth's field towards the poles); Hall-effect sensors.

## The d.c. motor
- An electric **motor** converts **electrical energy into mechanical (kinetic) energy**, using the motor effect.
- **Structure of the simple d.c. motor:**
  - a **rectangular coil (armature)** of many turns of insulated copper wire wound on a **soft-iron core**, free to rotate on an axle;
  - placed between the poles of a **strong permanent magnet** (or electromagnet, the **field magnet**), usually with **curved (concave) pole pieces** giving a **radial field**;
  - a **split-ring commutator** (two halves of a copper ring, insulated from each other, attached to the ends of the coil and rotating with it);
  - two **carbon brushes** pressing against the commutator, connecting the coil to the d.c. supply.
- **Action:** current flows in opposite directions in the two sides of the coil, so by Fleming's left-hand rule, **one side is pushed up and the other down**: a **couple** turns the coil. When the coil passes the **vertical** position, the **split-ring commutator reverses the current in the coil** (every half turn), so the couple keeps turning the coil **in the same direction** continuously. Its momentum carries it past the vertical (where the couple is zero).
- **Torque on a coil:** τ = BANI cos θ (θ = angle of the coil's plane to the field) — **maximum when the plane of the coil is parallel to the field**, zero when perpendicular.
- **Ways to increase the speed/power (turning effect) of a motor:** **increase the current**; **increase the number of turns** on the coil; use a **stronger magnet**; wind the coil on a **soft-iron armature**; **increase the area** of the coil; use **several coils** at different angles with a multi-segment commutator (giving a smoother, steadier rotation).
- **Back e.m.f.:** as the coil rotates, an e.m.f. is induced in it that **opposes the applied voltage** (Lenz's law), reducing the current as the motor speeds up: **V = E_back + Ir**.
- **Uses of motors:** fans, washing machines, food mixers and blenders, vacuum cleaners, electric drills, lifts, pumps, CD players, toys, electric cars and trains.

## Electromagnets, relays, bells and the carbon microphone
- **Electromagnet:** a coil of insulated wire around a **soft-iron core**; magnetised only while the current flows (see "Magnets and magnetic fields").
- **Electric bell:** pressing the switch completes the circuit; the **electromagnet** attracts the **soft-iron armature**, so the **hammer strikes the gong**; this **breaks the circuit** at the contact screw, the electromagnet loses its magnetism, the **spring** pulls the armature back, the circuit is remade, and the cycle repeats rapidly (a "make-and-break" mechanism).
- **Relay:** a switch operated by an electromagnet: a **small current** in the relay coil switches on (or off) a **large current** in another circuit (e.g. car starter motors, automatic controls, safety circuits).
- **Telephone earpiece/loudspeaker:** varying currents in a coil vary the attraction of a diaphragm (earpiece) or move a coil in a magnetic field (moving-coil loudspeaker) to reproduce sound.
- **Carbon microphone (telephone transmitter):** converts **sound into a varying electric current**. A **thin metal or aluminium diaphragm** presses on a capsule of **loosely packed carbon granules** between two carbon blocks, in series with a battery and the earpiece. Sound waves make the diaphragm vibrate: **compressions squeeze the granules together** (lower resistance → larger current); **rarefactions loosen them** (higher resistance → smaller current), so the **current varies in step with the sound waves**. (Modern microphones are moving-coil, condenser or piezoelectric.)

## Moving-coil and moving-iron instruments
- **Moving-coil galvanometer:** a **rectangular coil** of fine insulated wire wound on a light **aluminium frame**, pivoted (on jewelled bearings or suspended by a phosphor-bronze strip) between the **concave poles of a permanent magnet**, with a **soft-iron cylinder** inside the coil to make the field **radial** (so the plane of the coil is always parallel to the field and the deflection is **proportional to the current**: a **linear (evenly spaced) scale**). **Hair springs** provide the restoring couple (and lead the current in); a **pointer** moves over a scale.
  - When current flows, the coil experiences a **couple** (motor effect) and turns until balanced by the springs: **deflection θ ∝ I** (BANI = kθ).
  - **Damping:** the **aluminium frame**: eddy currents induced in it as it moves oppose the motion, so the pointer **settles quickly** (dead-beat).
  - It works only with **d.c.** (on a.c., the coil would just vibrate or read zero).
  - **Sensitivity** (deflection per unit current, θ/I = BAN/k) is increased by: **more turns**, a **larger coil area**, a **stronger magnetic field**, and **weaker (finer) hair springs**.
- **Moving-iron ammeter (repulsion type):** two soft-iron rods inside a coil (one fixed, one attached to the pointer) are **magnetised in the same sense** by the current and **repel** each other; it measures **both a.c. and d.c.** (the repulsion doesn't depend on the current direction), but its **scale is non-linear (uneven, crowded at the lower end)** since the deflection ∝ I², and it is less sensitive and less accurate.
- **Comparison:** moving-coil: **d.c. only**, linear scale, very sensitive and accurate; moving-iron: **a.c. and d.c.**, non-linear scale, robust and cheap. (**Hot-wire** meters also measure a.c. and d.c.)

## Conversion of a galvanometer: shunts and multipliers
- A galvanometer gives **full-scale deflection (f.s.d.)** with a very **small current** (I_g, e.g. a few mA) and has a resistance r_g.
- **Converting to an ammeter:** connect a **low resistance (a shunt, S) in parallel** with the galvanometer, so most of the current bypasses it: **I_g r_g = (I − I_g)S → S = I_g r_g ÷ (I − I_g)**. (An ammeter has a very **low** total resistance and is connected in series.)
  - Example: a galvanometer of resistance 5 Ω gives f.s.d. with 10 mA; to read up to 1 A: S = 0.01 × 5 ÷ (1 − 0.01) = 0.05 ÷ 0.99 ≈ **0.0505 Ω** in parallel.
- **Converting to a voltmeter:** connect a **high resistance (a multiplier, R) in series** with the galvanometer: **V = I_g(r_g + R) → R = (V ÷ I_g) − r_g**. (A voltmeter has a very **high** total resistance and is connected in parallel.)
  - Example: the same galvanometer (5 Ω, 10 mA) to read up to 10 V: R = 10 ÷ 0.01 − 5 = **995 Ω** in series.
  - Another: a meter of 50 Ω with f.s.d. 1 mA, to read 5 V: R = 5000 − 50 = **4950 Ω**.
- A **multimeter (AVO meter)** combines shunts and multipliers with a switch to measure current, voltage and resistance on several ranges.

## Common traps
- **\(F = BIL \sin \theta\)**: maximum when the wire is perpendicular to the field; zero when parallel.
- **Fleming's LEFT-hand rule for motors: First finger = Field, seCond finger = Current, thuMb = Motion.** (The right-hand rule is for generators.)
- **Parallel currents: same direction attract, opposite directions repel.**
- **Moving charge: \(F = qvB\)**; it moves in a circle, r = mv/(qB); no work done.
- **The split-ring commutator reverses the current every half turn** so a d.c. motor keeps turning one way.
- **Moving-coil meter: radial field → linear scale; d.c. only; aluminium frame damps it.**
- **Moving-iron: a.c. and d.c., non-linear scale.**
- **Ammeter = galvanometer + low shunt in PARALLEL; voltmeter = galvanometer + high multiplier in SERIES.**
- **Carbon microphone: sound changes the resistance of carbon granules.**

## Quick revision
- The motor effect: \(F = BIL \sin \theta\); Fleming's left-hand rule; factors.
- Parallel conductors: attraction and repulsion; \(F/L = \mu_{0}I_{1}I_{2}/2\pi r\); the ampere.
- Moving charges: \(F = qvB\); circular paths; CRTs, mass spectrometers, aurora.
- The d.c. motor: structure (coil, magnet, split ring, brushes), action, improvements, back e.m.f., uses.
- Electromagnets, electric bell, relay, carbon microphone.
- Moving-coil galvanometer (radial field, damping, sensitivity) and moving-iron meters.
- Shunts (S = I_g r_g/(I − I_g)) and multipliers (R = V/I_g − r_g).

=== Easy ways to remember ===
## In one minute
- **Current + field = force: \(F = BIL\).**
- **Left hand for motors: Field, Current, Motion (FBI: thuMb, First, seCond).**
- **Shunt in parallel → ammeter; multiplier in series → voltmeter.**

=== Step: The motor effect ===
## F = BIL 🧠 "Left hand: Father (Field), Current (Centre finger), Motion (thuMb)"
- **\(F = BIL \sin \theta\)**: 0.2 m, 5 A, 0.3 T, perpendicular → **0.3 N**; parallel → **0**.
- **Fleming's left-hand rule**: first finger = field, second = current, thumb = force.
- Reverse the current **or** the field → the force reverses.
- **Parallel wires:** same direction **attract**, opposite **repel**.
- **Formula:** \(F = BIL \sin \theta\); direction by Fleming's left-hand rule.
- ⚡ 0.5 T, 4 A, 0.2 m at 90° → **0.4 N**; at 30° → **0.2 N**; parallel → **0**.
- Parallel wires: same direction attract, opposite repel; the forces on them are equal.
- **Watch out:** change cm to m before using BIL.

=== Step: Moving charges ===
## Charges in fields 🧠 "Force ⟂ velocity → circle"
- **\(F = qvB\)**: electron at 2 × 10⁶ m/s in 0.5 T → **1.6 × 10⁻¹³ N**.
- Zero force if moving **parallel** to the field.
- Moves in a **circle**, r = mv/(qB); speed unchanged.
- Uses: **TV tubes**, mass spectrometers, cyclotrons, the aurora.
- **Formula:** \(F = Bqv \sin \theta\); in a circle r = mv/(qB); straight through crossed fields when v = E/B.
- ⚡ Alpha (2e) at 2 × 10⁵ m/s in 5 T → **3.2 × 10⁻¹³ N**.
- **Watch out:** an alpha particle carries **2e**; the magnetic force does no work on the charge.

=== Step: The d.c. motor and other devices ===
## Motor 🧠 "Split ring Swaps the current every half turn"
- Coil + magnet + **split-ring commutator** + **carbon brushes**.
- Faster with **more current, more turns, a stronger magnet, a soft-iron core, a bigger coil**.
- **Bell:** make-and-break electromagnet; **relay:** small current switches a big one.
- **Carbon microphone:** sound squeezes carbon granules → varying resistance → varying current.
- **Key points:** a motor changes electrical energy to mechanical energy; the split-ring commutator reverses the current every half-turn so the coil keeps turning one way.
- Magnetic-effect devices: bell, relay, loudspeaker, electromagnet, telephone earpiece.
- **Watch out:** an electric motor does not "produce" electricity; that is a generator.

=== Step: Meters, shunts and multipliers ===
## Meters 🧠 "Shunt Sideways (parallel) for Amps; Multiplier in line for Volts"
- **Moving-coil:** radial field → **linear scale**, **d.c. only**, aluminium frame damps it; sensitive with more turns, bigger area, stronger field, weaker springs.
- **Moving-iron:** a.c. and d.c., **uneven scale**.
- **Ammeter:** S = I_g r_g/(I − I_g): 5 Ω, 10 mA → 1 A needs **≈ 0.05 Ω** in parallel.
- **Voltmeter:** R = V/I_g − r_g: 10 V needs **995 Ω** in series.
- **Formula:** shunt S = I_g R_g/(I − I_g) in parallel; multiplier R = V/I_g − R_g in series.
- ⚡ 0–10 mA, 30 Ω → 0–10 A: **≈ 0.03 Ω** shunt. ⚡ 10 mA, 5 Ω → 15 V: **1495 Ω** multiplier.
- **Watch out:** a moving-coil meter cannot read a.c. without a rectifier.

## Quick summary
- Force on a current in a field; Fleming's left-hand rule.
- Parallel conductors; moving charges.
- The d.c. motor, electromagnets, bells, relays, carbon microphone.
- Moving-coil and moving-iron meters; shunts and multipliers.

## Quick revision: memory hooks
- 🧠 **Left hand for Motors: "FBI"** (thumb = Force, first finger = B field, second finger = I current).
- 🧠 **"Parallel to the field? No force at all."**
- 🧠 **"Same way attract, opposite repel"** for parallel currents (the opposite of magnet poles).
- 🧠 **"Split ring for d.c. motors, slip rings for a.c. generators."**
- 🧠 **"Shunt Sideways, Multiplier in a line":** ammeter shunt in parallel, voltmeter multiplier in series.
- 🧠 **"Moving coil: d.c. only; moving iron: both."**
- 🧠 **"Magnetic force turns, never speeds":** it changes direction, not speed.

## Quick revision: relationships
- **\(F = BIL \sin \theta\); \(F = Bqv \sin \theta\); r = mv/(qB).**
- **Velocity selector: \(v = E/B\).**
- **Shunt S = I_g R_g/(I − I_g); multiplier R = V/I_g − R_g.**
"""

N['Electromagnetic induction'] = r"""
## Electromagnetic induction
- **Electromagnetic induction** is the **production of an e.m.f. (and a current, if the circuit is closed) in a conductor when the magnetic flux linking it changes** (discovered by **Michael Faraday**, 1831).
- **Ways to change the flux (and induce an e.m.f.):**
  - **moving a magnet into or out of a coil** (or moving the coil relative to the magnet): a galvanometer connected to the coil deflects while there is motion; it deflects the **opposite way** when the magnet is withdrawn; **no deflection when the magnet is at rest** inside the coil;
  - **moving a straight conductor across a magnetic field** (cutting field lines);
  - **rotating a coil in a magnetic field** (generators);
  - **switching on or off (or varying) the current in a nearby coil** (mutual induction: transformers, the induction coil).

## Faraday's laws and Lenz's law
- **Faraday's first law:** **an e.m.f. is induced in a conductor whenever the magnetic flux linking it changes** (or whenever it cuts magnetic field lines).
- **Faraday's second law:** **the magnitude of the induced e.m.f. is directly proportional to the rate of change of magnetic flux linkage** (or the rate at which the conductor cuts the field lines): **\(E = -N \Delta \Phi \div \Delta t\)** (N = number of turns).
  - **Worked example:** a coil of 200 turns; the flux through it changes from 0.05 Wb to 0.01 Wb in 0.1 s: E = 200 × 0.04 ÷ 0.1 = **80 V**.
  - Example: a coil of 500 turns and area 4 × 10⁻³ m² is placed perpendicular to a field that falls uniformly from 0.6 T to zero in 0.2 s: \(\Delta \Phi = 0.6 \times 4 \times 10^{-3} = 2.4 \times 10^{-3} Wb\); E = 500 × 2.4 × 10⁻³ ÷ 0.2 = **6 V**.
- **Straight conductor moving across a field:** **\(E = BLv\)** (B = flux density, L = length, v = velocity perpendicular to the field). E.g. a rod 0.5 m long moving at 4 m/s perpendicular to a 0.2 T field: E = 0.2 × 0.5 × 4 = **0.4 V**. (An aeroplane's wings cutting the earth's vertical field component have a small e.m.f. across their tips.)
- **Lenz's law:** **the direction of the induced current is such that it opposes the change (motion) producing it.**
  - E.g. when the **N-pole of a magnet is pushed into a coil**, the induced current makes the near end of the coil a **N-pole** (repelling the magnet); when the magnet is **pulled out**, the near end becomes a **S-pole** (attracting it back).
  - **Lenz's law is a consequence of the conservation of energy:** **work must be done** against the opposing force to move the magnet; this mechanical work is converted into the electrical energy of the induced current. If the induced current helped the motion, energy would be created from nothing (impossible).
  - The minus sign in E = −NΔΦ/Δt expresses Lenz's law.
- **Direction: Fleming's right-hand rule (dynamo/generator rule):** hold the **thumb, first and second fingers of the right hand** mutually at right angles: **thuMb = Motion** of the conductor, **First finger = Field**, **seCond finger = induced Current**.

## Factors affecting the induced e.m.f.
- The magnitude of the induced e.m.f. increases with:
  1. the **speed (rate) of motion** of the magnet or coil (a faster change of flux);
  2. the **strength of the magnet (field)**;
  3. the **number of turns** of the coil;
  4. the **area** of the coil (and a **soft-iron core** inside the coil, which increases the flux).

## The a.c. generator (alternator/dynamo)
- A **generator** converts **mechanical energy into electrical energy** by electromagnetic induction.
- **Simple a.c. generator:** a **rectangular coil (armature)** rotated (by a turbine, an engine, or by hand) between the poles of a **magnet**; its ends are connected to **two separate slip rings** (complete copper rings) that rotate with the coil, with **carbon brushes** pressing on them to lead the current to the external circuit.
- **Action:** as the coil rotates, its sides cut the field lines, and the flux linking it changes continuously, inducing an e.m.f. that **reverses direction every half turn**: an **alternating e.m.f.** (sinusoidal): **\(E = E_{0} \sin \omega t\)**, where the **peak e.m.f. E₀ = NABω** (\(\omega = 2\pi f\)).
  - The e.m.f. is **maximum when the plane of the coil is parallel to the field** (the sides cut the lines fastest) and **zero when the plane is perpendicular to the field** (the sides move along the lines; flux linkage is maximum but changing slowest).
  - Example: a coil of 100 turns, area 0.01 m², rotating at 50 revolutions per second in a field of 0.2 T: E₀ = 100 × 0.01 × 0.2 × 2π × 50 = **62.8 V**.
  - The **frequency** of the a.c. = the number of revolutions per second; Nigerian mains: **50 Hz**.
- **Increasing the output:** faster rotation, a stronger magnet, more turns, a larger coil area, a soft-iron core. Large power-station alternators have a **rotating electromagnet (rotor)** inside **fixed coils (stator)**.

## The d.c. generator
- A **d.c. generator (dynamo)** is like the a.c. generator, but uses a **split-ring commutator** instead of slip rings. The commutator **reverses the connections to the external circuit every half turn**, at the moment the e.m.f. in the coil reverses, so the **output current flows in one direction** (a **fluctuating (pulsating) d.c.**: a series of positive humps). Using **many coils** at different angles with a multi-segment commutator gives a **smoother d.c.**
- **Bicycle dynamo:** a magnet rotates inside a fixed coil (giving a.c. for the lamp).
- **Comparison:** **a.c. generator = slip rings**; **d.c. generator (and d.c. motor) = split-ring commutator**. A motor and a generator have the same structure: a motor converts electrical → mechanical energy (motor effect, left-hand rule); a generator converts mechanical → electrical energy (induction, right-hand rule).

## Transformers
- A **transformer** **changes (steps up or steps down) an alternating voltage**, using **mutual induction**. It consists of **two coils**, the **primary** (input) and the **secondary** (output), wound on a **laminated soft-iron core**.
- **Action:** an **alternating current** in the primary produces a **changing magnetic flux** in the core, which links the secondary and **induces an alternating e.m.f.** in it (of the same frequency).
- **A transformer does not work with steady d.c.** (no changing flux → no induced e.m.f.).
- **Turns ratio:** **\(V_{s} \div V_{p} = N_{s} \div N_{p}\)** (secondary voltage ÷ primary voltage = secondary turns ÷ primary turns).
  - **Step-up transformer:** **Nₛ > Nₚ**: increases the voltage (decreases the current); used at **power stations** for transmission, in TV sets and X-ray machines (high voltages).
  - **Step-down transformer:** **Nₛ < Nₚ**: decreases the voltage (increases the current); used in **phone chargers, radios, doorbells, laptop adapters, welding**, and at substations.
- **For an ideal (100% efficient) transformer:** power in = power out: **\(V_{p}I_{p} = V_{s}I_{s}\)** → **\(I_{s}/I_{p} = N_{p}/N_{s}\)** (the current is transformed in the inverse ratio).
- **Efficiency** = (output power ÷ input power) × 100% = (VₛIₛ ÷ VₚIₚ) × 100%. Large transformers can be **over 95%** efficient.
- **Worked examples:**
  - a transformer has 500 turns on the primary and 25 turns on the secondary; the primary is connected to 240 V a.c.: Vₛ = 240 × 25 ÷ 500 = **12 V** (step-down);
  - a step-up transformer increases 11 kV to 330 kV; if the primary has 200 turns: Nₛ = 200 × 330/11 = **6000 turns**;
  - an ideal 240 V : 12 V transformer supplies 2 A to a lamp: power = 24 W; the primary current = 24 ÷ 240 = **0.1 A**;
  - a transformer with an input of 240 V, 0.5 A and an output of 12 V, 9 A: efficiency = 108 ÷ 120 × 100 = **90%**.
- **Energy losses in transformers and how they are reduced:**
  1. **Copper (resistance/heating) losses:** heat produced in the windings (I²R): use **thick, low-resistance copper wire**;
  2. **Eddy-current losses:** currents induced in the iron core heat it: **laminate the core** (thin sheets of soft iron insulated from each other by varnish), reducing the eddy currents;
  3. **Hysteresis losses:** energy used in repeatedly magnetising and demagnetising the core: use **soft iron** (easily magnetised and demagnetised);
  4. **Flux leakage:** not all the primary flux links the secondary: **wind the secondary on top of the primary** (or design the core well).
  - Large transformers are cooled with oil and fins.

## The induction coil
- An **induction coil** produces a **very high voltage (thousands of volts) from a low-voltage d.c. supply** (a battery). It consists of a **primary coil** of a **few turns of thick wire** and a **secondary coil** of **very many turns of fine wire**, wound on a **soft-iron core** made of a bundle of iron wires, with a **make-and-break (interrupter)** mechanism (like an electric bell) in the primary circuit, and a **capacitor** across the make-and-break contacts.
- **Action:** when the primary current flows, the core is magnetised and attracts the soft-iron armature of the make-and-break, **breaking the primary circuit**; the current (and flux) **collapses rapidly**, inducing a very high e.m.f. in the secondary (because of the large turns ratio and the rapid change); the core demagnetises, the spring restores the contact, and the cycle repeats rapidly. The **capacitor** absorbs the spark at the contacts (reducing **sparking** and making the break quicker, so the e.m.f. is larger).
- The e.m.f. at **break is much larger than at make** (the current falls very quickly at break but rises slowly at make), so the output is mainly in one direction.
- **Uses:** the **ignition system of petrol engines** (producing the spark at the **spark plugs**), operating discharge tubes and X-ray tubes in laboratories, electric fences, gas lighters (spark igniters).

## Common traps
- **An e.m.f. is induced only while the flux is changing** (no deflection with a stationary magnet).
- **\(E = -N\Delta \Phi /\Delta t\)** (Faraday); **\(E = BLv\)** for a moving rod.
- **Lenz: the induced current opposes the change**; it follows from **conservation of energy**.
- **Right-hand rule for generators (induced current); left-hand rule for motors.**
- **Faster, stronger, more turns, bigger area → bigger e.m.f.**
- **A.c. generator: slip rings; d.c. generator: split-ring commutator.**
- **Generator e.m.f. is maximum when the coil's plane is parallel to the field, zero when perpendicular; \(E_{0} = NAB\omega\).**
- **Transformers: \(V_{s}/V_{p} = N_{s}/N_{p}\); ideal: \(V_{p}I_{p} = V_{s}I_{s}\); they need a.c.**
- **Laminated core reduces eddy currents; soft iron reduces hysteresis; thick copper reduces I²R loss.**
- **Induction coil: high voltage from d.c. by make-and-break; car ignition.**

## Quick revision
- Electromagnetic induction; ways to induce an e.m.f.
- Faraday's laws (E = −NΔΦ/Δt, E = BLv); Lenz's law and the conservation of energy; Fleming's right-hand rule.
- Factors affecting the induced e.m.f.
- A.c. generator (slip rings, E = E₀ sin ωt, E₀ = NABω); d.c. generator (commutator).
- Transformers: turns ratio, step-up and step-down, current ratio, efficiency, losses and remedies; calculations.
- The induction coil and its uses.

=== Easy ways to remember ===
## In one minute
- **Change the flux → get an e.m.f.: \(E = -N \Delta \Phi /\Delta t\).**
- **Lenz: nature resists change** (energy conservation).
- **Generators use the RIGHT hand; transformers need a.c.: \(V_{s}/V_{p} = N_{s}/N_{p}\).**

=== Step: Faraday's and Lenz's laws ===
## Induction 🧠 "No change, no charge"
- E.m.f. only while the **flux changes**: magnet moving in/out of a coil.
- **\(E = N\Delta \Phi /\Delta t\)**: 200 turns, 0.04 Wb in 0.1 s → **80 V**.
- **Moving rod: \(E = BLv\)**: 0.2 T, 0.5 m, 4 m/s → **0.4 V**.
- **Lenz:** the induced current **opposes** the change (N-pole pushed in → N-pole made) → **conservation of energy**.

=== Step: Generators ===
## Generators 🧠 "Slip rings Supply a.c.; Split ring gives d.c."
- **Fleming's right-hand rule:** thuMb = Motion, First = Field, seCond = Current.
- **A.c. generator:** coil + magnet + **slip rings** + brushes; **\(E_{0} = NAB\omega\)**: 100 turns, 0.01 m², 0.2 T, 50 rev/s → **62.8 V**.
- Max e.m.f. when the coil plane is **parallel** to the field; zero when perpendicular.
- **D.c. generator:** **split-ring commutator** → one-way pulsating output.

=== Step: Transformers ===
## Transformers 🧠 "Volts follow the Turns; current goes the other way"
- **\(V_{s}/V_{p} = N_{s}/N_{p}\)**: 500 : 25 on 240 V → **12 V**.
- **Ideal: \(V_{p}I_{p} = V_{s}I_{s}\)**: 24 W at 12 V → primary **0.1 A**.
- **Step-up** at power stations; **step-down** in chargers. **Need a.c.**
- Losses: **copper (thick wire), eddy currents (laminate), hysteresis (soft iron), leakage (wind together)**.
- **Formula:** Vs/Vp = Ns/Np = Ip/Is.
- ⚡ 240 V with 3000 : 500 turns → **40 V**. ⚡ 2.2 kV → 110 V, 25 secondary turns → **500** primary turns.
- **Watch out:** stepping the voltage down steps the current **up** by the same factor.

=== Step: The induction coil ===
## Induction coil 🧠 "Make-and-break makes a big spark"
- **Few thick primary turns, many fine secondary turns**, soft-iron wire core.
- **Make-and-break** interrupts the d.c.; the rapid collapse of flux → **very high e.m.f.**
- **Capacitor** across the contacts reduces sparking; the e.m.f. at **break > make**.
- Uses: **car ignition (spark plugs)**, discharge tubes, gas lighters.

## Quick summary
- Electromagnetic induction; Faraday's and Lenz's laws.
- Factors affecting induced e.m.f.; Fleming's right-hand rule.
- A.c. and d.c. generators.
- Transformers and the induction coil.

## Quick revision: memory hooks
- 🧠 **"No change, no current":** flux must change (move it, or switch it).
- 🧠 **"Lenz Leans against the change"** (energy is conserved).
- 🧠 **Right hand for geneRators, Left hand for motors.**
- 🧠 **"Slip rings Supply a.c.; Split ring Straightens to d.c."**
- 🧠 **"Volts follow turns; amps go the other way."**
- 🧠 **"Laminate to kill eddies."**
- 🧠 **"Capacitor Calms the sparks"** on an induction coil.

## Quick revision: relationships
- **\(E = N\Delta \Phi /\Delta t\); \(E = BLv\).**
- **Vs/Vp = Ns/Np = Ip/Is; efficiency = VsIs/VpIp × 100 %.**
"""

N['Inductance'] = r"""
## Self-induction and inductance
- **Self-induction** is the **production of an induced e.m.f. in a coil due to a change of current in the same coil**. When the current in a coil changes, its own magnetic flux changes, and this induces a **back e.m.f.** which (by **Lenz's law**) **opposes the change of current** that produces it: it opposes the **growth** of current when the circuit is switched on and opposes the **decay** when it is switched off.
- **Self-inductance (L)** (the inductance) of a coil is the **ratio of the induced (back) e.m.f. to the rate of change of current** in it: **\(E = -L (\Delta I \div \Delta t)\)** → **\(L = E \div (\Delta I/\Delta t)\)**. Also, L = NΦ ÷ I (the flux linkage per unit current).
- **The unit of inductance is the henry (H):** a coil has an inductance of **1 henry** if an **e.m.f. of 1 volt** is induced in it when the current through it changes at the rate of **1 ampere per second**. (1 H = 1 V s A⁻¹ = 1 Wb/A.) Smaller units: millihenry (mH), microhenry (μH).
- **Worked examples:**
  - a coil of inductance 0.5 H has its current changed from 4 A to 0 in 0.1 s: back e.m.f. E = 0.5 × 4 ÷ 0.1 = **20 V**;
  - an e.m.f. of 12 V is induced when the current changes at 30 A/s: L = 12 ÷ 30 = **0.4 H**;
  - a coil of 0.2 H with the current rising at 50 A/s: E = **10 V**.
- **Factors on which the inductance depends:** L **increases** with the **number of turns** (L ∝ N²), the **cross-sectional area** of the coil, and a **soft-iron (ferromagnetic) core** (which greatly increases it); it **decreases** with the **length** of the coil (for the same turns). For a long solenoid: **L = μN²A ÷ l**.
- **Effects of self-induction in circuits:**
  - when a circuit containing an **inductor** (a coil with an iron core) is **switched on**, the current **grows gradually** (not instantly) to its steady value (a lamp in series lights slowly);
  - when it is **switched off**, the rapid collapse of the current induces a **large back e.m.f.**, which can cause a **spark** at the switch contacts (a neon lamp across the coil flashes); in the induction coil and car ignition this is used to make sparks.
  - A **non-inductive coil** (resistance boxes, wire-wound resistors) is made by **doubling the wire back on itself** before winding (the currents in the two halves flow in opposite directions, so their magnetic fields cancel).
- **Mutual induction** is the production of an induced e.m.f. in one coil due to a change of current in a **nearby** coil; the **mutual inductance M** is defined by E₂ = −M ΔI₁/Δt (in henries). It is the principle of the **transformer** and the **induction coil**.

## Energy stored in an inductor
- **Work is done** against the back e.m.f. to establish a current in an inductor; this energy is stored in the **magnetic field** of the inductor: **\(W = \tfrac{1}{2}LI^{2}\)** (joules).
  - Example: a coil of inductance 2 H carrying a current of 3 A stores W = ½ × 2 × 9 = **9 J**; doubling the current stores **four times** the energy.
  - Example: an inductor of 0.05 H carrying 4 A: W = ½ × 0.05 × 16 = **0.4 J**.
- When the current is switched off, this stored energy is released (e.g. as a spark at the switch, or as heat in a resistor).
- (Compare: a capacitor stores energy in its **electric** field, W = ½CV²; an inductor stores it in its **magnetic** field, W = ½LI².)

## Inductors in a.c. circuits (inductive reactance)
- An inductor **opposes changes in current**, so it offers opposition to **alternating current**: its **inductive reactance X_L = ωL = 2πfL** (in ohms). X_L **increases with frequency**: an inductor **passes d.c. (and low frequencies) easily** but **opposes high-frequency a.c.** (the opposite of a capacitor).
  - Example: a 0.1 H inductor at 50 Hz: X_L = 2π × 50 × 0.1 = **31.4 Ω**; at 500 Hz, 314 Ω.
- In a purely inductive a.c. circuit, the **current lags the voltage by 90° (π/2)**, and **no power is dissipated** on average (energy is stored and returned each cycle). (See "Simple a.c. circuits".)

## Applications of inductors
- **Chokes (choke coils):** an inductor used to **limit (control) alternating current with very little loss of energy** (unlike a resistor, which wastes power as heat): e.g. the **choke (ballast) in fluorescent lamps** (which also produces the high voltage pulse to start the lamp), in motor speed controls, and **smoothing chokes** in power supplies (blocking the a.c. ripple while passing d.c.).
- **Tuned (resonant) circuits:** an inductor and a capacitor together (an **LC circuit**) in **radio and TV receivers and transmitters** select (tune to) a particular frequency: **\(f_{0} = 1 \div (2\pi \sqrt{LC})\)**; oscillators.
- **Transformers** and **induction coils** (mutual induction); **ignition coils** in cars (the large back e.m.f. on breaking produces the spark).
- **Filters** in audio systems (loudspeaker crossovers separate high and low frequencies), electronic circuits; **induction heating and cooking**; **metal detectors** (a coil's inductance changes near metal); **traffic-light sensors** (loops in roads); **relays and electromagnets**; **wireless charging** (coupled coils).

## Common traps
- **Self-induction: a changing current in a coil induces a back e.m.f. in the same coil, opposing the change (Lenz).**
- **\(E = -L \Delta I/\Delta t\)**; unit of L = **henry**: 1 V when the current changes at 1 A/s.
- **L increases with more turns (∝ N²), bigger area and an iron core.**
- **Energy stored W = ½LI²** (not LI²).
- **Switching off an inductor gives a big back e.m.f. (spark).**
- **Inductive reactance X_L = 2πfL rises with frequency**: inductors pass d.c., block high-frequency a.c.; current **lags** voltage by 90°.
- **A choke controls a.c. with little power loss** (fluorescent lamp ballasts).
- **Non-inductive coil = wire doubled back before winding.**

## Quick revision
- Self-induction; back e.m.f.; Lenz's law.
- Inductance L = E/(ΔI/Δt); the henry; worked examples; factors (N², A, core, length).
- Growth and decay of current; sparks at break; non-inductive coils; mutual induction.
- Energy stored W = ½LI².
- Inductive reactance X_L = 2πfL; current lags by 90°.
- Applications: chokes, tuned LC circuits (f₀ = 1/2π√(LC)), transformers, ignition coils, filters, metal detectors.

=== Easy ways to remember ===
## In one minute
- **An inductor hates change: it fights current rising or falling.**
- **E = L × (rate of change of current); 1 henry = 1 volt per (amp per second).**
- **Energy = ½LI²; reactance = 2πfL.**

=== Step: Self-inductance ===
## Self-induction 🧠 "The coil argues with itself"
- Changing current → changing flux → **back e.m.f.** in the **same coil**, opposing the change.
- **\(E = L \Delta I/\Delta t\)**: 0.5 H, 4 A → 0 in 0.1 s → **20 V**.
- **Henry:** 1 V induced by 1 A/s; 12 V at 30 A/s → L = **0.4 H**.
- Bigger L with **more turns (N²), larger area, iron core**.

=== Step: Energy and switching ===
## Energy 🧠 "Half L I squared, stored in the magnetic field"
- **\(W = \tfrac{1}{2}LI^{2}\)**: 2 H at 3 A → **9 J**; double I → 4× energy.
- Switch on: current **grows slowly**; switch off: **large back e.m.f. → spark**.
- **Non-inductive coils:** wire doubled back (fields cancel).
- **Mutual induction:** change in one coil induces e.m.f. in another (transformers).

=== Step: Inductors in use ===
## Uses 🧠 "Choke Controls a.c. Cheaply"
- **X_L = 2πfL**: 0.1 H at 50 Hz → **31.4 Ω**; passes d.c., opposes high f.
- **Choke:** limits a.c. with little heat loss (fluorescent lamp ballasts, smoothing).
- **LC tuning:** f₀ = 1/(2π√(LC)) in radios.
- Ignition coils, transformers, filters, metal detectors, induction cookers.

## Quick summary
- Self-induction and inductance; the henry.
- Factors affecting inductance; mutual induction.
- Energy stored in an inductor.
- Inductive reactance and applications.

## Quick revision: memory hooks
- 🧠 **"Half L I squared" — like ½mv²** (L is like mass, I like speed).
- 🧠 **"Inductors in series add like resistors."**
- 🧠 **"X_L = 2πfL — reactance rises with frequency."**
- 🧠 **"Inductors hate change"** (back e.m.f.).
- 🧠 **"Henry for inductance."**
"""

N['Eddy current'] = r"""
## What eddy currents are
- **Eddy currents** are **induced currents that circulate (swirl) in closed loops within the body of a solid conductor (a metal plate, block or core)** when it **moves in a magnetic field** or is placed in a **changing magnetic field**. They are produced by **electromagnetic induction** (Faraday's law), like the currents in a coil, but inside the bulk of the metal.
- Because the resistance of a large piece of metal is **low**, eddy currents can be **very large**, producing **heating** (I²R) and, by **Lenz's law**, **opposing the motion or the change** that produces them (a **braking/damping** effect).
- **Demonstrations:**
  - **Waltenhofen's pendulum:** a **solid copper or aluminium plate** swinging as a pendulum between the poles of a strong electromagnet is **quickly brought to rest** (damped) when the magnet is switched on; a **slotted plate** (with cuts across its path) swings much more freely (the slots break up the eddy-current paths);
  - a **magnet dropped through a copper tube** falls very slowly (eddy currents in the tube oppose its motion), while a non-magnetic object falls normally;
  - an **aluminium disc** spinning between magnet poles slows down quickly;
  - a **jumping ring** (Thomson's ring): an aluminium ring placed on an iron core of a coil connected to a.c. **jumps up** (repelled by the eddy currents induced in it).

## Effects of eddy currents
- **Heating effect:** eddy currents produce **heat** in the conductor (I²R); in transformer cores, motor and generator armatures this is a **waste of energy** (reducing efficiency) and can cause **overheating**.
- **Damping (braking) effect:** by Lenz's law, the forces on the eddy currents **oppose the relative motion** between the conductor and the magnetic field.
- **Mechanical forces:** repulsion (jumping ring), and forces used to drive induction motors.

## Reduction of eddy currents
- Eddy currents (and the energy lost) are **reduced** by **increasing the resistance of their paths**:
  - **laminating** the iron cores of **transformers, motors, generators, chokes and induction coils**: the core is built from **thin sheets (laminations) of soft iron**, each **insulated** from the next by **varnish, paper or an oxide layer**; the laminations are arranged **parallel to the magnetic field** (so the flux passes easily) but they **break up the paths** of the eddy currents (which would flow perpendicular to the field), greatly increasing their resistance;
  - using **bundles of thin, insulated iron wires** as cores (as in the induction coil);
  - using **ferrite** (ceramic magnetic materials of very high resistivity) cores in high-frequency transformers and radio aerials;
  - **slotting** (cutting slots in) metal plates;
  - using powdered iron cores.

## Applications (uses) of eddy currents
- **Electromagnetic damping of moving-coil meters:** the coil of a **moving-coil galvanometer/ammeter** is wound on an **aluminium frame**; eddy currents induced in the frame as it moves **oppose its motion**, so the pointer comes to rest **quickly** without oscillating (**dead-beat** movement).
- **Electromagnetic (eddy-current) brakes:** in **trains, trams, roller coasters, heavy lorries and exercise bikes**: electromagnets near the rotating metal wheels or discs induce eddy currents that produce a **smooth braking force** without friction or wear (the braking force is greater at higher speeds).
- **Induction furnaces:** **high-frequency a.c.** in a coil around a crucible induces large eddy currents in the metal inside, **melting** it (used for melting and refining metals, making alloys, and heating in a vacuum without contamination).
- **Induction cooking (induction hobs):** a coil under the glass top carries high-frequency a.c.; it induces eddy currents in the **iron or steel base** of the pan, which **heats the pan directly** (the hob itself stays relatively cool); efficient and safe.
- **Electricity (energy) meters:** an **aluminium disc** rotates under the influence of eddy currents induced by the current and voltage coils; a permanent magnet provides eddy-current braking so that the speed is proportional to the power.
- **Speedometers** in vehicles: a rotating magnet driven by the wheels induces eddy currents in an aluminium cup (drag cup), producing a torque proportional to the speed, which moves the pointer against a hair spring.
- **Metal detectors** (at airports, for mines and treasure hunting) and **coin validators** in vending machines: metals in a changing magnetic field develop eddy currents whose magnetic fields are detected.
- **Induction motors** (a.c. motors in fans, pumps and washing machines): a rotating magnetic field induces eddy currents in the rotor, which is dragged round.
- **Non-destructive testing:** detecting cracks and flaws in metal parts (aircraft wheels, pipes): a crack changes the eddy-current pattern.
- **Separating metals** in recycling (eddy-current separators flick aluminium cans away from other waste); **magnetic levitation** (maglev trains).
- **Diathermy** (medical deep heating of tissues) and **induction welding/hardening** of metals.

## Common traps
- **Eddy currents are induced currents swirling inside solid metal** in a changing (or relative) magnetic field.
- **By Lenz's law they oppose the motion → damping/braking**; they also **produce heat**.
- **They waste energy in transformer cores → laminate the core** (thin insulated sheets parallel to the field).
- **Slotted plates swing freely; solid plates are damped quickly** (Waltenhofen's pendulum).
- **Uses: damping meters (aluminium frame), electromagnetic brakes, induction furnaces and cookers, energy meters, speedometers, metal detectors.**
- **Induction cookers heat the pan, not the hob**; the pan must be iron/steel.

## Quick revision
- Definition and cause of eddy currents; demonstrations (Waltenhofen's pendulum, magnet in a copper tube, jumping ring).
- Effects: heating, damping/braking, forces.
- Reduction: laminations, insulated iron wires, ferrites, slots.
- Applications: meter damping, brakes, induction furnaces, induction cooking, energy meters, speedometers, metal detectors, induction motors, crack testing, recycling.

=== Easy ways to remember ===
## In one minute
- **Eddy currents = whirlpools of induced current inside metal.**
- **They Heat and they Hold back (Lenz).**
- **Laminate to stop them in cores; use them for brakes, furnaces, cookers and meters.**

=== Step: What eddy currents are ===
## Eddies 🧠 "Whirlpools in the metal"
- Induced currents **circling inside solid conductors** in a changing or relative magnetic field.
- Low resistance → **large currents** → **heat** (I²R).
- **Lenz's law** → they **oppose the motion** (damping).
- **Waltenhofen's pendulum:** solid plate stops fast; **slotted plate** swings freely; magnet falls slowly in a copper tube.

=== Step: Reducing eddy currents ===
## Reduction 🧠 "Slice it thin, insulate between"
- **Laminate** transformer, motor and generator cores: thin soft-iron sheets **insulated with varnish**.
- Laminations **parallel to the field**, breaking the eddy paths.
- Bundles of insulated iron wires (induction coil); **ferrite** cores at high frequency.
- **Slots** in plates.

=== Step: Using eddy currents ===
## Uses 🧠 "Damp, Brake, Melt, Cook, Measure, Detect"
- **Damping:** aluminium frame of moving-coil meters (dead-beat).
- **Electromagnetic brakes** in trains and roller coasters (no wear).
- **Induction furnaces** melt metal; **induction cookers** heat iron pans directly.
- **Energy meters** (aluminium disc), **speedometers**, **metal detectors**, induction motors, crack testing.

## Quick summary
- What eddy currents are and how they are produced.
- Effects: heating and damping.
- Reducing them by lamination.
- Applications of eddy currents.

## Quick revision: memory hooks
- 🧠 **"Eddies Eat energy as heat."**
- 🧠 **"Laminate to Limit the loops."**
- 🧠 **"Eddies brake, damp and cook."**
"""

N['Simple a.c. circuits'] = r"""
## Alternating current and voltage
- **Direct current (d.c.)** flows in **one direction** only (from cells and batteries). **Alternating current (a.c.)** **reverses its direction periodically** (many times a second), varying **sinusoidally** with time; it is produced by **a.c. generators** (power stations). Nigerian mains: **220–240 V, 50 Hz**.
- **Equations:** **\(V = V_{0} \sin \omega t\)** and **\(I = I_{0} \sin \omega t\)**, where V₀ and I₀ are the **peak (maximum) values**, **\(\omega = 2\pi f\)** (angular frequency), f = frequency, T = 1/f = period.
  - Example: V = 311 sin(100πt): V₀ = 311 V; \(\omega = 100\pi\) → **f = 50 Hz**; T = **0.02 s**.

## Peak and r.m.s. values
- **Peak value (V₀, I₀):** the **maximum** value of the alternating voltage or current. **Peak-to-peak value** = 2V₀.
- **Root-mean-square (r.m.s.) or effective value:** the **value of the steady direct current (or voltage) that would produce the same heating effect (power) in a given resistor** as the alternating current. For a sinusoidal a.c.:
  - **I_rms = I₀ ÷ √2 ≈ 0.707 I₀**; **V_rms = V₀ ÷ √2 ≈ 0.707 V₀**; equivalently **I₀ = √2 I_rms ≈ 1.414 I_rms**.
- **Mains voltages are quoted as r.m.s. values:** 240 V r.m.s. mains has a **peak of 240 × √2 ≈ 339 V** (230 V → 325 V; 220 V → 311 V). A.c. ammeters and voltmeters read **r.m.s.** values.
- **The average (mean) value over a full cycle is zero**; over half a cycle it is 0.637 I₀ (2I₀/π).
- **Worked examples:**
  - an a.c. supply has a peak voltage of 100 V: V_rms = 100 ÷ 1.414 = **70.7 V**;
  - an r.m.s. current of 5 A has a peak of 5 × 1.414 = **7.07 A**;
  - **power in a resistor: P = I_rms² R = V_rms I_rms** (\(= \tfrac{1}{2}I_{0}^{2}R = \tfrac{1}{2}V_{0}I_{0}\)): a 240 V (r.m.s.) supply across a 48 Ω resistor: I_rms = **5 A**, P = **1200 W**.

## A.c. through a resistor
- In a **pure resistor**, the **current and voltage are in phase** (they reach their peaks and zeros at the same time): phase angle **0°**.
- **V_rms = I_rms R**; Ohm's law applies to r.m.s. values; **power is dissipated** (heat): P = I_rms²R.
- The resistance does not depend on the frequency.

## A.c. through a capacitor: capacitive reactance
- A capacitor **blocks d.c.** (no steady current flows once it is charged) but **allows a.c. to flow** (it charges and discharges continuously, so a current flows in the circuit).
- The opposition of a capacitor to a.c. is its **capacitive reactance**: **X_C = 1 ÷ (ωC) = 1 ÷ (2πfC)** (unit: **ohm**).
  - **X_C decreases as the frequency increases** (a capacitor passes high frequencies easily and **blocks low frequencies and d.c.**, for which X_C → ∞) and as C increases.
  - Example: a 10 μF capacitor at 50 Hz: X_C = 1 ÷ (2π × 50 × 10 × 10⁻⁶) = **318 Ω**; at 500 Hz: **31.8 Ω**.
- **V_rms = I_rms X_C.** In a **pure capacitive** circuit, the **current leads the voltage by 90° (π/2)** (the capacitor must charge before its voltage rises). **No power is dissipated** on average (energy is stored and returned each cycle).

## A.c. through an inductor: inductive reactance
- An **inductor** (a coil, especially with an iron core) opposes changes of current: its opposition to a.c. is its **inductive reactance**: **X_L = ωL = 2πfL** (ohms).
  - **X_L increases with frequency** (an inductor passes d.c. and low frequencies easily, but opposes high frequencies) and with L.
  - Example: a 0.2 H inductor at 50 Hz: X_L = 2π × 50 × 0.2 = **62.8 Ω**.
- **V_rms = I_rms X_L.** In a **pure inductive** circuit, the **current lags behind the voltage by 90°** (π/2). **No power is dissipated** on average.
- Memory aid: **"CIVIL"**: in a **C**apacitor, **I** leads **V**; **V** leads **I** in an inductor (**L**).

## R–L–C series circuits: impedance, phase angle and vector diagrams
- In a series circuit with resistance R, inductance L and capacitance C, the **same current** flows through all; the voltages across them are **not in phase**: V_R is in phase with I; V_L **leads** I by 90°; V_C **lags** I by 90° (so V_L and V_C are **opposite**). They are added as **vectors (phasors)** in a **vector (phasor) diagram**:
  - **V = √(V_R² + (V_L − V_C)²)** (not simply V_R + V_L + V_C).
- **Impedance (Z):** the **total opposition** of the circuit to a.c. (combining resistance and reactance): **Z = √(R² + (X_L − X_C)²)** (unit: **ohm**); **I_rms = V_rms ÷ Z**.
  - R–L only: Z = √(R² + X_L²); R–C only: Z = √(R² + X_C²).
- **Phase angle (φ)** between the current and the supply voltage: **tan φ = (X_L − X_C) ÷ R** (or (V_L − V_C)/V_R); **\(\cos \phi = R \div Z\)**.
  - If X_L > X_C, the circuit is **inductive** (the voltage leads the current); if X_C > X_L, it is **capacitive** (the current leads).
- **Worked examples:**
  - R = 30 Ω, X_L = 80 Ω, X_C = 40 Ω in series on a 100 V (r.m.s.) supply: Z = √(30² + 40²) = **50 Ω**; I = 100 ÷ 50 = **2 A**; \(\tan \phi = 40/30\) → **φ = 53°** (voltage leads); V_R = 60 V, V_L = 160 V, V_C = 80 V (V_L and V_C can exceed the supply voltage!); check: √(60² + 80²) = 100 V ✓;
  - a coil of resistance 6 Ω and inductive reactance 8 Ω on 240 V: Z = **10 Ω**; I = **24 A**;
  - R = 40 Ω with C (X_C = 30 Ω): Z = **50 Ω**.

## Effective (true) power and the power factor
- In an a.c. circuit, **power is dissipated only in the resistance**; the inductor and capacitor store and return energy.
- **True (average) power: P = V_rms I_rms cos φ = I_rms² R**.
- **Apparent power = V_rms I_rms** (in volt-amperes, VA).
- **Power factor = cos φ = R ÷ Z = true power ÷ apparent power**: it is **1** for a purely resistive circuit (φ = 0°) and **0** for a purely inductive or capacitive circuit (φ = 90°: no power consumed, "wattless current").
  - Example (from above): cos φ = 30/50 = **0.6**; P = 100 × 2 × 0.6 = **120 W** (= 2² × 30 ✓).
- Power companies prefer a **high power factor** (close to 1), so capacitors are added to factories with many motors (power-factor correction).
- **"Effective voltage"** = the r.m.s. voltage, V_rms = V₀/√2.

## Resonance in R–L–C circuits
- **Resonance** occurs when **X_L = X_C**: the reactances cancel, so:
  - the **impedance is minimum and equal to R** (\(Z = R\));
  - the **current is maximum** (\(I = V/R\));
  - the **current is in phase with the voltage** (φ = 0°, power factor = 1);
  - the voltages across L and C are equal and opposite (and can be much larger than the supply voltage).
- **Resonant frequency:** \(\omega L = 1/(\omega C)\) → **\(f_{0} = 1 \div (2\pi \sqrt{LC})\)**.
  - Example: L = 0.1 H and C = 10 μF: f₀ = 1 ÷ (2π√(0.1 × 10⁻⁵)) = 1 ÷ (2π × 10⁻³) ≈ **159 Hz**.
  - Example: L = 2 mH and C = 50 nF: \(\sqrt{LC} = \sqrt{10^{-10}} = 10^{-5}\); f₀ = 1/(2π × 10⁻⁵) ≈ **15.9 kHz**.
- **Application:** **tuning circuits** in **radio and TV receivers**: a **variable capacitor** (or inductor) in an LC circuit is adjusted until the circuit's resonant frequency equals that of the desired station, which then produces a large current (selected), while other frequencies are rejected; also oscillators in transmitters, filters, and metal detectors.

## Common traps
- **V_rms = V₀/√2 = 0.707V₀; V₀ = 1.414 V_rms**; meters and mains ratings are r.m.s.; 240 V r.m.s. → **339 V peak**.
- **Resistor: I and V in phase. Capacitor: I leads V by 90°. Inductor: V leads I by 90° ("CIVIL").**
- **X_C = 1/(2πfC) falls with frequency; X_L = 2πfL rises with frequency.**
- **Z = √(R² + (X_L − X_C)²)**; voltages add as vectors, not arithmetically.
- **tan φ = (X_L − X_C)/R; power factor cos φ = R/Z.**
- **True power = V_rms I_rms cos φ = I²R**; pure L or C circuits consume no power.
- **Resonance: X_L = X_C, Z = R (minimum), current maximum, φ = 0; \(f_{0} = 1/(2\pi \sqrt{LC})\).**

## Quick revision
- A.c. vs d.c.; \(V = V_{0} \sin \omega t\); frequency and period.
- Peak, peak-to-peak and r.m.s. values; mains values; power P = I_rms²R.
- Resistor (in phase), capacitor (X_C = 1/2πfC, I leads), inductor (X_L = 2πfL, I lags).
- R–L–C series: vector diagrams, impedance Z, phase angle; worked example.
- True power, apparent power, power factor.
- Resonance: conditions, f₀ = 1/(2π√(LC)), tuning radios.

=== Easy ways to remember ===
## In one minute
- **r.m.s. = peak ÷ √2 (240 V r.m.s. = 339 V peak).**
- **CIVIL: in C, I leads V; V leads I in L.**
- **Z = √(R² + (X_L − X_C)²); resonance when X_L = X_C, f₀ = 1/(2π√(LC)).**

=== Step: A.c. values ===
## Peak and r.m.s. 🧠 "Root two divides the peak"
- **\(V = V_{0} \sin \omega t\)**, ω = 2πf: 311 sin(100πt) → **50 Hz**, peak **311 V**.
- **V_rms = V₀/√2 ≈ 0.707V₀**: peak 100 V → **70.7 V**.
- r.m.s. = the d.c. that gives the **same heating**; meters read r.m.s.
- **P = I_rms²R**: 240 V on 48 Ω → 5 A, **1200 W**.
- **Key points:** r.m.s. = peak ÷ √2 = the d.c. that gives the same heating; \(T = 1/f\).
- ⚡ 240 V mains → peak **339 V**. ⚡ \(I = 10 \sin \omega t\) → **7.07 A** d.c. equivalent.
- ⚡ Peak 5 A in 10 Ω → **125 W** (use r.m.s.).
- **Watch out:** "d.c. equivalent" means the r.m.s. value, not the peak.

=== Step: R, C and L with a.c. ===
## Reactance 🧠 "CIVIL: Capacitor, I before V; V before I, L"
- **Resistor:** I and V **in phase**.
- **Capacitor: X_C = 1/(2πfC)** (10 μF at 50 Hz → **318 Ω**); blocks d.c.; **I leads V by 90°**.
- **Inductor: X_L = 2πfL** (0.2 H at 50 Hz → **62.8 Ω**); **I lags V by 90°**.
- Pure L or C: **no power used**.
- **Formula:** X_L = 2πfL, X_C = 1/(2πfC). In a capacitor the current leads by 90°; in an inductor it lags by 90°.
- ⚡ 2 H at 50/π Hz → **200 Ω**. ⚡ 25 µF at 200/π Hz → **100 Ω**.
- **Watch out:** change mH to H and µF to F before using the formulas.

=== Step: Impedance and power factor ===
## R–L–C 🧠 "Pythagoras for volts and ohms"
- **Z = √(R² + (X_L − X_C)²)**: 30, 80, 40 Ω → **50 Ω**; on 100 V → **2 A**.
- **tan φ = (X_L − X_C)/R** → 53°; **\(\cos \phi = R/Z = 0.6\)**.
- **True power = VI cos φ = I²R** → **120 W**.
- V_L and V_C can each **exceed** the supply voltage.
- **Formula:** Z = √(R² + (X_L − X_C)²); \(P = V I \cos \phi\).
- ⚡ 12 Ω with 16 Ω reactance on 100 V → Z = 20 Ω → **5 A**.
- ⚡ JAMB 2026: 240 V, 5 A, power factor 0.8 → **960 W**.
- **Watch out:** subtract V_C from V_L before squaring; never add all three voltages.

=== Step: Resonance ===
## Resonance 🧠 "X_L = X_C: Z smallest, I biggest"
- At resonance **X_L = X_C**, **\(Z = R\)**, current **maximum**, **in phase** (power factor 1).
- **\(f_{0} = 1/(2\pi \sqrt{LC})\)**: 0.1 H and 10 μF → **≈ 159 Hz**.
- **Radio tuning:** adjust a variable capacitor until f₀ = the station's frequency.
- **Key points:** X_L = X_C, Z = R (minimum), current maximum, phase angle 0. f₀ = 1/(2π√(LC)).
- ⚡ L and C both halved → f₀ doubles (1000 kHz → **2000 kHz**).
- ⚡ V_R = 30 V at resonance → the supply is **30 V**.
- **Watch out:** at resonance V_L and V_C can each be bigger than the supply voltage.

## Quick summary
- A.c. current and voltage; peak and r.m.s. values.
- A.c. through R, C and L; reactance.
- R–L–C circuits: impedance, phase angle, power factor.
- Resonance and tuning.

## Quick revision: memory hooks
- 🧠 **"Root two":** peak = √2 × r.m.s.; r.m.s. = peak ÷ √2.
- 🧠 **"CIVIL":** in a **C**apacitor, **I** leads **V**; **V** leads **I** in an inductor (**L**).
- 🧠 **"Coils hate fast, Capacitors hate slow":** X_L rises with f, X_C falls with f.
- 🧠 **"Pythagoras for impedance":** R on one side, (X_L − X_C) on the other.
- 🧠 **"Only R burns power."**
- 🧠 **"At resonance, L and C cancel, R rules":** Z = R, current biggest, angle 0.
- 🧠 **"Over π? Cancel it":** f = 50/π makes 2πf = 100.

## Quick revision: relationships
- **I_rms = I₀/√2; \(T = 1/f\).**
- **X_L = 2πfL; X_C = 1/(2πfC).**
- **Z = √(R² + (X_L − X_C)²); \(P = VI \cos \phi\), \(\cos \phi = R/Z\).**
- **\(f_{0} = 1/(2\pi \sqrt{LC})\).**
"""
