"""Competition-style shortcuts for each Chemistry part, shown in the topic's
"Shortcuts" tab: for each thing a question can ask you to find, the fastest
way to the answer, with a flash example."""

S = {}

S['Separation and purification'] = """
## ⚡ Pick the method from the mixture
- Insoluble solid + liquid → **filtration** (or decantation). Dissolved solid, want the solid → **evaporation** or **crystallisation** (crystallisation if it decomposes on strong heating, e.g. hydrated salts).
- Dissolved solid, want the liquid → **simple distillation**. Miscible liquids with different boiling points → **fractional distillation** (crude oil, liquid air, ethanol and water).
- Immiscible liquids (oil and water) → **separating funnel**. Mixture of dyes/colours → **chromatography**.
- Solid that sublimes (iodine, NH₄Cl, naphthalene, camphor) → **sublimation**. Magnetic solid (iron filings) → **magnet**.
- Solids with different solubilities → dissolve in a solvent, filter. Different densities → centrifuge or sieving by size.

## ⚡ Purity
- **Pure substances have sharp melting and boiling points.** Impurities lower the melting point and raise the boiling point.
- **Chromatography:** Rf = distance moved by the spot ÷ distance moved by the solvent; one spot → pure.
"""

S['Chemical combination'] = """
## ⚡ Moles — one triangle
- n = mass ÷ molar mass = volume (dm³ at s.t.p.) ÷ 22.4 = particles ÷ 6.02 × 10²³ = concentration × volume (dm³).
- ⚡ 11 g CO₂ → 11 ÷ 44 = **0.25 mol** → 5.6 dm³ at s.t.p. → 1.5 × 10²³ molecules.

## ⚡ Empirical formula
- Divide % (or mass) by atomic mass, divide by the smallest, round. ⚡ C 40%, H 6.7%, O 53.3% → 3.33 : 6.7 : 3.33 → **CH₂O**.
- **Molecular formula:** n = molar mass ÷ empirical mass. CH₂O with M = 180 → n = 6 → C₆H₁₂O₆.

## ⚡ Percentage by mass
- % = (atoms × atomic mass ÷ molar mass) × 100. ⚡ N in NH₄NO₃ = 28 ÷ 80 = **35%**.
- **Water of crystallisation:** CuSO₄·5H₂O → water = 90/250 = 36%.

## ⚡ Reacting masses
- Ratio of moles from the balanced equation, then convert. ⚡ 2H₂ + O₂ → 2H₂O: 4 g H₂ → 2 mol → 2 mol H₂O = **36 g**.
- **Limiting reagent:** divide each reactant's moles by its coefficient; the smaller one runs out.

## ⚡ Laws by their wording
- Conservation of mass (no mass lost), constant composition (fixed ratio by mass in a compound), multiple proportions (simple whole-number ratio between masses combining with a fixed mass — CO and CO₂), reciprocal proportions.
- **Gay-Lussac (gases):** volumes in the same ratio as the coefficients. ⚡ N₂ + 3H₂ → 2NH₃: 30 cm³ H₂ → **20 cm³** NH₃.
"""

S['Kinetic theory of matter'] = """
## ⚡ Diffusion rates (Graham)
- Rate ∝ 1/√M; time ∝ √M. ⚡ H₂ (2) vs O₂ (32) → H₂ diffuses √16 = **4 times faster**.
- **Two gases from opposite ends of a tube** (NH₃ and HCl): the white ring forms nearer the heavier gas (HCl), because NH₃ travels faster.
- Unknown gas takes twice as long as O₂ → M = 4 × 32 = 128.

## ⚡ States and changes
- Melting, evaporation and sublimation absorb heat; freezing and condensation release it.
- Particles: solid (vibrate in place), liquid (slide), gas (move freely, far apart).
- Brownian motion and diffusion are evidence for moving particles.
"""

