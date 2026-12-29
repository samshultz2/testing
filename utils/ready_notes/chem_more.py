"""Chemistry: facts the real past questions test, added to the notes' sections.
{part: {section heading: markdown}}; a heading the part doesn't have becomes a
new section (see compose.add_facts)."""

MORE = {}

MORE['Acids, bases and salts'] = {
    'Acids': r"""- **Ionisation and strength (exam wording):** a **strong acid ionises (ionizes) completely** in water (HCl, H₂SO₄, HNO₃); a **weak acid ionises only slightly/partially** (CH₃COOH, H₂CO₃). "Strong" and "weak" describe the **extent (degree) of ionisation**, not the concentration.
- **Water is needed for acidity:** **dry HCl gas**, or HCl **dissolved in methylbenzene (toluene)**, has **no effect on litmus** and doesn't conduct: there are no H⁺ ions without water.
- **Typical acid reactions:** with reactive metals → **hydrogen gas**; with carbonates/hydrogencarbonates (marble, CaCO₃) → **CO₂ (effervescence)**; with bases → salt + water (neutralisation). Liberating **ammonia from ammonium salts** is a property of **alkalis**, not acids.
- **A solution of pH 2** is acidic: it **fizzes (effervesces) with magnesium ribbon** (H₂) and with carbonates (CO₂).
- **Neutralisation:** acid + base → salt + water only; the ionic equation is **\(\mathrm{H^{ + } + OH^{-} \longrightarrow H_{2}O}\)** (or \(\mathrm{H_{3}O^{ + } + OH^{-} \longrightarrow 2H_{2}O}\)). Examples: \(\mathrm{NaOH + HCl \longrightarrow NaCl + H_{2}O}\); ethanoic acid + NaOH; HNO₃ + NaOH; **liming acid soil** (CaO/Ca(OH)₂ neutralises soil acid); antacids (Mg(OH)₂, milk of magnesia) for indigestion; toothpaste; bee sting (acid) treated with soap or baking soda, wasp sting (alkaline) with vinegar. In \(\mathrm{CaO + 2HNO_{3}}\) \(\longrightarrow \mathrm{Ca(NO_{3})_{2} + H_{2}O}\), HNO₃ is **behaving as a typical acid**.
- **Conjugate acid–base pairs differ only by a proton (H⁺):** HCl/Cl⁻, H₃O⁺/H₂O, NH₄⁺/NH₃, CH₃COOH/CH₃COO⁻.
- **Amino acids** such as **glycine (aminoethanoic acid)** exist in solution as the zwitterion ⁺H₃NCH₂COO⁻: they can act as **both a weak acid and a weak base**.
- **Preparation of acids (general method):** **acid anhydride + water** (\(\mathrm{SO_{3} + H_{2}O \longrightarrow H_{2}SO_{4}}\); \(\mathrm{CO_{2} + H_{2}O \longrightarrow H_{2}CO_{3}}\); \(\mathrm{P_{4}O_{10} + 6H_{2}O \longrightarrow 4H_{3}PO_{4}}\)); also by displacing a volatile acid with a less volatile one (conc. \(\mathrm{H_{2}SO_{4} + NaCl \longrightarrow HCl}\)).
- An **acid anhydride** is a non-metallic oxide that dissolves in water to give an acid (CO₂, SO₂, SO₃, NO₂, P₄O₁₀); its solution **turns blue litmus red**. Acidic gases/anhydrides can be **dried with conc. H₂SO₄ but not with CaO** (a base, which reacts with them).
- **HCl is unsuitable** for preparing ethanoic acid (by distilling with sodium ethanoate) because it is **too volatile** (it distils over with the product); conc. H₂SO₄ is used instead.
- **Basicity:** **tetraoxophosphate(V) acid (H₃PO₄) is tribasic**, so it is the odd one out among monobasic acids. **Ethanoic (acetic) acid is monobasic, so it forms normal salts only** (no acid salts).
- **Palm wine turns sour** with time because **micro-organisms (yeast and bacteria) ferment** its sugar into ethanol and then **organic acids** (ethanoic and lactic acids).
- **Laboratory safety:** acid (e.g. conc. H₂SO₄) on the skin: **wash at once with plenty of cold running water**, then a dilute solution of sodium hydrogencarbonate. Never use strong alkali on the skin.
- **Heavy chemicals** are those made in very large tonnages: H₂SO₄, HNO₃, HCl, NaOH, Na₂CO₃, NH₃, Cl₂. **Lead(IV) tetraethyl** is a fine chemical (petrol additive), **not** a heavy chemical.""",

    'Bases and alkalis': r"""- **Amphoteric oxides and hydroxides** react with **both acids and alkalis** (behave as acid and base): **ZnO, Al₂O₃, PbO, SnO, BeO** (beryllium oxide) and Zn(OH)₂, Al(OH)₃, Pb(OH)₂. So the **white precipitate of Zn(OH)₂** (or Al(OH)₃, Pb(OH)₂) formed when NaOH is added to a zinc salt **redissolves in excess NaOH** (because it is amphoteric). **CaO, MgO, Na₂O are basic**, not amphoteric.
- **Saponification:** fats/oils + alkali → **soap** + glycerol. Traditional soap is made by boiling **vegetable (palm) oil with plant (wood) ash extract**, which contains potassium hydroxide/carbonate.""",

    'Indicators': r"""- **Litmus is purple in a neutral solution** (red in acid, blue in alkali), so the end point of HCl + NaOH with litmus is **purple**.
- **pH curves (titration graphs):** a weak acid vs strong base gives an end point (steep part) **above 7**; a strong acid vs weak base, **below 7**; strong vs strong, around 7.""",

    'pH and pOH': r"""- **Diluting an acid raises its pH towards 7** (fewer H⁺ per dm³); diluting an alkali lowers its pH towards 7. E.g. a solution of pH 6 has its pH increased on dilution.
- **Equal concentrations (e.g. 0.5 M) of HCl and CH₃COOH:** **ethanoic acid has the higher pH** (it is weak, so fewer H⁺). H₂SO₄ (dibasic) has the lowest pH.
- **Order of acidity (most acidic first):** hydrochloric acid (pH ≈ 1) > ethanoic acid (≈ 3) > sodium chloride solution (7) > milk of magnesia (≈ 10) > sodium hydroxide (≈ 13).
- **Mixing:** 25 cm³ of 0.05 M H₂SO₄ (0.00125 mol, 0.0025 mol H⁺) with 25 cm³ of 0.1 M NaOH (0.0025 mol OH⁻) is exactly neutral; with more OH⁻ than H⁺ the result has **pH > 7**. Always compare **moles of H⁺ with moles of OH⁻** (remember H₂SO₄ gives 2H⁺).
- **Distinguishing strong from weak acids** (same concentration): **pH** (weak is higher), **conductivity** (weak is lower), and **rate of reaction with Mg or marble** (weak is slower). Starch–iodide paper does **not** distinguish them (it tests for oxidising agents).""",

    'Conductance of strong and weak acids and bases': r"""- The conductivity of an acid solution depends on the **number (amount) of ions present and their mobilities** (H⁺ is the fastest ion). Order of increasing conductivity: **methylbenzene (C₆H₅CH₃, a non-electrolyte) < CH₃COOH (weak) < HCl (strong)**.
- When **acids conduct**, they are decomposed and **hydrogen is liberated at the cathode** (not the anode).""",

    'Salts': r"""- **Choosing a method of preparing a salt** depends on its **solubility in water** (and, for some, its **stability to heat**):
  - **soluble salts:** acid + metal, acid + insoluble base/carbonate (excess solid, filter, evaporate, crystallise), or **titration** (acid + alkali) for sodium, potassium and ammonium salts — so **sodium trioxocarbonate(IV) is not made by precipitation**;
  - **insoluble salts: precipitation (double decomposition)** — mix **two soluble salt solutions**, one containing the metal ion and the other the acid radical, then filter, wash and dry: **AgCl** (AgNO₃ + NaCl), **BaSO₄**, **PbSO₄**, **PbCl₂**, **CaCO₃**, PbI₂;
  - **direct combination (synthesis):** e.g. FeCl₃ (iron + chlorine), anhydrous AlCl₃.
- **Acid salts** contain replaceable hydrogen: **KHSO₄, NaHSO₄, NaHCO₃, NaHS, NaH₂PO₄, Ca(HCO₃)₂**. H₂SO₄ + KOH → **KHSO₄** + H₂O is a (partial) neutralisation. NaHSO₄ solution is acidic: it **turns blue litmus red**.
- **Uses of salts:** **MgSO₄ (Epsom salt) is a laxative (purgative)**; **silver halides (AgCl, AgBr) are used in photography** because they are **light-sensitive** — sensitivity **AgCl > AgBr > AgI**; CaSO₄ (plaster of Paris) for casts; NaHCO₃ in baking powder and antacids; CuSO₄ in fungicides (Bordeaux mixture); KNO₃ in gunpowder.
- **Aluminium oxide is an oxide, not a salt.**
- **Water in salts:**
  - **hygroscopic:** absorbs moisture from the air **without dissolving** (conc. H₂SO₄, CaO, CuO, anhydrous CuSO₄);
  - **deliquescent:** absorbs moisture from the air **and dissolves in it** to form a solution: **CaCl₂, NaOH, KOH, FeCl₃, MgCl₂, ZnCl₂, P₄O₁₀**;
  - **efflorescent:** **gives out (loses) its water of crystallisation to the atmosphere**: Na₂CO₃·10H₂O (washing soda), Na₂SO₄·10H₂O (Glauber's salt). Metals such as **aluminium are not hygroscopic**.
- **Testing anions with lead(II) nitrate:** a black precipitate (PbS) identifies **sulphide** alone; carbonate and sulphate both give white precipitates.""",

    'Acid–base titrations': r"""- **Apparatus for volumetric analysis:** burette, pipette, volumetric (standard) flask, conical flask, measuring cylinder, retort stand, white tile. A **desiccator** (for drying) and a **test tube** (not graduated) are **not** used to measure volumes.
- **A good primary standard** (to make a standard solution): **high purity**, **stable** in air (not hygroscopic, not deliquescent, doesn't absorb CO₂), **soluble in water**, and a **high (not low) molar mass** (reduces weighing errors). E.g. anhydrous Na₂CO₃, ethanedioic acid; **NaOH is not** a primary standard (absorbs water and CO₂).""",

    'Hydrolysis of salts': r"""- **Salts that hydrolyse:** those of a **weak acid or a weak base**. **AlCl₃ and NH₄Cl** (strong acid + weak base) give **acidic** solutions; **Na₂CO₃, NaHCO₃, CH₃COONa** (weak acid + strong base) give **alkaline** solutions (so "NaHCO₃, pH < 6" is wrong: its pH is about 8); NaCl, KNO₃ (strong + strong) are neutral.
- **At the equivalence point:** HCl + Mg(OH)₂ (strong acid + weak base) gives **pH < 7**; CH₃COOH + NaOH gives pH > 7; HCl + NaOH gives pH 7.""",
}


MORE['Separation and purification'] = {
    'Elements, compounds and mixtures': r"""- **Chemistry** is the branch of science that deals with the **nature, composition and properties of substances and how one substance can be changed into another**.
- **Mixtures** (no fixed formula, components keep their properties, separable by physical means): **air, sea-water, bronze, brass, steel, soil, palm wine, crude oil, milk, ink, blood**. **Air and bronze cannot be represented by a chemical formula.** **Mercury, sodium chloride, water and sugar are pure substances (not mixtures).**
- **A mixture differs from a compound** because the constituents of a **compound are chemically bound together in a fixed ratio**, while those of a **mixture are not chemically combined** (any proportion).
- **Homogeneous mixture:** uniform composition throughout (salt solution, air, alloys). **Heterogeneous mixture:** **composition is not uniform** (sand + water, oil + water, soil).""",

    'Physical and chemical changes': r"""- **Physical changes** (no new substance, easily reversed): melting, boiling, **liquefaction**, evaporation, condensation, **dissolving salt or sugar in water** (the salt **can be recovered by evaporating the water**), **stirring sodium carbonate in water**, magnetising iron, sublimation of iodine, crystallisation, **allotropic changes** (e.g. rhombic ⇌ monoclinic sulphur) are usually classed as physical.
- **Chemical changes:** new substance formed: rusting, burning, fermentation, cooking, decay.""",

    'Pure and impure substances; criteria of purity': r"""- **Criteria of purity:** a **pure solid melts sharply (over a narrow range)** at a fixed temperature; a pure liquid boils at a fixed temperature. An **impure** substance **melts over a wide range** and at a **lower** temperature.
- **Impurities lower (depress) the melting/freezing point and raise (elevate) the boiling point.** Adding **NaCl to water lowers its freezing point and raises its boiling point**; this is why **salt is spread on icy roads** in cold countries (below 273 K): it **lowers the freezing point** of the ice so it melts.
- The **normal boiling point** of a liquid is the temperature at which its **vapour pressure equals the atmospheric (external) pressure** (760 mmHg). **Lowering the external pressure lowers the boiling point** (water boils below 100 °C on a mountain or under reduced pressure); raising it raises the boiling point (pressure cooker). On vapour pressure curves, the liquid with the **lowest vapour pressure at a given temperature has the highest boiling point**.
- A mixture of two miscible liquids (e.g. a little trichloromethane, b.p. 60 °C, in ethanol, b.p. 78 °C) boils **between** the two boiling points (60–78 °C).
- **Order of melting points:** molecular solids low (sulphur ~115 °C) < ionic (NaCl 801 °C) < giant covalent (**diamond ~3550 °C**). Of the common liquids, **tetrachloromethane (CCl₄, 77 °C)** boils lower than water.""",

    'Separation techniques': r"""- **Separating mixtures of solids** uses differences in **solubility**, **sublimation**, magnetism, density or particle size — **not molar mass**.
  - **Sand + ammonium chloride + sodium chloride:** **sublimation** (removes NH₄Cl), then **add water (dissolution)**, **filtration** (removes sand), then **evaporation** (NaCl). Same for **NaCl + sand + iodine**, and for NaCl + NH₄Cl + BaSO₄ (sublimation, then water and filtration).
  - **NaCl + CaCO₃** (or Na₂CO₃ + CaCO₃): **dissolve in water and filter** (CaCO₃ is insoluble): based on solubility.
  - **Sugar + sulphur:** dissolve in water, filter (sulphur stays), evaporate (sugar).
  - **Iron + sulphur:** dissolve the sulphur in **carbon disulphide (CS₂) or benzene/methylbenzene** (sulphur is soluble in these) or use a **magnet** for the iron. **Iodine + sulphur:** treat with a solvent that dissolves only one of them.
- **Insoluble product of a precipitation** (e.g. AgCl from AgNO₃ + NaCl): **filter, wash and dry**.
- **Recrystallisation** gives the **purest solids** (drugs and fine chemicals); **drug making** needs crystallisation most. **NaCl crystallises without water of crystallisation** (CuSO₄·5H₂O, Na₂CO₃·10H₂O have water of crystallisation).
- **Fractional distillation** (e.g. of petroleum, liquid air) involves repeated **evaporation and condensation** in a fractionating column. Pure ethanol (>95%) from palm wine: **fractional distillation with a dehydrating agent** (CaO). **Methanoic acid + water** (similar boiling points, miscible): **extractive distillation**, or **neutralise with NaOH then distil** off the water.
- **Chromatography** separates components that **move at different speeds (rates of migration)** through the stationary phase, because of their different **solubility in the solvent** and **adsorption** on the paper/column. Used to identify **food colourings, dyes in ink**, amino acids, drugs; the record is a **chromatogram**.
- **Adsorption:** the **cigarette filter reduces nicotine by adsorption**; charcoal decolourises sugar solutions.
- **Salting out:** **sodium chloride separates soap from glycerol** (soap is less soluble in brine).
- **Water treatment:** screening, **alum (potash alum) coagulates small particles of mud (coagulation)**, sedimentation, sand filtration, **chlorination** (kills germs), aeration. **Neutralisation is not a step** in domestic water treatment.""",
}

