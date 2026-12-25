"""Physics: facts the real past questions test, added to the notes' sections.
{part: {section heading: markdown}}; a heading the part doesn't have becomes a
new section (see compose.add_facts)."""

MORE = {}

MORE['Elementary modern physics'] = {
    'Models of the atom': """- **Discoverers:** electron — **J. J. Thomson** (cathode rays are **streams of electrons**); nucleus — **Rutherford**; neutron — **James Chadwick**; radioactivity — **Henri Becquerel**.
- **Rutherford's α-scattering:** most α particles passed straight through (atom mostly **empty space**), a few were deflected strongly (a tiny, dense, **positively charged nucleus**). Its weakness: it couldn't explain **why electrons don't spiral into the nucleus** or line spectra — **Bohr's model** fixed this with stable orbits (energy levels). (Rutherford's model is not limited to particular atoms.)
- **A neutral atom has equal numbers of protons and electrons.** Nucleons are held by the **nuclear (strong) force**. **Isotopes** have the same proton number, different neutron numbers and the same chemical properties. **Neutral particles:** neutrons (and γ photons); **protons and α particles are positive**, β particles negative.""",

    'Energy levels, excitation and spectra': """- **An excited atom** has electrons **moved to a higher energy level**; it emits a photon (hf = E₂ − E₁) when an electron falls back. **Every element emits and absorbs its own characteristic spectrum**, so **spectral analysis identifies elements**. Light passed through a cool gas has **certain wavelengths absorbed** (dark-line absorption spectrum).
- **Wave–particle duality:** **de Broglie** proposed that **moving particles have wave properties** (λ = h/mv); **electrons are diffracted by crystals** because they **behave as waves**.
- **Heisenberg's uncertainty principle:** **position and momentum** (complementary variables) cannot both be measured exactly at the same time: Δx·Δp ≥ h/4π.""",

    'The photoelectric effect': """- **Photoelectric emission:** electrons leave a metal when light of frequency **above the threshold frequency** (energy **greater than the work function**) falls on it. The **threshold frequency** is the **minimum frequency** needed, and it **depends on the metal (photocathode material)**.
- **Einstein's equation:** hf = W + ½mv²max (or hf − W = K.E.max). **The maximum K.E. of photoelectrons depends on the frequency** of the light (not its intensity); the **number emitted per second depends on the intensity**. So even a **faint green light** (above threshold) gives photoelectrons with the same max K.E. as bright green light.
- **Uses:** photocells (emission of electrons by incident radiation: burglar alarms, automatic doors, sound tracks of films), **solar (photovoltaic) cells using semiconductors**, TV cameras, light meters. **A periscope uses reflection, not the photoelectric effect.** **Condensation is not a surface-emission phenomenon** (photoelectric, thermionic emission, evaporation are surface effects).""",

    'Thermionic emission and X-rays': """- **Thermionic emission:** **electrons leave a hot metal (filament) surface**.
- **X-ray tube energy chain:** electrical energy → heat (filament) → kinetic energy of electrons → X-rays (+ much heat) when the **electrons strike (are stopped by) a metal target**.
- **X-rays vs γ-rays:** both are electromagnetic waves of very short wavelength and high frequency; they differ in their **mode of production** — **X-rays arise from energy changes of electrons (electron shells/stopping fast electrons)**; **γ-rays come from energy changes within the nucleus**. Neither is produced by thermionic emission alone.
- **Uses of X-rays:** medical **diagnosis** (e.g. finding a **swallowed pin**, broken bones), radiotherapy, crystal structure, detecting flaws in metals.""",

    'Radioactivity': """- **Natural radioactivity:** spontaneous emission of **α particles, β particles and γ rays** from unstable nuclei. An atom emitting an α particle **becomes a different element** (Z falls by 2). **Gamma radiation is present naturally** in our surroundings (background radiation).
- **Detectors:** Geiger–Müller tube, cloud chamber, spark counter, photographic film, scintillation counter — **an electrophorus is not** (it produces charges).""",

    'Alpha, beta and gamma radiations': """- **Ionising power: α high, β medium, γ low** (increasing ionisation: **γ < β < α**). Penetration is the reverse: **paper stops α but lets β and γ through**; aluminium stops β; thick lead reduces γ.
- **γ-rays** are not deflected by fields; their intensity falls as an **inverse square** (not inverse cube) of distance.""",

    'Uses and dangers of radioactivity': """- **Radioisotope uses:** medicine (cancer therapy, tracers, sterilising instruments), industry (thickness gauges, leak detection), agriculture (tracers, pest control, food preservation), **carbon dating** — **not weather forecasting**, and broken bones are located with **X-rays**, not radioisotopes.""",

    'Nuclear reactions: fission and fusion': """- **Fission:** a **heavy nucleus splits** into two lighter nuclei; **more neutrons are released than caused it** (chain reaction), with a **loss of mass** converted to energy (E = mc²). "Two light nuclei combine" describes **fusion**, not fission.
- **Fusion:** light nuclei join — the **energy source of the Sun and stars**. Its advantage over fission: **no (little) radioactive waste** and plentiful fuel. Fission is still used for power because **fusion needs extremely high temperatures** to start and control.""",
}

