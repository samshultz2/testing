"""Physics notes: atmospheric pressure, pressure in liquids, liquids at rest."""

N = {}

N['Atmospheric pressure'] = r"""
## Pressure: definition and units
- **Pressure** is the **force acting normally (perpendicularly) per unit area**: **\(P = F \div A\)**; a **scalar**; unit the **pascal (Pa)**: **1 Pa = 1 N/m²** (N m⁻²).
- Other units: **1 atmosphere (atm) ≈ 1.01 × 10⁵ Pa = 760 mmHg = 76 cmHg**; **1 bar = 10⁵ Pa**; 1 millibar (mb) = 100 Pa (used in weather reports); 1 kPa = 1000 Pa.
- **For the same force, a smaller area gives a greater pressure:**
  - a sharp knife cuts easily (small area of the blade); nails and drawing pins have sharp points;
  - a woman's stiletto heel damages a floor more than an elephant's foot can (small area);
  - **wide tyres** on tractors and lorries, **snow shoes and skis**, broad straps on school bags, and **wide foundations** of buildings spread the force over a large area to **reduce** the pressure;
  - lying flat on thin ice is safer than standing.
- **Worked examples:**
  - a box of weight 600 N resting on an area of 0.2 m²: P = 600 ÷ 0.2 = **3000 Pa**;
  - a block 2 m × 1 m × 0.5 m of weight 400 N: the **maximum pressure** is when it rests on its **smallest face** (1 × 0.5 = 0.5 m²): 400 ÷ 0.5 = **800 Pa**; the **minimum** on its largest face (2 × 1 = 2 m²): **200 Pa**;
  - a 60 kg girl (g = 10) standing on two feet, each of area 0.015 m²: P = 600 ÷ 0.03 = **20 000 Pa**; on one foot, twice as much.

## Atmospheric pressure
- The **atmosphere** is the layer of air (about 100 km thick) surrounding the earth. **Atmospheric pressure** is the **pressure exerted by the weight of the air** above a point: at sea level it is about **1.01 × 10⁵ Pa (101 kPa)**, equal to the pressure of a column of **mercury 760 mm (76 cm) high**, or of a column of **water about 10.3 m** high.
- **Evidence (experiments) for atmospheric pressure:**
  - the **collapsing-can experiment**: a little water is boiled in a can, the can is sealed and cooled; the steam condenses, the pressure inside falls, and the **atmospheric pressure outside crushes the can**;
  - the **Magdeburg hemispheres**: two hemispheres put together and the air pumped out could not be pulled apart by teams of horses;
  - a glass of water covered with a card and turned upside down: the water does not fall out (the air pressure on the card supports it);
  - **drinking through a straw** (sucking reduces the pressure inside the straw; atmospheric pressure pushes the liquid up);
  - **sucking pads/suction cups** stick to smooth walls; filling a **syringe or a fountain pen** (atmospheric pressure pushes the liquid in when the pressure inside is reduced); the **lift pump**, the **siphon**, the rubber sucker, the **air (vacuum) brakes** of trains, and milk tins that need two holes to pour.

## Measuring pressure: barometers and manometers
- **Simple mercury barometer** (Torricelli): a thick-walled glass tube about **1 m long**, closed at one end, filled with **mercury** and inverted into a dish of mercury. The mercury falls until its column is about **76 cm** above the level in the dish; the space above it is a near vacuum, the **Torricellian vacuum**. Atmospheric pressure = the pressure of the mercury column: **\(P = h\rho g\)**.
  - **P = 0.76 × 13 600 × 9.8 ≈ 1.01 × 10⁵ Pa.**
  - The **vertical height** of the column does not depend on the **width** of the tube or on whether it is **tilted** (a tilted tube has a longer length of mercury, but the same vertical height). It changes only with the **atmospheric pressure**.
  - **Mercury** is used because it is very **dense** (13 600 kg/m³: the column is short and manageable), it **does not wet glass**, it has a **low vapour pressure** (the vacuum stays nearly empty), and it is **opaque** (easy to read). A **water barometer** would need a tube over **10 m** long, and water vapour would spoil the vacuum.
  - **Testing the vacuum:** tilt the tube: if the mercury fills the top completely, it is a good vacuum; air above the mercury makes the reading **too low**.
  - The **Fortin barometer** is an accurate mercury barometer with a vernier scale.
- **Aneroid barometer** ("without liquid"): a sealed, **partially evacuated, thin, corrugated metal box** (vacuum box) held open by a **strong spring**. When the atmospheric pressure **increases**, the box is **squeezed in**; when it decreases, the spring pulls it out. The movement is **magnified by levers** and moves a **pointer** over a scale. It is **portable and robust** (no liquid), used in aircraft as an **altimeter**, by climbers, and as a weather glass (a **barograph** records pressure on a rotating drum). It must be calibrated against a mercury barometer.
- **Manometer:** a **U-tube containing a liquid** (water or mercury) used to measure the **pressure of a gas** (e.g. the gas supply): one arm is connected to the gas, the other is open to the air. The **difference in liquid levels (h)** shows how much the gas pressure exceeds (or is below) atmospheric pressure:
  - **gas pressure = atmospheric pressure + hρg** (if the liquid is pushed down on the gas side);
  - e.g. the water level is 20 cm higher in the open arm: excess pressure = 0.2 × 1000 × 10 = **2000 Pa**; if atmospheric pressure is 1.0 × 10⁵ Pa, gas pressure = **1.02 × 10⁵ Pa**.
  - Mercury is used for large pressures; water for small ones (more sensitive).
- **Bourdon gauge:** a curved metal tube that straightens when the pressure inside increases, moving a pointer; used for **tyres**, gas cylinders and boilers (measures gauge pressure).

## Variation of pressure with height; the altimeter
- **Atmospheric pressure decreases with increasing altitude (height)** because there is **less air above** (a shorter, thinner column) and the **air is less dense** at higher altitudes. Near sea level, it falls by about **1 cm of mercury for every 110 m** risen (about 12 mmHg per 100 m) at first.
  - **Effects:** mountaineers and aircraft need **oxygen** at high altitudes; aircraft cabins are **pressurised**; **water boils below 100 °C** on mountains (cooking takes longer; pressure cookers help); fountain pens leak in aircraft; ears "pop".
  - **Calculation (assuming constant air density):** the difference in barometer readings between the foot and the top of a mountain: hρ(air)g = Δh(mercury) × ρ(mercury) × g. E.g. the barometer reads 76 cmHg at the foot and 72 cmHg at the top; air density 1.25 kg/m³: height = 0.04 × 13 600 ÷ 1.25 = **435 m**.
- **The barometer as an altimeter:** because pressure falls with height in a known way, an **aneroid barometer** can be **calibrated in metres (height) instead of pressure**: it is then an **altimeter**, used in **aircraft** and by mountaineers to measure height above sea level.
- **Weather forecasting:** a **falling** barometer reading suggests **rain/storms** (low pressure, moist air); a **rising** or steady high reading suggests **fair, dry weather**.

## Common traps
- **\(P = F/A\)**; unit **\(Pa = N/m^{2}\)**; smaller area → greater pressure.
- **Maximum pressure: the smallest face; minimum pressure: the largest face.**
- **Standard atmospheric pressure ≈ 1.01 × 10⁵ Pa = 76 cmHg = 760 mmHg ≈ 10 m of water.**
- **The barometer height doesn't change with the width or tilt of the tube**, only with the air pressure.
- **Mercury: dense, doesn't wet glass, low vapour pressure.** A water barometer would be over 10 m.
- **Aneroid = no liquid; calibrated in metres → altimeter.**
- **Manometer measures gas pressure: P(gas) = P(atm) + hρg.**
- **Pressure falls with altitude**; water boils below 100 °C on mountains.

## Quick revision
- Pressure P = F/A; units (Pa, atm, mmHg, bar, mb); examples and calculations.
- Atmospheric pressure: value; experiments (collapsing can, Magdeburg hemispheres, straw, syringe).
- Mercury barometer: \(P = h\rho g\); Torricellian vacuum; why mercury.
- Aneroid barometer; manometer; Bourdon gauge.
- Variation with height; altimeter; weather.

=== Easy ways to remember ===
## In one minute
- **Pressure = force ÷ area**: pointy things press harder; wide things press softer.
- **Air pressure holds up 76 cm of mercury (about 10 m of water).**
- **Higher up, lower pressure**: so an aneroid barometer can read height (altimeter).

=== Step: What pressure is ===
## Pressure 🧠 "Sharp Small area = Stronger pressure"
- **\(P = F \div A\)** (\(Pa = N/m^{2}\)).
- 600 N on 0.2 m² → **3000 Pa**.
- Block: biggest pressure on its **smallest face**.
- Sharp knives and nails (small area); tractor tyres, skis, wide foundations (big area, less pressure).

=== Step: Atmospheric pressure ===
## Air pressure 🧠 "76 cm of mercury, 10 m of water, 101 kPa"
- Weight of the air above: **≈ 1.01 × 10⁵ Pa = 760 mmHg**.
- Proofs: **collapsing can**, Magdeburg hemispheres, upside-down glass with a card.
- Uses: **drinking straw**, syringe, suction cups, lift pump, siphon.

=== Step: Barometers and manometers ===
## Instruments 🧠 "Mercury Measures air; Aneroid has no liquid; Manometer measures gas"
- **Mercury barometer:** \(P = h\rho g\); **Torricellian vacuum**; height unchanged by tilting or tube width.
- Mercury: **dense, doesn't wet glass, low vapour pressure**.
- **Aneroid:** vacuum box + spring + levers; portable; becomes an **altimeter**.
- **Manometer:** P(gas) = P(atm) + hρg: 20 cm of water → **2000 Pa** extra.

=== Step: Pressure and height ===
## Altitude 🧠 "Up the mountain, down the mercury"
- Pressure **falls with height**: less and thinner air above.
- Water boils **below 100 °C** on mountains; aircraft cabins are pressurised.
- 76 → 72 cmHg (air 1.25 kg/m³) → height ≈ **435 m**.
- **Falling barometer → rain; rising → fair weather.**

## Quick summary
- Pressure and its units.
- Atmospheric pressure and evidence for it.
- Mercury and aneroid barometers; manometers.
- Pressure and altitude; altimeters.

## Quick revision: memory hooks
- 🧠 **"76 cm of Hg, 10 m of water, one atmosphere."**
- 🧠 **"Barometer for the air, Manometer for the gas."**
- 🧠 **"Aneroid = Altimeter":** pressure falls as you climb.
- 🧠 **"Only the vertical height matters"** in a barometer.
- 🧠 **"Air in the vacuum, column comes down."**
"""

