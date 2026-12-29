"""Physics: facts the real past questions test, added to the notes' sections.
{part: {section heading: markdown}}; a heading the part doesn't have becomes a
new section (see compose.add_facts)."""

MORE = {}

MORE['Elementary modern physics'] = {
    'Models of the atom': r"""- **Discoverers:** electron — **J. J. Thomson** (cathode rays are **streams of electrons**); nucleus — **Rutherford**; neutron — **James Chadwick**; radioactivity — **Henri Becquerel**.
- **Rutherford's α-scattering:** most α particles passed straight through (atom mostly **empty space**), a few were deflected strongly (a tiny, dense, **positively charged nucleus**). Its weakness: it couldn't explain **why electrons don't spiral into the nucleus** or line spectra — **Bohr's model** fixed this with stable orbits (energy levels). (Rutherford's model is not limited to particular atoms.)
- **A neutral atom has equal numbers of protons and electrons.** Nucleons are held by the **nuclear (strong) force**. **Isotopes** have the same proton number, different neutron numbers and the same chemical properties. **Neutral particles:** neutrons (and γ photons); **protons and α particles are positive**, β particles negative.""",

    'Energy levels, excitation and spectra': r"""- **An excited atom** has electrons **moved to a higher energy level**; it emits a photon (hf = E₂ − E₁) when an electron falls back. **Every element emits and absorbs its own characteristic spectrum**, so **spectral analysis identifies elements**. Light passed through a cool gas has **certain wavelengths absorbed** (dark-line absorption spectrum).
- **Wave–particle duality:** **de Broglie** proposed that **moving particles have wave properties** (\(\lambda = h/mv\)); **electrons are diffracted by crystals** because they **behave as waves**.
- **Heisenberg's uncertainty principle:** **position and momentum** (complementary variables) cannot both be measured exactly at the same time: Δx·Δp ≥ h/4π.""",

    'The photoelectric effect': r"""- **Photoelectric emission:** electrons leave a metal when light of frequency **above the threshold frequency** (energy **greater than the work function**) falls on it. The **threshold frequency** is the **minimum frequency** needed, and it **depends on the metal (photocathode material)**.
- **Einstein's equation:** hf = W + ½mv²max (or hf − W = K.E.max). **The maximum K.E. of photoelectrons depends on the frequency** of the light (not its intensity); the **number emitted per second depends on the intensity**. So even a **faint green light** (above threshold) gives photoelectrons with the same max K.E. as bright green light.
- **Uses:** photocells (emission of electrons by incident radiation: burglar alarms, automatic doors, sound tracks of films), **solar (photovoltaic) cells using semiconductors**, TV cameras, light meters. **A periscope uses reflection, not the photoelectric effect.** **Condensation is not a surface-emission phenomenon** (photoelectric, thermionic emission, evaporation are surface effects).""",

    'Thermionic emission and X-rays': r"""- **Thermionic emission:** **electrons leave a hot metal (filament) surface**.
- **X-ray tube energy chain:** electrical energy → heat (filament) → kinetic energy of electrons → X-rays (+ much heat) when the **electrons strike (are stopped by) a metal target**.
- **X-rays vs γ-rays:** both are electromagnetic waves of very short wavelength and high frequency; they differ in their **mode of production** — **X-rays arise from energy changes of electrons (electron shells/stopping fast electrons)**; **γ-rays come from energy changes within the nucleus**. Neither is produced by thermionic emission alone.
- **Uses of X-rays:** medical **diagnosis** (e.g. finding a **swallowed pin**, broken bones), radiotherapy, crystal structure, detecting flaws in metals.""",

    'Radioactivity': r"""- **Natural radioactivity:** spontaneous emission of **α particles, β particles and γ rays** from unstable nuclei. An atom emitting an α particle **becomes a different element** (Z falls by 2). **Gamma radiation is present naturally** in our surroundings (background radiation).
- **Detectors:** Geiger–Müller tube, cloud chamber, spark counter, photographic film, scintillation counter — **an electrophorus is not** (it produces charges).""",

    'Alpha, beta and gamma radiations': r"""- **Ionising power: α high, β medium, γ low** (increasing ionisation: **γ < β < α**). Penetration is the reverse: **paper stops α but lets β and γ through**; aluminium stops β; thick lead reduces γ.
- **γ-rays** are not deflected by fields; their intensity falls as an **inverse square** (not inverse cube) of distance.""",

    'Uses and dangers of radioactivity': r"""- **Radioisotope uses:** medicine (cancer therapy, tracers, sterilising instruments), industry (thickness gauges, leak detection), agriculture (tracers, pest control, food preservation), **carbon dating** — **not weather forecasting**, and broken bones are located with **X-rays**, not radioisotopes.""",

    'Nuclear reactions: fission and fusion': r"""- **Fission:** a **heavy nucleus splits** into two lighter nuclei; **more neutrons are released than caused it** (chain reaction), with a **loss of mass** converted to energy (E = mc²). "Two light nuclei combine" describes **fusion**, not fission.
- **Fusion:** light nuclei join — the **energy source of the Sun and stars**. Its advantage over fission: **no (little) radioactive waste** and plentiful fuel. Fission is still used for power because **fusion needs extremely high temperatures** to start and control.""",
}

MORE['Electrostatics'] = {
    'Charges in matter': r"""- **Charging is explained by a deficiency or surplus of electrons**: a negative body has **excess electrons**, a positive body a **deficit** (so "negative charge means deficit of electrons" is wrong). An atom that gains or loses electrons becomes an **ion**; a neutral atom's **total electron charge equals its total proton charge**. **Any charge is a whole-number multiple of the electronic charge** (e = 1.6 × 10⁻¹⁹ C).""",

    'Charging by friction, contact and induction': r"""- **Induction:** a **negatively charged rod near an insulated metal sphere** repels electrons to the far side, leaving the **near side positive**; earthing (touching) the sphere then removing the earth and the rod leaves it **with excess positive charge**. With **two touching spheres M and N**, a negative rod near M drives electrons to **N, which becomes negative** when they are separated.
- **A biro rubbed on silk** attracts paper bits because **the pen is charged and induces opposite charges** on the paper. A person holding a negatively charged metal rod while standing barefoot on the ground discharges it — **negative charges flow to the earth** through the body.
- **The electrophorus** produces a **large number of similar charges by induction**. **Petrol tankers trail a chain** to **conduct charges (from friction) to the earth**, avoiding sparks.""",

    'The gold-leaf electroscope': r"""- **Uses:** detecting charge, finding its sign, comparing potentials, testing insulators and conductors — **not producing charge**. **Aluminium (or gold) leaf** is used because it can be made into **very thin, light sheets**.
- **Charging by induction:** bring the charged rod near the cap → earth the cap (touch) → remove the earth → remove the rod.
- **Testing:** a **like charge** brought near makes the leaf **diverge more** (e.g. a + rod near a + electroscope: divergence **steadily increases**); an **unlike charge** makes it **collapse (close up)**, e.g. a + rod near a negatively charged electroscope.""",

    'Distribution of charges and the action of points': r"""- **Charge concentrates where the surface is sharply curved (points)**; on a hollow conductor it is all on the outside.""",

    "Coulomb's inverse square law": r"""- **F = kq₁q₂/r²** (\(k = 1/4\pi \varepsilon_{0}\)): **doubling the distance makes the force a quarter**; **decreasing the distance increases** the force. The ratio of electric to gravitational force between two protons is **e²/(4πε₀Gm²)** (about 10³⁶).""",

    'Electric field and field intensity': r"""- **Field lines** go from + to −, show the direction of force on a **positive test charge**, and **never cross** (a charge at a crossing would have two directions of force). The force between a + and a − charge is **attraction along the line joining them**.
- **α particles** (positive) are deflected **towards the negative plate**. In a **cathode-ray tube, the X-plates deflect the beam horizontally** (Y-plates vertically).""",

    'Electric potential and potential difference': r"""- A **charge moving in the direction of the electric force loses potential energy** (gaining K.E.). **Bringing two like charges together increases the P.E.** because **work is done against repulsion**.""",
}

