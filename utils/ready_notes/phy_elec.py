"""Physics notes: electrostatics, capacitors, cells, current electricity,
electrical energy and power, conduction through liquids and gases."""

N = {}

N['Electrostatics'] = r"""
## Charges in matter
- **Electrostatics** is the study of **electric charges at rest** (static electricity).
- All matter is made of atoms containing **positively charged protons** (in the nucleus), **negatively charged electrons** (around the nucleus) and uncharged **neutrons**. A normal atom is **neutral** (equal numbers of protons and electrons).
- A body becomes **charged** by **gaining or losing electrons** (protons don't move): **losing electrons → positively charged**; **gaining electrons → negatively charged**. Charge is **conserved** (never created or destroyed, only transferred).
- **The unit of charge is the coulomb (C)**. The charge of one electron e = **−1.6 × 10⁻¹⁹ C** (the smallest charge, the **elementary charge**); charge is quantised: \(Q = ne\).
  - Example: a body with a charge of −3.2 × 10⁻¹⁸ C has gained 3.2 × 10⁻¹⁸ ÷ 1.6 × 10⁻¹⁹ = **20 electrons**.
- **Law of electrostatics (fundamental law of charges):** **like charges repel; unlike charges attract**. A charged body also **attracts light uncharged objects** (bits of paper, dust) by induction. **Repulsion is the sure test** for the sign of a charge (attraction could be to an uncharged body).
- **Conductors** (metals, graphite, the human body, the earth, salt water) allow charges to flow through them (they have free electrons); **insulators** (glass, plastic, rubber, polythene, ebonite, silk, dry wood, wool, amber) don't, so charges stay where they are put.

## Charging by friction, contact and induction
- **Friction (rubbing):** rubbing two different insulators together transfers electrons from one to the other: they gain **equal and opposite charges**.
  - **Glass rod rubbed with silk → glass positive** (loses electrons), silk negative.
  - **Ebonite (or polythene) rod rubbed with fur (or wool) → ebonite negative** (gains electrons), fur positive.
  - Examples: combing dry hair (the comb picks up bits of paper); clothes crackling when removed; a balloon rubbed on a sweater sticks to a wall; car bodies and aircraft charged by air friction; the shock from a car door; dust on TV screens.
- **Contact (conduction):** touching an uncharged conductor with a charged body **shares** the charge: the conductor gets a charge of the **same sign** as the charging body.
- **Induction:** charging a conductor **without touching it**:
  1. bring a charged rod (say **negative**) **near** (not touching) an insulated metal sphere: electrons in the sphere are **repelled to the far side**, leaving the near side positive (**induced charges**);
  2. **earth** the sphere (touch it with a finger): the repelled electrons flow **to earth**;
  3. **remove the earth connection first** (while the rod is still near);
  4. **then remove the rod**: the sphere is left with a charge **opposite** to that of the rod (**positive**), spread over its surface.
  - **Induction gives the opposite charge; contact gives the same charge.** The charging rod loses none of its charge in induction.
  - **Two spheres in contact:** bring a charged rod near two touching spheres, separate them, then remove the rod: they acquire **equal and opposite** charges.

## The gold-leaf electroscope
- The **gold-leaf electroscope** detects and tests charges: a **metal cap** connected to a **metal rod** with a thin **gold leaf** (or aluminium foil) attached at the bottom, inside a glass-fronted case (to protect it from draughts), insulated from the case.
- **Uses:**
  1. **detecting a charge**: a charged body brought near the cap makes the **leaf diverge** (rise) by induction;
  2. **testing the sign of a charge**: first **charge the electroscope** with a known charge (e.g. positive). Bring the test body near the cap: if the **divergence increases**, the body has the **same** charge (positive); if it **decreases**, the body has the **opposite** charge **or is uncharged** (so **only an increase** is a reliable test);
  3. **testing insulators and conductors**: touch the cap of a charged electroscope with the material: if the leaf **collapses quickly**, it is a **good conductor**; if it collapses slowly, a poor conductor; if it stays, an **insulator**;
  4. **comparing potentials** (the divergence is a measure of the potential of the cap);
  5. **detecting radiation** (ionising radiation ionises the air, making the leaf collapse).
- **Charging an electroscope by induction:** bring a charged rod near the cap, earth the cap, remove the earth, then remove the rod: the leaf diverges with the opposite charge.

## Distribution of charges and the action of points
- On a **conductor**, charges reside on the **outside surface** only (no charge inside a hollow conductor: **Faraday's ice-pail experiment**).
- Charge concentrates where the surface is **most curved (sharpest)**: the **surface charge density is greatest at sharp points** and least on flat parts.
- **Action of points (corona discharge):** at a sharp point, the charge density is so high that the strong electric field **ionises the surrounding air**; ions of the opposite sign are attracted to the point and neutralise its charge, while ions of the same sign are repelled (an "electric wind" that can blow a candle flame aside). So a charged conductor with a sharp point **loses its charge quickly**.
  - **Applications:** **lightning conductors**; the **Van de Graaff generator** (combs of points spray charge onto a belt and collect it at the dome); electrostatic precipitators.

## Coulomb's inverse square law
- **Coulomb's law:** **the force between two point charges is directly proportional to the product of the charges and inversely proportional to the square of the distance between them**:
  - **\(F = kQ_{1}Q_{2} \div r^{2} = Q_{1}Q_{2} \div (4\pi \varepsilon_{0}r^{2})\)**;
  - **k = 1/(4πε₀) = 9 × 10⁹ N m² C⁻²**; **ε₀ = permittivity of free space = 8.85 × 10⁻¹² F/m** (C² N⁻¹ m⁻²).
  - The force is **repulsive for like charges, attractive for unlike charges**, and acts along the line joining them.
- **Worked examples:**
  - two charges of +2 μC and +3 μC are 0.3 m apart: F = 9 × 10⁹ × 2 × 10⁻⁶ × 3 × 10⁻⁶ ÷ 0.09 = **0.6 N** (repulsive);
  - **inverse square:** doubling the distance makes the force **one quarter**; halving it makes it four times; doubling both charges makes it four times.
- **In a medium** of relative permittivity εᵣ, the force is reduced: \(F = Q_{1}Q_{2} \div (4\pi \varepsilon_{0}\varepsilon_{r}r^{2})\).

## Electric field and field intensity
- An **electric field** is the **region around a charge in which another charge experiences a force**.
- **Electric field lines (lines of force)** show the direction of the force on a **positive test charge**: they go **outward from positive charges** and **inward to negative charges**; they never cross; they are closer where the field is stronger; between two parallel oppositely charged plates, the field is **uniform** (parallel, equally spaced lines).
- **Electric field intensity (strength) E** at a point = the **force per unit positive charge** placed there: **\(E = F \div q\)**; unit **N/C** (equivalent to **V/m**). It is a **vector**.
  - For a point charge Q: **\(E = kQ \div r^{2} = Q \div (4\pi \varepsilon_{0}r^{2})\)**.
  - Example: the field 0.2 m from a charge of 4 × 10⁻⁸ C: E = 9 × 10⁹ × 4 × 10⁻⁸ ÷ 0.04 = **9000 N/C**; the force on an electron there: F = eE = 1.6 × 10⁻¹⁹ × 9000 = **1.44 × 10⁻¹⁵ N**.
- **Uniform field between parallel plates:** **\(E = V \div d\)** (V = p.d., d = separation). E.g. 200 V across plates 4 mm apart: E = 200 ÷ 0.004 = **5 × 10⁴ V/m**.

## Electric potential and potential difference
- **Electric potential (V)** at a point = the **work done in bringing a unit positive charge from infinity to that point**; unit the **volt (V)** = J/C. For a point charge: **\(V = kQ \div r = Q \div (4\pi \varepsilon_{0}r)\)** (a scalar; positive near positive charges).
- **Potential difference (p.d.)** between two points = the **work done in moving a unit positive charge from one point to the other**: **\(V = W \div Q\)** → **\(W = QV\)**. **1 volt** = 1 joule per coulomb. The **earth is taken as zero potential**.
  - Example: moving a charge of 5 μC through a p.d. of 200 V needs W = 5 × 10⁻⁶ × 200 = **1 × 10⁻³ J**.
  - **Electron-volt (eV):** the energy gained by an electron accelerated through 1 V = **1.6 × 10⁻¹⁹ J**.
  - An electron accelerated through a p.d. V gains KE = eV: \(\tfrac{1}{2}mv^{2} = eV\).
- **Relation between field and potential:** **E = −dV/dr** (the field is the potential gradient); in a uniform field, E = V/d.
- **Equipotential surfaces** are surfaces on which all points have the same potential; they are perpendicular to the field lines; **no work is done moving a charge along an equipotential**. A conductor's surface is an equipotential.

## Electric discharge and lightning
- **Electric discharge** is the **loss (neutralisation) of charge** from a charged body, through conductors, by sparks, through ionised air (action of points), or through damp air.
- **Lightning** is a **huge electric discharge (spark)** between a **charged cloud and the earth** (or between clouds). Clouds become charged by **friction** between rising and falling water droplets and ice crystals (the **base of a thundercloud is usually negative**, the top positive). When the p.d. becomes very large (millions of volts), the air is **ionised** and a giant spark passes, heating the air enormously; the sudden expansion of the air causes **thunder**.
- **Lightning conductor:** a **thick copper strip** fixed to the outside of a tall building, with **sharp spikes at the top** (above the highest point of the building) and its lower end connected to a **copper plate buried deep in moist earth**. When a charged cloud passes over, **induced charges** collect on the spikes; by the **action of points**, the air around them is ionised, and the charge on the cloud is **neutralised gradually**; if lightning does strike, the conductor provides an **easy (low-resistance) path** for the charge to flow safely **to earth**, protecting the building.
- **Safety in a thunderstorm:** avoid standing under tall isolated trees or in open fields, avoid holding metal objects or swimming; a car (metal shell) or a building is safer; unplug electrical appliances.
- **Dangers of static electricity:** sparks igniting petrol vapour (fuel tankers are earthed with a chain or strap; aircraft are earthed during refuelling), flour or coal dust explosions, shocks; damaging electronic chips.
- **Useful applications of electrostatics:** **photocopiers and laser printers**, **electrostatic precipitators** (removing smoke and dust from chimney gases), **spray painting** of cars (charged paint droplets are attracted evenly to the oppositely charged car body), crop spraying, the inkjet printer, the Van de Graaff generator, capacitors.

## Common traps
- **Charging = gaining or losing electrons** (protons don't move); losing electrons → positive.
- **Glass + silk → glass positive; ebonite/polythene + fur → ebonite negative.**
- **Like repel, unlike attract; repulsion is the sure test.**
- **Induction gives the opposite charge** (earth, remove earth, then remove the rod); contact gives the same charge.
- **Electroscope: only an increase in divergence proves the same charge.**
- **Charge gathers at sharp points** (action of points; lightning conductors).
- **F = kQ₁Q₂/r²**, k = 9 × 10⁹; inverse square law.
- **\(E = F/q = kQ/r^{2} (N/C)\); uniform field E = V/d (V/m); \(V = kQ/r\); \(W = QV\).**
- **Lightning conductor: sharp spikes + thick copper strip + buried plate.**

## Quick revision
- Charges in matter; the coulomb; e = 1.6 × 10⁻¹⁹ C; law of charges; conductors and insulators.
- Charging by friction, contact and induction.
- The gold-leaf electroscope and its uses.
- Charge distribution; action of points.
- Coulomb's law; electric field lines; field intensity E = F/q = kQ/r², E = V/d.
- Potential V = kQ/r; \(\text{p.d.} V = W/Q\); the electron-volt; equipotentials.
- Discharge, lightning and the lightning conductor; dangers and uses of static electricity.

=== Easy ways to remember ===
## In one minute
- **Charge = extra or missing electrons. Like repel, unlike attract.**
- **F = kQ₁Q₂/r²; \(E = F/q\); \(V = W/Q\).**
- **Charge crowds at sharp points** → lightning conductors.

=== Step: Charges and charging ===
## Charging 🧠 "Lose electrons → Positive; Gain → Negative"
- Only **electrons move**; charge is conserved; **e = 1.6 × 10⁻¹⁹ C**.
- **Glass + silk → glass +**; **ebonite/polythene + fur → ebonite −**.
- **Contact → same sign; induction → opposite sign** (rod near, earth, remove earth, remove rod).
- Like charges **repel**, unlike **attract**.
- **Key points:** only electrons move; losing electrons → positive. Ebonite + fur → ebonite negative; glass + silk → glass positive. Contact → same sign; induction → opposite sign.
- ⚡ 4.0 × 10⁻¹⁸ C of charge = 4.0 × 10⁻¹⁸ ÷ 1.6 × 10⁻¹⁹ = **25** extra electrons.
- ⚡ +rod X near sphere Y, touch Y with a finger, take the finger away, then the rod → Y is **negative**.
- **Watch out:** attraction does not prove a body is charged (an uncharged body is attracted too); repulsion does.

=== Step: The electroscope and the action of points ===
## Electroscope 🧠 "Increase = same; decrease = maybe opposite or neutral"
- Leaf diverges when a charge is near.
- On a charged electroscope: **bigger divergence → same sign** (the only sure test).
- Fast collapse on touching → conductor; no collapse → insulator.
- Charges live on the **outside** and crowd at **sharp points** → action of points.
- **Key points:** same-sign rod near the cap → leaves open wider; opposite-sign → they close a little; a sharp pin nearby → they collapse. Charge sits on the outside and gathers at sharp points.
- Uses: lightning conductor (pointed, earthed), the chain on a petrol tanker (earths the charge), the electrophorus (many charges by induction).
- **Watch out:** joined conductors end at the **same potential**, not with the same charge.

=== Step: Coulomb's law and the field ===
## Coulomb 🧠 "Charges multiply, distance squared divides (like gravity)"
- **F = kQ₁Q₂/r²**, **k = 9 × 10⁹ N m² C⁻²**: 2 μC and 3 μC at 0.3 m → **0.6 N**.
- Double r → **F/4**.
- **\(E = F/q = kQ/r^{2}\)** (N/C); uniform plates **\(E = V/d\)**: 200 V across 4 mm → **5 × 10⁴ V/m**.
- Field lines run **from + to −**.
- **Formula:** F = kq₁q₂/r², E = F/q, E = V/d for parallel plates.
- ⚡ 1.0 µC and 1.0 µC, 0.2 m apart → **0.225 N**; double the gap → **0.056 N** (a quarter).
- ⚡ 4 N on 0.2 C → **20 N/C**. ⚡ 600 V across 8 mm → **7.5 × 10⁴ V/m**.
- **Watch out:** change µC to C (× 10⁻⁶) and cm to m before squaring.

=== Step: Potential and lightning ===
## Potential 🧠 "Volt = Joule per coulomb"
- **\(V = W/Q\) → \(W = QV\)**: 5 μC through 200 V → **1 mJ**; **1 eV = 1.6 × 10⁻¹⁹ J**.
- Point charge: **\(V = kQ/r\)**; equipotentials ⟂ field lines.
- **Lightning:** charged cloud → huge spark; air expands → **thunder**.
- **Lightning conductor:** spikes on top, thick copper strip, plate in moist earth; earthing fuel tankers.
- **Formula:** \(V = W/q\); an electron through V gains eV joules; \(V = kQ/r\).
- ⚡ 0.08 J to move 100 µC → **800 V**. ⚡ Through 40 kV → **6.4 × 10⁻¹⁵ J**. ⚡ 4.8 × 10⁻¹⁷ J gained → **300 V**.
- **Watch out:** 1 eV = 1.6 × 10⁻¹⁹ J; potential is a scalar, so add potentials with their signs.

## Quick summary
- Charges; charging by friction, contact and induction.
- The gold-leaf electroscope; action of points.
- Coulomb's law; electric field and potential.
- Lightning and the lightning conductor.

## Quick revision: memory hooks
- 🧠 **"Like charges repel, unlike attract; repulsion is the real test."**
- 🧠 **"Ebonite Eats electrons (negative); Glass Gives them (positive)."**
- 🧠 **"Contact copies, induction inverts":** contact gives the same sign, induction the opposite.
- 🧠 **"Near, earth, finger off, rod off"** for charging by induction.
- 🧠 **"Same sign swells the leaves; opposite sign shrinks them."**
- 🧠 **"Charge lives Outside and crowds at Points"** (lightning conductor, the action of points).
- 🧠 **"Chain to the ground keeps the tanker sound."**
- 🧠 **Coulomb is an inverse-square law: "double the gap, quarter the force".**
- 🧠 **"Field is Force per charge; Potential is work Per charge."**

## Quick revision: relationships
- **F = kq₁q₂/r², k = 9 × 10⁹ N m² C⁻².**
- **\(E = F/q = kQ/r^{2} = V/d\).**
- **\(V = W/q = kQ/r\); KE gained = qV.**
- **n = Q/e, e = 1.6 × 10⁻¹⁹ C.**
"""