MORE['Electrolysis'] = {
    'Electrolytes and electrolysis': r"""- **Metals conduct by mobile (free) electrons** and are not changed; **electrolytes conduct by mobile ions** and are **decomposed**. **Strong electrolytes dissociate completely** into ions (NaCl, NaNO₃, HCl, NaOH, **sodium methanoate (formate)**, **sodium ethanoate (acetate)**, all alkali-metal salts); weak electrolytes only partly (ethanoic acid, ammonia solution). **Glucose (C₆H₁₂O₆), sugar, ethanol, urea and kerosene are non-electrolytes.**
- One mole of **NaNO₃** gives 2 moles of ions; Na₂SO₄ gives 3; CaCl₂ gives 3: compare the **number of ions per formula** to find which gives the most ions.
- For a weak electrolyte, molar conductivity rises on dilution, but the **conductivity of a solution decreases as its concentration (number of ions per volume) decreases**.
- **At the anode, oxidation always takes place** (anions **lose electrons**: the anode is **deficient in electrons**, connected to the + terminal); **at the cathode, reduction** (cations gain electrons). Negative ions are discharged at the anode by losing electrons to become neutral atoms/molecules.
- **In the extraction of sodium from fused NaCl (Downs cell)**, the anode is **graphite or platinum because chlorine does not attack it**, and **KF or CaCl₂ is added to lower the melting (fusion) temperature** of the NaCl. **Very reactive metals** (those that react explosively with air and dilute acids: K, Na, Ca, Mg, Al) are extracted by **electrolysis of their fused (molten) salts**.""",

    'Preferential discharge of ions': r"""- Of two cations of the same concentration, the one **with the stronger tendency to accept electrons** (lower in the electrochemical series) is discharged first at the cathode. Na⁺ and K⁺ both have a very low tendency to accept electrons, so H⁺ (from water) is discharged instead in aqueous solutions.""",

    'Electrolysis of some electrolytes': r"""- **Dilute** NaCl, **dilute HCl** (very dilute), **NaOH** and **H₂SO₄** solutions with inert (Pt/graphite) electrodes: **hydrogen at the cathode, oxygen at the anode** (2 : 1): effectively the electrolysis of water.
- **Concentrated NaCl (brine), inert electrodes:** **hydrogen at the cathode, chlorine at the anode** (\(\mathrm{2Cl^{-} \longrightarrow Cl_{2} + 2e^{-}}\)); **sodium hydroxide** is left in solution. Concentrated HCl: H₂ and Cl₂.
- **CuSO₄ with platinum electrodes:** copper at the cathode, **oxygen at the anode**; the solution round the anode becomes **acidic (litmus turns red)** as H⁺ ions accumulate (H₂SO₄ forms).
- **CuSO₄ with copper electrodes:** copper deposited at the cathode, the **anode dissolves** (Cu → Cu²⁺ + 2e⁻); a bulb in the circuit lights; the copper "disappears" from the anode.""",

    "Faraday's laws of electrolysis": r"""- **Charge needed per mole of metal = (charge on the ion) faradays:** 1 F deposits 1 mole of Ag (Ag⁺) or Na; **2 F** for 1 mole of Cu (Cu²⁺); **3 F for 1 mole of Al from AlCl₃ (Al³⁺)**.""",

    'Uses of electrolysis': r"""- **Electroplating** (e.g. silver-plating spoons): the **spoon (object) is the cathode**, the **anode is a rod of the plating metal (silver)**, the **electrolyte is a soluble salt of that metal** (e.g. AgNO₃). Same for **tin plating** (soluble tin salt, object as cathode). The iron scale pan of a chemical balance is copper-plated because **copper is less susceptible to corrosion** than iron.
- **Purifying (refining) crude copper:** the **crude copper is made the anode**, pure copper the cathode, in CuSO₄ (or CuCl₂) solution.""",

    'Electrochemical cells and the electrochemical series': r"""- **Displacement:** a **more electropositive metal displaces a less electropositive one** from a solution of its salt. A metal M that **displaces zinc** from ZnCl₂ is **more electropositive than zinc**. **Excess zinc in blue CuSO₄** gives a **colourless** solution (ZnSO₄) and copper: zinc is more electropositive than copper; the **electrons flow from zinc to copper ions** (not towards the zinc rod). **Copper is displaced by most metals** because it is **low (near the bottom) in the activity series**. An **aluminium spoon** in iron(II) nitrate: the **spoon is oxidised** and Fe²⁺ is **reduced** to iron. With oxidation potentials Mg +2.37 V and Al +1.66 V, **Mg displaces (replaces) Al**.
- **Electropositivity decreases down the electrochemical series** (K, Na, Ca, Mg, Al, Zn, Fe, Sn, Pb, H, Cu, Hg, Ag, Au).
- **Halogens:** a more reactive halogen displaces a less reactive one: F₂ > Cl₂ > Br₂ > I₂. So **\(\mathrm{Cl_{2} + 2NaF \longrightarrow 2NaCl + F_{2}}\) is not feasible** (chlorine cannot displace fluorine).
- **In a galvanic cell the zinc electrode is the negative pole (anode): it produces (releases) electrons** (Zn → Zn²⁺ + 2e⁻). In the **dry Leclanché cell, the zinc container is the anode** (negative) and the carbon rod the cathode.
- **Hydrogen fuel cell:** H₂ is oxidised at the anode; **protons (H⁺) pass through the membrane** (electrolyte) to the cathode, where they combine with O₂ to form water; electrons flow through the external circuit.""",

    'Corrosion and its prevention': r"""- **Rusting needs both oxygen (air) and moisture (water)**; rust is **hydrated iron(III) oxide**, Fe₂O₃·xH₂O. Corrosion affects **electropositive metals**.
- **Aluminium**, though above iron in the series, does not corrode easily because it **forms a thin, protective (inert) layer of oxide** in air.
- **Cathodic protection** (based on the **relative tendencies of metals to be oxidised**): the iron is **made the cathode**, either by connecting it to the negative of a d.c. supply or to a **more reactive (sacrificial) metal** such as zinc or magnesium, which corrodes instead.""",
}

MORE['Aliphatic hydrocarbons'] = {
    'Isomerism': r"""- **Isomers (isomeric compounds)** have the **same molecular formula but different structures**.
- **Geometrical (cis–trans) isomerism** occurs in alkenes with two different groups on each double-bonded carbon, because there is **no free rotation about C=C**: **ClCH=CHCl (1,2-dichloroethene, C₂H₂Cl₂)**, but-2-ene. In the **cis** form the like groups are on the same side; in **trans**, opposite sides. (ClCH=CHCl also has a **positional** isomer, CH₂=CCl₂.)
- **Common names:** (CH₃)₂CHCH₂Br is **isobutyl bromide** (1-bromo-2-methylpropane); (CH₃)₃C– is tertiary-butyl; CH₃CH(CH₃)– is isopropyl.""",

    'Alkanes (paraffins)': r"""- **Substitution** is the typical reaction of alkanes: \(\mathrm{C_{4}H_{10} + Cl_{2}}\) \(\longrightarrow \mathrm{C_{4}H_{9}Cl + HCl}\) (in light).
- **Nucleophilic substitution** in haloalkanes: \(\mathrm{CH_{3}CH_{2}Cl + KCN}\) \(\longrightarrow \mathrm{CH_{3}CH_{2}CN + KCl}\): the **cyanide ion (CN⁻) is a nucleophile** (electron-pair donor attacking the δ+ carbon).
- **Halogen compounds:** **trichloromethane (chloroform, CHCl₃) was used as an anaesthetic**; **trichloroethene and tetrachloroethene are used in dry-cleaning**; CCl₄ as a solvent; CFCs (freons) in refrigerators (they damage the ozone layer).""",

    'Petroleum (crude oil)': r"""- **Petroleum is non-renewable**: it **cannot be regenerated once used up** (it took millions of years to form). **Nigerian crude is "light, sweet"** because of its **low sulphur content** (and low density). **Petrochemistry is applied chemistry.** **Fermentation** is not a petroleum-industry process.
- **Fractions and uses:** refinery gas (C₁–C₄: cooking gas); petrol (C₅–C₁₀); naphtha; **kerosene (paraffin, C₁₁–C₁₆, e.g. C₁₃H₂₈: domestic cooking, lamps, and jet fuel)**; diesel/gas oil; **lubricating oil** (on redistillation gives **Vaseline (petroleum jelly) and paraffin wax**); fuel oil; bitumen.
- **Cracking** breaks **large (long-chain) hydrocarbon molecules into smaller ones** (smaller alkanes + alkenes) by heat (**thermal cracking: decomposition**) or a catalyst; it **yields more petrol (engine fuel)** and alkenes for plastics.
- **Reforming** converts straight-chain alkanes into branched, cyclic or aromatic ones (e.g. **cyclohexane → benzene**; hexane → benzene) to raise the octane number.
- **Knocking (pinking)** is premature explosion of fuel in the engine. **Octane number** measures resistance to knocking: **iso-octane (2,2,4-trimethylpentane) = 100**, **n-heptane = 0** (very prone to knocking). An octane number of 100 means the **knocking tendency is low**. Petrol is graded/treated before sale **to prevent pinking**. **Lead tetraethyl** was the anti-knock additive (now banned: lead pollution); branched alkanes, aromatics, MTBE and ethanol are used instead.""",

    'Alkenes (olefins)': r"""- **Unsaturated compounds** (alkenes such as **hexene**, alkynes) react rapidly with bromine; they are identified by **decolourising bromine water (red-brown → colourless) and acidified KMnO₄ (purple → colourless)**.
- **Dehydration of alcohols** gives alkenes: CH₃CH₂CH₂CH₂OH (butan-1-ol) → but-1-ene, which rearranges largely to the more stable **CH₃CH=CHCH₃ (but-2-ene)**; ethanol → ethene with conc. H₂SO₄ at 170 °C.
- **Markovnikov's rule:** propene + HI → **CH₃CHICH₃** (2-iodopropane).
- **Hardening of oils (making margarine):** **treating the vegetable oil with hydrogen in the presence of a nickel catalyst** (hydrogenation) at about 150–200 °C.""",

    'Polymerisation': r"""- **Polymerisation:** **small molecules (monomers) join to form giant molecules (polymers)**.
- **Addition polymers:** **polyethene** (from ethene, C₂H₄; used for **packaging, bags and electrical insulation**), polypropene, PVC (from chloroethene), **polystyrene** (expanded polystyrene is used for **packaging fragile objects** because it is light and **compressible/shock-absorbing**), perspex, teflon. **Condensation polymers:** nylon, terylene, proteins, starch, cellulose, bakelite (a small molecule such as water is lost). **Fats are not polymers.**
- **Vulcanisation:** heating rubber with **sulphur forms cross-links (sulphur chains) that bind the rubber molecules together**, making it harder, stronger and more elastic.""",

    'Alkynes': r"""- **Ethyne (acetylene)** is made by adding **water to calcium carbide**: \(\mathrm{CaC_{2} + 2H_{2}O}\) \(\longrightarrow \mathrm{C_{2}H_{2} + Ca(OH)_{2}}\). The impure gas is passed through **acidified CuSO₄ to absorb phosphine (PH₃) and H₂S impurities**.
- **Oxyacetylene flame** (ethyne + oxygen): very hot (~3000 °C), **used for cutting and welding metals** because it **gives out a lot of heat**. The **oxy-hydrogen flame** (H₂ + O₂) is also used for welding. (Exam wording: "oxy-ethylene"/oxyacetylene flame for cutting and welding.)
- **Reactions of ethyne:** addition of H₂ (2 moles per mole: ethyne → ethene → ethane; likewise **but-1-yne CH≡C–CH₂–CH₃ takes up 2 moles of H₂**), halogens (takes up **two molecules of Br₂**), and HX: one mole of HI gives **CH₂=CHI**; excess HI gives **CH₃CHI₂** (1,1-diiodoethane). Ethyne also polymerises (to benzene). It does **not undergo esterification** (that is a reaction of acids/alcohols).""",

    'Distinguishing tests for hydrocarbons': r"""- **Ethyne (a terminal alkyne) vs ethene:** **ammoniacal silver nitrate (silver trioxonitrate(V))** gives a white/grey precipitate of silver dicarbide (and ammoniacal copper(I) chloride a red-brown precipitate) with ethyne only.""",
}