MORE['Change of state'] = {
    'Latent heat': r"""- **Specific latent heat of fusion** (e.g. of lead) is the heat to **change unit mass of the solid to liquid at constant temperature**; of vaporisation, liquid to vapour. During melting or boiling **all the heat goes into changing the state** (breaking bonds), **not into raising the temperature**: ice heated at 0 °C until half melts **stays at 0 °C**; pure ice changing to water at 0 °C **absorbs latent heat**. **Latent heat of vaporisation is always greater than latent heat of fusion** (molecules must separate completely); it adds to the internal (potential) energy of the vapour.
- **Steam burns are worse than boiling-water burns** because **steam carries much more heat per unit mass** (it gives out its latent heat on condensing on the skin, then cools).
- In measuring latent heat of vaporisation, a **steam trap ensures only dry steam (no condensed water) enters** the calorimeter.""",

    'Heating curve and calculations': r"""- On a heating curve, the **flat parts are changes of state** (the first flat part, e.g. QR, is the **melting region**; the second, boiling).""",

    'Melting, evaporation and boiling': r"""- **Evaporation vs boiling:** evaporation happens **at all temperatures, from the surface only, quietly, and causes cooling**; boiling happens **at one temperature (b.p.), throughout the liquid, with bubbles**. **Both involve a change of state.**
- **Rate of evaporation increases** with higher temperature, larger exposed surface area, wind (draught) and lower humidity; it **decreases with higher pressure over the liquid** and **higher humidity**; it does **not depend on the volume** of liquid. **Cooling by evaporation:** the **more energetic molecules escape**, so the **average K.E. (temperature) of the rest falls**. **Petrol cools a finger more than water** because it **evaporates faster, taking its latent heat from the finger**.
- **Sublimation:** a solid turning **directly into a gas** (iodine, camphor, naphthalene).
- **Water expands on freezing**, so **a full bottle of water cracks in the freezer** (the volume increases).""",

    'Effects of pressure and impurities on melting and boiling points': r"""- **A liquid boils when its saturated vapour pressure equals the external pressure.** **Raising the pressure raises the boiling point** (pressure cooker; or to make water boil at 100 °C when the atmospheric pressure is low, **increase the pressure**); **at a mountain top the pressure is lower, so water boils below 100 °C**. **Dissolved impurities (salt) raise the boiling point** and **lower the freezing (melting) point**. The **volume of the liquid does not affect the boiling point**.
- **Pressure cooker** works by **increasing the pressure** above the water, which **raises its boiling point** (food cooks faster).""",
}

MORE['Magnets and magnetic fields'] = {
    'Natural and artificial magnets': r"""- **Breaking a bar magnet gives two new, complete magnets** (each with N and S poles): poles **cannot be isolated** (magnetic dipole property). **Magnetism is strongest at the poles** (iron filings cling mainly to the **ends**). **Ferrites** are magnetic ceramics of metal oxides with very high resistivity.
- **The only conclusive test for magnetism is repulsion** (a suspended magnet always settles N–S; attraction alone could be a magnetic material).""",

    'Magnetic properties of soft iron and steel': r"""- **Soft iron** is **easily magnetised and loses its magnetism readily** (temporary magnets: **electromagnets, armatures of electric bells, relays, transformer cores**); **steel** is harder to magnetise but **keeps its magnetism** (permanent magnets).""",

    'Methods of making magnets': r"""- **Making magnets:** stroking (single or double touch), **electrical method (a solenoid with d.c.)**, induction, hammering in the earth's field. **Heating cannot produce a magnet.** A **steel (not brass) rod** in a d.c. solenoid becomes magnetised. **An electromagnet is strengthened by more turns, a larger current and a soft-iron core.**
- **Identical magnets in a line** (N to S) give the **largest** combined strength.""",

    'Methods of demagnetising': r"""- **Demagnetising:** **heat it red hot and let it cool in an East–West direction**, hammer it in an E–W position, or pull it out of a solenoid carrying **a.c.** A freshly demagnetised bar is laid **East–West** so the **molecular magnets stay randomly arranged** (no realignment by the earth's field).
- **Keepers** (soft iron) are used when storing magnets to **reduce self-demagnetisation**.""",

    'Magnetic fields': r"""- **Lines of force:** from N to S outside the magnet; they **never intersect**; they are closed loops; crowded where the field is strong. **Two S poles (or two N poles)** facing each other give a **neutral point** between them. **A magnetic field is a vector quantity.** A magnetic field exists where a **force acts on a moving charge** (or a magnet pole/current).""",

    'Magnetic field of currents (electromagnetism)': r"""- **Fleming's left-hand rule** relates the directions of **field, current and force (motion)** for a current-carrying wire in a field (motor rule).""",

    "The earth's magnetic field": r"""- **The earth's field differs in both magnitude and direction from place to place.** A freely suspended magnet rests **North–South** (along the **magnetic meridian**). The **angle of declination (variation)** is the angle between the **magnetic and geographic meridians**; the **angle of dip (inclination)** is the angle the earth's field makes with the **horizontal** (an inclination of 7° at Ibadan means the field there makes 7° with the horizontal). The earth's field is **horizontal only at the magnetic equator**.""",
}

MORE['Molecular nature of matter'] = {
    'The molecular theory of matter': r"""- **The differences between solids, liquids and gases come from the spacing of the molecules and the forces between them.** **Liquid molecules are not stationary** (they move randomly). The total internal energy of a liquid depends on its mass, temperature and nature. **Crystalline solids** have a **regular, repeating arrangement of particles** (sharp melting points); amorphous solids (glass) do not.
- **Evidence for particles:** Brownian motion, diffusion, evaporation, crystal shapes — **not diffraction** (a wave property), and **radiation cannot be explained** by molecular theory. **Diffusion rate depends on mass, density, temperature and the nature of the substance.**""",

    'Cohesion and adhesion': r"""- **Adhesion** is attraction between **molecules of different substances** (liquid and solid); **cohesion** between like molecules. **Water wets clean glass and forms a concave meniscus** because **adhesion (water–glass) is stronger than cohesion**; **mercury forms balls on glass and a convex meniscus** because its **cohesion is stronger than adhesion**. Water spreads on freshly cut wood (adhesion). The **angle of contact** is the angle between the solid wall and the **tangent to the liquid surface** at the point of contact.""",

    'Surface tension': r"""- **Surface tension decreases as temperature rises** (and when soap or detergent is added); so **hot soapy water cleans better** — **soap and heat both lower surface tension**. **Cold (pure) water has a higher surface tension** than hot or soapy water; **dissolved salt slightly increases it**.
- **Effects:** a **dry needle (or razor blade) floats**, insects walk on water, drops are spherical, a soap film contracts. Water flowing out of a narrow tube "more easily" is **not** a surface-tension effect. Surface tension is applied in detergents, waterproofing and insecticides — **not in producing palm oil**.""",

    'Capillarity': r"""- **Applications of capillarity:** **lamp wicks**, blotting paper, rise of water in soil and plants, towels — **regelation of ice is not** capillarity (it is melting under pressure and refreezing).""",
}

MORE['Propagation of sound waves'] = {
    'Speed of sound in solids, liquids and gases': r"""- Sound travels through **solids, liquids and gases** (fastest in solids such as **iron/steel and brass**, then liquids, slowest in gases); **metal telephone cables** carry sound well because its **speed in them is high**. A **string telephone** carries sound **better than air**.
- **The main factor is the properties of the medium.** In a gas, **v ∝ √T (absolute temperature)**: **v doubles when T is quadrupled**; **pressure changes alone do not affect it** (at constant temperature). **Wind blowing the same way as the sound increases its speed**; humidity increases it slightly.
- **From cold to hot air**, sound speeds up and its **wavelength increases** (frequency stays the same). **From air into water, speed and wavelength increase but frequency is unchanged.**""",

    'Reverberation': r"""- **Echo vs reverberation:** differ in the **time interval between the original and reflected sound** — an echo is heard separately (gap > 0.1 s), reverberation merges with the original and prolongs it (e.g. **thunder rolling on**). **Concert halls and auditoria** line walls and ceilings with **perforated, soft absorbent materials to reduce reverberation**.""",
}

MORE['Current electricity'] = {
    'Current, e.m.f. and potential difference': r"""- **The e.m.f. of a primary cell depends on the materials of the electrodes and electrolyte**, **not on the size** of the cell (size affects capacity and internal resistance).""",

    "Ohm's law": r"""- **Ohm's law (V/I constant)** holds for **metallic conductors such as silver, copper and nichrome** at constant temperature; not for diodes, filament lamps (as they heat), or electrolytes in general.""",

    'Resistivity and conductivity': r"""- **The resistance of a wire depends on its length, cross-sectional area, material (resistivity) and temperature — not its mass.** A **light-dependent resistor (LDR)** symbol is a resistor with arrows pointing in; its resistance falls in light.""",

    'Resistors in series and parallel': r"""- **Adding a resistor in parallel lowers the total resistance and increases the main current**; adding in series increases resistance and lowers the current. In a series circuit **every ammeter reads the same**. **Home appliances are in parallel** so that each gets the **full mains voltage** and can be **switched independently** (a fault in one doesn't cut the others).""",

    'The potentiometer': r"""- **A potentiometer is preferred to a voltmeter** because at balance it **draws no (negligible) current** from the circuit being measured, so it measures the true e.m.f.""",
}