S['Gas laws'] = """
## ⚡ Combined gas law
- P₁V₁/T₁ = P₂V₂/T₂ with **T in kelvin** (°C + 273). Cross out what stays constant.
- ⚡ 500 cm³ at 27 °C heated to 127 °C at constant pressure: 500 × 400/300 = **667 cm³**.
- **To s.t.p.:** V₀ = V × (P/760) × (273/T).

## ⚡ Ideal gas equation
- PV = nRT (R = 8.314 J/mol K, or 0.082 atm dm³/mol K). n = PV/RT.
- **Molar mass from density:** M = ρRT/P; at s.t.p. M = 22.4 × density (g/dm³).
- **Vapour density** = M ÷ 2 (relative to hydrogen). ⚡ vapour density 22 → M = **44**.

## ⚡ Partial pressures (Dalton)
- Total P = sum of partial pressures; partial P = mole fraction × total.
- **Gas collected over water:** dry gas pressure = atmospheric pressure − water vapour pressure.
"""

S['Atomic structure'] = """
## ⚡ Count particles
- Protons = atomic number Z; neutrons = A − Z; electrons = Z − charge. ⚡ ²⁷Al³⁺ → 13 p, 14 n, **10 e**.
- **Isotopes:** same Z, different A (different neutrons); same chemical properties.

## ⚡ Relative atomic mass
- Average = Σ(mass × abundance) ÷ 100. ⚡ Cl: 35 (75%) and 37 (25%) → **35.5**.
- **Two isotopes, find the abundance:** let x% be the first, solve. Average close to one mass → that isotope is more abundant.

## ⚡ Electron configuration
- Order: 1s 2s 2p 3s 3p **4s 3d** 4p (4s fills before 3d; empties first on ionising).
- Exceptions: Cr = [Ar]3d⁵4s¹; Cu = [Ar]3d¹⁰4s¹.
- **Period** = number of shells; **group** = outer electrons (s/p block). ⚡ 2, 8, 7 → period 3, group 7 (chlorine).
- Orbitals: s 2, p 6, d 10, f 14 electrons; shell n holds 2n².
- Hund's rule: fill singly before pairing; Pauli: max 2 per orbital with opposite spins.
"""

S['Periodicity'] = """
## ⚡ Trends in one picture
- **Across a period →** atomic radius ↓, ionisation energy ↑, electronegativity ↑, metallic character ↓, oxides go basic → amphoteric → acidic.
- **Down a group ↓** atomic radius ↑, ionisation energy ↓, electronegativity ↓, metallic character ↑.
- **Most electronegative:** fluorine. **Most reactive metal:** caesium/francium (bottom left).

## ⚡ Group trends that are asked
- Group 1 (alkali metals): reactivity **increases** down. Group 7 (halogens): reactivity **decreases** down; colour darkens; boiling point rises.
- Ions: cations smaller than their atoms; anions bigger. Isoelectronic ions (Na⁺, Mg²⁺, Al³⁺, F⁻, O²⁻): more protons → smaller.
- Ionisation energy dips: group 3 after group 2, group 6 after group 5.
"""

S['Chemical bonding'] = """
## ⚡ Bond type from the elements
- Metal + non-metal → **ionic** (NaCl, MgO). Non-metal + non-metal → **covalent** (H₂O, CO₂). Metal atoms → **metallic**.
- Electronegativity difference > about 1.7 → ionic.
- **Dative (coordinate)**: both electrons from one atom — NH₄⁺, H₃O⁺, CO, Al₂Cl₆.

## ⚡ Shapes from electron pairs (VSEPR)
- 2 pairs linear 180° (BeCl₂, CO₂) · 3 trigonal planar 120° (BF₃) · 4 tetrahedral 109.5° (CH₄).
- Lone pairs squeeze angles: NH₃ pyramidal **107°**, H₂O bent **104.5°**.
- 5 pairs trigonal bipyramidal (PCl₅); 6 octahedral (SF₆).

## ⚡ Properties from bonding
- Ionic: high m.p., conduct when molten or dissolved, soluble in water. Simple covalent: low m.p., don't conduct. Giant covalent (diamond, SiO₂): very high m.p. Graphite conducts.
- Hydrogen bonding (H on N, O, F) → high boiling points (water, HF, NH₃).

## ⚡ Hybridisation
- 4 bonds/pairs sp³ (CH₄), double bond sp² (C₂H₄), triple bond sp (C₂H₂).
"""

