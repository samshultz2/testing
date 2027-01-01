r"""Chemistry formula and fact sheet: every JAMB syllabus topic (the headings
match the coded topics in utils/ready_notes/chemistry.py PLAN). Each formula
says what its letters stand for; "⚡ Shortcut:" gives the fastest exam route
where one exists. Maths only in \( \) and \[ \].
"""

BODY = r"""
## Separation and purification
- **Methods:** filtration (insoluble solid from liquid) · evaporation / crystallisation (dissolved solid) · simple distillation (solvent from solution) · fractional distillation (miscible liquids with close boiling points) · separating funnel (immiscible liquids) · sublimation (iodine, ammonium chloride, naphthalene) · chromatography (dyes, inks) · magnet (iron filings) ⚡ Shortcut: match the method to the property that differs (solubility, boiling point, magnetism, sublimation)
- **Chromatography:** \( R_f = \dfrac{\text{distance moved by the spot}}{\text{distance moved by the solvent}} \) ⚡ Where: \(R_f\) is always less than 1
- **Purity tests:** a pure substance has a sharp melting point and a fixed boiling point ⚡ Shortcut: impurities lower the melting point and raise the boiling point
- **Crude oil** is separated by fractional distillation; **liquid air** by fractional distillation (nitrogen boils first, \(-196^\circ\)C)

## Chemical combination
- **Laws:** conservation of mass · definite proportions (a compound always has the same composition) · multiple proportions (masses of one element combining with a fixed mass of another are in simple ratios) · reciprocal proportions
- **Percentage by mass:** \( \%\,\text{of element} = \dfrac{\text{mass of element in formula}}{\text{relative formula mass}} \times 100 \)
- **Empirical formula:** divide each % by its relative atomic mass, then by the smallest answer ⚡ Shortcut: molecular formula \( = n \times \) empirical formula, \( n = \dfrac{\text{relative molecular mass}}{\text{empirical formula mass}} \)
- **The mole:** \( n = \dfrac{m}{M} = \dfrac{N}{L} = \dfrac{V}{22.4} \) ⚡ Where: \(m\) = mass (g), \(M\) = molar mass, \(N\) = number of particles, \( L = 6.02 \times 10^{23} \), \(V\) = gas volume in dm³ at s.t.p.
- **Reacting masses:** use the mole ratio from the balanced equation ⚡ Shortcut: mass of B \( = \) mass of A \( \times \dfrac{\text{moles of B} \times M_B}{\text{moles of A} \times M_A} \) from the equation
- **Water of crystallisation:** moles of water ÷ moles of anhydrous salt gives \(x\) in \( \mathrm{CuSO_4 \cdot xH_2O} \)

## Kinetic theory of matter
- **Particles** are always moving; their average kinetic energy is proportional to the kelvin temperature ⚡ Shortcut: \( T(\text{K}) = \theta(^\circ\text{C}) + 273 \)
- **Changes of state:** melting, boiling, evaporation, condensation, freezing, sublimation · temperature stays constant during a change of state
- **Diffusion:** fastest in gases; explains smells spreading · Brownian motion shows particles move randomly
- **Evaporation vs boiling:** evaporation at any temperature, from the surface, causes cooling; boiling at a fixed temperature, throughout the liquid

## Gas laws
- **Boyle:** \( P_1V_1 = P_2V_2 \) · **Charles:** \( \dfrac{V_1}{T_1} = \dfrac{V_2}{T_2} \) · **general:** \( \dfrac{P_1V_1}{T_1} = \dfrac{P_2V_2}{T_2} \) ⚡ Where: \(T\) in kelvin ⚡ Shortcut: s.t.p. = 273 K and 760 mmHg (1 atm)
- **Ideal gas equation:** \( PV = nRT \) ⚡ Where: \( R = 8.314\ \text{J mol}^{-1}\text{K}^{-1} = 0.082\ \text{atm dm}^3\text{mol}^{-1}\text{K}^{-1} \)
- **Graham's law of diffusion:** \( \dfrac{r_1}{r_2} = \sqrt{\dfrac{M_2}{M_1}} = \dfrac{t_2}{t_1} \) ⚡ Where: \(r\) = rate, \(M\) = molar mass, \(t\) = time for the same volume ⚡ Shortcut: hydrogen (\(M = 2\)) diffuses 4 times as fast as oxygen (\(M = 32\))
- **Dalton's law of partial pressures:** \( P_{\text{total}} = p_1 + p_2 + \dots \) ⚡ Shortcut: gas collected over water: \( p_{\text{gas}} = P_{\text{atm}} - \text{SVP of water} \)
- **Gay-Lussac's law:** reacting gas volumes are in simple whole-number ratios (the mole ratio) · **Avogadro's law:** equal volumes of gases at the same temperature and pressure contain equal numbers of molecules
- **Molar volume:** 22.4 dm³ at s.t.p. (24 dm³ at room temperature) · vapour density \( = \dfrac{M}{2} \) ⚡ Shortcut: relative molecular mass \( = 2 \times \) vapour density

## Atomic structure
- **Particles:** proton (+1, mass 1), neutron (0, mass 1), electron (−1, mass \( \tfrac{1}{1840} \))
- **Numbers:** mass number \( A = Z + N \) ⚡ Where: \(Z\) = atomic number (protons), \(N\) = neutrons ⚡ Shortcut: neutrons \( = A - Z \); in an ion, electrons \( = Z - \text{charge} \) (e.g. \( \mathrm{Mg^{2+}} \): 12 − 2 = 10)
- **Relative atomic mass from isotopes:** \( A_r = \dfrac{\sum(\text{mass} \times \text{abundance})}{100} \) ⚡ Shortcut: chlorine: \( \dfrac{35 \times 75 + 37 \times 25}{100} = 35.5 \)
- **Electron shells:** maximum \( 2n^2 \) electrons in shell \(n\) (2, 8, 18 …) · sub-levels fill in the order 1s 2s 2p 3s 3p 4s 3d ⚡ Shortcut: 4s fills before 3d; Cr is \( [\mathrm{Ar}]\,3d^5 4s^1 \), Cu is \( [\mathrm{Ar}]\,3d^{10} 4s^1 \)
- **Orbitals:** s holds 2, p holds 6, d holds 10, f holds 14 · Hund's rule: fill orbitals singly first · Pauli: two electrons per orbital with opposite spins
- **Quantum numbers:** principal \(n\), azimuthal \(l\) (0 to \(n - 1\)), magnetic \(m\) (\(-l\) to \(+l\)), spin \( \pm\tfrac12 \)

## Periodicity
- **Position:** group = electrons in the outer shell (main groups); period = number of shells ⚡ Shortcut: 2, 8, 7 → period 3, group 7 (chlorine)
- **Across a period (left to right):** atomic radius falls, ionisation energy and electronegativity rise, metallic character falls
- **Down a group:** atomic radius rises, ionisation energy falls · metals become more reactive, non-metals less reactive ⚡ Shortcut: most reactive metal bottom-left (francium/caesium), most reactive non-metal top-right (fluorine)
- **Ions:** positive ions are smaller than their atoms; negative ions are larger
- **Periodic law:** properties of elements are periodic functions of their atomic numbers

## Chemical bonding
- **Ionic (electrovalent):** metal gives electrons to a non-metal · high melting points, conduct when molten or dissolved, soluble in water
- **Covalent:** shared electron pairs between non-metals · low melting points (simple molecules), do not conduct · dative (coordinate): both shared electrons come from one atom (\( \mathrm{NH_4^+} \), \( \mathrm{H_3O^+} \))
- **Shapes (electron pairs):** 2 pairs linear (180°, \( \mathrm{BeCl_2} \), \( \mathrm{CO_2} \)) · 3 trigonal planar (120°, \( \mathrm{BF_3} \)) · 4 tetrahedral (109.5°, \( \mathrm{CH_4} \)) · 3 bond + 1 lone pair pyramidal (107°, \( \mathrm{NH_3} \)) · 2 bond + 2 lone pairs bent (104.5°, \( \mathrm{H_2O} \)) ⚡ Shortcut: each lone pair squeezes the angle by about 2.5°
- **Metallic bonding:** positive ions in a sea of electrons → conduct, malleable, ductile
- **Intermolecular forces:** hydrogen bonding (H on N, O or F: high boiling point of water, HF, \( \mathrm{NH_3} \)) > dipole–dipole > van der Waals
- **Giant covalent:** diamond (hard, no conduction), graphite (soft, conducts: free electrons), silicon(IV) oxide

## Radioactivity
- **Alpha** \( \mathrm{^4_2He} \): mass −4, atomic number −2 · **beta** \( \mathrm{^{\;\;0}_{-1}e} \): mass same, atomic number +1 · **gamma**: no change in mass or number ⚡ Shortcut: balance the top numbers and the bottom numbers separately
- **Penetration and ionisation:** alpha (stopped by paper, most ionising) < beta (aluminium) < gamma (thick lead, least ionising)
- **Half-life:** mass left \( = m_0\left(\tfrac12\right)^n \), \( n = \dfrac{t}{t_{1/2}} \) ⚡ Shortcut: after 4 half-lives \( \tfrac{1}{16} \) remains; fraction decayed \( = 1 - \left(\tfrac12\right)^n \)
- **Fission** (heavy nucleus splits: nuclear reactors, atomic bomb) · **fusion** (light nuclei join: the sun, hydrogen bomb) · energy \( E = \Delta mc^2 \)
- **Uses:** carbon-14 dating, cobalt-60 cancer treatment, tracers, sterilising, smoke detectors

## Solubility
- **Solubility:** \( \dfrac{\text{moles (or grams) of solute}}{\text{dm}^3 \text{ (or 100 g) of solvent}} \) at a stated temperature ⚡ Shortcut: mol dm⁻³ \( = \dfrac{\text{g dm}^{-3}}{M} \)
- **Crystals on cooling:** mass deposited = solubility at the higher temperature − solubility at the lower temperature (same mass of solvent) ⚡ Shortcut: scale to the actual mass of solvent used
- **Temperature:** most solids dissolve more as temperature rises; gases dissolve less (warm fizzy drinks go flat)
- **Saturated, unsaturated, supersaturated** solutions · solubility curves
- **Solubility rules:** all Na, K, \( \mathrm{NH_4^+} \) salts and all nitrates dissolve · chlorides dissolve except AgCl, \( \mathrm{PbCl_2} \) · sulphates dissolve except \( \mathrm{BaSO_4} \), \( \mathrm{PbSO_4} \), \( \mathrm{CaSO_4} \) (slightly) · carbonates insoluble except Na, K, \( \mathrm{NH_4^+} \)

## Air
- **Composition by volume:** nitrogen 78%, oxygen 21%, argon ≈ 0.9%, carbon(IV) oxide ≈ 0.03%, water vapour (varies) ⚡ Shortcut: oxygen used up by burning phosphorus or rusting ≈ \( \tfrac15 \) of the air
- **Air is a mixture:** its composition varies, its parts can be separated physically (fractional distillation of liquid air)
- **Rusting** needs both air (oxygen) and water · prevented by painting, oiling, galvanising (zinc), tin plating, sacrificial protection
- **Tests:** oxygen relights a glowing splint · carbon(IV) oxide turns lime water milky

## Pollution
- **Air pollutants:** CO (from incomplete burning; blocks haemoglobin) · \( \mathrm{SO_2} \) and oxides of nitrogen (acid rain) · lead compounds · smoke and dust · CFCs (ozone layer damage)
- **Greenhouse gases:** \( \mathrm{CO_2} \), methane, water vapour → global warming
- **Water pollution:** sewage, fertilisers (eutrophication), oil spills, industrial waste · **land:** non-biodegradable plastics, refuse ⚡ Shortcut: acid rain = \( \mathrm{SO_2} \) + \( \mathrm{NO_2} \); ozone depletion = CFCs; global warming = \( \mathrm{CO_2} \)
- **Control:** catalytic converters, scrubbers, recycling, treating sewage

## Acids, bases and salts
- **pH:** \( \text{pH} = -\log[\mathrm{H^+}] \) · \( \text{pOH} = -\log[\mathrm{OH^-}] \) · \( \text{pH} + \text{pOH} = 14 \) (at 25 °C) ⚡ Shortcut: \( [\mathrm{H^+}] = 10^{-3} \) → pH 3; each pH unit is a factor of 10
- **Water:** \( K_w = [\mathrm{H^+}][\mathrm{OH^-}] = 10^{-14} \)
- **Titration:** \( \dfrac{C_AV_A}{C_BV_B} = \dfrac{n_A}{n_B} \) ⚡ Where: \(C\) = concentration (mol dm⁻³), \(V\) = volume, \(n\) = moles in the balanced equation ⚡ Shortcut: \( \mathrm{H_2SO_4} \) with NaOH: \( n_A : n_B = 1 : 2 \)
- **Concentration:** \( C = \dfrac{n}{V} \) (V in dm³) · mass concentration \( = C \times M \) · dilution \( C_1V_1 = C_2V_2 \)
- **Definitions:** Arrhenius (acids give \( \mathrm{H^+} \) in water) · Brønsted–Lowry (acid = proton donor, base = proton acceptor) · Lewis (acid = electron-pair acceptor)
- **Indicators:** strong acid + strong base → any; strong acid + weak base → methyl orange; weak acid + strong base → phenolphthalein ⚡ Shortcut: "the indicator follows the strong one": methyl orange for strong acids, phenolphthalein for strong bases
- **Salts:** normal (\( \mathrm{NaCl} \)), acid (\( \mathrm{NaHSO_4} \)), basic (\( \mathrm{Zn(OH)Cl} \)), double (alum) · hydrolysis: salt of a weak acid and strong base is alkaline (\( \mathrm{Na_2CO_3} \)); of a strong acid and weak base is acidic (\( \mathrm{NH_4Cl} \))
- **Efflorescent** (loses water to air: washing soda) · **deliquescent** (absorbs water and dissolves: NaOH, \( \mathrm{CaCl_2} \)) · **hygroscopic** (absorbs water without dissolving: conc. \( \mathrm{H_2SO_4} \))

## Redox
- **Definitions:** oxidation = loss of electrons / gain of oxygen / loss of hydrogen / increase in oxidation number; reduction is the opposite ⚡ Shortcut: "OIL RIG" — Oxidation Is Loss, Reduction Is Gain (of electrons)
- **Oxidation number rules:** element = 0 · O = −2 (peroxides −1) · H = +1 (metal hydrides −1) · sum in a compound = 0, in an ion = its charge ⚡ Shortcut: Mn in \( \mathrm{KMnO_4} \): \( 1 + x - 8 = 0 \Rightarrow x = +7 \)
- **Agents:** oxidising agent is itself reduced (gains electrons); reducing agent is itself oxidised
- **Common oxidising agents:** \( \mathrm{KMnO_4} \) (purple → colourless), \( \mathrm{K_2Cr_2O_7} \) (orange → green), \( \mathrm{Cl_2} \), \( \mathrm{H_2O_2} \), conc. \( \mathrm{HNO_3} \) · reducing agents: \( \mathrm{H_2} \), C, CO, \( \mathrm{H_2S} \), \( \mathrm{SO_2} \)
- **Balancing:** electrons lost = electrons gained

## Electrolysis
- **Faraday's first law:** \( m = \dfrac{MIt}{nF} \) ⚡ Where: \(m\) = mass deposited, \(M\) = molar mass, \(I\) = current (A), \(t\) = time (s), \(n\) = charge on the ion, \( F = 96\,500\ \text{C mol}^{-1} \) ⚡ Shortcut: charge \( Q = It \); 1 mole of electrons = 96 500 C
- **Second law:** same charge → moles deposited \( \propto \dfrac{1}{n} \) ⚡ Shortcut: \( \dfrac{m_1}{m_2} = \dfrac{M_1/n_1}{M_2/n_2} \) for cells in series
- **Electrodes:** cations go to the cathode (reduction), anions to the anode (oxidation) ⚡ Shortcut: "AN OX, RED CAT"
- **Preferential discharge:** lower in the electrochemical series discharged first (\( \mathrm{Cu^{2+}} \) before \( \mathrm{H^+} \) before \( \mathrm{Na^+} \)); \( \mathrm{OH^-} \) before \( \mathrm{SO_4^{2-}} \), \( \mathrm{NO_3^-} \); concentration and electrode type also matter (conc. \( \mathrm{Cl^-} \) gives chlorine; copper anode dissolves)
- **Results:** dilute \( \mathrm{H_2SO_4} \) → \( \mathrm{H_2} \) : \( \mathrm{O_2} \) = 2 : 1 · brine → \( \mathrm{H_2} \) (cathode), \( \mathrm{Cl_2} \) (anode), NaOH left · \( \mathrm{CuSO_4} \) with copper electrodes → copper moves from anode to cathode
- **Uses:** extraction of Na, Al, purification of copper, electroplating, manufacture of NaOH and \( \mathrm{Cl_2} \)
- **Cell e.m.f.:** \( E_{\text{cell}} = E_{\text{cathode}} - E_{\text{anode}} \) (right − left) ⚡ Shortcut: a positive \( E_{\text{cell}} \) means the reaction goes

## Energy changes
- **Enthalpy change:** exothermic \( \Delta H < 0 \) (heat given out) · endothermic \( \Delta H > 0 \)
- **From experiment:** \( \Delta H = -\dfrac{mc\Delta T}{n} \) ⚡ Where: \(m\) = mass of solution (g), \( c = 4.2\ \text{J g}^{-1}\text{K}^{-1} \), \(n\) = moles reacting
- **Hess's law:** total enthalpy change is the same whatever the route ⚡ Shortcut: \( \Delta H_{\text{reaction}} = \sum \Delta H_f(\text{products}) - \sum \Delta H_f(\text{reactants}) \)
- **Bond energies:** \( \Delta H = \sum(\text{bonds broken}) - \sum(\text{bonds made}) \) ⚡ Shortcut: breaking bonds takes in energy, making bonds gives it out
- **Spontaneity:** \( \Delta G = \Delta H - T\Delta S \); a reaction goes on its own when \( \Delta G < 0 \) ⚡ Where: \(\Delta S\) = entropy change ⚡ Shortcut: \( \Delta H < 0 \) and \( \Delta S > 0 \) → always spontaneous
- **Standard conditions:** 298 K, 1 atm, 1 mol dm⁻³ · heat of neutralisation (strong acid + strong base) ≈ \( -57\ \text{kJ mol}^{-1} \)

## Rates of reaction
- **Rate:** \( \dfrac{\text{change in amount}}{\text{time taken}} \) · rate \( \propto \dfrac{1}{\text{time}} \)
- **Factors:** concentration (pressure for gases), temperature, surface area, catalyst, light ⚡ Shortcut: a 10 °C rise roughly doubles the rate
- **Collision theory:** particles must collide with energy at least the activation energy · catalysts lower the activation energy and are unchanged at the end
- **Graphs:** steepest at the start; a catalyst makes the curve steeper but gives the same final amount ⚡ Shortcut: more surface area or concentration changes the speed, not the amount made (unless more reactant is added)
- **Rate law:** rate \( = k[\mathrm{A}]^x[\mathrm{B}]^y \) · half-life of a first-order reaction \( t_{1/2} = \dfrac{0.693}{k} \)

## Chemical equilibria
- **Equilibrium constant** for \( a\mathrm{A} + b\mathrm{B} \rightleftharpoons c\mathrm{C} + d\mathrm{D} \): \( K_c = \dfrac{[\mathrm{C}]^c[\mathrm{D}]^d}{[\mathrm{A}]^a[\mathrm{B}]^b} \) ⚡ Shortcut: products over reactants, each raised to its coefficient; leave out pure solids and liquids
- **Le Chatelier's principle:** the system shifts to oppose any change ⚡ Shortcut: more pressure → side with fewer gas moles; higher temperature → endothermic direction; catalyst → no shift (equilibrium just reached faster)
- **Only temperature** changes the value of \(K\) · equal gas moles on both sides → pressure has no effect
- **Haber process:** \( \mathrm{N_2 + 3H_2 \rightleftharpoons 2NH_3} \), \( \Delta H < 0 \): iron catalyst, about 450 °C, 200 atm · **contact process:** \( \mathrm{2SO_2 + O_2 \rightleftharpoons 2SO_3} \): vanadium(V) oxide catalyst, about 450 °C
- **Relation:** \( K_p = K_c(RT)^{\Delta n} \) ⚡ Where: \(\Delta n\) = gas moles of products − reactants

## Hydrogen
- **Preparation:** zinc + dilute HCl or \( \mathrm{H_2SO_4} \) · industrially from natural gas (steam reforming) and electrolysis of water
- **Properties:** lightest gas, burns with a pop (test: "squeaky pop" with a lighted splint), reducing agent (reduces hot CuO to copper)
- **Uses:** hardening oils into margarine (with nickel catalyst), Haber process, rocket fuel, balloons (formerly)
- **Isotopes:** protium (\( ^1\mathrm{H} \)), deuterium (\( ^2\mathrm{H} \)), tritium (\( ^3\mathrm{H} \)) ⚡ Shortcut: not prepared with nitric acid (it oxidises hydrogen to water) or with very reactive metals (too violent)

## Halogens
- **Group 7:** fluorine, chlorine, bromine, iodine · reactivity falls down the group ⚡ Shortcut: a more reactive halogen displaces a less reactive one from its salt: \( \mathrm{Cl_2 + 2KBr \to 2KCl + Br_2} \)
- **States and colours:** \( \mathrm{F_2} \) pale yellow gas · \( \mathrm{Cl_2} \) greenish-yellow gas · \( \mathrm{Br_2} \) red-brown liquid · \( \mathrm{I_2} \) grey-black solid (violet vapour)
- **Chlorine preparation:** conc. HCl + \( \mathrm{MnO_2} \) (or \( \mathrm{KMnO_4} \)) · test: bleaches damp litmus (turns red first)
- **Bleaching:** \( \mathrm{Cl_2 + H_2O \to HCl + HOCl} \); HOCl bleaches by oxidation (needs moisture)
- **Tests for halides:** silver nitrate gives white AgCl (dissolves in \( \mathrm{NH_3} \)), cream AgBr, yellow AgI
- **Hydrogen halides:** acid strength HI > HBr > HCl > HF (HF weak: strong H–F bond)

## Oxygen and Sulphur
- **Oxygen preparation:** heating \( \mathrm{KClO_3} \) with \( \mathrm{MnO_2} \) catalyst, or \( \mathrm{H_2O_2} \) with \( \mathrm{MnO_2} \) · industrially from liquid air
- **Oxides:** acidic (non-metal: \( \mathrm{CO_2} \), \( \mathrm{SO_2} \)) · basic (metal: CaO, \( \mathrm{Na_2O} \)) · amphoteric (ZnO, \( \mathrm{Al_2O_3} \), PbO) · neutral (CO, NO, \( \mathrm{N_2O} \), \( \mathrm{H_2O} \)) ⚡ Shortcut: amphoteric metals: "ZAP" — Zinc, Aluminium, Pb (lead)
- **Sulphur allotropes:** rhombic (stable below 96 °C) and monoclinic (above 96 °C) · plastic sulphur
- **Sulphuric acid (contact process):** S → \( \mathrm{SO_2} \) → \( \mathrm{SO_3} \) (\( \mathrm{V_2O_5} \)) → absorbed in conc. \( \mathrm{H_2SO_4} \) to make oleum → diluted ⚡ Shortcut: never dissolve \( \mathrm{SO_3} \) directly in water (forms a mist)
- **Conc. \( \mathrm{H_2SO_4} \):** dehydrating (sugar → carbon), oxidising, drying agent · **\( \mathrm{SO_2} \):** bleaches by reduction, turns acidified \( \mathrm{K_2Cr_2O_7} \) orange → green
- **\( \mathrm{H_2S} \):** rotten-egg smell, turns lead(II) acetate paper black

## Nitrogen
- **Preparation:** heating ammonium nitrite (or \( \mathrm{NH_4Cl} \) + \( \mathrm{NaNO_2} \)) · industrially from liquid air · nitrogen is unreactive (triple bond)
- **Ammonia:** laboratory: ammonium salt + alkali (e.g. \( \mathrm{NH_4Cl + Ca(OH)_2} \)), dried with CaO · industry: Haber process · test: turns damp red litmus blue, white fumes with HCl ⚡ Shortcut: ammonia is collected by upward delivery (lighter than air) and dried with CaO, not conc. \( \mathrm{H_2SO_4} \) or \( \mathrm{CaCl_2} \)
- **Nitric acid:** Ostwald process: \( \mathrm{NH_3} \) → NO (Pt catalyst) → \( \mathrm{NO_2} \) → \( \mathrm{HNO_3} \) · laboratory: \( \mathrm{KNO_3} \) + conc. \( \mathrm{H_2SO_4} \)
- **Heating nitrates:** Na, K nitrates → nitrite + \( \mathrm{O_2} \) · most metal nitrates → oxide + \( \mathrm{NO_2} \) (brown) + \( \mathrm{O_2} \) · Ag, Hg nitrates → metal + \( \mathrm{NO_2} \) + \( \mathrm{O_2} \)
- **Nitrogen cycle:** fixation (lightning, nodule bacteria), nitrification, denitrification
- **Test for nitrate:** brown ring test (\( \mathrm{FeSO_4} \) + conc. \( \mathrm{H_2SO_4} \))

## Carbon
- **Allotropes:** diamond (hardest, no conduction: each C bonded to 4) · graphite (soft, conducts, lubricant: layers) · fullerenes · amorphous forms (charcoal, coke, soot)
- **\( \mathrm{CO_2} \):** made by acid + carbonate · turns lime water milky (excess makes it clear again: \( \mathrm{Ca(HCO_3)_2} \)) · used in fire extinguishers, fizzy drinks, dry ice
- **CO:** poisonous, burns with a blue flame, reducing agent (extraction of iron)
- **Carbonates on heating:** \( \mathrm{Na_2CO_3} \), \( \mathrm{K_2CO_3} \) stable · others → oxide + \( \mathrm{CO_2} \) · hydrogencarbonates → carbonate + \( \mathrm{H_2O} \) + \( \mathrm{CO_2} \)
- **Hard water:** temporary (\( \mathrm{Ca(HCO_3)_2} \): removed by boiling) · permanent (\( \mathrm{CaSO_4} \), \( \mathrm{MgSO_4} \): removed by washing soda, ion exchange) ⚡ Shortcut: boiling removes only temporary hardness
- **Coal products:** destructive distillation gives coke, coal gas, coal tar, ammoniacal liquor

## General and alkali metals
- **Reactivity series:** K, Na, Ca, Mg, Al, Zn, Fe, Sn, Pb, (H), Cu, Hg, Ag, Au ⚡ Shortcut: "Please Send Cats, Monkeys And Zebras In Large Hired Cages Made Simply Gold" — Potassium, Sodium, Calcium, Magnesium, Aluminium, Zinc, Iron, Lead, Hydrogen, Copper, Mercury, Silver, Gold (tin sits between iron and lead)
- **Extraction:** above Al → electrolysis of molten compounds · Zn to Cu → reduction with carbon or CO · Ag, Au found free ⚡ Shortcut: the higher in the series, the harder to extract
- **Metallic properties:** conduct, malleable, ductile, lustrous, form basic oxides, form positive ions
- **Alkali metals (group 1):** soft, low density, stored under oil · react with water to give alkali + hydrogen, more violently down the group · flame colours: Li red, Na yellow-orange, K lilac
- **Sodium compounds:** NaOH (Castner–Kellner / membrane cell, from brine) · \( \mathrm{Na_2CO_3} \) (Solvay process) · NaCl (common salt)
- **Alloys:** brass (Cu + Zn) · bronze (Cu + Sn) · steel (Fe + C) · solder (Pb + Sn) · duralumin (Al + Cu + Mg)

## Alkaline-earth metals and aluminium
- **Group 2:** Be, Mg, Ca, Sr, Ba · reactivity rises down the group · flame colours: Ca brick-red, Sr crimson, Ba apple-green
- **Calcium compounds:** limestone \( \mathrm{CaCO_3} \) → quicklime CaO (heat) → slaked lime \( \mathrm{Ca(OH)_2} \) (add water) · plaster of Paris \( \mathrm{CaSO_4 \cdot \tfrac12 H_2O} \)
- **Aluminium:** extracted by electrolysis of alumina (from bauxite) dissolved in molten cryolite ⚡ Shortcut: cryolite lowers the melting point of alumina, saving energy
- **Aluminium properties:** light, resists corrosion (thin oxide layer), amphoteric oxide and hydroxide · used for cooking pots, aircraft, overhead cables
- **Tests:** \( \mathrm{Al^{3+}} \) gives a white precipitate with NaOH that dissolves in excess (\( \mathrm{Zn^{2+}} \) too; \( \mathrm{Ca^{2+}} \) white precipitate stays)

## Tin and transition metals
- **Transition metals:** variable oxidation states, coloured compounds, catalysts, form complex ions ⚡ Shortcut: Fe (Haber), Ni (hardening oils), \( \mathrm{V_2O_5} \) (contact process), Pt (Ostwald)
- **Iron:** blast furnace: iron ore + coke + limestone; CO reduces \( \mathrm{Fe_2O_3} \); limestone removes silica as slag (\( \mathrm{CaSiO_3} \)) · cast iron (brittle, 4% C) → steel
- **Tests with NaOH:** \( \mathrm{Fe^{2+}} \) green precipitate · \( \mathrm{Fe^{3+}} \) reddish-brown · \( \mathrm{Cu^{2+}} \) blue (deep blue solution with excess \( \mathrm{NH_3} \)) ⚡ Shortcut: green → iron(II), rusty brown → iron(III), blue → copper
- **Copper:** extracted from copper pyrites; purified by electrolysis · \( \mathrm{CuSO_4 \cdot 5H_2O} \) blue, anhydrous white (test for water)
- **Tin:** extracted from cassiterite (\( \mathrm{SnO_2} \)) by reduction with carbon · used for tin plating and solder · amphoteric oxide

## Aliphatic hydrocarbons
- **General formulae:** alkanes \( \mathrm{C_nH_{2n+2}} \) · alkenes \( \mathrm{C_nH_{2n}} \) · alkynes \( \mathrm{C_nH_{2n-2}} \) ⚡ Shortcut: the formula tells the family: \( \mathrm{C_5H_{10}} \) fits \( \mathrm{C_nH_{2n}} \) → alkene (or cycloalkane)
- **Names by carbons:** meth 1, eth 2, prop 3, but 4, pent 5, hex 6, hept 7, oct 8 ⚡ Shortcut: "Monkeys Eat Peeled Bananas" for 1–4
- **Alkanes:** saturated, substitution with chlorine in light, burn cleanly · **alkenes:** unsaturated, addition reactions (hydrogen, halogens, water, HBr), decolourise bromine water, polymerise
- **Markovnikov's rule:** in adding HX, H goes to the carbon that already has more hydrogens
- **Isomers:** same molecular formula, different structure · butane has 2, pentane 3, hexane 5 structural isomers · geometric (cis/trans) isomers in alkenes
- **Ethyne:** calcium carbide + water · burns hot in oxygen (welding) · decolourises bromine water
- **Combustion:** \( \mathrm{C_xH_y} + \left(x + \tfrac y4\right)\mathrm{O_2} \to x\mathrm{CO_2} + \tfrac y2 \mathrm{H_2O} \) ⚡ Shortcut: volume of \( \mathrm{CO_2} \) = number of carbons × volume of hydrocarbon
- **Petroleum:** fractions in order of boiling point: refinery gas, petrol, naphtha, kerosene, diesel, lubricating oil, bitumen · cracking breaks big molecules into smaller alkanes and alkenes · octane number measures petrol quality

## Aromatic hydrocarbons
- **Benzene:** \( \mathrm{C_6H_6} \), a ring with delocalised electrons; each C–C bond is between single and double
- **Reactions:** prefers substitution (keeps the stable ring): nitration (conc. \( \mathrm{HNO_3} \) + conc. \( \mathrm{H_2SO_4} \)), halogenation (with \( \mathrm{FeBr_3} \) catalyst), Friedel–Crafts · addition only under harsh conditions (hydrogen + Ni → cyclohexane) ⚡ Shortcut: benzene does NOT decolourise bromine water easily, unlike alkenes
- **Burning:** a very smoky (sooty) flame because of the high carbon content
- **Uses:** solvents, making dyes, drugs, explosives (TNT), plastics (styrene)

## Oxygen-containing organic compounds
- **Functional groups:** alcohol –OH · aldehyde –CHO · ketone C=O · carboxylic acid –COOH · ester –COO– · ether –O–
- **Alcohols** \( \mathrm{C_nH_{2n+1}OH} \): primary → aldehyde → acid (oxidation) · secondary → ketone · tertiary → not easily oxidised ⚡ Shortcut: acidified \( \mathrm{K_2Cr_2O_7} \) turns orange → green with primary and secondary alcohols, not tertiary
- **Ethanol:** made by fermentation of sugar (yeast, zymase) or hydration of ethene · test: iodoform (yellow precipitate with \( \mathrm{I_2} \) + NaOH)
- **Esterification:** acid + alcohol ⇌ ester + water (conc. \( \mathrm{H_2SO_4} \) catalyst) ⚡ Shortcut: name = alcohol part + acid part: ethanol + ethanoic acid → ethyl ethanoate (fruity smell)
- **Aldehyde tests:** Tollens' reagent (silver mirror) and Fehling's solution (brick-red) — ketones give neither
- **Acids:** ethanoic acid (vinegar); react with carbonates to give \( \mathrm{CO_2} \) · **soaps:** fats/oils + NaOH (saponification) → soap + glycerol
- **Carbohydrates:** glucose (\( \mathrm{C_6H_{12}O_6} \)), sucrose, starch (iodine → blue-black) · **proteins:** amino acids joined by peptide links · **polymers:** addition (polythene) and condensation (nylon, terylene)
"""
