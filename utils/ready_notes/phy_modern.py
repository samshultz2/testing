"""Physics notes: elementary modern physics, introductory electronics,
fibre optics and lasers."""

N = {}

N['Elementary modern physics'] = r"""
## Models of the atom
- **Dalton (1803):** atoms are tiny, **indivisible**, indestructible particles; atoms of the same element are identical. (Disproved by the discovery of electrons and radioactivity.)
- **J. J. Thomson (1897–1904): the "plum pudding" model:** the atom is a **sphere of positive charge** with **electrons embedded** in it (like raisins in a pudding), so that it is neutral overall.
- **Rutherford (1911): the nuclear model**, from the **alpha-particle scattering experiment** (Geiger and Marsden fired alpha particles at a **thin gold foil**):
  - **most alpha particles passed straight through** → the atom is **mostly empty space**;
  - **a few were deflected through large angles**, and a **very few (about 1 in 8000) bounced back** → the positive charge and almost all the mass are concentrated in a **tiny, dense, positively charged nucleus** at the centre;
  - **electrons revolve round the nucleus** (like planets round the sun).
  - **Weakness:** by classical physics, orbiting (accelerating) electrons should radiate energy continuously and **spiral into the nucleus** (the atom would be unstable), and the atom would emit a **continuous spectrum**, but atoms are stable and give **line spectra**.
- **Bohr (1913): the Bohr model** (for hydrogen):
  1. electrons move round the nucleus only in certain **allowed (stationary) orbits** (energy levels) **without radiating energy**;
  2. in these orbits, the **angular momentum is quantised**: mvr = nh/2π (n = 1, 2, 3, …);
  3. an electron **emits** a photon of radiation when it **jumps from a higher energy level (E₂) to a lower one (E₁)**, and **absorbs** one to jump up: **\(hf = E_{2} - E_{1}\)**.
  - This explains the **line spectra** of hydrogen. **Weakness:** it fails for atoms with many electrons and doesn't explain the relative intensities of lines (replaced by the **quantum mechanical / electron cloud model**, in which electrons are found in orbitals described by probabilities).

## Energy levels, excitation and spectra
- The electrons in an atom occupy definite **energy levels**; the **lowest** is the **ground state** (n = 1); higher ones are **excited states**. The energies are negative (bound); **E = 0** at n = ∞ (the electron is free). For hydrogen: **Eₙ = −13.6/n² eV** (E₁ = −13.6 eV, E₂ = −3.4 eV, E₃ = −1.51 eV).
- **Excitation:** raising an electron to a higher level (by heating, electrical discharge, collision, or absorbing a photon). **Ionisation:** removing the electron completely (to n = ∞); the **ionisation energy/potential** of hydrogen = **13.6 eV**.
- **Emission:** an excited electron falls back to a lower level, emitting a photon: **\(hf = E_{2} - E_{1}\) → \(\lambda = hc \div (E_{2} - E_{1})\)**.
  - **Worked example:** an electron in hydrogen falls from E = −3.4 eV to −13.6 eV: ΔE = 10.2 eV = 10.2 × 1.6 × 10⁻¹⁹ = 1.632 × 10⁻¹⁸ J; f = ΔE/h = 1.632 × 10⁻¹⁸ ÷ 6.63 × 10⁻³⁴ = **2.46 × 10¹⁵ Hz**; λ = c/f = **1.22 × 10⁻⁷ m** (ultraviolet: the Lyman series).
  - Example: a transition releasing 3.0 × 10⁻¹⁹ J: λ = 6.63 × 10⁻³⁴ × 3 × 10⁸ ÷ 3 × 10⁻¹⁹ = **6.63 × 10⁻⁷ m** (red light).
- **Spectra:**
  - **line (emission) spectra:** bright lines of definite wavelengths, from **excited gases/vapours** (each element has its own pattern: a "fingerprint" used to identify elements, e.g. in stars); hydrogen series: **Lyman (UV, to n = 1), Balmer (visible, to n = 2), Paschen (infrared, to n = 3)**;
  - **continuous spectra:** all wavelengths, from **hot solids, liquids and dense gases** (the filament of a lamp, the sun's surface);
  - **absorption spectra:** dark lines on a continuous background, where cool gas absorbs particular wavelengths (the **Fraunhofer lines** in the sun's spectrum);
  - **band spectra:** from molecules.
- **Franck–Hertz experiment** (1914): confirmed the existence of discrete energy levels (electrons colliding with mercury atoms lose energy only in fixed amounts of 4.9 eV).

## The photoelectric effect
- **Photoelectric effect:** the **emission of electrons from a metal surface when light (electromagnetic radiation) of a sufficiently high frequency falls on it**. The emitted electrons are **photoelectrons**. (Demonstration: ultraviolet light on a clean zinc plate on a negatively charged electroscope makes the leaf collapse; a positively charged one doesn't.)
- **Observations (which wave theory could not explain):**
  1. emission occurs only if the frequency of the light is **above a minimum value, the threshold frequency (f₀)**, which depends on the metal; below f₀, **no electrons are emitted however intense the light**;
  2. the **maximum kinetic energy** of the photoelectrons **increases with the frequency** of the light but is **independent of its intensity**;
  3. the **number of photoelectrons emitted per second (the photocurrent)** is **proportional to the intensity** of the light;
  4. emission is **instantaneous** (no time delay, even with weak light).
- **Einstein's explanation (1905, using Planck's quantum theory):** light consists of packets (**quanta**) of energy called **photons**, each with energy **\(E = hf\)** (h = **Planck's constant = 6.63 × 10⁻³⁴ J s**). A photon gives **all its energy to one electron**; part is used to free the electron from the surface (the **work function W₀ = hf₀**) and the rest becomes the electron's kinetic energy:
  - **Einstein's photoelectric equation: hf = W₀ + ½mv²max** → **½mv²max = hf − hf₀ = h(f − f₀)**.
  - Higher intensity → **more photons** → more electrons (not faster ones).
- **Stopping potential (V_s):** the reverse p.d. needed to stop the fastest photoelectrons: **eV_s = ½mv²max**. A graph of KEmax (or V_s) against f is a **straight line** with **slope = h** (or h/e), an intercept on the f-axis = **f₀**, and an intercept on the KE-axis = **−W₀**.
- **Worked examples:**
  - **energy of a photon** of wavelength 500 nm: E = hc/λ = 6.63 × 10⁻³⁴ × 3 × 10⁸ ÷ 5 × 10⁻⁷ = **3.98 × 10⁻¹⁹ J (≈ 2.49 eV)**;
  - a metal has a work function of 2.0 eV (3.2 × 10⁻¹⁹ J); its **threshold frequency** f₀ = W₀/h = 3.2 × 10⁻¹⁹ ÷ 6.63 × 10⁻³⁴ = **4.8 × 10¹⁴ Hz**; **threshold wavelength** λ₀ = c/f₀ = **6.2 × 10⁻⁷ m**;
  - light of frequency 1.0 × 10¹⁵ Hz on that metal: KEmax = 6.63 × 10⁻³⁴ × 10¹⁵ − 3.2 × 10⁻¹⁹ = 6.63 × 10⁻¹⁹ − 3.2 × 10⁻¹⁹ = **3.43 × 10⁻¹⁹ J**; stopping potential = 3.43 × 10⁻¹⁹/1.6 × 10⁻¹⁹ ≈ **2.1 V**.
- **Applications:** **photocells (photoemissive cells)** in **burglar alarms**, **automatic doors**, counting objects on conveyor belts, **sound tracks of films**, light meters in cameras, **solar cells** (photovoltaic), smoke detectors, street lights that switch on at dusk, television camera tubes, photomultipliers.
- **Wave–particle duality:** light behaves as **waves** (interference, diffraction) and as **particles** (photoelectric effect). **De Broglie** (1924): particles (e.g. electrons) also have wave properties, with wavelength **\(\lambda = h \div p = h \div (mv)\)** (electron diffraction confirms it; used in **electron microscopes**). E.g. an electron (m = 9.1 × 10⁻³¹ kg) moving at 10⁶ m/s: λ = 6.63 × 10⁻³⁴ ÷ 9.1 × 10⁻²⁵ = **7.3 × 10⁻¹⁰ m**.

## Wave–particle duality and the uncertainty principle
- **Light behaves as both a wave and a particle.** Interference and diffraction show it is a wave; the **photoelectric effect** shows it comes in particles (photons, E = hf).
- **Matter behaves as both too (de Broglie):** a particle of momentum p has a wavelength **\(\lambda = h/p = h/mv\)**. **Electron diffraction** by a crystal proves electrons behave as waves.
  - For a kinetic energy E: λ = h ÷ √(2mE). For an electron accelerated through V volts: \(E = eV\).
  - ⚡ An electron (9.1 × 10⁻³¹ kg) at 2.0 × 10⁶ m/s: λ = 6.6 × 10⁻³⁴ ÷ (9.1 × 10⁻³¹ × 2.0 × 10⁶) = **3.6 × 10⁻¹⁰ m**.
- **Heisenberg's uncertainty principle:** the position and momentum of a particle cannot both be known exactly at the same time: **Δx × Δp ≥ h/4π**. The same holds for energy and time: ΔE × Δt ≥ h/4π. These pairs are called **complementary variables**.
  - ⚡ Δx = 2.0 × 10⁻¹⁰ m → Δp ≥ 6.63 × 10⁻³⁴ ÷ (4π × 2.0 × 10⁻¹⁰) = **2.6 × 10⁻²⁵ kg m/s**.
- The more exactly you fix one, the less exactly you can know the other.

## Thermionic emission and X-rays
- **Thermionic emission:** the **emission of electrons from the surface of a heated metal** (e.g. a hot tungsten filament or an oxide-coated cathode). Heating gives the free electrons enough energy to escape. Used in the **cathode-ray tube (CRT)**, **X-ray tubes**, the thermionic diode and old radio valves, electron microscopes.
- **Cathode-ray oscilloscope (CRO):** an **electron gun** (heated cathode, control grid, accelerating anodes) produces a narrow beam of electrons that is deflected by **X-plates** (horizontal, with the time base) and **Y-plates** (vertical, the signal) onto a **fluorescent screen**; used to display waveforms, measure voltages and frequencies, in ECGs, radar.
- **X-rays** (discovered by **Röntgen**, 1895) are **electromagnetic waves of very short wavelength (about 10⁻¹² – 10⁻⁹ m)**, produced when **fast-moving electrons strike a metal target** of high melting point (tungsten).
  - **The X-ray tube:** a highly **evacuated** glass tube; a **heated filament (cathode)** emits electrons by thermionic emission; a **very high p.d.** (tens of kV, up to 100 kV or more) accelerates them to the **tungsten target** (anode), set in a **copper block** (to conduct away the great heat: about **99% of the electrons' energy becomes heat**, only ~1% X-rays); the anode may be cooled by oil or water, or rotated.
  - **Intensity (quantity)** of X-rays is controlled by the **filament current** (more electrons); **penetrating power (quality/hardness)** by the **accelerating voltage** (higher p.d. → higher-energy, shorter-wavelength, more penetrating "**hard**" X-rays; lower p.d. → "**soft**" X-rays).
  - The **maximum frequency** of X-rays: **eV = hf_max** → **λ_min = hc ÷ eV**. E.g. at 50 kV: λ_min = 6.63 × 10⁻³⁴ × 3 × 10⁸ ÷ (1.6 × 10⁻¹⁹ × 5 × 10⁴) = **2.5 × 10⁻¹¹ m**.
  - **Properties:** travel in straight lines at the speed of light; **not deflected** by electric or magnetic fields (no charge); highly **penetrating** (pass through flesh but are absorbed by bones and dense metals like lead); **ionise gases**; affect **photographic plates**; cause **fluorescence**; can be **diffracted by crystals**; **damage living cells** (can cause cancer).
  - **Uses:** **medical radiography** (photographing bones, detecting fractures, teeth, swallowed objects, lung disease), **radiotherapy** (destroying cancer cells), **CT scans**; **industry**: detecting flaws/cracks in metal castings and welds; **security**: checking luggage at airports; **crystallography** (studying crystal structures by X-ray diffraction); detecting forged paintings and art.
  - **Safety:** workers wear **lead aprons** and use **lead screens**; limit exposure time; film badges monitor doses; pregnant women avoid X-rays.

## Cathode rays
- **Cathode rays are streams of fast electrons** given off by the cathode of a discharge tube at low pressure, or by a hot filament (thermionic emission).
- Their properties: they travel in **straight lines** (they cast sharp shadows); they are **deflected by electric and magnetic fields** (towards the positive plate, which shows they are negative); they carry **momentum and energy** (they can turn a small paddle wheel and heat the target); they make some substances **fluoresce**; and they **produce X-rays** when they hit a hard metal target.
- J. J. Thomson measured their charge-to-mass ratio (e/m) and showed they were the same particles from every metal: the **electron**.

## Radioactivity
- **Radioactivity (radioactive decay)** is the **spontaneous disintegration of the nuclei of unstable atoms**, with the emission of **alpha particles, beta particles and/or gamma rays** (discovered by **Henri Becquerel**, 1896, with uranium salts; studied by **Marie and Pierre Curie**, who discovered polonium and radium). It is a **random**, spontaneous **nuclear** process, **not affected** by physical or chemical conditions (temperature, pressure, chemical combination).
- **Natural radioactivity:** occurs naturally in heavy elements (uranium, thorium, radium, polonium, radon). **Artificial (induced) radioactivity:** produced by bombarding stable nuclei with particles (neutrons, alpha particles) in reactors or accelerators (e.g. cobalt-60, iodine-131, phosphorus-32).
- **Structure of the nucleus:** **protons** (charge +e) and **neutrons** (uncharged), together called **nucleons**. Notation ᴬ_Z X: **Z = atomic (proton) number**, **A = mass (nucleon) number = protons + neutrons**; number of neutrons N = A − Z. E.g. ²³⁸₉₂U has 92 protons and **146 neutrons**.
- **Isotopes:** atoms of the **same element** with the **same atomic number** but **different mass numbers** (different numbers of neutrons): e.g. ¹H, ²H (deuterium), ³H (tritium); ¹²C and ¹⁴C; ²³⁵U and ²³⁸U. They have the same chemical properties. **Radioisotopes** are radioactive isotopes.

## Alpha, beta and gamma radiations

| Property | Alpha (α) | Beta (β) | Gamma (γ) |
|---|---|---|---|
| Nature | **Helium nuclei** (⁴₂He): 2 protons + 2 neutrons | **Fast electrons** (⁰₋₁e) from the nucleus | **Electromagnetic waves** (photons) of very short wavelength |
| Charge | **+2e** | **−e** | **None** |
| Mass | ~4 u (heavy) | ~1/1840 u (very light) | Zero |
| Speed | ~5–10% of c | Up to ~99% of c | **c** (3 × 10⁸ m/s) |
| Ionising power | **Strongest** | Moderate | **Weakest** |
| Penetrating power | **Least**: stopped by a **sheet of paper** or a few cm of air | Moderate: stopped by a few **mm of aluminium** | **Most**: reduced only by several cm of **lead** or metres of concrete |
| In electric/magnetic fields | Deflected (slightly; towards the negative plate) | Deflected (strongly; **opposite** to alpha, towards the positive plate) | **Not deflected** |

- **Detectors of radiation:** the **Geiger–Müller (G–M) tube** with a counter (ratemeter/scaler), the **cloud chamber** (Wilson: shows tracks: alpha gives thick straight tracks, beta thin twisted ones), the **spark counter**, the **gold-leaf electroscope**, **photographic film (film badges)**, **scintillation counters**, the bubble chamber, solid-state (semiconductor) detectors.
- **Background radiation:** low-level radiation always present, from **cosmic rays**, **radioactive rocks and soil** (granite), **radon gas**, building materials, food and drink (potassium-40, carbon-14), medical X-rays; it must be **subtracted** from readings in experiments.

## Radioactive decay equations and transformation
- In nuclear equations, the **mass numbers (A) and the atomic numbers (Z) are conserved** (the totals on both sides are equal).
- **Alpha decay:** the nucleus loses **2 protons and 2 neutrons**: **A decreases by 4, Z decreases by 2** (a new element two places **lower** in the periodic table):
  - ²³⁸₉₂U → ²³⁴₉₀Th + ⁴₂He; ²²⁶₈₈Ra → ²²²₈₆Rn + ⁴₂He.
- **Beta decay:** a **neutron changes into a proton and an electron** (¹₀n → ¹₁p + ⁰₋₁e); the electron is emitted: **A is unchanged, Z increases by 1** (a new element one place **higher**):
  - ²³⁴₉₀Th → ²³⁴₉₁Pa + ⁰₋₁e; ¹⁴₆C → ¹⁴₇N + ⁰₋₁e.
- **Gamma emission:** **no change in A or Z** (the nucleus just loses excess energy); it usually follows alpha or beta decay.
- **Worked examples:**
  - ²³⁸₉₂U decays by emitting **one alpha and two beta particles**: A = 238 − 4 = **234**; Z = 92 − 2 + 2 = **92** (an isotope of uranium: ²³⁴₉₂U);
  - a nucleus ²²⁸₉₀X emits **3 alpha and 2 beta** particles: A = 228 − 12 = **216**; Z = 90 − 6 + 2 = **86**;
  - **finding the numbers of α and β:** ²³²₉₀Th decays to ²⁰⁸₈₂Pb: the mass number falls by 24 → **6 alpha** particles (24/4); Z would fall by 12 (to 78) but it falls only by 8, so **4 beta** particles are emitted.

## Isotopes, isotones and isobars
- **Isotopes:** same proton number Z, different neutron number (e.g. ²³⁵U and ²³⁸U, ¹²C and ¹⁴C). Same chemistry, different mass.
- **Isotones:** same neutron number. **Isobars:** same nucleon (mass) number A.
- The nuclide ᴬ_Z X has Z protons, (A − Z) neutrons and, as a neutral atom, Z electrons. ⚡ WAEC 2004: 28 electrons and 30 neutrons → **⁵⁸₂₈X**.

## Half-life and the decay law
- Radioactive decay is **random**: the rate of decay (activity) is proportional to the number of undecayed nuclei N: **dN/dt = −λN**, where **λ = the decay constant** (the probability per second that a nucleus decays). This gives the **exponential decay law: \(N = N_{0}e^(-\lambda t)\)**.
- **Half-life (T½):** the **time taken for half the radioactive nuclei in a sample to decay** (or for the **activity to fall to half** its initial value). It is constant for a given isotope, from fractions of a second (polonium-214: 1.6 × 10⁻⁴ s) to billions of years (uranium-238: 4.5 × 10⁹ years; carbon-14: **5730 years**; radium-226: 1600 years; iodine-131: 8 days; cobalt-60: 5.3 years).
- **Relation: \(T\tfrac{1}{2} = \ln 2 \div \lambda = 0.693 \div \lambda\).**
- **After n half-lives, the amount left = N₀ × (½)ⁿ**, where n = t ÷ T½.
- **Worked examples:**
  - a radioactive substance has a half-life of 10 days. What fraction remains after 40 days? n = 4 → (½)⁴ = **1/16**; fraction decayed = **15/16**;
  - **80 g** of a substance with a half-life of 5 years: after 15 years (3 half-lives): 80 → 40 → 20 → **10 g** left (70 g decayed);
  - the activity of a source falls from 800 counts/min to 100 counts/min in 24 hours: 800 → 400 → 200 → 100 is **3 half-lives** in 24 h → **T½ = 8 hours**;
  - the decay constant of a substance with T½ = 1386 s: λ = 0.693/1386 = **5 × 10⁻⁴ s⁻¹**;
  - **carbon dating:** a piece of wood has a ¹⁴C activity that is 1/4 of that of living wood: 2 half-lives → age = 2 × 5730 = **11 460 years**.
- **Half-life from a graph:** plot activity (or N) against time (an exponential decay curve); read the time for the value to fall from any value to half of it (e.g. 400 to 200).

## Uses and dangers of radioactivity
- **Uses (applications) of radioisotopes:**
  - **medicine:** **radiotherapy** (destroying cancer cells with **gamma rays from cobalt-60**), **tracers** (iodine-131 to study the thyroid gland; technetium-99m for scans), **sterilising** surgical instruments, syringes and dressings with gamma rays;
  - **agriculture:** **tracers** (phosphorus-32) to study how plants take up fertilisers; **sterilising insects** (pest control); inducing **mutations** for improved crop varieties; **preserving food** (irradiating kills bacteria);
  - **industry:** **thickness gauges** (beta sources monitor the thickness of paper, plastic and metal sheets), **detecting leaks** in underground pipes (tracers), **detecting flaws** in welds (gamma radiography), **smoke detectors** (americium-241, an alpha source), luminous dials;
  - **dating:** **radiocarbon (carbon-14) dating** of once-living materials (wood, bones, cloth) up to about 50 000 years; **uranium–lead and potassium–argon dating** of rocks (the age of the earth);
  - **power generation:** nuclear reactors; **nuclear batteries** for pacemakers and space probes.
- **Dangers (health hazards):** radiation **ionises** atoms in living cells, causing **burns**, **radiation sickness** (nausea, hair loss), **damage to cells and DNA**, **cancer** (leukaemia, skin cancer), **genetic mutations** (birth defects in offspring), **sterility**, and death in large doses. **Alpha** sources are most dangerous **inside the body** (inhaled or swallowed); **gamma** is most dangerous **outside** (penetrates the body).
- **Safety precautions:** **handle sources with long tongs** (never with bare hands); **store them in thick lead containers**; **keep a safe distance**; minimise exposure time; wear **protective clothing** and **film badges** (to monitor doses); use **remote handling** and lead or concrete shielding; never eat, drink or smoke in radioactive areas; label with the radiation hazard symbol; dispose of radioactive waste safely (buried deep in sealed containers).

## Nuclear reactions: fission and fusion
- **Mass defect and binding energy:** the mass of a nucleus is **less than the sum of the masses** of its separate protons and neutrons; the difference is the **mass defect (Δm)**. It is converted into the **binding energy** (the energy needed to split the nucleus into its nucleons) according to **Einstein's mass–energy equation: \(E = mc^{2} (\Delta E = \Delta m c^{2})\)**. **1 u (atomic mass unit) = 1.66 × 10⁻²⁷ kg ≡ 931 MeV.**
  - Example: a mass defect of 0.03 u releases 0.03 × 931 = **27.9 MeV**; a loss of 1 g of mass releases 10⁻³ × (3 × 10⁸)² = **9 × 10¹³ J**.
- **Nuclear fission:** the **splitting of a heavy nucleus** (e.g. **uranium-235**, plutonium-239) **into two lighter nuclei of roughly equal mass**, when struck by a **slow (thermal) neutron**, with the release of **2–3 neutrons** and a large amount of **energy** (about 200 MeV per fission): ²³⁵₉₂U + ¹₀n → ¹⁴¹₅₆Ba + ⁹²₃₆Kr + 3¹₀n + energy.
  - **Chain reaction:** the neutrons released cause further fissions, so the reaction becomes self-sustaining. **Controlled** in a **nuclear reactor** (power stations); **uncontrolled** in an **atomic bomb**. A minimum mass (**critical mass**) of fissile material is needed.
  - **Nuclear reactor:** **fuel rods** (enriched uranium); a **moderator** (graphite or heavy water, D₂O, or water) **slows down the neutrons** so that they cause fission more easily; **control rods** (**boron or cadmium**, which **absorb neutrons**) are raised or lowered to control the rate of the reaction; a **coolant** (water, CO₂ gas, liquid sodium) carries the heat to a heat exchanger to make **steam** which drives **turbines** and **generators**; a thick **concrete shield** protects workers from radiation.
  - **Advantages of nuclear power:** a huge amount of energy from little fuel; no greenhouse gases or smoke. **Disadvantages:** radioactive waste (with long half-lives) is hard to dispose of; risk of accidents (Chernobyl 1986, Fukushima 2011); expensive; the risk of weapons proliferation.
- **Nuclear fusion:** the **joining (fusing) of two light nuclei** (e.g. isotopes of hydrogen: deuterium and tritium) **to form a heavier nucleus**, with the release of a great amount of energy: ²₁H + ³₁H → ⁴₂He + ¹₀n + 17.6 MeV.
  - It needs **extremely high temperatures** (millions of degrees, ~10⁸ K) and pressures to overcome the repulsion between the nuclei (thermonuclear reactions).
  - It is the **source of the energy of the sun and stars**, and of the **hydrogen bomb**. Controlled fusion (tokamaks, e.g. ITER) is still being developed; it would give cleaner energy (little radioactive waste) from abundant fuel (deuterium from sea water).
- **Fission vs fusion:** fission **splits heavy** nuclei (used in reactors today; produces radioactive waste); fusion **joins light** nuclei (stars; needs very high temperatures; releases more energy per unit mass).

## Common traps
- **Rutherford: most alphas pass through (empty space), a few bounce back (small dense positive nucleus).**
- **Bohr: \(hf = E_{2} - E_{1}\)**; line spectra come from excited gases.
- **Photoelectric effect: frequency (not intensity) must exceed f₀; KEmax = hf − W₀; intensity changes the number of electrons, not their energy.**
- **\(E = hf = hc/\lambda\); h = 6.63 × 10⁻³⁴ J s; 1 eV = 1.6 × 10⁻¹⁹ J.**
- **X-rays: hot filament + high voltage + tungsten target; filament current controls intensity, voltage controls penetration.**
- **Alpha: helium nucleus, stopped by paper, most ionising. Beta: electron, stopped by aluminium. Gamma: e.m. wave, needs lead, not deflected.**
- **Alpha decay: A − 4, Z − 2. Beta decay: A same, Z + 1. Gamma: no change.**
- **Fraction left = (½)ⁿ, n = t/T½; \(T\tfrac{1}{2} = 0.693/\lambda\).**
- **Fission splits heavy nuclei (reactors, moderators slow neutrons, control rods absorb them); fusion joins light nuclei (sun).**
- **\(E = mc^{2}\); \(1 u = 931 MeV\).**

## Quick revision
- Models of the atom: Dalton, Thomson, Rutherford (alpha scattering), Bohr, electron cloud.
- Energy levels, excitation, ionisation; \(hf = E_{2} - E_{1}\); line, continuous and absorption spectra.
- Photoelectric effect: observations, Einstein's equation, work function, threshold, stopping potential, uses; wave–particle duality.
- Thermionic emission; CRO; X-rays: production, control, properties, uses and safety.
- Radioactivity: nucleus, isotopes, α, β, γ properties, detectors, background radiation.
- Decay equations; half-life and decay constant; calculations; carbon dating.
- Uses and dangers of radioactivity; safety.
- Mass defect and binding energy (E = mc²); fission, chain reaction, reactors; fusion.

=== Easy ways to remember ===
## In one minute
- **Photon energy E = hf; electrons fly out only above the threshold frequency.**
- **Alpha (paper) < Beta (aluminium) < Gamma (lead) in penetration.**
- **Half-life: halve it n times; fission splits, fusion fuses.**

=== Step: Atoms and spectra ===
## Atomic models 🧠 "Dalton's ball, Thomson's pudding, Rutherford's nucleus, Bohr's orbits"
- **Rutherford's gold foil:** most alphas pass (empty space), a few bounce back (tiny dense + nucleus).
- **Bohr:** fixed energy levels; **\(hf = E_{2} - E_{1}\)**.
- Hydrogen −3.4 → −13.6 eV: **10.2 eV**, λ = **1.22 × 10⁻⁷ m** (UV).
- **Line spectra** from excited gases (fingerprints); continuous from hot solids; absorption = dark lines.

=== Step: Photoelectric effect and X-rays ===
## Photons 🧠 "Frequency frees, Intensity increases the number"
- **hf = W₀ + ½mv²max**; **\(W_{0} = hf_{0}\)**.
- W₀ = 2 eV → **f₀ = 4.8 × 10¹⁴ Hz**; with 10¹⁵ Hz light, KEmax = **3.43 × 10⁻¹⁹ J**.
- Brighter light → **more** electrons, not faster ones. Uses: **photocells**, solar cells, burglar alarms.
- **X-rays:** hot filament (intensity) + high voltage (penetration) + **tungsten target**; λ_min = hc/eV.

=== Step: Radioactivity and decay ===
## Radiations 🧠 "Alpha = A big Helium; Beta = Baby electron; Gamma = Ghost wave"
- **α:** ⁴₂He, +2, stopped by **paper**, most ionising; **β:** electron, stopped by **aluminium**; **γ:** e.m. wave, needs **lead**, undeflected.
- **α decay: A − 4, Z − 2; β decay: A same, Z + 1; γ: no change.**
- U-238 losing 1α + 2β → **²³⁴₉₂U**; Th-232 → Pb-208 = **6α + 4β**.
- Detectors: **G–M tube**, cloud chamber, film badges.

=== Step: Half-life ===
## Half-life 🧠 "Halve, halve, halve: count the halvings"
- **Remaining = N₀(½)ⁿ**, n = t/T½; **\(T\tfrac{1}{2} = 0.693/\lambda\)**.
- 10-day half-life, 40 days → **1/16** left.
- 800 → 100 counts in 24 h → 3 half-lives → **T½ = 8 h**.
- **Carbon dating:** 1/4 activity → 2 × 5730 = **11 460 years**.
- ⚡ **Count the halvings:** 64 g → 2 g is 64 → 32 → 16 → 8 → 4 → 2, five halvings; in 24 days → T½ = **4.8 days**.
- ⚡ **"How much has decayed?"** 1 kg, T½ = 6 h, 24 h later: ¹⁄₁₆ kg is left, so **¹⁵⁄₁₆ kg (0.94 kg)** has decayed.
- **Decay constant λ = 0.693 ÷ T½.** ⚡ λ = 0.231 s⁻¹ → T½ = **3 s**.
- **Watch out:** read whether the question asks for the amount **left** or the amount **decayed**.

=== Step: Uses, dangers and nuclear energy ===
## Nuclear energy 🧠 "Fission = Fracture heavy; Fusion = Fuse light"
- **Uses:** cobalt-60 radiotherapy, tracers (I-131, P-32), thickness gauges, smoke detectors, dating, sterilising.
- **Safety:** tongs, **lead containers**, distance, film badges.
- **\(E = mc^{2}\)**, 1 u = **931 MeV**; mass defect → binding energy.
- **Reactor:** fuel rods, **moderator** (slows neutrons), **control rods** (boron/cadmium absorb neutrons), coolant. **Fusion** powers the sun.

## Quick summary
- Atomic models and energy levels.
- Photoelectric effect, thermionic emission and X-rays.
- Radioactivity: radiations, decay equations, half-life.
- Uses and dangers; fission and fusion.

## Quick revision: memory hooks
- 🧠 **"PAL stops them": Paper stops α, Aluminium stops β, Lead slows γ.**
- 🧠 **"Big bully, short reach":** α ionises most and penetrates least; γ ionises least and penetrates most. Ionising order: γ < β < α.
- 🧠 **"No charge, no bend":** γ-rays (and neutrons, X-rays) are not deflected by electric or magnetic fields; α bends a little (heavy, +), β bends a lot the other way (light, −).
- 🧠 **"Alpha takes 4 off the top and 2 off the bottom; Beta adds 1 to the bottom."**
- 🧠 **"isotoPes share Protons, isotoNes share Neutrons, isobArs share A."**
- 🧠 **"Colour decides IF, brightness decides HOW MANY":** frequency decides whether electrons come out (and their energy); intensity decides how many.
- 🧠 **"Fission = Fracture a heavy nucleus; Fusion = Fuse light ones"** (the sun runs on fusion).
- 🧠 **Reactor: "the Moderator Mellows, the Control rods Catch":** graphite or heavy water slows neutrons; boron or cadmium rods absorb them.
- 🧠 **Discoverers: "Thomson's Tiny electron, Rutherford's dense nucleus, Chadwick's Chargeless neutron."**
- 🧠 **"Gamma from the Guts, X from eXternal electrons":** same kind of wave; γ comes from the nucleus, X-rays from electrons hitting a target.
- 🧠 **Duality: "Diffraction proves the Wave, Photoelectric proves the Particle."**
- 🧠 **Rutherford: "Most went through (empty space), a few bounced back (a tiny, dense, positive nucleus)."**

## Quick revision: relationships
- **\(T\tfrac{1}{2} = 0.693 \div \lambda\)**; left = N₀(½)ⁿ, n = t ÷ T½.
- **\(E = hf = hc \div \lambda\)**; E (eV) ≈ 1240 ÷ λ (nm).
- **KEmax = hf − W₀; \(W_{0} = hf_{0}\); eV₀ = KEmax.**
- **\(\Delta E = hf\)** between energy levels; hydrogen Eₙ = −13.6/n² eV.
- **\(E = mc^{2}\)**; \(1 u = 931 MeV\).
- **\(\lambda = h/mv\)**; Δx Δp ≥ h/4π.
"""

