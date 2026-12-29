"""Chemistry notes: redox, electrolysis, energy changes, rates, equilibria."""

N = {}

N['Redox'] = r"""
## Definitions of oxidation and reduction
- **In terms of oxygen:** **oxidation is the addition of oxygen** to a substance; **reduction is the removal of oxygen**. E.g. \(\mathrm{2Mg + O_{2} \longrightarrow 2MgO}\) (Mg is oxidised); \(\mathrm{CuO + H_{2} \longrightarrow Cu + H_{2}O}\) (CuO is reduced to Cu, H₂ is oxidised to H₂O).
- **In terms of hydrogen:** **oxidation is the removal of hydrogen**; **reduction is the addition of hydrogen**. E.g. \(\mathrm{H_{2}S + Cl_{2} \longrightarrow 2HCl + S}\) (H₂S is oxidised to S; Cl₂ is reduced to HCl).
- **In terms of electron transfer:** **oxidation is the loss of electrons**; **reduction is the gain of electrons** ("**OIL RIG**": Oxidation Is Loss, Reduction Is Gain).
  - \(\mathrm{Na \longrightarrow Na^{ + } + e^{-}}\) (oxidation); \(\mathrm{Cl_{2} + 2e^{-} \longrightarrow 2Cl^{-}}\) (reduction).
  - Fe²⁺ → Fe³⁺ + e⁻ (oxidation); Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\) (reduction).
- **In terms of oxidation number:** **oxidation is an increase in oxidation number**; **reduction is a decrease in oxidation number**.
- **Redox reaction:** oxidation and reduction **always occur together**: the electrons lost by one substance are gained by another. E.g. \(\mathrm{Zn + CuSO_{4} \longrightarrow ZnSO_{4} + Cu}\): Zn → Zn²⁺ + 2e⁻ (oxidised), Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\) (reduced).
- **Oxidising agent (oxidant):** the substance that **causes oxidation** of another, and is itself **reduced** (it **gains electrons**; its oxidation number decreases). **Reducing agent (reductant):** **causes reduction** and is itself **oxidised** (it **loses electrons**; its oxidation number increases).
- Reactions that are **not** redox: neutralisation (HCl + NaOH), precipitation (AgNO₃ + NaCl), decomposition of CaCO₃: no change in oxidation numbers.

## Oxidation numbers
- **Oxidation number (state):** the charge an atom appears to have when all its bonds are counted as ionic. **Rules:**
  - an **uncombined element** has oxidation number **0** (Na, O₂, Cl₂, S₈, Fe);
  - a **simple ion**: oxidation number = its charge (Na⁺ = +1, Mg²⁺ = +2, Cl⁻ = −1, O²⁻ = −2);
  - **oxygen is −2** in most compounds (but **−1 in peroxides** like H₂O₂ and Na₂O₂, and **+2 in OF₂**);
  - **hydrogen is +1** in most compounds (but **−1 in metal hydrides** like NaH, CaH₂);
  - group I metals are always +1, group II always +2, aluminium +3, fluorine always −1;
  - the **sum of oxidation numbers in a neutral compound = 0**; **in an ion = the charge on the ion**.
- **Examples:**
  - S in **H₂SO₄**: 2(+1) + S + 4(−2) = 0 → **S = +6**. S in SO₂: **+4**; in H₂S: **−2**; in SO₃²⁻: **+4**; in S₂O₃²⁻: **+2**.
  - Mn in **KMnO₄**: \(+1 + Mn + 4(-2) = 0\) → **\(Mn = +7\)**. Mn in MnO₂: +4; in MnSO₄: +2.
  - Cr in **K₂Cr₂O₇**: \(2(+1) + 2Cr + 7(-2) = 0\) → **\(Cr = +6\)**. Cr in Cr₂O₇²⁻: \(2Cr - 14 = -2\) → +6.
  - N in **HNO₃**: +5; in NO₂: +4; in NO: +2; in N₂O: +1; in N₂: 0; in **NH₃**: −3; in NH₄⁺: −3; in NO₂⁻: +3.
  - Cl in **KClO₃**: +5; in NaOCl: +1; in HClO₄: +7; in Cl₂: 0; in HCl: −1.
  - C in CO₂: +4; in CO: +2; in CH₄: −4; P in H₃PO₄: +5; Fe in Fe₃O₄: +8/3.

## IUPAC names from oxidation numbers
- **Stock notation:** the oxidation number of a metal with variable valency is written in Roman numerals: **iron(II) chloride FeCl₂**, **iron(III) chloride FeCl₃**, **copper(I) oxide Cu₂O**, **copper(II) oxide CuO**, **lead(II) oxide PbO**, **lead(IV) oxide PbO₂**, **manganese(IV) oxide MnO₂**, tin(II) chloride SnCl₂.
- **Oxoanions:** the number of oxygen atoms is given by a prefix (di, tri, tetra) and the central atom's oxidation number in brackets:
  - **SO₄²⁻ tetraoxosulphate(VI)**; **SO₃²⁻ trioxosulphate(IV)**; **S₂O₃²⁻ trioxothiosulphate(IV)** (thiosulphate);
  - **NO₃⁻ trioxonitrate(V)**; **NO₂⁻ dioxonitrate(III)**;
  - **CO₃²⁻ trioxocarbonate(IV)**; **HCO₃⁻ hydrogentrioxocarbonate(IV)**;
  - **PO₄³⁻ tetraoxophosphate(V)**;
  - **ClO₃⁻ trioxochlorate(V)**; **ClO⁻ oxochlorate(I)**; **ClO₄⁻ tetraoxochlorate(VII)**;
  - **MnO₄⁻ tetraoxomanganate(VII)**; **Cr₂O₇²⁻ heptaoxodichromate(VI)**; **CrO₄²⁻ tetraoxochromate(VI)**.
- Examples: **KMnO₄ potassium tetraoxomanganate(VII)**; **K₂Cr₂O₇ potassium heptaoxodichromate(VI)**; **H₂SO₄ tetraoxosulphate(VI) acid**; **HNO₃ trioxonitrate(V) acid**; **KClO₃ potassium trioxochlorate(V)**; **NaOCl sodium oxochlorate(I)**; **Na₂S₂O₃ sodium trioxothiosulphate(IV)**; **CaCO₃ calcium trioxocarbonate(IV)**; **NaHCO₃ sodium hydrogentrioxocarbonate(IV)**; Fe₂(SO₄)₃ iron(III) tetraoxosulphate(VI); K₄[Fe(CN)₆] potassium hexacyanoferrate(II).

## Balancing redox equations
- **Ion-electron (half-equation) method:**
  1. write the oxidation and reduction half-equations;
  2. balance atoms other than O and H;
  3. balance **O by adding H₂O**, and **H by adding H⁺** (in acid solution);
  4. balance **charge by adding electrons**;
  5. multiply the half-equations so the **electrons lost = electrons gained**, then add and cancel.
- **Example: MnO₄⁻ oxidising Fe²⁺ in acid:**
  - reduction: MnO₄⁻ + 8H⁺ + 5e⁻ → Mn²⁺ + 4H₂O (Mn +7 → +2, gains 5 e⁻);
  - oxidation: Fe²⁺ → Fe³⁺ + e⁻ (× 5);
  - overall: **MnO₄⁻ + 8H⁺ + 5Fe²⁺ → Mn²⁺ + 5Fe³⁺ + 4H₂O**. So 1 mol MnO₄⁻ reacts with **5 mol Fe²⁺**.
- **Example: dichromate and Fe²⁺:** Cr₂O₇²⁻ + 14H⁺ + 6e⁻ → 2Cr³⁺ + 7H₂O; with 6Fe²⁺ → 6Fe³⁺ + 6e⁻: **Cr₂O₇²⁻ + 14H⁺ + 6Fe²⁺ → 2Cr³⁺ + 6Fe³⁺ + 7H₂O** (ratio 1 : 6).
- **Oxidation number method:** find the change in oxidation number of each element; multiply so the total increase = total decrease; then balance other atoms. E.g. Cu + HNO₃ (conc.) → Cu(NO₃)₂ + NO₂ + H₂O: Cu 0 → +2 (increase 2), N +5 → +4 (decrease 1), so 2NO₂ per Cu: **\(\mathrm{Cu + 4HNO_{3}}\) \(\longrightarrow \mathrm{Cu(NO_{3})_{2}} +\) \(\mathrm{2NO_{2}} +\) \(\mathrm{2H_{2}O}\)**.

## Common oxidising and reducing agents
- **Oxidising agents:** **oxygen**, **ozone**, **chlorine** and other halogens, **acidified KMnO₄** (purple → **colourless**), **acidified K₂Cr₂O₇** (orange → **green**), **concentrated H₂SO₄**, **HNO₃**, **H₂O₂**, **MnO₂**, **PbO₂**, **Fe³⁺**, **KClO₃**, NaOCl (bleach).
- **Reducing agents:** **hydrogen**, **carbon**, **carbon(II) oxide**, **hydrogen sulphide (H₂S)**, **sulphur(IV) oxide (SO₂)**, **reactive metals (Na, Mg, Zn, Al)**, **Fe²⁺**, **iodide ions (I⁻)**, **ammonia**, Sn²⁺, sodium thiosulphate.
- **Substances that can act as both:** **SO₂** and **H₂O₂** (they are reducing agents towards strong oxidants, but SO₂ oxidises H₂S to sulphur; H₂O₂ oxidises Fe²⁺ and reduces KMnO₄).

## Tests for oxidising and reducing agents
- **Test for a reducing agent:**
  - **acidified KMnO₄** solution is **decolourised (purple → colourless)**;
  - **acidified K₂Cr₂O₇** turns from **orange to green** (used in the breathalyser for ethanol);
  - **iron(III) salt** solution turns from yellow/brown to pale green (Fe³⁺ → Fe²⁺);
  - **bromine water** decolourised (orange → colourless).
- **Test for an oxidising agent:**
  - **acidified potassium iodide (KI)** solution turns **brown** (iodine liberated: \(\mathrm{2I^{-} \longrightarrow I_{2} + 2e^{-}}\)); with **starch** it turns **blue-black**;
  - **iron(II) salt** solution turns from pale green to yellow/brown (Fe²⁺ → Fe³⁺);
  - **hydrogen sulphide** gives a **yellow deposit of sulphur**.
- **Redox titrations:** KMnO₄ is used without an indicator (it is **self-indicating**: the first permanent pink colour shows the end point); iodine/thiosulphate titrations use starch indicator.

## Common traps
- **OIL RIG:** oxidation is loss of electrons; reduction is gain.
- **The oxidising agent is reduced; the reducing agent is oxidised.**
- **Oxidation number increases = oxidation; decreases = reduction.**
- **O is −2 except in peroxides (−1)**; **H is +1 except in metal hydrides (−1)**.
- **S in H₂SO₄ = +6; Mn in KMnO₄ = +7; Cr in K₂Cr₂O₇ = +6; N in HNO₃ = +5; N in NH₃ = −3.**
- **KMnO₄ purple → colourless; K₂Cr₂O₇ orange → green** (both mean a reducing agent is present). **KI → brown iodine** means an oxidising agent is present.
- **MnO₄⁻ : \(Fe^{2+} = 1\) : 5; Cr₂O₇²⁻ : \(Fe^{2+} = 1\) : 6.**
- Neutralisation and precipitation are **not** redox reactions.

## Quick revision
- Oxidation: + oxygen, − hydrogen, loss of electrons, increase in oxidation number. Reduction: the reverse.
- Oxidising agent (gains electrons, reduced); reducing agent (loses electrons, oxidised).
- Oxidation-number rules and examples; IUPAC names (tetraoxosulphate(VI), trioxonitrate(V), tetraoxomanganate(VII), heptaoxodichromate(VI)).
- Balancing by half-equations and oxidation numbers.
- Tests: KMnO₄ and K₂Cr₂O₇ for reducing agents; KI for oxidising agents.

=== Easy ways to remember ===
## In one minute
- **OIL RIG**: Oxidation Is Loss (of electrons), Reduction Is Gain.
- Oxidation number **goes up = oxidation**, **goes down = reduction**.
- The **oxidising agent gets reduced**: it takes the electrons.

=== Step: Oxidation and reduction ===
## Four definitions 🧠 "OIL RIG, and LEO the lion says GER"
- Oxidation: **gain of oxygen, loss of hydrogen, loss of electrons, rise in oxidation number**.
- Reduction: **loss of oxygen, gain of hydrogen, gain of electrons, fall in oxidation number**.
- They happen together: Zn + Cu²⁺ → Zn²⁺ + Cu (Zn oxidised, Cu²⁺ reduced).
- **Oxidising agent** takes electrons (gets reduced); **reducing agent** gives electrons (gets oxidised).

=== Step: Working out oxidation numbers ===
## Oxidation numbers 🧠 "Elements zero, Oxygen minus two, Hydrogen plus one, total equals the charge"
- **H₂SO₄:** 2 + S − 8 = 0 → **S = +6**.
- **KMnO₄:** \(1 + Mn - 8 = 0\) → **\(Mn = +7\)**.
- **K₂Cr₂O₇:** \(2 + 2Cr - 14 = 0\) → **\(Cr = +6\)**.
- **\(HNO_{3} N = +5\); \(NH_{3} N = -3\); \(H_{2}O_{2} O = -1\); \(NaH H = -1\).**

=== Step: IUPAC names ===
## Naming 🧠 "Count the oxygens, then the Roman number"
- SO₄²⁻ **tetraoxosulphate(VI)**; SO₃²⁻ **trioxosulphate(IV)**.
- NO₃⁻ **trioxonitrate(V)**; NO₂⁻ dioxonitrate(III).
- CO₃²⁻ **trioxocarbonate(IV)**; PO₄³⁻ **tetraoxophosphate(V)**.
- KMnO₄ potassium **tetraoxomanganate(VII)**; K₂Cr₂O₇ potassium **heptaoxodichromate(VI)**; KClO₃ potassium **trioxochlorate(V)**.
- FeCl₂ iron(II) chloride; FeCl₃ iron(III) chloride.

=== Step: Balancing and testing ===
## Balancing and tests 🧠 "Purple goes clear, Orange goes green, Iodide goes brown"
- Half-equations: balance atoms, add **H₂O for O**, **H⁺ for H**, **e⁻ for charge**, then match electrons.
- **MnO₄⁻ + 8H⁺ + 5Fe²⁺ → Mn²⁺ + 5Fe³⁺ + 4H₂O** (1 : 5).
- **Reducing agent present:** KMnO₄ purple → colourless; K₂Cr₂O₇ orange → green.
- **Oxidising agent present:** KI → brown (iodine), blue-black with starch.
- SO₂ and H₂O₂ can act both ways.

## Quick summary
- Oxidation/reduction by oxygen, hydrogen, electrons and oxidation number.
- Oxidising and reducing agents.
- Oxidation-number rules; IUPAC names.
- Balancing redox equations; tests with KMnO₄, K₂Cr₂O₇ and KI.

## Quick revision: memory hooks
- 🧠 **"OIL RIG": Oxidation Is Loss, Reduction Is Gain** (of electrons).
- 🧠 **"Oxidation number Up = Oxidised."**
- 🧠 **"The reducing agent gets oxidised" — it gives its electrons away.**
- 🧠 **"Dichromate: Orange to Green; Permanganate: Purple to clear."**
- 🧠 **"Free element is zero; a compound adds to zero."**
"""