MORE['Force on a current-carrying conductor'] = {
    'The force on a conductor in a magnetic field (the motor effect)': r"""- **Devices using the force on a current in a magnetic field (motor effect):** electric motors, **moving-coil meters**, loudspeakers. **Devices using the magnetic effect of current:** electric bells, relays, telephones, **dynamos/generators** (by induction), electromagnets — **not the lead–acid accumulator** (chemical effect).
- **Direction:** use **Fleming's left-hand rule** (first finger Field, second finger Current, thumb Motion). A wire carrying current across a field from N to S moves **into or out of the page** as the rule gives.""",

    'Force between two parallel current-carrying conductors': r"""- **Parallel currents in the same direction attract; in opposite directions they repel (push away from each other).**""",

    'Force on a charge moving in a magnetic field': r"""- **Charged particle in a magnetic field:** F = Bqv, moving in a circle of radius **r = mv/(Bq)**, so its **speed v = qBr/m** (mass spectrometer). Particles deflected in opposite directions carry **opposite charges**.""",

    'The d.c. motor': r"""- **A d.c. motor has a coil, magnets, brushes and a split-ring commutator** — **no slip rings or transformer**. The **split rings reverse the current in the coil every half turn** (so the current in the coil itself is alternating) to keep it turning one way. An **a.c. generator becomes a d.c. motor** by **replacing the slip rings with a split ring** and supplying d.c.""",

    'Electromagnets, relays, bells and the carbon microphone': r"""- **A magnetic relay** lets **one circuit (small current) switch another circuit carrying a larger current**. In a **telephone, the receiver (earpiece) has an electromagnet and a diaphragm (iron)**; the mouthpiece is a **carbon microphone**. In a **loudspeaker**, the force on the speech coil varies with the current (it isn't uniform).""",

    'Moving-coil and moving-iron instruments': r"""- **Moving-coil meters** work by the **force on a current in a magnetic field** with a **hair spring for control**; the force depends on the **current, number of turns, area and field strength**. They read **d.c. only**. **For a.c., use moving-iron or hot-wire meters** (or a moving-coil meter with a rectifier).""",

    'Conversion of a galvanometer: shunts and multipliers': r"""- **Galvanometer → ammeter:** connect a **low resistance (shunt) in parallel**. **Galvanometer → voltmeter:** connect a **high resistance (multiplier) in series**.""",
}

MORE['Electrical energy and power'] = {
    'Heating effect of an electric current': r"""- **Joule's law:** the heat produced is **directly proportional to the square of the current** (H = I²Rt), to the resistance and to the time. A **heating appliance (electric iron) draws the most current**. The **flex of an iron** is made thick (**greater diameter**) so it does not overheat.""",

    'Electric power transmission': r"""- **Power is transmitted at high voltage and low current** to **minimise heat (I²R) losses in the cables**; transmitting at **relatively low voltage (high current) leads to large losses**. **Alternating current** is the most economical over long distances because its **voltage can be stepped up and down by transformers**.""",

    'Electrical wiring of houses': r"""- **Appliances and lamps are in parallel** across the mains so each gets the **same (full) voltage**. **Earthing** makes sure a **person touching a faulty appliance is safe from electric shock** (the fault current goes to earth and blows the fuse).""",

    'Use of fuses': r"""- **A fuse breaks the circuit when the current exceeds a certain value**; it is always connected in the **live wire**. Houses have a **fuse box** so that **the total current drawn does not exceed a safe value** (each circuit protected).""",
}

MORE['Capacitors'] = {
    'What a capacitor is': r"""- **A capacitor blocks d.c.** because the **dielectric between the plates is an insulator** (current flows only while charging). **Charge stored is measured in coulombs** (capacitance in farads). The **dielectric increases the capacitance**; a **mica capacitor has a mica dielectric**. Solid dielectrics also keep the plates apart and allow a higher working voltage.
- **Uses:** radio tuning, smoothing in rectifiers, flash guns, timing circuits, reducing sparking at switches — **not electric irons**.""",

    'Parallel-plate capacitor: factors affecting capacitance': r"""- **\(C = \varepsilon A/d\):** capacitance **increases** with **larger plate area (overlap)**, **smaller separation** (C varies **inversely as the distance**) and a **dielectric of higher permittivity** (inserting glass, mica or paper **increases C**). It does **not** depend on the **nature (material) of the plates** or the charge.
- **Isolated charged capacitor (battery removed):** moving the plates **closer increases C**, so **V = Q/C decreases**; separating them **decreases C** and **increases V**.""",

    'Capacitors in series and in parallel': r"""- **Series connection reduces the total capacitance** (1/C = 1/C₁ + 1/C₂ …): capacitors in series share the p.d.; parallel connection adds the capacitances.""",
}

MORE['Kinetic theory'] = {
    'Assumptions of the kinetic theory of gases': r"""- **Assumptions:** gas molecules are **identical**, in **constant random motion**, **very far apart** (they fill the whole container), with **negligible volume** and **no attractive forces** except during collisions, which are **perfectly elastic**; the **average distance between collisions is the mean free path**. **Temperature is proportional to the average kinetic energy** of the molecules. Molecules of **solids, liquids and gases are always in motion** (solid particles are **close together and vibrate** about fixed positions; in liquids, molecules collide with each other). Heating a body makes its molecules **move faster** (not slower or bigger).""",

    'Explaining gas pressure': r"""- **Pressure** = the **rate of change of momentum** of molecules hitting unit area of the walls per second. Compressing a gas (pump inflating a ball) or heating it in a syringe increases the **frequency of collisions** with the walls, so the pressure rises.""",
}

MORE['Heat transfer'] = {
    'Conduction': r"""- **Conduction is like wave motion: energy passes without any transfer of material.** Conduction happens mainly in solids (no bulk movement); convection only in fluids. **Order of conductivity:** **copper > aluminium > iron (steel) > glass > wood**.
- **Metals feel colder than wood or a mat at the same (or even higher) temperature** because they are **better conductors and carry heat away from the hand quickly**: iron at 30 °C feels colder than wood at 28 °C; a **hoe blade feels colder than its wooden handle**; a **concrete floor feels colder than a mat** to bare feet.""",

    'Convection': r"""- **Convection** in fluids is caused by **changes in density**: warm fluid expands, becomes **less dense and rises**. **Kettle elements are near the bottom** so that **convection currents** heat all the water.""",

    'Radiation': r"""- **Hot bodies radiate heat as infra-red rays**; **a perfect emitter and absorber is a black body**. **The ground cools at night because the earth radiates its heat to the atmosphere** (clear skies). **Infra-red thermometers** detect the **radiation from a body and convert it to a temperature reading**.""",

    'Effect of the nature of the surface on radiation': r"""- **Dull black surfaces are the best emitters and absorbers; shiny/white surfaces are the worst** (good reflectors). Of two kettles of boiling water, the **dull black one cools faster**. **Houses with white or shiny roofs stay cool** by **reflecting** radiant heat.""",

    'The vacuum (Thermos) flask': r"""- **The vacuum flask prevents heat loss or gain by conduction, convection and radiation:** the **vacuum stops conduction and convection**; the **silvered walls reduce radiation** (reflect it back); the **cork/stopper** (insulator) reduces conduction and convection; the felt/cork supports reduce conduction. (There is no "lens surface".)""",
}

MORE['Electromagnetic induction'] = {
    'Electromagnetic induction': r"""- The voltage generated by a changing magnetic flux is the **induced e.m.f.**. **An e.m.f. is induced only when there is relative motion (change of flux)** between a magnet and a coil: if **both move together at the same speed**, or the magnet is still in the coil, **no current flows**.""",

    "Faraday's laws and Lenz's law": r"""- **Lenz's law:** the **induced current flows in such a direction as to oppose the change (motion) producing it**. E.g. moving coil X **away** from end Y of a bar makes a current whose pole attracts Y — so the direction tells you Y's polarity (a **south pole** in the exam example).""",

    'Factors affecting the induced e.m.f.': r"""- **The induced e.m.f. increases with** a stronger magnet, more turns, faster motion (rate of change of flux), a soft-iron core — **not** with a wider **gap** between the magnet and the coil (a larger gap reduces it).""",

    'The d.c. generator': r"""- **Converting an a.c. dynamo to d.c.: replace the slip rings with a split-ring commutator.** (So a factory that made an a.c. generator by mistake used slip rings instead of a commutator.)""",

    'Transformers': r"""- **Efficiency = (power output in the secondary ÷ power supplied to the primary) × 100%.** **A step-up transformer (more secondary turns) has a smaller secondary current** than primary current.
- **Reducing losses:** a **laminated soft-iron core** (insulated sheets cut **eddy currents**; soft iron reduces **hysteresis loss**), **thick low-resistance copper windings** (less I²R heat), and **close winding of coils** (reduces flux leakage).""",

    'The induction coil': r"""- **Induction coil:** a **soft-iron core** (bundle of wires: easily magnetised and demagnetised, low eddy currents); the **capacitor across the make-and-break prevents sparking** at the contacts (and speeds up the collapse of flux).""",
}