N['Pressure in liquids'] = r"""
## Pressure in a liquid
- A liquid exerts pressure because of its **weight**. **Properties of pressure in a liquid at rest:**
  1. pressure **increases with depth**;
  2. pressure at a point **acts equally in all directions**;
  3. pressure is the **same at all points on the same horizontal level** in a continuous liquid at rest;
  4. pressure **depends on the density** of the liquid (denser liquid → greater pressure at the same depth);
  5. pressure **does not depend on the shape or cross-sectional area of the container** (the **hydrostatic paradox**: vessels of different shapes filled to the same depth have the same pressure at the bottom);
  6. a liquid **finds its own level** (in connected vessels the surfaces are at the same height).

## P = ρgh
- **Pressure in a liquid at depth h: \(P = h\rho g\)** (h = depth in m, ρ = density in kg/m³, g = 9.8 or 10 m s⁻²).
  - **Derivation:** consider a column of liquid of height h and base area A: volume = Ah; mass = ρAh; weight = ρAhg; pressure = weight ÷ area = **ρgh**.
- **Total (absolute) pressure** at depth h below an open surface = **atmospheric pressure + hρg**.
- **Worked examples:**
  - pressure at the bottom of a tank of water 5 m deep (ρ = 1000 kg/m³, g = 10): P = 5 × 1000 × 10 = **5 × 10⁴ Pa**; total pressure (with atmospheric 1.0 × 10⁵ Pa) = **1.5 × 10⁵ Pa**;
  - a diver at a depth of 20 m in sea water (ρ = 1030 kg/m³): extra pressure = 20 × 1030 × 10 = **2.06 × 10⁵ Pa**; total ≈ **3.1 × 10⁵ Pa** (about 3 atmospheres);
  - **every 10 m of water adds about 1 atmosphere** (10 × 1000 × 10 = 10⁵ Pa);
  - the force on a dam gate of area 2 m² at an average depth of 15 m: P = 15 × 1000 × 10 = 1.5 × 10⁵ Pa; F = PA = **3 × 10⁵ N**.
- **Comparing liquids in a U-tube:** two immiscible liquids balance when **\(h_{1}\rho_{1} = h_{2}\rho_{2}\)** (pressures equal at the level of the interface). E.g. a 10 cm column of oil balances 8 cm of water: ρ(oil) = 8 × 1000 ÷ 10 = **800 kg/m³** (relative density 0.8). The **Hare's apparatus** (an inverted U-tube with two arms dipping into different liquids, with air sucked out) uses the same idea: \(h_{1}\rho_{1} = h_{2}\rho_{2}\).

## Applications of liquid pressure
- **Dams are built thicker at the bottom** than at the top, because the water pressure increases with depth.
- **Water supply/storage tanks** are placed on **high towers** or hilltops to give a large head (pressure) so water flows to taps in buildings; the higher the tank, the higher the pressure at the tap.
- **Divers** wear special suits and **submarines** have thick, strong hulls to withstand the great pressure at depth. Deep-sea fish burst when brought up quickly.
- The **blood pressure** in the feet is higher than in the head; a drip (infusion) bag is hung high above the patient.
- **Water spurts farther from holes lower down** a can of water (greater pressure at greater depth).
- **Siphon:** a tube that transfers liquid from a higher container to a lower one over a barrier: it works because of the difference in liquid pressure (and atmospheric pressure); the outlet must be **below** the surface of the liquid in the upper container.

## Transmission of pressure: Pascal's principle
- **Pascal's principle:** **pressure applied to an enclosed liquid (fluid) is transmitted equally (undiminished) to every part of the liquid and to the walls of the container**.
- This works because **liquids are (almost) incompressible**. (Gases are compressible, so air in hydraulic brakes makes them "spongy" and ineffective.)
- **The hydraulic press** (Bramah press): a small force F₁ on a **small piston** (area A₁) produces a pressure P = F₁ ÷ A₁, which is transmitted through the liquid to a **large piston** (area A₂), producing a large force **\(F_{2} = P \times A_{2}\)**:
  - **\(F_{1} \div A_{1} = F_{2} \div A_{2}\)** → **\(F_{2} = F_{1} \times (A_{2} \div A_{1})\)** (force multiplied by the ratio of areas);
  - for circular pistons: **\(F_{2} \div F_{1} = (R \div r)^{2} = (D \div d)^{2}\)**;
  - but the small piston must move a **much greater distance**: d₁A₁ = d₂A₂ (the volume of liquid moved is the same), so **work output ≤ work input** (no gain in work).
  - **Worked example:** a force of 50 N is applied to a small piston of area 0.01 m²; the large piston has an area of 0.5 m²: F₂ = 50 × 0.5 ÷ 0.01 = **2500 N**. If the small piston moves 10 cm, the large one moves 10 × 0.01 ÷ 0.5 = **0.2 cm**.
  - Example with diameters: small piston 2 cm, large piston 20 cm in diameter: ratio of areas = (20/2)² = **100**, so 100 N lifts **10 000 N**.
- **Applications of Pascal's principle:** **hydraulic press** (pressing cotton bales, shaping metal, extracting oil from seeds), **hydraulic jack** (lifting cars), **hydraulic brakes** of cars (pressing the brake pedal pushes a small master piston; the pressure is transmitted through brake fluid to larger pistons at all four wheels, so the brakes act **equally** on all the wheels), **hydraulic lifts** in garages, **excavators, bulldozers and tipper lorries**, barber's and dentist's chairs, aircraft landing gear and control surfaces.

## Common traps
- **\(P = h\rho g\)** uses the **depth below the surface**, in metres, and density in kg/m³.
- **Total pressure = atmospheric + hρg.**
- **Pressure doesn't depend on the shape or area of the container**, only on the depth and density.
- **Same horizontal level, same pressure** (in one continuous liquid at rest).
- **U-tube with two liquids: \(h_{1}\rho_{1} = h_{2}\rho_{2}\).**
- **Pascal: pressure is transmitted equally** in an enclosed liquid; **\(F_{1}/A_{1} = F_{2}/A_{2}\)**; for diameters, square the ratio.
- **A hydraulic press multiplies force, not work** (the small piston moves farther).
- **Air in brake fluid spoils hydraulic brakes** (gases are compressible).
- **Dams are thicker at the base**, because pressure increases with depth.

## Quick revision
- Properties of liquid pressure; the hydrostatic paradox.
- P = hρg (derivation); total pressure; examples (tank, diver, dam).
- Comparing densities in a U-tube or Hare's apparatus: \(h_{1}\rho_{1} = h_{2}\rho_{2}\).
- Applications: dams, water towers, divers, submarines, siphons.
- Pascal's principle; hydraulic press F₁/A₁ = F₂/A₂; jacks, brakes, lifts.

=== Easy ways to remember ===
## In one minute
- **Deeper and denser = more pressure: \(P = h\rho g\).**
- **Shape of the container doesn't matter**, only depth.
- **Pascal: squeeze an enclosed liquid and the pressure spreads everywhere equally** → hydraulic press: \(F_{1}/A_{1} = F_{2}/A_{2}\).

=== Step: Pressure in liquids ===
## Liquid pressure 🧠 "Deeper, Denser, Downward-heavier: same in all directions"
- Increases with **depth**, acts **equally in all directions**, **same at the same level**.
- Depends on **density**, **not** on the shape or width of the vessel.
- A liquid finds its own level; water spurts farther from lower holes.
- **Dams are thicker at the bottom.**

=== Step: Using P = ρgh ===
## P = ρgh 🧠 "Every 10 m of water adds one atmosphere"
- **\(P = h\rho g\)**: 5 m of water → **5 × 10⁴ Pa**.
- **Total = atmospheric + hρg**: 1.5 × 10⁵ Pa.
- Diver at 20 m in sea water → about **3 atm** total.
- **U-tube:** \(h_{1}\rho_{1} = h_{2}\rho_{2}\): 10 cm oil vs 8 cm water → oil **800 kg/m³**.

=== Step: Pascal's principle ===
## Hydraulics 🧠 "Small piston, Small force; Big piston, Big force"
- Pressure on an enclosed liquid is passed on **equally everywhere** (liquids don't compress).
- **\(F_{1}/A_{1} = F_{2}/A_{2}\)**: 50 N on 0.01 m² → **2500 N** on 0.5 m².
- Diameters 2 cm and 20 cm → **100 ×** the force (square the ratio).
- Uses: **hydraulic press, jack, car brakes, lifts, excavators**; air in the fluid spoils brakes.

## Quick summary
- Properties of pressure in liquids.
- P = hρg and total pressure.
- Comparing densities; applications.
- Pascal's principle and hydraulic machines.

## Quick revision: memory hooks
- 🧠 **"Pressure = Height × Rho × g": "Hello Rho-g."**
- 🧠 **"Depth and density only; shape doesn't matter."**
- 🧠 **"One foot, most pressure."**
- 🧠 **"Pascal Passes it on equally."**
- 🧠 **"Small push on small piston, big force on big piston" (F ∝ area ∝ d²).**
- 🧠 **"Ten metres of water ≈ one atmosphere."**

## Quick revision: relationships
- **\(P = F/A\); \(P = h\rho g\); total P = P_atm + hρg; \(\rho_{1}h_{1} = \rho_{2}h_{2}\); \(F_{1}/A_{1} = F_{2}/A_{2}\).**
"""