MORE['Electrostatics'] = {
    'Charges in matter': """- **Charging is explained by a deficiency or surplus of electrons**: a negative body has **excess electrons**, a positive body a **deficit** (so "negative charge means deficit of electrons" is wrong). An atom that gains or loses electrons becomes an **ion**; a neutral atom's **total electron charge equals its total proton charge**. **Any charge is a whole-number multiple of the electronic charge** (e = 1.6 × 10⁻¹⁹ C).""",

    'Charging by friction, contact and induction': """- **Induction:** a **negatively charged rod near an insulated metal sphere** repels electrons to the far side, leaving the **near side positive**; earthing (touching) the sphere then removing the earth and the rod leaves it **with excess positive charge**. With **two touching spheres M and N**, a negative rod near M drives electrons to **N, which becomes negative** when they are separated.
- **A biro rubbed on silk** attracts paper bits because **the pen is charged and induces opposite charges** on the paper. A person holding a negatively charged metal rod while standing barefoot on the ground discharges it — **negative charges flow to the earth** through the body.
- **The electrophorus** produces a **large number of similar charges by induction**. **Petrol tankers trail a chain** to **conduct charges (from friction) to the earth**, avoiding sparks.""",

    'The gold-leaf electroscope': """- **Uses:** detecting charge, finding its sign, comparing potentials, testing insulators and conductors — **not producing charge**. **Aluminium (or gold) leaf** is used because it can be made into **very thin, light sheets**.
- **Charging by induction:** bring the charged rod near the cap → earth the cap (touch) → remove the earth → remove the rod.
- **Testing:** a **like charge** brought near makes the leaf **diverge more** (e.g. a + rod near a + electroscope: divergence **steadily increases**); an **unlike charge** makes it **collapse (close up)**, e.g. a + rod near a negatively charged electroscope.""",

    'Distribution of charges and the action of points': """- **Charge concentrates where the surface is sharply curved (points)**; on a hollow conductor it is all on the outside.""",

    "Coulomb's inverse square law": """- **F = kq₁q₂/r²** (k = 1/4πε₀): **doubling the distance makes the force a quarter**; **decreasing the distance increases** the force. The ratio of electric to gravitational force between two protons is **e²/(4πε₀Gm²)** (about 10³⁶).""",

    'Electric field and field intensity': """- **Field lines** go from + to −, show the direction of force on a **positive test charge**, and **never cross** (a charge at a crossing would have two directions of force). The force between a + and a − charge is **attraction along the line joining them**.
- **α particles** (positive) are deflected **towards the negative plate**. In a **cathode-ray tube, the X-plates deflect the beam horizontally** (Y-plates vertically).""",

    'Electric potential and potential difference': """- A **charge moving in the direction of the electric force loses potential energy** (gaining K.E.). **Bringing two like charges together increases the P.E.** because **work is done against repulsion**.""",
}

MORE['Change of state'] = {
    'Latent heat': """- **Specific latent heat of fusion** (e.g. of lead) is the heat to **change unit mass of the solid to liquid at constant temperature**; of vaporisation, liquid to vapour. During melting or boiling **all the heat goes into changing the state** (breaking bonds), **not into raising the temperature**: ice heated at 0 °C until half melts **stays at 0 °C**; pure ice changing to water at 0 °C **absorbs latent heat**. **Latent heat of vaporisation is always greater than latent heat of fusion** (molecules must separate completely); it adds to the internal (potential) energy of the vapour.
- **Steam burns are worse than boiling-water burns** because **steam carries much more heat per unit mass** (it gives out its latent heat on condensing on the skin, then cools).
- In measuring latent heat of vaporisation, a **steam trap ensures only dry steam (no condensed water) enters** the calorimeter.""",

    'Heating curve and calculations': """- On a heating curve, the **flat parts are changes of state** (the first flat part, e.g. QR, is the **melting region**; the second, boiling).""",

    'Melting, evaporation and boiling': """- **Evaporation vs boiling:** evaporation happens **at all temperatures, from the surface only, quietly, and causes cooling**; boiling happens **at one temperature (b.p.), throughout the liquid, with bubbles**. **Both involve a change of state.**
- **Rate of evaporation increases** with higher temperature, larger exposed surface area, wind (draught) and lower humidity; it **decreases with higher pressure over the liquid** and **higher humidity**; it does **not depend on the volume** of liquid. **Cooling by evaporation:** the **more energetic molecules escape**, so the **average K.E. (temperature) of the rest falls**. **Petrol cools a finger more than water** because it **evaporates faster, taking its latent heat from the finger**.
- **Sublimation:** a solid turning **directly into a gas** (iodine, camphor, naphthalene).
- **Water expands on freezing**, so **a full bottle of water cracks in the freezer** (the volume increases).""",

    'Effects of pressure and impurities on melting and boiling points': """- **A liquid boils when its saturated vapour pressure equals the external pressure.** **Raising the pressure raises the boiling point** (pressure cooker; or to make water boil at 100 °C when the atmospheric pressure is low, **increase the pressure**); **at a mountain top the pressure is lower, so water boils below 100 °C**. **Dissolved impurities (salt) raise the boiling point** and **lower the freezing (melting) point**. The **volume of the liquid does not affect the boiling point**.
- **Pressure cooker** works by **increasing the pressure** above the water, which **raises its boiling point** (food cooks faster).""",
}