N['Capacitors'] = r"""
## What a capacitor is
- A **capacitor** is a device for **storing electric charge (and electrical energy)**. It consists of **two conducting plates separated by an insulator** called the **dielectric** (air, paper, mica, ceramic, plastic, oil, waxed paper).
- **Charging:** when a capacitor is connected to a battery, electrons flow from one plate to the battery and from the battery to the other plate, so the plates acquire **equal and opposite charges (+Q and −Q)**; current flows until the **p.d. across the capacitor equals the battery e.m.f.** **Discharging:** connecting the plates together (or through a resistor) lets the charges flow back and neutralise; a brief current flows.
- **A capacitor blocks steady d.c.** (no current flows once it is charged) but **allows a.c. to pass** (it charges and discharges continuously).

## Capacitance
- **Capacitance (C)** = the **ratio of the charge on either plate to the p.d. between the plates**: **\(C = Q \div V\)**; unit the **farad (F)** = 1 C/V. The farad is very large; practical units: **microfarad (μF) = 10⁻⁶ F**, **nanofarad (nF) = 10⁻⁹ F**, **picofarad (pF) = 10⁻¹² F**.
  - Example: a 20 μF capacitor connected to a 12 V supply stores Q = CV = 20 × 10⁻⁶ × 12 = **2.4 × 10⁻⁴ C**.
  - Example: a capacitor stores 6 × 10⁻⁴ C at 300 V: C = **2 μF**.

## Parallel-plate capacitor: factors affecting capacitance
- **\(C = \varepsilon A \div d = \varepsilon_{0}\varepsilon_{r}A \div d\)**, where A = the **area of overlap** of the plates, d = the **separation**, ε₀ = 8.85 × 10⁻¹² F/m (permittivity of free space) and εᵣ = **relative permittivity (dielectric constant)** of the material between the plates.
- **The capacitance increases when:**
  1. the **area of overlap (A)** of the plates **increases** (\(C \propto A\));
  2. the **distance (d)** between the plates **decreases** (\(C \propto 1/d\));
  3. a **dielectric of higher permittivity** is placed between the plates (C ∝ εᵣ): e.g. inserting glass or mica instead of air increases C several times (εᵣ: air ≈ 1, paper ≈ 3.5, glass ≈ 5–10, mica ≈ 6, water ≈ 80).
- **Worked example:** two plates of area 0.02 m² are 1 mm apart in air: C = 8.85 × 10⁻¹² × 0.02 ÷ 0.001 = **1.77 × 10⁻¹⁰ F (177 pF)**; with a dielectric of εᵣ = 5: **885 pF**; doubling the separation halves C.
- **Experiment:** a charged parallel-plate capacitor connected to an electroscope (charge Q constant): moving the plates **apart** makes the electroscope leaf **diverge more** (the p.d. V = Q/C increases because C decreases); inserting a dielectric makes the leaf **collapse a little** (C increases, V decreases).

## Types and functions of capacitors
- **Types:**
  - **paper capacitors** (strips of metal foil separated by waxed paper, rolled up);
  - **mica capacitors** (stable, accurate, for high frequencies);
  - **ceramic capacitors** (small, cheap);
  - **electrolytic capacitors** (very large capacitance in a small size, from a very thin oxide film as dielectric; **polarised**: must be connected the right way round, + to +);
  - **variable (air) capacitors** (one set of plates rotates into another, changing the overlap area; used for **tuning radios**);
  - plastic-film (polyester, polystyrene) capacitors.
- **Functions/uses:**
  - **tuning circuits** in radio and TV receivers (with an inductor: f = 1/(2π√(LC)));
  - **smoothing** the output of rectifiers in power supplies (smoothing ripples in d.c.);
  - **blocking d.c. while passing a.c.** (coupling between amplifier stages);
  - **storing energy**: camera **flash guns**, defibrillators, backup power for memory;
  - **timing circuits** (with resistors: time constant RC) in flashing lights, windscreen wipers, oscillators;
  - **reducing sparking** at switch contacts (in car ignition systems) and suppressing radio interference;
  - **power-factor correction** in a.c. power systems; touch screens and sensors.

## Capacitors in series and in parallel
- **In parallel:** the **p.d. is the same** across each capacitor, and the charges add: **\(C = C_{1} + C_{2} + C_{3}\)** (the total capacitance is **larger** than any single one). E.g. 2 μF and 4 μF in parallel → **6 μF**.
- **In series:** each capacitor carries the **same charge Q**, and the p.d.s add: **\(1/C = 1/C_{1} + 1/C_{2} + 1/C_{3}\)** (the total is **smaller** than the smallest one). For two: **\(C = C_{1}C_{2} \div (C_{1} + C_{2})\)**. E.g. 2 μF and 4 μF in series → 8/6 = **1.33 μF**; two equal capacitors C in series → C/2.
- **Note:** this is the **opposite** of resistors (capacitors in parallel add; resistors in series add).
- **Worked example:** 3 μF and 6 μF in series across 12 V: C = 18/9 = **2 μF**; Q = 2 × 10⁻⁶ × 12 = **24 μC** (same on each); V across 3 μF = 24/3 = **8 V**; across 6 μF = **4 V** (the smaller capacitor takes the larger p.d.).
- **Mixed:** e.g. 2 μF in series with a parallel pair of 3 μF and 3 μF (= 6 μF): C = 2 × 6 ÷ 8 = **1.5 μF**.

## Energy stored in a capacitor
- The **work done in charging** a capacitor is stored as **electrical (potential) energy** in the electric field between the plates:
  - **W = ½QV = ½CV² = Q² ÷ 2C**.
  - It equals the **area under the graph of V against Q** (a triangle).
  - (Only half the energy supplied by the battery, QV, is stored; the other half is lost as heat in the connecting wires.)
- **Worked examples:**
  - a 10 μF capacitor charged to 100 V stores W = ½ × 10 × 10⁻⁶ × 100² = **0.05 J**;
  - a 2000 μF capacitor in a camera flash charged to 300 V stores ½ × 2 × 10⁻³ × 9 × 10⁴ = **90 J**;
  - a capacitor with a charge of 4 × 10⁻⁴ C at 200 V: W = ½ × 4 × 10⁻⁴ × 200 = **0.04 J**.
- **Doubling the p.d.** stores **four times** the energy (W ∝ V²).

## Common traps
- **\(C = Q/V\)**; unit farad; **\(1 \mu F = 10^{-6} F\)**, 1 pF = 10⁻¹² F.
- **\(C = \varepsilon_{0}\varepsilon_{r}A/d\)**: bigger area, smaller gap or a better dielectric → bigger C.
- **Capacitors block d.c. and pass a.c.**
- **Parallel: C = C₁ + C₂ (adds). Series: 1/C = 1/C₁ + 1/C₂ (smaller)** — the opposite of resistors.
- **In series: the same Q on each; the smaller capacitor has the larger p.d.**
- **Energy W = ½CV² = ½QV = Q²/2C** (not CV²).
- **Electrolytic capacitors are polarised**; variable capacitors tune radios.

## Quick revision
- Structure; charging and discharging; blocking d.c.
- Capacitance C = Q/V; units.
- Parallel-plate capacitor C = εA/d; factors; experiment with an electroscope.
- Types (paper, mica, ceramic, electrolytic, variable) and functions (tuning, smoothing, coupling, storage, timing).
- Series and parallel combinations; worked example.
- Energy W = ½CV²; examples.

=== Easy ways to remember ===
## In one minute
- **Capacitor = two plates + an insulator; stores charge: \(Q = CV\).**
- **Bigger plates, closer together, better dielectric → bigger C.**
- **Energy = ½CV². Parallel adds, series shrinks (opposite of resistors).**

=== Step: Capacitance ===
## Q = CV 🧠 "Charge = Capacity × Voltage"
- Two plates and a **dielectric**; charges to the supply voltage; **blocks d.c., passes a.c.**
- **\(C = Q/V\)** (farads; μF, nF, pF).
- 20 μF at 12 V → **2.4 × 10⁻⁴ C**.
- Discharge through a resistor or a wire.
- **Formula:** C = Q/V (farad; 1 µF = 10⁻⁶ F).
- ⚡ 2.0 µF on 5 V → **10 µC**. ⚡ 2 µF at 120 V → **240 µC**.
- **Watch out:** a capacitor blocks steady d.c. once it has charged.

=== Step: The parallel-plate capacitor ===
## Factors 🧠 "Area Up, Distance Down, Dielectric in → C Up"
- **\(C = \varepsilon_{0}\varepsilon_{r}A/d\).**
- 0.02 m², 1 mm, air → **177 pF**; εᵣ = 5 → 885 pF.
- Plates pulled apart → C falls → V rises (electroscope leaf rises).
- Types: paper, mica, ceramic, **electrolytic (polarised)**, **variable (radio tuning)**.

=== Step: Series and parallel ===
## Combinations 🧠 "Capacitors are Contrary: Parallel Plus, Series Shrinks"
- **Parallel:** \(C = C_{1} + C_{2}\): 2 + 4 → **6 μF**.
- **Series:** \(1/C = 1/C_{1} + 1/C_{2}\): 2 and 4 → **1.33 μF**; equal pair → C/2.
- Series 3 μF + 6 μF on 12 V → 2 μF, **24 μC each**, **8 V and 4 V**.
- Uses: tuning, **smoothing**, coupling, **flash guns**, timing.

=== Step: Energy stored ===
## Energy 🧠 "Half C V squared"
- **W = ½QV = ½CV² = Q²/2C** = area under the V–Q graph.
- 10 μF at 100 V → **0.05 J**; 2000 μF at 300 V → **90 J** (camera flash).
- Double V → **4×** the energy.
- Half the battery's energy is lost as heat while charging.
- **Formula:** \(W = \tfrac{1}{2}CV^{2}\).
- ⚡ 8 µF at 100 V → **0.04 J**. ⚡ 0.2 J at 110 V → **≈ 33 µF**.
- **Watch out:** doubling V makes the energy **four** times as big.

## Quick summary
- What capacitors are; capacitance C = Q/V.
- Parallel-plate capacitors and the factors affecting C.
- Types and uses.
- Series and parallel combinations; energy stored.

## Quick revision: memory hooks
- 🧠 **"\(Q = CV\): Charge = Capacity × Volts."**
- 🧠 **"Capacitors are rebels":** they add in parallel and use reciprocals in series (the opposite of resistors).
- 🧠 **"Series shares the charge, parallel shares the voltage."**
- 🧠 **"Area Up, Distance Down, Dielectric in → C goes up."**
- 🧠 **"Half C V squared"** for the energy stored.
- 🧠 **"Small capacitor, big p.d."** in series.

## Quick revision: relationships
- **\(Q = CV\); \(C = \varepsilon A/d\); ε = ε_r ε₀ (ε₀ = 8.85 × 10⁻¹² F/m).**
- **Parallel C = ΣC; series 1/C = Σ1/C.**
- **W = ½CV² = ½QV = Q²/2C.**
"""

