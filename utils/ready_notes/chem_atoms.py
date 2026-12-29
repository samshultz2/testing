"""Chemistry notes: atomic structure, periodicity, bonding, radioactivity."""

N = {}

N['Atomic structure'] = r"""
## Atoms, molecules and ions
- **Atom:** the smallest particle of an element that can take part in a chemical reaction.
- **Molecule:** the smallest particle of a substance (element or compound) that can exist on its own and still have the properties of that substance (O₂, H₂O, CO₂). Atomicity = number of atoms in a molecule.
- **Ion:** a charged particle formed when an atom (or group of atoms) **loses or gains electrons**: **cations** are positive (Na⁺, Ca²⁺, NH₄⁺), **anions** are negative (Cl⁻, O²⁻, SO₄²⁻).

## Dalton's atomic theory (1808) and its modifications
- Matter is made of tiny indivisible particles called atoms. **Modified:** atoms are divisible into protons, neutrons and electrons, and can be split in nuclear reactions.
- Atoms can neither be created nor destroyed. **Modified:** in nuclear reactions atoms are changed into other atoms (mass can turn into energy).
- Atoms of the same element are identical in all respects (same mass). **Modified:** **isotopes** of an element have different masses.
- Atoms of different elements are different.
- Atoms combine in simple whole-number ratios to form compounds. **Modified:** large organic molecules (proteins, polymers) have very complex ratios.

## Discovery of the subatomic particles
- **J.J. Thomson (1897):** discovered the **electron** using the **cathode-ray tube** (cathode rays are streams of negatively charged particles); measured the charge-to-mass ratio (e/m); proposed the **"plum pudding" model** (electrons embedded in a sphere of positive charge).
- **R.A. Millikan (1909):** the **oil-drop experiment** measured the **charge of the electron** (1.6 × 10⁻¹⁹ C), so its mass could be calculated (9.1 × 10⁻³¹ kg).
- **Ernest Rutherford (1911):** the **alpha-particle scattering (gold foil) experiment** with Geiger and Marsden: most alpha particles **passed straight through** (the atom is **mostly empty space**), a few were **deflected**, and very few **bounced back** (a tiny, dense, **positively charged nucleus** contains nearly all the mass). Proposed the **nuclear model**; later discovered the **proton**.
- **Niels Bohr (1913):** electrons move round the nucleus in **fixed circular orbits (energy levels/shells)** with definite energies; an electron emits or absorbs energy (light) only when it **jumps between levels**, explaining the **line spectrum of hydrogen**.
- **H.G.J. Moseley (1913):** used **X-ray spectra** to show that the **atomic number** (number of protons), not atomic mass, is the fundamental property of an element; the periodic table was rearranged in order of atomic number.
- **James Chadwick (1932):** discovered the **neutron** (by bombarding beryllium with alpha particles).

| Particle | Relative mass | Relative charge | Location |
|---|---|---|---|
| Proton | 1 | +1 | Nucleus |
| Neutron | 1 | 0 | Nucleus |
| Electron | 1/1840 | −1 | Shells (orbitals) round the nucleus |

## Atomic number, mass number and isotopes
- **Atomic number (Z):** number of **protons** in the nucleus (= number of electrons in a neutral atom). It identifies the element.
- **Mass number (A):** number of **protons + neutrons** (nucleons). **Number of neutrons = A − Z.** Written as a superscript before the symbol: \(^{23}_{11}Na (A = 23, Z = 11, so 11 p, 12 n, 11 e)\).
- For ions: **electrons = protons − charge** (Na⁺ has 10 electrons; Cl⁻ has 18; Al³⁺ has 10; O²⁻ has 10). Species with the same number of electrons are **isoelectronic** (Na⁺, Mg²⁺, Al³⁺, F⁻, O²⁻, Ne).
- **Isotopes:** atoms of the same element with the **same atomic number but different mass numbers** (different numbers of neutrons). They have the **same chemical properties** (same electron arrangement) but different physical properties (mass, density, radioactivity).
  - Hydrogen: protium ¹H (0 n), deuterium ²H (1 n), tritium ³H (2 n). Carbon: ¹²C, ¹³C, ¹⁴C (radioactive). Chlorine: ³⁵Cl (75%) and ³⁷Cl (25%). Oxygen: ¹⁶O, ¹⁷O, ¹⁸O. Uranium: ²³⁵U, ²³⁸U.
  - Isotopy explains why relative atomic masses are not whole numbers.
- **Formula: relative atomic mass = Σ(isotopic mass × % abundance) ÷ 100.**
  - Chlorine: (35 × 75 + 37 × 25) ÷ 100 = **35.5**.
  - Example: element with isotopes ²⁴X (79%), ²⁵X (10%), ²⁶X (11%): (24 × 79 + 25 × 10 + 26 × 11) ÷ 100 = **24.32**.
  - Two isotopes, ⁶³Cu and ⁶⁵Cu, Ar = 63.5: let x% be ⁶³Cu: \(63x + 65(100 - x) = 6350\) → x = **75%**.
- The **mass spectrometer** separates isotopes and measures their masses and abundances.

## Energy levels, orbitals and electron configuration
- Electrons occupy **shells (principal energy levels)**, n = 1, 2, 3, 4 (K, L, M, N). **Maximum electrons in a shell = 2n²** (2, 8, 18, 32).
- Each shell has **sub-levels (orbitals)**: **s** (holds 2 electrons), **p** (3 orbitals, 6 electrons), **d** (5 orbitals, 10 electrons), **f** (7 orbitals, 14 electrons). Shell 1: 1s; shell 2: 2s 2p; shell 3: 3s 3p 3d; shell 4: 4s 4p 4d 4f.
- **Quantum numbers** describe each electron:
  - **principal (n):** the main energy level/shell and size (1, 2, 3…);
  - **azimuthal/subsidiary (l):** the sub-level and **shape** of the orbital (l = 0 s, 1 p, 2 d, 3 f; l goes from 0 to n − 1);
  - **magnetic (m):** the **orientation** of the orbital in space (−l to +l: p has 3 orientations pₓ, p_y, p_z);
  - **spin (s):** the direction of spin of the electron (**+½ or −½**).
- **Rules for filling orbitals:**
  - **Aufbau principle:** electrons fill orbitals of **lowest energy first**. Order: **1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p…** (note: **4s fills before 3d**, because 4s has lower energy).
  - **Pauli exclusion principle:** no two electrons in an atom can have the same four quantum numbers, so an orbital holds **at most 2 electrons, with opposite spins**.
  - **Hund's rule (of maximum multiplicity):** electrons fill orbitals of the same energy (degenerate orbitals, e.g. the three p orbitals) **singly first, with parallel spins**, before pairing (nitrogen 2p³ has three unpaired electrons).
- **Examples:**
  - ₆C: 1s² 2s² 2p² (2, 4); ₇N: 1s² 2s² 2p³; ₈O: 1s² 2s² 2p⁴; ₁₁Na: 1s² 2s² 2p⁶ 3s¹ (2, 8, 1); ₁₇Cl: 1s² 2s² 2p⁶ 3s² 3p⁵ (2, 8, 7); ₁₉K: 1s² 2s² 2p⁶ 3s² 3p⁶ 4s¹ (2, 8, 8, 1); ₂₀Ca: …3p⁶ 4s²; ₂₆Fe: …3p⁶ 3d⁶ 4s² (often written [Ar] 3d⁶ 4s²).
  - Exceptions: **\(_{24}Cr = [Ar] 3d^{5} 4s^{1}\)** and **\(_{29}Cu = [Ar] 3d^{10} 4s^{1}\)** (half-filled and completely filled d sub-levels are extra stable).
- The **outermost (valence) electrons** decide the chemical properties; the number of valence electrons gives the **group**, and the number of shells gives the **period**.

## Shapes of s and p orbitals
- An **orbital** is the region in space around the nucleus where there is a high probability of finding an electron.
- **s orbitals are spherical** (non-directional); the 2s orbital is larger than 1s.
- **p orbitals are dumb-bell shaped** (two lobes) and directional, pointing along the x, y and z axes (**pₓ, p_y, p_z**), at **90°** to one another.

## Common traps
- **Atomic number = protons; mass number = protons + neutrons; neutrons = A − Z.**
- **Isotopes:** same protons, different neutrons, **same chemical properties**.
- **Rutherford:** atom mostly empty space with a dense positive nucleus; **Thomson:** electron (cathode rays); **Millikan:** electron charge (oil drop); **Chadwick:** neutron; **Bohr:** energy levels; **Moseley:** atomic number.
- **4s fills before 3d.** Cr and Cu are 3d⁵4s¹ and 3d¹⁰4s¹.
- **s = spherical; p = dumb-bell.** An orbital holds at most **2 electrons** (Pauli).
- **Ar = Σ(mass × %) ÷ 100** (chlorine 35.5).

## Quick revision
- Atom, molecule, ion; Dalton's theory and modifications.
- Thomson (electron, plum pudding), Millikan (charge), Rutherford (nucleus), Bohr (energy levels), Moseley (atomic number), Chadwick (neutron).
- Proton +1 mass 1; neutron 0 mass 1; electron −1 mass 1/1840.
- Z, A, neutrons = A − Z; isotopes; Ar from abundances.
- Quantum numbers n, l, m, s; Aufbau, Pauli, Hund; 2n²; configurations; s spherical, p dumb-bell.

=== Easy ways to remember ===
## In one minute
- Nucleus = **protons (+) and neutrons (0)**; electrons (−) move round in shells.
- **Z = protons**, **A = protons + neutrons**; **isotopes = same Z, different A**.
- Fill orbitals **lowest energy first, two per box, singly before pairing**: 1s 2s 2p 3s 3p **4s 3d**.

=== Step: The particles and who found them ===
## Discoveries 🧠 "The Mighty Rutherford Brought Mosquito Chasers" (Thomson, Millikan, Rutherford, Bohr, Moseley, Chadwick)
- **Thomson:** electron (cathode rays), plum pudding model.
- **Millikan:** electron's charge (oil drop).
- **Rutherford:** gold foil: mostly empty space, tiny positive nucleus.
- **Bohr:** electrons in fixed energy levels.
- **Moseley:** atomic number decides the element.
- **Chadwick:** neutron.
- Proton +1 (mass 1), neutron 0 (mass 1), electron −1 (mass 1/1840).

=== Step: Atomic number, mass number, isotopes ===
## Numbers 🧠 "Z for Zee protons; A for All in the nucleus"
- **Z** = protons (= electrons in a neutral atom). **A** = protons + neutrons. **Neutrons = A − Z** (²³Na: 11 p, 12 n).
- Ions: Na⁺ has 10 electrons, Cl⁻ has 18.
- **Isotopes:** same Z, different neutrons, same chemistry (³⁵Cl, ³⁷Cl; ¹²C, ¹⁴C).
- **Ar = Σ(mass × %) ÷ 100**: chlorine (35 × 75 + 37 × 25) ÷ 100 = **35.5**.

=== Step: Filling the orbitals ===
## Electron configuration 🧠 "Aufbau = build up, Pauli = pairs, Hund = hotel rooms"
- Shells hold **2n²** (2, 8, 18, 32). Sub-levels: **s 2, p 6, d 10, f 14**.
- **Aufbau:** lowest energy first: 1s 2s 2p 3s 3p **4s 3d** 4p.
- **Pauli:** max **2 electrons per orbital**, opposite spins.
- **Hund:** like people in hotel rooms: one each before sharing (N has 3 unpaired p electrons).
- \(Na = 1s^{2} 2s^{2} 2p^{6} 3s^{1}\); Cl = …3s² 3p⁵; exceptions **Cr 3d⁵4s¹, Cu 3d¹⁰4s¹**.

=== Step: Quantum numbers and orbital shapes ===
## Quantum numbers 🧠 "n-l-m-s: Name, Look, Map, Spin"
- **n** (principal): which shell. **l** (azimuthal): sub-level/shape (0 = s, 1 = p, 2 = d). **m** (magnetic): orientation. **s** (spin): +½ or −½.
- **s orbital = sphere**; **p orbital = dumb-bell**, three of them along x, y, z at 90°.

## Quick summary
- Discoveries: Thomson, Millikan, Rutherford, Bohr, Moseley, Chadwick.
- Z, A, neutrons, ions, isotopes, Ar from abundance.
- Aufbau, Pauli, Hund; 4s before 3d; Cr and Cu exceptions.
- Quantum numbers; s spherical, p dumb-bell.

## Quick revision: memory hooks
- 🧠 **"Z = Zee protons; A − Z = neutrons."**
- 🧠 **"Isotopes: same Place (Z), different weight (A)."**
- 🧠 **"Valence electrons decide the chemistry."**
- 🧠 **"Shells = period, outer electrons = group."**
- 🧠 **"Hund: Hotel rooms — one each before sharing."**
- 🧠 **"Have No Fear Of Ice Cold Beer" for the diatomics: H, N, F, O, I, Cl, Br.**
- 🧠 **"Transition valence = (n−1)d + ns."**
"""