MORE['Redox'] = {
    'Definitions of oxidation and reduction': r"""- **Oxidation = loss (removal) of electrons**, gain of oxygen, loss of hydrogen, **increase in oxidation number**. **Reduction = gain of electrons** (e.g. **\(\mathrm{2H^{ + } + 2e^{-} \longrightarrow H_{2}}\)**), loss of oxygen, gain of hydrogen, decrease in oxidation number.
- **When an oxidising agent Y reacts with a reducing agent Z, Y becomes reduced** and Z oxidised.
- **Redox examples:** \(\mathrm{Zn + 2HCl \longrightarrow ZnCl_{2} + H_{2}}\); **\(\mathrm{2FeBr_{2} + Br_{2} \longrightarrow 2FeBr_{3}}\)**; **\(\mathrm{2NO + O_{2} \longrightarrow 2NO_{2}}\)** (N rises from +2 to +4); \(\mathrm{Fe_{2}O_{3} + 3CO \longrightarrow 2Fe + 3CO_{2}}\); zinc in CuSO₄ (the **blue colour disappears** as Cu²⁺ is reduced to copper). **Not redox:** decomposition with no change of oxidation numbers, e.g. **\(\mathrm{Ca(HCO_{3})_{2}}\) \(\longrightarrow \mathrm{CaCO_{3}} +\) \(\mathrm{H_{2}O} +\) \(\mathrm{CO_{2}}\)**, neutralisation, precipitation.
- **Iron(II) → iron(III):** Fe²⁺ → Fe³⁺ + e⁻: **one mole of electrons is lost per mole of Fe²⁺**.
- **Burning/heating in air:** **magnesium (and other metals) increase in mass when heated in air** (they combine with oxygen to form the oxide). **Rusting forms a basic oxide** (iron oxide). **Calcination** is strong heating of ores (often in a limited supply of air) to drive off CO₂ or water; roasting is heating in excess air.
- **Biological redox:** **dehydrogenases** (and oxidases) are oxidation–reduction enzymes.""",

    'Oxidation numbers': r"""- **Worked values:** S is **+4 in H₂SO₃** and SO₂, +6 in H₂SO₄; N is **+3 in HNO₂**, +5 in HNO₃, +2 in NO, +4 in NO₂, −3 in NH₃. **Transition metal order:** V in **\(V_{2}O_{5} = +5\)** < Cr in **K₂Cr₂O₇ = +6** < Mn in **KMnO₄ = +7**.
- In MnO₄⁻ + 8H⁺ + 5Fe²⁺ → Mn²⁺ + 5Fe³⁺ + 4H₂O, **MnO₄⁻ is reduced** (Mn +7 → +2) and Fe²⁺ is oxidised.
- **Hydride ion (H⁻)** is a **reducing agent**: \(\mathrm{H^{-} + H_{2}O \longrightarrow H_{2} + OH^{-}}\) (H goes from −1 to 0).""",

    'IUPAC names from oxidation numbers': r"""- **CCl₄** tetrachloromethane; **CuCO₃** copper(II) trioxocarbonate(IV) (copper(II) carbonate); **Hg₂(NO₂)₂** mercury(I) dioxonitrate(III) (mercury(I) exists as Hg₂²⁺); **LiAlH₄** lithium tetrahydridoaluminate(III); **sodium gallate** with Ga +3: **NaGa(OH)₄** (like sodium aluminate NaAl(OH)₄); **HCOOCH₃** methyl methanoate; **CH≡CH** ethyne.""",

    'Balancing redox equations': r"""- **\(\mathrm{Fe_{2}O_{3} + 3CO \longrightarrow 2Fe + 3CO_{2}}\)** (blast furnace).
- **Aluminium with hot concentrated H₂SO₄:** **\(\mathrm{2Al + 6H_{2}SO_{4}}\) \(\longrightarrow \mathrm{Al_{2}(SO_{4})_{3}} +\) \(\mathrm{6H_{2}O} +\) \(\mathrm{3SO_{2}}\)** (the acid acts as an oxidising agent: SO₂, not H₂, is given off).""",

    'Common oxidising and reducing agents': r"""- **Reduction of metal oxides by hydrogen or carbon** (Bunsen heat): oxides of metals **below zinc** (e.g. CuO, PbO, **Ag₂O**, Fe₂O₃) are reduced; oxides of very reactive metals — **MgO, CaO, Na₂O, Al₂O₃** — are **not** reduced (ZnO only at high temperatures). So MgO (and ZnO in a Bunsen flame) remains unchanged.
- **SO₂ is usually a reducing agent**, but with H₂S it is an **oxidising agent**: **\(\mathrm{SO_{2} + 2H_{2}S \longrightarrow 3S + 2H_{2}O}\)**.
- **Ammonia as a reducing agent:** \(\mathrm{3CuO + 2NH_{3}}\) \(\longrightarrow \mathrm{3Cu + 3H_{2}O + N_{2}}\); \(\mathrm{2NH_{3} + 3Cl_{2} \longrightarrow 6HCl + N_{2}}\); \(\mathrm{4NH_{3} + 3O_{2} \longrightarrow 6H_{2}O + 2N_{2}}\).""",

    'Tests for oxidising and reducing agents': r"""- **A reducing agent decolourises acidified KMnO₄** (purple → colourless) and turns acidified K₂Cr₂O₇ from orange to green. **Alkenes and SO₂, H₂S, Fe²⁺ decolourise it; alkanes (e.g. pentane) do not.**
- **Chlorine turns damp starch–iodide paper blue-black (dark blue):** chlorine **oxidises iodide ions to iodine**, which forms a **blue-black complex with starch**.
- **H₂SO₄ + KIO₃ + KI mixed:** iodate oxidises iodide to **iodine**, so the mixture turns **reddish-brown** (blue-black with starch).
- **Glucose gives a brick-red precipitate with Fehling's (or Benedict's) solution** because it is a **reducing sugar**: it reduces Cu²⁺ to Cu₂O. A positive Fehling's test shows **reducing sugars** (or aldehydes).""",
}

MORE['Solubility'] = {
    'Solutions and solubility': r"""- **Importance of solubility:** it **determines the amount of solute that can dissolve in a given amount of solvent**; applied in **solvent extraction**, crystallisation, and choosing a method of preparing salts.
- **Water is the "universal solvent"**: it dissolves a wide variety of substances because of its **polar** nature (and hydrogen bonding).
- **An unsaturated solution can still dissolve more solute** at that temperature. Adding more salt to a **saturated** solution: the salt **remains undissolved (settles/precipitates) and the solution is unchanged**. A tiny crystal of R (or of an isomorphous substance S) added to a **supersaturated** solution of R makes **crystals of R come out**.
- **Effect of temperature:** increasing temperature generally **increases the solubility of solids** in liquids but **decreases the solubility of gases**. If a solid dissolves **with liberation of heat (exothermic)**, its solubility **decreases** as temperature rises (e.g. Ca(OH)₂, CaSO₄ partly).
- **Solubility of a gas depends on** the nature of the solvent, the nature of the gas, **temperature and pressure** (Henry's law), **not on its "concentration"** as such. **Very soluble gases** for the **fountain experiment**: **ammonia (≈800 cm³ per cm³ of water) and hydrogen chloride (≈450 cm³)**; SO₂ less, CO₂ only about 1 cm³.
- **MgO dissolves only slightly** because its **lattice energy is greater than its hydration energy**.
- **Soluble and insoluble salts:** all **Na⁺, K⁺, NH₄⁺ (e.g. NH₄Cl) and nitrate** salts are soluble; **insoluble: AgCl, PbSO₄, BaSO₄, CaCO₃, CuCO₃** (all carbonates except Na, K, NH₄); **CaSO₄ is sparingly soluble** (least soluble of the common salts listed), so mixing concentrated CaCl₂ and Na₂SO₄ gives a **precipitate** of CaSO₄.
- **Miscibility:** ethanol, ethanoic acid and propanone mix with water in all proportions; **ethyl ethanoate (an ester) is only slightly miscible**.
- Adding **10 cm³ of distilled water** to 10 cm³ of a salt solution **halves its concentration** (decreases it).
- **Deliquescent substances are also hygroscopic** and are used as **drying agents** (e.g. CaCl₂, P₄O₁₀); drying agents work by **hygroscopy** (absorbing water). Loss of water of crystallisation to the air is **efflorescence**.""",

    'Solubility curves': r"""- **Comparing solutes:** plot their **solubility curves on the same axes**. A curve rising steadily shows solubility **increasing steadily with temperature**. **Crystallisation (by cooling) is efficient** for a salt whose solubility **increases considerably** with temperature. Read values at the same temperature to compare (e.g. "at 300 K, Y is twice as soluble as X").
- **Salt on icy roads** (below 273 K) **lowers the melting/freezing point** of the ice.""",

    'Solvents for stains and cleaning': r"""- **Stain removal:** **oil paint and palm oil stains → kerosene (or turpentine)** — the kerosene **dissolves the oil** (and then evaporates easily); **coffee/tea stains → borax solution** (warm); rust and ink → oxalic acid; grease → petrol or carbon tetrachloride; blood → cold water.
- **Soaps and detergents:** the molecule has a **hydrophilic (water-loving, ionic) head and a hydrophobic (water-hating, hydrocarbon) tail**. Soap cleans by **lowering the surface tension** of water and **emulsifying** grease (shaking detergent solution with **palm oil gives an emulsion**). Soap is made by **saponification** (vegetable oil + wood ash solution/NaOH); **concentrated NaCl is added to decrease the solubility of the soap** so it separates (salting out).
- **Soap in hard water** forms **insoluble calcium and magnesium salts (scum)**; in **acidic water** soap is poor because **un-ionised fatty acids** are formed. **Soapless detergents** (e.g. sodium dodecyl sulphate **C₁₂H₂₅OSO₃Na**, alkylbenzene sulphonates) **lather readily even in hard water** (no scum), so they are better for laundry; but some are non-biodegradable.""",

    'True solutions, colloids and suspensions': r"""- **Sols:** **solid particles dispersed in a liquid** (e.g. starch solution, paint, ink); gels (liquid in solid, e.g. jelly); emulsions (liquid in liquid: milk); aerosols (liquid/solid in gas: fog, smoke); foams (gas in liquid).""",
}

MORE['Oxygen-containing organic compounds'] = {
    'Alkanols (alcohols)': r"""- **Hydric classes:** monohydric (one –OH: ethanol), **dihydric** (two –OH: ethane-1,2-diol, glycol), **trihydric** (three –OH: **propane-1,2,3-triol, glycerol**). A structure with two –OH groups on end carbons is **primary and dihydric**.
- **Anti-freeze** in car radiators: water + **ethane-1,2-diol (glycol)** or **propanetriol (glycerol)**.
- **Boiling points of alkanols rise with chain length:** CH₃OH < CH₃CH₂OH < CH₃CH₂CH₂OH < CH₃CH₂CH₂CH₂OH. Alkanols boil higher than alkanes of similar mass (hydrogen bonding).
- **Isomers/homologues:** CH₃CH₂CH₂OH and CH₃CH₂CH(OH)CH₃ have the **same general molecular formula** (CₙH₂ₙ₊₁OH) — they are homologues.
- A compound with –OH and –Cl has **hydroxyl and chloro groups** (functional groups).""",

    'Ethanol: production': r"""- **Fermentation** is the **conversion of sugar (glucose) to ethanol (alcohol) and CO₂ by yeast** (enzyme zymase), without air. A colourless, crystalline, water-soluble compound of Mᵣ 180 containing C, H and O is **glucose (C₆H₁₂O₆)**: used in the **brewing industry**.""",

    'Reactions of alkanols (ethanol)': r"""- **Dehydration of ethanol:**
  - with **excess conc. H₂SO₄ at 170 °C** → **ethene (CH₂=CH₂)**: an **elimination reaction**;
  - with **less acid at a lower temperature (about 140 °C)**, water is removed from **two** molecules of ethanol → **ethoxyethane (diethyl ether)**.
- **Breathalyser (breath test for drunk driving):** **acidified potassium dichromate(VI)** (K₂Cr₂O₇/H₂SO₄) turns **orange → green** when ethanol in the breath is oxidised.
- **Iodoform (triiodomethane) test:** ethanol (or a methyl ketone, ethanal) warmed with **iodine and NaOH (sodium oxoiodate(I))** gives a **bright yellow solid, triiodomethane (CHI₃)**, with an antiseptic smell.
- **Esterification:** alkanol + alkanoic acid with **conc. H₂SO₄ (catalyst and dehydrating agent)** → **ester (alkanoate)** + water.""",

    'Alkanals (aldehydes) and alkanones (ketones)': r"""- **General formulas:** alkanals **RCHO**; alkanones **RCOR′**. Both react with **HCN** and **hydroxylamine (NH₂OH)** (addition/condensation at C=O); **alkenes do not**.""",

    'Alkanoic acids (carboxylic acids)': r"""- **Ethanoic acid vs ethanol:** **sodium hydrogencarbonate (NaHCO₃) solution** gives **effervescence (CO₂)** with the acid only — the standard test to tell them apart. Alkanoic acids (e.g. CH₃CH₂COOH) **react with NaOH to form a salt** and water.
- **Alkanoic acids are less volatile (higher b.p.) than alkanols** of similar mass because they **form two hydrogen bonds (dimers) while alkanols form one**.
- **Dicarboxylic acids** have two –COOH groups: **CH₂(COOH)₂** (propanedioic/malonic acid), (COOH)₂ (ethanedioic/oxalic acid).
- **Decarboxylation:** heating sodium ethanoate with soda lime (or \(\mathrm{CH_{3}COOH \longrightarrow CH_{4} + CO_{2}}\)) gives **methane** and CO₂ — removal of –COOH as CO₂.""",

    'Esters': r"""- **Esters (alkanoates)** are responsible for the **pleasant (fruity) scents of fruits and perfumes**; **pentyl ethanoate** gives the **banana** flavour (ethyl butanoate pineapple, octyl ethanoate orange). Esters occur naturally in **lipids (fats and oils)**.
- **Naming:** the alkyl group from the **alcohol is named first**, then the acid part ending in **-oate**: CH₃CH₂COOCH₂CH₃ = **ethyl propanoate**; **CH₃CH₂COOCH₃ = methyl propanoate**; **C₄H₉COOC₃H₇ = propyl pentanoate**; HCOOCH₃ = methyl methanoate. **Interchanging the end alkyl groups of ethyl ethanoate (CH₃COOC₂H₅) gives C₂H₅COOCH₃, methyl propanoate.** CH₃CH₂COOH + CH₃OH → **CH₃CH₂COOCH₃** + H₂O. Esters are **not hydrocarbons** (they contain oxygen).
- **Hydrolysis of an ester:** CH₃COOCH₂CH₃ + H₂O ⇌ (H⁺) CH₃COOH + CH₃CH₂OH (the reverse of esterification).
- **Ammonolysis:** ester + NH₃ → **amide** + alcohol: ethyl ethanoate + NH₃ → **ethanamide + ethanol**; methyl ethanoate + NH₃ → **ethanamide + methanol**.
- **Purifying an ester** made by esterification: wash with **concentrated Na₂CO₃ solution to remove acidic impurities** (unreacted acid and H₂SO₄), then dry and distil.""",

    'Fats and oils': r"""- **Fats and oils are esters: condensation products of long-chain fatty acids and glycerol (propane-1,2,3-triol)** (triglycerides, e.g. tristearin).
- **Alkaline hydrolysis (saponification) of a fat** (e.g. tristearin + NaOH) gives **soap** (sodium stearate) and the by-product **glycerol, a trihydric alkanol**.""",
}