S['Radioactivity'] = """
## ⚡ Balancing nuclear equations
- Mass numbers balance on top; atomic numbers balance below.
- α = ⁴₂He: A − 4, Z − 2. β = ⁰₋₁e: A same, Z + 1. γ: no change. Positron: Z − 1. Neutron ¹₀n.
- **Count α and β:** α = ΔA ÷ 4; β = 2α − ΔZ. ⚡ ²³²Th(90) → ²⁰⁸Pb(82): α = 6, β = 12 − 8 = **4**.

## ⚡ Half-life
- Left = original × (½)ⁿ, n = time ÷ half-life. ⚡ 80 g, half-life 5 days, 20 days → n = 4 → **5 g**.
- Fraction decayed = 1 − (½)ⁿ: after 3 half-lives, **⅞** decayed.
- Half-life from data: time for the count rate to halve.

## ⚡ Facts
- Penetrating power α < β < γ; ionising power α > β > γ. α deflected towards the negative plate.
- Fission: heavy nucleus splits (nuclear reactors, U-235). Fusion: light nuclei join (Sun).
- Uses: C-14 dating, Co-60 cancer therapy, I-131 thyroid, tracers.
"""

S['Solubility'] = """
## ⚡ Solubility calculations
- Solubility (g/100 g water) = mass of solute ÷ mass of water × 100.
- **mol/dm³:** solubility (g/dm³) ÷ molar mass.
- **Mass that crystallises on cooling** = solubility at high T − solubility at low T (per 100 g water, scale to the mass of water).
- ⚡ 60 g/100 g at 80 °C, 25 g/100 g at 20 °C, 50 g water → (60 − 25) × ½ = **17.5 g**.

## ⚡ Definitions that settle questions
- Saturated: holds the maximum at that temperature. Supersaturated: more than that (unstable).
- Gases are less soluble when hot and more soluble under pressure (fizzy drinks).
- Most solids are more soluble when hot (common salt barely changes).

## ⚡ Solubility rules
- All Na⁺, K⁺, NH₄⁺ and nitrates are soluble. Chlorides soluble except AgCl, PbCl₂. Sulphates soluble except BaSO₄, PbSO₄ (CaSO₄ slightly). Carbonates insoluble except Na, K, NH₄.
"""

S['Air'] = """
## ⚡ Composition numbers
- Nitrogen 78%, oxygen 21%, argon ≈ 0.9%, CO₂ ≈ 0.03–0.04%, plus water vapour.
- **Oxygen by volume experiments:** volume decrease ÷ original volume × 100 ≈ 21%. ⚡ 100 cm³ air over heated copper → **79 cm³** left.

## ⚡ Tests and separation
- Air is a **mixture**: composition varies, separated physically (fractional distillation of liquid air: N₂ boils first at −196 °C, then Ar, then O₂ at −183 °C).
- CO₂ turns lime water milky; O₂ relights a glowing splint; water turns anhydrous CuSO₄ blue / CoCl₂ pink.
- Rusting needs both air (oxygen) and water.
"""

S['Pollution'] = """
## ⚡ Pollutant → problem
- SO₂ and NOx → **acid rain**. CO₂, CH₄ → **greenhouse effect / global warming**. CFCs → **ozone layer** depletion.
- CO → combines with haemoglobin (carboxyhaemoglobin), suffocation. Lead (from leaded petrol) → brain damage.
- Fertiliser run-off → **eutrophication** (algal bloom, low oxygen). Oil spills → kill birds and fish.
- Hard water: Ca²⁺ and Mg²⁺. Temporary (hydrogen carbonates) → removed by boiling. Permanent (sulphates, chlorides) → washing soda or ion exchange.
"""