N['Electrolysis'] = r"""
## Electrolytes and electrolysis
- **Electrolysis** is the **decomposition of an electrolyte** (a compound in molten state or aqueous solution) **by the passage of an electric current** (direct current).
- **Electrolyte:** a compound that **conducts electricity when molten or in aqueous solution and is decomposed by it** (acids, bases, salts). **Strong electrolytes** are fully ionised (NaCl, HCl, NaOH, CuSO₄, H₂SO₄); **weak electrolytes** are partly ionised (ethanoic acid, aqueous ammonia, water). **Non-electrolytes** do not conduct (sugar solution, ethanol, kerosene, urea, paraffin).
- **Conductors** (metals, graphite) conduct by **moving electrons** and are not decomposed; electrolytes conduct by **moving ions** and are decomposed.
- **Electrodes:** the **anode** is the **positive** electrode (connected to the positive terminal); the **cathode** is the **negative** electrode. **Anions** (negative ions) move to the **anode**; **cations** (positive ions) move to the **cathode**.
- **At the cathode, reduction occurs** (cations gain electrons): Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\). **At the anode, oxidation occurs** (anions lose electrons): \(\mathrm{2Cl^{-} \longrightarrow Cl_{2} + 2e^{-}}\). ("**An Ox, Red Cat**": Anode Oxidation, Reduction Cathode.)
- **Inert electrodes:** **platinum** and **carbon (graphite)** do not take part in the reaction. **Active electrodes** (copper, silver, nickel anodes) can dissolve.

## Preferential discharge of ions
- When more than one kind of ion goes to an electrode, which is discharged depends on:
  - **position in the electrochemical series:** ions **lower** in the series are discharged in preference. At the cathode, **Cu²⁺ and Ag⁺ are discharged before H⁺**, and **H⁺ before Na⁺, K⁺, Ca²⁺, Mg²⁺, Al³⁺**. At the anode, the order of preference is **OH⁻ > I⁻ > Br⁻ > Cl⁻ > NO₃⁻ > SO₄²⁻** (SO₄²⁻ and NO₃⁻ are practically never discharged);
  - **concentration:** a much more concentrated ion may be discharged instead (in **concentrated NaCl**, **Cl⁻** is discharged at the anode instead of OH⁻);
  - **nature of the electrode:** e.g. with a **mercury cathode**, Na⁺ is discharged (forming sodium amalgam); with a **copper anode**, the anode itself dissolves.
- **Cations (easiest to discharge last):** K⁺, Ca²⁺, Na⁺, Mg²⁺, Al³⁺, Zn²⁺, Fe²⁺, Pb²⁺, **H⁺**, Cu²⁺, Hg²⁺, Ag⁺, Au³⁺ (most easily discharged at the end).

## Electrolysis of some electrolytes

| Electrolyte (electrodes) | At the cathode | At the anode | What happens to the solution |
|---|---|---|---|
| **Acidified water / dilute H₂SO₄** (Pt or C) | **Hydrogen**: \(\mathrm{4H^{ + } + 4e^{-} \longrightarrow 2H_{2}}\) | **Oxygen**: \(\mathrm{4OH^{-}}\) \(\longrightarrow \mathrm{2H_{2}O} +\) \(\mathrm{O_{2}} +\) \(\mathrm{4e^{-}}\) | Acid gets **more concentrated** (water used up); H₂ : O₂ = **2 : 1** by volume |
| **Dilute NaCl** (C) | Hydrogen | Mainly **oxygen** | Becomes more concentrated (water electrolysed) |
| **Concentrated NaCl (brine)** (C anode) | **Hydrogen** | **Chlorine**: \(\mathrm{2Cl^{-} \longrightarrow Cl_{2} + 2e^{-}}\) | Becomes **sodium hydroxide** (Na⁺ and OH⁻ left) |
| **Brine, mercury cathode** | **Sodium** (forms amalgam, then NaOH with water) | Chlorine | Industrial NaOH and Cl₂ |
| **Molten (fused) NaCl** (C, Downs cell) | **Sodium**: \(\mathrm{Na^{ + } + e^{-} \longrightarrow Na}\) | **Chlorine** | Extraction of sodium |
| **CuSO₄ (aq), inert (Pt/C) electrodes** | **Copper** deposited (pink/brown) | **Oxygen** | **Blue colour fades**; solution becomes **acidic** (H₂SO₄ forms) |
| **CuSO₄ (aq), copper electrodes** | **Copper deposited** | **Copper anode dissolves**: Cu → Cu²⁺ + 2e⁻ | **Colour and concentration unchanged**; anode loses mass, cathode gains the same mass (purification of copper) |
| **CuCl₂ (aq)** (C) | Copper | **Chlorine** | Green-blue colour fades |
| **Dilute NaOH** (Pt) | Hydrogen | Oxygen | More concentrated |
| **Molten PbBr₂** (C) | **Lead** (silvery beads) | **Bromine** (red-brown vapour) | – |

- In the electrolysis of acidified water, **twice as much hydrogen as oxygen** is produced: \(\mathrm{2H_{2}O \longrightarrow 2H_{2} + O_{2}}\) (4 mol of electrons give 2 mol H₂ and 1 mol O₂).

## Faraday's laws of electrolysis
- **Faraday's first law:** **the mass of a substance liberated (or deposited) at an electrode is directly proportional to the quantity of electricity passed.** **\(m \propto Q\)**, where **\(Q = I \times t\)** (coulombs = amperes × seconds).
- **Faraday's second law:** **when the same quantity of electricity is passed through different electrolytes, the masses of substances liberated are proportional to their relative atomic masses divided by the charges on their ions** (i.e. the number of moles liberated is inversely proportional to the charge on the ion).
- **The Faraday (F):** the charge on **one mole of electrons** = **96 500 C** (Avogadro's constant × charge on an electron = 6.02 × 10²³ × 1.6 × 10⁻¹⁹).
  - **1 F** liberates 1 mol of a **univalent** ion (Na⁺, Ag⁺, H⁺, Cl⁻) → 23 g Na, 108 g Ag, 1 g H (11.2 dm³ H₂ at s.t.p.), 35.5 g Cl.
  - **2 F** liberate 1 mol of a **divalent** ion (Cu²⁺, Zn²⁺, Mg²⁺): 64 g Cu.
  - **3 F** liberate 1 mol of a **trivalent** ion (Al³⁺): 27 g Al.
- **Key formula: mass deposited m = (I × t × M) ÷ (n × 96 500)**, where M = molar mass, n = charge on the ion.
- **Examples:**
  - Mass of copper deposited by **2 A for 1930 s** from CuSO₄: Q = 2 × 1930 = 3860 C; moles of electrons = 3860 ÷ 96 500 = 0.04 mol; Cu²⁺ needs 2 → 0.02 mol Cu = **1.28 g** (M = 64).
  - Time to deposit **5.4 g of silver** with **0.5 A**: 5.4 ÷ 108 = 0.05 mol Ag = 0.05 F = 4825 C → t = 4825 ÷ 0.5 = **9650 s**.
  - The **same charge** deposits 0.2 mol Ag; how much Cu? Ag⁺ needs 1 F/mol, Cu²⁺ needs 2 → **0.1 mol Cu = 6.4 g**.
  - Volume of oxygen at s.t.p. from 0.4 F: 4 F per mol O₂ → 0.1 mol = **2.24 dm³**.
  - Charge on an ion: 0.1 F deposits 3.175 g of metal X (Ar 63.5): moles = 0.05; n = 0.1 ÷ 0.05 = **2** → X²⁺.

## Uses of electrolysis
- **Extraction of reactive metals:** sodium and potassium (molten chlorides), **calcium**, **magnesium**, **aluminium** (from **alumina dissolved in molten cryolite**, Na₃AlF₆, with carbon electrodes).
- **Purification (refining) of metals:** **copper** (impure copper anode, pure copper cathode, CuSO₄ electrolyte; impurities such as silver and gold fall as **anode sludge**), also zinc, silver.
- **Electroplating:** coating an object with a thin layer of another metal to **prevent corrosion** or **improve appearance** (chromium, nickel, silver, gold, tin plating). The **object to be plated is the cathode**; the **plating metal is the anode**; the electrolyte contains ions of the plating metal (e.g. silver plating: Ag anode, spoon as cathode, AgNO₃ or K[Ag(CN)₂] solution).
- **Manufacture of chemicals:** sodium hydroxide, chlorine and hydrogen from brine; hydrogen and oxygen from water; sodium hypochlorite (bleach).
- **Anodising** aluminium (thickening its protective oxide layer).
- **Electrotyping/electroforming**, recharging batteries.

## Electrochemical cells and the electrochemical series
- An **electrochemical (galvanic/voltaic) cell** converts **chemical energy into electrical energy** using a **spontaneous redox reaction**: two different metals (electrodes) dipping in their salt solutions, joined by a **salt bridge** (KCl or KNO₃ in agar: completes the circuit and keeps the solutions neutral). An **electrolytic cell** does the opposite: uses electrical energy to drive a non-spontaneous reaction.
- **Daniell cell:** zinc in ZnSO₄ (**negative electrode, anode**: Zn → Zn²⁺ + 2e⁻) and copper in CuSO₄ (**positive electrode, cathode**: Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\)). Cell notation: **Zn(s) | Zn²⁺(aq) || Cu²⁺(aq) | Cu(s)**; e.m.f. = **1.10 V**. Electrons flow in the external wire **from zinc to copper**.
- **Standard electrode potential (E°):** the potential of a half-cell measured against the **standard hydrogen electrode (S.H.E., E° = 0.00 V)** under standard conditions (**25 °C (298 K), 1 atm, 1.0 mol/dm³** solutions), using platinum for the hydrogen electrode.
- **Electrochemical series:** metals arranged in order of their standard electrode potentials:

| Half-reaction | E° (V) |
|---|---|
| \(\mathrm{K^{ + } + e^{-} \longrightarrow K}\) | −2.92 |
| Ca²⁺ + \(\mathrm{2e^{-} \longrightarrow Ca}\) | −2.87 |
| \(\mathrm{Na^{ + } + e^{-} \longrightarrow Na}\) | −2.71 |
| Mg²⁺ + \(\mathrm{2e^{-} \longrightarrow Mg}\) | −2.37 |
| Al³⁺ + \(\mathrm{3e^{-} \longrightarrow Al}\) | −1.66 |
| Zn²⁺ + \(\mathrm{2e^{-} \longrightarrow Zn}\) | −0.76 |
| Fe²⁺ + \(\mathrm{2e^{-} \longrightarrow Fe}\) | −0.44 |
| Sn²⁺ + \(\mathrm{2e^{-} \longrightarrow Sn}\) | −0.14 |
| Pb²⁺ + \(\mathrm{2e^{-} \longrightarrow Pb}\) | −0.13 |
| \(\mathrm{2H^{ + } + 2e^{-} \longrightarrow H_{2}}\) | **0.00** |
| Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\) | +0.34 |
| \(\mathrm{Ag^{ + } + e^{-} \longrightarrow Ag}\) | +0.80 |
| Au³⁺ + \(\mathrm{3e^{-} \longrightarrow Au}\) | +1.50 |

- The **more negative** E°, the **stronger the reducing agent** (more readily the metal loses electrons): metals at the top are most reactive and **displace** metals below them from solutions of their salts (\(\mathrm{Zn + CuSO_{4} \longrightarrow ZnSO_{4} + Cu}\); \(\mathrm{Fe + CuSO_{4} \longrightarrow FeSO_{4} + Cu}\); but Cu cannot displace Zn). Metals above hydrogen displace hydrogen from dilute acids.
- **Cell e.m.f. formula: E°cell = E°(cathode, right, positive) − E°(anode, left, negative)** = E°(more positive) − E°(more negative). Daniell: 0.34 − (−0.76) = **1.10 V**. Mg/Cu cell: 0.34 − (−2.37) = **2.71 V**. Zn/Ag: 0.80 − (−0.76) = 1.56 V. A positive E°cell means the reaction is **spontaneous**.
- **Common cells:** **dry Leclanché cell** (zinc case as negative, carbon rod as positive with MnO₂ (depolariser) and NH₄Cl paste, about 1.5 V; primary, not rechargeable); **lead–acid accumulator** (car battery: lead and lead(IV) oxide plates in dilute H₂SO₄, 2 V per cell, rechargeable/secondary); **alkaline, nickel–cadmium, lithium-ion** cells; **fuel cells** (hydrogen and oxygen → water, used in spacecraft).

## Corrosion and its prevention
- **Corrosion** is the gradual **destruction of a metal by chemical reaction with its environment** (an electrochemical redox process). **Rusting** is the corrosion of **iron**: it needs **both oxygen (air) and water**; it is speeded up by **salt (electrolytes)**, acids (acid rain) and higher temperature. Rust is **hydrated iron(III) oxide, Fe₂O₃·xH₂O**. Iron is oxidised: Fe → Fe²⁺ + 2e⁻; oxygen is reduced: \(\mathrm{O_{2}} +\) \(\mathrm{2H_{2}O} +\) \(\mathrm{4e^{-}}\) \(\longrightarrow \mathrm{4OH^{-}}\).
- **Experiment:** iron nails in (a) air and water: rust; (b) boiled water with an oil layer (no air): no rust; (c) dry air with anhydrous CaCl₂: no rust; (d) salt water: rusts fastest.
- **Prevention:**
  - **coating** to keep out air and water: **painting**, **oiling/greasing**, **plastic coating**, **enamelling**, tarring;
  - **electroplating** with chromium, nickel or **tin** (tin plating: food cans; but if scratched, iron rusts faster because iron is more reactive than tin);
  - **galvanising**: coating iron with **zinc**; zinc protects even when scratched because it is **more reactive** and corrodes first (sacrificial protection);
  - **sacrificial (cathodic) protection:** attaching blocks of a **more reactive metal** (**magnesium or zinc**) to ships' hulls, pipelines and storage tanks; the reactive metal corrodes instead of iron;
  - **alloying**: **stainless steel** (iron with chromium and nickel) does not rust;
  - keeping metal dry.
- **Aluminium** resists corrosion despite being reactive because it forms a **thin, protective oxide layer (Al₂O₃)**.

## Common traps
- **Anode = positive, oxidation; cathode = negative, reduction** (in electrolysis). In a galvanic cell, the **anode is negative** (oxidation still happens there).
- **Concentrated NaCl gives Cl₂ at the anode; dilute NaCl gives O₂.** Brine → H₂ + Cl₂ + NaOH.
- **CuSO₄ with inert electrodes: Cu at cathode, O₂ at anode, solution turns colourless and acidic. With copper electrodes: anode dissolves, colour unchanged.**
- **Acidified water gives H₂ : O₂ = 2 : 1.**
- **1 F = 96 500 C = 1 mol of electrons.** **\(Q = It\)** (t in **seconds**). m = ItM ÷ (n × 96 500).
- **Electroplating: object at the cathode.**
- **Rusting needs oxygen and water**; salt speeds it up. **Galvanising = zinc coating**; zinc protects sacrificially.
- **E°cell = E°(positive) − E°(negative)**; Daniell cell = 1.10 V.

## Quick revision
- Electrolytes (strong, weak, non-electrolytes); anode +, oxidation; cathode −, reduction.
- Preferential discharge: electrochemical series, concentration, electrode.
- Electrolysis of acidified water, NaCl (dilute, concentrated, molten), CuSO₄ (inert and copper electrodes), CuCl₂.
- Faraday's laws; 1 F = 96 500 C; \(Q = It\); m = ItM/(nF).
- Uses: extraction (Na, Al), purification of copper, electroplating, NaOH/Cl₂.
- Galvanic cells, S.H.E., electrochemical series, E°cell; Daniell, dry and lead–acid cells.
- Corrosion (rusting) and prevention: painting, galvanising, sacrificial protection, alloying.

=== Easy ways to remember ===
## In one minute
- Electricity **splits** a molten or dissolved compound: **positive ions go to the cathode (−) and gain electrons; negative ions go to the anode (+) and lose electrons**.
- **1 mole of electrons = 1 faraday = 96 500 C**; **\(Q = I \times t\)**.
- Iron rusts with **air + water**; protect it with **paint, oil, zinc (galvanising) or a sacrificial metal**.

=== Step: How electrolysis works ===
## Electrodes 🧠 "An Ox and a Red Cat" (Anode Oxidation, Reduction Cathode)
- **Anode (+):** anions arrive, **lose electrons** (oxidation): \(\mathrm{2Cl^{-} \longrightarrow Cl_{2} + 2e^{-}}\).
- **Cathode (−):** cations arrive, **gain electrons** (reduction): Cu²⁺ + \(\mathrm{2e^{-} \longrightarrow Cu}\).
- **Electrolytes** conduct by ions (molten or dissolved); metals conduct by electrons.
- **Discharge order:** Cu²⁺/Ag⁺ before H⁺ before Na⁺; OH⁻ before Cl⁻ before SO₄²⁻, unless Cl⁻ is very **concentrated**.

=== Step: Electrolysing common solutions ===
## Products 🧠 "Brine gives Bleach ingredients: H₂, Cl₂, NaOH"
- **Acidified water:** H₂ at cathode, O₂ at anode, **2 : 1**.
- **Concentrated NaCl:** H₂ (cathode), **Cl₂ (anode)**, NaOH left. **Molten NaCl:** sodium and chlorine.
- **CuSO₄, carbon electrodes:** Cu deposited, O₂ given off, blue fades, acid forms.
- **CuSO₄, copper electrodes:** anode dissolves, cathode grows, colour stays (**refining copper**).

=== Step: Faraday's calculations ===
## Faraday 🧠 "Q = It, then divide by 96 500, then by the charge"
- **\(Q = I \times t\)** (seconds). **Moles of electrons = Q ÷ 96 500.**
- **Moles of metal = moles of electrons ÷ charge on the ion.**
- 2 A for 1930 s: 3860 C = 0.04 mol e⁻ → 0.02 mol Cu = **1.28 g**.
- 1 F deposits 108 g Ag, 32 g Cu (half a mole), 9 g Al (a third of a mole).
- O₂ needs **4 F per mole**; H₂ needs 2 F per mole.

=== Step: Cells and the series ===
## Cells 🧠 "Higher in the series = more eager to give electrons"
- Galvanic cell: chemical → electrical energy. **Daniell:** Zn (−) | Zn²⁺ || Cu²⁺ | Cu (+), **1.10 V**.
- **E°cell = E°(positive) − E°(negative)** = 0.34 − (−0.76) = 1.10 V.
- Reference: **standard hydrogen electrode = 0.00 V** (25 °C, 1 atm, 1 mol/dm³).
- Metals higher (more negative E°: K, Na, Mg, Zn) **displace** lower ones (Cu, Ag) from solution.

=== Step: Uses and corrosion ===
## Uses and rust 🧠 "Plate the object at the Cathode; Zinc Sacrifices itself"
- **Uses:** extracting Na and Al, **refining copper**, **electroplating** (object = cathode, plating metal = anode), making NaOH and Cl₂.
- **Rusting:** iron + **oxygen + water** → Fe₂O₃·xH₂O; salt speeds it up.
- **Prevent:** paint, oil, plastic, tin or chromium plating, **galvanising (zinc)**, **sacrificial Mg/Zn blocks**, stainless steel.

## Quick summary
- Anode (+, oxidation), cathode (−, reduction); preferential discharge.
- Products from acidified water, NaCl, CuSO₄ and CuCl₂.
- Faraday's laws: Q = It, 96 500 C per mole of electrons.
- Uses; cells and the electrochemical series; E°cell.
- Corrosion and its prevention.

## Quick revision: memory hooks
- 🧠 **"AN OX and RED CAT":** ANode = OXidation, REDuction at the CAThode.
- 🧠 **"PANIC": Positive Anode, Negative Is Cathode** (electrolysis).
- 🧠 **"One faraday, one mole of electrons."**
- 🧠 **"Copper anode dissolves to purify."**
- 🧠 **"Rust needs Rain and Air."**
- 🧠 **Series:** "**P**lease **S**top **C**alling **M**e **A** **Z**ebra, **I** **L**ike **H**er **C**alling **M**e **S**mart **G**oat": each word starts like the element's **name**: Potassium (K), Sodium (Na), Calcium (Ca), Magnesium (Mg), Aluminium (Al), Zinc (Zn), Iron (Fe), Lead (Pb), Hydrogen (H), Copper (Cu), Mercury (Hg), Silver (Ag), Gold (Au).

## Quick revision: relationships
- **\(Q = It\); moles of element = Q ÷ (nF); F = 96 500 C mol⁻¹.**
"""