MORE['Chemical bonding'] = {
    'Why atoms bond': r"""- Atoms bond to attain a **stable noble-gas (octet/duplet) configuration** by **losing, gaining or sharing electrons**; **hybridisation of orbitals is not one of these ways** of attaining stability. When Na forms Na⁺ it **achieves a noble-gas (neon) configuration**.""",

    'Electrovalent (ionic) bonding': r"""- **Ionic bonding** forms between metals of **low ionisation energy** and non-metals of **high electron affinity / electronegativity**; a large electronegativity difference favours it; **catalytic ability has no influence**. **CaCl₂ is ionic because calcium has a low ionisation energy, chlorine a high electron affinity**, and the lattice energy released is large.
- **Formulas:** a group 2 metal M with a group 7 element X → **MX₂**; X with 2 outer electrons + Y with 7 → **XY₂** (so "XY" is false); ₁₂X (2,8,2) with ₁₇Y (2,8,7) → XY₂; **aluminium (valency 3) with a group 6 element \(\mathrm{X \longrightarrow Al_{2}X_{3}}\)**; ₁₄X (valency 4) with ₁₆Y (valency 2) → **XY₂**.
- **Hydrogen forms ionic compounds only with very electropositive metals**: **NaH** (sodium hydride, H⁻).
- **Ionic character** is greatest for the largest electronegativity difference: **KCl** (more ionic than NaCl, LiCl…). The **electrostatic attraction between Na⁺ and a halide ion is greatest in NaF** (smallest anion).
- **Properties of electrovalent compounds:** high melting and boiling points, **low (not high) vapour pressure**, soluble in water, conduct when molten or dissolved. **Solid NaCl exists as aggregates (a lattice) of ions**; **solid KCl does not conduct because strong forces hold its ions in fixed positions (immobile)**.
- **NaCl is the classic electrovalent compound.**""",

    'Covalent bonding': r"""- **N₂ has a triple bond** (N≡N); O₂ a double bond; Cl₂ a single bond. **Linear molecules:** CO₂, H₂ (and other diatomics such as N₂), C₂H₂, HCl.
- **Polarity:** the bonding pair in HCl is pulled towards **chlorine because it is more electronegative**. **The greater the electronegativity difference, the greater the polarity** of the bond. A bond between hydrogen and a very electronegative atom (F, O, N) is **highly polar**. **Br₂, Cl₂, H₂ (identical atoms) are non-polar.**
- **Resonance:** when a molecule can be represented by **two or more equivalent structures** (e.g. benzene, CO₃²⁻, NO₃⁻), the real structure is a hybrid of them.
- Of HCl, CH₄, NH₃ etc., **hydrogen chloride** is polar covalent; compare bond types carefully when asked for the odd one out.""",

    'Dative (coordinate) bonding': r"""- In a **dative bond, both electrons come from one atom** (the donor) — so "each atom contributes one electron" is **not** true of dative bonds. **\(\mathrm{NH_{3} + H^{ + } \longrightarrow NH_{4}^{ + }}\)** forms a **coordinate (dative) bond**; also H₃O⁺, \(\mathrm{NH_{3} \longrightarrow BF_{3}}\), CO, [Cu(NH₃)₄]²⁺.
- **Crystalline NH₄Cl has ionic, covalent and coordinate (dative) bonds.** **CCl₄ has no coordinate bond** (only covalent).""",

    'Metallic bonding': r"""- **Metallic bond:** attraction between the **positively charged metal ions (nuclei/kernels) and a "sea" (cloud) of mobile (delocalised) valence electrons**; metal atoms are held together by this electron cloud.
- **Magnesium has a stronger metallic bond than calcium** because Mg has a **smaller atomic size** (electrons held closer). Metals have a **large interval between melting and boiling points** because **melting does not break the metallic bond but boiling does**.""",

    'Intermolecular forces': r"""- **Van der Waals forces are the weakest attractions** between molecules; they dominate in non-polar molecules such as **Cl₂, I₂, Br₂, noble gases and hydrocarbons**. **Copper (a metal) has metallic bonding, not van der Waals forces** between molecules. **Hydrogen bonding is a (strong) kind of van der Waals/intermolecular force.**
- **Boiling points rise with molecular size**: **pentane > propane** (stronger van der Waals forces in pentane). Order of increasing b.p.: **C₄H₁₀ < C₃H₇OH < C₇H₁₆** (hydrogen bonding raises propanol above butane; the much larger heptane is higher still).
- **H₂O is a liquid but H₂S a gas** because water has **strong hydrogen bonds**; **water boils higher than methanol** (stronger intermolecular forces).
- **Boiling ethanol breaks only the hydrogen bonds** (intermolecular), not covalent bonds.
- **Iodine sublimes** because its molecules are held by **weak van der Waals forces**.
- **Water dissolves many substances** because it is **polar** (one positive end and one negative end).""",
}

MORE['Rates of reaction'] = {
    'Collision theory': r"""- **Collision theory:** reacting particles must **collide**, with at least a **certain minimum energy (the activation energy)** and the right orientation. The **rate is proportional to the number of effective collisions per second**. Reacting particles possess **kinetic energy** (energy of motion). (It is **not** required that molecules collide "without loss of energy".)
- **Lower concentration → fewer collisions → slower rate.** Raising temperature increases the **collision frequency** and, mainly, the **fraction of molecules with energy ≥ Eₐ**. **Increasing the volume** of a gas system (\(\mathrm{H_{2} + I_{2} \longrightarrow 2HI}\)) **reduces the number of effective collisions**.
- **Intermediates** are species formed in a reaction pathway but **not in the overall equation**.""",

    'Factors affecting the rate of reaction': r"""- **Factors:** **concentration** (or pressure for gases), **temperature**, **surface area (particle size)**, **catalyst**, light (for photochemical reactions), and the nature of reactants. Collision theory explains all of them.
- **Not factors:** the **molecular weight of the products**, the **enthalpy change (heat of reaction)** of the reaction, the **solubility of CaCO₃**, and **pressure for reactions with no gaseous reactants** (e.g. CuO + H₂SO₄).
- **Greatest increase in rate:** raise **both temperature and concentration** (and add a catalyst / use powder). E.g. Na₂S₂O₃ + 2HCl; Zn + HCl: use **zinc powder instead of granules**; metal chips: **grind into powder**. A **finely divided metal burns more readily** than a rod because the **rod has a smaller surface area**.
- **Rate–time graphs (marble + HCl):** the **initial slope is steepest** (highest concentration at the start); small pieces give a steeper curve than large pieces. With equal masses of marble and **excess acid of different concentrations**, the **total mass (volume) of gas evolved is the same** — only the rate differs.
- **Water added** to a solution (e.g. H₂O₂) **dilutes it and slows the reaction**.
- **Photochemical reactions** need light: **silver halides turning to grey metallic silver** (photography), H₂ + Cl₂ (explodes in sunlight), photosynthesis, chlorination of methane.
- **Reactions at room temperature:** \(\mathrm{2Na + 2H_{2}O \longrightarrow 2NaOH + H_{2}}\) is fast without heating.
- **Order from data:** if doubling [NO] multiplies the rate by four, the reaction is **second order** in NO (rate ∝ [NO]²).""",

    'Arrhenius equation and energy distribution': r"""- **Catalysts:** speed up a reaction by **providing an alternative path with lower activation energy**; they are **unchanged chemically at the end**, **do not alter ΔH (heat of reaction) or the position/yield of equilibrium**, but **shorten the time to reach equilibrium** (e.g. finely divided iron in the Haber process; V₂O₅ in the Contact process). Catalysts **do alter the mechanism** and **cannot start a reaction that is not feasible** (both "false" statements in exams).
- **MnO₂ in \(\mathrm{2KClO_{3} \longrightarrow 2KCl + 3O_{2}}\)** lets the reaction go **more rapidly at a lower temperature**. **H⁺ in ester hydrolysis** (CH₃COOC₂H₅ + H₂O) is a catalyst: it **increases the rate of hydrolysis**. Hot **asbestos/platinised asbestos** in some apparatus acts as a catalyst.
- **Energy profile diagrams:** the gap between reactants and products is **ΔH (enthalpy change / heat of reaction)**; the hump is the **activation energy**; a **lower hump (path II) means a faster reaction** — the effect of **adding a catalyst**.""",
}

MORE['Atomic structure'] = {
    "Dalton's atomic theory (1808) and its modifications": r"""- **Robert Boyle** gave the first definition of an element (1661): a substance that cannot be split into simpler substances.
- **Basic particles of matter:** atoms, molecules and ions — **not "salt"**.""",

    'Discovery of the subatomic particles': r"""- **J. J. Thomson discovered the electron** (1897, cathode rays). **Cathode rays cast a shadow** of an object placed behind a perforated anode: they **travel in straight lines**; they turn a paddle wheel (have mass/momentum) and are deflected towards the + plate (negative).
- **Rutherford's α-scattering experiment:** most α particles passed straight through, so **atoms are mostly empty space** with a **small, dense, positively charged nucleus**.
- **Atoms are electrically neutral** because they contain **equal numbers of protons and electrons**.
- **Hydrogen spectrum lines** are due to **emission of energy as electrons fall (transition) from higher to lower energy levels**.""",

    'Atomic number, mass number and isotopes': r"""- **Mass number = protons + neutrons** in the nucleus. 6 p, 6 e, 7 n → **¹³₆X**; 17 e, 18 n → **³⁵₁₇W**. ²³₁₁X: 11 protons → an **alkali metal** (sodium). 11 p, 12 n and 10 e → a **metallic (positive) ion** (Na⁺). 13 p and 10 e → **₁₃M³⁺**.
- **Relative atomic mass of chlorine (35.5) is not a whole number** because it is the **weighted average of the masses of its isotopes** (³⁵Cl and ³⁷Cl): an element with a non-whole-number Aᵣ is an **isotopic mixture**.""",

    'Energy levels, orbitals and electron configuration': r"""- **Group from configuration:** 1s²2s²2p⁶3s²3p⁴ (S) has 6 outer electrons → **group VI**; 1s²2s²2p⁶3s²3p⁶ → a **noble gas** (argon).
- **Nitrogen is 1s² 2s² 2pₓ¹ 2p_y¹ 2p_z¹** simply by **obeying the rules** (Hund's rule: singly fill degenerate orbitals first). **Hund's rule, Pauli's principle and the aufbau principle** are the rules.
- **Quantum numbers:** principal (n, the shell); **azimuthal (l) divides shells into sub-shells/orbitals** (s, p, d, f); magnetic (m) gives orientation; spin (s).
- **s-block elements** (e.g. **sodium**, 3s¹) have their valence electrons in an s orbital. **1s electrons are closest to the nucleus.**
- **Iron (₂₆Fe: [Ar]3d⁶4s²)** has an **incomplete penultimate shell** (transition metal). **Fe³⁺ = [Ar]3d⁵4s⁰** (the 4s electrons are lost first).
- **Ions with 2,8,8:** **Cl⁻**, S²⁻, K⁺, Ca²⁺ (argon structure; **K⁺ achieves the argon configuration**). Na⁺, Mg²⁺, F⁻, O²⁻ are 2,8 — so ₁₇Cl⁻ is the odd one out among them. **N in NH₃** has 8 electrons around it, like **neon**.
- **Noble gases are stable (unreactive)** because they have a **duplet (He) or octet** of electrons — the **outer shell is completely filled**. **Electron affinity** is the energy change when an electron is **added to an isolated gaseous atom**.
- **Order of outer electrons:** Cl (7) > S (6) > P (5) > Si (4) > **Al (3)** > Mg (2) > Na (1); neon has 8, the most of the common atoms.""",
}