S['Acids, bases and salts'] = """
## ⚡ pH fast
- pH = −log[H⁺]. ⚡ [H⁺] = 10⁻³ → pH **3**. 0.01 M HCl → pH 2.
- pH + pOH = 14. 0.001 M NaOH → pOH 3 → pH **11**.
- Diluting a strong acid ten times raises pH by 1.

## ⚡ Titration in one line
- \\( \\dfrac{C_aV_a}{C_bV_b} = \\dfrac{n_a}{n_b} \\) (mole ratio from the equation).
- ⚡ 25 cm³ of 0.1 M NaOH needs how much 0.05 M H₂SO₄ (ratio 1 : 2)? Va = (0.1 × 25)/(2 × 0.05) = **25 cm³**.
- **Mass concentration** (g/dm³) = molarity × molar mass.

## ⚡ Indicators
- Strong acid + strong base → any (methyl orange or phenolphthalein). Strong acid + weak base → **methyl orange**. Weak acid + strong base → **phenolphthalein**.

## ⚡ Salt types and preparation
- Soluble salt from an insoluble base/carbonate → add excess solid to acid, filter, crystallise. Na/K/NH₄ salts → titration. Insoluble salt → **precipitation** (mix two solutions, filter).
- Acid salt (NaHSO₄), normal salt (Na₂SO₄), basic salt (Mg(OH)Cl), double salt (alum).
- Salt hydrolysis: strong acid + weak base salt (NH₄Cl) → acidic; weak acid + strong base salt (Na₂CO₃, CH₃COONa) → alkaline.
- Efflorescent (loses water: Na₂CO₃·10H₂O); deliquescent (absorbs water and dissolves: NaOH, CaCl₂); hygroscopic (absorbs water: conc. H₂SO₄).
"""

S['Redox'] = """
## ⚡ Oxidation numbers fast
- Elements 0; O is −2 (−1 in peroxides); H is +1 (−1 in metal hydrides); group 1 +1, group 2 +2; the sum equals the charge.
- ⚡ Mn in KMnO₄: 1 + x − 8 = 0 → **+7**. Cr in Cr₂O₇²⁻: 2x − 14 = −2 → **+6**. S in S₂O₃²⁻: **+2**.

## ⚡ Who is oxidised?
- **OIL RIG:** oxidation is loss of electrons (oxidation number up); reduction is gain (number down).
- The **reducing agent is oxidised**; the oxidising agent is reduced.
- Common oxidising agents: KMnO₄ (purple → colourless), K₂Cr₂O₇ (orange → green), Cl₂, H₂O₂, conc. HNO₃. Reducing agents: H₂, CO, C, H₂S, SO₂, metals.

## ⚡ Balancing by electrons
- Electrons lost = electrons gained. MnO₄⁻ (+7 → +2) gains 5; Fe²⁺ → Fe³⁺ loses 1 → ratio **1 MnO₄⁻ : 5 Fe²⁺**.
- Dichromate gains 6 e⁻ per Cr₂O₇²⁻ → reacts with 6 Fe²⁺.
"""

S['Electrolysis'] = """
## ⚡ Faraday's laws
- Charge Q = It; moles of electrons = Q ÷ 96 500.
- **Mass deposited** = (Q ÷ 96 500) × (molar mass ÷ charge on ion). ⚡ 2 A for 9650 s → 0.2 mol e⁻ → Cu²⁺: 0.1 mol = **6.35 g**.
- **Cells in series:** moles deposited ∝ 1/charge. 1 mol Ag⁺ : ½ mol Cu²⁺ : ⅓ mol Al³⁺ for the same charge.
- Gas volume: 1 F gives ½ mol H₂ (11.2 dm³) at the cathode and ¼ mol O₂ (5.6 dm³) at the anode — ratio **2 : 1**.

## ⚡ Products at the electrodes
- **Cathode:** metal below hydrogen in the series (Cu, Ag) is deposited; otherwise **hydrogen**.
- **Anode (inert):** concentrated chloride → **chlorine**; otherwise **oxygen** (from OH⁻). Active anode (copper) dissolves.
- Brine → H₂ at cathode, Cl₂ at anode, NaOH left. Dilute H₂SO₄ → H₂ and O₂ (2 : 1).
- Molten salts → metal at the cathode, non-metal at the anode.
"""

S['Energy changes'] = """
## ⚡ Sign in one look
- Exothermic: ΔH **negative**, surroundings warm up (combustion, neutralisation, respiration). Endothermic: ΔH **positive**, gets cold (photosynthesis, dissolving NH₄NO₃, thermal decomposition).

## ⚡ Heat from an experiment
- Q = mcΔT; ΔH = −Q ÷ moles. ⚡ 50 cm³ of 1 M HCl + 50 cm³ of 1 M NaOH, rise 6.8 °C → Q = 100 × 4.2 × 6.8 = 2856 J for 0.05 mol → **−57 kJ/mol**.
- Neutralisation of strong acid + strong base ≈ **−57 kJ/mol** always.

## ⚡ Hess's law and bond energies
- ΔH = Σ ΔHf(products) − Σ ΔHf(reactants). Elements have ΔHf = 0.
- ΔH = bonds **broken** − bonds **made**.
- Reverse a reaction → change the sign; multiply → multiply ΔH.

## ⚡ Spontaneity
- ΔG = ΔH − TΔS; spontaneous when ΔG < 0. Exothermic with entropy increase → always spontaneous.
"""

