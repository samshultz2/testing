"""Physics notes: vapours, molecular nature of matter, kinetic theory, heat transfer."""

N = {}

N['Vapours'] = r"""
## Saturated and unsaturated vapours
- A **vapour** is a substance in the gaseous state **below its critical temperature** (so it can be liquefied by pressure alone); e.g. water vapour, alcohol vapour.
- When a liquid evaporates in a **closed space**, molecules leave the liquid and others return to it. At first more leave than return; eventually the **rate of escape equals the rate of return** (**dynamic equilibrium**): the space is then **saturated** with vapour.
- A **saturated vapour** is one that is **in contact with its own liquid** and **holds the maximum amount of vapour** possible at that temperature (dynamic equilibrium between evaporation and condensation).
- An **unsaturated vapour** is one that is **not in contact with its own liquid** (or not in equilibrium) and **can hold more vapour** at that temperature.
- **Saturated vapour pressure (S.V.P.)** is the **pressure exerted by a vapour that is in equilibrium with its own liquid** (saturated) at a given temperature.

## Properties of saturated vapour pressure
- **S.V.P. depends only on the temperature** (and the nature of the liquid): it **increases as the temperature rises** (more molecules have enough energy to escape).
- **S.V.P. is independent of the volume** of the space: if the volume is reduced (compressing the vapour), some vapour **condenses**, and the pressure stays the same; if the volume is increased, more liquid evaporates. **So saturated vapours do not obey Boyle's law or Charles' law**.
- **Unsaturated vapours obey the gas laws approximately** (like gases), until they become saturated.
- **S.V.P. of water:** about 2.3 kPa (17.5 mmHg) at 20 °C, 4.2 kPa at 30 °C, rising to **760 mmHg (1.01 × 10⁵ Pa) at 100 °C** (its boiling point at normal pressure).
- **Different liquids have different S.V.P.s** at the same temperature: volatile liquids (ether, alcohol) have **high** S.V.P.s and evaporate quickly; mercury has a very low S.V.P. (one reason it is used in barometers).

## S.V.P. and boiling
- **A liquid boils when its saturated vapour pressure equals the external (atmospheric) pressure** above it. The **boiling point** is the temperature at which this happens.
  - At normal atmospheric pressure (760 mmHg), water boils at 100 °C because its S.V.P. reaches 760 mmHg at 100 °C.
  - **Higher external pressure → higher boiling point** (pressure cookers); **lower external pressure → lower boiling point** (mountains, vacuum distillation).
  - So the boiling point of water can be used to find the atmospheric pressure (hypsometer).

## Measuring S.V.P.: the barometer-tube method
- **Barometer tube method:** set up **two mercury barometer tubes** side by side in the same dish. Using a bent pipette, introduce a few drops of the liquid (e.g. water or ether) into the bottom of **one** tube; the liquid rises to the top of the mercury and **evaporates into the Torricellian vacuum**. The mercury level in that tube is **depressed (pushed down)**.
  - Add more liquid until a **little liquid remains on top** of the mercury: the vapour is now **saturated**.
  - **S.V.P. = the difference in height (depression) of the mercury levels** in the two tubes (in mmHg), or hρg in pascals.
  - Example: the plain tube reads 760 mm and the tube with water vapour reads 742.5 mm: S.V.P. = **17.5 mmHg** at room temperature (about 20 °C).
  - **Showing that S.V.P. is independent of volume:** push the tube (with saturated vapour) further down into a deep mercury trough to reduce the volume of the vapour: the **height of the mercury column stays the same** (some vapour condenses).
  - **Variation with temperature:** surround the top of the tube with a water jacket at different temperatures and measure the depression.
- **Another method:** heat the liquid in a closed tube connected to a manometer.

## Dew, mist, fog, cloud and rain
- Air always contains some **water vapour** (from evaporation of seas, rivers, plants and so on). When moist air is **cooled**, it can become **saturated**, and further cooling makes the vapour **condense** into tiny water droplets.
- **Dew point:** the **temperature at which the water vapour present in the air is just sufficient to saturate it** (when air is cooled at constant pressure, the temperature at which condensation begins). At the dew point, the S.V.P. equals the actual vapour pressure in the air.
- **Dew:** droplets of water that form on **cool surfaces** (grass, leaves, car roofs) on **clear, calm nights**, when the ground cools by radiation below the dew point, and the air in contact with it is cooled and its vapour condenses. If the dew point is below 0 °C, **frost (hoar frost)** forms instead.
- **Mist and fog:** tiny water droplets **suspended in the air near the ground**, formed when a large mass of moist air near the ground is cooled below its dew point (often condensing on dust and smoke particles). **Fog** is thicker than mist (visibility under 1 km); it often forms on calm, cold mornings, especially in valleys and over water bodies. **Smog** = smoke + fog.
- **Clouds:** masses of tiny water droplets (or ice crystals) **high in the atmosphere**, formed when **warm, moist air rises**, **expands** (the pressure is lower at height), **cools** below its dew point, and the vapour condenses on dust particles (condensation nuclei).
- **Rain:** when the cloud droplets **combine (coalesce) into larger drops** that are too heavy to remain suspended, they fall as **rain**; if the temperature is low, they may fall as **snow** or **hail**.

## Humidity and relative humidity
- **Humidity** is the **amount of water vapour in the air**. **Absolute humidity** = the mass of water vapour per unit volume of air (g/m³).
- **Relative humidity (R.H.)** = **mass of water vapour present in a given volume of air ÷ mass of water vapour required to saturate the same volume of air at the same temperature × 100%**.
  - Equivalently, **R.H. = (S.V.P. at the dew point ÷ S.V.P. at the air temperature) × 100%** (since the actual vapour pressure equals the S.V.P. at the dew point).
  - **Worked example:** the air temperature is 30 °C (S.V.P. = 31.8 mmHg) and the dew point is 20 °C (S.V.P. = 17.5 mmHg): R.H. = 17.5 ÷ 31.8 × 100 ≈ **55%**.
  - Another: S.V.P. at the dew point 12.8 mmHg, at room temperature 23.8 mmHg: R.H. = **53.8%**.
- **Effects of relative humidity:** in **high R.H.** (humid weather, e.g. coastal areas in the rainy season), sweat evaporates **slowly**, so we feel **hot, sticky and uncomfortable**; clothes take long to dry; food goes mouldy; metals rust. In **low R.H.** (dry harmattan), sweat and water evaporate **quickly**: lips and skin crack, wood splits, static electricity is common. A comfortable R.H. is about 50–60%.

## Hygrometry: measuring humidity
- **Hygrometry** is the measurement of humidity; instruments are called **hygrometers**.
- **Wet- and dry-bulb hygrometer (psychrometer):** two identical thermometers side by side; the bulb of one (the **wet bulb**) is wrapped in **muslin (cloth)** kept wet by a wick dipping into water.
  - **Water evaporates from the wet muslin**, taking latent heat from the bulb, so the **wet-bulb thermometer reads lower** than the dry-bulb (air temperature).
  - **The drier the air (lower R.H.), the faster the evaporation, and the greater the difference** between the two readings. **If the air is saturated (R.H. = 100%), there is no evaporation, and both thermometers read the same.**
  - The **R.H. is read from humidity tables (charts)** using the dry-bulb reading and the difference between the readings.
- **Regnault's (dew-point) hygrometer:** a silvered tube containing **ether** through which air is bubbled; the ether **evaporates and cools** the tube until **dew forms** on its polished surface; the temperature at which dew appears (and disappears on warming, averaged) is the **dew point**; the R.H. is then found from S.V.P. tables. **Daniell's hygrometer** is a similar earlier type.
- **Hair hygrometer:** uses the fact that **human hair lengthens when the humidity rises** and shortens in dry air; the hair is connected to a pointer over a scale; simple, used in houses and recording instruments (hygrographs); less accurate.
- **Chemical hygrometer:** absorbs the water vapour from a known volume of air with a drying agent and weighs it (gives absolute humidity).

## Common traps
- **Saturated vapour: in contact with its liquid, maximum vapour, dynamic equilibrium.**
- **S.V.P. depends only on temperature**, not on volume; **saturated vapours don't obey Boyle's or Charles' laws**; unsaturated vapours do (roughly).
- **Boiling: S.V.P. = external pressure.**
- **Barometer-tube method: S.V.P. = depression of the mercury column.**
- **Dew point = temperature at which the air becomes saturated** (on cooling).
- **R.H. = S.V.P. at dew point ÷ S.V.P. at air temperature × 100%.**
- **Wet bulb reads lower; bigger difference = drier air; equal readings = saturated air (100% R.H.).**
- **Clouds form when moist air rises, expands and cools.**

## Quick revision
- Saturated and unsaturated vapours; dynamic equilibrium; S.V.P.
- Properties of S.V.P.: depends on temperature only; gas laws not obeyed.
- S.V.P. and boiling.
- Barometer-tube method; independence of volume.
- Dew point, dew, frost, mist, fog, clouds and rain.
- Humidity and relative humidity; calculations; effects.
- Hygrometers: wet and dry bulb, Regnault's, hair, chemical.

=== Easy ways to remember ===
## In one minute
- **Saturated = full of vapour, in balance with its liquid; its pressure depends only on temperature.**
- **Boiling = S.V.P. reaches the outside pressure.**
- **R.H. = S.V.P.(dew point) ÷ S.V.P.(air) × 100%; wet bulb reads lower in dry air.**

=== Step: Saturated vapour pressure ===
## S.V.P. 🧠 "Saturated = Sitting on its liquid, Stuck at its pressure"
- **Saturated:** in contact with its own liquid, dynamic equilibrium, maximum vapour.
- **S.V.P. rises with temperature only**; compressing it just condenses some vapour.
- So saturated vapours **don't obey Boyle's or Charles' laws**; unsaturated ones roughly do.
- **Boils when S.V.P. = external pressure** (water: 760 mmHg at 100 °C).

=== Step: Measuring S.V.P. ===
## Barometer tube 🧠 "The vapour pushes the mercury down"
- Two barometer tubes; put liquid into one until a **little stays on top** (saturated).
- **S.V.P. = depression of the mercury**: 760 − 742.5 = **17.5 mmHg**.
- Pushing the tube deeper (less volume) → **same height**: S.V.P. doesn't depend on volume.
- A water jacket shows that S.V.P. rises with temperature.

=== Step: Dew, fog, clouds and rain ===
## Condensation 🧠 "Cool below the Dew point → Droplets"
- **Dew point:** temperature at which the air becomes saturated.
- **Dew:** clear calm nights, cool surfaces (frost below 0 °C).
- **Mist/fog:** moist air near the ground cooled; **clouds:** rising air **expands and cools**.
- **Rain:** droplets merge and become too heavy to float.

=== Step: Humidity and hygrometers ===
## Humidity 🧠 "Big gap between bulbs = Dry air"
- **R.H. = S.V.P.(dew point) ÷ S.V.P.(air temp) × 100%**: 17.5 ÷ 31.8 → **55%**.
- **Wet and dry bulb:** wet bulb cooler; **bigger difference = drier air**; equal = 100% R.H.
- **Regnault's:** ether cools a silver tube until dew forms → dew point. **Hair hygrometer:** hair lengthens in damp air.
- High R.H.: sticky, sweat won't evaporate; low R.H. (harmattan): cracked lips.

## Quick summary
- Saturated and unsaturated vapours; S.V.P.
- S.V.P. and boiling; barometer-tube method.
- Dew, mist, fog, clouds, rain.
- Relative humidity and hygrometers.

## Quick revision: memory hooks
- 🧠 **"Saturated = Swap rate equal"** (as many leave as return).
- 🧠 **"S.V.P. cares only about temperature."**
- 🧠 **"Boil when S.V.P. = outside pressure."**
- 🧠 **"R.H. = dew-point S.V.P. over air S.V.P."**
- 🧠 **"Big wet–dry gap = Dry day."**
- 🧠 **"Cool below the dew point and the vapour condenses"** (dew, mist, clouds).

## Quick revision: relationships
- **R.H. = (S.V.P. at dew point ÷ S.V.P. at air temperature) × 100 %.**
"""