MORE['Temperature and its measurement'] = {
    'Temperature and heat': r"""- **Temperature measures the average (mean) kinetic energy of the molecules** of a body. **Thermal equilibrium**: two objects are at the **same temperature** (no net heat flow).""",

    'Thermometric properties': r"""- **Thermocouple:** its thermometric property is the **change in e.m.f.** (thermoelectric effect) — wide range, quick response, small; but it isn't direct-reading and is fairly costly (needs a meter). A **thermistor** is a **semiconductor heat-sensitive resistor**. **Thermostats** control temperature in irons, fridges, ovens and incubators — **not pressure cookers** (those use a valve).
- **Sensitivity** of a thermometer is the **smallest temperature change it can detect** (narrow bore, large bulb). **Quick response:** a **thin-walled bulb** and a liquid of **high conductivity**.""",

    'Types of thermometers': r"""- **Water is a poor thermometric liquid** because it **expands unevenly (anomalously) between 0 °C and 4 °C**, wets glass, is colourless and has a small range. **Mercury** is chosen because it is opaque, does not wet glass, expands uniformly, conducts heat well, has a **low specific heat capacity** and a wide range (−39 to 357 °C) — its **density is not a reason**. A good thermometric liquid has **low** heat capacity, high sensitivity, easy readability and accuracy over a wide range.
- **Clinical thermometers are mercury-in-glass** (constriction keeps the reading; 35–43 °C). Alcohol thermometers measure very low temperatures (to −115 °C); **for very high temperatures use a thermocouple or a platinum resistance thermometer or pyrometer**.""",
}

MORE['Simple harmonic motion (S.H.M)'] = {
    'What S.H.M. is': r"""- **Examples of S.H.M.:** a simple pendulum, a **loaded test tube bobbing in water**, a mass on a spring, a vibrating tuning fork, a plucked string — **not the rotation of a car tyre** (circular motion) or a ball passed between players (to and fro but not S.H.M.).
- **Acceleration varies linearly with displacement and is directed towards the centre** (\(a = -\omega^{2}x\)); the **restoring force on a loaded spring is the elastic (tension) force**. **Force and acceleration are in phase** (both towards the centre).
- **Units:** frequency — **hertz**, period — **second**, amplitude — **metre**.""",

    'Period of a simple pendulum and of a spring': r"""- **\(T = 2\pi \sqrt{l/g}\):** the period depends on the **length and g**, **not on the mass of the bob or the amplitude** (small swings); assumed: an **inextensible, light string** and small amplitude. A pendulum **moves fastest at the lowest point (centre)** and stops momentarily at the ends.""",

    'Energy in S.H.M.': r"""- **Total mechanical energy is constant** (K.E. + P.E.), converted between K.E. (max at the centre) and P.E. (max at the ends). On a loaded spring the **elastic P.E. is greatest at the lowest point**. **Damping:** the amplitude **decreases with time because of friction (air resistance)**.""",

    'Forced vibration and resonance': r"""- **Resonance:** a body is **forced to vibrate at its own natural frequency** by another body, giving a large amplitude. **Soldiers break step on a bridge to avoid resonance.** A tuning fork pressed on a table sounds **louder** because the **large area of the table is set into forced vibration**.""",
}

MORE['Friction'] = {
    'What friction is': r"""- **Friction is the tangential force that opposes sliding (relative motion)** between surfaces; **solid friction, like viscosity, always opposes motion**. Increase it by **roughening** surfaces (treaded tyres, rough conveyor belts that **stop loads slipping**).""",

    'Advantages and disadvantages of friction': r"""- **Useful friction:** walking, **brakes** (an advantage — it stops the car), tyre grip, belts, matches, writing. **Not useful:** a **piston moving in its cylinder (sleeve)**, wheels on axles, machine parts (wear and heat). Friction is **not always a disadvantage**. On an incline, the normal reaction is **mg cos θ** (friction = μmg cos θ).""",

    'Reducing friction': r"""- **Reduce friction** with lubricants, ball bearings, rollers, polishing, **streamlining** (for air/water resistance). A fluid's suitability as a lubricant depends on its **viscosity**.""",

    'Viscosity and terminal velocity': r"""- **Viscosity** is fluid friction; **palm oil (or glycerine) is more viscous** than water or kerosene at room temperature; viscosity falls as temperature rises.
- **Terminal velocity:** a ball falling through a viscous fluid **accelerates at first**, then the **viscous drag + upthrust equal its weight**, so the **net force and acceleration become zero** and the **velocity is constant**. A parachutist reaches terminal velocity when **air resistance (and upthrust) completely balance the weight**.""",
}

MORE['Work, energy and power'] = {
    'Work': r"""- **Work is done only when a force moves its point of application in the direction of the force** (W = F × distance moved in the direction of the force, i.e. **product of the force and the distance in its direction**): **a boy climbing onto a table does work**; holding a load still, or pushing a wall that doesn't move, does no work.""",

    'Energy and its forms': r"""- **\(\text{K.E.} = \tfrac{1}{2}mv^{2}\)**: **halving the speed quarters the K.E.**; doubling it quadruples it. A pendulum bob of mass m rising through height R gains **\(\text{P.E.} = mgR\)**.""",

    'Conservation of energy': r"""- **A freely falling body:** its **total mechanical energy stays constant** — P.E. changes to K.E.; **halfway down, P.E. = K.E.** (each half the total). A ball rebounding upwards changes **K.E. to P.E.**
- **In collisions, momentum is always conserved, but K.E. is conserved only if the collision is elastic.**""",

    'Energy transformations': r"""- **Steam engine:** **heat (chemical energy of fuel) → kinetic (mechanical) energy**. **Chemical and sound energy can be converted directly to electricity** (cells; microphones), as can light (solar cells) and mechanical (generators).""",

    'Power': r"""- **\(P = Fv\)**: if **force and velocity are both halved, the power falls to a quarter**.""",
}

MORE['Optical instruments'] = {
    'The human eye': r"""- **The sclerotic** is the **tough white outer coat** of the eyeball (the cornea is its transparent front). **Accommodation** is the eye's ability to **focus objects at different distances on the retina** (ciliary muscles change the lens's thickness).""",

    'The eye compared with the camera': r"""- **Eye vs camera:** both form a **real, inverted image**; **the inside of both is black** (to stop reflections); **iris ↔ diaphragm (stop)**, pupil ↔ aperture, retina ↔ film/sensor, eyelid ↔ shutter. The eye focuses by changing the lens's **focal length**; the camera by moving the lens.""",

    'Sight defects and their corrections': r"""- **Long sight (hypermetropia):** sees far objects clearly; **near objects' images fall behind the retina** (parallel rays focus behind it); corrected with a **converging (convex) lens**. **Short sight (myopia):** images fall **in front of the retina**; corrected with a **diverging (concave) lens**. ("Long-sighted people need diverging lenses" is wrong.)""",

    'The compound microscope': r"""- **In a compound microscope, the objective has a shorter focal length than the eyepiece**; in an **astronomical telescope** the objective has the **longer** focal length.""",

    'Telescopes': r"""- **Normal adjustment:** the **focal point of the objective coincides with that of the eyepiece**, so the final image is at infinity. The **terrestrial telescope** has an **extra (erecting) lens** to give an upright image. **To view the Sun, use a helioscope** (never look directly).
- **The periscope uses two plane mirrors or two right-angled (totally reflecting) prisms — no lenses.**""",
}

MORE['Vapours'] = {
    'Saturated and unsaturated vapours': r"""- **A vapour is saturated** when there is **dynamic equilibrium**: the **rate of evaporation equals the rate of condensation** above the liquid in a closed space. **Petrol (ether) is the most volatile** common liquid at room temperature.""",

    'Properties of saturated vapour pressure': r"""- **S.V.P. increases non-linearly (more and more steeply) with temperature**; it doesn't depend on the volume. **Blowing air over a liquid removes vapour, lowering the vapour pressure above it**, so evaporation speeds up. On a day of **very low humidity** a pool of water **evaporates rapidly**; **higher relative humidity slows evaporation of sweat** (so we feel hot and sticky).""",

    'Humidity and relative humidity': r"""- **Humidity** is the amount of **water vapour in the atmosphere**. The **dew point** depends on how much vapour the air holds — **wind doesn't change it**. A **hydrometer measures relative density of a liquid**; a **hygrometer** (wet-and-dry bulb, hair, or dew-point hygrometer) measures **relative humidity**; the **bigger the difference between dry- and wet-bulb readings, the lower the relative humidity** (drier air).""",
}