MORE['Oxygen and Sulphur'] = {
    'Oxygen: preparation': r"""- **Laboratory oxygen:** heating **KClO₃ with MnO₂ catalyst** (\(\mathrm{2KClO_{3} \longrightarrow 2KCl + 3O_{2}}\)), or decomposing H₂O₂ with MnO₂. KClO₃ (and KMnO₄) are not recommended in school because they **form explosive mixtures with carbonaceous (organic) materials**. **Dry oxygen is collected over mercury** (or by upward delivery); wet oxygen over water. Conc. H₂SO₄ in the apparatus is used to **dry the gas**.
- **Compounds that give oxygen on heating:** KClO₃, KNO₃ (→ KNO₂ + O₂), HgO, Pb₃O₄, KMnO₄, H₂O₂. **Potassium dioxonitrate(III), KNO₂, does not.**
- **Commercial hydrogen peroxide** has a little **mineral acid added to slow (minimise) its decomposition**.""",

    'Oxides': r"""- **SO₂ is an acid anhydride** (dissolves to give H₂SO₃).""",

    'Water': r"""- **Unique property of water:** it **expands when it freezes** (ice is less dense than water, maximum density at 4 °C).
- **Desalination** turns sea water into drinking water (distillation or reverse osmosis).""",

    'Hardness of water': r"""- **Hard water** contains dissolved **calcium and magnesium ions**. **Temporary hardness:** Ca(HCO₃)₂ / Mg(HCO₃)₂ — removed by **boiling** (after boiling, the water **lathers readily**) or by **lime (Clark's method)**. It is made in the lab by **passing excess CO₂ into lime water** (saturating it). **Furring of kettles and boiler scale** come from **calcium hydrogencarbonate** (CaCO₃ scale); long use leaves **CaSO₄ and magnesium silicate** scale too.
- **Permanent hardness:** CaSO₄ / MgSO₄ (and chlorides) — removed by **washing soda (Na₂CO₃)**, **caustic soda**, **ion-exchange resins (permutit)** or distillation: MgSO₄ + Na₂CO₃ → **MgCO₃↓** + Na₂SO₄. Softening chemicals are **soluble sodium compounds that precipitate Ca²⁺/Mg²⁺ as insoluble carbonates**. **Na₂CO₃ removes both kinds** (total hardness).
- **Rain water / distilled water** contain the least Ca²⁺ and Mg²⁺; (in exam options with no rain water, **tap water**, which is treated, has less than well or river water).
- **Uses of hard water:** **tanning leather**, brewing, healthy bones and teeth; it **does not dissolve lead** from pipes (so it *can* be supplied in lead pipes — "cannot" is false).""",

    'Water treatment (purification for towns)': r"""- **Alum and lime (Ca(OH)₂)** are added to **coagulate (and settle) fine particles**; **charcoal in the sand filter bed removes odour (and colour)** by adsorption; **chlorine** kills germs; **KMnO₄ destroys bacteria and algae** in impure water.""",

    'Sulphur': r"""- **Allotropy:** sulphur exists in several solid forms (rhombic, monoclinic, plastic…) — **allotropy**.""",

    'Sulphur(IV) oxide (SO₂)': r"""- **Chlorine + SO₂ solution** → **dilute H₂SO₄ and HCl** (\(\mathrm{SO_{2} + Cl_{2} + 2H_{2}O}\) \(\longrightarrow \mathrm{H_{2}SO_{4} + 2HCl}\)).
- **Copper + hot conc. H₂SO₄** gives **sulphur dioxide** (\(\mathrm{Cu + 2H_{2}SO_{4}}\) \(\longrightarrow \mathrm{CuSO_{4}} +\) \(\mathrm{SO_{2}} +\) \(\mathrm{2H_{2}O}\)).""",

    'Trioxosulphate(IV) acid (H₂SO₃)': r"""- **H₂SO₃ is not stored for long** because it is **unstable and easily decomposes** (and is oxidised by air to H₂SO₄).""",

    'Tetraoxosulphate(VI) acid (H₂SO₄)': r"""- **H₂SO₄ is a heavy chemical** because **a very high tonnage is produced every year**. **Conc. H₂SO₄ burns the skin by dehydration**; it chars sugars (maltose, sucrose) to **charcoal (carbon)**.""",

    'Tests for sulphur compounds': r"""- **Sulphate test:** acidify with dilute HCl, add **BaCl₂** → **white precipitate (BaSO₄)**: the ion is **SO₄²⁻**.
- **NaHS** reacts with NaOH to give salt + water only (acid salt) and with dilute HCl gives **H₂S** (rotten-egg smell; blackens lead acetate paper).""",
}

MORE['Kinetic theory of matter'] = {
    'The kinetic theory': r"""- **Postulates (gases):** molecules are in **constant, random motion**; intermolecular **distances are large and attractive forces negligible**; collisions are **perfectly elastic** (no loss of energy, so the molecules **continue their motion indefinitely**); the **volume and mass of molecules are negligible** compared with the container; **average kinetic energy ∝ absolute temperature** (it increases with temperature, and would be **zero at absolute zero**). **Not a postulate:** "all molecules move with the same speed" or "every molecule has the same kinetic energy" — they have a **distribution** of speeds.
- **Gas pressure** comes from **molecules colliding with (bombarding) the walls** of the container. Heating a gas at fixed volume raises the pressure because the molecules move faster (**higher average velocity**) and **hit the walls more often and harder**.
- It is **hard to arrange gas molecules in order** because they have **little force of attraction** between them.""",

    'The three states of matter': r"""- **The fundamental difference between solids, liquids and gases is the degree of movement (and spacing) of their particles.**
- **Solid particles only vibrate** about fixed positions (vibrational motion only); liquids have no fixed shape because the molecules are in **constant random motion**. **Diffusion is slowest in solids** because their particles have **less kinetic energy** and are held in fixed positions.
- **Gas vs vapour:** a **vapour** is a gas below its critical temperature, so it **can easily be condensed into a liquid** by pressure alone.
- **Solids barely change volume** when heated or under pressure ("a large decrease in the volume of a metal when pressure is applied" is wrong). Gases are **less soluble in water at high temperatures**.""",

    'Changes of state': r"""- **Melting, boiling, evaporation and sublimation absorb energy** (endothermic); freezing and condensation release energy. Ice changing to water in a flask: **energy is absorbed**.
- A solid melts when the **energy of vibration of its particles equals (overcomes) the forces holding them** in place; for **iodine to sublime**, its molecules need energy **greater than the attractive forces in both the solid and liquid phases**.
- **On heating a solid to boiling**, the average kinetic energy rises gradually, with flat parts (no temperature rise) during melting and boiling. Read a heating curve: between the melting and boiling plateaus the sample is **liquid**.
- **Evaporation causes cooling:** the **latent heat of vaporisation is drawn from the body**. **Droplets on a cold bottle from the fridge:** water **vapour in the surrounding air loses heat and condenses**.
- **A liquid boils when its vapour pressure equals the atmospheric pressure.** **Vapour pressure depends on temperature and on the cohesive forces in the liquid** (not on the rate of condensation).""",

    'Evidence for the kinetic theory': r"""- **Evidence:** **diffusion, Brownian motion, evaporation, sublimation**, osmosis, gas pressure, expansion. **Polymerisation is not evidence** for the kinetic theory. **Random motion example:** gas molecules colliding in a flask (Brownian motion of pollen/smoke particles).""",
}

MORE['Gas laws'] = {
    "Boyle's law": r"""- **Boyle's law: \(P_{1}V_{1} = P_{2}V_{2}\)** at **constant temperature** — V varies **inversely** with P. Compressing air in a syringe at constant temperature **raises its pressure**; compressing a gas to half its volume **decreases the average distance between molecules** (and increases density). **Increasing the pressure of a gas increases its density.**
- **Rapid compression** (no time for heat to escape) **raises the temperature** of the air (bicycle pump gets warm).""",

    "Charles' law": r"""- **At constant pressure, heating a gas makes it occupy a greater volume.** An **inflated balloon shrinks in a freezer**: the gas molecules **move more slowly and exert less pressure**. A balloon expands when **T increases and P decreases**.
- **Not correct:** "at constant temperature, volume increases as pressure increases".""",

    "Gay-Lussac's law of combining volumes": r"""- Gases react in volumes that bear a **simple whole-number ratio** to one another and to the products (if gaseous) **when temperature and pressure are kept constant**.
- **Dalton's atomic theory cannot be explained by the kinetic theory of gases** (the gas laws, diffusion and Graham's law can).""",

    "Graham's law of diffusion": r"""- **Rate ∝ 1/√(molar mass)** (or 1/√density). If **X diffuses twice as fast as Y, Y is four times as heavy** as X. **H₂ (M = 2) diffuses four times as fast as O₂ (M = 32)**. The heaviest gas, e.g. **Cl₂ (71)**, has the **lowest rate of diffusion**.""",

    'Vapour density and relative molecular mass': r"""- **Vapour density** = mass of a volume of gas ÷ mass of an equal volume of hydrogen (same T and P); **\(M_{r} = 2 \times V.D\).**
  - CH₂O with V.D. 90 → Mᵣ 180 → **C₆H₁₂O₆**.
  - A hydrocarbon with V.D. 28 (Mᵣ 56) containing 48 g C per mole (4 C atoms) → C₄H₈, **an alkene**.
- **Same Mᵣ (28):** **CO and C₂H₄ (ethene)**, and N₂.
- **Atomicity:** **argon (noble gases) is monoatomic**; O₂, N₂, Cl₂ diatomic; ozone triatomic; **phosphorus (P₄) tetra-atomic**; **sulphur (S₈) is polyatomic**.
- **Collecting gases** depends on their **solubility and density**: **upward delivery (downward displacement of air)** for gases **lighter than air** (NH₃, H₂); downward delivery for denser gases (HCl, Cl₂, CO₂, SO₂); over water for insoluble gases.""",

    'Ideal and real gases': r"""- **An ideal gas** obeys PV = nRT exactly: on a PV-against-P plot its line is **horizontal**; its molecules **move at random**, with no attractive forces.
- **Real gases deviate at high pressure** (molecules are close, their own volume matters and they **start repelling each other**) and at **low temperature** (attractions matter).""",
}

MORE['Chemical equilibria'] = {
    'Reversible reactions and dynamic equilibrium': r"""- **Dynamic equilibrium:** the **forward and backward reactions continue at the same rate**, so concentrations stay constant. When a stress is applied, **a new equilibrium is re-established**.""",

    "Le Chatelier's principle": r"""- **Pressure:** increasing pressure shifts equilibrium **to the side with fewer gas molecules**: \(\mathrm{N_{2} + 3H_{2} \rightleftharpoons 2NH_{3}}\) (4 → 2: more ammonia); \(\mathrm{X + 2Y \rightleftharpoons W + Z}\) (3 → 2); \(\mathrm{2SO_{2} + O_{2} \rightleftharpoons 2SO_{3}}\); for \(\mathrm{2NH_{3} \rightleftharpoons N_{2} + 3H_{2}}\), more pressure **increases the concentration of ammonia**. **Decreasing pressure** favours the side with more gas: **\(\mathrm{N_{2}O_{4} \rightleftharpoons 2NO_{2}}\)**, \(\mathrm{2A + B \rightleftharpoons C + 3D}\); \(\mathrm{2AB_{3} \rightleftharpoons 2AB_{2} + B_{2}}\). **Pressure has no effect** when gas moles are equal on both sides: **\(\mathrm{3Fe(s) + 4H_{2}O(g)}\) \(\rightleftharpoons \mathrm{Fe_{3}O_{4}(s) + 4H_{2}(g)}\)** (4 = 4), \(\mathrm{H_{2} + I_{2} \rightleftharpoons 2HI}\), \(\mathrm{N_{2} + O_{2} \rightleftharpoons 2NO}\). In **\(\mathrm{ZnO(s) + H_{2}(g)}\) \(\rightleftharpoons \mathrm{Zn(s) + H_{2}O(l)}\)**, more pressure **drives the equilibrium to the right** (gas only on the left).
- **Temperature:** raising the temperature favours the **endothermic** direction. For **exothermic** forward reactions (Haber process, \(\mathrm{2SO_{2} + O_{2} \longrightarrow 2SO_{3}}\), \(\mathrm{H_{2} + I_{2} \longrightarrow 2HI}\), \(\mathrm{2H_{2} + O_{2} \longrightarrow 2H_{2}O}\)), **higher temperature lowers the yield** (more product decomposes, e.g. more XY₃ decomposes), so they go **forward at low temperature**. For **endothermic** forward reactions (\(\mathrm{N_{2}O_{4} \longrightarrow 2NO_{2}}\), \(\mathrm{N_{2} + O_{2} \longrightarrow 2NO}\)), **higher temperature increases the yield**. An endothermic forward reaction is driven forward by **increasing the temperature at constant pressure**; for an endothermic reaction, raising temperature also increases the **rate of the backward reaction** (both rates rise).
- **Best conditions for the Haber process (exothermic, fewer moles):** a combination of **low temperature and high pressure** (in practice ~450 °C, 200 atm, iron catalyst). For \(\mathrm{2A + B \rightleftharpoons C + 3D}\) (endothermic): **high temperature and low pressure**.
- **Concentration:** removing a reactant (**reducing E** in \(\mathrm{E + F \rightleftharpoons G + H}\)) favours the **backward** reaction. In \(\mathrm{CaCl_{2} + H_{2}C_{2}O_{4}}\) \(\rightleftharpoons \mathrm{CaC_{2}O_{4}(s) + 2HCl}\), **adding concentrated HCl** shifts it to the left (dissolving the precipitate).
- **Adding an inert gas (argon) at constant volume** has **no effect** on the equilibrium.
- **A catalyst** has no effect on the position of equilibrium; it only **shortens the time taken to reach it**.""",

    'The equilibrium constant': r"""- **K for heterogeneous equilibria** includes only **gaseous and dissolved (aqueous) species**; pure solids and liquids are left out: for \(\mathrm{3Fe(s) + 4H_{2}O(g)}\) \(\rightleftharpoons \mathrm{Fe_{3}O_{4}(s) + 4H_{2}(g)}\), **K = [H₂]⁴ / [H₂O]⁴**.
- **Reversing a reaction gives K′ = 1/K** (the reciprocal), so **K(forward) × K(reverse) = 1**.
- **Only temperature changes K.** For an **endothermic** reaction, raising temperature **increases K**; for an **exothermic** one (e.g. \(\mathrm{2H_{2} + O_{2} \rightleftharpoons 2H_{2}O}\)), raising temperature **decreases K**.""",
}