MORE['Magnets and magnetic fields'] = {
    'Natural and artificial magnets': """- **Breaking a bar magnet gives two new, complete magnets** (each with N and S poles): poles **cannot be isolated** (magnetic dipole property). **Magnetism is strongest at the poles** (iron filings cling mainly to the **ends**). **Ferrites** are magnetic ceramics of metal oxides with very high resistivity.
- **The only conclusive test for magnetism is repulsion** (a suspended magnet always settles N–S; attraction alone could be a magnetic material).""",

    'Magnetic properties of soft iron and steel': """- **Soft iron** is **easily magnetised and loses its magnetism readily** (temporary magnets: **electromagnets, armatures of electric bells, relays, transformer cores**); **steel** is harder to magnetise but **keeps its magnetism** (permanent magnets).""",

    'Methods of making magnets': """- **Making magnets:** stroking (single or double touch), **electrical method (a solenoid with d.c.)**, induction, hammering in the earth's field. **Heating cannot produce a magnet.** A **steel (not brass) rod** in a d.c. solenoid becomes magnetised. **An electromagnet is strengthened by more turns, a larger current and a soft-iron core.**
- **Identical magnets in a line** (N to S) give the **largest** combined strength.""",

    'Methods of demagnetising': """- **Demagnetising:** **heat it red hot and let it cool in an East–West direction**, hammer it in an E–W position, or pull it out of a solenoid carrying **a.c.** A freshly demagnetised bar is laid **East–West** so the **molecular magnets stay randomly arranged** (no realignment by the earth's field).
- **Keepers** (soft iron) are used when storing magnets to **reduce self-demagnetisation**.""",

    'Magnetic fields': """- **Lines of force:** from N to S outside the magnet; they **never intersect**; they are closed loops; crowded where the field is strong. **Two S poles (or two N poles)** facing each other give a **neutral point** between them. **A magnetic field is a vector quantity.** A magnetic field exists where a **force acts on a moving charge** (or a magnet pole/current).""",

    'Magnetic field of currents (electromagnetism)': """- **Fleming's left-hand rule** relates the directions of **field, current and force (motion)** for a current-carrying wire in a field (motor rule).""",

    "The earth's magnetic field": """- **The earth's field differs in both magnitude and direction from place to place.** A freely suspended magnet rests **North–South** (along the **magnetic meridian**). The **angle of declination (variation)** is the angle between the **magnetic and geographic meridians**; the **angle of dip (inclination)** is the angle the earth's field makes with the **horizontal** (an inclination of 7° at Ibadan means the field there makes 7° with the horizontal). The earth's field is **horizontal only at the magnetic equator**.""",
}

MORE['Molecular nature of matter'] = {
    'The molecular theory of matter': """- **The differences between solids, liquids and gases come from the spacing of the molecules and the forces between them.** **Liquid molecules are not stationary** (they move randomly). The total internal energy of a liquid depends on its mass, temperature and nature. **Crystalline solids** have a **regular, repeating arrangement of particles** (sharp melting points); amorphous solids (glass) do not.
- **Evidence for particles:** Brownian motion, diffusion, evaporation, crystal shapes — **not diffraction** (a wave property), and **radiation cannot be explained** by molecular theory. **Diffusion rate depends on mass, density, temperature and the nature of the substance.**""",

    'Cohesion and adhesion': """- **Adhesion** is attraction between **molecules of different substances** (liquid and solid); **cohesion** between like molecules. **Water wets clean glass and forms a concave meniscus** because **adhesion (water–glass) is stronger than cohesion**; **mercury forms balls on glass and a convex meniscus** because its **cohesion is stronger than adhesion**. Water spreads on freshly cut wood (adhesion). The **angle of contact** is the angle between the solid wall and the **tangent to the liquid surface** at the point of contact.""",

    'Surface tension': """- **Surface tension decreases as temperature rises** (and when soap or detergent is added); so **hot soapy water cleans better** — **soap and heat both lower surface tension**. **Cold (pure) water has a higher surface tension** than hot or soapy water; **dissolved salt slightly increases it**.
- **Effects:** a **dry needle (or razor blade) floats**, insects walk on water, drops are spherical, a soap film contracts. Water flowing out of a narrow tube "more easily" is **not** a surface-tension effect. Surface tension is applied in detergents, waterproofing and insecticides — **not in producing palm oil**.""",

    'Capillarity': """- **Applications of capillarity:** **lamp wicks**, blotting paper, rise of water in soil and plants, towels — **regelation of ice is not** capillarity (it is melting under pressure and refreezing).""",
}