N['Electric cells'] = r"""
## Electric cells
- An **electric cell** **converts chemical energy into electrical energy**. It has two different conductors (**electrodes**: the positive and negative terminals/poles) in an **electrolyte** (a liquid or paste that conducts by ions). A **battery** is two or more cells connected together.
- **Primary cells** **cannot be recharged**: the chemical reaction is **not reversible**; once the chemicals are used up, the cell is discarded (simple voltaic cell, Daniell cell, Leclanché cell, dry cell, mercury cell).
- **Secondary cells (accumulators/storage cells)** **can be recharged** by passing a current through them in the reverse direction, which **reverses the chemical reaction** (lead–acid accumulator, nickel–iron (NiFe), nickel–cadmium, **lithium-ion**).

## The simple voltaic cell and its defects
- **Structure:** a **copper plate (positive pole)** and a **zinc plate (negative pole)** dipped in **dilute sulphuric acid (electrolyte)**. E.m.f. ≈ **1.0 V** (1.1 V initially). Zinc dissolves, giving electrons that flow through the external circuit to the copper.
- **Defects:**
  1. **Polarisation:** **bubbles of hydrogen gas collect on the copper (positive) plate**, which (a) **increase the internal resistance** of the cell (they insulate the plate) and (b) set up a **back e.m.f.**, so the current **falls rapidly**. **Remedy:** brushing the plate (temporary), or adding a **depolarising agent** (an oxidising agent such as **potassium dichromate** or **manganese(IV) oxide**) that oxidises the hydrogen to water.
  2. **Local action:** **impurities (iron, carbon) in the zinc** form tiny cells with the zinc, so the **zinc is used up (dissolves) even when the cell is not in use**, with bubbles appearing on the zinc. **Remedy:** **amalgamating** the zinc (rubbing it with **mercury**), which covers the impurities and keeps them from the acid; or using pure zinc.

## The Daniell cell
- **Structure:** a **copper container (positive pole)** filled with **copper(II) sulphate solution** (which also acts as the **depolariser**); inside it, a **porous pot** containing **dilute sulphuric acid (or zinc sulphate solution)** and an **amalgamated zinc rod (negative pole)**. E.m.f. ≈ **1.1 V**.
- **Depolarisation:** hydrogen ions moving towards the copper pass through the porous pot and react with copper sulphate; **copper (not hydrogen) is deposited** on the copper container, so there is **no polarisation**. The **porous pot** keeps the two liquids apart but lets ions pass.
- It gives a **steady e.m.f.** (used as a **standard** in the past), but it is not portable (liquids).

## The Leclanché cells (wet and dry)
- **Wet Leclanché cell:** a **glass jar** containing **ammonium chloride solution** (the electrolyte), an **amalgamated zinc rod (negative)**, and a **carbon rod (positive)** inside a **porous pot** packed with **manganese(IV) oxide (the depolariser) mixed with powdered carbon** (to reduce resistance). E.m.f. ≈ **1.5 V**.
  - The depolariser acts **slowly**, so the cell polarises if a large current is drawn continuously; it **recovers when rested**. It is suitable for **intermittent use** (electric bells, telephones in the past). Unsuitable for continuous large currents.
- **Dry Leclanché cell (dry cell):** the common torch/radio battery. A **zinc case (container)** is the **negative pole**; a **carbon rod with a brass cap** in the centre is the **positive pole**; around the carbon rod is a **paste of manganese(IV) oxide and powdered carbon** (depolariser), in a cloth bag; between this and the zinc is a **paste of ammonium chloride** (electrolyte) mixed with flour/starch and zinc chloride (to keep it moist); the top is sealed with pitch or wax (with a small vent for gases). E.m.f. ≈ **1.5 V**.
  - **Advantages:** **portable**, light, **no liquid to spill**, cheap, can be used in any position. **Disadvantages:** cannot be recharged; polarises with large currents; the zinc case is eaten away and can leak when old.
  - **Alkaline cells** (zinc–manganese dioxide with potassium hydroxide electrolyte) last longer.

## Secondary cells: the lead–acid accumulator
- **Structure:** **lead(IV) oxide (PbO₂, chocolate brown) positive plates** and **spongy lead (Pb, grey) negative plates** in **dilute sulphuric acid** (relative density about **1.25–1.28** when fully charged), in a hard plastic or glass case. E.m.f. ≈ **2.0 V** per cell; a **12 V car battery** has **6 cells in series**.
- **During discharge:** both plates are converted into **lead(II) sulphate (PbSO₄, white)**, and water is formed, so the **acid becomes more dilute** (its relative density falls to about 1.15). Recharge before the e.m.f. falls below about **1.8 V** or the R.D. below about **1.15**.
- **Charging:** connect the accumulator to a **d.c. supply** of **higher e.m.f.**, with **positive to positive and negative to negative**, so that a current flows **in the opposite direction**; the chemical changes are reversed (PbSO₄ → PbO₂ and Pb; the acid becomes stronger). Gases (hydrogen and oxygen) bubble off near the end of charging ("gassing").
- **Advantages:** **very low internal resistance** → can supply **large currents** (e.g. 100–300 A for starting a car's engine); rechargeable; steady e.m.f. **Disadvantages:** heavy; acid is corrosive; it can be damaged by careless use.
- **Capacity** is measured in **ampere-hours (Ah)**: a 40 Ah battery can supply **4 A for 10 h** or 2 A for 20 h.

## Nickel–iron (NiFe), lithium-ion and mercury cells
- **Nickel–iron (NiFe, Edison) alkaline accumulator:** positive plates of **nickel hydroxide**, negative plates of **iron**, in **potassium hydroxide** solution (electrolyte, whose concentration does not change during use); e.m.f. ≈ **1.2 V**. **Advantages over lead–acid:** **lighter**, **more robust (rugged)**, longer life, not damaged by overcharging, short-circuiting or being left discharged, needs little maintenance. **Disadvantages:** lower e.m.f., **higher internal resistance**, more expensive, less efficient. Used in mines, trains, emergency lighting. (Nickel–cadmium cells are similar, 1.2 V, for rechargeable torches and tools.)
- **Lithium-ion cells:** **rechargeable**; lithium ions move between a **graphite (carbon) negative electrode** and a **lithium metal oxide (e.g. lithium cobalt oxide) positive electrode** through an organic electrolyte; e.m.f. ≈ **3.6–3.7 V**. **Advantages:** **high energy per unit mass** (very light), high voltage, no memory effect, low self-discharge, long life. Used in **mobile phones, laptops, cameras, electric cars, power banks**. Disadvantages: expensive; can **overheat or catch fire** if damaged, overcharged or short-circuited; need protective circuits.
- **Mercury cells (mercury oxide–zinc, "mercury–cadmium" in some texts):** **small "button" cells** with a **very steady e.m.f. (about 1.35 V)** throughout their life, used in watches, hearing aids, calculators, cameras and medical instruments. They are **primary** cells (mostly) and contain **toxic mercury**, so they must be disposed of carefully (now largely replaced by silver-oxide and lithium button cells).

## Maintenance of cells and batteries
- **Accumulators:**
  - **keep the electrolyte level above the plates** by **topping up with distilled water** (not tap water, whose impurities damage the plates; not acid);
  - **do not leave it discharged** for long (the lead sulphate hardens: **sulphation**, which ruins the plates); recharge regularly, and **never let the e.m.f. fall below 1.8 V per cell**;
  - **do not draw very large currents** for long or **short-circuit** it (the plates may buckle);
  - **charge at the recommended rate**; avoid overcharging;
  - **keep the terminals clean** and greased (petroleum jelly) to prevent corrosion;
  - **check the relative density** of the acid with a **hydrometer** (about 1.25 when charged);
  - keep it in a cool, well-ventilated place (hydrogen produced during charging is explosive: no naked flames).
- **Dry cells:** store in a **cool, dry** place; remove them from devices not in use (to prevent leakage); don't mix old and new cells; don't recharge primary cells; dispose of them properly.

## Arrangement of cells and efficiency
- **E.m.f. and internal resistance:** each cell has an e.m.f. E and an internal resistance r. With an external resistance R: **\(I = E \div (R + r)\)**.
- **Cells in series** (positive of one to negative of the next): the **e.m.f.s add** and the **internal resistances add**: n identical cells → **E_total = nE**, **r_total = nr**; **\(I = nE \div (R + nr)\)**. Used when a **large voltage** is needed (e.g. a torch with two cells: 3 V). If one cell is reversed, its e.m.f. subtracts.
- **Cells in parallel** (all positives together, all negatives together): the **e.m.f. is the same as that of one cell** (identical cells), and the **internal resistance is reduced**: **r_total = r/n**; **\(I = E \div (R + r/n)\)**. The cells **last longer** (each supplies a smaller share of the current); used when a **large current** with low internal resistance is needed for a long time.
- **Worked examples:**
  - **three cells in series**, each 1.5 V with r = 0.5 Ω, connected to a 4.5 Ω resistor: E = 4.5 V; r = 1.5 Ω; I = 4.5 ÷ 6 = **0.75 A**;
  - the **same three cells in parallel** with the 4.5 Ω resistor: E = 1.5 V; r = 0.5/3 = 0.167 Ω; I = 1.5 ÷ 4.667 = **0.32 A**;
  - **mixed grouping:** 6 cells in 2 parallel rows of 3 in series: E = 3 × 1.5 = 4.5 V; r = (3 × 0.5)/2 = 0.75 Ω.
- **Efficiency of a cell** = useful power in the external circuit ÷ total power produced = **\(I^{2}R \div I^{2}(R + r) = R \div (R + r) = V/E\)**. The efficiency is high when **R is much larger than r**. The **maximum power** is delivered to the external resistor when **\(R = r\)** (but the efficiency is then only **50%**).
  - Example: E = 2 V, r = 0.5 Ω, R = 4.5 Ω: I = 0.4 A; efficiency = 4.5/5 = **90%**.

## Common traps
- **Primary = not rechargeable (voltaic, Daniell, Leclanché, dry, mercury); secondary = rechargeable (lead–acid, NiFe, NiCd, Li-ion).**
- **Polarisation: hydrogen on the copper plate (raises r, back e.m.f.); remedy: depolariser (MnO₂, K₂Cr₂O₇).**
- **Local action: impurities in the zinc; remedy: amalgamate with mercury.**
- **Daniell: copper sulphate depolariser, 1.1 V; Leclanché/dry cell: MnO₂ depolariser, NH₄Cl electrolyte, 1.5 V.**
- **Lead–acid: 2 V per cell, PbO₂ (+) and Pb (−); discharge → PbSO₄, acid weaker; top up with distilled water.**
- **NiFe: 1.2 V, KOH electrolyte, robust and light. Li-ion: ~3.7 V, light, phones and laptops.**
- **Series cells: E and r add. Parallel: E of one cell, r/n.**
- **Efficiency = R/(R + r); maximum power when R = r (50% efficiency).**

## Quick revision
- Cells; primary and secondary.
- Simple voltaic cell; polarisation and local action and their remedies.
- Daniell cell; Leclanché wet and dry cells; alkaline cells.
- Lead–acid accumulator: plates, electrolyte, discharge, charging, capacity in Ah.
- NiFe, lithium-ion and mercury cells.
- Maintenance of accumulators and dry cells.
- Series and parallel arrangements; \(I = E/(R + r)\); efficiency; maximum power.

=== Easy ways to remember ===
## In one minute
- **Primary = Permanent once used up; Secondary = Second life (rechargeable).**
- **Voltaic cell faults: Polarisation (hydrogen bubbles) and Local action (impure zinc).**
- **Series adds voltage; parallel keeps voltage and lowers r.**

=== Step: The simple cell and its defects ===
## Voltaic cell 🧠 "Polarisation = Pesky hydrogen; Local action = Lousy zinc"
- **Copper (+), zinc (−), dilute H₂SO₄**, about 1 V.
- **Polarisation:** H₂ bubbles on the copper → high r and back e.m.f. → add a **depolariser** (MnO₂, K₂Cr₂O₇).
- **Local action:** impurities in the zinc eat it away → **amalgamate** with mercury.
- Primary cells can't be recharged.

=== Step: Daniell and Leclanché cells ===
## Primary cells 🧠 "Daniell: Copper sulphate; Leclanché: Manganese dioxide"
- **Daniell:** Cu pot + CuSO₄ (depolariser), porous pot, Zn rod; **1.1 V**, steady.
- **Wet Leclanché:** NH₄Cl, Zn rod, carbon rod in **MnO₂ + carbon**; **1.5 V**; for intermittent use (bells).
- **Dry cell:** zinc case (−), carbon rod (+), MnO₂ paste, **NH₄Cl paste**; 1.5 V, portable.
- Mercury button cells: steady ~1.35 V for watches and hearing aids.

=== Step: Accumulators ===
## Secondary cells 🧠 "Lead–acid: 2 V each, 6 make 12"
- **Lead–acid:** PbO₂ (+), Pb (−), H₂SO₄ (R.D. ~1.25); **2 V**; discharge → PbSO₄, acid weaker.
- Charge with a **higher d.c. e.m.f., + to +**; very **low r** → big starting currents; capacity in **Ah** (40 Ah = 4 A for 10 h).
- **NiFe:** 1.2 V, KOH, **light and robust**. **Li-ion:** ~3.7 V, very light: phones, laptops, cars.
- **Maintain:** distilled water, don't leave discharged (**sulphation**), clean terminals, check with a **hydrometer**.

=== Step: Arranging cells ===
## Series and parallel cells 🧠 "Series: more Push; Parallel: more Stamina"
- **\(I = E/(R + r)\).**
- **Series:** \(E = nE\), \(r = nr\): three 1.5 V (0.5 Ω) cells on 4.5 Ω → **0.75 A**.
- **Parallel:** \(E = E\), \(r = r/n\) → same three → **0.32 A**, but they last longer.
- **Efficiency = R/(R + r)**; **maximum power when R = r** (only 50% efficient).

## Quick summary
- Primary and secondary cells.
- Simple cell defects and remedies.
- Daniell, Leclanché and dry cells.
- Lead–acid, NiFe, Li-ion and mercury cells; maintenance.
- Arrangement of cells and efficiency.

## Quick revision: memory hooks
- 🧠 **"Series stacks the volts; parallel keeps the volts, shares the r."**
- 🧠 **"Bubbles on the copper = Polarisation; pits in the zinc = Local action."**
- 🧠 **"Leclanché loves Ammonium chloride."**
- 🧠 **"Lead–acid has acid, NiFe has potash (KOH)."**
- 🧠 **"Size doesn't set the e.m.f.; materials do."**

## Quick revision: relationships
- **\(E = I(R + r)\); \(V = E - Ir\); parallel identical cells: r/n; capacity = I × t (Ah).**
"""