MORE['Periodicity'] = {
    'The periodic table': r"""- The modern table is arranged by **increasing atomic number (proton number)**, not atomic mass, mainly because of the **existence of isotopes** (and anomalies such as Ar/K, Te/I). **An element's position is fixed by the number of protons** in its atom.
- **Elements in the same group** have the **same number of outer (valence) electrons** (e.g. Na and K: both form cations by losing one electron). **Across a period** the number of valence electrons **increases progressively** from 1 to 8. 1s²2s²2p⁶3s²3p⁴ → **group VI**.
- **Blocks:** **iron is a d-block element**; the 14 elements after actinium (Z = 90–103) are the **actinoids (actinides)**; those after lanthanum are the lanthanoids.
- **Metalloids (semi-metals):** B, Si, Ge, As, Sb, Te, **Se** (often listed).
- **Diagonal relationship:** **Be and Al** (and Li/Mg, B/Si) have similar properties because they are **positioned diagonally** to each other.
- **Group 0 (noble gases) are unreactive** because their **highest occupied energy level (outer shell) is full**.""",

    'Periodic trends (main-group elements)': r"""- **Across a period (left → right):** **atomic radius decreases** (nuclear charge increases while electrons enter the same shell, so they are **drawn closer to the nucleus**): ₄Be > ₆C > ₇N > ₈O. **Ionisation energy increases** (greater **effective nuclear charge**), **electronegativity increases** (Na < Mg < Al < P < Cl), **electropositivity (metallic character) decreases**, and **electrical/thermal conductivity decreases** (conductivity increases down a group).
- **Down a group:** atomic radius and metallic character increase; ionisation energy and electronegativity decrease. **Barium** shows the highest metallic character among Mg, Ca, Sr, Ba.
- **Fluorine has the highest ionisation energy** among the common non-noble elements listed (and highest electronegativity — the reason it is so **reactive**).
- **Ionisation energy (enthalpy)** is the energy needed to **remove an electron from a gaseous atom or ion** in its ground state. It depends on **nuclear charge, atomic radius, shielding (screening) by inner electrons** and the type of orbital — **not** on the "ability to attract shared electrons" (that is electronegativity). Elements with high ionisation energies have **high effective nuclear charges**.
- **Cations are smaller than their parent atoms** (metal atomic radii > ionic radii); anions are larger than their parent atoms.
- **Non-metals tend to gain electrons** in reactions (oxidising agents). **Electron affinity order** (as usually taught): **I₂ < Br₂ < Cl₂ < F₂** (by reactivity; strictly Cl has the highest electron affinity per atom).""",

    'Properties of some groups': r"""- **Group VII (halogens) are good oxidising agents** and have **high** ionisation energies (so "relatively low ionisation potentials" is **not** correct).""",
}

MORE['Energy changes'] = {
    'Heat changes in reactions': r"""- **Exothermic:** the **reaction vessel gets hotter**; ΔH negative; the **reactants have more heat content than the products** (e.g. \(\mathrm{RS + HF \longrightarrow RF + HS}\), ΔH = −65.7 kJ). **Neutralisation and combustion are always exothermic** (decomposition usually endothermic). **Hydration of ions liberates heat.** Dissolving **metallic sodium** in water is exothermic (a reaction).
- **Endothermic:** the vessel **feels cold**; heat is **absorbed from the surroundings**; ΔH positive; products have more heat content than reactants. **Dissolving NH₄Cl, KNO₃ or NaNO₃ in water is endothermic** (absorbs heat); conc. H₂SO₄ and NaOH give out heat on dilution/dissolving.
- **Most solutes dissolve with absorption of heat**, which is why solubility usually increases with temperature.
- **Measuring heat:** a **calorimeter**; heats of combustion and the **energy value of petrol or foods** are measured with a **bomb calorimeter**. For the enthalpy of solution of anhydrous CuSO₄ you need the **mass of solid, mass (volume) of water, temperature change and specific heat capacity of water**.""",

    'Types of enthalpy change': r"""- **Heat of neutralisation is highest (about −57 kJ mol⁻¹) for a strong acid with a strong base** (NaOH + HCl); weak acids/bases give less (some energy is used to ionise them).
- **\(\mathrm{Cl(g) + e^{-} \longrightarrow Cl^{-}(g)}\), ΔH = −363 kJ mol⁻¹** is the **electron affinity** of chlorine.
- **\(\mathrm{2C + O_{2} \longrightarrow 2CO}\)** (incomplete combustion) produces **carbon(II) oxide, not carbon(IV) oxide**.""",

    'Entropy and spontaneity': r"""- **Entropy (S) is a measure of disorder**; **enthalpy (H) is the heat content**. Entropy is the **natural tendency of a system to become more disordered**.
- **Entropy increases** in: **sublimation of iodine**, **boiling water**, **mixing of gases**, **dissolving NaOH pellets** (or any solid), **thermal dissociation of NH₄Cl** (solid → 2 gases), and liquid → gas changes (\(\mathrm{C_{6}H_{6}(l) \longrightarrow C_{6}H_{6}(g)}\) gives the greatest positive ΔS among such choices).
- **Spontaneous reaction: ΔG = ΔH − TΔS is negative.** An **exothermic** reaction with a **large increase in disorder** has a **large decrease in free energy** (very spontaneous). A **perfect gas expanding into a vacuum:** **ΔH = 0 and TΔS is positive**.""",
}

MORE['Tin and transition metals'] = {
    'Tin': r"""- **Tin is unaffected by air at ordinary temperatures** because of its **weak electropositive character** (low reactivity). Tin ore: **cassiterite (SnO₂)**. **SnCl₂ is a strong reducing agent** (Sn²⁺ → Sn⁴⁺).""",

    'The first-row transition metals': r"""- **Transition metals:** **partly filled d-orbitals**, which explain **variable oxidation states** (so they **form oxides with different formulas**: FeO, Fe₂O₃), **coloured ions** (Fe²⁺ green, Fe³⁺ yellow-brown, Cu²⁺ blue), **catalytic activity**, paramagnetism and **complex ions** — **not fixed oxidation states**. **Cu²⁺ forms coordinate (dative) bonds** because it has **vacant d-orbitals**.
- **Scandium (and zinc) are not true transition metals** because their ions (Sc³⁺: 3d⁰; Zn²⁺: 3d¹⁰) have **no partly filled d-orbital**.
- **Physical properties cannot be deduced** from the electronic configuration alone.
- **Zinc ions with ammonia:** white Zn(OH)₂ precipitate **dissolves in excess ammonia** because zinc forms a **soluble complex ion**, [Zn(NH₃)₄]²⁺ (Cu²⁺ gives a deep-blue complex).
- A metal forming **XCl₂ and XCl₃** (e.g. iron) is a **transition metal** with **variable valency**; its chlorides are **ionic** (FeCl₃ partly covalent).
- **Cobalt chloride paper** is blue when dry and **turns pink on absorbing water**: a blue solid that becomes pink and gains mass in air is **hygroscopic** (absorbs water).""",

    'Iron': r"""- **Iron ores: haematite (Fe₂O₃) and magnetite (Fe₃O₄)** (and siderite FeCO₃, limonite). **Bauxite** is aluminium ore; **cassiterite** is tin ore.
- **Blast furnace:** hot air enters through **tuyères**. The **main impurity in the ore is silica (SiO₂, silicon(IV) oxide)**. **Limestone** decomposes to CaO, which **removes the earthy (acidic) impurities** as **slag, mainly calcium trioxosilicate(IV), CaSiO₃**. Reactions: \(\mathrm{C + O_{2} \longrightarrow CO_{2}}\); \(\mathrm{CO_{2} + C \longrightarrow 2CO}\); \(\mathrm{Fe_{2}O_{3} + 3CO \longrightarrow 2Fe + 3CO_{2}}\); \(\mathrm{CaCO_{3} \longrightarrow CaO + CO_{2}}\); \(\mathrm{CaO + SiO_{2} \longrightarrow CaSiO_{3}}\). (The direct reaction of iron with oxygen, \(\mathrm{3Fe + 2O_{2} \longrightarrow Fe_{3}O_{4}}\), does **not** occur in the furnace.)
- **Iron is extracted by reduction with carbon (CO), not by electrolysis**; both iron and aluminium are extracted by **reduction** methods (Al by electrolytic reduction).
- **Pig (cast) iron is brittle** because it contains a **high percentage of carbon (3–5%) as impurity**.""",

    'Copper(II) tetraoxosulphate(VI) (CuSO₄·5H₂O)': r"""- **Copper(II) sulphate pentahydrate (blue vitriol)** is used in **electroplating, dyeing, printing, wood preservation and as a fungicide** (Bordeaux mixture); it is added to **swimming pools to prevent the growth of algae**.""",

    'Alloys': r"""- **Alloys** are best made by **melting the metals together and cooling the molten mixture**; they are used instead of pure metals because their **metallic properties are improved** (harder, stronger, more resistant to corrosion, lower melting point for solder).
- **Copper alloys:** brass (Cu + Zn), bronze (Cu + Sn). **Steel contains iron (and carbon), not copper.** **Iron alloys: steel, stainless steel, permalloy (Fe + Ni)**.""",
}

MORE['Pollution'] = {
    'What pollution is': r"""- **Pollution is worst in densely populated, industrial countries.** The **most effective control is to educate people** on its causes and effects; other measures: **legislation against harmful industrial practices**, recycling, treating wastes. **Nuclear wastes are not recycled** (they are stored). **Silicate minerals** are the least likely source of pollution.
- **Carcinogens:** **asbestos dust**, benzene, soot, tar, radioactive substances.""",

    'Air pollution': r"""- **Tropospheric pollutants are gaseous or particulate.** **Carbon monoxide** in cities comes mainly from **vehicle exhaust**. Oxides of nitrogen, lead compounds, CO and hydrocarbons over a city: **automobile exhaust** (and biological decay).
- **Smog** forms over cities that **burn a lot of fossil fuels**; **photochemical smog** gets its **reddish-brown colour from nitrogen dioxide (NO₂)**.
- **Acid rain** comes directly from **sulphur dioxide** (and NO₂) dissolving in rain water. SO₂ is found around **smelting of sulphide ores (e.g. copper)** and burning coal/crude oil.
- **CFCs** (aerosol propellants, refrigerants, **blowing agents in the foam industry**): in the stratosphere, **UV light splits off a free chlorine atom, which is very reactive and attacks ozone**; the thinner ozone layer lets **excessive ultraviolet light reach the Earth's surface** (skin cancer, cataracts).
- **Lead tetraethyl** (anti-knock) is undesirable because of the **pollution (lead compounds) in the exhaust fumes**.
- **Burning PVC (chloroethene polymers)** in the open releases **hydrogen chloride** (and dioxins).""",

    'Water pollution': r"""- **Biodegradable pollutants** (e.g. **domestic sewage**) are still harmful: they cause **ill health** and are **oxygen-demanding wastes**, which **deplete the dissolved oxygen needed by aquatic organisms**. **Too much sewage increases the bacterial population, which reduces the oxygen level** (high BOD).
- **Eutrophication:** **excessive growth of algae due to nutrient enrichment** (nitrates and phosphates from fertilisers and detergents), followed by oxygen depletion.
- **Thermal pollution** (hot water from power stations) **reduces the level of dissolved oxygen**.
- **Oil spills** in coastal waters **destroy aquatic (marine) life** (coat birds, block oxygen); they are dispersed by **pouring detergents** (dispersants) or booms and skimmers.
- **Chlorination** of town water **kills germs**. **Burning wastes before discharge is not a water-pollution control** measure (it pollutes the air).
- **Acidic soils** dissolve metal ions, so **underground water is polluted by metal ions in soils of high acidity**.""",
}

MORE['Chemical combination'] = {
    'Laws of chemical combination': r"""- **Law of definite (constant) proportions:** **all pure samples of the same compound contain the same elements combined in the same proportion by mass**, however they are made.""",

    'Symbols, formulae and equations': r"""- **Water of crystallisation** is the fixed amount of water chemically combined in a crystal (CuSO₄·5H₂O, Na₂CO₃·10H₂O); salts containing it are **hydrated**. **NaCl crystallises without water of crystallisation.**
- **Clay** is hydrated aluminium silicate: it contains **Al, Si, O and H**.
- **Empirical formula CH₂O:** methanal, **ethanoic acid (C₂H₄O₂)**, glucose (C₆H₁₂O₆).
- **CₓH_y + \(\mathrm{4O_{2} \longrightarrow 3CO_{2} + 2H_{2}O}\):** 3 C and 4 \(\mathrm{H \longrightarrow C_{3}H_{4}}\), **propyne**.
- **Correct as written:** \(\mathrm{NaOH + H_{2}SO_{4}}\) \(\longrightarrow \mathrm{NaHSO_{4} + H_{2}O}\) (acid salt).
- **Dilution factor:** the **number of times the volume of the concentrated solution is increased** (final volume ÷ initial volume) when it is diluted.""",

    'Stoichiometry (calculations from equations)': r"""- **Displacement mass problems:** 8.0 g of X deposits 21.3 g of Cu from CuSO₄: moles Cu = 21.3/63.5 ≈ 0.335; if X is divalent, \(\mathrm{X + CuSO_{4} \longrightarrow Cu + XSO_{4}}\), so Aᵣ(X) = 8.0/0.335 ≈ 24 (magnesium).""",
}