MORE['Propagation of sound waves'] = {
    'Speed of sound in solids, liquids and gases': """- Sound travels through **solids, liquids and gases** (fastest in solids such as **iron/steel and brass**, then liquids, slowest in gases); **metal telephone cables** carry sound well because its **speed in them is high**. A **string telephone** carries sound **better than air**.
- **The main factor is the properties of the medium.** In a gas, **v ∝ √T (absolute temperature)**: **v doubles when T is quadrupled**; **pressure changes alone do not affect it** (at constant temperature). **Wind blowing the same way as the sound increases its speed**; humidity increases it slightly.
- **From cold to hot air**, sound speeds up and its **wavelength increases** (frequency stays the same). **From air into water, speed and wavelength increase but frequency is unchanged.**""",

    'Reverberation': """- **Echo vs reverberation:** differ in the **time interval between the original and reflected sound** — an echo is heard separately (gap > 0.1 s), reverberation merges with the original and prolongs it (e.g. **thunder rolling on**). **Concert halls and auditoria** line walls and ceilings with **perforated, soft absorbent materials to reduce reverberation**.""",
}

MORE['Current electricity'] = {
    'Current, e.m.f. and potential difference': """- **The e.m.f. of a primary cell depends on the materials of the electrodes and electrolyte**, **not on the size** of the cell (size affects capacity and internal resistance).""",

    "Ohm's law": """- **Ohm's law (V/I constant)** holds for **metallic conductors such as silver, copper and nichrome** at constant temperature; not for diodes, filament lamps (as they heat), or electrolytes in general.""",

    'Resistivity and conductivity': """- **The resistance of a wire depends on its length, cross-sectional area, material (resistivity) and temperature — not its mass.** A **light-dependent resistor (LDR)** symbol is a resistor with arrows pointing in; its resistance falls in light.""",

    'Resistors in series and parallel': """- **Adding a resistor in parallel lowers the total resistance and increases the main current**; adding in series increases resistance and lowers the current. In a series circuit **every ammeter reads the same**. **Home appliances are in parallel** so that each gets the **full mains voltage** and can be **switched independently** (a fault in one doesn't cut the others).""",

    'The potentiometer': """- **A potentiometer is preferred to a voltmeter** because at balance it **draws no (negligible) current** from the circuit being measured, so it measures the true e.m.f.""",
}

MORE['Force on a current-carrying conductor'] = {
    'The force on a conductor in a magnetic field (the motor effect)': """- **Devices using the force on a current in a magnetic field (motor effect):** electric motors, **moving-coil meters**, loudspeakers. **Devices using the magnetic effect of current:** electric bells, relays, telephones, **dynamos/generators** (by induction), electromagnets — **not the lead–acid accumulator** (chemical effect).
- **Direction:** use **Fleming's left-hand rule** (first finger Field, second finger Current, thumb Motion). A wire carrying current across a field from N to S moves **into or out of the page** as the rule gives.""",

    'Force between two parallel current-carrying conductors': """- **Parallel currents in the same direction attract; in opposite directions they repel (push away from each other).**""",

    'Force on a charge moving in a magnetic field': """- **Charged particle in a magnetic field:** F = Bqv, moving in a circle of radius **r = mv/(Bq)**, so its **speed v = qBr/m** (mass spectrometer). Particles deflected in opposite directions carry **opposite charges**.""",

    'The d.c. motor': """- **A d.c. motor has a coil, magnets, brushes and a split-ring commutator** — **no slip rings or transformer**. The **split rings reverse the current in the coil every half turn** (so the current in the coil itself is alternating) to keep it turning one way. An **a.c. generator becomes a d.c. motor** by **replacing the slip rings with a split ring** and supplying d.c.""",

    'Electromagnets, relays, bells and the carbon microphone': """- **A magnetic relay** lets **one circuit (small current) switch another circuit carrying a larger current**. In a **telephone, the receiver (earpiece) has an electromagnet and a diaphragm (iron)**; the mouthpiece is a **carbon microphone**. In a **loudspeaker**, the force on the speech coil varies with the current (it isn't uniform).""",

    'Moving-coil and moving-iron instruments': """- **Moving-coil meters** work by the **force on a current in a magnetic field** with a **hair spring for control**; the force depends on the **current, number of turns, area and field strength**. They read **d.c. only**. **For a.c., use moving-iron or hot-wire meters** (or a moving-coil meter with a rectifier).""",

    'Conversion of a galvanometer: shunts and multipliers': """- **Galvanometer → ammeter:** connect a **low resistance (shunt) in parallel**. **Galvanometer → voltmeter:** connect a **high resistance (multiplier) in series**.""",
}

MORE['Electrical energy and power'] = {
    'Heating effect of an electric current': """- **Joule's law:** the heat produced is **directly proportional to the square of the current** (H = I²Rt), to the resistance and to the time. A **heating appliance (electric iron) draws the most current**. The **flex of an iron** is made thick (**greater diameter**) so it does not overheat.""",

    'Electric power transmission': """- **Power is transmitted at high voltage and low current** to **minimise heat (I²R) losses in the cables**; transmitting at **relatively low voltage (high current) leads to large losses**. **Alternating current** is the most economical over long distances because its **voltage can be stepped up and down by transformers**.""",

    'Electrical wiring of houses': """- **Appliances and lamps are in parallel** across the mains so each gets the **same (full) voltage**. **Earthing** makes sure a **person touching a faulty appliance is safe from electric shock** (the fault current goes to earth and blows the fuse).""",

    'Use of fuses': """- **A fuse breaks the circuit when the current exceeds a certain value**; it is always connected in the **live wire**. Houses have a **fuse box** so that **the total current drawn does not exceed a safe value** (each circuit protected).""",
}