S['Rates of reaction'] = """
## ⚡ What speeds it up
- Higher **temperature**, higher **concentration** (or pressure for gases), larger **surface area** (powder), a **catalyst**, light (for photochemical reactions).
- **10 °C rise roughly doubles the rate.** ⚡ 20 °C → 40 °C: rate × **4**.
- Catalyst lowers the activation energy; it doesn't change ΔH or the amount of product.

## ⚡ Graphs
- Steeper curve = faster. Same final amount of product if the limiting reactant is the same; double the limiting reactant → double the final amount.
- Rate = change in amount ÷ time; initial rate = slope at t = 0.
- Powder vs lumps: same final volume, powder reaches it sooner.
"""

S['Chemical equilibria'] = """
## ⚡ Le Chatelier in three rules
- **Add something → equilibrium moves away from it;** remove it → moves to replace it.
- **Pressure up → towards fewer gas moles.** Equal moles each side (H₂ + I₂ ⇌ 2HI) → pressure has no effect.
- **Temperature up → endothermic direction.** For an exothermic forward reaction, heating lowers the yield and K.
- **Catalyst:** reaches equilibrium faster; position and K unchanged.

## ⚡ Equilibrium constant
- K = [products]^coefficients ÷ [reactants]^coefficients; leave out solids and pure liquids.
- Only **temperature** changes K.
- Haber process (N₂ + 3H₂ ⇌ 2NH₃, exothermic): high pressure, moderate temperature (≈ 450 °C), iron catalyst. Contact process: V₂O₅ catalyst.
"""

S['Hydrogen'] = """
## ⚡ Facts that settle questions
- Lab preparation: zinc + dilute HCl or H₂SO₄ (not HNO₃ — it's oxidising). Collected over water or by downward displacement of air.
- Test: burns with a **squeaky pop**. Lightest gas; neutral; reduces hot CuO to copper.
- Industrial: steam + natural gas/coke; electrolysis of water. Uses: Haber process, hardening oils (margarine), rocket fuel.
"""

S['Halogens'] = """
## ⚡ Trends and displacement
- Down the group (F, Cl, Br, I): colour darker (pale yellow, yellow-green, red-brown, purple-black), m.p. higher, **reactivity lower**.
- **A higher halogen displaces a lower one** from its salt: Cl₂ + 2KBr → 2KCl + Br₂ (orange). Iodine can't displace chlorine.

## ⚡ Chlorine
- Lab: conc. HCl oxidised by MnO₂ (or KMnO₄); dried by conc. H₂SO₄; collected by downward delivery (denser than air).
- Bleaches damp litmus (red then white); bleaching is by oxidation (HOCl). Uses: water treatment, PVC, bleach.
- Tests for halide ions with AgNO₃: Cl⁻ white, Br⁻ cream, I⁻ yellow precipitate.
"""

S['Oxygen and Sulphur'] = """
## ⚡ Oxygen
- Lab: H₂O₂ with MnO₂ catalyst, or heating KClO₃ (+ MnO₂) or KMnO₄. Test: relights a glowing splint.
- Oxides: metallic → basic; non-metallic → acidic (CO₂, SO₂); amphoteric → ZnO, Al₂O₃, PbO; neutral → CO, N₂O, NO, H₂O.

## ⚡ Sulphur and its compounds
- Allotropes: rhombic (stable below 96 °C), monoclinic. Frasch process extracts sulphur.
- SO₂: turns acidified K₂Cr₂O₇ **orange to green**, decolourises KMnO₄; bleaches by reduction. H₂S: rotten-egg smell, turns lead(II) acetate paper black.
- **Contact process:** 2SO₂ + O₂ ⇌ 2SO₃ (V₂O₅, 450 °C); SO₃ absorbed in conc. H₂SO₄ to make oleum, not in water.
- Conc. H₂SO₄ is a dehydrating agent (sugar → carbon), drying agent (not for NH₃), and oxidising agent.
"""