N['Periodicity'] = r"""
## The periodic table
- **Mendeleev (1869)** arranged elements in order of **increasing atomic mass**, putting elements with similar properties in the same group; he left **gaps for undiscovered elements** (e.g. gallium, germanium) and predicted their properties. **Newlands' law of octaves** (every eighth element similar) and **Döbereiner's triads** came earlier.
- **Modern periodic law (Moseley):** **the properties of elements are a periodic function of their atomic numbers.** The modern table arranges elements in order of **increasing atomic number**.
- **Periods:** the **horizontal rows** (7). The period number = **number of occupied electron shells** (Na: 2, 8, 1 → period 3). Period 1 has 2 elements (H, He), periods 2 and 3 have 8 each (short periods), period 4 has 18.
- **Groups:** the **vertical columns**. For main-group elements the group number = **number of valence (outermost) electrons** (Cl: 2, 8, 7 → group VII). Elements in a group have similar chemical properties because they have the **same number of valence electrons**.
- **Blocks:** **s-block** (groups I and II: outermost electrons in s), **p-block** (groups III–VIII/0), **d-block** (transition metals, between groups II and III), **f-block** (lanthanides and actinides).
- **Named groups:** group I = **alkali metals** (Li, Na, K, Rb, Cs, Fr); group II = **alkaline-earth metals** (Be, Mg, Ca, Sr, Ba, Ra); group VII = **halogens** (F, Cl, Br, I, At); group VIII/0 = **noble (rare, inert) gases** (He, Ne, Ar, Kr, Xe, Rn); d-block = **transition metals**.
  - 🧠 **Group I:** "**Li**ttle **Na**ughty **K**ids **R**u**b** **C**at**s**' **F**u**r**" → Li, Na, K, Rb, Cs, Fr (short form: "**LiNa Kids Rub Cats' Fur**").
  - 🧠 **Group II:** "**Be**er **M**u**g**s **Ca**n **S**e**r**ve **Ba**d **Ra**m" → Be, Mg, Ca, Sr, Ba, Ra.
  - 🧠 **Group VII:** "**F**resh **Cl**ean **Br**ead **I**s **At**tractive" → F, Cl, Br, I, At.
  - 🧠 **Group 0:** "**He N**ever **Ar**rived; **Kr**is **Xe**roxed the **R**e**n**t" → He, Ne, Ar, Kr, Xe, Rn.
- **Metals** are on the left and centre; **non-metals** on the right; **metalloids** (semi-metals: B, Si, Ge, As, Sb) along the staircase line between them, with properties of both (silicon and germanium are semiconductors).
- **Diagonal relationship:** an element in period 2 resembles the element diagonally below-right of it in period 3: **Li and Mg**, **Be and Al**, **B and Si**.

## Periodic trends (main-group elements)
- **Atomic radius (size):**
  - **decreases across a period** (left to right), because the **nuclear charge increases** while electrons enter the **same shell**, so they are pulled closer (Na is larger than Cl);
  - **increases down a group**, because a **new shell** is added each time (K is larger than Na).
  - Cations are **smaller** than their atoms (Na⁺ < Na); anions are **larger** than their atoms (Cl⁻ > Cl).
- **Ionisation energy (first):** the energy needed to **remove one mole of electrons from one mole of gaseous atoms** to form gaseous ions: \(\mathrm{X(g) \longrightarrow X^{ + }(g) + e^{-}}\).
  - **increases across a period** (greater nuclear charge, smaller atom) and **decreases down a group** (larger atom, outer electron farther and shielded);
  - **noble gases have the highest** in each period; **alkali metals the lowest**;
  - small dips: group III below group II (p electron is easier to remove), group VI below group V (paired p electron repels);
  - **successive ionisation energies** always increase; a **big jump** shows that a new (inner) shell has been reached and tells the group (e.g. a big jump after the 2nd electron → group II).
- **Electron affinity:** the energy released when one mole of gaseous atoms **gains** one mole of electrons: \(\mathrm{X(g) + e^{-} \longrightarrow X^{-}(g)}\). Generally **increases across a period**; halogens have the highest (chlorine's is higher than fluorine's because fluorine is very small and crowded).
- **Electronegativity:** the tendency of an atom **in a molecule to attract the shared pair of electrons** towards itself. **Increases across a period, decreases down a group.** **Fluorine is the most electronegative element** (4.0 on the Pauling scale), then oxygen, nitrogen and chlorine; caesium and francium are the least.
- **Metallic character** (tendency to lose electrons, electropositivity) **decreases across a period and increases down a group**. **Non-metallic character** increases across and decreases down.
- **Reactivity:** **metals become more reactive down a group** (K more than Na, which is more than Li) because the outer electron is lost more easily; **non-metals (halogens) become less reactive down a group** (F > Cl > Br > I) because it is harder to gain an electron.
- **Oxides across period 3:** Na₂O and MgO are **basic**; **Al₂O₃ is amphoteric** (reacts with acids and bases); SiO₂, P₄O₁₀, SO₂/SO₃, Cl₂O₇ are **acidic**. So the oxides change from **basic → amphoteric → acidic** across a period.
- **Chlorides across period 3:** NaCl, MgCl₂ ionic (high melting points, dissolve to neutral solutions); AlCl₃, SiCl₄, PCl₃/PCl₅ covalent (hydrolyse in water to give acidic fumes).
- **Melting points across period 3:** rise from Na to a maximum at **silicon** (giant covalent structure) and then fall sharply (P₄, S₈, Cl₂, Ar are small molecules).
- **Valency** across a period: 1, 2, 3, 4, 3, 2, 1, 0 (by electrons lost, gained or shared).

## Properties of some groups
- **Group I (alkali metals):** one valence electron; soft metals cut with a knife; low densities (Li, Na, K float on water) and low melting points; very reactive, stored under **kerosene/paraffin oil**; react with water to form alkalis and hydrogen (\(\mathrm{2Na + 2H_{2}O \longrightarrow 2NaOH + H_{2}}\)); form ions M⁺; reactivity increases down the group.
- **Group II (alkaline-earth metals):** two valence electrons; harder, denser, higher melting points than group I; less reactive than group I; form M²⁺ ions.
- **Group VII (halogens):** seven valence electrons; diatomic molecules (F₂, Cl₂, Br₂, I₂); **fluorine is a pale yellow gas, chlorine a greenish-yellow gas, bromine a red-brown liquid, iodine a grey-black solid** (sublimes to violet vapour): melting and boiling points increase down the group; oxidising agents, reactivity decreases down; a **more reactive halogen displaces a less reactive one** from its salts (\(\mathrm{Cl_{2} + 2KBr \longrightarrow 2KCl + Br_{2}}\)).
- **Group VIII/0 (noble gases):** full outer shells (duplet for helium, octet for the rest), so they are **unreactive (inert)** and **monatomic**; used in balloons (He), advertising lights (Ne), electric bulbs (Ar), lasers and photography (Kr, Xe).
- **Transition metals:** variable oxidation states, coloured compounds, catalysts, form complex ions (see Tin and transition metals).

## Common traps
- **Modern table: by atomic number** (Mendeleev used atomic mass).
- **Period = number of shells; group = number of valence electrons.**
- **Across a period:** size ↓, ionisation energy ↑, electronegativity ↑, metallic character ↓.
- **Down a group:** size ↑, ionisation energy ↓, electronegativity ↓, metallic character ↑.
- **Fluorine** is the most electronegative and the most reactive non-metal; **caesium/francium** the most electropositive metals.
- Period 3 oxides: **basic (Na, Mg) → amphoteric (Al) → acidic (Si to Cl)**.
- Halogens: **reactivity decreases down** the group; alkali metals: **reactivity increases down**.
- **Diagonal relationship:** Li–Mg, Be–Al, B–Si.

## Quick revision
- Mendeleev (atomic mass, gaps); modern law (atomic number).
- Periods (shells), groups (valence electrons), s/p/d/f blocks; metals, non-metals, metalloids.
- Trends: atomic radius, ionisation energy, electron affinity, electronegativity, metallic character, reactivity.
- Period 3: oxides basic → amphoteric → acidic; melting point peaks at Si.
- Group I, II, VII, noble gases.

=== Easy ways to remember ===
## In one minute
- Rows = **periods** (count the shells); columns = **groups** (count the outer electrons).
- Going **right**: atoms **shrink** and **grab** electrons more. Going **down**: atoms **grow** and **let go** more easily.
- Metals get **more** reactive going down; halogens get **less** reactive going down.

=== Step: How the table is built ===
## Building the table 🧠 "Period = Plates of shells, Group = Gang of outer electrons"
- Mendeleev: by atomic **mass**, left gaps; modern: by atomic **number** (Moseley).
- Na (2, 8, 1): **period 3**, **group I**. Cl (2, 8, 7): period 3, group VII.
- Group I alkali metals, II alkaline-earth metals, VII halogens, 0 noble gases; d-block transition metals.
- Metalloids (B, Si, Ge, As) on the staircase. Diagonal pairs: Li–Mg, Be–Al, B–Si.

=== Step: Trends across and down ===
## Trends 🧠 "Right = Ready to grab (small, electronegative); Down = Ditch electrons (big, metallic)"
- **Across →:** radius ↓, ionisation energy ↑, electronegativity ↑, metallic character ↓.
- **Down ↓:** radius ↑, ionisation energy ↓, electronegativity ↓, metallic character ↑.
- **Fluorine** = most electronegative. Noble gases = highest ionisation energy.
- Big jump in successive ionisation energies = a new shell: tells you the group.

=== Step: Period 3 and the groups ===
## Families 🧠 "Basic, Both, Acid: Na Mg | Al | Si P S Cl"
- Period 3 oxides: **basic** (Na₂O, MgO) → **amphoteric** (Al₂O₃) → **acidic** (SiO₂ to Cl₂O₇).
- **Alkali metals:** soft, float, stored in kerosene, react with water → alkali + H₂; more reactive going **down**.
- **Halogens:** F₂ yellow gas, Cl₂ green-yellow gas, Br₂ red-brown liquid, I₂ black solid; less reactive going **down**; Cl₂ displaces Br₂ and I₂.
- **Noble gases:** full shells, inert, monatomic.

## Quick summary
- Atomic-number order; periods = shells; groups = valence electrons.
- Across: smaller, more electronegative; down: bigger, more metallic.
- Period 3 oxides basic → amphoteric → acidic.
- Group I, II, VII and noble-gas properties.

## Quick revision: memory hooks
- 🧠 **"Across: things get Tighter"** — radius falls; ionisation energy and electronegativity rise.
- 🧠 **"Down: things get Bigger and looser"** — radius and metallic character rise.
- 🧠 **"Fluorine is the Fiercest"** (most electronegative, most reactive halogen).
- 🧠 **"Positive ions Pinch, Negative ions swell."**
- 🧠 **"Bottom-left is most metallic; top-right is most non-metallic."**
- 🧠 **Metalloids:** "**B**ig **Si**ster **Ge**ts **As**hes and **S**o**b**s **Te**rribly" → B, Si, Ge, As, Sb, Te (Sb is antimony, from its Latin name *stibium*).
"""