MORE['Capacitors'] = {
    'What a capacitor is': """- **A capacitor blocks d.c.** because the **dielectric between the plates is an insulator** (current flows only while charging). **Charge stored is measured in coulombs** (capacitance in farads). The **dielectric increases the capacitance**; a **mica capacitor has a mica dielectric**. Solid dielectrics also keep the plates apart and allow a higher working voltage.
- **Uses:** radio tuning, smoothing in rectifiers, flash guns, timing circuits, reducing sparking at switches — **not electric irons**.""",

    'Parallel-plate capacitor: factors affecting capacitance': """- **C = εA/d:** capacitance **increases** with **larger plate area (overlap)**, **smaller separation** (C varies **inversely as the distance**) and a **dielectric of higher permittivity** (inserting glass, mica or paper **increases C**). It does **not** depend on the **nature (material) of the plates** or the charge.
- **Isolated charged capacitor (battery removed):** moving the plates **closer increases C**, so **V = Q/C decreases**; separating them **decreases C** and **increases V**.""",

    'Capacitors in series and in parallel': """- **Series connection reduces the total capacitance** (1/C = 1/C₁ + 1/C₂ …): capacitors in series share the p.d.; parallel connection adds the capacitances.""",
}

MORE['Kinetic theory'] = {
    'Assumptions of the kinetic theory of gases': """- **Assumptions:** gas molecules are **identical**, in **constant random motion**, **very far apart** (they fill the whole container), with **negligible volume** and **no attractive forces** except during collisions, which are **perfectly elastic**; the **average distance between collisions is the mean free path**. **Temperature is proportional to the average kinetic energy** of the molecules. Molecules of **solids, liquids and gases are always in motion** (solid particles are **close together and vibrate** about fixed positions; in liquids, molecules collide with each other). Heating a body makes its molecules **move faster** (not slower or bigger).""",

    'Explaining gas pressure': """- **Pressure** = the **rate of change of momentum** of molecules hitting unit area of the walls per second. Compressing a gas (pump inflating a ball) or heating it in a syringe increases the **frequency of collisions** with the walls, so the pressure rises.""",
}

MORE['Heat transfer'] = {
    'Conduction': """- **Conduction is like wave motion: energy passes without any transfer of material.** Conduction happens mainly in solids (no bulk movement); convection only in fluids. **Order of conductivity:** **copper > aluminium > iron (steel) > glass > wood**.
- **Metals feel colder than wood or a mat at the same (or even higher) temperature** because they are **better conductors and carry heat away from the hand quickly**: iron at 30 °C feels colder than wood at 28 °C; a **hoe blade feels colder than its wooden handle**; a **concrete floor feels colder than a mat** to bare feet.""",

    'Convection': """- **Convection** in fluids is caused by **changes in density**: warm fluid expands, becomes **less dense and rises**. **Kettle elements are near the bottom** so that **convection currents** heat all the water.""",

    'Radiation': """- **Hot bodies radiate heat as infra-red rays**; **a perfect emitter and absorber is a black body**. **The ground cools at night because the earth radiates its heat to the atmosphere** (clear skies). **Infra-red thermometers** detect the **radiation from a body and convert it to a temperature reading**.""",

    'Effect of the nature of the surface on radiation': """- **Dull black surfaces are the best emitters and absorbers; shiny/white surfaces are the worst** (good reflectors). Of two kettles of boiling water, the **dull black one cools faster**. **Houses with white or shiny roofs stay cool** by **reflecting** radiant heat.""",

    'The vacuum (Thermos) flask': """- **The vacuum flask prevents heat loss or gain by conduction, convection and radiation:** the **vacuum stops conduction and convection**; the **silvered walls reduce radiation** (reflect it back); the **cork/stopper** (insulator) reduces conduction and convection; the felt/cork supports reduce conduction. (There is no "lens surface".)""",
}

MORE['Electromagnetic induction'] = {
    'Electromagnetic induction': """- The voltage generated by a changing magnetic flux is the **induced e.m.f.**. **An e.m.f. is induced only when there is relative motion (change of flux)** between a magnet and a coil: if **both move together at the same speed**, or the magnet is still in the coil, **no current flows**.""",

    "Faraday's laws and Lenz's law": """- **Lenz's law:** the **induced current flows in such a direction as to oppose the change (motion) producing it**. E.g. moving coil X **away** from end Y of a bar makes a current whose pole attracts Y — so the direction tells you Y's polarity (a **south pole** in the exam example).""",

    'Factors affecting the induced e.m.f.': """- **The induced e.m.f. increases with** a stronger magnet, more turns, faster motion (rate of change of flux), a soft-iron core — **not** with a wider **gap** between the magnet and the coil (a larger gap reduces it).""",

    'The d.c. generator': """- **Converting an a.c. dynamo to d.c.: replace the slip rings with a split-ring commutator.** (So a factory that made an a.c. generator by mistake used slip rings instead of a commutator.)""",

    'Transformers': """- **Efficiency = (power output in the secondary ÷ power supplied to the primary) × 100%.** **A step-up transformer (more secondary turns) has a smaller secondary current** than primary current.
- **Reducing losses:** a **laminated soft-iron core** (insulated sheets cut **eddy currents**; soft iron reduces **hysteresis loss**), **thick low-resistance copper windings** (less I²R heat), and **close winding of coils** (reduces flux leakage).""",

    'The induction coil': """- **Induction coil:** a **soft-iron core** (bundle of wires: easily magnetised and demagnetised, low eddy currents); the **capacitor across the make-and-break prevents sparking** at the contacts (and speeds up the collapse of flux).""",
}