S['Nitrogen'] = """
## ⚡ Ammonia
- Lab: ammonium salt + alkali (NH₄Cl + Ca(OH)₂), dried with **CaO** (not H₂SO₄ or CaCl₂), collected by upward delivery (lighter than air).
- Test: turns damp red litmus **blue**; dense white fumes with HCl.
- Fountain experiment shows it is very soluble. Haber process: N₂ + 3H₂ ⇌ 2NH₃, iron catalyst, ~200 atm, ~450 °C.

## ⚡ Nitric acid and nitrates
- Ostwald process: NH₃ oxidised over platinum. Conc. HNO₃ is a strong oxidising agent; it doesn't give H₂ with metals.
- **Heating nitrates:** K/Na → nitrite + O₂; Ca to Cu → oxide + NO₂ (brown) + O₂; Ag/Hg → metal + NO₂ + O₂.
- Brown-ring test for nitrate (FeSO₄ + conc. H₂SO₄).
- Nitrogen cycle: fixation by lightning and Rhizobium (legume nodules); denitrifying bacteria return N₂.
"""

S['Carbon'] = """
## ⚡ Allotropes
- Diamond: hardest, no conduction, tetrahedral (each C bonded to 4). Graphite: soft, conducts, layers (each C bonded to 3). Fullerenes (C₆₀).
- Amorphous forms: charcoal (adsorbs gases, decolourises), coke (fuel, reducing agent), lamp-black.

## ⚡ Oxides
- CO₂: lime water milky (excess makes it clear again — Ca(HCO₃)₂). Prepared from CaCO₃ + dilute HCl.
- CO: poisonous, burns with a blue flame, reducing agent (extracts iron).
- **Heating carbonates:** Na/K carbonates don't decompose; others → oxide + CO₂. Hydrogen carbonates → carbonate + CO₂ + water.
- Producer gas (CO + N₂), water gas (CO + H₂).
"""

S['General and alkali metals'] = """
## ⚡ Reactivity series
- **K Na Ca Mg Al Zn Fe Sn Pb (H) Cu Hg Ag Au**.
- A metal displaces any metal below it from its salt solution. Metals above H give H₂ with dilute acids.
- **Extraction:** above Al → electrolysis of the molten compound; Zn to Pb → reduction with carbon/CO; below → found free or by heating.

## ⚡ Alkali metals (group 1)
- Reactivity rises down the group; react with water → hydroxide + H₂ (Na floats, melts, fizzes). Stored under paraffin oil.
- Flame colours: Li red, **Na golden yellow**, K lilac, Ca brick-red, Cu blue-green, Ba apple-green.
- NaOH: deliquescent, made by electrolysis of brine. Na₂CO₃ (Solvay process): washing soda.

## ⚡ Corrosion
- Rusting needs water and oxygen; prevented by painting, galvanising (zinc), tinning, sacrificial protection with Mg or Zn.
"""

S['Alkaline-earth metals and aluminium'] = """
## ⚡ Group 2
- Ca + water → Ca(OH)₂ + H₂ (steady fizzing); Mg reacts with steam. Reactivity increases down.
- Limestone cycle: CaCO₃ → (heat) CaO + CO₂; CaO + water → Ca(OH)₂ (slaked lime); lime water + CO₂ → CaCO₃.
- Plaster of Paris: CaSO₄·½H₂O.

## ⚡ Aluminium
- Extracted by **electrolysis of alumina** dissolved in molten **cryolite** (lowers the melting point); carbon anodes burn away.
- Protected by an oxide layer (so it seems unreactive). Amphoteric: dissolves in both acids and alkalis.
- Alloys: duralumin (aircraft). Al₂O₃ and Al(OH)₃ are amphoteric.
- **Ion tests with NaOH:** Al³⁺, Zn²⁺, Pb²⁺ white precipitates that dissolve in excess; Ca²⁺, Mg²⁺ white, insoluble in excess; with NH₃, only Zn²⁺ redissolves.
"""