N['Introductory electronics'] = r"""
## Conductors, insulators and semiconductors
- **Conductors** (metals: copper, silver, aluminium) have **many free electrons** and a **very low resistivity**; their resistance **increases** with temperature.
- **Insulators** (glass, rubber, plastic, wood) have **almost no free electrons** and a very high resistivity.
- **Semiconductors** (**silicon, germanium**, gallium arsenide) have a resistivity **between** those of conductors and insulators. Their **resistance decreases as the temperature rises** (more electrons gain enough energy to break free from bonds), and also when light falls on them. At absolute zero, a pure semiconductor is an insulator.
- **Band theory (simple):** electrons occupy energy **bands**: the **valence band** (bound electrons) and the **conduction band** (free electrons), separated by a **forbidden energy gap**. In **conductors**, the bands **overlap** (no gap); in **insulators**, the gap is **large** (several eV); in **semiconductors**, the gap is **small** (about 1.1 eV for silicon, 0.7 eV for germanium), so some electrons can be excited across it by heat or light.

## Intrinsic and extrinsic semiconductors
- **Intrinsic semiconductors:** **pure** silicon or germanium. Each atom has **4 valence electrons**, forming **covalent bonds** with 4 neighbours in a crystal lattice. When heated, some bonds break: a freed electron leaves behind a **hole** (a vacancy that behaves as a **positive charge**). Conduction is by **equal numbers of electrons and holes** (electron–hole pairs). The conductivity is low and depends strongly on temperature.
- **Doping:** adding a **tiny controlled amount of an impurity** to a pure semiconductor to increase its conductivity, giving an **extrinsic semiconductor**:
  - **n-type semiconductor:** doped with a **pentavalent** impurity (**5 valence electrons**: **phosphorus, arsenic, antimony**), called a **donor** impurity: 4 electrons bond, and the **5th is free**. The **majority charge carriers are electrons** (negative: "n"); holes are the minority carriers.
  - **p-type semiconductor:** doped with a **trivalent** impurity (**3 valence electrons**: **boron, aluminium, gallium, indium**), called an **acceptor** impurity: one bond is incomplete, leaving a **hole**. The **majority charge carriers are holes** (positive: "p"); electrons are the minority carriers.
  - (Both n-type and p-type materials are **electrically neutral** overall.)

## The p–n junction diode
- A **p–n junction** is formed when a p-type and an n-type semiconductor are joined in one crystal. Near the junction, **electrons diffuse from n to p and holes from p to n**, recombining and leaving a thin region with **no free charge carriers**: the **depletion layer**, across which there is a **potential barrier (junction voltage)** of about **0.6–0.7 V for silicon** (0.3 V for germanium).
- **Forward bias:** **p connected to the positive** terminal and **n to the negative**: the depletion layer **narrows**, the barrier is reduced, and a **large current flows** (low resistance), once the applied voltage exceeds about 0.6–0.7 V.
- **Reverse bias:** **p to negative, n to positive**: the depletion layer **widens**; only a **tiny leakage current** flows (very high resistance), due to minority carriers. If the reverse voltage is too large, **breakdown** occurs and a large current flows (this is used in **Zener diodes** as voltage regulators).
- **Characteristic curve (I–V graph):** in forward bias, almost no current until about 0.6 V, then a steep rise; in reverse bias, a very small current until breakdown. It is **non-ohmic**.
- **The diode conducts in one direction only** (it is a one-way valve for current). **Symbol:** an arrowhead (pointing in the direction of conventional current, from p (anode) to n (cathode)) against a bar.
- **Other diodes:** **light-emitting diodes (LEDs)** emit light when forward-biased (indicator lamps, displays, lighting; need a series resistor); **photodiodes** (light detectors, used reverse-biased); **Zener diodes** (voltage stabilisers); **solar cells** (p–n junctions converting light into electricity).

## Rectification
- **Rectification** is the **conversion of alternating current (a.c.) into direct current (d.c.)**, using diodes (rectifiers).
- **Half-wave rectification:** **one diode** in series with the a.c. supply and the load: the diode conducts only during the **positive half-cycles**; the negative halves are blocked, so the output is a series of **positive humps with gaps** (pulsating d.c.). Simple, but wasteful (half the input is lost) and very uneven.
- **Full-wave rectification:**
  - with **two diodes** and a **centre-tapped transformer**, or
  - with **four diodes in a bridge (bridge rectifier)**: during each half-cycle, two of the diodes conduct, so **current flows through the load in the same direction in both halves** of the cycle; the output is a series of positive humps **without gaps** (more efficient, smoother).
- **Smoothing:** a large **capacitor** (reservoir/smoothing capacitor) connected **in parallel with the load** charges up at the peaks and discharges through the load between them, filling in the gaps to give a **steadier d.c.** with a small **ripple**; a larger capacitor (or an inductor/choke filter, or a Zener regulator) gives smoother output.
- **Uses:** **power supplies (adapters/chargers)** for phones, laptops, radios and TVs; battery chargers; converting a.c. mains to d.c. for electronic equipment.

## The transistor
- A **bipolar junction transistor (BJT)** is a semiconductor device with **three layers** forming **two p–n junctions**: **n–p–n** or **p–n–p**. Its three terminals are the **emitter (E)**, the **base (B)** (a very **thin, lightly doped** middle layer), and the **collector (C)**. In the symbol, the arrow is on the emitter (pointing **out** for n–p–n, **in** for p–n–p).
- **Action (n–p–n):** the **base–emitter junction is forward-biased** (about 0.6–0.7 V) and the **collector–base junction is reverse-biased**. A **small base current (I_B)** controls a **much larger collector current (I_C)**: electrons from the emitter cross the thin base (few recombine) and are swept into the collector. **I_E = I_B + I_C**.
- **Current gain** (common emitter): **β (h_FE) = I_C ÷ I_B** (typically 50–500). E.g. I_B = 20 μA and I_C = 2 mA: β = **100**; I_E = 2.02 mA.
- **Uses of the transistor:**
  1. as an **amplifier** (a small changing input signal at the base produces a large changing output at the collector: in radios, microphones, hearing aids, audio systems);
  2. as an **electronic switch** (a small base current switches a large collector current on or off: in automatic switches, alarms, logic gates, computer memory and processors). **Transistor switching circuits:** with a **light-dependent resistor (LDR)** or a **thermistor** in a potential divider at the base, the transistor switches on a lamp, bell or relay **when it gets dark** (night lights) or **when the temperature rises** (fire alarms);
  3. in **oscillators** (producing a.c. signals), **logic circuits**, timers, voltage regulators.
- **Advantages over thermionic valves:** small and light, robust, no heater needed, low power and voltage, instant action, long life, cheap.
- **Integrated circuits (ICs, "chips"):** thousands to billions of transistors, resistors and capacitors made on a single tiny chip of silicon: computers, phones, calculators, digital watches.

## Other components and simple circuits
- **Resistors** (fixed and variable; colour code), **capacitors**, **inductors**, **transformers**.
- **Light-dependent resistor (LDR):** its resistance **decreases when light falls on it** (high in the dark, low in light).
- **Thermistor** (NTC): its resistance **decreases as the temperature rises**.
- **Potential divider:** two resistors in series across a supply; the output V_out = V_in × R₂ ÷ (R₁ + R₂). With an LDR or thermistor as one resistor, V_out changes with light or temperature (sensor circuits).
  - Example: 9 V across a 2 kΩ and a 1 kΩ resistor: V across 1 kΩ = 9 × 1/3 = **3 V**.
- **Logic gates (basic):** **AND** (output 1 only if all inputs are 1), **OR** (output 1 if any input is 1), **NOT** (inverter: output is the opposite of the input), **NAND** (NOT AND), **NOR** (NOT OR); described by **truth tables**; built from transistors; used in computers and control systems.

| A | B | AND | OR | NAND | NOR |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 |

## Common traps
- **Semiconductors: resistance falls as temperature rises** (opposite of metals); silicon and germanium have 4 valence electrons.
- **n-type: pentavalent donors (P, As, Sb), majority carriers electrons. p-type: trivalent acceptors (B, Al, Ga, In), majority carriers holes.**
- **A hole acts as a positive charge**; doped materials are still neutral overall.
- **Forward bias: p to +, n to −, conducts (above ~0.6 V for Si). Reverse bias: blocks (tiny current).**
- **Diode = one-way valve → rectification (a.c. to d.c.).**
- **Half-wave: 1 diode, gaps; full-wave: 2 diodes + centre tap or 4 in a bridge; capacitor in parallel smooths.**
- **Transistor: small base current controls a big collector current; β = I_C/I_B; I_E = I_B + I_C.**
- **Transistor uses: amplifier and switch.**
- **LDR: resistance falls in light; thermistor: falls when hot.**

## Quick revision
- Conductors, insulators and semiconductors; band theory and the energy gap.
- Intrinsic semiconductors (electrons and holes); doping; n-type and p-type.
- The p–n junction: depletion layer, forward and reverse bias, characteristic curve; LEDs, Zener, photodiodes, solar cells.
- Rectification: half-wave, full-wave (centre-tap and bridge), smoothing with a capacitor.
- The transistor: n–p–n and p–n–p, action, current gain; amplifier and switch; ICs.
- LDRs, thermistors, potential dividers; logic gates.

=== Easy ways to remember ===
## In one minute
- **Semiconductors get better at conducting when warm.**
- **n-type = negative carriers (5-electron donors); p-type = positive holes (3-electron acceptors).**
- **Diode = one-way street (rectifier); transistor = small current controls big current (amplifier, switch).**

=== Step: Semiconductors and doping ===
## Doping 🧠 "Phosphorus Pushes in an extra electron (n); Boron Borrows one (p)"
- Si and Ge: **4 valence electrons**; resistance **falls** when heated.
- Pure (intrinsic): equal **electrons and holes**.
- **n-type:** P, As, Sb (5 electrons, **donors**) → majority **electrons**.
- **p-type:** B, Al, Ga, In (3 electrons, **acceptors**) → majority **holes**.

=== Step: The diode and rectification ===
## Diodes 🧠 "P to Positive = Pass"
- **Depletion layer**, barrier ≈ **0.7 V** (Si).
- **Forward bias** (p to +): conducts; **reverse bias**: blocks.
- **Half-wave:** 1 diode → humps with gaps; **full-wave:** 4-diode **bridge** → humps without gaps.
- **Smoothing capacitor** in parallel → steadier d.c. LEDs, Zeners, photodiodes, solar cells.

=== Step: Transistors and sensors ===
## Transistor 🧠 "Base is the Boss: small base current, big collector current"
- **E, B, C**; thin lightly doped base; n–p–n or p–n–p.
- **β = I_C/I_B**: 20 μA → 2 mA gives **β = 100**; **I_E = I_B + I_C**.
- Uses: **amplifier** and **switch**; with an **LDR** (night light) or **thermistor** (fire alarm).
- Potential divider: 9 V on 2 kΩ + 1 kΩ → **3 V** across 1 kΩ; logic gates AND, OR, NOT.

## Quick summary
- Conductors, semiconductors and insulators.
- Intrinsic and extrinsic (n-type, p-type) semiconductors.
- The p–n diode and rectification.
- The transistor; LDRs, thermistors and logic gates.

## Quick revision: memory hooks
- 🧠 **"N-type: Number 5 brings Negative electrons (P, As, Sb). P-type: 3 brings Positive holes (B, Al, Ga)."**
- 🧠 **"Hot semiconductor, lower resistance."**
- 🧠 **"Forward is Free, Reverse is Resistance":** the depletion layer narrows forward, widens reverse.
- 🧠 **"Diode = one-way street = rectifier."**
- 🧠 **"Zener holds the voltage steady."**
- 🧠 **"Arrow Not Pointing iN" = NPN arrow points out.**
- 🧠 **"No base current, no collector current"** (switched off).
"""