MORE['Simple machines'] = {
    'What a machine is': r"""- **A simple machine is a device by which work can be done more conveniently** — a small effort applied at one point overcomes a large load at another. **The work output is always less than the work input** (useful work out < work put in) because of friction and moving parts; machines are not all made of metal.""",

    'Mechanical advantage, velocity ratio and efficiency': r"""- **Efficiency = useful work output ÷ work input × 100% = (M.A./V.R.) × 100%**; always **< 100% because of friction (and the weight of moving parts)**, so **M.A. is always less than V.R.** **Improve a pulley's efficiency by reducing the mass of the movable pulleys and friction (lubricating)**. In a pulley system, **efficiency increases with the load** (the wasted part becomes relatively smaller).""",

    'The machines and their velocity ratios': r"""- **Levers:** **first class — fulcrum between load and effort** (crowbar, scissors, see-saw, pliers); **second class — load between fulcrum and effort** (**wheelbarrow**, nutcracker, bottle opener); **third class — effort between load and fulcrum** (**sugar tongs**, forceps, the human forearm, fishing rod).
- **Inclined plane:** \(\text{V.R.} = 1/\sin \theta\) — it **increases as the angle of inclination decreases**. A block at rest on an incline: friction = mg sin θ, which **decreases** as θ is reduced.""",
}

MORE['Linear motion'] = {
    'Speed, velocity and acceleration': r"""- **Uniform acceleration:** **equal increases in velocity in equal time intervals**, along a straight line (rectilinear acceleration = rate of increase of velocity along a straight-line path). A body moving with uniform velocity in a straight line has **zero acceleration** (no resultant force).""",

    'Motion under gravity': r"""- **Ignoring air resistance, light and heavy objects dropped together hit the ground at the same time** (same acceleration g), e.g. a steel and a wooden block of the same size. **A person in a freely descending lift (acceleration = g) feels weightless.**""",

    'Motion graphs': r"""- **Distance–time graph:** gradient = **speed**. **Velocity–time graph:** gradient (slope) = **acceleration**; **area under it = distance (displacement) covered**.""",
}

MORE['Introductory electronics'] = {
    'Conductors, insulators and semiconductors': r"""- **Conductors:** metals (sodium, copper, silver), graphite, salt solutions; **dry wood is an insulator**. **Semiconductors have a negative temperature coefficient: their resistance decreases as temperature rises**, whereas **metals' resistance increases** — the major difference between them.""",

    'Intrinsic and extrinsic semiconductors': r"""- **Doping** is adding impurities to change a semiconductor's conductivity drastically. **p-type: add a trivalent acceptor** (boron, **aluminium**, gallium, indium) — holes are the majority carriers; **n-type: add a pentavalent donor** (phosphorus, **arsenic**, antimony) — electrons are the majority carriers. So **silicon + aluminium → p-type; germanium + arsenic → n-type**.""",

    'The p–n junction diode': r"""- **Forward bias** (p to +, n to −) lets **current flow** (large current); reverse bias gives almost none. A **diode rectifies a.c.** because it **allows current in one direction only**. A **Zener diode is used for voltage regulation (stabilisation)**.""",

    'Rectification': r"""- **Ripple** in a power supply comes from the **a.c. source** (the rectified output still varies); a smoothing capacitor reduces it.""",

    'The transistor': r"""- **Transistors are used for amplification of signals** (current, voltage and power amplification) and as **switches**. **With zero base current, a common-emitter transistor is in the cut-off region** (off: no collector current).""",
}

MORE['Gravitational field'] = {
    "Variation of g on the earth's surface": r"""- **g is not constant on the earth's surface** because the earth is **not a perfect sphere (it is flattened/elliptical)** and it **rotates**; g varies with **latitude** (largest at the **poles**, smallest at the equator) and with **altitude/depth**. So a sensitive spring balance shows an object **weighs more at the North Pole than at the equator**.""",

    'Mass and weight': r"""- **Mass stays constant everywhere** (earth, moon, space); **weight changes with g** (a brick on the moon has the same mass but about one-sixth of its weight). **g can be defined as the force with which the earth attracts a 1 kg mass** (N/kg). An iron rod taken to the moon keeps its **mass, density and length**; only its weight changes.""",

    "Newton's law of universal gravitation": r"""- **Any two bodies attract each other** with a force **∝ product of their masses** and **∝ 1/(distance)²**. A rocket moving away from the earth feels a **decreasing** pull from the earth and an **increasing** pull from the planet it approaches. The force on an object in the field does not depend on the object's speed or colour, only on masses and distance.""",

    'Satellites, orbits and weightlessness': r"""- **A satellite in a parking (geostationary) orbit** stays above one point, period 24 h; satellites move at **speeds below the escape velocity** and have **both K.E. and P.E.** For a circular orbit, its speed must be **just enough that gravity provides the centripetal force** (\(v = \sqrt{GM/r}\)).""",
}

MORE['Characteristics of sound waves'] = {
    'Characteristics of sound: pitch, loudness and quality': r"""- **Pitch depends on frequency** (raise the frequency to raise the pitch); **loudness on amplitude** (and intensity) — **not on frequency**; **quality (timbre) on the overtones present**. The characteristics of a sound are **pitch, loudness and quality** (noise is not a characteristic). **A tuning fork gives a pure note** (no overtones). A tuning fork pressed on a table sounds **louder** because the **large table surface vibrates (forced vibration)**.""",

    'Vibrating strings: harmonics and overtones': r"""- **\(f = (1/2l)\sqrt{T/m}\):** frequency **rises** with **greater tension**, **shorter length** and **lighter (thinner) wire**; **increasing the length or the mass per unit length lowers it**. To tune a string to an octave higher, **double the frequency** (increase the tension four times or halve the length). If a sonometer load is **immersed in water**, upthrust reduces the tension, so the **frequency decreases**.""",

    'Vibrating air columns: closed and open pipes': r"""- **A closed pipe gives only odd harmonics** (f, 3f, 5f…); an open pipe gives all harmonics. **Shortening the air column raises the frequency**. **Node to adjacent antinode = λ/4.** At resonance in a closed tube, there is a **stationary wave with a node at the closed end and an antinode at the open end**.""",
}

MORE['Refraction'] = {
    'Laws of refraction': r"""- **Refraction vs reflection:** refraction needs **at least two media**, and the light **changes speed (and usually direction)**. **Light entering a denser medium: speed and wavelength decrease, frequency stays the same.** A ray hitting a glass slab **at normal incidence passes through undeviated and undisplaced** (but at a lower speed).""",

    'Refractive index': r"""- **n = sin i / sin r = speed in vacuum (air) ÷ speed in the medium.** When the reflected and refracted rays are at 90° (Brewster angle), **\(n = \tan i\)**. **Glass has a greater refractive index for blue/yellow light than for red**, because those colours **travel more slowly** in glass than red light; so a white beam entering a dense medium separates into colours with **blue bent most, then yellow, then red**.""",

    'Real and apparent depth': r"""- **A fish seen from above is deeper (farther below) than it appears**, since real depth = n × apparent depth.""",

    'Critical angle and total internal reflection': r"""- **Conditions for total internal reflection (both needed):** light travels **from a denser to a less dense medium**, and the **angle of incidence is greater than the critical angle**. It is a refraction phenomenon.
- **Mirage:** on a hot day, air near the road is **hotter and less dense** than the air above; rays from the sky pass **from cooler (denser) to hotter (less dense) layers**, bend away from the normal until they are **totally internally reflected**, so a driver sees what looks like a **pool of water** on the road.""",
}

MORE['Quantity of heat'] = {
    'Heat as a form of energy': r"""- **Heat vs temperature:** heat is energy transferred because of a temperature difference (joules); **temperature measures the average K.E. of the molecules** (degree of hotness). **Cooling a body slows its molecular movement** (it does not stay constant).""",

    'Heat capacity and specific heat capacity': r"""- **Heat capacity** is the heat **required to raise the temperature of the whole substance by one degree (1 K)**; specific heat capacity is per unit mass.
- **Lower specific heat capacity heats up and cools down faster:** equal masses of copper and rubber at the same temperature — **copper cools first** because its **s.h.c. is lower**; equal masses of iron and water given equal heat — **iron gets hotter** because **water's s.h.c. is higher**. If solid P melts more ice than equal-mass Q from the same temperature, **P has the higher s.h.c.**""",

    'Determining specific heat capacity: the method of mixtures': r"""- **Assumption: heat lost by the hot body = heat gained by the cold body** (no heat lost to the surroundings). **Stirring** ensures **uniform distribution of heat (thermal energy) to all parts**. **A good calorimeter has low specific heat capacity and high thermal conductivity** (copper), polished and lagged.""",

    "Newton's law of cooling": r"""- **The rate of heat loss is proportional to the excess temperature of the body over its surroundings (enclosure)** — the rate depends on the **temperature of the enclosure**, the surface area and nature. It holds only for a **small temperature difference (range)**, under natural convection.""",
}