MORE['Halogens'] = {
    'The halogens (group VII)': r"""- **Halogens readily accept electrons** (strong oxidising agents); their combined forms are **halides**. **Ionic and atomic radii increase down the group** (so "decrease down the group" is false). **Cl₂, Br₂ and I₂ all dissolve in alkalis.**
- **Fluorine never occurs free** in nature because of its **high reactivity**; it occurs in **fluorspar (CaF₂) and cryolite (Na₃AlF₆)**.""",

    'Chlorine: laboratory preparation': r"""- **Laboratory chlorine:** **conc. HCl added to (heated with) MnO₂** (or KMnO₄): \(\mathrm{MnO_{2} + 4HCl}\) \(\longrightarrow \mathrm{MnCl_{2}} +\) \(\mathrm{Cl_{2}} +\) \(\mathrm{2H_{2}O}\); in ionic form \(\mathrm{2Cl^{-}} +\) \(\mathrm{MnO_{2}} +\) \(\mathrm{4H^{} +\) \(\mathrm{}}\) \(\longrightarrow \mathrm{Cl_{2}}\) + Mn²⁺ + 2H₂O. The gas is passed through **water to absorb (remove) HCl gas**, then **conc. H₂SO₄ to dry it**.""",

    'Chemical properties of chlorine': r"""- **Chlorine water in sunlight** gives off **oxygen**, leaving **hydrochloric acid** (\(\mathrm{2HOCl \longrightarrow 2HCl + O_{2}}\)).
- **Bleaching** is by **oxidation**: \(\mathrm{Cl_{2} + H_{2}O \longrightarrow HCl + HOCl}\); HOCl → HCl + [O]. (Exam options may word this as the "decomposition" of HOCl releasing oxygen.) It needs moisture.
- **Bleaching powder (CaOCl₂·H₂O) deteriorates in air** because **atmospheric CO₂ displaces chlorine** from it.""",

    'Uses of chlorine': r"""- **Uses:** **water treatment (germicide: kills harmful bacteria/germs)**, bleaching, making HCl, PVC, **CFCs**, solvents (CCl₄, CHCl₃), pesticides (DDT) and bleaching powder. Chlorine is **not used to manufacture common salt** (salt is mined or evaporated from sea water).""",

    'Test for chlorides (Cl⁻)': r"""- **Chloride test:** with **AgNO₃** (in dilute HNO₃), a **white precipitate (AgCl) that dissolves in excess aqueous ammonia** shows **Cl⁻**. **AgCl (and PbCl₂, Hg₂Cl₂) are the insoluble chlorides.** AgCl **turns violet then black (grey) in light** (decomposes to silver), so adding brine to **silver nitrate** gives such a precipitate.
- A white precipitate from adding a salt solution may also be a **carbonate** (e.g. CaCO₃) — check the reagent.""",
}

MORE['Nitrogen'] = {
    'Nitrogen': r"""- **Nitrogen and oxygen are separated from liquid air by fractional distillation** because of the **difference in their boiling points** (N₂ −196 °C, O₂ −183 °C).
- **Nitrogen from air is not pure**: it contains **rare (noble) gases** (mainly argon), so it is **denser than nitrogen from compounds** (Rayleigh's discovery of argon). CO₂ and water vapour are removed beforehand, so they are **not** the impurities left.""",

    'Ammonia (NH₃)': r"""- **Laboratory ammonia:** heat an **ammonium salt with an alkali** (NH₄Cl + Ca(OH)₂, or (NH₄)₂SO₄ + NaOH). The flask is **tilted (slanting, mouth downwards)** so that **condensed water does not run back onto the hot glass and crack the flask**. Dry with **calcium oxide (quicklime)** — not conc. H₂SO₄ or CaCl₂, which react with it — and collect by **upward delivery**.
- **Lab nitrogen** is made by warming a mixture of **sodium nitrite (NaNO₂) and ammonium chloride** solutions.""",

    'Ammonium salts': r"""- **Nitrogenous fertilisers:** ammonium sulphate, ammonium nitrate, urea, **nitrochalk** (NH₄NO₃ + CaCO₃), NPK.""",

    'Trioxonitrate(V) acid (nitric acid, HNO₃)': r"""- **Laboratory HNO₃:** heat KNO₃ (or NaNO₃) with **conc. H₂SO₄**, which is used because of its **high boiling point (non-volatile)**: it displaces the more volatile HNO₃. The **brown colour (dissolved NO₂) is removed by bubbling air** through the acid.
- **Zinc + HNO₃ gives no hydrogen** because nitric acid is a strong oxidising agent: the **hydrogen produced is oxidised to water** (NO, NO₂ or N₂O is given off instead).""",

    'Trioxonitrates(V) (nitrates)': r"""- **KNO₃ is obtained from its solution by crystallisation.**
- **Heating nitrates:** K, Na → nitrite + O₂; most metals (Ca to Cu) → oxide + NO₂ + O₂; **mercury and silver nitrates decompose to the metal** (+ NO₂ + O₂).""",

    'Oxides of nitrogen': r"""- **NO is colourless but turns brown (NO₂) on exposure to air** — so "expose each gas to air" identifies NO among SO₂, CO₂, H₂ and CO.""",
}

MORE['Alkaline-earth metals and aluminium'] = {
    'Calcium': r"""- **Flame test: calcium gives a brick-red flame**, sodium golden yellow, potassium lilac, copper blue-green, barium apple-green.
- **CaO heated with carbon** (electric furnace) is **converted to calcium carbide** (CaC₂).""",

    'Calcium compounds': r"""- **Adding water to quicklime (CaO) is a chemical change** (slaking: \(\mathrm{CaO + H_{2}O \longrightarrow Ca(OH)_{2}}\), much heat).
- **Uses of limestone:** making lime, cement, glass, iron extraction (blast furnace), Solvay process — **not the Contact process** for H₂SO₄.
- **Ammonium carbonate** precipitates the carbonates of **calcium and zinc** (not sodium, whose carbonate is soluble).""",

    'Cement and concrete': r"""- **Mortar** (lime + sand + water) **sets by losing water and absorbing CO₂**, so it is **not used under water**; cement sets by hydration and can set under water.""",

    'Magnesium (briefly)': r"""- **Magnesium burning in air** gives **magnesium oxide and magnesium nitride (Mg₃N₂)**. Magnesium readily **displaces hydrogen from steam**.""",

    'Aluminium': r"""- **Extraction:** bauxite is purified by **dissolving in NaOH** (Al₂O₃ is amphoteric) — **iron(III) oxide is removed by filtration**; the **silica** impurity is also removed by filtration (in the textbook answer). **Seeding** with pure Al(OH)₃ crystals **helps (facilitates) the precipitation** of Al(OH)₃ from the aluminate solution. Al(OH)₃ is heated to pure Al₂O₃, which is **electrolysed in molten cryolite (Na₃AlF₆) using carbon (graphite) electrodes**; cryolite lowers the melting point.
- **Aluminium resists corrosion** because a thin, **insoluble oxide film forms on its surface**, which also makes it **passive (unreactive) to nitric acid** — so it is a **good roofing material** and is used to store/transport nitric acid. It reacts with **alkalis**, so it is **not used for containers of caustic soda**.
- Heated in **nitrogen**, aluminium forms **aluminium nitride, AlN**.
- **Sodium aluminate** (and alum) cause **coagulation** in water treatment.
- **Pb²⁺ and Al³⁺** (both white hydroxides soluble in excess NaOH) are distinguished with **dilute/conc. HCl** (white PbCl₂ precipitate with Pb²⁺ only) or with KI (yellow PbI₂).""",
}

MORE['General and alkali metals'] = {
    'General properties of metals': r"""- **Metals conduct heat and electricity** because they contain **delocalised (free) electrons**; they are **malleable** (can be **beaten into sheets**) and ductile.
- **Noble metals** (gold, silver, platinum) occur **free (uncombined) in nature**, so **gold needs no chemical extraction**.
- **Metallurgy** is the extraction of metals from their ores and their refining.""",

    'The alkali metals (group I)': r"""- **Alkali metals have similar chemical properties** because they have the **same number of valence electrons (one)**. They **never occur free in nature** because they are **very reactive (unstable as elements)**.
- **Sodium is kept under oil (paraffin)** because it **reacts vigorously with air and water**. **Sodium reacts with water giving hydrogen** (not oxygen) and NaOH.""",

    'Sodium compounds': r"""- **NaOH must be stored in closed containers** because it **readily absorbs water vapour (deliquescent) and CO₂ from the air**.
- **Washing soda (Na₂CO₃·10H₂O) is efflorescent:** in dry air it **loses water of crystallisation and becomes a white powder** (efflorescence).
- **Water-glass** is **sodium trioxosilicate(IV), Na₂SiO₃** (used for preserving eggs and fireproofing).
- **NaCl is not used to treat (polluted) water.**""",
}

MORE['Radioactivity'] = {
    'Detection of radiation': r"""- **Detectors:** **Geiger–Müller counter**, cloud chamber, spark counter, photographic plates, scintillation counter. A **mass spectrometer is not** a radiation detector (it measures masses of ions).""",

    'Nuclear fission and fusion': r"""- **Nuclear reactions take place inside the nucleus** (chemical reactions involve only outer electrons).
- **Fission:** a heavy nucleus splits into **two nuclei of nearly equal mass**, with **release of energy, radiation and neutrons** (chain reaction).
- **Fusion:** light nuclei join: **²₁H (D) + ³₁H (T) → ⁴₂He + ¹₀n + energy** (the Sun, hydrogen bomb).""",

    'Uses and dangers of radioactivity': r"""- **Uses:** **treating cancer** (cobalt-60), **detecting leaks in water mains/pipes** (tracers), **dating ancient tools and fossils** (carbon-14), sterilising medical equipment, **food preservation by gamma irradiation**, measuring thickness, generating electricity.
- **X-rays (diffraction)** are used to study the **arrangement of particles in crystal lattices** and giant molecules.
- A radioactive substance **emits radiation continuously and spontaneously**, unaffected by temperature or chemical state.
- **Storage:** radioactive solids are kept **in thick lead-lined boxes**.""",
}

MORE['Air'] = {
    'Composition of air': r"""- **Air is a mixture** because its composition **varies** from place to place, its components keep their own properties and can be separated physically, and no heat change occurs on mixing; the statement that "its **constituents are in a fixed proportion by mass**" does **not** support this (it describes a compound).
- **Nitrogen dilutes oxygen**, so it **slows down combustion and corrosion (rusting)**.
- **CO₂ is the main greenhouse trace gas.** Burning charcoal in a closed cylinder of air **increases the relative amount of CO₂**.""",

    'Experiments on air': r"""- **Alkaline pyrogallol absorbs oxygen** from air; NaOH/KOH absorbs CO₂; anhydrous CaCl₂ or conc. H₂SO₄ absorbs water vapour.""",

    'The noble (rare/inert) gases': r"""- **Noble gases are stable (inert)** because their **outermost (valence) shells are completely filled** (octet; helium a duplet).
- **Uses:** **helium in weather/observation balloons** because it is **light and non-combustible (non-flammable)**; **argon in electric lamps to prevent oxidation of the filament**, and as an inert atmosphere in **electric arc welding**; neon in advertising signs.""",
}

MORE['Hydrogen'] = {
    'Laboratory preparation': r"""- **Copper and nitric acid are unsuitable** for preparing hydrogen: **copper is not reactive enough** (below hydrogen) and **HNO₃ is an oxidising acid** (oxidises H₂ to water).""",

    'Industrial preparation': r"""- **From water gas or natural gas (steam reforming):** the CO₂ produced with the hydrogen is removed by **washing with water under pressure** (CO₂ dissolves; H₂ does not).""",

    'Uses of hydrogen': r"""- **Uses:** Haber process (NH₃), hardening oils (margarine), **oxy-hydrogen flame** for welding/melting metals (it **gives out a lot of heat** when burnt), rocket fuel, making HCl and methanol — **not for extinguishing fires** (it is flammable).
- **Helium is preferred to hydrogen in balloons because hydrogen is inflammable.** A mixture of **neon and hydrogen** can burn (the hydrogen burns).""",
}

MORE['Carbon'] = {
    'Allotropes of carbon': r"""- **Diamond does not conduct** electricity because **all its valence electrons are used in bonding** (no free electrons); it is used for cutting tools, drills and jewellery, **not for bicycle chains**. **Charcoal decolourises sugar** because of its **adsorption** property.
- **Allotropy** is shown by carbon, sulphur, phosphorus, oxygen and tin — **not by chlorine**.""",

    'Carbon(IV) oxide (CO₂)': r"""- **CO₂ extinguishes fires** (denser than air, does not burn or support ordinary burning), but **burning magnesium continues to burn in CO₂** (\(\mathrm{2Mg + CO_{2} \longrightarrow 2MgO + C}\)). The **bubbles in a newly opened soft drink are CO₂** (dissolved under pressure).""",

    'Carbon(II) oxide (CO)': r"""- **Incomplete combustion** of a hydrocarbon can give **carbon (soot) and carbon monoxide** (and water).
- **CO is poisonous because it combines with haemoglobin** (forming carboxyhaemoglobin) and **competes with oxygen** in the blood. **Coal fires in poorly ventilated rooms** are dangerous because **CO accumulates**, causing suffocation.
- **Pure CO from a CO/CO₂ mixture:** bubble it **through (concentrated) NaOH solution**, which absorbs the CO₂.""",
}

MORE['Aromatic hydrocarbons'] = {
    'Chemical properties of benzene': r"""- **Nitration:** benzene + **conc. HNO₃ and conc. H₂SO₄** (nitrating mixture) at about 55–60 °C → **nitrobenzene** (H₂SO₄ is the catalyst).
- **Alkylation (Friedel–Crafts)** is catalysed by **anhydrous aluminium chloride (AlCl₃)**.
- **Aromatic vs aliphatic (alkene):** use **bromine water** — alkenes decolourise it rapidly (addition); benzene does not (substitution needs a catalyst).
- **Benzene burns with a very sooty flame** because of its **high carbon content (higher degree of unsaturation)** compared with ethene.""",
}