MORE['Temperature and its measurement'] = {
    'Temperature and heat': """- **Temperature measures the average (mean) kinetic energy of the molecules** of a body. **Thermal equilibrium**: two objects are at the **same temperature** (no net heat flow).""",

    'Thermometric properties': """- **Thermocouple:** its thermometric property is the **change in e.m.f.** (thermoelectric effect) — wide range, quick response, small; but it isn't direct-reading and is fairly costly (needs a meter). A **thermistor** is a **semiconductor heat-sensitive resistor**. **Thermostats** control temperature in irons, fridges, ovens and incubators — **not pressure cookers** (those use a valve).
- **Sensitivity** of a thermometer is the **smallest temperature change it can detect** (narrow bore, large bulb). **Quick response:** a **thin-walled bulb** and a liquid of **high conductivity**.""",

    'Types of thermometers': """- **Water is a poor thermometric liquid** because it **expands unevenly (anomalously) between 0 °C and 4 °C**, wets glass, is colourless and has a small range. **Mercury** is chosen because it is opaque, does not wet glass, expands uniformly, conducts heat well, has a **low specific heat capacity** and a wide range (−39 to 357 °C) — its **density is not a reason**. A good thermometric liquid has **low** heat capacity, high sensitivity, easy readability and accuracy over a wide range.
- **Clinical thermometers are mercury-in-glass** (constriction keeps the reading; 35–43 °C). Alcohol thermometers measure very low temperatures (to −115 °C); **for very high temperatures use a thermocouple or a platinum resistance thermometer or pyrometer**.""",
}

MORE['Simple harmonic motion (S.H.M)'] = {
    'What S.H.M. is': """- **Examples of S.H.M.:** a simple pendulum, a **loaded test tube bobbing in water**, a mass on a spring, a vibrating tuning fork, a plucked string — **not the rotation of a car tyre** (circular motion) or a ball passed between players (to and fro but not S.H.M.).
- **Acceleration varies linearly with displacement and is directed towards the centre** (a = −ω²x); the **restoring force on a loaded spring is the elastic (tension) force**. **Force and acceleration are in phase** (both towards the centre).
- **Units:** frequency — **hertz**, period — **second**, amplitude — **metre**.""",

    'Period of a simple pendulum and of a spring': """- **T = 2π√(l/g):** the period depends on the **length and g**, **not on the mass of the bob or the amplitude** (small swings); assumed: an **inextensible, light string** and small amplitude. A pendulum **moves fastest at the lowest point (centre)** and stops momentarily at the ends.""",

    'Energy in S.H.M.': """- **Total mechanical energy is constant** (K.E. + P.E.), converted between K.E. (max at the centre) and P.E. (max at the ends). On a loaded spring the **elastic P.E. is greatest at the lowest point**. **Damping:** the amplitude **decreases with time because of friction (air resistance)**.""",

    'Forced vibration and resonance': """- **Resonance:** a body is **forced to vibrate at its own natural frequency** by another body, giving a large amplitude. **Soldiers break step on a bridge to avoid resonance.** A tuning fork pressed on a table sounds **louder** because the **large area of the table is set into forced vibration**.""",
}

MORE['Friction'] = {
    'What friction is': """- **Friction is the tangential force that opposes sliding (relative motion)** between surfaces; **solid friction, like viscosity, always opposes motion**. Increase it by **roughening** surfaces (treaded tyres, rough conveyor belts that **stop loads slipping**).""",

    'Advantages and disadvantages of friction': """- **Useful friction:** walking, **brakes** (an advantage — it stops the car), tyre grip, belts, matches, writing. **Not useful:** a **piston moving in its cylinder (sleeve)**, wheels on axles, machine parts (wear and heat). Friction is **not always a disadvantage**. On an incline, the normal reaction is **mg cos θ** (friction = μmg cos θ).""",

    'Reducing friction': """- **Reduce friction** with lubricants, ball bearings, rollers, polishing, **streamlining** (for air/water resistance). A fluid's suitability as a lubricant depends on its **viscosity**.""",

    'Viscosity and terminal velocity': """- **Viscosity** is fluid friction; **palm oil (or glycerine) is more viscous** than water or kerosene at room temperature; viscosity falls as temperature rises.
- **Terminal velocity:** a ball falling through a viscous fluid **accelerates at first**, then the **viscous drag + upthrust equal its weight**, so the **net force and acceleration become zero** and the **velocity is constant**. A parachutist reaches terminal velocity when **air resistance (and upthrust) completely balance the weight**.""",
}