N['Chemical bonding'] = r"""
## Why atoms bond
- Atoms combine to achieve a **stable electronic configuration**, usually a full outer shell of **8 electrons (octet)** or **2 electrons (duplet**, for H, Li, Be) like the noble gases, by **losing, gaining or sharing** electrons. Bonding lowers the energy of the system.

## Electrovalent (ionic) bonding
- Formed by the **transfer of electrons** from a **metal** (which loses electrons to form a **cation**) to a **non-metal** (which gains electrons to form an **anion**); the oppositely charged ions are held by strong **electrostatic attraction**.
- Example: **Na (2, 8, 1) + Cl (2, 8, 7) → Na⁺ (2, 8) + Cl⁻ (2, 8, 8)** → NaCl. Mg (2, 8, 2) gives two electrons to O (2, 6) → Mg²⁺O²⁻. \(\mathrm{Ca + 2Cl \longrightarrow CaCl_{2}}\).
- Favoured by: a metal with **low ionisation energy** and a non-metal with **high electron affinity** (large electronegativity difference, usually above about 1.7–2.0).
- **Properties of ionic compounds:** crystalline solids with a **giant ionic lattice** (NaCl: each Na⁺ surrounded by 6 Cl⁻); **high melting and boiling points**; usually **soluble in water** (polar solvents) but **insoluble in organic solvents** (benzene, kerosene); **conduct electricity when molten or in solution** (ions are free to move) but **not when solid**; hard and brittle.

## Covalent bonding
- Formed by **sharing pairs of electrons** between atoms, usually **non-metals**. Each shared pair is one covalent bond.
  - **Single bond** (one shared pair): H–H, Cl–Cl, H–Cl, C–H in CH₄ (4 single bonds), H₂O (2), NH₃ (3).
  - **Double bond** (two shared pairs): O=O, C=O in CO₂ (O=C=O), C=C in ethene.
  - **Triple bond** (three shared pairs): N≡N, C≡C in ethyne, C≡O.
- **Lone pairs:** pairs of outer electrons not used in bonding (NH₃ has 1, H₂O has 2).
- **Properties of simple covalent (molecular) compounds:** gases, liquids or low-melting solids (**low melting and boiling points**: weak forces between molecules); usually **insoluble in water but soluble in organic solvents**; **do not conduct electricity** (no ions); e.g. CH₄, CO₂, H₂O, Cl₂, I₂, sugar, wax.
- **Giant covalent (macromolecular) structures:** **diamond, graphite, silicon(IV) oxide (sand, quartz), silicon**: atoms joined by covalent bonds in a huge network; **very high melting points**, hard (except graphite), insoluble; do not conduct (except **graphite**, which has free delocalised electrons).
- **Polar covalent bonds:** when atoms of **different electronegativity** share electrons, the shared pair is pulled towards the more electronegative atom, giving partial charges (δ+ and δ−): H^δ+–Cl^δ−, O–H in water. Molecules like H₂O, NH₃, HCl are **polar**; symmetrical molecules like CO₂, CH₄, CCl₄ are **non-polar** overall (the dipoles cancel). Bonds between identical atoms (H₂, Cl₂) are **non-polar**.

## Dative (coordinate) bonding
- A covalent bond in which **both shared electrons come from one atom** (the donor, which has a **lone pair**) to an atom or ion that needs a pair (the acceptor). Shown by an arrow (→) from donor to acceptor.
- Examples: **ammonium ion**: \(\mathrm{NH_{3} + H^{ + } \longrightarrow NH_{4}^{ + }}\) (N donates its lone pair to H⁺); **hydroxonium (oxonium) ion**: \(\mathrm{H_{2}O + H^{ + } \longrightarrow H_{3}O^{ + }}\); **carbon(II) oxide** (C≡O, one bond dative); **complex ions** such as [Cu(NH₃)₄]²⁺ and [Fe(CN)₆]³⁻; ammonia with boron trifluoride (\(\mathrm{H_{3}N \longrightarrow BF_{3}}\)); Al₂Cl₆.
- Once formed, a dative bond is identical to an ordinary covalent bond (all four N–H bonds in NH₄⁺ are the same).

## Metallic bonding
- Metal atoms lose their valence electrons into a **"sea" of delocalised (mobile) electrons**; the **positive metal ions** are held in a lattice by attraction to this electron sea.
- Explains metallic properties: **good conductors of electricity and heat** (mobile electrons), **malleable and ductile** (layers of ions can slide without breaking the bond), **lustrous**, generally **high melting points** and high densities. Bond strength increases with more valence electrons and smaller ions (Mg is harder than Na; Al higher melting than Mg).

## Intermolecular forces
- **Hydrogen bonding:** a strong attraction between a **hydrogen atom bonded to a very electronegative atom (F, O or N)** and a lone pair on another F, O or N atom of a neighbouring molecule. Found in **water, ammonia, hydrogen fluoride, alcohols, carboxylic acids, proteins and DNA**.
  - Effects: **unusually high boiling points** (water boils at 100 °C while H₂S, heavier, is a gas; HF boils higher than HCl; ethanol higher than methoxymethane); high solubility of alcohols and ammonia in water; **ice is less dense than water** (open hydrogen-bonded structure), so ice floats; high surface tension and viscosity.
- **Van der Waals forces (dispersion/London forces):** **weak** attractions between all molecules caused by temporary dipoles. They **increase with molecular size (mass/number of electrons)**: boiling points rise from F₂ to I₂, from He to Rn, and along the alkane series (methane gas → octane liquid → wax solid). Iodine and naphthalene crystals are held by them.
- **Dipole–dipole forces:** between polar molecules (HCl).
- **Order of strength:** **ionic ≈ covalent ≈ metallic bonds (strong) > hydrogen bonds > dipole–dipole > van der Waals forces (weakest).**

## Shapes of simple molecules (VSEPR theory)
- **Valence Shell Electron Pair Repulsion:** electron pairs around a central atom **repel one another and arrange themselves as far apart as possible**; **lone pairs repel more strongly** than bonding pairs, so they squeeze bond angles.

| Molecule | Bonding pairs | Lone pairs | Shape | Bond angle |
|---|---|---|---|---|
| BeCl₂, CO₂, C₂H₂ | 2 | 0 | **Linear** | 180° |
| BF₃, BCl₃, C₂H₄ (each C) | 3 | 0 | **Trigonal planar** | 120° |
| CH₄, CCl₄, NH₄⁺, SiH₄ | 4 | 0 | **Tetrahedral** | 109.5° (109°28′) |
| NH₃, PH₃, H₃O⁺ | 3 | 1 | **Pyramidal** (trigonal pyramidal) | 107° |
| H₂O, H₂S | 2 | 2 | **Bent (V-shaped, non-linear, angular)** | 104.5° |
| PCl₅ | 5 | 0 | Trigonal bipyramidal | 90°, 120° |
| SF₆ | 6 | 0 | Octahedral | 90° |

- **Hybridisation (in brief):** CH₄ carbon is **sp³** (tetrahedral); ethene carbon **sp²** (trigonal planar); ethyne carbon **sp** (linear).

## Common traps
- **Ionic = transfer** (metal + non-metal); **covalent = sharing** (non-metals); **dative = both electrons from one atom** (NH₄⁺, H₃O⁺, CO); **metallic = cations in a sea of electrons**.
- **Ionic compounds conduct only when molten or dissolved**, not as solids.
- **Graphite conducts** (delocalised electrons); diamond does not.
- **Hydrogen bonding needs H attached to F, O or N** → high boiling point of water, ice floats.
- **Van der Waals forces increase with molecular size.**
- **CH₄ tetrahedral 109.5°; NH₃ pyramidal 107°; H₂O bent 104.5°; CO₂ linear 180°; BF₃ trigonal planar 120°.**
- CO₂ has polar bonds but is a **non-polar molecule** (linear, dipoles cancel).

## Quick revision
- Octet/duplet rule.
- Ionic: transfer, giant lattice, high m.p., conducts molten/aqueous.
- Covalent: sharing; single, double, triple; polar and non-polar; simple molecular vs giant covalent.
- Dative: donor lone pair (NH₄⁺, H₃O⁺, complexes).
- Metallic: electron sea → conductivity, malleability.
- Hydrogen bonds (F, O, N), van der Waals (size), dipole forces.
- Shapes: linear, trigonal planar, tetrahedral, pyramidal, bent.

=== Easy ways to remember ===
## In one minute
- Atoms bond to get a **full outer shell like the noble gases**.
- **Metal + non-metal = give and take (ionic); non-metal + non-metal = share (covalent); metal + metal = electron sea (metallic).**
- Shapes: **2 pairs line, 3 flat triangle, 4 tetrahedron**; each lone pair **squeezes** the angle: 109.5 → 107 → 104.5.

=== Step: Ionic bonds ===
## Ionic 🧠 "Metals Give, Non-metals Grab"
- Na gives 1 electron to Cl → Na⁺Cl⁻; Mg gives 2 to O → Mg²⁺O²⁻.
- Giant lattice, **high melting point**, dissolves in water, **conducts only when melted or dissolved**, brittle.
- Best between a metal with **low ionisation energy** (group I, II) and a non-metal with **high electron affinity** (group VI, VII): e.g. NaCl, MgO, CaCl₂, KBr.

=== Step: Covalent and dative bonds ===
## Sharing 🧠 "Covalent = sharing a plate; Dative = one friend brings both spoons"
- **Covalent:** shared pairs: single (H–H), double (O=O), triple (N≡N). Low melting point, no conduction, dissolve in organic solvents.
- **Giant covalent:** diamond, graphite, sand: very high melting points; **graphite conducts**.
- **Polar:** unequal sharing (H–Cl, H₂O). CO₂ and CH₄ are non-polar overall.
- **Dative:** both electrons from one atom: **NH₄⁺** (NH₃ + H⁺), **H₃O⁺**, **CO**, complex ions.

=== Step: Metallic bonds and forces between molecules ===
## Electron sea and weak forces 🧠 "FON makes H-bonds"
- **Metallic:** positive ions in a sea of moving electrons → conduct, bend, shine.
- **Hydrogen bond:** H on **F, O or N** → water boils at 100 °C, ice floats, ethanol dissolves in water.
- **Van der Waals:** weakest, grow with size (F₂ gas → I₂ solid).
- Strength: bonds > hydrogen bonds > van der Waals.

=== Step: Shapes of molecules ===
## Shapes 🧠 "Line, Flat, Tetra, Pyramid, Bent"
- **CO₂, BeCl₂:** linear, 180°.
- **BF₃:** trigonal planar, 120°.
- **CH₄:** tetrahedral, 109.5°.
- **NH₃** (1 lone pair): pyramidal, 107°.
- **H₂O** (2 lone pairs): bent, 104.5°.
- Lone pairs push harder than bonding pairs (VSEPR).

## Quick summary
- Ionic (transfer), covalent (sharing), dative (one-sided sharing), metallic (electron sea).
- Hydrogen bonds and van der Waals forces.
- VSEPR shapes and angles.

## Quick revision: memory hooks
- 🧠 **"Ionic = I give, Covalent = we share, Dative = one gives both."**
- 🧠 **"Metal + non-metal → ionic; non-metal + non-metal → covalent."**
- 🧠 **"N₂ and ethyne have three bonds."**
- 🧠 **Shapes: "Tetra 109, Pyramid 107, Bent 104, Linear 180."**
- 🧠 **"H-bonds need FON": H on F, O or N.**
- 🧠 **"sp³ single, sp² double, sp triple."**
"""