N['Molecular nature of matter'] = r"""
## Atoms and molecules
- **Matter** is anything that has mass and occupies space; it is made of tiny particles: **atoms, molecules and ions**.
- An **atom** is the **smallest particle of an element** that can take part in a chemical reaction. It has a tiny, dense, positively charged **nucleus** (protons and neutrons) surrounded by **electrons**. Atoms are extremely small: diameter about **10⁻¹⁰ m**.
- A **molecule** is the **smallest particle of a substance (element or compound) that can exist independently** and still have the properties of the substance (e.g. H₂O, O₂, CO₂).
- **Evidence for the particle (molecular) nature of matter:** Brownian motion, diffusion, dissolving (a little potassium permanganate colours a large volume of water), crystals with regular shapes, the compressibility of gases, the law of definite proportions.
- **Law of definite (constant) proportions:** a pure chemical compound always contains the **same elements combined in the same fixed proportion by mass**, however it is prepared (e.g. water always contains hydrogen and oxygen in the mass ratio 1 : 8). This supports the idea that compounds are made of identical molecules containing fixed numbers of atoms.
- **Size of a molecule (oil-film experiment):** a tiny drop of oil of known volume V spreads on water into a thin circular film of area A, one molecule thick; molecular size (diameter) d ≈ **V ÷ A** (about 10⁻⁹ m for oil molecules). E.g. a drop of volume 1 × 10⁻⁹ m³ spreads over 1 m²: d ≈ **10⁻⁹ m**.

## The molecular theory of matter
- **Matter is made of tiny particles (molecules) in constant, random motion**, with **forces of attraction** (and repulsion at very close range) between them. The state of a substance depends on the balance between the **intermolecular forces** and the **kinetic energy** of the molecules.

| | Solids | Liquids | Gases |
|---|---|---|---|
| Arrangement | Closely packed, regular (lattice) | Close together, irregular | Far apart, random |
| Motion | Vibrate about fixed positions | Move about, slide past one another | Move freely and rapidly at high speed |
| Intermolecular forces | Very strong | Fairly strong | Very weak (negligible) |
| Shape and volume | Fixed shape and volume | Fixed volume, takes the shape of the container | No fixed shape or volume (fills the container) |
| Compressibility | Almost incompressible | Very slightly compressible | Easily compressed |
| Density | High | High (slightly less) | Very low |

## Brownian motion and diffusion
- **Brownian motion** is the **continuous, random, zig-zag movement of tiny particles** (e.g. **pollen grains in water**, **smoke particles in air**) when viewed through a microscope. It was first observed by **Robert Brown** (1827) with pollen grains.
  - **Explanation:** the particles are **bombarded unequally** on different sides by the **invisible, fast-moving molecules** of the fluid (water or air), so they move randomly. It is **evidence that molecules exist and are in constant random motion**.
  - **Smoke cell experiment:** smoke in a small glass cell is lit from the side and viewed under a microscope: the smoke particles appear as bright specks moving randomly. The motion is **faster at higher temperatures** and for **smaller particles**.
- **Diffusion** is the **spreading (movement) of the molecules of a substance from a region of higher concentration to a region of lower concentration** (until evenly mixed), caused by the random motion of molecules.
  - Examples: the **smell of perfume** or cooking spreading through a room; a crystal of **potassium permanganate** or **copper sulphate** colouring water slowly; ammonia and hydrogen chloride gases meeting in a tube (forming a white ring of ammonium chloride **nearer the HCl end**, since ammonia, the lighter gas, diffuses faster); bromine vapour spreading in air.
  - **Gases diffuse faster than liquids**; diffusion in solids is extremely slow. Diffusion is **faster at higher temperatures**, and **lighter gases diffuse faster**: **Graham's law**: rate ∝ 1/√(density) (or 1/√(molar mass)). E.g. hydrogen (M = 2) diffuses 4 times faster than oxygen (M = 32): √(32/2) = 4.
  - **Osmosis** is a special case: diffusion of water through a semi-permeable membrane.

## Cohesion and adhesion
- **Cohesion:** the **force of attraction between molecules of the same substance** (e.g. between water molecules, between mercury molecules).
- **Adhesion:** the **force of attraction between molecules of different substances** (e.g. between water and glass, glue and paper, paint and wall).
- **Water wets glass** because the **adhesion** between water and glass is **greater than the cohesion** between water molecules: water spreads on clean glass and forms a **concave meniscus** (curving up at the edges) in a tube.
- **Mercury does not wet glass** because its **cohesion is greater than its adhesion** to glass: mercury forms round **droplets** on glass and a **convex meniscus** (curving down at the edges).
- **Angle of contact:** the angle between the **surface of the liquid and the solid surface**, measured **through the liquid**, at the point of contact. For **water on clean glass it is about 0°** (acute, less than 90°: the liquid wets the surface); for **mercury on glass it is about 140°** (obtuse, greater than 90°: does not wet). Grease or wax on glass increases the angle for water (water forms beads on a waxed surface or a duck's feathers).

## Surface tension
- **Surface tension** is the property of the surface of a liquid that makes it behave like a **stretched elastic skin (membrane)**. It is due to the **cohesive forces** between surface molecules: molecules inside the liquid are pulled equally in all directions, but **surface molecules are pulled inward and sideways only**, so the surface tends to **contract to the smallest possible area**.
- **Surface tension (γ)** = **force per unit length** acting in the surface, perpendicular to a line drawn in it: **\(\gamma = F \div l\)**; unit **N/m** (N m⁻¹). Water: about 0.072 N/m at 20 °C.
- **Evidence and effects:**
  - a **steel needle or razor blade** placed carefully on water **floats** (supported by the surface "skin"), though steel is denser than water; it sinks when a drop of soap or detergent is added;
  - **insects (pond skaters, mosquitoes) walk on water**; mosquito larvae hang from the surface;
  - **drops of water and mercury are spherical** (a sphere has the smallest surface area for a given volume); raindrops are nearly spherical;
  - **soap bubbles** form and contract; a loop of thread on a soap film becomes a circle when the film inside it is broken;
  - water can be filled slightly **above the brim** of a glass;
  - a paintbrush's hairs cling together when taken out of water;
  - **camphor** moves about jerkily on water (it lowers the surface tension unevenly).
- **Factors that reduce surface tension:** **increasing temperature** (hot water cleans better), **adding impurities** like **soap, detergents**, alcohol or oil (detergents help water wet and penetrate greasy fabrics, so washing is easier; oil is spread on water to kill mosquito larvae, which can no longer hang from the surface). Dissolved salts slightly increase it.

## Capillarity
- **Capillarity (capillary action)** is the **rise or fall of a liquid in a narrow tube (capillary tube)** dipped into it, caused by **surface tension** together with adhesion and cohesion.
  - **Water rises** in a glass capillary tube (adhesion > cohesion; concave meniscus); **the narrower the tube, the higher it rises** (height ∝ 1/radius).
  - **Mercury is depressed (falls)** below the outside level (cohesion > adhesion; convex meniscus).
  - The **capillary rise h = 2γ cos θ ÷ (rρg)** (r = radius of the tube, θ = angle of contact, ρ = density).
- **Examples and applications:**
  - **blotting paper and towels** soak up ink and water (fine pores act as capillaries);
  - **oil rises in a lamp wick**; kerosene stoves and candles;
  - **water rises in the soil** to plant roots and evaporates at the surface; farmers **break up (till) the topsoil** to destroy the capillaries and **conserve soil moisture** (or hoe and mulch);
  - **water rises through the xylem vessels** in plant stems (partly by capillarity);
  - **damp walls**: water rises from the ground through brick pores, prevented by a **damp-proof course** (a layer of non-porous material, e.g. polythene or slate) near the base;
  - sponges, cotton wool, chalk, sugar cubes absorbing liquids.

## Common traps
- **Atom: smallest particle of an element in a reaction. Molecule: smallest particle that exists independently.**
- **Brownian motion is caused by bombardment by invisible fluid molecules**; it proves molecules move randomly. Faster when hotter and for smaller particles.
- **Diffusion: high → low concentration; gases faster; lighter gases faster (Graham's law, rate ∝ 1/√M).**
- **Cohesion = same substance; adhesion = different substances.**
- **Water: adhesion > cohesion → wets glass, concave meniscus, rises in capillaries, angle of contact ≈ 0°.**
- **Mercury: cohesion > adhesion → doesn't wet glass, convex meniscus, depressed in capillaries, angle ≈ 140°.**
- **Surface tension = force per unit length (N/m); reduced by heat and detergents.**
- **Narrower tube → higher capillary rise.**
- **Tilling the topsoil breaks capillaries and conserves water.**

## Quick revision
- Atoms and molecules; evidence; law of definite proportions; oil-film size estimate.
- Molecular theory: solids, liquids and gases compared (table).
- Brownian motion (explanation, smoke cell); diffusion (examples, Graham's law).
- Cohesion and adhesion; menisci; angle of contact.
- Surface tension: cause, definition, examples, factors.
- Capillarity: rise and fall, h ∝ 1/r, applications.

=== Easy ways to remember ===
## In one minute
- **Everything is tiny particles, always moving, pulling on each other.**
- **Brownian motion = big specks jostled by invisible molecules.**
- **Water likes glass (adhesion wins); mercury likes itself (cohesion wins).**

=== Step: Atoms, molecules and the three states ===
## Particles 🧠 "Solids Shake, Liquids Slide, Gases Go anywhere"
- **Atom:** smallest particle of an element; **molecule:** smallest independent particle.
- **Solids:** close, regular, vibrate. **Liquids:** close, slide past. **Gases:** far apart, fast, random.
- **Law of definite proportions:** water is always H : O = 1 : 8 by mass.
- Oil-film: molecule size ≈ **V ÷ A** ≈ 10⁻⁹ m.

=== Step: Brownian motion and diffusion ===
## Evidence of motion 🧠 "Pollen jiggles, Perfume wiggles across the room"
- **Brownian motion:** smoke or pollen move randomly because **fluid molecules hit them unevenly**; faster when hotter.
- **Diffusion:** high → low concentration; perfume, KMnO₄ in water.
- **Gases fastest**, solids slowest; **lighter gases faster**: rate ∝ 1/√M (H₂ is 4× faster than O₂).
- NH₃ and HCl: the white ring forms **nearer the HCl end**.

=== Step: Cohesion, adhesion and surface tension ===
## Surface forces 🧠 "Cohesion = Clings to its Copies; Adhesion = Attaches to Another"
- **Water wets glass** (adhesion > cohesion), **concave** meniscus, contact angle ≈ 0°.
- **Mercury doesn't** (cohesion > adhesion), **convex** meniscus, ≈ 140°.
- **Surface tension (N/m):** the skin effect; floating needles, insects walking on water, round drops.
- **Detergents and heat reduce it**; oil on water kills mosquito larvae.

=== Step: Capillarity ===
## Capillarity 🧠 "Thin tube, tall rise"
- Water **rises**, mercury is **depressed**, in narrow tubes.
- **Narrower tube → higher rise** (\(h = 2\gamma \cos \theta \div r\rho g\)).
- Uses: **blotting paper, lamp wicks, towels**, water in soil and plants.
- **Tilling breaks soil capillaries** (keeps moisture); **damp-proof course** stops wet walls.

## Quick summary
- Atoms, molecules and the states of matter.
- Brownian motion and diffusion.
- Cohesion, adhesion, angle of contact, surface tension.
- Capillarity and its applications.

## Quick revision: memory hooks
- 🧠 **"Pollen dances = molecules move"** (Brownian motion).
- 🧠 **"Smell travels by diffusion; light ones and hot ones are faster."**
- 🧠 **"Solids Shake, Liquids Slide, Gases Go anywhere."**
- 🧠 **"Cohesion = Co-workers (same kind); Adhesion = Add-on (different kinds)."**
- 🧠 **"Water Wets: Adhesion wins; Mercury Marbles: cohesion wins."**
- 🧠 **"Heat or soap cuts surface tension."**
- 🧠 **"Thin tube, tall rise"** (capillarity).
- 🧠 **"A straw isn't capillarity, it's air pressure."**
"""