MORE['Work, energy and power'] = {
    'Work': """- **Work is done only when a force moves its point of application in the direction of the force** (W = F × distance moved in the direction of the force, i.e. **product of the force and the distance in its direction**): **a boy climbing onto a table does work**; holding a load still, or pushing a wall that doesn't move, does no work.""",

    'Energy and its forms': """- **K.E. = ½mv²**: **halving the speed quarters the K.E.**; doubling it quadruples it. A pendulum bob of mass m rising through height R gains **P.E. = mgR**.""",

    'Conservation of energy': """- **A freely falling body:** its **total mechanical energy stays constant** — P.E. changes to K.E.; **halfway down, P.E. = K.E.** (each half the total). A ball rebounding upwards changes **K.E. to P.E.**
- **In collisions, momentum is always conserved, but K.E. is conserved only if the collision is elastic.**""",

    'Energy transformations': """- **Steam engine:** **heat (chemical energy of fuel) → kinetic (mechanical) energy**. **Chemical and sound energy can be converted directly to electricity** (cells; microphones), as can light (solar cells) and mechanical (generators).""",

    'Power': """- **P = Fv**: if **force and velocity are both halved, the power falls to a quarter**.""",
}

MORE['Optical instruments'] = {
    'The human eye': """- **The sclerotic** is the **tough white outer coat** of the eyeball (the cornea is its transparent front). **Accommodation** is the eye's ability to **focus objects at different distances on the retina** (ciliary muscles change the lens's thickness).""",

    'The eye compared with the camera': """- **Eye vs camera:** both form a **real, inverted image**; **the inside of both is black** (to stop reflections); **iris ↔ diaphragm (stop)**, pupil ↔ aperture, retina ↔ film/sensor, eyelid ↔ shutter. The eye focuses by changing the lens's **focal length**; the camera by moving the lens.""",

    'Sight defects and their corrections': """- **Long sight (hypermetropia):** sees far objects clearly; **near objects' images fall behind the retina** (parallel rays focus behind it); corrected with a **converging (convex) lens**. **Short sight (myopia):** images fall **in front of the retina**; corrected with a **diverging (concave) lens**. ("Long-sighted people need diverging lenses" is wrong.)""",

    'The compound microscope': """- **In a compound microscope, the objective has a shorter focal length than the eyepiece**; in an **astronomical telescope** the objective has the **longer** focal length.""",

    'Telescopes': """- **Normal adjustment:** the **focal point of the objective coincides with that of the eyepiece**, so the final image is at infinity. The **terrestrial telescope** has an **extra (erecting) lens** to give an upright image. **To view the Sun, use a helioscope** (never look directly).
- **The periscope uses two plane mirrors or two right-angled (totally reflecting) prisms — no lenses.**""",
}

MORE['Vapours'] = {
    'Saturated and unsaturated vapours': """- **A vapour is saturated** when there is **dynamic equilibrium**: the **rate of evaporation equals the rate of condensation** above the liquid in a closed space. **Petrol (ether) is the most volatile** common liquid at room temperature.""",

    'Properties of saturated vapour pressure': """- **S.V.P. increases non-linearly (more and more steeply) with temperature**; it doesn't depend on the volume. **Blowing air over a liquid removes vapour, lowering the vapour pressure above it**, so evaporation speeds up. On a day of **very low humidity** a pool of water **evaporates rapidly**; **higher relative humidity slows evaporation of sweat** (so we feel hot and sticky).""",

    'Humidity and relative humidity': """- **Humidity** is the amount of **water vapour in the atmosphere**. The **dew point** depends on how much vapour the air holds — **wind doesn't change it**. A **hydrometer measures relative density of a liquid**; a **hygrometer** (wet-and-dry bulb, hair, or dew-point hygrometer) measures **relative humidity**; the **bigger the difference between dry- and wet-bulb readings, the lower the relative humidity** (drier air).""",
}

MORE['Simple machines'] = {
    'What a machine is': """- **A simple machine is a device by which work can be done more conveniently** — a small effort applied at one point overcomes a large load at another. **The work output is always less than the work input** (useful work out < work put in) because of friction and moving parts; machines are not all made of metal.""",

    'Mechanical advantage, velocity ratio and efficiency': """- **Efficiency = useful work output ÷ work input × 100% = (M.A./V.R.) × 100%**; always **< 100% because of friction (and the weight of moving parts)**, so **M.A. is always less than V.R.** **Improve a pulley's efficiency by reducing the mass of the movable pulleys and friction (lubricating)**. In a pulley system, **efficiency increases with the load** (the wasted part becomes relatively smaller).""",

    'The machines and their velocity ratios': """- **Levers:** **first class — fulcrum between load and effort** (crowbar, scissors, see-saw, pliers); **second class — load between fulcrum and effort** (**wheelbarrow**, nutcracker, bottle opener); **third class — effort between load and fulcrum** (**sugar tongs**, forceps, the human forearm, fishing rod).
- **Inclined plane:** V.R. = 1/sin θ — it **increases as the angle of inclination decreases**. A block at rest on an incline: friction = mg sin θ, which **decreases** as θ is reduced.""",
}