N['Radioactivity'] = r"""
## What radioactivity is
- **Radioactivity** is the **spontaneous disintegration (decay) of unstable atomic nuclei**, with the emission of radiation (alpha particles, beta particles and/or gamma rays) and energy. It was discovered by **Henri Becquerel (1896)** with uranium salts; **Marie and Pierre Curie** discovered **polonium and radium**.
- It is a **nuclear** process: it is **not affected by temperature, pressure, catalysts or chemical combination** (unlike chemical reactions, which involve only outer electrons).
- Nuclei are unstable when they have too many neutrons or protons (a high **neutron : proton ratio**) or are very heavy (Z above 83). Stable light nuclei have n : p ≈ 1; stability needs more neutrons as Z increases.

## Types and properties of radiation

| Property | Alpha (α) | Beta (β) | Gamma (γ) |
|---|---|---|---|
| Nature | Helium nucleus, ⁴₂He (2 protons + 2 neutrons) | Fast electron, ⁰₋₁e (from a neutron changing to a proton) | Electromagnetic wave (high-energy photon) |
| Charge | +2 | −1 | 0 |
| Mass | 4 (heavy) | about 1/1840 (very light) | 0 |
| Penetrating power | **Lowest**: stopped by a sheet of paper or a few cm of air | Medium: stopped by a few mm of **aluminium** | **Highest**: reduced only by thick **lead** or concrete |
| Ionising power | **Highest** | Medium | Lowest |
| Deflection in electric/magnetic field | Slightly, towards the negative plate | Strongly, towards the positive plate (opposite to α) | Not deflected |
| Speed | About 1/10 the speed of light | Up to 9/10 the speed of light | Speed of light |

## Detection of radiation
- **Geiger–Müller (G–M) counter** (most common), **cloud chamber** (Wilson: shows tracks: α thick and straight, β thin and wavy), **photographic plates/film** (film badges worn by workers), **scintillation counter** (zinc sulphide screen flashes), **spark counter**, **gold-leaf electroscope** (discharged by ionised air), bubble chamber.

## Radioactive decay and nuclear equations
- In nuclear equations, **mass numbers and atomic numbers must balance** on both sides.
- **Alpha decay:** the nucleus loses ⁴₂He: **mass number decreases by 4, atomic number decreases by 2** (the element moves 2 places back in the periodic table). E.g. ²³⁸₉₂U → ²³⁴₉₀Th + ⁴₂He; ²²⁶₈₈Ra → ²²²₈₆Rn + ⁴₂He.
- **Beta decay:** a neutron changes into a proton and an electron (¹₀n → ¹₁p + ⁰₋₁e), and the electron is emitted: **mass number unchanged, atomic number increases by 1** (one place forward). E.g. ²³⁴₉₀Th → ²³⁴₉₁Pa + ⁰₋₁e; ¹⁴₆C → ¹⁴₇N + ⁰₋₁e.
- **Gamma emission:** no change in mass or atomic number; the nucleus loses excess energy (usually follows α or β decay).
- **Counting decays:** if X decays to Y with change in A of ΔA and Z of ΔZ: **number of α particles = ΔA ÷ 4**; **number of β particles = 2 × (number of α) − ΔZ**. E.g. ²³⁸₉₂U → ²⁰⁶₈₂Pb: α = 32 ÷ 4 = 8; β = 2 × 8 − 10 = **6**.
- **Radioactive (decay) series:** a chain of successive decays ending in a stable isotope (the uranium-238 series ends at lead-206).

## Half-life
- **Half-life (t½):** the **time taken for half of the atoms (nuclei) of a radioactive sample to decay** (or for its activity to fall to half). It is constant for each isotope and unaffected by temperature, pressure or amount. Examples: polonium-214: 1.6 × 10⁻⁴ s; iodine-131: 8 days; cobalt-60: 5.3 years; carbon-14: 5730 years; radium-226: 1600 years; uranium-238: 4.5 × 10⁹ years.
- **Formula: remaining amount N = N₀ × (½)ⁿ**, where **n = number of half-lives = time elapsed ÷ half-life**. Fraction remaining = 1/2ⁿ; fraction decayed = 1 − 1/2ⁿ.
- **Examples:**
  - 64 g of an isotope with t½ = 5 days; after 20 days (4 half-lives): 64 → 32 → 16 → 8 → **4 g** remains; 60 g has decayed.
  - A sample falls from 80 counts/min to 10 counts/min in 15 hours: 80 → 40 → 20 → 10 is 3 half-lives → **t½ = 5 hours**.
  - Fraction left after 3 half-lives = 1/8; decayed = **7/8**.
- **Decay constant (λ):** **\(t\tfrac{1}{2} = 0.693 \div \lambda\)** (\(= \ln 2 \div \lambda\)); decay is first-order.

## Natural and artificial radioactivity
- **Natural radioactivity:** spontaneous decay of naturally occurring unstable nuclei (uranium, thorium, radium, polonium, radon, potassium-40, carbon-14).
- **Artificial (induced) radioactivity / transmutation:** making a stable nucleus radioactive or changing one element into another by **bombarding it with particles** (neutrons, protons, alpha particles, deuterons) in a nuclear reactor or accelerator.
  - **Rutherford (1919)**, the first artificial transmutation: ¹⁴₇N + ⁴₂He → ¹⁷₈O + ¹₁H.
  - **Chadwick** (discovery of the neutron): ⁹₄Be + ⁴₂He → ¹²₆C + ¹₀n.
  - **Irène Curie and Frédéric Joliot (1934):** the first artificial radioactive isotope: ²⁷₁₃Al + ⁴₂He → ³⁰₁₅P + ¹₀n.
  - Production of cobalt-60: ⁵⁹₂₇Co + ¹₀n → ⁶⁰₂₇Co.
- Particle symbols: neutron ¹₀n, proton ¹₁p (or ¹₁H), deuteron ²₁H, alpha ⁴₂He, beta ⁰₋₁e, positron ⁰₊₁e.

## Nuclear fission and fusion
- **Nuclear fission:** the **splitting of a heavy nucleus** (uranium-235, plutonium-239) into **two lighter nuclei of similar mass**, when bombarded by a **slow neutron**, releasing **2–3 neutrons** and a **huge amount of energy**.
  - Example: ²³⁵₉₂U + ¹₀n → ¹⁴¹₅₆Ba + ⁹²₃₆Kr + 3¹₀n + energy.
  - The released neutrons split more nuclei → a **chain reaction**: **controlled** in a **nuclear reactor** (control rods of **boron or cadmium** absorb excess neutrons; a **moderator** (graphite or heavy water) slows neutrons; coolant removes heat) to generate electricity; **uncontrolled** in an **atomic bomb**.
  - The minimum mass needed to sustain a chain reaction is the **critical mass**.
- **Nuclear fusion:** the **joining (combination) of two light nuclei** to form a heavier nucleus, releasing even **more energy per unit mass** than fission. Needs **extremely high temperatures (millions of °C)** to overcome repulsion between nuclei. Occurs in the **sun and stars** and in the **hydrogen bomb**. Example: ²₁H + ³₁H → ⁴₂He + ¹₀n + energy.
- The energy comes from the **mass defect** (loss of mass) converted to energy by **Einstein's equation E = mc²** (c = 3 × 10⁸ m/s).

| Fission | Fusion |
|---|---|
| Heavy nucleus splits | Light nuclei join |
| Started by slow neutrons | Needs very high temperature |
| Chain reaction possible | Occurs in the sun, H-bomb |
| Radioactive waste produced | Little radioactive waste |
| Used in nuclear power stations | Not yet controlled for power |

## Uses and dangers of radioactivity
- **Medicine:** **cobalt-60** (gamma rays) for **cancer treatment (radiotherapy)** and **sterilising** medical instruments; **iodine-131** to diagnose and treat **thyroid** problems; **tracers** (technetium-99m) to follow substances in the body.
- **Carbon-14 dating (radiocarbon dating):** estimating the age of once-living materials (wood, bones, fossils, cloth) from the fraction of C-14 left (t½ = 5730 years). **Uranium/potassium–argon dating** for rocks.
- **Industry:** thickness gauges (paper, metal sheets), detecting leaks in pipes, tracers in research, smoke detectors (americium-241), food preservation (killing microbes with gamma rays), nuclear power generation.
- **Agriculture:** phosphorus-32 tracers to study fertiliser uptake by plants; inducing mutations for new crop varieties; sterilising insect pests.
- **Dangers:** radiation **damages living cells** and genes, causing **burns, cancer (leukaemia), genetic mutations, sterility**, radiation sickness and death; radioactive waste and fallout pollute the environment for long periods (Chernobyl 1986, Fukushima 2011).
- **Safety:** shielding (lead, concrete), handling with tongs/remote control, storing in lead containers, film badges, limiting exposure time, keeping distance, safe disposal of waste.

## Common traps
- **Alpha:** helium nucleus, +2, **least penetrating (paper)**, most ionising; **A − 4, Z − 2**.
- **Beta:** electron, −1, stopped by aluminium; **A unchanged, Z + 1**.
- **Gamma:** EM wave, no charge, most penetrating (lead); no change in A or Z.
- **Half-life is not affected** by temperature, pressure or amount.
- **\(N = N_{0} (\tfrac{1}{2})^{n}\)**, n = time ÷ half-life.
- **Fission splits heavy nuclei (U-235, chain reaction); fusion joins light nuclei (sun, H-bomb).**
- **Control rods (boron/cadmium) absorb neutrons; moderator (graphite/heavy water) slows them.**
- **Co-60** for cancer; **I-131** for thyroid; **C-14** for dating.

## Quick revision
- Radioactivity: spontaneous nuclear decay (Becquerel, Curies); unaffected by physical conditions.
- α (He nucleus), β (electron), γ (EM wave): charges, penetration, ionisation, deflection.
- Detectors: G–M counter, cloud chamber, photographic film, scintillation counter.
- Nuclear equations balanced; α: A − 4, Z − 2; β: Z + 1.
- Half-life; \(N = N_{0}(\tfrac{1}{2})^{n}\); \(t\tfrac{1}{2} = 0.693/\lambda\).
- Natural vs artificial radioactivity; transmutation equations.
- Fission (U-235, chain reaction, reactors) vs fusion (sun); \(E = mc^{2}\).
- Uses (medicine, dating, industry, agriculture) and dangers.

=== Easy ways to remember ===
## In one minute
- Unstable nuclei **break down by themselves**, giving off **α, β or γ**.
- **α = big and slow** (stopped by paper), **β = small and fast** (stopped by aluminium), **γ = pure energy** (needs lead).
- Every half-life, **half is gone**: 64 → 32 → 16 → 8.

=== Step: Alpha, beta and gamma ===
## The three rays 🧠 "Paper, Aluminium, Lead" (α, β, γ)
- **α:** helium nucleus (+2, mass 4); stopped by **paper**; most ionising.
- **β:** fast electron (−1); stopped by **aluminium**.
- **γ:** electromagnetic wave (no charge, no mass); stopped only by thick **lead**; not bent by fields.
- In a field: α bends to −, β bends to + (more strongly), γ goes straight.
- Detect with a **Geiger–Müller counter**, cloud chamber, photographic film.

=== Step: Nuclear equations ===
## Balancing 🧠 "Alpha: minus 4, minus 2. Beta: plus 1 below"
- Top numbers (mass) and bottom numbers (charge) must balance on both sides.
- **α decay:** ²³⁸U → ²³⁴Th + ⁴He (A − 4, Z − 2).
- **β decay:** ²³⁴Th → ²³⁴Pa + ⁰₋₁e (A same, Z + 1).
- **γ:** no change in numbers.
- U-238 → Pb-206: **α = 32 ÷ 4 = 8; β = 2 × 8 − 10 = 6.**

=== Step: Half-life ===
## Half-life 🧠 "Halve it, and halve it again"
- **Half-life:** time for half the nuclei to decay; never changes with heat or pressure.
- **\(N = N_{0} \times (\tfrac{1}{2})^{n}\)**, n = time ÷ half-life.
- 64 g, t½ 5 days, after 20 days (4 half-lives) → **4 g** left.
- 80 → 10 counts in 15 h = 3 half-lives → t½ = **5 h**.
- **C-14 (t½ 5730 years)** dates old wood and bones.

=== Step: Fission, fusion and uses ===
## Splitting and joining 🧠 "Fission = Fracture, Fusion = Fuse"
- **Fission:** slow neutron splits **U-235** → two smaller nuclei + 2–3 neutrons + energy → **chain reaction**; reactors use **boron/cadmium control rods** and a **graphite/heavy water moderator**.
- **Fusion:** light nuclei (hydrogen isotopes) join → helium + energy; needs millions of degrees; powers the **sun** and H-bomb.
- Energy from lost mass: **\(E = mc^{2}\)**.
- **Uses:** Co-60 (cancer), I-131 (thyroid), C-14 (dating), tracers, gauges, sterilising food. **Dangers:** cancer, mutations, burns: shield with lead.

## Quick summary
- α, β, γ properties and detection.
- Nuclear equations: α (A − 4, Z − 2), β (Z + 1).
- Half-life: \(N = N_{0}(\tfrac{1}{2})^{n}\).
- Artificial transmutation; fission vs fusion; \(E = mc^{2}\); uses and dangers.

## Quick revision: memory hooks
- 🧠 **"Alpha Away 4 and 2; Beta Bumps Z by 1; Gamma Gives nothing."**
- 🧠 **"Top numbers add up, bottom numbers add up."**
- 🧠 **"Halve, halve, halve"**: (½)ⁿ.
- 🧠 **"Fusion Fuses light nuclei; Fission splits heavy."**
- 🧠 **"Cobalt checks welds and kills cancer; Carbon dates; Iodine for the thyroid."**
- 🧠 **"Geiger Goes click"** (detector).
"""