N['Energy changes'] = r"""
## Heat changes in reactions
- Chemical reactions involve **energy changes** because **bonds are broken (absorbs energy: endothermic)** and **new bonds are formed (releases energy: exothermic)**.
- **Enthalpy (H):** the heat content of a substance. **Enthalpy change (ΔH)** = H(products) − H(reactants), measured in **kJ/mol**, usually at constant pressure.
- **Exothermic reaction:** **heat is given out** to the surroundings; the surroundings get **hotter**; products have **less energy** than reactants; **ΔH is negative**. Examples: **combustion** (burning fuels), **neutralisation**, **respiration**, **dissolving NaOH or conc. H₂SO₄ in water**, rusting, **slaking of lime** (CaO + H₂O), reaction of reactive metals with water or acids, condensation and freezing.
- **Endothermic reaction:** **heat is absorbed** from the surroundings; the surroundings get **colder**; products have **more energy**; **ΔH is positive**. Examples: **photosynthesis**, **thermal decomposition** (\(\mathrm{CaCO_{3} \longrightarrow CaO + CO_{2}}\)), **dissolving NH₄Cl, NH₄NO₃ or KNO₃ in water** (the solution gets cold), **electrolysis**, melting, evaporation, the reaction of steam with carbon (\(\mathrm{C + H_{2}O \longrightarrow CO + H_{2}}\)), \(\mathrm{N_{2} + O_{2} \longrightarrow 2NO}\).
- **Energy (enthalpy) profile diagrams:** exothermic: products below reactants; endothermic: products above reactants. Both show an **activation energy** hump.
- **Thermochemical equation** (with ΔH): e.g. \(\mathrm{C(s) + O_{2}(g) \longrightarrow CO_{2}(g)}\); **ΔH = −393 kJ/mol**. \(\mathrm{H_{2}(g) + \tfrac{1}{2}O_{2}(g)}\) \(\longrightarrow \mathrm{H_{2}O(l)}\); ΔH = −286 kJ/mol. \(\mathrm{CaCO_{3}(s)}\) \(\longrightarrow \mathrm{CaO(s) + CO_{2}(g)}\); ΔH = +178 kJ/mol. Reversing an equation **reverses the sign** of ΔH; doubling it doubles ΔH.

## Types of enthalpy change
- **Standard conditions:** **25 °C (298 K)**, **1 atm (101.3 kPa)**, 1 mol/dm³ solutions; written ΔH°.
- **Enthalpy of formation (ΔHf):** heat change when **one mole of a compound is formed from its elements** in their standard states. (ΔHf of an element in its standard state = 0.)
- **Enthalpy of combustion (ΔHc):** heat **evolved** when **one mole of a substance is completely burnt in oxygen** (always negative). E.g. CH₄: −890 kJ/mol; ethanol: −1371 kJ/mol.
- **Enthalpy of neutralisation:** heat evolved when **one mole of water is formed** from the reaction of an acid with a base: for **strong acid + strong base**, about **−57.3 kJ/mol** (\(\mathrm{H^{ + } + OH^{-} \longrightarrow H_{2}O}\)), whatever the acid and base. With **weak acids or bases it is less** (some energy is used to ionise the weak acid).
- **Enthalpy of solution:** heat change when **one mole of a substance dissolves** in a large amount of water (may be + or −). Depends on **lattice energy** (endothermic, breaking the lattice) and **hydration energy** (exothermic, water molecules surrounding ions): ΔHsoln = lattice energy + hydration energy.
- **Enthalpy of reaction**, **of atomisation**, **of fusion**, **of vaporisation**, **of hydration**, and **bond energy** (energy needed to break one mole of a bond in gaseous molecules; e.g. H–H 436 kJ/mol).
- **Heat of a reaction from bond energies:** **ΔH = Σ(bond energies of bonds broken) − Σ(bond energies of bonds formed)**. E.g. \(\mathrm{H_{2} + Cl_{2} \longrightarrow 2HCl}\) with H–H 436, Cl–Cl 242, H–Cl 431: ΔH = (436 + 242) − 2(431) = **−184 kJ**.

## Calculations
- **Heat (energy) change: \(Q = m \times c \times \Delta T\)**, where m = mass of water/solution (g or kg), **c = specific heat capacity** (water: **4.2 J/(g °C)** = 4200 J/(kg K)), ΔT = temperature change. Then **ΔH = −Q ÷ moles** (negative if the temperature rose).
- **Example 1 (neutralisation):** 50 cm³ of 1.0 M HCl + 50 cm³ of 1.0 M NaOH; temperature rises by 6.8 °C. Q = 100 × 4.2 × 6.8 = 2856 J; moles of water = 0.05 → ΔH = −2856 ÷ 0.05 = **−57 120 J/mol ≈ −57.1 kJ/mol**.
- **Example 2 (combustion):** burning 0.46 g of ethanol (M = 46) heats 200 g of water by 15 °C. Q = 200 × 4.2 × 15 = 12 600 J = 12.6 kJ; moles = 0.01 → **ΔHc = −1260 kJ/mol**. (Lower than the true value because of heat losses.)
- **Example 3:** if ΔHc of methane is −890 kJ/mol, burning 8 g (0.5 mol) releases **445 kJ**.
- **Hess's law of constant heat summation:** **the total enthalpy change of a reaction is the same whatever route is taken**, provided the initial and final conditions are the same. Used to find enthalpy changes that cannot be measured directly.
  - **ΔH(reaction) = ΣΔHf(products) − ΣΔHf(reactants).**
  - Example: ΔHf of CO₂ = −394, H₂O = −286, CH₄ = −75 kJ/mol. \(\mathrm{CH_{4} + 2O_{2} \longrightarrow CO_{2} + 2H_{2}O}\): ΔH = [−394 + 2(−286)] − [−75] = **−891 kJ/mol**.
  - Example: \(\mathrm{C + \tfrac{1}{2}O_{2} \longrightarrow CO}\) from \(\mathrm{C + O_{2} \longrightarrow CO_{2}}\) (−394) and \(\mathrm{CO + \tfrac{1}{2}O_{2} \longrightarrow CO_{2}}\) (−283): ΔH = −394 − (−283) = **−111 kJ/mol**.

## Entropy and spontaneity
- **Entropy (S):** a measure of the **degree of disorder (randomness)** of a system. Units J/(mol K).
  - Entropy **increases** from **solid → liquid → gas**; when a solid **dissolves**; when a reaction produces **more moles of gas** (\(\mathrm{CaCO_{3} \longrightarrow CaO + CO_{2}}\) increases entropy); on heating; on mixing.
  - Entropy **decreases** on freezing, condensation, and when gas molecules combine to give fewer moles (\(\mathrm{N_{2} + 3H_{2} \longrightarrow 2NH_{3}}\)).
- **Spontaneous reaction:** one that takes place **on its own without continuous outside help** (it may still need starting, e.g. a match to light fuel). Nature favours **lower energy (negative ΔH)** and **greater disorder (positive ΔS)**.
- **Gibbs free energy (G):** **\(\Delta G = \Delta H - T\Delta S\)** (T in kelvin).
  - **ΔG negative → spontaneous (feasible)**; **ΔG positive → not spontaneous**; **\(\Delta G = 0\) → equilibrium**.
  - ΔH −, ΔS + → always spontaneous. ΔH +, ΔS − → never spontaneous. ΔH −, ΔS − → spontaneous at **low** temperatures. ΔH +, ΔS + → spontaneous at **high** temperatures (e.g. decomposition of CaCO₃, melting of ice above 0 °C).
- **Example:** ΔH = +178 kJ/mol, ΔS = +0.16 kJ/(mol K). At 298 K: ΔG = 178 − 298 × 0.16 = +130 kJ (not spontaneous). Spontaneous when T > ΔH/ΔS = 178 ÷ 0.16 ≈ **1113 K**.
- Watch units: convert ΔS from J to **kJ** (÷ 1000) before using it with ΔH in kJ.

## Common traps
- **Exothermic: heat out, ΔH negative, surroundings warm.** **Endothermic: heat in, ΔH positive, surroundings cool.**
- **Bond breaking is endothermic; bond forming is exothermic.**
- **Dissolving NH₄NO₃/NH₄Cl is endothermic; dissolving NaOH or conc. H₂SO₄ is exothermic.**
- **Strong acid + strong base: ΔH(neutralisation) ≈ −57.3 kJ/mol**; weak acids give less.
- **\(Q = mc\Delta T\)** (c of water = 4.2 J/g °C); divide by moles for ΔH.
- **Hess's law: ΔH = ΣΔHf(products) − ΣΔHf(reactants).** ΔHf of elements = 0.
- **\(\Delta G = \Delta H - T\Delta S\); ΔG negative = spontaneous.** Convert J to kJ.
- Entropy increases with more gas moles and more disorder.

## Quick revision
- Enthalpy; exothermic (−ΔH) and endothermic (+ΔH) reactions and examples; energy profiles.
- ΔH of formation, combustion, neutralisation (−57.3 kJ/mol), solution (lattice + hydration).
- \(Q = mc\Delta T\); \(\Delta H = -Q/n\); bond energies; Hess's law.
- Entropy (disorder); \(\Delta G = \Delta H - T\Delta S\); conditions for spontaneity.

=== Easy ways to remember ===
## In one minute
- **Exo = exit** (heat leaves, beaker warms, ΔH −). **Endo = enter** (heat comes in, beaker cools, ΔH +).
- Measure it with **\(Q = mc\Delta T\)**, then divide by moles.
- A reaction "wants" to happen (**ΔG negative**) if it **releases heat** and/or makes things **more disordered**: **\(\Delta G = \Delta H - T\Delta S\)**.

=== Step: Exothermic and endothermic ===
## Heat in or out 🧠 "EXOthermic EXits, ENDOthermic ENters"
- **Exothermic (ΔH −):** combustion, neutralisation, respiration, NaOH dissolving, slaking lime.
- **Endothermic (ΔH +):** photosynthesis, decomposing CaCO₃, NH₄NO₃/NH₄Cl dissolving (cold pack), electrolysis.
- **Breaking bonds takes energy; making bonds gives energy.**
- Bond energy route: **ΔH = bonds broken − bonds formed** (\(\mathrm{H_{2} + Cl_{2} \longrightarrow 2HCl}\) = −184 kJ).

=== Step: Calculating heat changes ===
## Calculations 🧠 "Q = mcΔT: Mass, Capacity, Temperature"
- **\(Q = m \times 4.2 \times \Delta T\)** joules (water).
- **ΔH = −Q ÷ moles** (negative if temperature rose).
- 100 g solution, ΔT 6.8 °C, 0.05 mol water → **−57 kJ/mol** (neutralisation).
- **Strong acid + strong base always ≈ −57.3 kJ/mol.**
- Combustion: heat per mole burnt; real experiments give less because of heat loss.

=== Step: Hess's law ===
## Hess 🧠 "Same start, same finish, same ΔH"
- The total ΔH is the same **whatever route** is taken.
- **ΔH = ΣΔHf(products) − ΣΔHf(reactants)**; ΔHf of elements = 0.
- \(\mathrm{CH_{4} + 2O_{2} \longrightarrow CO_{2} + 2H_{2}O}\): [−394 + 2(−286)] − (−75) = **−891 kJ/mol**.
- Reverse an equation → change the sign; double it → double ΔH.

=== Step: Entropy and free energy ===
## Disorder and ΔG 🧠 "Good reactions Go downhill: ΔG negative"
- **Entropy** = disorder: solid < liquid < gas; more gas moles → more entropy.
- **\(\Delta G = \Delta H - T\Delta S\)** (T in kelvin, ΔS in **kJ**).
- **ΔG < 0 spontaneous; ΔG > 0 not; ΔG = 0 equilibrium.**
- ΔH +, ΔS + (like CaCO₃ decomposing) → spontaneous only when **hot** (T > ΔH/ΔS).

## Quick summary
- Exothermic (−ΔH), endothermic (+ΔH).
- ΔH of formation, combustion, neutralisation, solution.
- \(Q = mc\Delta T\); bond energies; Hess's law.
- Entropy; \(\Delta G = \Delta H - T\Delta S\).

## Quick revision: memory hooks
- 🧠 **"EXothermic = heat EXits (ΔH −); ENdothermic = heat ENters (ΔH +)."**
- 🧠 **"Ammonium salts chill the tube; acid and caustic soda heat it."**
- 🧠 **"Making bonds Makes heat; Breaking bonds takes heat."**
- 🧠 **"Neutralisation = −57"** for strong acid + strong base.
- 🧠 **"Products minus Reactants"** (Hess).
- 🧠 **"Gibbs: \(\Delta G = \Delta H - T\Delta S\); negative goes."**
- 🧠 **"Fewer gas molecules = less disorder (ΔS −)."**
"""