MORE['Reflection of light'] = {
    'Plane mirrors': r"""- **Plane-mirror image:** **virtual** (not formed by actual intersection of rays), **upright, same size, as far behind as the object is in front, laterally inverted**. A thick mirror shows a bright main image plus fainter ones because of **reflection and refraction** in the glass. **Two mirrors at 90° give 3 images** (n = 360/θ − 1). A rod lying on a table viewed in a mirror inclined at 45° appears **vertical**.
- **Devices with plane mirrors:** periscope, kaleidoscope, sextant, simple mirrors — **binoculars use prisms**, not plane mirrors.""",

    'Ray diagrams and images in a concave mirror': r"""- **Concave mirror images:** object **at C (2f) → image at C, real, inverted, same size** (e.g. object 10 cm from a mirror with f = 5 cm); object **between F and the pole → virtual, erect (upright) and enlarged** — so a boy who sees his face **bigger** is using a **concave mirror with his face between the focus and the mirror** (shaving/make-up mirror).""",

    'Uses of curved mirrors': r"""- **Convex mirror images are always virtual, erect and diminished.** Convex mirrors are used as **driving mirrors** because they give a **wider field of view** and an upright image.""",
}

MORE['Dispersion of light and colours'] = {
    'Dispersion of white light by a prism': r"""- **Dispersion happens because the refractive index of glass is different for each colour** — the colours **travel at different speeds** in glass. **Red travels fastest (least refracted); violet/blue slowest**, as **the refractive index for blue is greater than for red**. The **angular dispersion** of a prism depends on its angle, the angle of incidence and the refractive index (material).""",

    'Production of a pure spectrum': r"""- **Pure spectrum:** **source → narrow slit → converging lens → prism (at minimum deviation) → converging lens → screen** — i.e. a **triangular prism with two convex lenses**.""",

    'Colour mixing by addition': r"""- **Complementary colours** are pairs that **add up to give white light** (e.g. red + cyan, blue + yellow, green + magenta).""",

    'Colour of objects': r"""- **A green leaf looks green** because it **reflects green light and absorbs the other colours** of white light.""",

    'The rainbow and its formation': r"""- **A rainbow** shows that **white light is dispersed into its constituent colours** by raindrops; it involves **refraction, dispersion and total internal reflection** (not diffraction). The **primary bow** comes from one internal reflection; the **secondary bow** from **two (double) reflections within the droplets** (colours reversed, fainter).""",
}

MORE['Classification'] = {
    'Mechanical and electromagnetic waves': r"""- **Mechanical waves (sound, water, waves on strings) need a medium; electromagnetic waves (light, radio, infra-red, X-rays) do not** and can travel through a **vacuum** (e.g. **infra-red**). Light and sound **both transmit energy**; the difference is that **sound needs a medium, light doesn't**.""",

    'Transverse and longitudinal waves': r"""- **Transverse:** particles vibrate **perpendicular** to the direction of travel — **water ripples, light and all e.m. waves**, waves on a string. Light is transverse because it vibrates **perpendicular to its direction of travel** (it can be polarised). **Longitudinal:** **sound** in air, waves along a slinky spring.""",

    'Progressive and stationary waves': r"""- **Standing (stationary) waves** form when a **wave reflects off a boundary and interferes with itself** (two equal waves moving in opposite directions). **Node to adjacent antinode = λ/4**; node to node = λ/2.""",
}

MORE['Propagation of light'] = {
    'Rectilinear propagation of light': r"""- **Evidence that light travels in straight lines:** sharp shadows of opaque objects, eclipses, the pinhole camera, a ray through aligned holes in cards. **Diffraction cannot be explained** by rectilinear propagation (light bends round obstacles). When light passes into another medium, its **frequency stays unchanged** (speed and wavelength change).""",

    'Shadows': r"""- **The sun casts no shadow of an upright object when it is at its zenith** (directly overhead).""",

    'Eclipses': r"""- **Total solar eclipse is seen only by a small part of the earth** because the **moon is much smaller than the earth** (its umbra is small). An observer in the **penumbra sees a partial eclipse**; in the umbra, a total eclipse.""",

    'The pinhole camera': r"""- **The pinhole camera works by rectilinear propagation of light.** Its image is **real and inverted**, formed by **light from each point of the object travelling in a straight line through the hole**. **A larger hole gives a brighter but blurred (less sharp) image.** Magnification = image distance ÷ object distance: **halving the object distance doubles the image size**.""",
}

MORE['Production and propagation'] = {
    'Terms used to describe waves': r"""- **Amplitude:** the **maximum displacement of a particle from its equilibrium (rest) position**. **Wavefront:** a line or surface through **particles all in the same phase**. **Longitudinal waves have compressions and rarefactions**; transverse waves crests and troughs. In a progressive wave, **neighbouring particles are in different phases** (they don't all move together). In a transverse wave on a string, particles move **perpendicular to the wave's direction**.""",

    'The wave equation: v = fλ': r"""- **Entering a medium where the wave is slower: frequency is unchanged, wavelength decreases** (v = fλ). Sound from air into water: speed and wavelength **increase**, frequency unchanged.""",

    'Waves as energy transfer': r"""- **A wave transfers energy, not matter**: a cork on ripples from a stone **bobs up and down** without moving along. A **microphone converts sound energy to electrical energy**; a loudspeaker does the reverse.""",
}

MORE["Newton's laws of motion"] = {
    "Newton's first law and inertia": r"""- **Mechanics** is the branch of physics dealing with motion and the forces that cause it. **Uniform velocity (or rest) means the resultant force is zero** (first law); when **momentum is constant, the net force is zero**. In a lift moving **down at constant velocity**, a man's scale reading equals his **true weight**.""",

    "Newton's second law, momentum and F = ma": r"""- **Momentum is the "quantity of motion"** (mass × velocity). **\(a = F/m\)**: doubling the mass and halving the force **quarters the acceleration**.""",

    'Conservation of linear momentum': r"""- **Momentum is conserved in a closed, isolated system** — one on which **no external force acts**.""",
}

MORE['Electric cells'] = {
    'The simple voltaic cell and its defects': r"""- **Local action** (zinc impurities) is prevented by **amalgamating the zinc surface with mercury**; polarisation (hydrogen bubbles) by a depolariser.""",

    'The Leclanché cells (wet and dry)': r"""- **The dry Leclanché cell is a non-rechargeable (primary) cell**; it suits **intermittent (short-interval) use** such as **bells, switches and torches**, because it polarises with continuous use.""",

    'Secondary cells: the lead–acid accumulator': r"""- **The lead–acid accumulator** uses **tetraoxosulphate(VI) (sulphuric) acid as the electrolyte**; it has a **high e.m.f. (about 2 V) and low internal resistance**, giving large currents. Care: **keep the electrolyte's specific gravity within limits (1.25–1.20)**, never short-circuit or leave it discharged, top up with distilled water.""",

    'Maintenance of cells and batteries': r"""- **A good cell** has a steady e.m.f., low internal resistance, long life and portability. **Its e.m.f. depends on the materials, not its size.**""",
}

MORE['Characteristics/properties'] = {
    'The properties of waves': r"""- **All waves can be reflected, refracted, diffracted and interfere** — a **ripple tank** shows all of these. Water and light waves differ mainly in their **medium of propagation** (light needs none). A wave's **frequency stays constant** as it passes from one medium to another. **Superposition gives interference (and beats, stationary waves), not dispersion.** Rays in a parallel beam meet "at infinity".""",
}

MORE['Motion in a circle'] = {
    'Uniform circular motion': r"""- **Uniform circular motion:** **speed and K.E. constant, but velocity and momentum keep changing direction** (momentum "can be positive and negative" along a fixed axis); the **acceleration has constant magnitude but changing direction** (towards the centre). The **work done by the centripetal force is zero** (it is perpendicular to the motion).
- **If the string breaks (or gravity were removed), the object flies off along the tangent** to its circular path. Angular speed ω = 2πf (50 cycles per second → **100π rad/s**).""",

    'Centripetal acceleration and force': r"""- **\(F = mv^{2}/r\):** doubling the speed makes the needed force **four times as great**. **A satellite is kept in orbit by the centripetal force supplied by gravity** alone.""",
}

MORE['Glass prism and lenses'] = {
    'Refraction through a triangular prism': r"""- **Minimum deviation** occurs when the **angle of incidence equals the angle of emergence** (the ray passes symmetrically). **A lens refracts light; a mirror reflects it.**""",

    'Images formed by a converging (convex) lens': r"""- **Diverging (concave) lens images are always virtual, erect and diminished.** **Convex lens:** object inside f → **virtual, erect, magnified** (magnifying glass); the **least object–image distance for a real image is 4f** (object at 2f). Focal length can be found by focusing a distant object, or from 1/u + 1/v graphs (the intercepts are **1/f**).""",
}