N['Current electricity'] = r"""
## Current, e.m.f. and potential difference
- **Electric current (I)** is the **rate of flow of electric charge**: **\(I = Q \div t\)**; unit the **ampere (A)** (an SI base unit). **1 A = 1 C/s**. In metals, the current is a flow of **free electrons**; the **conventional current** flows from **positive to negative** (the electrons actually flow from negative to positive).
  - Example: a current of 2 A for 5 minutes carries Q = 2 × 300 = **600 C** (= 600 ÷ 1.6 × 10⁻¹⁹ ≈ 3.75 × 10²¹ electrons).
  - **Ammeters** measure current and are connected **in series** (they have a very **low** resistance).
- **Electromotive force (e.m.f., E)** of a source (cell, generator) = the **energy converted (from chemical, mechanical, etc.) into electrical energy per unit charge** passing through it; it is the **p.d. across the terminals when no current is drawn** (open circuit). Unit: **volt (V)**.
- **Potential difference (p.d., V)** between two points = the **electrical energy converted into other forms (work done) per unit charge** moving between them: **\(V = W \div Q\)**; unit **volt** (J/C). **Voltmeters** are connected **in parallel** (across the component) and have a very **high** resistance.

## Internal resistance and lost volts
- Every source has an **internal resistance (r)**: the resistance of the materials inside it (the electrolyte, the windings). When a current flows, some energy is used up inside the source.
- **\(E = I(R + r) = V + Ir\)**, where V = IR is the **terminal p.d.** (the p.d. across the external resistance R), and **Ir is the "lost volts"** (the p.d. used to drive the current through the internal resistance).
  - **Terminal p.d. V = E − Ir**: it is **less than the e.m.f.** when a current flows, and equals E on open circuit (I = 0).
- **Worked examples:**
  - a cell of e.m.f. 1.5 V and internal resistance 0.5 Ω is connected to a 2.5 Ω resistor: I = 1.5 ÷ 3 = **0.5 A**; terminal p.d. = 0.5 × 2.5 = **1.25 V**; lost volts = 0.5 × 0.5 = **0.25 V**;
  - a battery reads 6.0 V on open circuit and 5.0 V when a current of 2 A flows: lost volts = 1.0 V → **r = 0.5 Ω**; R = 5/2 = **2.5 Ω**;
  - **short circuit** (R = 0): I = E/r (maximum current).

## Ohm's law
- **Ohm's law:** **the current flowing through a metallic conductor is directly proportional to the potential difference across its ends, provided the temperature and other physical conditions remain constant**: **\(V \propto I\) → \(V = IR\)**.
- **Resistance (R)** = **V ÷ I**; unit the **ohm (Ω)**: 1 Ω = 1 V/A. It is the opposition of a conductor to the flow of current.
- **Ohmic conductors** (metals at constant temperature, carbon resistors) give a **straight-line I–V graph through the origin** (slope of V against I = R).
- **Non-ohmic conductors** do not obey Ohm's law: a **filament lamp** (its resistance **increases as it gets hotter**: the I–V graph curves, bending towards the V-axis), a **semiconductor diode** (conducts in one direction only), a **thermistor** (resistance **decreases** as the temperature rises), electrolytes, gas discharge tubes.
- **Worked examples:** a 12 V battery drives 3 A through a heater: R = **4 Ω**; a 5 Ω resistor carries 0.4 A: V = **2 V**.

## Resistivity and conductivity
- **The resistance of a wire is:** **directly proportional to its length (l)**, **inversely proportional to its cross-sectional area (A)**, and depends on the **material** and the **temperature**: **\(R = \rho l \div A\)**.
- **Resistivity (ρ)** = the resistance of a sample of the material of **unit length and unit cross-sectional area**: **\(\rho = RA \div l\)**; unit **ohm metre (Ω m)**. Copper ≈ 1.7 × 10⁻⁸ Ω m (very low: used for connecting wires); nichrome ≈ 1.1 × 10⁻⁶ Ω m (high: used for heating elements); constantan and manganin (resistance wires, whose resistance barely changes with temperature).
- **Conductivity (σ) = 1 ÷ ρ**; unit **Ω⁻¹ m⁻¹ (S/m, siemens per metre)**.
- **Worked examples:**
  - a nichrome wire 2 m long with a cross-sectional area of 1 × 10⁻⁷ m² (ρ = 1.1 × 10⁻⁶ Ω m): R = 1.1 × 10⁻⁶ × 2 ÷ 10⁻⁷ = **22 Ω**;
  - a wire is **stretched to twice its length** (same volume, so the area is halved): R becomes **4 times** as large;
  - a wire of diameter 0.5 mm (radius 2.5 × 10⁻⁴ m) and length 1.5 m has R = 3 Ω: \(A = \pi (2.5 \times 10^{-4})^{2} = 1.96 \times 10^{-7} m^{2}\); ρ = 3 × 1.96 × 10⁻⁷ ÷ 1.5 = **3.9 × 10⁻⁷ Ω m**.
  - Doubling the diameter → A × 4 → R ÷ 4.
- **Temperature:** the resistance of **metals increases** with temperature; that of **semiconductors (thermistors) and electrolytes decreases**. **Superconductors** have zero resistance below a very low critical temperature.

## Measurement of resistance
- **Ammeter–voltmeter method:** connect the resistor in series with an ammeter and a rheostat; put a voltmeter across it; vary the current and plot V against I: **slope = R**.
- **The Wheatstone bridge:** four resistors P, Q, R, S in a diamond with a galvanometer between the two middle junctions and a cell across the other two; the bridge is **balanced** (zero galvanometer deflection) when **\(P/Q = R/S\)**.
- **The metre bridge** (slide-wire Wheatstone bridge): a uniform **resistance wire 1 m long** stretched along a metre rule; a **known resistance R** and the **unknown X** are placed in the two gaps; a **jockey** connected through a galvanometer is slid along the wire to the **balance point** (no deflection) at a distance l from one end: **\(X/R = l/(100 - l)\)** (since the resistance of each part of the wire is proportional to its length).
  - Example: R = 4 Ω in the left gap, X in the right; balance at 40 cm from the left end: 4/X = 40/60 → **X = 6 Ω**.
  - To reduce errors: the balance point should be near the **middle** of the wire; interchange R and X and average; avoid sliding the jockey (it scrapes the wire); clean the contacts.

## Resistors in series and parallel
- **In series:** the **same current** flows through each; the p.d.s add; **\(R = R_{1} + R_{2} + R_{3}\)** (the total is larger than any one).
  - E.g. 2 Ω, 3 Ω and 5 Ω in series → **10 Ω**; across 20 V: I = 2 A; p.d.s = 4 V, 6 V, 10 V (the **potential divider**: V₁ = V × R₁/(R₁ + R₂)).
- **In parallel:** the **same p.d.** is across each; the currents add; **\(1/R = 1/R_{1} + 1/R_{2} + 1/R_{3}\)** (the total is **less than the smallest** one). For two: **\(R = R_{1}R_{2} \div (R_{1} + R_{2})\)** ("product over sum"); n equal resistors r in parallel → r/n.
  - E.g. 3 Ω and 6 Ω in parallel → 18/9 = **2 Ω**; across 12 V: currents 4 A and 2 A (total **6 A**); the **smaller resistor takes the larger current** (current divider: I₁ = I × R₂/(R₁ + R₂)).
- **Combination example:** a 4 Ω resistor in series with a parallel pair of 6 Ω and 3 Ω (= 2 Ω), connected to a 12 V battery of internal resistance 0 Ω: R_total = **6 Ω**; I = **2 A**; p.d. across the parallel pair = 2 × 2 = 4 V; current in the 6 Ω = **0.67 A**, in the 3 Ω = **1.33 A**.
- With internal resistance: I = E ÷ (R_external + r).
- **House circuits are wired in parallel** (each appliance gets the full mains voltage and can be switched independently; if one fails, the others work).

## The potentiometer
- A **potentiometer** is a long **uniform resistance wire** (e.g. 1 m or several metres) with a steady current from a **driver cell (accumulator)**, so there is a **uniform fall of potential along the wire** (the p.d. across a length is proportional to the length: V ∝ l). It measures p.d.s and e.m.f.s by a **null (balance) method**: at balance, **no current** is drawn from the cell being tested, so it measures the **true e.m.f.** (a voltmeter draws some current and reads the terminal p.d.).
- **Comparing e.m.f.s of two cells:** find the balance lengths l₁ and l₂: **\(E_{1}/E_{2} = l_{1}/l_{2}\)**. E.g. a standard cell of 1.02 V balances at 51 cm; an unknown cell balances at 75 cm: E = 1.02 × 75/51 = **1.5 V**.
- **Measuring internal resistance:** find the balance length l₀ for the cell on open circuit (∝ E), then with a known resistance R across the cell, the balance length l (∝ terminal p.d. V): **\(r = R(l_{0} - l)/l\)**. E.g. l₀ = 80 cm, l = 60 cm with R = 3 Ω: r = 3 × 20/60 = **1 Ω**.
- **Measuring current:** the p.d. across a known standard resistor carrying the current is measured: \(I = V/R\).
- **Advantages:** very **accurate**; measures the **e.m.f.** (no current drawn at balance); its accuracy is increased with a longer wire.
- A **rheostat** (variable resistor) controls current; a **potential divider** gives a variable p.d.

## Electrical networks: Kirchhoff's rules
- **Kirchhoff's first (current/junction) rule:** the **sum of the currents entering a junction equals the sum of the currents leaving it** (conservation of charge).
- **Kirchhoff's second (voltage/loop) rule:** around any **closed loop**, the **sum of the e.m.f.s equals the sum of the p.d.s (IR drops)** (conservation of energy).
- **Example:** two cells of e.m.f. 6 V and 4 V (negligible r) are connected in series **opposing** each other with a 2 Ω resistor: net e.m.f. = 2 V; I = **1 A**. **Aiding** each other: net 10 V, I = 5 A.

## Common traps
- **\(I = Q/t\); 1 A = 1 C/s**; conventional current + → −; electrons − → +.
- **Ammeter in series (low R); voltmeter in parallel (high R).**
- **\(E = V + Ir\); terminal p.d. < e.m.f. when current flows**; lost volts = Ir.
- **Ohm's law needs constant temperature**; filament lamps and diodes are non-ohmic.
- **\(R = \rho l/A\)**; stretch to twice the length → **4R**; double the diameter → R/4.
- **Series: R adds, same current. Parallel: 1/R adds, same p.d.; total < smallest.**
- **Metre bridge: \(X/R = l/(100 - l)\)**; balance near the middle.
- **Potentiometer: \(E_{1}/E_{2} = l_{1}/l_{2}\); measures the true e.m.f. (no current at balance).**
- **Kirchhoff: currents at a junction balance; e.m.f.s = IR drops round a loop.**

## Quick revision
- Current, charge, e.m.f., p.d.; ammeters and voltmeters.
- Internal resistance; \(E = V + Ir\); lost volts; examples.
- Ohm's law; ohmic and non-ohmic conductors.
- Resistivity R = ρl/A; conductivity; temperature effects; examples.
- Measuring resistance: ammeter–voltmeter, Wheatstone bridge, metre bridge.
- Series and parallel resistors; potential and current dividers; combinations.
- Potentiometer: comparing e.m.f.s, internal resistance, current.
- Kirchhoff's rules.

=== Easy ways to remember ===
## In one minute
- **V = IR ("Very Interesting Rule").**
- **\(E = V + Ir\): some volts are lost inside the cell.**
- **Series adds; parallel: product over sum, smaller than the smallest.**

=== Step: Current, e.m.f. and p.d. ===
## Basics 🧠 "Current = Charge per second; Volt = Joule per coulomb"
- **\(I = Q/t\)**: 2 A for 5 min → **600 C**.
- **E.m.f.** = energy given per coulomb by the source; **p.d.** = energy used per coulomb in a component.
- **Ammeter in series** (low R); **voltmeter in parallel** (high R).
- Conventional current flows **+ → −**.
- **Key points:** current I = Q/t (ampere = coulomb per second); e.m.f. = energy given to each coulomb by the source; p.d. = energy used per coulomb between two points (volt = joule per coulomb).
- ⚡ 100 mA for 2 minutes → Q = 0.1 × 120 = **12 C**; 16 mA for 1 s carries 0.016 ÷ 1.6 × 10⁻¹⁹ = **1 × 10¹⁷ electrons**.
- The e.m.f. is the terminal p.d. on **open circuit** (no current).
- **Watch out:** convert mA → A and minutes → s before using Q = It.

=== Step: Ohm's law and internal resistance ===
## Ohm 🧠 "V = IR; E = I(R + r)"
- **\(V = IR\)** at constant temperature (straight-line graph); filament lamp, diode, thermistor are **non-ohmic**.
- **\(E = V + Ir\)**: 1.5 V, r = 0.5 Ω, R = 2.5 Ω → **0.5 A**, terminal p.d. **1.25 V**, lost volts **0.25 V**.
- Open circuit 6 V, 5 V at 2 A → **r = 0.5 Ω**.
- **Key points:** \(E = I(R + r)\); terminal p.d. V = IR = E − Ir; lost volts = Ir; efficiency = V/E = R/(R + r).
- ⚡ 3.0 V on open circuit and 2.6 V with load → lost volts = **0.4 V**.
- ⚡ Ammeter reads 5 A with 8 Ω and 7 A with 5 Ω: \(5(8 + x) = 7(5 + x)\) → **x = 2.5 Ω**.
- ⚡ r = 2 Ω, efficiency 75% → \(R/(R + 2) = 0.75\) → **R = 6 Ω**.
- **Cells:** n in series → nE and nr; n identical in parallel → E and r/n. ⚡ Two 1.5 V, 1 Ω cells in parallel with 2 Ω → I = 1.5 ÷ 2.5 = **0.6 A**.
- **Watch out:** R halved and V tripled → I becomes **6 times** as large.

=== Step: Resistivity ===
## R = ρl/A 🧠 "Long and thin = high resistance"
- **\(R = \rho l/A\)**; ρ in **Ω m**; conductivity σ = 1/ρ.
- Nichrome 2 m, 10⁻⁷ m² → **22 Ω**.
- **Stretch to double length → 4R**; double the diameter → R/4.
- Metals' R **rises** with temperature; thermistors' **falls**.
- **Key points:** R = ρL/A, so ρ = RA/L (Ω m) and conductivity σ = 1/ρ = L/(RA) (S/m). ρ depends only on the material and temperature.
- ⚡ 10 Ω, 100 cm long, 0.005 cm² → ρ = 10 × 5 × 10⁻⁷ ÷ 1 = **5 × 10⁻⁶ Ω m**.
- ⚡ 10 Ω, 5 m, 4.0 × 10⁻³ m² → σ = 5 ÷ (10 × 4 × 10⁻³) = **125 S/m**.
- Stretched to twice the length (same volume) → **4R**. Melted and recast as a cube → R changes, ρ stays.
- **Watch out:** \(cm^{2} \times 10^{-4} = m^{2}\); \(mm^{2} \times 10^{-6} = m^{2}\).

=== Step: Series, parallel and bridges ===
## Networks 🧠 "Series Sums; Parallel = Product over Sum"
- **Series:** \(R = R_{1} + R_{2}\); same current; p.d.s divide.
- **Parallel:** \(1/R = 1/R_{1} + 1/R_{2}\): 3 and 6 → **2 Ω**; same p.d.; small R takes big current.
- **Metre bridge:** \(X/R = l/(100 - l)\): 4 Ω, balance at 40 cm → **X = 6 Ω**.
- Kirchhoff: junction currents balance; loop e.m.f.s = IR drops.

=== Step: The potentiometer ===
## Potentiometer 🧠 "Balance length ∝ e.m.f."
- Uniform wire, steady current: **\(V \propto l\)**; null method → **no current drawn** → true e.m.f.
- **\(E_{1}/E_{2} = l_{1}/l_{2}\)**: 1.02 V at 51 cm, unknown at 75 cm → **1.5 V**.
- **\(r = R(l_{0} - l)/l\)**: 80 and 60 cm with 3 Ω → **1 Ω**.
- More accurate than a voltmeter.

## Quick summary
- Current, e.m.f., p.d., internal resistance.
- Ohm's law; resistivity and conductivity.
- Measuring resistance; metre bridge.
- Series and parallel resistors; potentiometer; Kirchhoff's rules.

## Quick revision: memory hooks
- 🧠 **VIR triangle:** V on top, I × R below. Cover what you want: \(V = IR\), \(I = V/R\), \(R = V/I\).
- 🧠 **"Series: Same current, Shared voltage. Parallel: same Potential, Portioned current."**
- 🧠 **"Parallel is always smaller than the smallest."** Two in parallel: product over sum.
- 🧠 **"Ammeter Along, Voltmeter Across":** the ammeter goes in series (very low resistance), the voltmeter in parallel (very high resistance).
- 🧠 **"Shunt is Small and Side-by-side; Multiplier is Massive and in line."**
- 🧠 **"e.m.f. is what the cell Makes; terminal p.d. is what it Gives; Ir is what it Keeps."**
- 🧠 **"Rho is the Recipe, R is the wire":** resistivity depends on the material (and temperature); resistance also depends on length and area.
- 🧠 **"Stretch it n times, resistance n² times."**
- 🧠 **"Cells in series: add the volts. Cells in parallel: keep the volts, share the r."**
- 🧠 **Ohmic or not:** metals at a steady temperature obey Ohm's law (a straight V–I line through the origin); filament lamps, diodes and gas tubes don't.

## Quick revision: relationships
- **\(Q = It\); \(V = IR\); \(E = I(R + r)\); \(V = E - Ir\).**
- **Series R = R₁ + R₂ + …; parallel 1/R = 1/R₁ + 1/R₂ + ….**
- **\(R = \rho L/A\); \(\sigma = 1/\rho\).**
- **Efficiency = V/E = R/(R + r).**
- **Metre bridge: R₁/R₂ = l/(100 − l). Potentiometer: \(E_{1}/E_{2} = l_{1}/l_{2}\).**
"""