S['Tin and transition metals'] = """
## ⚡ Transition metal properties
- Variable oxidation states, coloured compounds, catalysts (Fe in Haber, V₂O₅ in contact, Ni in hydrogenation, Pt in Ostwald), complex ions.
- Zn and Sc are not true transition metals (no partly filled d in ions); Zn compounds are white.

## ⚡ Precipitate colours with NaOH
- Cu²⁺ **blue** (deep blue solution in excess NH₃). Fe²⁺ **green** (turns brown in air). Fe³⁺ **reddish-brown**.
- Iron extraction: blast furnace, coke → CO reduces Fe₂O₃; limestone removes silica as slag (CaSiO₃).
- Steel: iron + carbon; stainless steel adds Cr and Ni. Tin plating protects cans; solder is Sn + Pb; bronze is Cu + Sn; brass is Cu + Zn.
"""

S['Aliphatic hydrocarbons'] = """
## ⚡ Name from the formula
- **CₙH₂ₙ₊₂ alkane, CₙH₂ₙ alkene, CₙH₂ₙ₋₂ alkyne.** ⚡ C₄H₈ → alkene (butene); C₃H₄ → alkyne (propyne).
- Prefixes: meth 1, eth 2, prop 3, but 4, pent 5, hex 6, hept 7, oct 8.
- **Molar mass of an alkane** = 14n + 2. ⚡ M = 72 → n = 5 → pentane.

## ⚡ IUPAC names
- Longest chain, lowest numbers to the substituents/double bond, alphabetical prefixes. ⚡ CH₃CH(CH₃)CH₃ → 2-methylpropane.
- **Isomers of alkanes:** C₄ = 2, C₅ = 3, C₆ = 5.

## ⚡ Reactions
- Alkanes: substitution (with Cl₂ in UV light), combustion. Alkenes: **addition** — decolourise bromine water; hydrogenation (Ni catalyst) → margarine; polymerisation → polyethene.
- Alkynes: ethyne from CaC₂ + water; burns with a sooty flame (welding). Terminal alkynes give precipitates with ammoniacal AgNO₃/Cu₂Cl₂.
- **Combustion volumes:** CₓHᵧ + (x + y/4)O₂ → xCO₂ + (y/2)H₂O. ⚡ 10 cm³ CH₄ needs **20 cm³** O₂ and gives 10 cm³ CO₂.
- Cracking: big alkanes → smaller alkanes + alkenes (catalyst). Octane number: higher means less knocking.
"""

S['Aromatic hydrocarbons'] = """
## ⚡ Benzene facts
- C₆H₆; all C–C bonds equal (between single and double); planar, 120° angles; delocalised electrons → stable.
- Prefers **substitution** over addition: nitration (conc. HNO₃ + conc. H₂SO₄ → nitrobenzene), halogenation (FeBr₃ catalyst), sulphonation, Friedel–Crafts alkylation.
- Addition only under harsh conditions (H₂ + Ni → cyclohexane; Cl₂ in UV).
- Burns with a very sooty flame (high carbon content). Methylbenzene = toluene.
"""

S['Oxygen-containing organic compounds'] = """
## ⚡ Functional groups at a glance
- –OH alcohol · –CHO aldehyde · C=O (inside the chain) ketone · –COOH carboxylic acid · –COO– ester · –O– ether.
- **General formulas:** alcohols CₙH₂ₙ₊₁OH; acids CₙH₂ₙ₊₁COOH; esters and acids with the same carbon count are isomers.

## ⚡ Alcohols
- Primary → oxidised to aldehyde then acid (K₂Cr₂O₇ orange → green). Secondary → ketone. Tertiary → not oxidised. ⚡ Turns dichromate green → primary or secondary.
- Ethanol by **fermentation** (yeast, zymase, about 37 °C, no air) or hydration of ethene (H₃PO₄ catalyst).
- Dehydration with conc. H₂SO₄ (excess, ~170 °C) → ethene.

## ⚡ Acids and esters
- Acid + alcohol ⇌ ester + water (conc. H₂SO₄ catalyst) — **esterification**; esters smell fruity. Name: alcohol part first: ethanol + ethanoic acid → **ethyl ethanoate**.
- Fats + NaOH → soap + glycerol (**saponification**).
- Acids give CO₂ with carbonates; alcohols don't.

## ⚡ Tests
- Aldehydes reduce Fehling's/Benedict's (blue → brick-red) and Tollens' (silver mirror); ketones don't.
- Iodoform test (yellow precipitate) for CH₃CO– groups and ethanol.
"""