N['Kinetic theory'] = r"""
## Assumptions of the kinetic theory of gases
- The **kinetic theory** explains the behaviour of matter (especially gases) in terms of the **motion of its molecules**. Its main assumptions for an **ideal gas** are:
  1. a gas consists of a **very large number of tiny particles (molecules)** in **constant, random motion** in all directions with a range of speeds;
  2. the molecules are **very small** compared with the distances between them: the **volume of the molecules themselves is negligible** compared with the volume of the container;
  3. there are **no forces of attraction or repulsion** between the molecules **except during collisions**;
  4. the **collisions** of the molecules with each other and with the walls of the container are **perfectly elastic** (no loss of kinetic energy);
  5. the **duration (time) of a collision is negligible** compared with the time between collisions;
  6. between collisions, the molecules move in **straight lines** with **uniform velocity** (gravity is negligible);
  7. the **average kinetic energy of the molecules is directly proportional to the absolute (kelvin) temperature** of the gas.
- **Results:** **\(P = \tfrac{1}{3}\rho c\)̄²** (ρ = density, c̄² = mean square speed) or **\(PV = \tfrac{1}{3}Nmc\)̄²**; mean KE of a molecule = ½mc̄² = (3/2)kT (k = Boltzmann constant). So **the root-mean-square speed ∝ √T** and ∝ 1/√M.
  - Example: if the absolute temperature of a gas is **quadrupled**, the r.m.s. speed of its molecules **doubles**.
  - At **absolute zero (0 K)**, the molecules would have **minimum (zero) kinetic energy**.

## Explaining gas pressure
- **Gas pressure** is caused by the **molecules colliding with (bombarding) the walls** of the container. At each collision, a molecule's momentum changes (it rebounds), so it exerts a **force** on the wall (rate of change of momentum, Newton's second law). The total force of the **countless collisions per unit area** is the pressure.
- **Pressure increases** when:
  - the **number of molecules** (mass of gas) increases (more collisions per second, e.g. pumping up a tyre);
  - the **volume decreases** (molecules hit the walls more often);
  - the **temperature increases** (molecules move faster: more frequent and harder collisions).

## Explaining the gas laws
- **Boyle's law (constant temperature):** if the volume of a gas is **reduced** (say halved), the same number of molecules is crowded into a smaller space; since the temperature (average speed) is unchanged, the molecules **hit the walls more frequently** (twice as often per unit area), so the **pressure increases** (doubles): **\(P \propto 1/V\)**.
- **Charles' law (constant pressure):** when a gas is **heated**, its molecules **move faster** and hit the walls harder and more often; for the **pressure to remain constant**, the gas must **expand** (the volume increases) so that the molecules hit each unit area of wall less often: **\(V \propto T\)**.
- **Pressure law (constant volume):** when a gas is **heated in a closed container**, its molecules move faster and **collide with the walls more frequently and with greater force** (greater change in momentum), so the **pressure increases**: **\(P \propto T\)**.
- **Diffusion of gases** is explained by the random motion of fast-moving molecules; **lighter molecules move faster** (at the same temperature, all molecules have the same average KE, so ½m₁c₁² = ½m₂c₂²), so they diffuse faster.

## Explaining melting, boiling and evaporation
- **Solids** (kinetic theory): the molecules **vibrate about fixed positions**, held by strong intermolecular forces. When a solid is **heated**, the molecules **vibrate more vigorously** (their KE increases, so the temperature rises) and the solid **expands**.
- **Melting:** at the **melting point**, the molecules have enough energy to **overcome some of the intermolecular forces** that hold them in fixed positions; they **break free from the lattice** and can move about (liquid). The heat absorbed during melting (**latent heat of fusion**) is used to **break the bonds** (increasing the **potential energy** of the molecules), **not to increase their KE**, so the **temperature stays constant** during melting.
- **Liquids:** the molecules are still close together but move about randomly, sliding past one another. Heating makes them move faster.
- **Evaporation:** at **any temperature**, some molecules at the **surface** have **more than the average KE** (molecules have a range of speeds) and can **escape** from the liquid, overcoming the attraction of the other molecules. Since the **fastest (most energetic) molecules leave**, the **average KE of the remaining molecules falls**, so the **liquid cools**: this is the **cooling effect of evaporation**. Evaporation is faster at higher temperatures (more molecules have enough energy), with a larger surface area, and with a draught (escaped molecules are carried away and don't return).
- **Boiling (vaporization):** at the **boiling point**, the molecules **throughout the liquid** have enough energy to escape; bubbles of vapour form inside the liquid (the S.V.P. equals the external pressure). The **latent heat of vaporization** is used to **completely separate the molecules** (overcoming the intermolecular forces) and to **push back the atmosphere** (work done against external pressure), so the temperature stays constant; this is why the latent heat of vaporization is **much larger** than that of fusion.
- **Gases:** molecules far apart and moving at high speeds; they fill their container.
- **Condensation and freezing** are the reverse: the molecules lose energy, slow down and the attractive forces pull them together again, releasing latent heat.
- **Sublimation:** some solids (iodine, naphthalene, solid CO₂ "dry ice", camphor) change directly from solid to vapour.

## Common traps
- **Ideal gas: negligible molecular volume, no intermolecular forces, elastic collisions, average KE ∝ T (kelvin).**
- **Gas pressure = molecules bombarding the walls** (change of momentum).
- **Boyle: smaller volume → more frequent collisions** (same speed).
- **Pressure law: hotter → faster molecules → harder and more frequent collisions.**
- **Charles: hotter → the gas must expand to keep the pressure constant.**
- **Latent heat increases the PE (breaks bonds), not the KE**, so the temperature stays constant during melting and boiling.
- **Evaporation cools because the fastest molecules escape**, lowering the average KE.
- **r.m.s. speed ∝ √T**: ×4 absolute temperature → ×2 speed.

## Quick revision
- Assumptions of the kinetic theory; \(P = \tfrac{1}{3}\rho c\)̄²; \(\text{KE} \propto T\); speed ∝ √T.
- Gas pressure from molecular collisions; factors that increase it.
- Kinetic explanations of Boyle's law, Charles' law, the pressure law, and diffusion.
- Kinetic explanations of heating solids, melting, evaporation (cooling), boiling, condensation, sublimation.

=== Easy ways to remember ===
## In one minute
- **Gas = countless tiny, fast, random, bouncing molecules; temperature = their average KE.**
- **Pressure = molecules hammering the walls.**
- **Latent heat breaks bonds (PE), so the thermometer doesn't move.**

=== Step: The assumptions ===
## Assumptions 🧠 "Tiny, Random, No pulls, Bouncy, Quick hits, Straight lines, KE ∝ T"
- Many tiny molecules in **random motion**.
- **Negligible volume**; **no forces** except during collisions.
- **Elastic collisions**, negligible collision time, straight lines between hits.
- **Average KE ∝ absolute temperature**; speed ∝ √T (×4 T → ×2 speed).

=== Step: Pressure and the gas laws ===
## Explaining gases 🧠 "Squeeze → more hits; Heat → harder hits"
- **Pressure** = molecules colliding with the walls (change of momentum).
- **Boyle:** halve the volume → hits twice as often → **double pressure**.
- **Pressure law:** heat at constant volume → faster, harder, more frequent hits → **P up**.
- **Charles:** heat at constant pressure → the gas **expands** to keep the hits per area the same.

=== Step: Melting, evaporation and boiling ===
## Changes of state 🧠 "Fast ones escape; the rest cool down"
- Heating a solid: molecules **vibrate more** → expansion, then **melting** (bonds break).
- **Latent heat raises PE, not KE** → temperature constant.
- **Evaporation:** the most energetic **surface** molecules escape → **average KE falls → cooling**.
- **Boiling:** molecules escape **throughout** the liquid; latent heat of vaporization > fusion (full separation + pushing back the air).

## Quick summary
- Assumptions of the kinetic theory.
- Gas pressure and the gas laws explained.
- Melting, evaporation and boiling explained.

## Quick revision: memory hooks
- 🧠 **"Everything jiggles."**
- 🧠 **"Solids vibrate, Liquids slide, Gases fly."**
- 🧠 **"Pressure = Pounding on the walls."**
- 🧠 **"Hotter = faster": average KE ∝ kelvin temperature.**
- 🧠 **"Fastest escape first, so evaporation cools."**
"""