N['Electrical energy and power'] = r"""
## Electrical energy
- When a charge Q moves through a p.d. V, the **electrical energy converted (work done)** is **\(W = QV = IVt\)** (since Q = It).
- Using V = IR: **\(W = IVt = I^{2}Rt = V^{2}t \div R\)** (joules).
- **Worked examples:**
  - a lamp draws 0.5 A from a 240 V supply for 1 hour: W = 0.5 × 240 × 3600 = **432 000 J (432 kJ)**;
  - a 10 Ω resistor carries 2 A for 1 minute: W = 2² × 10 × 60 = **2400 J**;
  - a 24 Ω heater on a 12 V supply for 10 s: W = 144 × 10 ÷ 24 = **60 J**.

## Electrical power
- **Electrical power** is the **rate of converting electrical energy** (or the rate of doing work): **\(P = W \div t = IV = I^{2}R = V^{2} \div R\)**; unit the **watt (W)**; 1 kW = 1000 W.
- **Power rating:** an appliance marked "**240 V, 60 W**" uses **60 J per second** when connected to a 240 V supply.
  - **Current drawn: \(I = P \div V\)** = 60 ÷ 240 = **0.25 A**; **resistance: \(R = V^{2} \div P\)** = 57 600 ÷ 60 = **960 Ω** (when hot).
  - On a **lower voltage** (e.g. 120 V), the same lamp (same R) uses P = V²/R = 14 400/960 = **15 W** (one quarter: P ∝ V²).
- **Comparing lamps:** a **100 W** lamp has a **lower resistance** than a 60 W lamp (R = V²/P). In **parallel** (house wiring), the 100 W lamp is brighter; in **series**, the **60 W** lamp (higher R) is brighter (the same current, P = I²R).
- **Worked examples:**
  - a 2 kW kettle on 240 V draws I = 2000 ÷ 240 = **8.3 A**;
  - a 1.5 kW heater has a resistance of 240² ÷ 1500 = **38.4 Ω**;
  - an electric motor takes 5 A at 220 V: P = **1100 W**.

## The commercial unit of electrical energy
- The joule is too small for billing, so **electricity supply companies** use the **kilowatt-hour (kWh)**, commonly called a **"unit"** (the **Board of Trade unit**).
- **1 kWh** is the **energy used by an appliance of power 1 kW working for 1 hour**: **1 kWh = 1000 W × 3600 s = 3.6 × 10⁶ J (3.6 MJ)**.
- **Number of units (kWh) = power (kW) × time (hours)**; **cost = number of units × price per unit**.
- **Worked examples:**
  - a 2 kW heater used for 3 hours: 2 × 3 = **6 kWh**; at ₦50 per unit, cost = **₦300**;
  - **a household uses:** five 60 W lamps for 6 h a day, a 1 kW iron for 1 h a day, and a 100 W TV for 5 h a day: daily energy = (0.3 × 6) + (1 × 1) + (0.1 × 5) = 1.8 + 1 + 0.5 = **3.3 kWh**; for 30 days: **99 kWh**; at ₦60 per unit: **₦5940**;
  - a 100 W bulb left on for 24 hours uses **2.4 kWh**.
- **The electricity (energy) meter** in a house records the energy used in kWh (prepaid meters deduct units).

## Heating effect of an electric current
- When a current flows through a resistor, **electrical energy is converted into heat**: **\(H = I^{2}Rt\)** (**Joule's law**: the heat produced is proportional to the **square of the current**, to the **resistance**, and to the **time**).
  - Doubling the current produces **four times** the heat.
- **Applications of the heating effect:** **electric fires/heaters, cookers, kettles, irons, toasters, water heaters (immersion heaters), hair dryers, soldering irons**; **filament lamps** (the filament gets white-hot); **fuses** and circuit breakers (thermal type); electric welding.
- **Heating elements** are made of **nichrome** (an alloy of nickel and chromium) because it has a **high resistivity** (a manageable length gives enough resistance), a **high melting point**, and it **does not oxidise** (rust/burn) easily when red-hot.
- **Filament lamps** use **tungsten** (very high melting point, about 3400 °C), coiled to reduce heat loss, in an **inert gas** (argon/nitrogen) to reduce evaporation of the filament.
- **Energy conversion example:** an immersion heater of 500 W heats 2 kg of water: in 5 minutes it supplies 150 000 J; the temperature rise (no losses) = 150 000 ÷ (2 × 4200) = **17.9 °C**.

## Electric power transmission
- Electricity from power stations is transmitted over long distances through **overhead cables (the National Grid)**. Power is lost as heat in the cables: **power loss = I²R** (R = the resistance of the cables).
- To **reduce the power loss**, electricity is transmitted at a **very high voltage** and therefore a **low current** (for the same power P = IV: increasing V reduces I, and the loss ∝ I²). Transmission voltages are typically **132 kV, 330 kV** (in Nigeria) or higher.
  - **Step-up transformers** at the power station raise the voltage (e.g. from 11 kV to 330 kV); **step-down transformers** at substations reduce it for distribution and for homes (to **220–240 V**).
  - **Example:** transmitting 100 kW through cables of total resistance 5 Ω: at 1000 V, I = 100 A and the loss = 100² × 5 = **50 kW** (half the power!); at 10 000 V, I = 10 A and the loss = **500 W** (only 0.5%). So increasing the voltage 10 times reduces the loss 100 times.
- **A.c. is used** for transmission because its voltage can easily be stepped up and down with **transformers** (which don't work with d.c.).
- Thick **aluminium** cables (with a steel core for strength) are used: light, good conductors, cheap.

## Electrical wiring of houses
- **Mains supply** (Nigeria): **a.c. at 220–240 V, 50 Hz**. It enters the house through the **service cable** to the **company's fuse** and the **meter**, then to the **consumer unit (distribution board/fuse box)** with the **main switch** and fuses or **circuit breakers (MCBs)** for the separate circuits (lighting, sockets, cooker).
- **Three wires** in a cable (colour codes):

| Wire | Old colour | New (IEC) colour | Function |
|---|---|---|---|
| **Live (L)** | Red | **Brown** | Carries the current at high potential (240 V); fuses and switches go here |
| **Neutral (N)** | Black | **Blue** | Return path at (nearly) zero potential |
| **Earth (E)** | Green | **Green and yellow** | Safety wire connected to the metal case and to the earth |

- **Key rules:**
  - **switches and fuses must be connected in the live wire** (so that when the switch is off or the fuse blows, the appliance is **disconnected from the high voltage** and is safe to touch);
  - appliances and sockets are connected **in parallel** (each gets the full voltage and works independently);
  - the **ring main circuit** for sockets: the live, neutral and earth wires form loops from the consumer unit, so each socket is fed from two directions (thinner cables can be used);
  - **lighting circuits** use thinner cables (smaller currents) with their own fuse (5 A);
  - **two-way switches** let a light be controlled from two places (top and bottom of the stairs);
  - **earthing:** the **metal case** of an appliance (iron, fridge, cooker, kettle) is connected to the **earth wire**; if the live wire touches the case (a fault), a **large current flows to earth**, **blowing the fuse** (or tripping the breaker) and disconnecting the appliance, preventing **electric shock**. **Double-insulated** appliances (plastic cases, symbol ⧈) don't need an earth wire.
- **The three-pin plug:** live (brown) to the right-hand pin with the **fuse**, neutral (blue) to the left, earth (green/yellow) to the top (longest) pin; the cable grip holds the cable firmly.

## Use of fuses
- A **fuse** is a **short piece of thin wire** (of tinned copper or an alloy of **low melting point**) that **melts (blows)** when the current through it **exceeds its rated value**, breaking the circuit and **protecting the appliance and wiring from damage and fire** (due to overloading or a short circuit).
- **It is connected in the live wire.**
- **Choosing a fuse:** its **rating must be slightly higher than the normal current** drawn by the appliance (but as close as possible). Common ratings: **3 A, 5 A, 13 A** (plugs), 15 A, 30 A (cookers).
  - **Example:** a 240 V, 2.4 kW kettle draws I = 2400 ÷ 240 = **10 A** → use a **13 A** fuse; a 240 V, 60 W lamp draws 0.25 A → a **3 A** fuse; a 720 W iron draws 3 A → a **5 A** fuse (a 3 A fuse would blow).
  - A fuse of too high a rating gives **no protection**; too low a rating **blows** in normal use.
- **Circuit breakers (MCBs and ELCBs/RCDs):** automatic switches that **trip** when the current is too large (MCBs) or when there is a leakage to earth (**residual-current devices**, very fast, protecting against shocks); they can be **reset** (no fuse wire to replace).
- **Electrical safety:** never touch switches with wet hands; don't overload sockets; replace damaged cables; use the correct fuse; switch off at the mains before repairs; never use water on electrical fires.

## Common traps
- **\(W = IVt = I^{2}Rt = V^{2}t/R\); \(P = IV = I^{2}R = V^{2}/R\).**
- **"240 V, 60 W": I = P/V = 0.25 A; R = V²/P = 960 Ω.**
- **P ∝ V² for a fixed resistance**: half the voltage → quarter of the power.
- **1 kWh = 3.6 × 10⁶ J; units = kW × hours** (convert W to kW and minutes to hours).
- **Heating H = I²Rt**: double the current → 4× the heat; nichrome for elements, tungsten for filaments.
- **Transmission at high voltage → low current → low I²R loss**; transformers need a.c.
- **Fuses and switches in the live wire**; fuse rating just above the normal current.
- **Earth wire on metal cases**; brown live, blue neutral, green/yellow earth.
- **House appliances in parallel.**

## Quick revision
- Electrical energy W = QV = IVt = I²Rt = V²t/R.
- Power P = IV = I²R = V²/R; power ratings; current and resistance of appliances; lamps in series and parallel.
- The kilowatt-hour; calculating units and cost.
- Heating effect (Joule's law); applications; nichrome and tungsten.
- Power transmission at high voltage; transformers; loss calculations.
- House wiring: live, neutral, earth (colours); switches and fuses in the live; ring main; earthing; three-pin plug.
- Fuses: purpose, choosing ratings; circuit breakers and RCDs; safety.

=== Easy ways to remember ===
## In one minute
- **Power = IV = I²R = V²/R; Energy = Power × time.**
- **Units (kWh) = kilowatts × hours; \(1 kWh = 3.6 MJ\).**
- **Fuse and switch go in the Live; fuse just above the normal current.**

=== Step: Energy and power formulas ===
## Power 🧠 "P = IV; swap V = IR to get I²R and V²/R"
- **\(W = IVt = I^{2}Rt = V^{2}t/R\)**; **\(P = IV = I^{2}R = V^{2}/R\)**.
- "240 V, 60 W" → **0.25 A, 960 Ω**; on 120 V → **15 W**.
- 2 kW kettle on 240 V → **8.3 A**.
- In series, the **lower-wattage lamp glows brighter**; in parallel, the higher-wattage one.
- **Key points:** E = IVt = I²Rt = V²t/R (J); P = E/t = IV = I²R = V²/R (W). The rating "240 V, 60 W" gives R = V²/P = **960 Ω**.
- ⚡ 500 W oven on 220 V → I = P/V = **2.27 A**. ⚡ 1500 W, 375 Ω → I = √(P/R) = **2 A**.
- **Heating water:** \(IVt = mc\Delta \theta\). ⚡ 3.5 A from 200 V for 2 min on 2 kg of water → Δθ = 84 000 ÷ (2 × 4200) = **10 °C**.
- In parallel, power ∝ 1/R (6 Ω : 3 Ω → 1 : 2); in series, power ∝ R.
- **Watch out:** the "kilowatt-hour" is a unit of **energy**; the watt is power; J/s = W, and V A = W, but **kWh is not** a unit of power.

=== Step: Paying for electricity ===
## kWh 🧠 "Kilo-Watts × Hours = units on the bill"
- **1 kWh = 3.6 × 10⁶ J.**
- 2 kW for 3 h → **6 kWh**; at ₦50 → **₦300**.
- Five 60 W lamps 6 h + 1 kW iron 1 h + 100 W TV 5 h → **3.3 kWh a day**.
- Change **W to kW** and **minutes to hours** first.
- **Key points:** cost = power (kW) × time (h) × price per kWh; 1 kWh = 3.6 × 10⁶ J; house meters read kWh.
- ⚡ 200 W fridge for 20 days at 5 k per kWh: 0.2 kW × 480 h = 96 kWh → **480 k (N4.80)**.
- ⚡ JAMB 1996: Five 60 W and four 100 W lamps for 20 h at N10/kWh: 700 W × 20 h = 14 kWh → **N140**.
- ⚡ 1000 W cooker for 5 h → **5 kWh** (1.8 × 10⁷ J).
- **Watch out:** days → hours (× 24) and W → kW (÷ 1000) before multiplying.

=== Step: Heating and transmission ===
## Heat and the grid 🧠 "High voltage, Low current, Little loss"
- **Joule's law: \(H = I^{2}Rt\)**: double I → **4×** heat.
- **Nichrome** elements (high ρ, high m.p., no oxidation); **tungsten** filaments in inert gas.
- Grid: **step-up** to 330 kV, **step-down** to 240 V; loss = I²R: 100 kW at 1 kV loses **50 kW**, at 10 kV only **500 W**.
- **A.c.** because transformers need it.

=== Step: House wiring and fuses ===
## Wiring 🧠 "Brown Live, Blue Neutral, Green-Yellow Earth; Fuse in the Live"
- **Live** (brown/red), **neutral** (blue/black), **earth** (green-yellow/green).
- **Switches and fuses in the live**; appliances in **parallel**; ring main for sockets.
- **Earth the metal case**: a fault → big current → fuse blows → no shock.
- **Fuse rating just above the normal current**: 2.4 kW kettle (10 A) → **13 A**; 60 W lamp → **3 A**. MCBs and RCDs trip and reset.

## Quick summary
- Electrical energy and power.
- The kilowatt-hour and electricity bills.
- Heating effect; power transmission.
- House wiring, earthing and fuses.

## Quick revision: memory hooks
- 🧠 **"P = IV, and the I²R and V²/R twins":** use V²/R for fixed-voltage appliances, I²R for cables carrying a known current.
- 🧠 **"kWh is energy, not power":** kilowatts × hours. Cost = kW × h × rate.
- 🧠 **"Watts per Volt gives the Amps"** (\(I = P/V\)) → choose the fuse just above it.
- 🧠 **"High Volts, Low Losses":** power lines carry a high voltage so the current, and the I²R heating, stay small.
- 🧠 **"Fuse and switch sit on the Live wire"**, so switching off or blowing the fuse makes the appliance safe.
- 🧠 **Wire colours: BRown = BuRning (live), BLue = BLank (neutral), Green-yellow goes to Ground (earth).**
- 🧠 **"Earth takes the danger to the ground":** a fault current flows to earth and blows the fuse instead of passing through you.
- 🧠 **Bulb: "Tungsten Tolerates heat, Argon Avoids rust":** a tungsten filament (very high melting point) in an inert gas (argon or nitrogen) so it doesn't oxidise.
- 🧠 **"Series bulbs: the Weak one Wins"** (the lower-watt, higher-resistance bulb is brighter).

## Quick revision: relationships
- **\(E = IVt = I^{2}Rt = V^{2}t/R\); \(P = E/t\).**
- **Heat from a heater = mcΔθ = IVt.**
- **1 kWh = 3.6 × 10⁶ J.**
- **Line loss = I²R, I = P/V.**
- **Appliance resistance R = V²/P.**
"""