N['Liquids at rest'] = r"""
## Density and relative density
- **Density (ρ)** = **mass ÷ volume**: **\(\rho = m \div V\)**; unit **kg/m³** (or g/cm³; **1 g/cm³ = 1000 kg/m³**). Water: **1000 kg/m³ (1 g/cm³)**; mercury: 13 600 kg/m³; ice: about 920 kg/m³; aluminium 2700; iron 7900; cork 250.
- **Determining density:**
  - **regular solid:** find its mass with a balance; calculate its volume from its dimensions (cube l³, cuboid l × b × h, cylinder πr²h, sphere ⁴⁄₃πr³);
  - **irregular solid** (e.g. a stone): mass by a balance; volume by **displacement** in a measuring cylinder (final reading − initial reading) or with a **eureka (displacement/overflow) can**;
  - **liquid:** find the mass of an empty beaker (or density bottle), then with a known volume of the liquid (from a measuring cylinder or pipette); mass of liquid ÷ volume;
  - **floating solid (cork):** use a **sinker** to hold it under water and measure the extra volume.
  - Example: a stone of mass 75 g raises the water in a measuring cylinder from 50 cm³ to 80 cm³: ρ = 75 ÷ 30 = **2.5 g/cm³ = 2500 kg/m³**.
- **Relative density (R.D.)** (specific gravity) = **density of the substance ÷ density of water** = mass of the substance ÷ mass of an **equal volume of water**; **no unit**. E.g. R.D. of mercury = 13.6; R.D. of ice = 0.92.
  - **Density bottle method (liquid):** a **density (specific gravity) bottle** holds a fixed volume. Weigh it empty (m₁), full of the liquid (m₂) and full of water (m₃): **\(\text{R.D.} = (m_{2} - m_{1}) \div (m_{3} - m_{1})\)**. Example: empty 20 g, full of oil 60 g, full of water 70 g: R.D. = 40 ÷ 50 = **0.8**.
  - **R.D. by Archimedes' principle (solid that sinks):** **R.D. = weight in air ÷ loss of weight (upthrust) in water** = W₁ ÷ (W₁ − W₂).
  - **R.D. of a liquid by Archimedes:** **R.D. = loss of weight in the liquid ÷ loss of weight in water** (using the same solid).
- **Mixtures:** density of a mixture = total mass ÷ total volume (e.g. mixing 100 cm³ of a liquid of density 0.8 g/cm³ with 200 cm³ of water: (80 + 200) ÷ 300 = **0.93 g/cm³**).

## Upthrust and Archimedes' principle
- **Upthrust** is the **upward force exerted by a fluid on a body partly or completely immersed** in it. It makes bodies seem **lighter** in water (apparent loss of weight). It arises because the **pressure at the bottom** of the body (deeper) is **greater** than at the top.
- **Archimedes' principle:** **when a body is wholly or partially immersed in a fluid, it experiences an upthrust (apparent loss of weight) equal to the weight of the fluid displaced**.
  - **Upthrust U = weight in air − apparent weight in fluid = weight of fluid displaced = V ρ(fluid) g** (V = volume immersed).
- **Worked examples:**
  - a stone weighs 2.5 N in air and 1.5 N in water: upthrust = **1.0 N** (= weight of water displaced); volume of the stone = 1.0 ÷ (1000 × 10) = **1 × 10⁻⁴ m³ (100 cm³)**; **\(\text{R.D.} = 2.5 \div 1.0 = 2.5\)**;
  - the same stone weighs 1.7 N in a liquid: loss in liquid = 0.8 N; R.D. of the liquid = 0.8 ÷ 1.0 = **0.8**;
  - a metal block of volume 50 cm³ (5 × 10⁻⁵ m³) fully immersed in water: upthrust = 5 × 10⁻⁵ × 1000 × 10 = **0.5 N**.
- **The upthrust depends on the volume immersed and the density of the fluid**, not on the material of the body (a cubic decimetre of iron and of wood, both fully immersed, get the same upthrust).

## The law (principle) of flotation
- **Law of flotation:** **a floating body displaces its own weight of the fluid in which it floats**: for a floating body, **upthrust = weight of the body = weight of fluid displaced**.
- **A body floats** when its **density is less than** (or equal to) that of the fluid; it **sinks** when its density is greater (its weight is greater than the maximum upthrust). A body whose density equals that of the fluid floats fully submerged anywhere in it.
- **Fraction submerged** of a floating body = **density of the body ÷ density of the fluid**:
  - ice (920 kg/m³) in water floats with about **92% (≈ 9/10) submerged**, which is why only "the tip of the iceberg" shows;
  - a block of wood of density 600 kg/m³ floats in water with **0.6 (60%)** of its volume submerged;
  - in a denser liquid (salt water), a body floats **higher** (less is submerged).
- **Worked example:** a block of volume 0.02 m³ floats with 0.015 m³ under water: weight = upthrust = 0.015 × 1000 × 10 = **150 N**; density = 0.015/0.02 × 1000 = **750 kg/m³**.

## Applications of Archimedes' principle and flotation
- **Ships:** a steel ship floats because its **hollow shape** displaces a **large volume of water** whose weight equals the ship's weight (its average density, including the air inside, is less than that of water). A ship sinks **lower in fresh water** than in sea water (fresh water is less dense; it must displace a larger volume); it rises when it sails into the sea. **Plimsoll lines (load lines)** painted on the side show the safe loading levels for different waters and seasons.
- **Submarines:** have **ballast tanks**: they **sink** by letting **water into** the tanks (increasing the weight/average density) and **rise** by **blowing the water out** with compressed air.
- **Hydrometer:** an instrument for measuring the **density/relative density of liquids** directly. It is a sealed glass tube with a **weighted bulb** (lead shot or mercury, to keep it upright and stable) and a **narrow stem** with a scale. It floats **higher** in denser liquids and **lower** in less dense ones, so its scale **increases downward** (smaller readings at the top). A **narrow stem** makes it **more sensitive** (a larger change in level for a small change in density). **Uses:** testing **milk** (lactometer: watered-down milk is less dense), the **acid in car batteries** (state of charge), **alcohol** in beer and wine, and urine in hospitals.
- **Balloons and airships:** filled with **helium or hot air** (less dense than the surrounding air); they rise when the upthrust from the air exceeds their total weight; a balloon rises until the upthrust equals its weight (the air gets thinner with height).
- **Swimming:** the human body is nearly the same density as water; it floats more easily in the sea and very easily in the Dead Sea (very salty). **Life jackets** (air or foam) increase the volume, reducing the average density.
- **Fish** use a **swim bladder** (gas-filled) to change their average density and move up or down.
- **Floating of an egg:** an egg sinks in fresh water and floats in salty water; a **bad egg** floats in fresh water (gas inside).

## Common traps
- **\(\rho = m/V\); 1 g/cm³ = 1000 kg/m³; R.D. has no unit.**
- **Upthrust = weight in air − weight in fluid = weight of fluid displaced** (Archimedes).
- **R.D. of a solid = weight in air ÷ loss of weight in water.** R.D. of a liquid = loss in liquid ÷ loss in water.
- **Floating: upthrust = weight of the body** (law of flotation).
- **Fraction submerged = ρ(body) ÷ ρ(liquid).**
- **Ships sink deeper in fresh water** (less dense) than in sea water.
- **Hydrometer: floats higher in denser liquids; scale reads upward-small, downward-large; narrow stem = sensitive.**
- **Submarines: water in → sink; water out → rise.**

## Quick revision
- Density and its determination; relative density; density bottle method; mixtures.
- Upthrust and Archimedes' principle; calculations of volume and R.D.
- Law of flotation; conditions for floating; fraction submerged.
- Applications: ships (Plimsoll line, fresh vs sea water), submarines, hydrometers, balloons, life jackets, fish.

=== Easy ways to remember ===
## In one minute
- **Archimedes: upthrust = weight of fluid pushed aside.**
- **Floating: the body displaces its own weight.**
- **Less dense than the liquid → floats; denser → sinks.**

=== Step: Density and relative density ===
## Density 🧠 "Mass over Volume; RD = compared with water"
- **\(\rho = m/V\)**: 75 g stone, 30 cm³ displaced → **2.5 g/cm³ = 2500 kg/m³**.
- **R.D. = ρ(substance) ÷ ρ(water)**, no unit; mercury 13.6.
- **Density bottle:** \(\text{R.D.} = (m_{2} - m_{1}) \div (m_{3} - m_{1})\): 40 ÷ 50 → **0.8**.
- Irregular solids: **displacement** or eureka can.
- **Key points:** density = mass ÷ volume (kg/m³; 1 g/cm³ = 1000 kg/m³). RD = density ÷ density of water, with no unit.
- ⚡ 45 N in air, 15 N in water → RD = **1.5**. ⚡ Density bottle: kerosene 9.6 g, water 12 g → **0.8**.
- ⚡ Mixing 2 m³ at 1000 and 3 m³ at 8000 kg/m³ → **5200 kg/m³**.
- **Watch out:** heating or frying changes the volume, not the mass.

=== Step: Archimedes' principle ===
## Upthrust 🧠 "Lost weight = Weight of fluid displaced"
- **Upthrust = weight in air − weight in fluid = Vρg** (fluid).
- 2.5 N in air, 1.5 N in water → upthrust **1 N**, volume **100 cm³**, **R.D. 2.5**.
- **R.D. of a liquid = loss in liquid ÷ loss in water**: 0.8 ÷ 1.0 → **0.8**.
- Upthrust depends on the **volume immersed and the fluid's density**.
- **Key points:** a body in a fluid feels an upthrust equal to the weight of the fluid it displaces.
- ⚡ 50 cm³ fully in water → upthrust **0.5 N**. ⚡ 96 N in air, 32 N in water → volume **6.4 × 10⁻³ m³**.
- ⚡ RD 5, 60 N in air → **48 N** in water.
- **Watch out:** with half the body immersed, only half the volume pushes water aside.

=== Step: Floating ===
## Flotation 🧠 "A floater displaces its own weight"
- Floating: **upthrust = weight of the body**.
- Floats if **ρ(body) < ρ(fluid)**; sinks if denser.
- **Fraction under = ρ(body) ÷ ρ(liquid)**: ice → **0.92**; wood 600 → **0.6**.
- Floats **higher** in denser liquids (salt water).
- **Key points:** a floating body's weight = the upthrust = the weight of fluid displaced. Fraction under = ρ_body/ρ_liquid.
- ⚡ 0.5 under in water, 0.4 under in oil → oil **1250 kg/m³**.
- ⚡ 2 kg body of 500 cm³ just floats when fully under → liquid **4000 kg/m³**.
- **Watch out:** the upthrust on a floating body is the same in every liquid it floats in (it always equals the weight); only the depth changes.

=== Step: Ships, submarines and hydrometers ===
## Applications 🧠 "Hollow ships, Ballast subs, Bulb hydrometers"
- **Ships:** hollow shape displaces lots of water; sink **deeper in fresh water**; **Plimsoll line** marks safe loading.
- **Submarines:** **flood the tanks to sink, blow them out to rise**.
- **Hydrometer:** weighted bulb, narrow stem; floats **higher in denser liquids**; tests milk, battery acid, alcohol.
- Balloons (helium/hot air), life jackets, fish swim bladders.
- **Key points:** a ship floats because its hollow shape displaces a lot of water; it rides lower in fresh water. A submarine changes its weight with ballast tanks. A hydrometer floats deeper in less dense liquids, so its scale reads **smaller values higher up**.
- ⚡ WAEC 2000: 20 g hydrometer, 0.54 cm² stem, 25 cm under → ρ ≈ **1.48 g/cm³**.
- **Watch out:** the hydrometer's bulb of lead keeps it upright; a narrow stem makes it more sensitive.

## Quick summary
- Density and relative density.
- Upthrust and Archimedes' principle.
- The law of flotation.
- Ships, submarines, hydrometers and balloons.

## Quick revision: memory hooks
- 🧠 **"Mass over Volume; water is one (g/cm³)."**
- 🧠 **"RD = Air ÷ Loss"** (weight in air ÷ loss of weight in water); no unit.
- 🧠 **"Lost weight = Weight of the liquid pushed aside"** (Archimedes).
- 🧠 **"A floater displaces its own weight."**
- 🧠 **"Fraction under = body's density ÷ liquid's density."**
- 🧠 **"Thin liquid, sink deeper":** a ship rides lower in fresh water than in sea water.
- 🧠 **"Total over total"** for the density of a mixture.

## Quick revision: relationships
- **\(\rho = m/V\); RD = ρ/ρ_water = W_air/(W_air − W_water).**
- **Upthrust U = Vρg; apparent weight = W − U.**
- **Floating: weight = upthrust; V_sub/V = ρ_body/ρ_liquid.**
"""