N['Rates of reaction'] = r"""
## Meaning and measurement
- **Rate of reaction:** the **change in concentration (or amount) of a reactant or product per unit time**. **Rate = change in quantity ÷ time taken**; units such as **mol dm⁻³ s⁻¹**, g/s or cm³/s.
- **Ways of measuring:**
  - **volume of gas** given off at intervals (gas syringe or collecting over water): e.g. marble chips \(\mathrm{(CaCO_{3}) + HCl \longrightarrow CO_{2}}\); \(\mathrm{Mg + HCl \longrightarrow H_{2}}\); decomposition of \(\mathrm{H_{2}O_{2} \longrightarrow O_{2}}\);
  - **loss in mass** on a balance as gas escapes (CaCO₃ + HCl, with cotton wool in the flask mouth);
  - **colour change** (colorimeter): e.g. iodine;
  - **formation of a precipitate**: **sodium thiosulphate + HCl** gives a yellow precipitate of **sulphur** that hides a cross drawn under the flask (\(\mathrm{Na_{2}S_{2}O_{3} + 2HCl}\) \(\longrightarrow \mathrm{2NaCl} +\) \(\mathrm{SO_{2}} +\) \(\mathrm{S} +\) \(\mathrm{H_{2}O}\)); **rate ∝ 1/time**;
  - change in pH, conductivity or pressure.
- **Rate curves:** a graph of volume of gas (or mass of product) against time is **steepest at the start** (highest concentration of reactants, fastest rate), then **gets less steep** as reactants are used up, and finally **levels off (horizontal)** when the reaction is complete (limiting reactant used up). The **rate at any time = gradient (slope) of the tangent** to the curve. A graph of reactant concentration against time falls steeply, then levels off.
- **Average rate** over an interval = change ÷ time. E.g. 60 cm³ of CO₂ in the first 30 s → average rate = **2 cm³/s**.

## Collision theory
- For a reaction to occur, **reactant particles must collide** with each other, **with enough energy (at least the activation energy)** and with the **correct orientation**. Collisions that lead to a reaction are **effective (successful) collisions**.
- **Activation energy (Ea):** the **minimum energy that colliding particles must have for a reaction to take place**; the energy barrier between reactants and products on an energy profile diagram (the "hump"). Particles with this energy form the **activated complex (transition state)**.
- **Anything that increases the frequency of effective collisions increases the rate.**

## Factors affecting the rate of reaction
- **Concentration** (of solutions): **higher concentration → more particles per unit volume → more frequent collisions → faster rate**. E.g. Mg reacts faster with 2 M HCl than with 0.5 M HCl. (The final amount of product depends on the limiting reactant, not on the rate.)
- **Pressure** (for gases): **higher pressure** squeezes gas molecules closer (higher concentration) → **faster**. No effect on reactions of solids and liquids only.
- **Temperature:** **higher temperature → particles move faster, collide more often and, above all, more of them have energy ≥ the activation energy → faster rate**. A rise of **10 °C roughly doubles** the rate of many reactions. (Food is kept in a refrigerator to slow decay; cooking is faster in a pressure cooker.)
- **Surface area (particle size):** **powders react faster than lumps** because more surface is exposed for collisions: powdered marble reacts faster with HCl than marble chips; **coal dust and flour dust can explode**; chewing food helps digestion.
- **Catalyst:** a **substance that increases the rate of a reaction without itself being used up (chemically unchanged at the end)**. It provides an **alternative pathway (route) with a lower activation energy**, so more collisions are effective.
  - A catalyst does **not** change ΔH, the yield or the position of equilibrium; it speeds up forward and backward reactions equally, so equilibrium is reached sooner. Only a small amount is needed; it may change physically (e.g. MnO₂ becomes finer). Catalysts are **specific**.
  - Examples: **MnO₂** for the decomposition of **H₂O₂** (\(\mathrm{2H_{2}O_{2} \longrightarrow 2H_{2}O + O_{2}}\)) and of KClO₃; **iron** in the **Haber process** (NH₃); **vanadium(V) oxide (V₂O₅)** or platinum in the **Contact process** (SO₃); **platinum** (Pt–Rh gauze) in the **Ostwald process** (oxidation of NH₃ to NO); **nickel** in the **hydrogenation of oils** to margarine; **enzymes** (biological catalysts: zymase in fermentation, amylase on starch); **concentrated H₂SO₄** in esterification; **aluminium oxide/silica** in cracking; **copper** in some oxidations; **platinum, palladium and rhodium** in **catalytic converters**.
  - **Negative catalysts (inhibitors)** slow reactions (e.g. **glycerol or propane-1,2,3-triol** and phosphoric acid slow down the decomposition of H₂O₂; antioxidants in food). **Catalyst poisons** (arsenic, lead) stop catalysts working. **Promoters** improve catalysts (molybdenum or K₂O/Al₂O₃ with iron in the Haber process).
  - **Homogeneous catalysts** are in the same phase as reactants (enzymes in solution, H⁺ ions); **heterogeneous** catalysts are in a different phase (solid iron with gases).
- **Light:** speeds up **photochemical reactions**: **photosynthesis**, reaction of **hydrogen and chlorine** (explodes in sunlight), chlorination of methane, **decomposition of silver halides** (photography: \(\mathrm{2AgBr \longrightarrow 2Ag + Br_{2}}\)), bleaching of dyes. (This is why some chemicals (AgNO₃, H₂O₂, HNO₃) are stored in brown bottles.)
- **Nature of reactants:** ionic reactions in solution are very fast (precipitation, neutralisation); reactions that break strong covalent bonds are slower; more reactive metals react faster (K > Na > Mg > Zn > Fe).

## Arrhenius equation and energy distribution
- **Maxwell–Boltzmann distribution:** at any temperature, particles have a **range of energies**; only those in the "tail" have **E ≥ Ea**. At higher temperature, the curve **flattens and shifts right**, and the **fraction with E ≥ Ea increases greatly**. A catalyst lowers Ea, so more particles in the same curve qualify.
- **Arrhenius equation: k = A e^(−Ea/RT)**, where **k = rate constant**, **A = frequency (pre-exponential) factor**, **Ea = activation energy**, **R = 8.314 J/(mol K)**, **T = absolute temperature**. So: **higher T → larger k (faster)**; **lower Ea → larger k (faster)**. Log form: **ln k = ln A − Ea/(RT)**; a plot of **ln k against 1/T** is a straight line of slope **−Ea/R**.
- **Rate law (in brief):** rate = k[A]ˣ[B]ʸ; x and y are the orders of reaction, found by experiment. For a first-order reaction, doubling [A] doubles the rate; for second order, it quadruples the rate.

## Common traps
- **Rate is fastest at the start** and falls as reactants are used up; **gradient = rate**.
- **Catalysts lower the activation energy by giving another route**; they do **not** change ΔH, the yield or the equilibrium position, and are not used up.
- **Temperature mainly works by giving more particles enough energy (≥ Ea)**, not only by more collisions.
- **Powders react faster** (greater surface area). **Pressure affects only gases.**
- **Na₂S₂O₃ + HCl → yellow sulphur precipitate**: rate ∝ 1/time for the cross to disappear.
- **MnO₂ catalyses H₂O₂; iron for Haber; V₂O₅ for Contact; Pt for Ostwald; Ni for hydrogenation; enzymes in living things.**
- **k = A e^(−Ea/RT).**

## Quick revision
- Rate = change ÷ time; measuring by gas volume, mass loss, precipitate, colour.
- Rate curves: steep, then level; gradient = rate.
- Collision theory; activation energy; activated complex.
- Factors: concentration, pressure, temperature, surface area, catalysts, light, nature of reactants.
- Catalysts: examples, inhibitors, poisons, promoters.
- Energy distribution; Arrhenius equation k = A e^(−Ea/RT).

=== Easy ways to remember ===
## In one minute
- Particles must **hit each other hard enough** (activation energy) and the right way round.
- More **crowding** (concentration, pressure), more **speed** (temperature), more **surface** (powder) or a **shortcut** (catalyst) → faster.
- Rate graphs: **steep at first, then flat** when it's finished.

=== Step: Measuring rate ===
## Measuring 🧠 "Watch the gas, the mass, or the cloud"
- **Gas:** collect CO₂ or H₂ in a syringe at intervals.
- **Mass:** balance reading drops as gas escapes.
- **Cloud:** Na₂S₂O₃ + HCl → yellow sulphur hides a cross; **rate ∝ 1/time**.
- Graph: **steepest at the start**, levels off at the end; **slope = rate**. Average rate = 60 cm³ ÷ 30 s = 2 cm³/s.

=== Step: Collision theory ===
## Collisions 🧠 "Hit often, hit hard, hit right"
- Particles must **collide** with energy **≥ activation energy (Ea)** and the **right orientation**.
- **Ea** = the energy hump on the profile diagram.
- More effective collisions per second = faster rate.

=== Step: What speeds reactions up ===
## Five factors 🧠 "C-P-T-S-C: Concentration, Pressure, Temperature, Surface, Catalyst"
- **Concentration/pressure ↑** → more crowded → more collisions.
- **Temperature ↑** → faster particles and many more with energy ≥ Ea; +10 °C ≈ double rate.
- **Surface area ↑** (powder) → more exposed particles; dust explosions.
- **Light** speeds photochemical reactions (H₂ + Cl₂, AgBr, photosynthesis).

=== Step: Catalysts and Arrhenius ===
## Catalysts 🧠 "A catalyst is a tunnel through the hill"
- Catalyst: **lower Ea route**, not used up, **no change to ΔH or yield**.
- **MnO₂** (\(\mathrm{H_{2}O_{2} \longrightarrow O_{2}}\)), **iron** (Haber), **V₂O₅** (Contact), **platinum** (Ostwald, converters), **nickel** (margarine), **enzymes** (life).
- Inhibitors slow reactions; poisons (arsenic) kill catalysts; promoters help them.
- **k = A e^(−Ea/RT)**: higher T or lower Ea → bigger k → faster.

## Quick summary
- Rate = change ÷ time; rate curves and gradients.
- Collision theory and activation energy.
- Concentration, pressure, temperature, surface area, light, nature.
- Catalysts, inhibitors; Arrhenius equation.

## Quick revision: memory hooks
- 🧠 **"CATS speed reactions": Concentration, Area, Temperature, Speeders (catalysts)** — plus light.
- 🧠 **"Collide, with Energy, the right Way."**
- 🧠 **"Catalysts cut the hill, not the depth"** — lower Eₐ, same ΔH.
- 🧠 **"Ten degrees, double speed."**
- 🧠 **"Powder reacts faster than lumps."**
"""