N['Conduction of electricity through liquids'] = r"""
## Electrolytes and non-electrolytes
- An **electrolyte** is a **liquid (a solution or a molten compound) that conducts electricity and is decomposed (broken down) by it**: e.g. **acids** (dilute sulphuric acid, hydrochloric acid), **bases/alkalis** (sodium hydroxide solution), **salt solutions** (copper(II) sulphate, sodium chloride, silver nitrate), and **molten ionic compounds** (molten lead bromide, molten sodium chloride).
  - **Strong electrolytes** are fully ionised (mineral acids, strong alkalis, most salts); **weak electrolytes** are only partly ionised (ethanoic acid, ammonia solution).
- A **non-electrolyte** is a liquid that **does not conduct electricity**: **pure (distilled) water** (very weakly), **sugar solution**, **ethanol (alcohol)**, **paraffin/kerosene**, petrol, oils, glucose solution, urea solution.
- **Liquid metals (mercury)** conduct by electrons **without being decomposed**, so they are conductors, not electrolytes.
- **Conduction in an electrolyte** is by the movement of **ions** (not electrons): **positive ions (cations)** move to the **cathode** (negative electrode) and **negative ions (anions)** move to the **anode** (positive electrode). (Remember: **Cations to the Cathode, Anions to the Anode**.)
- **Conduction in gases** is by both ions and electrons (see "Gases"); in metals, by free electrons.

## The concept of electrolysis
- **Electrolysis** is the **chemical decomposition of an electrolyte by the passage of an electric current** through it.
- **Terms:** **electrodes**: the conductors (plates or rods: carbon/graphite, platinum, copper) through which the current enters and leaves the electrolyte; **anode**: the electrode connected to the **positive** terminal of the supply; **cathode**: connected to the **negative** terminal; **voltameter (electrolytic cell)**: the vessel containing the electrolyte and the electrodes.
- **At the cathode:** cations **gain electrons** (reduction) and are **discharged**: metals are deposited or hydrogen is released.
- **At the anode:** anions **lose electrons** (oxidation) and are discharged: oxygen or a halogen is released, or the anode itself dissolves (if it is an active metal like copper).
- **Examples:**
  - **electrolysis of acidified water** (dilute H₂SO₄ with platinum or carbon electrodes, in a **Hofmann voltameter**): **hydrogen** at the cathode and **oxygen** at the anode, in the **volume ratio 2 : 1**;
  - **copper(II) sulphate solution with copper electrodes**: **copper is deposited on the cathode** (Cu²⁺ + 2e⁻ → Cu) and **the copper anode dissolves** (Cu → Cu²⁺ + 2e⁻); the concentration of the solution stays the same (the anode loses exactly the mass the cathode gains); this is the basis of **electroplating and refining copper**;
  - copper(II) sulphate with carbon/platinum electrodes: copper at the cathode, oxygen at the anode; the solution loses its blue colour gradually;
  - **molten lead(II) bromide**: lead at the cathode, bromine at the anode;
  - **brine (concentrated sodium chloride solution)**: hydrogen at the cathode, chlorine at the anode, sodium hydroxide left in solution.

## Faraday's laws of electrolysis
- **Faraday's first law:** **the mass (m) of a substance liberated (deposited or dissolved) at an electrode during electrolysis is directly proportional to the quantity of electricity (charge Q) passed through the electrolyte**: **\(m \propto Q\) → \(m = zQ = zIt\)**, where **z** is the **electrochemical equivalent (e.c.e.)** of the substance: the **mass liberated by 1 coulomb** of electricity; unit **kg/C** (or g/C). E.g. z(copper) = 3.3 × 10⁻⁷ kg/C; z(silver) = 1.12 × 10⁻⁶ kg/C.
- **Faraday's second law:** **when the same quantity of electricity is passed through different electrolytes, the masses of the substances liberated are proportional to their chemical equivalents** (relative atomic mass ÷ valency/charge on the ion). Equivalently, **one faraday (F ≈ 96 500 C)** — the charge on one mole of electrons — liberates **one mole of a univalent element** (e.g. 108 g of silver), **half a mole of a divalent element** (e.g. 63.5/2 = 31.75 g of copper), and so on: **\(m = MIt \div (nF)\)** (M = molar mass, n = charge on the ion).
- **Worked examples:**
  - **mass of copper** deposited by a current of 2 A flowing for 30 minutes (z = 3.3 × 10⁻⁷ kg/C): Q = 2 × 1800 = 3600 C; m = 3.3 × 10⁻⁷ × 3600 = **1.19 × 10⁻³ kg (1.19 g)**; or m = 63.5 × 3600 ÷ (2 × 96 500) = **1.18 g**;
  - **time to deposit 0.54 g of silver** with a current of 0.5 A (Ag = 108, n = 1): Q = 0.54 × 96 500 ÷ 108 = 482.5 C; t = 482.5 ÷ 0.5 = **965 s**;
  - **e.c.e. from an experiment:** a current of 1.5 A for 20 minutes increases the mass of the cathode by 0.59 g: z = 0.59 × 10⁻³ ÷ (1.5 × 1200) = **3.3 × 10⁻⁷ kg/C** (copper);
  - **two voltameters in series** (the same current): copper and silver: m(Cu)/m(Ag) = (63.5/2) ÷ (108/1) = 31.75/108; if 1.08 g of silver is deposited, 0.3175 g of copper is deposited.
- **Determining the e.c.e. of copper:** clean, dry and weigh the copper cathode; pass a **steady current** (measured with an ammeter, kept constant with a rheostat) for a measured time through a copper voltameter; wash (with water and then alcohol), dry and reweigh the cathode: z = (gain in mass) ÷ (It).

## Applications of electrolysis
- **Electroplating:** coating a metal object with a **thin layer of another metal** (for protection against corrosion and for decoration): e.g. **chromium plating** of car bumpers and taps, **nickel plating**, **silver plating** of cutlery, **gold plating** of jewellery, **tin plating** of steel cans, **zinc** (galvanising). The **object to be plated is made the cathode**; the **anode is made of the plating metal**; the **electrolyte is a solution of a salt of the plating metal** (e.g. silver nitrate for silver plating; copper sulphate for copper plating). A **small current for a long time** gives a smooth, even coat; the object must be clean and grease-free.
- **Calibration (checking) of an ammeter:** an ammeter is connected **in series with a copper (or silver) voltameter**, and a steady current is passed for a measured time t; the mass m deposited on the cathode is found by weighing; the **true current I = m ÷ (zt)** is compared with the ammeter's reading to find its **error (correction)**.
  - Example: the ammeter reads 1.0 A for 30 min, and 0.63 g of copper (z = 3.3 × 10⁻⁷ kg/C) is deposited: true I = 0.63 × 10⁻³ ÷ (3.3 × 10⁻⁷ × 1800) = **1.06 A**, so the ammeter **reads 0.06 A too low**.
- **Extraction of reactive metals:** **sodium, potassium, calcium, magnesium and aluminium** are extracted by electrolysis of their molten compounds (aluminium from **bauxite** (alumina) dissolved in molten cryolite).
- **Purification (refining) of metals:** impure **copper** is made the **anode**, pure copper the cathode, in copper sulphate solution: pure copper is deposited on the cathode; impurities fall as "anode sludge" (which may contain silver and gold).
- **Manufacture of chemicals:** **chlorine, hydrogen and sodium hydroxide** from brine; hydrogen and oxygen from water.
- **Anodising** aluminium (thickening its protective oxide layer); electrotyping; electrolytic capacitors; **charging accumulators**; electrolytic cleaning.

## Common traps
- **Electrolyte = conducts AND is decomposed** (ionic solutions/melts); mercury conducts but isn't decomposed; sugar, alcohol and paraffin are non-electrolytes.
- **Conduction in electrolytes is by ions**: cations → cathode (−), anions → anode (+).
- **Acidified water: H₂ at the cathode, O₂ at the anode, 2 : 1 by volume.**
- **CuSO₄ with copper electrodes: copper deposited at the cathode; the anode dissolves; concentration unchanged.**
- **Faraday's first law: \(m = zIt\)** (time in **seconds**); z in kg/C.
- **Faraday's second law: 96 500 C liberates (molar mass ÷ charge) grams**: 108 g Ag, 31.75 g Cu.
- **Electroplating: object = cathode; plating metal = anode; electrolyte = a salt of the plating metal.**
- **Ammeter calibration: true I = m/(zt).**

## Quick revision
- Electrolytes and non-electrolytes; strong and weak; conduction by ions.
- Electrolysis: electrodes, anode, cathode, voltameter; examples (water, copper sulphate, lead bromide, brine).
- Faraday's first law m = zIt; e.c.e.; second law and the faraday (96 500 C); calculations.
- Determining z for copper.
- Applications: electroplating, ammeter calibration, extraction and refining of metals, manufacture of chemicals, anodising.

=== Easy ways to remember ===
## In one minute
- **Electrolyte = a liquid that conducts by ions and gets split up.**
- **Cations to the Cathode (−); Anions to the Anode (+).**
- **\(m = zIt\); 96 500 C = 1 mole of electrons.**

=== Step: Electrolytes and electrolysis ===
## Electrolysis 🧠 "PANIC: Positive is Anode, Negative Is Cathode"
- **Electrolytes:** acids, alkalis, salt solutions, molten salts. **Non-electrolytes:** sugar, alcohol, paraffin, distilled water.
- Current carried by **ions**: cations → cathode, anions → anode.
- Acidified water → **H₂ (cathode) : O₂ (anode) = 2 : 1**.
- CuSO₄ + copper electrodes → **Cu deposited on the cathode, the anode dissolves**.

=== Step: Faraday's laws ===
## Faraday 🧠 "Mass = z × I × t"
- **1st law: \(m = zIt\)** (\(z = e.c.e., kg/C\)).
- 2 A for 30 min, z = 3.3 × 10⁻⁷ → **1.19 g** of copper.
- **2nd law:** 96 500 C → 1 mole of a univalent element: **108 g Ag**, **31.75 g Cu**.
- 0.54 g of Ag at 0.5 A → **965 s**.

=== Step: Applications ===
## Uses 🧠 "Plate it, Check it, Extract it, Purify it"
- **Electroplating:** object = **cathode**, plating metal = anode, its salt = electrolyte; small current, long time.
- **Ammeter calibration:** true **\(I = m/(zt)\)**: 0.63 g in 30 min → **1.06 A** (meter reads 1.0 A: too low).
- **Extraction** of Na, K, Ca, Mg, **Al**; **refining copper** (impure anode).
- Chlorine and NaOH from brine; anodising aluminium.

## Quick summary
- Electrolytes and non-electrolytes.
- Electrolysis and products at the electrodes.
- Faraday's laws of electrolysis.
- Electroplating, ammeter calibration and other uses.

## Quick revision: memory hooks
- 🧠 **"\(m = zIt\) — 'my zIt'."**
- 🧠 **"Same charge, mass ∝ atomic mass ÷ valency."**
- 🧠 **"Plate the Cathode with the Anode's metal"** (the object being plated is the cathode).
- 🧠 **"Ions carry the current in liquids; electrons in metals."**
- 🧠 **"Cations to the Cathode, Anions to the Anode."**

## Quick revision: relationships
- **\(m = zIt = zQ\); m₁/m₂ = E₁/E₂ (chemical equivalents).**
"""