MORE['Electromagnetic spectrum'] = {
    'The electromagnetic spectrum': r"""- **In order of increasing wavelength (decreasing frequency and energy): gamma rays → X-rays → ultraviolet → visible light → infra-red → microwaves → radio waves.** **Radio waves have the longest wavelength**; among common answer options, **infra-red is the least energetic**; **ultraviolet has a shorter wavelength than infra-red**. **Infra-red** is detected by its **heating effect** (sensitive to temperature changes).
- **Not electromagnetic:** **sound waves, alpha particles, beta particles** (alpha and beta are particles).
- **X-ray uses:** medical images, crystal structure, flaw detection in metals — **not finding the depth of a mine** (echo-sounding does that).""",
}

MORE['Atmospheric pressure'] = {
    'Pressure: definition and units': r"""- **\(P = F/A\):** **pressure decreases as the area increases**. A man exerts **greatest pressure standing on the toes of one foot**; a plank under a wheelbarrow **spreads the load and reduces pressure on the ground**.""",

    'Atmospheric pressure': r"""- **A can of hot water (steam) cooled with cold water collapses**: the steam condenses, so the **external atmospheric pressure becomes greater than the pressure inside**. **Atmospheric pressure decreases with altitude** because the air is **less dense** (fewer molecules and collisions above).""",

    'Measuring pressure: barometers and manometers': r"""- **Mercury is used in barometers because it is about 13.6 times denser than water** (a short tube), opaque and doesn't wet glass. **The barometer reading doesn't depend on the tube's cross-sectional area** or slant. **Air above the mercury** (no Torricellian vacuum) **pushes the column down** (reading too low). **A manometer measures pressure of gases and liquids** (e.g. gas supply). **Pilots use aneroid barometers (altimeters)** because they are **small, light and convenient** (no liquid).""",
}

MORE['Scalars and vectors'] = {
    'Scalars and vectors': r"""- **Vectors:** displacement, velocity, acceleration, force, momentum, weight, **temperature gradient** (it has direction). **Scalars:** distance, speed, mass, time, energy, temperature, **altitude** (a height value). Moving round a circle at constant speed is **not uniform velocity** (direction changes). Two vectors at **0° are parallel**.""",

    'Resolution of vectors': r"""- **Components:** **\(Fx = F \cos \theta\)**, **\(Fy = F \sin \theta\)** (θ measured from the x-axis).""",

    'Relative velocity': r"""- **Crossing a river to a point directly opposite:** steer **upstream at an angle** — e.g. a boat on a river flowing east must head **north-west** to arrive due north.""",
}

MORE['Pressure in liquids'] = {
    'Pressure in a liquid': r"""- **Pressure in a liquid at a point acts equally in all directions**, increases with depth and density, and doesn't depend on the container's shape. **Bubbles rising in heated water grow** because the **water pressure on them decreases** nearer the surface.""",

    'Applications of liquid pressure': r"""- **Lift pump:** on the **down-stroke, the piston valve P opens and the bottom valve Q closes**; on the up-stroke the reverse. **A siphon** works only if the tube is **completely filled with liquid** and the outlet is below the liquid surface.""",

    "Transmission of pressure: Pascal's principle": r"""- **Pascal's principle (law): pressure applied to an enclosed fluid is transmitted equally to all parts** (hydraulic press, brakes, jacks).""",
}

MORE['Centre of gravity and stability'] = {
    'States of equilibrium': r"""- **Stable equilibrium:** a slight displacement **raises the centre of gravity (P.E. increases)** and the body returns — e.g. a **ball at the bottom of a hemispherical bowl**, a cone on its base. **Unstable:** displacement **lowers the P.E.** — a cone on its tip. **Neutral:** P.E. unchanged — a **cone on its slant side**, a ball on a flat floor. **Equilibrium in any field corresponds to minimum P.E.** A solid **falls over when the vertical line through its centre of gravity falls outside its base**.""",
}

MORE['Units'] = {
    'The seven fundamental (base) SI units': r"""- **SI base units of mass, length and time: kilogram (kg), metre (m), second (s)**.""",
}

MORE['Physical quantities'] = {
    'Fundamental and derived quantities': r"""- **Fundamental quantities:** **length**, mass, time, temperature, current, amount of substance, luminous intensity. Everything else (area, speed, force…) is derived.""",
}

MORE['Position, distance and displacement'] = {
    'Distance and displacement': r"""- **Distance is a scalar; displacement is a vector** (so "distance is a vector" is wrong).""",
}

MORE['Solids'] = {
    'Effects and applications of expansion': r"""- **A thick glass tumbler cracks with boiling water** because of **unequal expansion**: the **inside expands faster than the outside** (glass conducts poorly), and in thick glass the **temperature difference persists longer**. Heating a metal sphere: **volume increases and density decreases** (mass unchanged).
- **Thermostats** (irons) work by the **expansion of metals (bimetallic strip)** when heated. A clock's **balance wheel expanding in hot weather makes the clock lose time**. If a thermometer's **glass expanded more than its liquid**, the **liquid would go down the stem**.""",
}

MORE['Expansion of liquids'] = {
    'The anomalous (unusual) expansion of water': r"""- **Water is not a thermometric liquid** mainly because it **does not expand uniformly** (it contracts from 0 °C to 4 °C). Wood floating in water **sinks slightly lower when the water is warmed** above 4 °C, because the **density of water decreases** as temperature rises.""",
}

MORE['Conduction of electricity through liquids'] = {
    'Electrolytes and non-electrolytes': r"""- **Electrolytes:** acids, bases, salt solutions, **fruit juices (grapefruit, lemon)**. Charge can pass through **the human body, (impure) water and metals**.""",

    'Applications of electrolysis': r"""- **Electroplating with metal Y:** make **Y the anode**, the object the cathode, in a solution of a Y salt, using a **small, steady current** for an even coat (a very high current gives a poor, powdery coat).""",
}

MORE['Gas laws'] = {
    "Boyle's law (isothermal)": r"""- **Boyle's law:** at constant temperature, **doubling the pressure halves the volume**; **a gas expanding at constant temperature has its pressure decrease** and the **average separation of its molecules increases** (their average speed doesn't change). For a helium balloon rising (temperature assumed constant), **pV stays constant**. Compressing a gas makes molecules **hit the walls more times per second** (more impacts per second on the walls).""",

    'Absolute zero and the general gas equation': r"""- **Absolute zero (0 K, −273 °C):** the temperature at which **thermal motion of molecules ceases**; an ideal gas's **pressure would drop to zero** there. The pressure law graph (p against T) is a straight line through the origin only on the **absolute (thermodynamic) scale**.""",
}

MORE['Measuring instruments'] = {
    'Measuring length': r"""- **Vernier calipers** measure **internal and external diameters** (e.g. the **inner diameter of a test tube**) to 0.01 cm; a **micrometer screw gauge** measures **small diameters (wires, ball bearings)** to 0.001 cm. To avoid **parallax**, look **vertically (perpendicular) down on the markings**.""",

    'Measuring mass and weight': r"""- **The beam balance works on the principle of moments** (it compares masses); the spring balance measures weight.""",
}

MORE['Equilibrium of particles'] = {
    'Equilibrium of coplanar forces': r"""- **A picture hung by a string:** the **tension is greatest when the strings make the widest angle** (nearly horizontal); it is least when the strings are nearly vertical.""",
}

MORE['Liquids at rest'] = {
    'The law (principle) of flotation': r"""- **A floating object displaces its own weight of the fluid in which it floats.** **Ice melting in a glass filled to the brim: the water level stays the same.** **A ship sailing from salt water into fresh water sinks a little deeper** (fresh water is less dense) — so the fraction above water **decreases**.""",

    'Density and relative density': r"""- **Relative densities:** gold ≈ 19.3, silver 10.5, copper 8.9, **brass ≈ 8.5**, zinc 7.1.""",
}

MORE['Energy production'] = {
    'Dams and hydroelectric power': r"""- **Dam walls are thickest at the bottom** because **liquid pressure increases with depth**.""",

    'Nuclear energy': r"""- **In a reactor, graphite (or heavy water) moderators slow down the neutrons**, and **control rods (boron, cadmium) absorb neutrons** to control the rate of fission. **Safety:** thick concrete and lead shielding, remote handling, film badges — **storing radioactive materials in glass casings is not** a safety measure (use lead).""",

    'Solar energy': r"""- **Solar concentrators use concave mirrors** to focus the sun's rays.""",
}

MORE['Gases'] = {
    'Discharge through gases (qualitative)': r"""- **Gases conduct only at low pressure and high voltage** (discharge tubes, cathode rays). If **too much air is pumped out** (very high vacuum), **conduction stops**.""",
}

MORE['Equilibrium of rigid bodies'] = {
    'Conditions for equilibrium of a rigid body': r"""- **For a rigid body under parallel forces to be in equilibrium:** the **sum of upward forces = sum of downward forces** and **the sum of clockwise moments = the sum of anticlockwise moments**; the forces need not be equal in size. Raising one end of a plank **decreases the component of the weight normal to it** (W cos θ).""",
}