N['Chemical equilibria'] = r"""
## Reversible reactions and dynamic equilibrium
- A **reversible reaction** can go **in both directions** (forward and backward) under the same conditions; shown by **⇌**. Examples:
  - **\(\mathrm{N_{2}(g) + 3H_{2}(g)}\) \(\rightleftharpoons \mathrm{2NH_{3}(g)}\)** (Haber process);
  - **\(\mathrm{2SO_{2}(g) + O_{2}(g)}\) \(\rightleftharpoons \mathrm{2SO_{3}(g)}\)** (Contact process);
  - \(\mathrm{H_{2}(g) + I_{2}(g) \rightleftharpoons 2HI(g)}\);
  - N₂O₄(g) (colourless) ⇌ 2NO₂(g) (brown);
  - \(\mathrm{CaCO_{3}(s)}\) \(\rightleftharpoons \mathrm{CaO(s) + CO_{2}(g)}\) (in a closed container);
  - \(\mathrm{NH_{4}Cl(s)}\) \(\rightleftharpoons \mathrm{NH_{3}(g) + HCl(g)}\) (heating ammonium chloride);
  - CuSO₄·5H₂O (blue) ⇌ CuSO₄ (white) + 5H₂O;
  - esterification: \(\mathrm{CH_{3}COOH + C_{2}H_{5}OH}\) \(\rightleftharpoons \mathrm{CH_{3}COOC_{2}H_{5} + H_{2}O}\);
  - 2CrO₄²⁻ (yellow) + 2H⁺ ⇌ Cr₂O₇²⁻ (orange) + H₂O.
- **Dynamic equilibrium:** in a **closed system**, a reversible reaction reaches a state where **the rate of the forward reaction equals the rate of the backward reaction**, so the **concentrations of reactants and products remain constant** (not necessarily equal). The reactions do not stop: both continue at equal rates (hence "dynamic"). Macroscopic properties (colour, pressure, density) stay constant.
- Equilibrium can be reached **from either direction** (starting with reactants or with products).

## Le Chatelier's principle
- **If a system in equilibrium is subjected to a change (in concentration, pressure or temperature), the equilibrium position shifts in the direction that tends to oppose (annul) the change.**
- **Concentration:**
  - **adding a reactant** (or removing a product) shifts equilibrium **to the right** (more product);
  - adding a product shifts it to the left. E.g. in 2CrO₄²⁻ + 2H⁺ ⇌ Cr₂O₇²⁻ + H₂O, adding acid makes the solution **orange**; adding alkali (removes H⁺) makes it **yellow**.
- **Pressure** (gases only):
  - **increasing pressure shifts equilibrium to the side with fewer moles (molecules) of gas**; decreasing pressure favours the side with more moles;
  - \(\mathrm{N_{2} + 3H_{2} \rightleftharpoons 2NH_{3}}\) (4 moles → 2 moles): **high pressure favours ammonia**;
  - \(\mathrm{2SO_{2} + O_{2} \rightleftharpoons 2SO_{3}}\) (3 → 2): high pressure favours SO₃;
  - \(\mathrm{N_{2}O_{4} \rightleftharpoons 2NO_{2}}\) (1 → 2): high pressure favours N₂O₄ (paler);
  - **\(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\) (2 → 2) and \(\mathrm{N_{2} + O_{2} \rightleftharpoons 2NO}\): pressure has no effect** (equal moles of gas on both sides).
- **Temperature:**
  - **raising the temperature favours the endothermic direction** (absorbs the added heat); **lowering it favours the exothermic direction**;
  - \(\mathrm{N_{2} + 3H_{2} \rightleftharpoons 2NH_{3}}\), **ΔH = −92 kJ/mol** (exothermic forward): **low temperature favours ammonia** (higher yield), but the rate is then too slow, so a compromise **moderate temperature** (about **450 °C**) is used with a catalyst;
  - \(\mathrm{N_{2}O_{4} \rightleftharpoons 2NO_{2}}\) is endothermic forward: heating makes the mixture **darker brown**; cooling makes it paler;
  - temperature is the **only** factor that changes the **value of the equilibrium constant**.
- **Catalyst: no effect on the position of equilibrium** or the yield; it speeds up forward and backward reactions equally, so equilibrium is **reached faster**.
- **Inert gas** added at constant volume: no effect on the position.

## Industrial applications
- **Haber process (ammonia):** \(\mathrm{N_{2}(g) + 3H_{2}(g)}\) \(\rightleftharpoons \mathrm{2NH_{3}(g)}\); ΔH = −92 kJ/mol.
  - Conditions: **finely divided iron catalyst** (promoted with K₂O/Al₂O₃ or molybdenum), temperature **about 400–450 °C**, pressure **about 200–250 atm**, nitrogen and hydrogen in the ratio **1 : 3**.
  - Ammonia is removed by **liquefying (cooling)** it, which shifts the equilibrium to the right; unreacted gases are recycled. Yield per pass is about 15%.
  - Nitrogen comes from **liquid air**; hydrogen from **natural gas (methane) and steam** or the water gas reaction.
- **Contact process (sulphuric acid):** \(\mathrm{2SO_{2}(g) + O_{2}(g)}\) \(\rightleftharpoons \mathrm{2SO_{3}(g)}\); ΔH = −197 kJ (−98 kJ per mole of SO₃).
  - Conditions: **vanadium(V) oxide (V₂O₅) catalyst** (platinum was used before, but it is expensive and easily poisoned), temperature **about 450 °C**, pressure **1–2 atm** (yield is already about 98%, so high pressure is not worth its cost), excess air.
  - SO₃ is **absorbed in concentrated H₂SO₄** to form **oleum (H₂S₂O₇)**, which is then diluted with water: \(\mathrm{H_{2}S_{2}O_{7} + H_{2}O \longrightarrow 2H_{2}SO_{4}}\). SO₃ is **not dissolved directly in water** because the reaction is very exothermic and forms a corrosive acid mist.
- **Ostwald process (nitric acid):** \(\mathrm{4NH_{3} + 5O_{2} \rightleftharpoons 4NO + 6H_{2}O}\) over **platinum–rhodium gauze** at about **900 °C**; NO is oxidised to NO₂, which is absorbed in water with air to give HNO₃.
- **Esterification:** removing water or using excess alcohol/acid increases the yield of ester.
- **Choosing conditions:** a **compromise** between **yield** (equilibrium) and **rate** (speed), plus **cost and safety**.

## The equilibrium constant
- For the general reaction **aA + bB ⇌ cC + dD**, the **equilibrium law** gives:
  - **Kc = [C]ᶜ[D]ᵈ ÷ ([A]ᵃ[B]ᵇ)**, where [ ] means concentration in **mol/dm³** at equilibrium;
  - for gases, **Kp** uses partial pressures.
- Examples:
  - \(\mathrm{N_{2} + 3H_{2} \rightleftharpoons 2NH_{3}}\): **Kc = [NH₃]² ÷ ([N₂][H₂]³)**, units **mol⁻² dm⁶**.
  - \(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\): **Kc = [HI]² ÷ ([H₂][I₂])**, no units.
  - \(\mathrm{2SO_{2} + O_{2} \rightleftharpoons 2SO_{3}}\): Kc = [SO₃]² ÷ ([SO₂]²[O₂]).
  - **Pure solids and pure liquids are left out** of the expression: \(\mathrm{CaCO_{3}(s)}\) \(\rightleftharpoons \mathrm{CaO(s) + CO_{2}(g)}\) → **Kc = [CO₂]**.
- **Meaning:** a **large K (≫ 1)** means equilibrium lies to the **right** (mostly products); a **small K (≪ 1)** means it lies to the **left** (mostly reactants).
- **K depends only on temperature:** for an **exothermic** forward reaction, **K decreases as temperature rises**; for an endothermic forward reaction, K increases with temperature. **Concentration, pressure and catalysts do not change K.**
- **Example calculation:** for \(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\) at equilibrium, [H₂] = 0.1, [I₂] = 0.1, [HI] = 0.7 mol/dm³: Kc = 0.7² ÷ (0.1 × 0.1) = 0.49 ÷ 0.01 = **49**.
- **Example 2:** 1 mol H₂ and 1 mol I₂ in a 1 dm³ flask; 0.8 mol HI at equilibrium → 0.4 mol of each reacted, leaving 0.6 mol H₂ and 0.6 mol I₂: Kc = 0.8² ÷ (0.6 × 0.6) = **1.78**.
- **Reverse reaction:** K(reverse) = 1 ÷ K(forward).
- **Relation to free energy:** \(\Delta G^\circ = -RT \ln K\): a negative ΔG° gives K > 1.

## Common traps
- **Dynamic equilibrium: forward rate = backward rate**; concentrations are constant, **not equal**; needs a **closed system**.
- **Le Chatelier: the system opposes the change.**
- **Pressure ↑ → side with fewer gas moles**; no effect if gas moles are equal (\(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\)).
- **Temperature ↑ → endothermic direction.** For exothermic reactions (Haber, Contact), heating **lowers the yield** and **lowers K**.
- **A catalyst does not change the yield or K**; it only gets you to equilibrium faster.
- **Only temperature changes K.**
- **Haber: iron, 450 °C, 200 atm, N₂ : H₂ = 1 : 3. Contact: V₂O₅, 450 °C, 1–2 atm; SO₃ absorbed in conc. H₂SO₄ (oleum).**
- **Leave solids and pure liquids out of Kc.**

## Quick revision
- Reversible reactions; dynamic equilibrium (equal rates, constant concentrations, closed system).
- Le Chatelier: concentration, pressure (gas moles), temperature (endothermic direction); catalyst has no effect on position.
- Haber (iron, 450 °C, 200 atm), Contact (V₂O₅, 450 °C, oleum), Ostwald (Pt, 900 °C).
- Kc = [products]^coefficients ÷ [reactants]^coefficients; large K favours products; only temperature changes K.

=== Easy ways to remember ===
## In one minute
- At **equilibrium both reactions keep going at the same speed**, so nothing seems to change.
- **Le Chatelier = the stubborn system**: whatever you do, it pushes back.
- **Kc = products over reactants**, each to the power of its number in the equation; **only temperature changes K**.

=== Step: Dynamic equilibrium ===
## Balance 🧠 "Two escalators at the same speed"
- Reversible reactions: **⇌** (\(\mathrm{N_{2} + 3H_{2} \rightleftharpoons 2NH_{3}}\); \(\mathrm{2SO_{2} + O_{2} \rightleftharpoons 2SO_{3}}\); \(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\)).
- **Dynamic equilibrium:** forward rate = backward rate; amounts **constant**, not equal; **closed system**.
- Can be reached from either side.

=== Step: Le Chatelier's principle ===
## Push back 🧠 "Add it, it's used; squeeze it, it shrinks; heat it, it cools itself"
- **Add reactant** → shifts right (more product). Remove product (liquefy NH₃) → shifts right.
- **Raise pressure** → side with **fewer gas moles** (Haber: 4 → 2, more NH₃). Equal moles (\(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\)) → no effect.
- **Raise temperature** → **endothermic** side. Haber is exothermic, so heat lowers the yield.
- **Catalyst** → no shift, just faster.

=== Step: Industrial processes ===
## Industry 🧠 "Haber: Iron, 450, 200. Contact: Vanadium, 450, low pressure"
- **Haber (NH₃):** iron catalyst, ~450 °C (compromise), ~200 atm, N₂ : H₂ = 1 : 3, NH₃ removed by cooling.
- **Contact (H₂SO₄):** V₂O₅, ~450 °C, 1–2 atm, SO₃ into **conc. H₂SO₄ → oleum**, then add water (not SO₃ directly into water: acid mist).
- **Ostwald (HNO₃):** NH₃ + O₂ over **platinum** at ~900 °C.
- Conditions are a **compromise between yield, rate and cost**.

=== Step: The equilibrium constant ===
## K 🧠 "Products on Top, solids not invited"
- aA + bB ⇌ cC + dD: **Kc = [C]ᶜ[D]ᵈ ÷ [A]ᵃ[B]ᵇ**.
- Haber: **[NH₃]² ÷ [N₂][H₂]³**. \(\mathrm{CaCO_{3} \rightleftharpoons CaO + CO_{2}}\): **Kc = [CO₂]** (solids left out).
- **Big K → mostly products; small K → mostly reactants.**
- \(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\): 0.7² ÷ (0.1 × 0.1) = **49**.
- **Only temperature changes K**; for exothermic reactions K falls when heated.

## Quick summary
- Reversible reactions; dynamic equilibrium.
- Le Chatelier: concentration, pressure, temperature; catalysts don't shift it.
- Haber, Contact and Ostwald conditions.
- Kc expression and meaning; only temperature changes K.

## Quick revision: memory hooks
- 🧠 **"Equilibrium = equal rates, not equal amounts."**
- 🧠 **"Le Chatelier is a contrarian":** whatever you do, it does the opposite.
- 🧠 **"Squeeze → fewer gas molecules."**
- 🧠 **"Heat helps the endothermic side."**
- 🧠 **"Catalyst: faster, not further."**
- 🧠 **"K = Products over Reactants; solids sit out; only temperature changes K."**
"""