def _add(part, head, text):
    """Second-pass facts: append to a section already given above, or start it."""
    d = MORE.setdefault(part, {})
    d[head] = (d[head].rstrip() + '\n' + text) if head in d else text


_add('Separation and purification', 'Separation techniques', r"""- **A mixture of sand, salt and ammonium chloride:** **sublimation** (removes NH₄Cl), then **addition of water and filtration** (removes sand), then **evaporation** (recovers salt). A soluble from an insoluble solid: **dissolution followed by filtration**. An **insoluble salt** made by precipitation is collected by **filtering, washing and drying**. An acid impurity in a liquid can be removed by **neutralising with NaOH followed by distillation**. Impure substances melt and boil over a range (and their boiling/melting points vary with the impurity).""")
_add('Kinetic theory of matter', 'The three states of matter', r"""- **Liquids have a fixed volume but no characteristic shape.** **A vapour differs from a gas: unlike a gas, it can be condensed into a liquid by pressure alone** (it is below its critical temperature). Melting and boiling involve **energy absorption**. **Droplets form on a cold bottle** because **water vapour in the air around it loses heat and condenses**. Gas pressure comes from **molecules frequently bombarding the walls** of the container.""")
_add('Gas laws', 'Ideal and real gases', r"""- **Ideal gas assumptions:** molecules **collide without losing energy** (elastic), have negligible volume and no attraction. **At a given temperature all gas molecules have the same average kinetic energy.** Cooling a gas **slows its molecules, so it exerts less pressure**.""")
_add('Gas laws', "Graham's law of diffusion", r"""- **Gases with the same relative molecular mass diffuse at the same rate** — e.g. **carbon(II) oxide (CO, 28) and ethene (C₂H₄, 28)** (also N₂, 28).""")
_add('Atomic structure', 'Discovery of the subatomic particles', r"""- **The electron was discovered by Joseph John (J. J.) Thomson**; the proton by Goldstein/Rutherford; the neutron by Chadwick.""")
_add('Atomic structure', 'Atomic number, mass number and isotopes', r"""- **Mass number = the sum of the protons and neutrons in the nucleus.** **Relative atomic mass is the weighted average mass of all the element's isotopes** (relative to ¹/₁₂ of carbon-12). A Cl⁻ ion has 18 electrons (17 + 1). An element with 6 outer electrons (2,6 or 2,8,6) **belongs to group VI**.""")
_add('Periodicity', 'The periodic table', r"""- **Elements in the same group have the same number of outermost (valence) electrons**, so they react alike. **Period 3 in order: sodium, magnesium, aluminium, silicon, phosphorus, sulphur, chlorine, argon**; group VI includes oxygen, sulphur, **selenium**. Atomic radius **decreases across a period** and increases down a group.""")
_add('Chemical bonding', 'Electrovalent (ionic) bonding', r"""- **Solid ionic compounds (NaCl, KCl) don't conduct** because **strong (cohesive) forces hold their ions immobile**; they conduct when molten or dissolved.""")
_add('Chemical bonding', 'Covalent bonding', r"""- **In a covalent bond each participating atom contributes one electron** to the shared pair (in a dative bond one atom gives both). Atoms forming covalent compounds keep their **normal valence states** (shared, not transferred).""")
_add('Chemical bonding', 'Intermolecular forces', r"""- **Van der Waals forces** are the weak forces between non-polar molecules (they rise with molecular size: **bromine** is a liquid, iodine a solid). **Water boils far higher than methane** because its **intermolecular forces (hydrogen bonds) are stronger**.""")
_add('Radioactivity', 'Detection of radiation', r"""- **Radiation is detected with a Geiger–Müller counter** (also a cloud chamber, photographic film).""")
_add('Radioactivity', 'Uses and dangers of radioactivity', r"""- **Radioactive sources are stored in boxes lined with lead.** **Irradiation with gamma rays** sterilises instruments and preserves food.""")
_add('Solubility', 'Solutions and solubility', r"""- **Water dissolves a wide variety of substances because of its polarity** (the "universal solvent"). **Silver chloride (AgCl) is insoluble.** **Ethyl ethanoate** (an ester) is a solvent for nail varnish and some paints.""")
_add('Pollution', 'Air pollution', r"""- **Vehicle emissions** are the main source of CO, NO₂ and lead in towns. **CFCs destroy the ozone layer, letting excessive ultraviolet light from the sun reach the earth** (skin cancer, eye damage).""")
_add('Pollution', 'Water pollution', r"""- **Untreated industrial and agricultural wastes** in water lead to the **destruction of aquatic (marine) life** — decaying matter and fertiliser-fed algae **deplete the oxygen necessary for aquatic organisms to survive**. Wastes should be **treated before discharge** (burning them causes air pollution instead).""")
_add('Acids, bases and salts', 'Acids', r"""- **An acid spill on the skin: wash at once with plenty of cool running water.** **Stomach antacid: Mg(OH)₂ (or Al(OH)₃) neutralises excess HCl.** Soils become acidic when **microbial activity (decay) produces organic acids**. **Acids conduct electricity and are decomposed by the current** (electrolytes).""")
_add('Acids, bases and salts', 'Bases and alkalis', r"""- **Amphoteric** oxides/hydroxides (ZnO, Al₂O₃, PbO) **can act as a weak acid or a weak base**; water is also amphoteric.""")
_add('Acids, bases and salts', 'Acid–base titrations', r"""- **Indicator choice:** **weak acid v strong base → phenolphthalein**; strong acid v weak base → methyl orange; strong acid v strong base → either.""")
_add('Acids, bases and salts', 'Salts', r"""- **Solubility of silver halides: AgCl > AgBr > AgI** (AgI is least soluble).""")
_add('Redox', 'Tests for oxidising and reducing agents', r"""- **Chlorine oxidises iodide ions to iodine**, which turns **starch blue-black** (moist starch–iodide paper test for chlorine). **Ammonia shows reducing properties**: it reduces hot **copper(II) oxide to copper**. **Magnesium ribbon burns in CO₂** (it reduces CO₂ to carbon). **Silver oxide decomposes on heating** to silver and oxygen.""")
_add('Electrolysis', 'Electrolytes and electrolysis', r"""- **Metals conduct by mobile electrons; electrolytes conduct by mobile ions** (and are decomposed). At the **anode, negative ions are discharged by losing electrons** (oxidation).""")
_add('Electrolysis', 'Electrolysis of some electrolytes', r"""- **Dilute H₂SO₄ (acidified water): hydrogen gas at the cathode, oxygen gas at the anode (2:1)**; around the anode the solution becomes more acidic (**blue litmus turns red as oxygen is evolved**). **Brine (concentrated NaCl): hydrogen gas at the cathode and chlorine gas at the anode**, leaving NaOH. **Dilute NaCl** gives **oxygen** at the anode. **Sodium trioxonitrate(V) (NaNO₃)** solution behaves like acidified water (H₂ and O₂). Electrolysing **hydrochloric acid** gives H₂ and Cl₂.
- **Displacement:** a **more electropositive (reactive) element displaces a less electropositive one** from its salt — e.g. \(\mathrm{X + CuSO_{4} \longrightarrow Cu + XSO_{4}}\) shows X is above copper.""")
_add('Energy changes', 'Types of enthalpy change', r"""- **Endothermic:** **dissolving ammonium chloride crystals in water** (the solution gets cold), **thermal dissociation of NH₄Cl**, photosynthesis. **Exothermic:** neutralisation (\(\mathrm{NaOH + HCl \longrightarrow NaCl + H_{2}O}\)), combustion — **the vessel gets hotter as the reaction proceeds**.""")
_add('Energy changes', 'Entropy and spontaneity', r"""- **Entropy (S) is the degree of disorderliness; enthalpy (H) is the heat content.** Systems tend naturally towards **greater disorder**. **A reaction is spontaneous when ΔG = ΔH − TΔS is negative** — e.g. when **ΔH is zero and TΔS is positive** (mixing of gases).""")
_add('Rates of reaction', 'Factors affecting the rate of reaction', r"""- **A catalyst** speeds a reaction and **shortens the time to reach equilibrium**, but **does not change the position of equilibrium**, the products or the yield, and **cannot start a reaction that would not normally take place**. Rate increases with **temperature, concentration, surface area and addition of a catalyst** (and light: **light converts silver halides to grey metallic silver** in photography). The **initial slope of a rate curve is steepest** because the reactant concentration is highest at the start.""")
_add('Rates of reaction', 'Collision theory', r"""- Molecules must **come into contact (collide) with at least the activation energy** and the right orientation to react.""")
_add('Chemical equilibria', 'The equilibrium constant', r"""- **Writing the reaction in reverse makes K the reciprocal of its original value**, so **K(forward) × K(reverse) = 1**. Le Chatelier: raising the **total pressure** favours the side with fewer gas molecules; **adding concentrated HCl** supplies H⁺ and Cl⁻ and shifts equilibria involving them.""")
_add('Hydrogen', 'Uses of hydrogen', r"""- **Hydrogen is a good fuel because it releases a lot of heat when burnt** (and gives only water). Its uses rely on its **reactivity** (e.g. making ammonia, hardening oils) and its burning in **oxidation** (rocket fuel, oxy-hydrogen flame).""")
_add('Halogens', 'Chemical properties of chlorine', r"""- **Chlorine water in sunlight** decomposes, **giving off oxygen and leaving behind aqueous hydrochloric acid** (\(\mathrm{2HOCl \longrightarrow 2HCl + O_{2}}\)). **Chlorofluorocarbons (CFCs)** are halogen compounds that damage the ozone layer.""")
_add('Oxygen and Sulphur', 'Hardness of water', r"""- **Permanent hardness** is caused by **calcium tetraoxosulphate(VI) (CaSO₄)** and **magnesium salts such as magnesium trioxosilicate(IV)/sulphate**, removed by washing soda, which **converts the soluble calcium salt into insoluble calcium trioxocarbonate(IV)**.""")
_add('Oxygen and Sulphur', 'Water treatment (purification for towns)', r"""- **Alum (potash alum) helps the coagulation of fine and organic particles** so they settle (sedimentation); chlorine kills germs.""")
_add('Oxygen and Sulphur', 'Sulphur(IV) oxide (SO₂)', r"""- **SO₂ + Cl₂ + water → dilute sulphuric acid and hydrochloric acid** (SO₂ is the reducing agent).""")
_add('Nitrogen', 'Ammonia (NH₃)', r"""- **Lab preparation:** heat an ammonium salt with an alkali (NH₄Cl + Ca(OH)₂); the flask is **tilted (mouth down) to stop condensed water running back and cracking the hot flask**; **dry ammonia by passing it directly through calcium oxide (quicklime)** — not conc. H₂SO₄ or CaCl₂, which react with it.""")
_add('Nitrogen', 'Trioxonitrate(V) acid (nitric acid, HNO₃)', r"""- **Test for an acid: effervescence (CO₂) with a saturated sodium trioxocarbonate(IV) (Na₂CO₃) solution.**""")
_add('Carbon', 'Carbon(IV) oxide (CO₂)', r"""- **CO₂ is absorbed (removed from a gas mixture) by bubbling it through sodium hydroxide solution**; it is detected with lime water.""")
_add('Carbon', 'Allotropes of carbon', r"""- **Allotropy** is shown by carbon, sulphur, phosphorus, tin and oxygen (O₂/O₃) — **chlorine does not exhibit allotropy**.""")
_add('General and alkali metals', 'Sodium', r"""- **Sodium reacts vigorously on exposure to air (and water)**, so it is **stored under kerosene/paraffin oil**.""")
_add('General and alkali metals', 'General properties of metals', r"""- Chlorine and alum are used in the **treatment of (polluted) water**.""")
_add('Alkaline-earth metals and aluminium', 'Aluminium', r"""- **Aluminium resists corrosion because it forms a thin, protective oxide film over its surface.**""")
_add('Alkaline-earth metals and aluminium', 'Test for calcium ions (Ca²⁺)', r"""- **Flame test: calcium gives a brick-red flame** — exam keys word it "**brick-red when viewed through blue glass**". Calcium and zinc both give white precipitates with NaOH; only zinc's dissolves in excess.""")
_add('Tin and transition metals', 'The first-row transition metals', r"""- **Transition metals have partially filled d-orbitals**, giving variable valency, coloured ions, catalytic activity and complexes. **Zinc hydroxide dissolves in excess ammonia** because zinc **forms a soluble complex** (as does copper).""")
_add('Tin and transition metals', 'Iron', r"""- **Blast furnace:** hot air is blown in through pipes called **tuyeres** near the base.""")
_add('Tin and transition metals', 'Alloys', r"""- **Alloys are made by melting the metals together and cooling the molten mixture** of the necessary elements.""")
_add('Aliphatic hydrocarbons', 'Petroleum (crude oil)', r"""- **Cracking breaks large (long-chain) hydrocarbon molecules into smaller (shorter) ones** — e.g. to make more petrol and alkenes. **Alkanes are good fuels because they evolve a lot of heat when burnt.**""")
_add('Aliphatic hydrocarbons', 'Distinguishing tests for hydrocarbons', r"""- **Alkenes and alkynes decolourise bromine water and acidified potassium tetraoxomanganate(VII) (KMnO₄)**; alkanes do not.""")
_add('Aromatic hydrocarbons', 'Chemical properties of benzene', r"""- **Nitration of benzene uses concentrated trioxonitrate(V) acid with concentrated tetraoxosulphate(VI) acid** (H₂SO₄) as catalyst.""")
_add('Oxygen-containing organic compounds', 'Reactions of alkanols (ethanol)', r"""- **Alkanols are oxidised by acidified potassium dichromate(VI) (K₂Cr₂O₇ in tetraoxosulphate(VI) acid)**: orange → green, giving alkanals then alkanoic acids.""")