N['Heat transfer'] = r"""
## The three modes of heat transfer
- Heat flows from a region of **higher temperature** to one of **lower temperature** by **conduction**, **convection** and **radiation**.

## Conduction
- **Conduction** is the **transfer of heat through a material (mainly solids) from the hotter part to the colder part, from molecule to molecule, without the material itself moving**.
  - **Mechanism:** the molecules at the hot end **vibrate more vigorously** and pass on energy to neighbouring molecules by collisions; in **metals**, **free (mobile) electrons** also carry energy rapidly through the metal, which is why **metals are the best conductors**.
- **Good conductors:** metals (**silver** is the best; then **copper**, aluminium, brass, iron), mercury. **Poor conductors (insulators):** wood, plastic, rubber, cork, glass, cloth, wool, paper, **air and other gases** (very poor), water (poor), asbestos, fibreglass, polystyrene.
- **Experiments:** rods of different metals coated with wax (or with drawing pins stuck on with wax) and heated at one end: the wax melts farthest along the **copper** rod (best conductor). **Water is a poor conductor:** water can be boiled at the top of a test tube while a piece of ice (weighted down) at the bottom does not melt.
- **Applications:**
  - **cooking pots and kettles** are made of metals (aluminium, copper: good conductors), with **handles of wood or plastic** (poor conductors);
  - **soldering iron** bits are made of copper;
  - **woollen clothes, blankets, feathers and fur** keep us warm because they **trap air** (a very poor conductor); several thin layers of clothing are warmer than one thick one; birds fluff their feathers in cold weather;
  - **lagging** of hot-water tanks and pipes with fibreglass or foam; **double glazing** (air or vacuum between glass panes); **cavity walls**; **igloos**;
  - a **metal floor or tile feels colder** than a carpet or wooden floor at the same temperature, because metal conducts heat away from the foot more quickly;
  - the **Davy safety lamp** used in mines: a **wire gauze** around the flame conducts heat away so quickly that the gas outside the gauze does not reach its ignition temperature (so it doesn't explode);
  - a wire gauze placed over a Bunsen flame: the flame burns below but not above the gauze.

## Temperature gradient, thermal conductivity and heat flux
- **Temperature gradient** = the **change in temperature per unit length** along the direction of heat flow: **(θ₁ − θ₂) ÷ l**; unit K/m (K m⁻¹).
- **The rate of heat flow (Q/t) by conduction through a slab (or rod) is directly proportional to the cross-sectional area A and to the temperature gradient**: **\(Q/t = kA(\theta_{1} - \theta_{2}) \div l\)**.
- **Thermal conductivity (k)** is the **rate of heat flow per unit area per unit temperature gradient**: **\(k = (Q/t) \times l \div (A(\theta_{1} - \theta_{2}))\)**; unit **W m⁻¹ K⁻¹**. Values: copper ≈ 390; aluminium ≈ 210; iron ≈ 80; glass ≈ 1; water ≈ 0.6; wood ≈ 0.15; air ≈ 0.025 W m⁻¹ K⁻¹.
- **Heat flux** = the **rate of heat flow per unit area**: (Q/t) ÷ A, in W/m².
- **Worked examples:**
  - a glass window 2 m² in area and 5 mm (0.005 m) thick, with inside and outside surfaces at 20 °C and 10 °C (k = 1 W m⁻¹ K⁻¹): Q/t = 1 × 2 × 10 ÷ 0.005 = **4000 W**;
  - a copper rod 0.5 m long with a cross-section of 4 × 10⁻⁴ m², its ends at 100 °C and 0 °C (k = 400): Q/t = 400 × 4 × 10⁻⁴ × 100 ÷ 0.5 = **32 W**; the temperature gradient = 100 ÷ 0.5 = **200 K/m**;
  - **composite slab:** in two slabs in contact (series), the **rate of heat flow is the same through both**: k₁A(θ₁ − θ)/l₁ = k₂A(θ − θ₂)/l₂, which gives the temperature θ of the interface.

## Convection
- **Convection** is the **transfer of heat in fluids (liquids and gases) by the actual movement of the heated fluid itself**. When part of a fluid is heated, it **expands, becomes less dense and rises**, while the **cooler, denser fluid sinks** to take its place, setting up **convection currents**. Convection **cannot occur in solids** or in a vacuum.
- **Natural convection** is due to density differences; **forced convection** uses a fan or pump.
- **Experiments:** a crystal of potassium permanganate at the bottom of a flask of water heated below it shows **purple streaks rising** above the flame and circulating; smoke from a smouldering paper in a **convection box** with two chimneys (a candle under one).
- **Applications and natural examples:**
  - **land and sea breezes**:
    - **sea breeze (by day):** the **land heats up faster** than the sea (lower specific heat capacity); the air over the land is warmed, expands and **rises**; cooler air from over the **sea moves in** to replace it: a breeze **from the sea to the land**;
    - **land breeze (at night):** the **land cools faster** than the sea; the air over the (warmer) sea rises and cooler air from the **land moves out** to the sea: a breeze **from the land to the sea** (fishermen sail out at night/early morning and return with the sea breeze);
  - **domestic hot-water systems:** the boiler is at the bottom; hot water rises to the storage tank, cold water sinks back down the return pipe;
  - **car radiators** and engine cooling (water circulates; a fan helps);
  - **ventilation** of rooms (windows high up let warm stale air out; fresh cool air enters lower down); **chimneys** and fireplaces; **air conditioners** are placed **high** on walls (cold air sinks), **heaters low**;
  - the **freezing compartment** at the **top** of a refrigerator (cold air sinks and cools the whole fridge);
  - **monsoon winds, trade winds**, ocean currents, **gliders and birds** rising on thermals.

## Radiation
- **Radiation** is the **transfer of heat energy in the form of electromagnetic waves (infrared radiation)**, which **does not require a material medium**: it can travel through a **vacuum**, at the **speed of light** (3 × 10⁸ m/s). This is how **heat from the sun reaches the earth** across empty space.
- All bodies above absolute zero emit radiation; hotter bodies emit more (the rate is proportional to T⁴, **Stefan's law**). Radiant heat is detected by a **thermopile** (a group of thermocouples), a blackened-bulb thermometer, or the skin.

## Effect of the nature of the surface on radiation
- **Dull (matt) black surfaces are the best absorbers and the best emitters (radiators) of radiant heat.** **Shiny (polished, silvery) white surfaces are the poorest absorbers and the poorest emitters; they are the best reflectors.**
- **Good absorbers are good emitters** (Prevost's theory of exchanges/Kirchhoff).
- **Experiments:** **Leslie's cube** (a metal cube with faces painted dull black, shiny white, polished silver and dull white, filled with hot water): a thermopile shows that the **dull black face radiates the most**, the polished silver face the least. Two thermometers, one with a blackened bulb, one shiny, placed in sunlight: the black bulb's reading rises faster. Two metal plates (one dull black, one shiny) heated equally from a central heater with wax-stuck coins: the coin on the **black** plate falls first.
- **Applications:**
  - people wear **white or light-coloured clothes** in hot weather (reflect the sun's heat) and dark clothes in cold weather;
  - **roofs and petrol tankers** are painted **white or silver** to reflect heat; **aluminium roofing sheets**;
  - **cooking pots with dull black bottoms** absorb heat from a fire faster; **shiny sides and lids** reduce heat loss by radiation;
  - **radiators of cars and the cooling fins at the back of refrigerators** are painted **black** (to radiate heat well);
  - **solar collectors and solar cookers** are black (absorb radiation);
  - **teapots and kettles** are polished (shiny) to reduce heat loss by radiation;
  - **fire fighters' suits** are shiny (reflect radiant heat);
  - **greenhouses**: glass lets in the sun's short-wavelength radiation but traps the longer-wavelength infrared emitted by the plants and soil.

## The vacuum (Thermos) flask
- A **vacuum flask** keeps hot liquids hot and cold liquids cold by **reducing heat transfer by conduction, convection and radiation**:
  - a **double-walled glass vessel** with a **vacuum** between the walls: the vacuum **prevents conduction and convection** (no medium);
  - the walls are **silvered** on the **facing (inner) surfaces**: **shiny surfaces reduce radiation** (poor emitters and good reflectors; heat radiated is reflected back);
  - a **cork or plastic stopper** (poor conductor) **reduces conduction** and **prevents convection** (and evaporation) from the top;
  - **cork/felt pads (supports)** hold the glass vessel and reduce conduction to the outer case;
  - the **outer protective case** (plastic or metal) protects the fragile glass.
- Some heat is still lost, mainly by **conduction through the stopper and the glass at the neck**, so the contents slowly cool (or warm).

## Combustion engines and other applications
- **Heat engines** convert heat into mechanical work: the **internal combustion engine** (petrol and diesel) burns fuel inside the cylinder.
  - **Four-stroke petrol engine (Otto cycle):** (1) **induction/intake stroke**: the inlet valve opens and the piston moves down, drawing in a petrol–air mixture; (2) **compression stroke**: both valves closed, the piston moves up and compresses the mixture; (3) **power (ignition/expansion) stroke**: a **spark plug** ignites the mixture; the hot gases expand and push the piston down (the only stroke that does work); (4) **exhaust stroke**: the outlet valve opens and the piston pushes the burnt gases out.
  - **Diesel engine:** no spark plug; **air alone** is compressed so strongly that it becomes **hot enough to ignite the diesel** fuel sprayed in (compression ignition); more efficient, heavier.
  - The engine gets hot, so it is **cooled** by a water jacket and **radiator** (convection, forced by a fan and pump) or by air fins.
  - The efficiency of heat engines is limited (petrol about 25–30%, diesel about 35–40%); much energy is wasted as heat in the exhaust and cooling system.
- **Other applications of heat transfer:** cooling fins on motorcycle engines and transistors (large area, black); the design of buildings (insulation, ventilation); cooking (all three modes); ironing.

## Common traps
- **Conduction: solids, molecule to molecule (and free electrons in metals), no movement of the material.**
- **Convection: fluids only, by movement of the fluid itself (hot rises, cold sinks).**
- **Radiation: electromagnetic (infrared) waves, needs no medium, crosses a vacuum.**
- **Sea breeze by day (sea → land); land breeze at night (land → sea).**
- **Dull black = best absorber and emitter; shiny white/silver = best reflector, poorest emitter.**
- **Vacuum flask: vacuum stops conduction and convection; silvering stops radiation; stopper stops convection/conduction.**
- **\(Q/t = kA\Delta \theta /l\)**; thermal conductivity unit W m⁻¹ K⁻¹; temperature gradient in K/m.
- **Metals feel colder than wood at the same temperature** (they conduct heat away faster).
- **Air is a poor conductor** (trapped air in wool and feathers insulates).
- Only the **power stroke** of a four-stroke engine does work; **diesel engines have no spark plug**.

## Quick revision
- Conduction: mechanism; good and poor conductors; experiments; applications (pots, clothes, lagging, Davy lamp).
- Temperature gradient, thermal conductivity (Q/t = kAΔθ/l), heat flux; calculations.
- Convection: mechanism; experiments; land and sea breezes; hot-water systems; ventilation; fridges.
- Radiation: electromagnetic waves through a vacuum; effect of surface (Leslie's cube); applications; greenhouses.
- Vacuum flask: parts and functions.
- Four-stroke petrol and diesel engines; cooling.

=== Easy ways to remember ===
## In one minute
- **Conduction passes it along (solids); convection carries it (fluids); radiation beams it (no medium).**
- **Dull black: best at absorbing and giving out; shiny silver: best at reflecting.**
- **Vacuum flask beats all three.**

=== Step: Conduction ===
## Conduction 🧠 "Pass the parcel, molecule to molecule"
- Through **solids**; vibrating molecules + **free electrons in metals**.
- **Best: silver, copper, aluminium. Poor: wood, plastic, cloth, air, water.**
- Pots of metal, handles of wood; **wool and feathers trap air**; lagging; double glazing.
- **\(Q/t = kA\Delta \theta /l\)**: window 2 m², 5 mm, 10 °C difference → **4000 W**.

=== Step: Convection ===
## Convection 🧠 "Hot air rises, cold air sinks"
- In **fluids** only; the heated fluid **expands, gets less dense and rises**.
- **Sea breeze by day** (land hotter, air rises, sea air moves in); **land breeze at night**.
- Hot-water systems, radiators, ventilation; **AC high, heaters low**, freezer at the **top** of a fridge.
- KMnO₄ crystal in heated water shows the currents.

=== Step: Radiation ===
## Radiation 🧠 "Black Absorbs and Broadcasts; Silver Sends back"
- **Infrared EM waves**, **no medium needed**, cross a vacuum (sun → earth).
- **Dull black:** best absorber and emitter; **shiny silver/white:** best reflector.
- **Leslie's cube:** black face radiates most.
- White clothes and roofs in the heat; black radiator fins; black solar collectors; greenhouses trap infrared.

=== Step: Vacuum flask and engines ===
## Thermos 🧠 "Vacuum stops Conduction and Convection; Silver stops Radiation"
- **Double glass walls with a vacuum** (no conduction or convection).
- **Silvered walls** reduce radiation; **stopper** stops convection and conduction; cork supports.
- **Four-stroke engine:** **intake, compression, power (spark), exhaust**; only the power stroke works.
- **Diesel:** compression ignition, no spark plug; engines cooled by radiators and fans.

## Quick summary
- Conduction, thermal conductivity, temperature gradient.
- Convection and land and sea breezes.
- Radiation and the effect of surfaces.
- The vacuum flask and combustion engines.

## Quick revision: memory hooks
- 🧠 **"Conduction Contacts, Convection Carries, Radiation Rays."**
- 🧠 **"Radiation needs nothing"** (it crosses a vacuum).
- 🧠 **"Hot fluids rise."**
- 🧠 **"Black is best"** at radiating and absorbing; **"shiny is shy."**
- 🧠 **Flask: "Vacuum stops the Contact and the Current; Silver stops the Shine; Stopper stops the Steam."**
- 🧠 **"Metal feels cold because it steals heat faster."**

## Quick revision: relationships
- **\(Q/t = kA(\theta_{1} - \theta_{2})/l\); temperature gradient = (θ₁ − θ₂)/l.**
"""