N['Gases'] = r"""
## Gases are normally insulators
- At **normal (atmospheric) pressure**, a gas such as dry air is a **very poor conductor (an insulator)**, because it contains **very few ions or free electrons** to carry charge. (A charged electroscope keeps its charge for a long time in dry air.)
- A gas **conducts** when it is **ionised**: when its neutral molecules are split into **positive ions and free electrons**. **Ionising agents:** **very high voltages** (strong electric fields), **X-rays**, **radioactive radiations** (alpha, beta, gamma), **ultraviolet light**, **flames** (high temperature), cosmic rays.
- **Conduction in gases** is by the movement of **both positive ions (towards the cathode) and electrons/negative ions (towards the anode)**. Unlike metals, gases **do not obey Ohm's law**.

## Discharge through gases (qualitative)
- **Spark discharge:** at **normal pressure**, a gas conducts only when the p.d. is **very high** (thousands of volts per centimetre: about 3 × 10⁶ V/m for dry air): the few ions present are accelerated by the strong field, collide with molecules and **ionise them** (ionisation by collision), producing an avalanche: a **spark** passes with a crackling sound; e.g. **lightning**, sparks from a Van de Graaff generator or an induction coil, **spark plugs** in petrol engines.
- **The discharge tube:** a long glass tube with an electrode at each end (the **cathode**, negative; the **anode**, positive), connected to a **high voltage** (e.g. from an induction coil, about 10 kV) and to a **vacuum pump** that gradually reduces the pressure of the gas inside. As the pressure is lowered:
  1. **at normal (atmospheric) pressure:** **no discharge** (unless the voltage is extremely high);
  2. **at about 10 mmHg (1 kPa):** **thin, wavy streamers (sparks)** pass along the tube with a crackling sound;
  3. **at about 1–5 mmHg:** the tube fills with a **steady, coloured glow** (the **positive column**), whose **colour depends on the gas**: **air: pink/purple**; **neon: red (orange-red)**; **sodium vapour: yellow**; **mercury vapour: blue-green**; hydrogen: pinkish red; helium: pinkish yellow;
  4. **at about 0.01–0.1 mmHg:** the glow breaks into **dark and bright bands (striations)**, and **dark spaces** appear near the cathode (the **Crookes dark space** and the Faraday dark space) and grow as the pressure falls;
  5. **at very low pressure (about 0.001 mmHg, 10⁻³ mmHg or less):** the **Crookes dark space fills the whole tube**; the glow disappears, but the **glass at the end opposite the cathode glows (fluoresces) green**: this is caused by an invisible stream of particles from the cathode, called **cathode rays**;
  6. at an extremely low pressure (a near vacuum), the discharge stops (too few gas molecules).

## Cathode rays
- **Cathode rays** are **streams of fast-moving electrons** emitted from the cathode of a discharge tube at very low pressure (or from a heated cathode by thermionic emission).
- **Properties of cathode rays:**
  - they **travel in straight lines** (they cast a sharp **shadow** of an obstacle, e.g. a Maltese cross, on the end of the tube);
  - they carry **negative charge** (they are deflected **towards a positive plate** in an electric field);
  - they are **deflected by magnetic fields** (in the direction predicted by Fleming's left-hand rule for negative charges);
  - they have **momentum and kinetic energy** (they can turn a small paddle wheel and heat a metal foil they strike);
  - they cause **fluorescence** in certain materials (zinc sulphide, glass);
  - they **produce X-rays** when they strike a hard metal target at high speed;
  - they **ionise gases** and affect photographic plates;
  - they travel at high speeds (up to about one-tenth of the speed of light).
- **J. J. Thomson** (1897) measured their charge-to-mass ratio (e/m ≈ 1.76 × 10¹¹ C/kg) and showed they are **electrons**, present in all matter.
- **Positive rays (canal rays)** travel the other way, through holes in a perforated cathode: they are **positive ions** of the gas.

## Applications of conduction through gases
- **Fluorescent tubes (lamps):** a tube containing **mercury vapour** at low pressure; the discharge produces **ultraviolet** light, which strikes a **fluorescent powder (phosphor)** coating the inside of the tube, making it glow with **white (visible) light**; **more efficient** than filament lamps (more light, less heat, longer life).
- **Neon signs** (advertisements): discharge tubes filled with neon (red) and other gases for different colours.
- **Sodium vapour lamps** (yellow street lights) and **mercury vapour lamps** (bluish street and stadium lights); **xenon** flash lamps and headlights.
- **Cathode-ray tubes (CRTs)** in old **television sets, computer monitors, oscilloscopes** and radar screens (using thermionic emission of electrons from a hot cathode).
- **X-ray tubes** (cathode rays striking a tungsten target).
- **Spark plugs** in petrol engines; **arc welding** and **arc lamps** (cinema projectors, searchlights); **lightning conductors**.
- **Geiger–Müller tubes** (detecting radiation by the discharge triggered by ionisation).
- **Neon indicator lamps** (on switches and testers: a neon screwdriver lights up when touching a live wire); **plasma TV screens**.
- **Ionisation smoke detectors** (a radioactive source ionises the air between plates; smoke reduces the current and sets off the alarm).

## Common traps
- **Gases at normal pressure are insulators**; they conduct when **ionised** (high voltage, X-rays, radiation, UV, flames).
- **Conduction in gases is by positive ions and electrons**; gases don't obey Ohm's law.
- **Lowering the pressure in a discharge tube: no discharge → streamers → coloured glow → striations and dark spaces → green fluorescence of the glass (cathode rays).**
- **Colours: neon red, sodium yellow, mercury blue-green, air pink.**
- **Cathode rays are electrons**: travel in straight lines, negative, deflected by E and B fields, produce X-rays and fluorescence.
- **Fluorescent tubes: mercury vapour → UV → phosphor coating → white light.**

## Quick revision
- Gases as insulators; ionising agents; conduction by ions and electrons.
- Spark discharge; ionisation by collision; lightning and spark plugs.
- The discharge tube at decreasing pressures; colours of glows; dark spaces.
- Cathode rays: nature and properties; Thomson; positive rays.
- Applications: fluorescent tubes, neon signs, street lamps, CRTs, X-ray tubes, spark plugs, arc welding, Geiger tubes, smoke detectors.

=== Easy ways to remember ===
## In one minute
- **Normal air doesn't conduct; ionised gas does** (sparks, glows).
- **Pump out the air: sparks → glow → dark spaces → green glass (cathode rays).**
- **Cathode rays are just electrons.**

=== Step: How gases conduct ===
## Ionised gases 🧠 "No ions, no current"
- Normal dry air is an **insulator** (very few ions).
- **Ionising agents:** high voltage, **X-rays, radioactivity, UV, flames**.
- Current carried by **positive ions and electrons**; **ionisation by collision** → sparks.
- Gases **don't obey Ohm's law**; sparks: lightning, spark plugs.

=== Step: The discharge tube ===
## Lowering the pressure 🧠 "Sparks, Glow, Stripes, Green"
- Normal pressure: **nothing**; ~10 mmHg: **wavy streamers**.
- ~1 mmHg: **coloured glow** (air pink, **neon red**, **sodium yellow**, mercury blue-green).
- Lower: **striations and dark spaces** grow.
- ~0.001 mmHg: dark tube, **green glow of the glass** → **cathode rays**.

=== Step: Cathode rays and uses ===
## Cathode rays 🧠 "Electrons: Straight, Negative, Bendable, Energetic"
- **Streams of electrons** (Thomson): straight lines (shadows), **negative**, bent by electric and magnetic fields.
- Carry energy (turn paddle wheels), cause **fluorescence**, make **X-rays** on hitting metal.
- **Fluorescent tube:** mercury vapour → **UV** → phosphor → white light (efficient).
- Neon signs, sodium street lamps, **CRT TVs**, X-ray tubes, arc welding, smoke detectors.

## Quick summary
- Why gases normally insulate; ionisation.
- Spark discharge and the discharge tube.
- Cathode rays and their properties.
- Applications of conduction through gases.

## Quick revision: memory hooks
- 🧠 **"Low pressure, High voltage = the gas Glows."**
- 🧠 **"Cathode rays are just electrons."**
- 🧠 **"Neon is red."**
- 🧠 **"Stop cathode rays with metal → X-rays."**
"""