N['Fibre optics and lasers'] = r"""
## Total internal reflection: the basis of fibre optics
- **Total internal reflection** happens when light travelling in an **optically denser medium** (e.g. glass) meets the boundary with a **less dense medium** (e.g. air or a cladding of lower refractive index) at an **angle of incidence greater than the critical angle (c)**: all the light is **reflected back** into the denser medium (no refraction).
- **Conditions:** (1) light must travel **from a denser to a less dense medium**; (2) the **angle of incidence must exceed the critical angle**.
- **Critical angle:** **\(\sin c = 1/n\)** (from glass/fibre to air), or **\(\sin c = n_{2}/n_{1}\)** (from a core of index n₁ to a cladding of index n₂ < n₁).
  - Example: glass with n = 1.5: \(\sin c = 1/1.5 = 0.667\) → **c ≈ 41.8°**.
  - Example: a fibre core of index 1.50 with cladding of index 1.45: \(\sin c = 1.45/1.50 = 0.967\) → **c ≈ 75.2°** (so rays must hit the boundary at more than 75° to stay in the core).

## Optical fibres
- An **optical fibre** is a **very thin, flexible strand of high-quality (very pure) glass or plastic** (about the thickness of a hair) that carries light along its length (even round bends) by **repeated total internal reflection**.
- **Structure:** a central **core** of **high refractive index**, surrounded by a **cladding** of **lower refractive index** (so that total internal reflection takes place at the core–cladding boundary and the core surface is protected from scratches and dirt), and an outer protective plastic **coating (jacket/buffer)**. Many fibres are bundled into a **cable**.
- **Types:** **step-index** (a sharp change of index at the core–cladding boundary), **graded-index** (the index decreases gradually outwards, reducing spreading of pulses), **multimode** (wide core: many ray paths) and **single-mode/monomode** (very thin core: one path; for long-distance, high-speed links).
- **Acceptance angle and numerical aperture:** only light entering the fibre end within a certain cone (the acceptance angle θ_a) is totally internally reflected: **n₀ sin θ_a = √(n₁² − n₂²)** (the numerical aperture). E.g. core 1.50, cladding 1.45, in air: √(2.25 − 2.1025) = √0.1475 = **0.384** → θ_a ≈ **22.6°**.

## Applications of optical fibres
- **Telecommunications:** **telephone, internet and cable TV signals** are sent as **pulses of light** (from lasers or LEDs) along optical fibres over long distances (including under the sea).
  - **Advantages over copper cables:** a **much larger bandwidth** (carries far more information/calls at once); **very low signal loss** (fewer repeaters/boosters needed); **no electromagnetic interference** (no crosstalk; signals not affected by electrical noise or lightning); **more secure** (difficult to tap); **lighter, thinner and cheaper** (glass is made from sand); no sparks (safe in explosive areas); not corroded.
  - **Disadvantages:** fragile; difficult and expensive to join (splice) and repair; need light sources and detectors at the ends.
- **Medicine: the endoscope (fibrescope):** a flexible bundle of optical fibres inserted into the body (through the mouth, nose or a small cut) to **view internal organs** (stomach, lungs, intestines, joints) without major surgery: one bundle carries light in, another (a **coherent bundle**, with fibres in the same relative positions at both ends) carries the image back; used in **keyhole surgery** (laparoscopy) along with tiny instruments and lasers.
- **Others:** **decorative lighting** and signs; **illuminating** inaccessible places (inspecting the inside of engines, pipes, machines: industrial fibrescopes); **sensors** (temperature, pressure, strain); **computer networks** (LANs) and data links in aircraft and cars; **periscopes**; **dental and surgical lights**.
- **Other uses of total internal reflection:** **totally reflecting prisms** (in periscopes, binoculars, cameras: better than mirrors, since there is no loss of light and no multiple images); the **sparkle of diamonds** (critical angle only about 24°); **mirages**; cat's-eye road reflectors; bicycle reflectors.

## Lasers
- **LASER** stands for **Light Amplification by Stimulated Emission of Radiation**.
- **Principle:**
  - **Absorption:** an atom absorbs a photon and an electron jumps to a higher energy level (excited state).
  - **Spontaneous emission:** an excited electron falls back randomly, emitting a photon in a random direction and phase (ordinary light sources).
  - **Stimulated emission:** a photon of exactly the right energy (hf = E₂ − E₁) strikes an **excited atom** and **stimulates** it to emit a **second photon identical** to the first (same frequency, phase, direction and polarisation); the two photons can stimulate further emissions: **light amplification** (a chain reaction).
  - **Population inversion:** for amplification, **more atoms must be in the excited (upper) state than in the lower state**; this is achieved by **pumping** (supplying energy by a flash lamp, an electric discharge or another laser), often using a **metastable state** (an excited level where electrons stay relatively long).
  - **Optical resonator:** the lasing medium is placed between **two parallel mirrors**, one **fully reflecting** and the other **partially reflecting (partially transmitting)**; photons bounce back and forth, stimulating more emissions; some of the light emerges through the partial mirror as the **laser beam**.
- **Types of lasers:** **ruby laser** (solid, red, pumped by a flash lamp; the first laser, by Maiman, 1960), **helium–neon (He–Ne) gas laser** (red, continuous, used in schools, barcode readers), **carbon dioxide (CO₂) laser** (infrared, very powerful: cutting and welding), **semiconductor (diode) lasers** (CD/DVD players, laser pointers, fibre-optic communication), Nd:YAG lasers (surgery, industry), dye lasers, excimer lasers (eye surgery).

## Properties of laser light
- **Monochromatic:** of a **single wavelength (frequency)**, i.e. one pure colour.
- **Coherent:** all the waves are **in phase** (crests and troughs in step) with a constant phase relationship.
- **Highly directional (collimated):** a **narrow, parallel beam** that **spreads very little** over long distances (it can be reflected back from the moon).
- **Very intense (high brightness):** all the energy is concentrated into a tiny area; it can be **focused** to a very small spot of enormous power density.
- (Ordinary light is a mixture of wavelengths, incoherent, and spreads out in all directions.)

## Applications and dangers of lasers
- **Medicine:** **eye surgery** (repairing a **detached retina**, correcting short sight by reshaping the cornea, e.g. LASIK), **bloodless surgery** (the beam cuts and seals blood vessels at the same time), removing tumours, tattoos and birthmarks, kidney stones, cosmetic skin treatment, **dentistry**; with endoscopes in keyhole surgery.
- **Industry:** **cutting, welding and drilling** metals, cloth and other materials with great precision; marking and engraving; **measuring distances accurately** (surveying, range finders, the distance to the moon), alignment (tunnels, pipelines, buildings).
- **Communication and information technology:** **fibre-optic communication** (laser pulses carrying data), **CD, DVD and Blu-ray players** (reading and writing data), **barcode scanners** at supermarket tills, **laser printers**, holography (**holograms** on banknotes and credit cards for security).
- **Military:** **range finders**, **target designation** and guidance for missiles, laser weapons.
- **Science and entertainment:** spectroscopy, interference experiments, measuring the speed of light, nuclear fusion research, **light shows**, laser pointers.
- **Dangers and safety:** laser beams can cause **permanent eye damage (blindness)** (the eye's lens focuses the beam onto the retina) and **skin burns**; powerful lasers can start fires. **Never look directly into a laser beam** or its reflection; wear protective **goggles**; never point lasers at people or aircraft; display warning signs.

## Common traps
- **Total internal reflection needs: denser → less dense, and i > c; sin c = 1/n (or n₂/n₁).**
- **Fibre: core of higher refractive index, cladding of lower index.**
- **Optical fibres beat copper: more bandwidth, less loss, no interference, secure, light.**
- **Endoscope: light in by one bundle, image back by a coherent bundle.**
- **LASER = Light Amplification by Stimulated Emission of Radiation.**
- **Stimulated emission needs population inversion (pumping) and mirrors (one partial).**
- **Laser light: monochromatic, coherent, directional (parallel), intense.**
- **Never look into a laser beam (retina damage).**

## Quick revision
- Total internal reflection: conditions; critical angle sin c = 1/n or n₂/n₁; examples.
- Optical fibres: core, cladding and coating; types; acceptance angle.
- Applications: telecommunications (advantages), endoscopes, lighting, sensors; prisms and diamonds.
- Lasers: absorption, spontaneous and stimulated emission, population inversion, pumping, mirrors; types.
- Properties of laser light.
- Applications (medicine, industry, communication, military) and dangers.

=== Easy ways to remember ===
## In one minute
- **Fibres trap light by total internal reflection (core denser than cladding).**
- **LASER = Light Amplification by Stimulated Emission of Radiation.**
- **Laser light is MCDI: Monochromatic, Coherent, Directional, Intense.**

=== Step: Total internal reflection and fibres ===
## Fibres 🧠 "Core is Crowded (high n); Cladding is Calmer (low n)"
- TIR when going **dense → less dense** with **i > c**; **\(\sin c = 1/n\)**: glass 1.5 → **41.8°**.
- Core 1.50, cladding 1.45 → **c ≈ 75.2°**.
- Light zig-zags along the fibre by repeated TIR, even round bends.
- Single-mode (thin core, long distance) and multimode; graded-index reduces pulse spreading.

=== Step: Uses of optical fibres ===
## Fibre uses 🧠 "Talk, Look inside, Light up"
- **Telecoms:** internet and phone signals as light pulses; **more bandwidth, less loss, no interference, secure, light**.
- **Endoscope:** see inside the body; **coherent bundle** carries the image; keyhole surgery.
- Decorative lighting, inspecting engines, sensors.
- TIR also in **periscope prisms**, binoculars and **diamond sparkle**.

=== Step: How a laser works ===
## Laser 🧠 "Pump, Invert, Stimulate, Bounce, Beam"
- **Pumping** (flash lamp/discharge) gives **population inversion** (more atoms excited).
- **Stimulated emission:** a photon triggers an **identical** photon → amplification.
- **Two mirrors** (one partly transparent) bounce the light; the beam leaves through the partial mirror.
- Types: **ruby, He–Ne, CO₂, semiconductor diode**.

=== Step: Laser light and its uses ===
## Laser uses 🧠 "MCDI light; Medicine, Cutting, Data, Distance"
- Laser light: **monochromatic, coherent, directional, intense**.
- **Medicine:** detached retina, LASIK, bloodless surgery, tattoo removal.
- **Industry:** cutting, welding, surveying; **data:** fibre optics, **CD/DVD**, barcode scanners, holograms.
- **Danger:** never look into the beam (blindness); wear goggles.

## Quick summary
- Total internal reflection and the critical angle.
- Structure and types of optical fibres.
- Uses of optical fibres.
- How lasers work, laser light properties, uses and dangers.

## Quick revision: memory hooks
- 🧠 **"Fibres trap light by Total Internal Reflection."**
- 🧠 **"LASER spells itself out: Light Amplification by Stimulated Emission of Radiation."**
- 🧠 **"Laser light is MCD: Monochromatic, Coherent, Directional."**
- 🧠 **"Endoscope = fibre optics in medicine."**
"""