MORE['Eddy current'] = {
    'Reduction of eddy currents': r"""- **Eddy currents are reduced by laminating the core** (thin insulated sheets), **using bundles of insulated wire** (induction coil), or **cutting slots/holes in metal plates**. **Transformer cores are laminated to reduce eddy currents and so the heat produced (energy loss).**""",
}

MORE['Types and causes of motion'] = {
    'Causes of motion: force': r"""- **Fields are real, but field lines are imaginary.** **Pushing a wheelbarrow on level ground** is a contact force, not a field force. A coin dropped by a boy in a **train moving at uniform speed falls straight into his palm** (it shares the train's velocity).""",
}

MORE['Elasticity'] = {
    'The load–extension graph': r"""- **The force constant (stiffness) of a spring is the slope of the linear part of the force–extension graph.** Beyond the **elastic limit (yield point)**, extension is **no longer proportional** to load.""",

    'The spring balance': r"""- **A spring balance and a chemical (beam) balance can both be used to measure the weight of a substance** (on earth); only the spring balance's reading changes with g.""",
}

MORE['Projectiles'] = {
    'What a projectile is': r"""- **The only force on a projectile (ignoring air) is gravity:** the acceleration is **g, downwards**, all through the flight; the horizontal velocity stays constant. The **range depends on g** (R = u² sin 2θ/g), so it is not independent of the acceleration due to gravity.""",
}

MORE['Principle of moments'] = {
    'The principle of moments': r"""- **To balance a pivoted plank** when one side's moment is too large, **move that load nearer to the pivot** (smaller moment arm) — or the other load farther out.""",
}

MORE['Fibre optics and lasers'] = {
    'Optical fibres': r"""- **Fibre optics is a practical application of total internal reflection.** In a fibre-optic connector, the **ferrule** holds and aligns the fibre (the provision for the fibre's entry).""",
}


def _add(part, head, text):
    """Second-pass facts: append to a section already given above, or start it."""
    d = MORE.setdefault(part, {})
    d[head] = (d[head].rstrip() + '\n' + text) if head in d else text


_add('Units', 'Derived units', r"""- **Derived units in base units:** force N = kg m s⁻²; **pressure N m⁻² (Pa) = kg m⁻¹ s⁻²**; work/energy J = kg m² s⁻²; **power W = J s⁻¹ = kg m² s⁻³**; momentum kg m s⁻¹.""")
_add('Gravitational field', "Newton's law of universal gravitation", r"""- **G = Fr²/(m₁m₂)** has units N m² kg⁻² and **dimensions M⁻¹L³T⁻²**.""")
_add('Gravitational field', "Variation of g on the earth's surface", r"""- Because **g varies with location** (it is larger at the poles, due to the earth's elliptical shape), **a pendulum swings faster at the poles than at the equator** (T = 2π√(l/g)). Far out in space, or at the earth's centre, g is **approximately zero**.""")
_add('Linear motion', 'Motion graphs', r"""- **Velocity–time graph:** slope = acceleration; **area under the graph (e.g. under PQR) = distance travelled**. **Distance–time graph: slope = speed.** From rest with uniform acceleration, distance ∝ t² — and a body with **twice the acceleration goes twice as far** in the same time.""")
_add('Linear motion', 'Motion under gravity', r"""- **Two blocks dropped together hit the ground simultaneously because they have the same acceleration (g)**, whatever their mass.""")
_add('Heat transfer', 'Effect of the nature of the surface on radiation', r"""- **A kettle covered with soot (dull black) cools faster** than a polished one because black surfaces **radiate heat better**.""")
_add('Heat transfer', 'Convection', r"""- In liquids, heat is carried by **convection currents** — the **translatory (bulk) motion of the liquid's molecules** — set up by density differences.""")
_add('Electrostatics', 'Electric field and field intensity', r"""- **The field between two parallel charged plates is uniform** (same strength everywhere between them); **\(E = V/d\)** (units V m⁻¹, i.e. V d⁻¹). The field of a point charge is **\(E = Q/(4\pi \varepsilon_{0}r^{2})\)**.""")
_add('Capacitors', 'Capacitors in series and in parallel', r"""- **Series connection decreases the overall capacitance** (smaller than the smallest).""")
_add('Kinetic theory', 'Assumptions of the kinetic theory of gases', r"""- In a gas, molecules are **very far apart and occupy all the space available**; in solids, molecules **exhibit vibratory motion** about fixed positions. **Temperature is a physical property proportional to the average kinetic energy** of the molecules.""")
_add('Kinetic theory', 'Explaining gas pressure', r"""- **Pressure equals the rate of change of momentum imparted to (by) the walls per second per unit area.**""")
_add('Molecular nature of matter', 'The molecular theory of matter', r"""- **Crystalline solids have a regularly repeating pattern of particles; amorphous solids have no regular pattern.** Ice, water and steam differ in their **intermolecular distances** (largest in steam).""")
_add('Propagation of sound waves', 'Speed of sound in solids, liquids and gases', r"""- **\(v \propto \sqrt{T}\): the speed of sound is proportional to the square root of the temperature on the absolute (kelvin) scale.**""")
_add('Characteristics of sound waves', 'Vibrating strings: harmonics and overtones', r"""- **Increasing the cross-sectional area (thickness) of a string lowers its frequency** (larger mass per unit length); the **loudness depends on amplitude, not frequency**.""")
_add('Characteristics of sound waves', 'Acoustic resonance and the resonance tube', r"""- **Sound waves in an air column are stationary and longitudinal.**""")
_add('Optical instruments', 'The eye compared with the camera', r"""- **The insides of both the eye and the camera are blackened to absorb unwanted (stray) light.**""")
_add('Optical instruments', 'Sight defects and their corrections', r"""- **Long-sighted people need converging (convex) spectacle lenses**; short-sighted people diverging ones.""")
_add('Electric cells', 'Maintenance of cells and batteries', r"""- **Cost and danger are not qualities of a good cell**: a good cell has steady e.m.f., low internal resistance, long life, portability. For an accumulator, **keep the specific gravity of the electrolyte within the specified range**.""")
_add('Current electricity', 'Resistors in series and parallel', r"""- **Lamps in series share the voltage** (each gets less), so homes use parallel wiring; in parallel, removing one lamp leaves the **brightness of the others constant**.""")
_add('Electrical energy and power', 'Electric power transmission', r"""- **High-voltage transmission reduces heat dissipation (I²Rt losses) in the cables.**""")
_add('Electrical energy and power', 'Use of fuses', r"""- **Fuses and switches go on the live side of the supply.**""")
_add('Change of state', 'Melting, evaporation and boiling', r"""- **During melting, all the heat supplied is used to break the bonds holding the particles together** (so temperature stays constant).""")
_add('Change of state', 'Effects of pressure and impurities on melting and boiling points', r"""- **On a mountain, water boils below 100 °C because the pressure is lower than at sea level.**""")
_add('Solids', 'Effects and applications of expansion', r"""- A **thick glass cup cracks** because of **unequal expansion of its interior and exterior walls**.""")
_add('Atmospheric pressure', 'Variation of pressure with height; the altimeter', r"""- **Atmospheric pressure falls with height because there is less air (fewer molecules) above**, so molecular collisions and interactions decrease.""")
_add('Friction', 'Viscosity and terminal velocity', r"""- A ball falling through a viscous liquid: **its acceleration decreases until terminal velocity is attained**, after which the **velocity is uniform**.""")
_add('Simple machines', 'Mechanical advantage, velocity ratio and efficiency', r"""- **Efficiency = useful work done by the machine ÷ total work put in.** Because of friction, the **velocity ratio is always greater than the mechanical advantage**.""")
_add('Simple machines', 'The machines and their velocity ratios', r"""- **First-order (class) levers** have the fulcrum between load and effort; the **wheelbarrow** is second order.""")
_add('Work, energy and power', 'Work', r"""- **Work = force × distance moved parallel to the line of action of the force** (from a reference point).""")
_add('Energy production', 'Nuclear energy', r"""- **Moderators (graphite) slow down the neutrons** so they cause further fission; **control rods** reduce the **number of neutrons**, slowing the nuclear process.""")
_add('Electromagnetic spectrum', 'The electromagnetic spectrum', r"""- **Increasing wavelength: gamma rays, X-rays, (ultraviolet, visible), infra-red, (microwaves), radio waves.**""")
_add('Glass prism and lenses', 'The lens formula and magnification', r"""- **Graph of 1/u against 1/v:** a straight line whose intercepts both equal **1/f** (the reciprocal of either intercept OP or OQ gives f).""")
_add('Simple harmonic motion (S.H.M)', 'Energy in S.H.M.', r"""- Damping happens because **friction dissipates the energy of motion**.""")