MORE['Linear motion'] = {
    'Speed, velocity and acceleration': """- **Uniform acceleration:** **equal increases in velocity in equal time intervals**, along a straight line (rectilinear acceleration = rate of increase of velocity along a straight-line path). A body moving with uniform velocity in a straight line has **zero acceleration** (no resultant force).""",

    'Motion under gravity': """- **Ignoring air resistance, light and heavy objects dropped together hit the ground at the same time** (same acceleration g), e.g. a steel and a wooden block of the same size. **A person in a freely descending lift (acceleration = g) feels weightless.**""",

    'Motion graphs': """- **Distance–time graph:** gradient = **speed**. **Velocity–time graph:** gradient (slope) = **acceleration**; **area under it = distance (displacement) covered**.""",
}

MORE['Introductory electronics'] = {
    'Conductors, insulators and semiconductors': """- **Conductors:** metals (sodium, copper, silver), graphite, salt solutions; **dry wood is an insulator**. **Semiconductors have a negative temperature coefficient: their resistance decreases as temperature rises**, whereas **metals' resistance increases** — the major difference between them.""",

    'Intrinsic and extrinsic semiconductors': """- **Doping** is adding impurities to change a semiconductor's conductivity drastically. **p-type: add a trivalent acceptor** (boron, **aluminium**, gallium, indium) — holes are the majority carriers; **n-type: add a pentavalent donor** (phosphorus, **arsenic**, antimony) — electrons are the majority carriers. So **silicon + aluminium → p-type; germanium + arsenic → n-type**.""",

    'The p–n junction diode': """- **Forward bias** (p to +, n to −) lets **current flow** (large current); reverse bias gives almost none. A **diode rectifies a.c.** because it **allows current in one direction only**. A **Zener diode is used for voltage regulation (stabilisation)**.""",

    'Rectification': """- **Ripple** in a power supply comes from the **a.c. source** (the rectified output still varies); a smoothing capacitor reduces it.""",

    'The transistor': """- **Transistors are used for amplification of signals** (current, voltage and power amplification) and as **switches**. **With zero base current, a common-emitter transistor is in the cut-off region** (off: no collector current).""",
}

MORE['Gravitational field'] = {
    "Variation of g on the earth's surface": """- **g is not constant on the earth's surface** because the earth is **not a perfect sphere (it is flattened/elliptical)** and it **rotates**; g varies with **latitude** (largest at the **poles**, smallest at the equator) and with **altitude/depth**. So a sensitive spring balance shows an object **weighs more at the North Pole than at the equator**.""",

    'Mass and weight': """- **Mass stays constant everywhere** (earth, moon, space); **weight changes with g** (a brick on the moon has the same mass but about one-sixth of its weight). **g can be defined as the force with which the earth attracts a 1 kg mass** (N/kg). An iron rod taken to the moon keeps its **mass, density and length**; only its weight changes.""",

    "Newton's law of universal gravitation": """- **Any two bodies attract each other** with a force **∝ product of their masses** and **∝ 1/(distance)²**. A rocket moving away from the earth feels a **decreasing** pull from the earth and an **increasing** pull from the planet it approaches. The force on an object in the field does not depend on the object's speed or colour, only on masses and distance.""",

    'Satellites, orbits and weightlessness': """- **A satellite in a parking (geostationary) orbit** stays above one point, period 24 h; satellites move at **speeds below the escape velocity** and have **both K.E. and P.E.** For a circular orbit, its speed must be **just enough that gravity provides the centripetal force** (v = √(GM/r)).""",
}

MORE['Characteristics of sound waves'] = {
    'Characteristics of sound: pitch, loudness and quality': """- **Pitch depends on frequency** (raise the frequency to raise the pitch); **loudness on amplitude** (and intensity) — **not on frequency**; **quality (timbre) on the overtones present**. The characteristics of a sound are **pitch, loudness and quality** (noise is not a characteristic). **A tuning fork gives a pure note** (no overtones). A tuning fork pressed on a table sounds **louder** because the **large table surface vibrates (forced vibration)**.""",

    'Vibrating strings: harmonics and overtones': """- **f = (1/2l)√(T/m):** frequency **rises** with **greater tension**, **shorter length** and **lighter (thinner) wire**; **increasing the length or the mass per unit length lowers it**. To tune a string to an octave higher, **double the frequency** (increase the tension four times or halve the length). If a sonometer load is **immersed in water**, upthrust reduces the tension, so the **frequency decreases**.""",

    'Vibrating air columns: closed and open pipes': """- **A closed pipe gives only odd harmonics** (f, 3f, 5f…); an open pipe gives all harmonics. **Shortening the air column raises the frequency**. **Node to adjacent antinode = λ/4.** At resonance in a closed tube, there is a **stationary wave with a node at the closed end and an antinode at the open end**.""",
}
