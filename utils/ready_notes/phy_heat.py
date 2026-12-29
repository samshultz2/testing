"""Physics notes: temperature, heat, change of state, expansion, gas laws."""

N = {}

N['Temperature and its measurement'] = r"""
## Temperature and heat
- **Temperature** is the **degree of hotness or coldness** of a body. It tells the **direction in which heat flows**: heat flows from a body at a **higher temperature** to one at a **lower temperature** until they reach the **same temperature (thermal equilibrium)**. In kinetic theory, temperature is a measure of the **average kinetic energy of the molecules**.
- **Heat** is a **form of energy** that is transferred because of a temperature difference; unit the **joule**. Heat and temperature are different: a bath of warm water contains more heat energy than a red-hot pin, though the pin's temperature is higher.

| Heat | Temperature |
|---|---|
| A form of energy | Degree of hotness or coldness |
| Unit: joule (J) | Unit: kelvin (K) or °C |
| Measured with a calorimeter (by calculation) | Measured with a thermometer |
| Depends on mass, material and temperature | Independent of mass |
| Total KE of the molecules (internal energy) | Average KE of the molecules |

## Thermometric properties
- A **thermometric property** is a **physical property that changes continuously and uniformly (measurably) with temperature**, so it can be used to measure temperature. Examples and the thermometers that use them:

| Thermometric property | Thermometer |
|---|---|
| **Expansion (volume) of a liquid** (mercury, alcohol) | Liquid-in-glass thermometer |
| **Pressure of a gas at constant volume** | Constant-volume gas thermometer |
| **Electrical resistance of a metal wire** (platinum) | Platinum resistance thermometer |
| **E.m.f. (voltage) at the junction of two different metals** | Thermocouple (thermoelectric thermometer) |
| **Expansion of a solid** (bimetallic strip) | Bimetallic thermometer/thermostat |
| **Colour/intensity of radiation** from a hot body | Pyrometer (optical/radiation) |
| Volume of a gas at constant pressure | Constant-pressure gas thermometer |

- **Qualities of a good thermometric substance/property:** it varies **uniformly (linearly)** with temperature, **considerably (measurably)** for a small change in temperature, over a **wide range** of temperatures, and reproducibly.

## Calibration of thermometers: temperature scales
- To make a **temperature scale**, a thermometer is marked at two **fixed points**:
  - **lower fixed point (ice point)**: the temperature of **pure melting ice** at standard atmospheric pressure: **0 °C (273 K)**; found by placing the thermometer in melting ice;
  - **upper fixed point (steam point)**: the temperature of **steam above pure boiling water** at standard atmospheric pressure (760 mmHg): **100 °C (373 K)**; the bulb is placed in the **steam**, not in the water (dissolved impurities raise the boiling point of water but not the temperature of the steam), using a hypsometer.
  - The distance between the fixed points (the **fundamental interval**) is divided into **100 equal parts (degrees)** on the Celsius scale.
- **Temperature on any scale (unmarked or using a property X):** **θ = (X_θ − X₀) ÷ (X₁₀₀ − X₀) × 100 °C**, where X₀ and X₁₀₀ are the values of the property at the ice and steam points.
  - **Example (length of a liquid column):** the mercury thread is 4 cm at the ice point and 24 cm at the steam point; at room temperature it is 10 cm: θ = (10 − 4) ÷ (24 − 4) × 100 = **30 °C**.
  - **Example (resistance):** a platinum wire has R₀ = 50 Ω at 0 °C and R₁₀₀ = 70 Ω at 100 °C; in a liquid it is 58 Ω: θ = 8 ÷ 20 × 100 = **40 °C**.
  - **Wrongly marked thermometer:** a faulty thermometer reads 5° in melting ice and 95° in steam; when it reads 50°, the true temperature = (50 − 5) ÷ (95 − 5) × 100 = **50 °C**; when it reads 23°, the true temperature = 18 ÷ 90 × 100 = **20 °C**.

## Temperature scales and conversion
- **Celsius (centigrade) scale:** ice point 0 °C, steam point 100 °C.
- **Kelvin (absolute, thermodynamic) scale** (the **SI** scale): **absolute zero = 0 K = −273 °C** (−273.15 °C), the lowest possible temperature (where molecular motion is minimal); ice point 273 K; steam point 373 K. A **change of 1 K = a change of 1 °C**. There are no negative kelvin temperatures, and no degree sign: write "300 K".
  - **T (K) = θ (°C) + 273**; θ (°C) = T − 273.
  - Examples: 27 °C = **300 K**; 100 °C = 373 K; −73 °C = **200 K**; 400 K = **127 °C**.
- **Fahrenheit scale:** ice point **32 °F**, steam point **212 °F** (180 divisions).
  - **\(F = (9/5)C + 32\)**; **\(C = (5/9)(F - 32)\)**; or (C ÷ 100) = (F − 32) ÷ 180.
  - Examples: **37 °C** (normal body temperature) = 9/5 × 37 + 32 = **98.6 °F**; **50 °F** = 5/9 × 18 = **10 °C**; **−40 °C = −40 °F** (the two scales agree at −40).

## Types of thermometers
- **Liquid-in-glass thermometer** (mercury or alcohol): a thin-walled **bulb** (quick to respond), a **fine (narrow) capillary bore** (high sensitivity: a large movement for a small temperature change), and a **thick glass stem** acting as a magnifying lens.
  - **Mercury**: is **opaque** (easy to see), **does not wet glass**, expands **uniformly**, is a **good conductor** of heat (responds quickly), and has a **wide range** (freezes at **−39 °C**, boils at **357 °C**); but it is expensive and poisonous.
  - **Alcohol**: **freezes at −115 °C** (used in very cold regions/polar thermometers), expands about **six times more** than mercury (more sensitive), cheap; but it **boils at 78 °C** (cannot measure high temperatures), **wets glass**, needs colouring, and doesn't expand as uniformly.
  - **Water is not used**: it wets glass, is transparent, freezes at 0 °C, has a small expansion and **expands irregularly (anomalously) between 0 °C and 4 °C**.
- **Clinical thermometer:** measures **human body temperature**; range about **35 °C to 42 °C** (normal **37 °C**); has a **constriction (kink)** in the bore near the bulb that **prevents the mercury from flowing back** when the thermometer is removed from the body, so the maximum reading can be read; it is reset by shaking. Very fine bore (sensitive); must **not be sterilised in boiling water** (it would burst). Digital clinical thermometers and infrared forehead thermometers are now common.
- **Six's maximum and minimum thermometer:** records the **highest and lowest temperatures of the day** (used in weather stations); it has **alcohol** (which expands and contracts) pushing a **thread of mercury**, which moves two **steel indices**; the indices are reset with a **magnet**.
- **Constant-volume gas thermometer:** uses the pressure of a fixed mass of gas (hydrogen, helium) at constant volume; **very accurate**, wide range; used as the **standard** to calibrate other thermometers; bulky and slow.
- **Platinum resistance thermometer:** accurate over a wide range (−200 °C to 1200 °C); slow to respond; uses a Wheatstone bridge.
- **Thermocouple:** two different metal wires (e.g. **copper and iron**) joined at two junctions; a temperature difference between the junctions produces an **e.m.f.** read on a millivoltmeter. It is **small**, has a **small heat capacity** (responds **quickly**), a **wide range** (high temperatures, e.g. furnaces, up to about 1500 °C), and can measure rapidly varying temperatures and the temperature at a point.
- **Bimetallic thermometer:** a coiled bimetallic strip (two metals that expand differently) uncoils with temperature and moves a pointer; used in thermostats, oven and car thermometers.
- **Pyrometer:** measures **very high temperatures** (furnaces, molten metals, the sun) from the **radiation** emitted, without touching the hot body.

## Common traps
- **Heat is energy (joules); temperature is the degree of hotness (K or °C).**
- **Thermometric properties:** liquid expansion, gas pressure, resistance, thermo-e.m.f.
- **Upper fixed point = steam above boiling water** (not the water) at standard pressure.
- **\(\theta = (X - X_{0}) \div (X_{100} - X_{0}) \times 100\).**
- **K = °C + 273**; 0 K = −273 °C; a 1 K change = a 1 °C change.
- **F = 9/5 C + 32**; 37 °C = 98.6 °F; −40 °C = −40 °F.
- **Alcohol for very low temperatures (freezes at −115 °C); mercury for higher ones (boils at 357 °C).**
- **Clinical thermometer: constriction holds the reading; range 35–42 °C.**
- **Thermocouple: rapidly changing and very high temperatures.**

## Quick revision
- Temperature vs heat (table); thermal equilibrium.
- Thermometric properties and thermometers (table); qualities of a good property.
- Fixed points and calibration; temperature from any property; faulty thermometers.
- Celsius, Kelvin (absolute zero) and Fahrenheit; conversions.
- Liquid-in-glass (mercury vs alcohol), clinical, Six's, gas, resistance, thermocouple, bimetallic, pyrometer.

=== Easy ways to remember ===
## In one minute
- **Temperature says which way heat flows** (hot → cold).
- **Ice point 0 °C (273 K); steam point 100 °C (373 K); K = °C + 273.**
- **Any thermometer: \(\theta = (X - X_{0})/(X_{100} - X_{0}) \times 100\).**

=== Step: Heat vs temperature ===
## Two ideas 🧠 "Heat is How much energy; Temperature is How hot"
- **Heat:** energy, **joules**, total molecular KE, depends on mass.
- **Temperature:** degree of hotness, **K or °C**, average molecular KE.
- Heat flows **hot → cold** until **thermal equilibrium**.
- Thermometric properties: **liquid expansion, gas pressure, resistance, thermocouple e.m.f.**

=== Step: Fixed points and scales ===
## Scales 🧠 "0-100 Celsius, 273-373 Kelvin, 32-212 Fahrenheit"
- Ice point (melting ice) and steam point (**steam**, standard pressure).
- **\(\theta = (X - X_{0}) \div (X_{100} - X_{0}) \times 100\)**: 4, 24 and 10 cm → **30 °C**.
- **K = °C + 273**: 27 °C = **300 K**; absolute zero **−273 °C**.
- **F = 9C/5 + 32**: 37 °C = **98.6 °F**; equal at **−40**.
- **Formula:** \(\theta = (X - X_{0})/(X_{100} - X_{0}) \times 100\).
- ⚡ JAMB 1997: Thread 25 mm at 0 °C, 225 mm at 100 °C, 175 mm now → **75 °C**.
- ⚡ Resistance 3.0 Ω, 8.0 Ω, now 6.0 Ω → **60 °C**.
- **Watch out:** a temperature **rise** of 120 °C is a rise of 120 K, not 393 K.

=== Step: Kinds of thermometer ===
## Thermometers 🧠 "Mercury for heat, Alcohol for Arctic cold, Kink in the Clinical"
- **Mercury:** opaque, doesn't wet glass, −39 to 357 °C. **Alcohol:** down to **−115 °C**, boils at 78 °C.
- **Clinical:** 35–42 °C, **constriction** holds the reading; don't boil it.
- **Six's:** daily max and min (steel indices, reset by a magnet).
- **Thermocouple:** quick, very high temperatures; **gas thermometer:** the accurate standard; **pyrometer:** furnaces.
- **Key points:** each thermometer uses a property that changes steadily with temperature: liquid expansion, resistance, thermo-e.m.f., gas pressure.
- Clinical: constriction + short range. Thermocouple: fast, for small or very hot spots. Thermistor: semiconductor, resistance falls on heating.
- **Watch out:** water is never used as a thermometric liquid.

## Quick summary
- Heat vs temperature.
- Thermometric properties.
- Fixed points, calibration, scales and conversions.
- Types of thermometers and their uses.

## Quick revision: memory hooks
- 🧠 **"Heat is How much (joules); Temperature is How hot (kelvin)."**
- 🧠 **"Add 273, and a change in °C is the same change in K."**
- 🧠 **"Part over whole times 100":** θ = (X − X₀)/(X₁₀₀ − X₀) × 100 for every thermometer.
- 🧠 **"Clinical has a kink"** (the constriction) and a short range.
- 🧠 **"Thermocouple = two metals, one e.m.f."**
- 🧠 **"Thermistor: hotter = lower resistance."**
- 🧠 **"Same temperature, no flow"** (thermal equilibrium).

## Quick revision: relationships
- **T(K) = θ(°C) + 273; °F = 1.8θ + 32.**
- **θ = (X_θ − X₀)/(X₁₀₀ − X₀) × 100.**
"""

N['Quantity of heat'] = r"""
## Heat as a form of energy
- **Heat** is a form of **energy** transferred from a hotter to a colder body because of a temperature difference; its SI unit is the **joule (J)** (old unit: the calorie, **1 cal = 4.2 J**).
- **Evidence that heat is energy:** rubbing the hands makes them warm (mechanical work → heat); boring cannons made them hot (Count Rumford); a falling body heats up on impact; **Joule's experiments** showed a fixed amount of work always produces the same amount of heat; heat can be converted into work (steam engines, car engines).
- The **internal energy** of a body is the total KE and PE of its molecules; heating increases it.

## Heat capacity and specific heat capacity
- **Heat capacity (C)** of a body is the **quantity of heat required to raise the temperature of the whole body by 1 K (1 °C)**: **\(C = Q \div \Delta \theta\)**; unit **J/K (J K⁻¹)**. It depends on the **mass and the material**.
- **Specific heat capacity (c)** of a substance is the **quantity of heat required to raise the temperature of a unit mass (1 kg) of the substance by 1 K (1 °C)**: **\(c = Q \div (m\Delta \theta )\)**; unit **J/(kg K)** (J kg⁻¹ K⁻¹). It is a property of the **material**.
  - **Heat capacity = mass × specific heat capacity: \(C = mc\).**
- **The key equation: \(Q = mc\Delta \theta\)** (quantity of heat = mass × specific heat capacity × temperature change).
- **Typical values:** **water 4200 J/(kg K)** (very high); ice 2100; aluminium 900; glass 670; iron 460; copper 400; mercury 140; lead 130.
- **Worked examples:**
  - heat needed to raise 2 kg of water from 20 °C to 70 °C: Q = 2 × 4200 × 50 = **420 000 J (420 kJ)**;
  - 500 g of copper (c = 400) is heated from 30 °C to 130 °C: Q = 0.5 × 400 × 100 = **20 000 J**;
  - a block absorbs 9000 J and its temperature rises by 20 K; its mass is 0.5 kg: c = 9000 ÷ (0.5 × 20) = **900 J/(kg K)** (aluminium); heat capacity C = 9000 ÷ 20 = **450 J/K**.
- **Consequences of water's high specific heat capacity:**
  - water is used as a **coolant** in car radiators and engines and in power stations (it absorbs a lot of heat with a small rise in temperature);
  - **hot-water bottles** and central-heating radiators (water stores a lot of heat and gives it out slowly);
  - **land and sea breezes**: the land heats up and cools down faster than the sea;
  - **coastal areas have a milder (moderate) climate** than inland areas; the sea warms and cools slowly;
  - the human body (mostly water) resists sudden temperature changes.
- **Low specific heat capacity** materials (metals) heat up quickly, so cooking pots are made of metals (copper, aluminium) with handles of poor conductors.

## Determining specific heat capacity: the method of mixtures
- **Principle (heat balance):** when hot and cold bodies are mixed (with no heat lost to the surroundings), **heat lost by the hot body = heat gained by the cold body (and the container)**: the final common temperature is reached.
- **Calorimeter:** a container (usually **copper**, polished, in a jacket with insulation such as cotton wool or felt, with a lid and a stirrer) used to measure heat; copper is used because it is a good conductor (quick to reach equilibrium) and has a low specific heat capacity.
- **Finding c of a solid (e.g. a metal block):** heat the metal of mass m₁ to a high temperature θ₁ (in boiling water, 100 °C); transfer it quickly into water of mass m₂ in a calorimeter of mass m₃ at θ₂; stir and note the final temperature θ.
  - **m₁c₁(θ₁ − θ) = m₂c_w(θ − θ₂) + m₃c_c(θ − θ₂)**.
- **Worked examples:**
  - 0.2 kg of a metal at 100 °C is dropped into 0.5 kg of water at 20 °C (ignore the calorimeter); the final temperature is 24 °C: 0.2 × c × 76 = 0.5 × 4200 × 4 → c = 8400 ÷ 15.2 ≈ **553 J/(kg K)**;
  - mixing 2 kg of water at 80 °C with 3 kg of water at 20 °C: \(2(80 - \theta ) = 3(\theta - 20)\) → \(160 - 2\theta = 3\theta - 60\) → **θ = 44 °C**;
  - a 100 g copper calorimeter (c = 400) holds 200 g of water at 25 °C; 50 g of a metal at 100 °C gives a final temperature of 30 °C: heat gained = 0.2 × 4200 × 5 + 0.1 × 400 × 5 = 4200 + 200 = 4400 J = 0.05 × c × 70 → **c ≈ 1257 J/(kg K)**.
- **Sources of error and precautions:** heat lost to the surroundings (use a lagged calorimeter with a lid; transfer the hot solid quickly; start below room temperature and end above it so gains and losses cancel); stir well; read the thermometer carefully.

## Determining specific heat capacity: the electrical method
- An **electric heater** (immersion heater) of known power supplies heat to a known mass of the substance (a metal block with holes for the heater and thermometer, or a liquid in a calorimeter). The **electrical energy supplied = heat gained**:
  - **\(E = IVt = Pt = mc\Delta \theta\)** (I = current, V = voltage, t = time in seconds, P = power).
  - **\(c = IVt \div (m\Delta \theta )\)**.
- **Worked example:** a 50 W heater warms a 1 kg aluminium block from 20 °C to 31 °C in 200 s: c = 50 × 200 ÷ (1 × 11) = **909 J/(kg K)**. A 2 kW kettle heats 1.5 kg of water from 20 °C to 100 °C: time = 1.5 × 4200 × 80 ÷ 2000 = **252 s** (about 4 minutes, if no heat is lost).
- **Continuous-flow method** (Callendar and Barnes) for liquids: the liquid flows steadily past a heater; the temperature rise is measured; it eliminates the heat capacity of the apparatus.
- **Energy conversion example:** water falling down a 100 m waterfall: if all its PE becomes heat, mgh = mcΔθ → Δθ = gh ÷ c = 10 × 100 ÷ 4200 ≈ **0.24 °C**.

## Newton's law of cooling
- **Newton's law of cooling:** **the rate of loss of heat of a body is directly proportional to the excess temperature of the body over that of its surroundings** (for small temperature differences, and cooling by natural convection): **rate of cooling ∝ (θ − θ_s)**.
- A **cooling curve** (temperature against time) falls **steeply at first** (large excess temperature, fast cooling) and then **more slowly** as it approaches room temperature (an exponential decay).
- **Applications:** comparing the specific heat capacities of two liquids by cooling equal volumes in identical containers from the same temperature: **\((m_{1}c_{1} + C) \div t_{1} = (m_{2}c_{2} + C) \div t_{2}\)** (the rate of heat loss is the same for the same excess temperature and the same surface). Also: **cooling corrections** in calorimetry; a hot drink cools faster when it is very hot; forensic estimation of the time of death.
- **Factors affecting the rate of cooling:** the excess temperature; the surface area (large area cools faster); the nature of the surface (dull black radiates faster than shiny white); the material and mass (heat capacity); draughts (forced convection) and lagging.

## Common traps
- **\(Q = mc\Delta \theta\)**: use mass in **kg** and the temperature **change**; c of water = **4200 J/(kg K)**.
- **Heat capacity C = mc (J/K) is for the whole body; specific heat capacity c (J/(kg K)) is per kg.**
- **Heat lost by hot = heat gained by cold** (including the calorimeter).
- **Electrical method: \(IVt = mc\Delta \theta\)** (time in seconds).
- **Water's high c**: coolant, hot-water bottles, mild coastal climates, sea breezes.
- **Newton's law of cooling: rate ∝ excess temperature over the surroundings.**
- **1 cal = 4.2 J.**

## Quick revision
- Heat as energy; evidence; internal energy.
- Heat capacity C = Q/Δθ; specific heat capacity c = Q/(mΔθ); \(Q = mc\Delta \theta\); values; consequences of water's high c.
- Method of mixtures: heat lost = heat gained; calorimeter; calculations; errors.
- Electrical method: \(IVt = mc\Delta \theta\); continuous flow.
- Newton's law of cooling; cooling curves; applications; factors.

=== Easy ways to remember ===
## In one minute
- **Q = mcΔθ ("MCAT": mass × c × change in temperature).**
- **Heat lost = heat gained** when things mix.
- **Electrical heating: \(IVt = mc\Delta \theta\).**

=== Step: Heat capacity and specific heat capacity ===
## The two capacities 🧠 "C for the whole body, c for each kilogram"
- **\(C = Q/\Delta \theta\)** (J/K); **\(c = Q/(m\Delta \theta )\)** (J/(kg K)); **\(C = mc\)**.
- **\(Q = mc\Delta \theta\)**: 2 kg of water, 20 → 70 °C → **420 kJ**.
- Water **4200** (high), aluminium 900, copper 400.
- High c of water: **radiator coolant**, hot-water bottles, **mild coastal climate**.
- **Key points:** heat capacity C = mc (J/K) belongs to the whole body; specific heat capacity c (J/kg K) belongs to the material.
- ⚡ 0.5 kg of water, 20 → 80 °C → **126 kJ**. ⚡ 48 kJ for 53 K → C ≈ **906 J/K**.
- **Watch out:** change grams to kilograms when c is in J/kg K.

=== Step: Method of mixtures ===
## Mixtures 🧠 "Hot gives, cold takes, until they meet"
- **Heat lost by the hot body = heat gained by the cold body (+ calorimeter).**
- 2 kg at 80 °C + 3 kg at 20 °C → **44 °C**.
- Metal 0.2 kg at 100 °C into 0.5 kg of water at 20 °C → 24 °C → c ≈ **553**.
- Copper calorimeter, lagged, with a lid; transfer quickly; stir.
- **Method:** heat lost by the hot body = heat gained by the cold body (and the calorimeter).
- ⚡ 200 g at 90 °C + 100 g at 30 °C → **70 °C**.
- ⚡ JAMB 1982: 250 g of lead at 170 °C into 100 g of water at 0 °C, final 12 °C → **≈ 128 J/kg K**.
- **Watch out:** the temperature change for the hot body is (its start − the final), for the cold body (final − its start).

=== Step: Electrical method ===
## Electrical 🧠 "IVt = mcΔθ"
- Heater energy **\(IVt = Pt\)** = heat gained.
- 50 W, 200 s, 1 kg, +11 °C → c ≈ **909 J/(kg K)**.
- 2 kW kettle, 1.5 kg of water, 20 → 100 °C → **252 s**.
- Waterfall 100 m: Δθ = gh/c ≈ **0.24 °C**.
- **Formula:** IVt = mcΔθ (add the calorimeter's heat if it is given).
- ⚡ 400 W for 20 s into 400 g of copper (c = 400) → **50 K** rise.
- ⚡ A 50 m waterfall warms the water by gh/c ≈ **0.12 K**.
- **Watch out:** time must be in seconds.

=== Step: Newton's law of cooling ===
## Cooling 🧠 "The hotter it is, the faster it cools"
- **Rate of heat loss ∝ excess temperature over the surroundings.**
- Cooling curve: **steep at first, then flatter**.
- Faster with a **large area, dull black surface, draughts**; slower with lagging.
- Compare c of liquids by cooling equal volumes in identical cans.
- **Key points:** the rate of heat loss is proportional to the excess temperature over the surroundings; it holds for small excesses.
- **Watch out:** the body cools fastest at the start, when it is hottest.

## Quick summary
- Heat as energy.
- Heat capacity, specific heat capacity, Q = mcΔθ.
- Method of mixtures and the electrical method.
- Newton's law of cooling.

## Quick revision: memory hooks
- 🧠 **"Big C for the whole body, small c for each kilogram."**
- 🧠 **"Q = mcθ is 'M-CAT'":** mass × c × ΔT.
- 🧠 **"Hot gives, cold takes, the totals match."**
- 🧠 **"Low c, fast change":** a small specific heat capacity heats up and cools down quickly.
- 🧠 **"The waterfall forgets the mass":** \(\Delta \theta = gh/c\).
- 🧠 **"The hotter it is, the faster it cools"** (Newton's law of cooling).

## Quick revision: relationships
- **\(Q = mc\Delta \theta\); \(C = mc = Q/\Delta \theta\).**
- **Mixture: θ = (m₁θ₁ + m₂θ₂)/(m₁ + m₂) for the same liquid.**
- **\(Pt = IVt = I^{2}Rt = mc\Delta \theta\); \(mgh = mc\Delta \theta\).**
"""

N['Change of state'] = r"""
## Latent heat
- When a substance **changes state** (solid ↔ liquid ↔ gas), it absorbs or releases heat **without any change in temperature**. This heat is called **latent ("hidden") heat**. It is used to **break (or is released by forming) the bonds between molecules** and to do work against external pressure; it changes the **potential energy** of the molecules, not their kinetic energy (so the temperature stays constant).
- **Specific latent heat of fusion (l_f)** of a substance is the **quantity of heat required to change a unit mass (1 kg) of the substance from solid to liquid without a change in temperature** (at its melting point): **Q = ml_f**; unit **J/kg**. **Ice: 3.36 × 10⁵ J/kg** (336 kJ/kg).
- **Specific latent heat of vaporization (l_v)** is the **quantity of heat required to change a unit mass of a liquid to vapour without a change in temperature** (at its boiling point): **Q = ml_v**. **Water: 2.26 × 10⁶ J/kg** (2260 kJ/kg).
- The same quantities of heat are **given out** when the vapour condenses or the liquid freezes. This is why **steam at 100 °C causes more severe burns than boiling water at 100 °C**: steam gives out its large latent heat (2.26 × 10⁶ J/kg) when it condenses on the skin, in addition to the heat from the hot water formed.
- **l_v is much larger than l_f** (molecules are separated completely in vaporization and work is done pushing back the atmosphere).

## Heating curve and calculations
- **Heating curve** (temperature against time for ice heated steadily from −10 °C to steam):
  - **sloping part** (ice warming): Q = m c_ice Δθ;
  - **flat part at 0 °C** (**melting**: temperature constant): Q = ml_f;
  - **sloping part** (water warming from 0 °C to 100 °C): Q = m c_water Δθ;
  - **flat part at 100 °C** (**boiling**): Q = ml_v (longer, since l_v is larger);
  - sloping part (steam heating).
  - A **cooling curve** of a liquid (e.g. naphthalene or paraffin wax) shows a flat part at its freezing point.
- **Worked examples:**
  - heat to melt 2 kg of ice at 0 °C: Q = 2 × 3.36 × 10⁵ = **6.72 × 10⁵ J**;
  - heat to change 0.5 kg of ice at 0 °C into water at 30 °C: 0.5 × 336 000 + 0.5 × 4200 × 30 = 168 000 + 63 000 = **231 000 J**;
  - heat to change 100 g of water at 20 °C into steam at 100 °C: 0.1 × 4200 × 80 + 0.1 × 2.26 × 10⁶ = 33 600 + 226 000 = **259 600 J**;
  - **mixing ice with warm water:** 50 g of ice at 0 °C is added to 200 g of water at 40 °C; final temperature θ: heat gained by the ice (melting + warming) = heat lost by the water: \(0.05 \times 336 000 + 0.05 \times 4200 \times \theta = 0.2 \times 4200 \times (40 - \theta )\) → \(16 800 + 210\theta = 33 600 - 840\theta\) → 1050θ = 16 800 → **θ = 16 °C**;
  - **electrical method:** a 500 W heater boils off 0.1 kg of water in 480 s at 100 °C: l_v = Pt ÷ m = 500 × 480 ÷ 0.1 = **2.4 × 10⁶ J/kg** (a bit high because of heat losses).
  - **Determination of l_f of ice by mixtures:** add dried ice to warm water in a calorimeter; heat lost by the water and calorimeter = heat to melt the ice + heat to warm the melted ice water.

## Melting, evaporation and boiling
- **Melting (fusion):** solid → liquid at a fixed temperature, the **melting point** (for pure crystalline solids); **freezing (solidification)** is the reverse at the same temperature. Amorphous solids (wax, glass, butter) soften over a range.
- **Evaporation:** the change of a liquid into vapour **at the surface, at any temperature**. The more energetic (faster) molecules escape from the surface, so the **average KE of the remaining molecules falls**: **evaporation causes cooling**.
  - **Factors increasing the rate of evaporation:** **higher temperature**, **larger surface area**, **wind (draught) or moving air** over the surface (removing the vapour), **low humidity** (dry air), **lower pressure** above the liquid, and the **nature of the liquid** (volatile liquids like ether, alcohol and petrol evaporate quickly).
  - **Cooling by evaporation:** sweating cools the body; a wet cloth around a water pot or **clay (earthenware) pots** keep water cool; spirit or ether on the skin feels cold; dogs pant; **refrigerators** (a volatile refrigerant evaporates inside the cooling coils, absorbing latent heat); fanning the face.

| Evaporation | Boiling |
|---|---|
| Takes place at **any temperature** | Takes place at a **fixed temperature** (the boiling point) |
| Occurs only at the **surface** | Occurs **throughout the liquid** (bubbles form) |
| Quiet, no bubbles | Bubbles of vapour form and burst |
| Causes **cooling** | Temperature stays **constant** while heat is supplied |
| Rate depends on surface area, wind, humidity, temperature | Depends on the external pressure |

- **Boiling:** a liquid **boils when its saturated vapour pressure equals the external (atmospheric) pressure**; the **boiling point** is the temperature at which this happens. Bubbles of vapour form inside the liquid and rise.

## Effects of pressure and impurities on melting and boiling points
- **Effect of pressure on the boiling point:** **increasing the pressure raises the boiling point**; decreasing it lowers the boiling point.
  - **Pressure cooker:** the steam is trapped, the pressure rises to about 2 atm, and water boils at about **120 °C**: food cooks **faster**; also used in **autoclaves** to sterilise instruments.
  - **On mountains** (low pressure), water boils **below 100 °C** (e.g. ~70 °C on Everest), so food cooks slowly.
  - **Franklin's experiment:** water that has stopped boiling in a flask boils again when cold water is poured over the flask (the vapour condenses, lowering the pressure).
- **Effect of pressure on the melting point:** for substances that **expand on freezing** (like **ice**), **increasing pressure lowers the melting point**; for most substances that contract on freezing (wax), pressure raises the melting point.
  - **Regelation:** melting under pressure and **refreezing** when the pressure is removed: a weighted wire passes slowly through a block of ice, leaving it whole. Making snowballs, ice skating (the skate's pressure melts the ice into a thin lubricating layer) and the movement of glaciers.
- **Effect of impurities (dissolved substances):** **impurities raise the boiling point** (salt water boils above 100 °C) and **lower the melting (freezing) point** (salt water freezes below 0 °C).
  - **Applications:** **salt is spread on icy roads** to melt the ice; **antifreeze** (ethylene glycol) is added to car radiators in cold countries; a mixture of **ice and salt** is a **freezing mixture** (down to about −20 °C), used to make ice cream.

## Applications in appliances
- **Refrigerator (fridge):** a **volatile liquid (refrigerant)**, e.g. freon or ammonia, **evaporates in the freezer coils** inside the fridge, **absorbing latent heat** from the food compartment (cooling it); a **compressor** pumps the vapour to the **condenser** (the black coils/fins at the back), where it **condenses** under pressure, **giving out the latent heat** to the room; the liquid returns through an expansion valve (capillary tube) and the cycle repeats. Air conditioners work the same way.
- **Pressure cooker and autoclave:** raised boiling point.
- **Steam heating and steam cooking/sterilisation:** steam releases its large latent heat when it condenses.
- **Ice boxes and cold rooms:** melting ice absorbs latent heat.
- **Clay water pots and sweating:** evaporation cools.
- **Perspiration**, sprinkling water on hot roofs, and the "desert cooler".

## Common traps
- **During a change of state the temperature stays constant**; the latent heat changes the molecules' **PE**, not their KE.
- **\(Q = ml\)** (no Δθ in the latent heat part); ice l_f = **3.36 × 10⁵ J/kg**; water l_v = **2.26 × 10⁶ J/kg**.
- **Steam scalds more than boiling water** (latent heat released on condensing).
- **Evaporation: any temperature, surface only, causes cooling. Boiling: fixed temperature, throughout the liquid.**
- **Boiling point: SVP = external pressure**; more pressure → higher b.p. (pressure cooker); mountains → lower.
- **Pressure lowers the melting point of ice (regelation).**
- **Impurities raise the boiling point and lower the freezing point** (salt on roads, antifreeze).
- **Fridge: evaporation inside (absorbs heat), condensation outside (gives out heat).**

## Quick revision
- Latent heat; specific latent heats of fusion and vaporization; \(Q = ml\); values; steam burns.
- Heating curve; multi-stage calculations; ice in water; electrical method.
- Melting, evaporation (factors, cooling) and boiling (table of differences).
- Pressure and boiling point (pressure cooker, mountains); pressure and melting point (regelation, skating).
- Impurities (salt on roads, antifreeze, freezing mixtures).
- Appliances: refrigerator, pressure cooker, clay pots.

=== Easy ways to remember ===
## In one minute
- **Changing state: heat goes in, temperature stays put** (latent heat, Q = ml).
- **Evaporation cools; boiling needs SVP = outside pressure.**
- **Pressure up → boiling point up; salt → boiling point up, freezing point down.**

=== Step: Latent heat ===
## Latent heat 🧠 "Hidden heat: Holds the temperature still"
- Heat for a change of state at **constant temperature**: **\(Q = ml\)**.
- **Fusion (ice): 3.36 × 10⁵ J/kg**; **vaporization (water): 2.26 × 10⁶ J/kg**.
- 2 kg of ice melted → **6.72 × 10⁵ J**.
- **Steam scalds worse** than boiling water: it gives out its latent heat.
- **Key points:** latent heat changes the state with no change of temperature. Specific latent heat L = Q/m (J/kg). Fusion: solid ↔ liquid; vaporisation: liquid ↔ vapour.
- ⚡ WAEC 1994: A 1500 W kettle boils off 0.3 kg in 300 s → L = Pt/m = **1.5 × 10⁶ J/kg**.
- ⚡ 600 J from a 5 Ω resistor (2 A, 30 s) boils off 5 g → **1.2 × 10⁵ J/kg**.
- **Watch out:** change grams to kilograms when L is in J/kg.

=== Step: Multi-stage heat sums ===
## Heating curve 🧠 "Slope = mcΔθ, Flat = ml"
- Ice warms → **melts (flat at 0 °C)** → water warms → **boils (flat at 100 °C, longer)**.
- 0.5 kg of ice at 0 °C → water at 30 °C: 168 000 + 63 000 = **231 kJ**.
- 50 g of ice into 200 g of water at 40 °C → **16 °C**.
- 500 W boils off 0.1 kg in 480 s → l_v ≈ **2.4 × 10⁶ J/kg**.
- **Method:** list the stages, one term each, then add: mcΔθ for warming, mL for changing state.
- ⚡ 50 g of water at 80 °C fully boiled away: 4200 J (to 100 °C) + 113 000 J (boiling) = **117 200 J** (c = 4.2 J/g K, L = 2260 J/g).
- ⚡ Water at 17 °C needed to melt 42 g of ice: m × 4.2 × 17 = 42 × 336 → **≈ 198 g**.
- **Watch out:** ice "at 2 °C" in a question means **−2 °C** below melting; there is no 2 °C ice.

=== Step: Evaporation and boiling ===
## Evaporation vs boiling 🧠 "Evaporation: Every temperature, Edge only, cools"
- **Evaporation:** any temperature, **surface only**, causes **cooling**; faster with heat, wind, big area, dry air.
- **Boiling:** fixed temperature, **throughout the liquid**, when **SVP = external pressure**.
- Cooling by evaporation: **sweat, clay pots, ether on skin, fridges**.
- **Key points:** evaporation is surface-only and happens at any temperature; boiling happens throughout the liquid at the boiling point, when the saturated vapour pressure equals the outside pressure.
- Evaporation cools because the fastest molecules leave. More wind, heat, area, or drier air → faster.
- **Watch out:** humid air **slows** evaporation (the air is already nearly saturated).

=== Step: Pressure, impurities and appliances ===
## Changing the points 🧠 "Pressure cooker cooks hotter; Salt melts the road"
- **More pressure → higher b.p.**: pressure cooker **≈ 120 °C**; mountains → below 100 °C.
- Pressure **lowers ice's melting point**: **regelation** (wire through ice), skating.
- **Impurities: b.p. up, f.p. down**: salt on roads, **antifreeze**, ice–salt freezing mixture.
- **Fridge:** refrigerant **evaporates inside** (takes heat), **condenses at the back** (gives it out).
- **Key points:** impurities lower the melting point and raise the boiling point. Higher pressure raises the boiling point (pressure cooker) and lowers the melting point of ice (regelation). Low pressure on a mountain → water boils below 100 °C.
- Refrigerator: the refrigerant **evaporates** inside (taking latent heat from the food) and **condenses** outside at the back (giving it out).
- **Watch out:** a pressure cooker works because the water boils **hotter**, not because it boils faster.

## Quick summary
- Latent heat of fusion and vaporization.
- Heating curves and calculations.
- Evaporation vs boiling.
- Effects of pressure and impurities; refrigerators and pressure cookers.

## Quick revision: memory hooks
- 🧠 **"Latent = hidden":** heat goes in but the thermometer doesn't move; it breaks the bonds instead.
- 🧠 **"Flat line, phase change"** on a heating curve.
- 🧠 **"Climb, melt, climb, boil":** mcΔθ, mLf, mcΔθ, mLv: one term for each stage.
- 🧠 **"Steam stings twice"** (latent heat, then hot water).
- 🧠 **"Fast ones fly, the rest feel cold":** why evaporation cools.
- 🧠 **"Salt Sinks the melting point, Salt Soars the boiling point."**
- 🧠 **"Squeeze to boil higher, squeeze ice to melt lower":** pressure cooker vs regelation.
- 🧠 **"Mountain = low pressure = low boiling point."**
- 🧠 **"WASH" speeds evaporation:** Wind, Area, Sun (heat), Humidity low.

## Quick revision: relationships
- **\(Q = mL\); \(Q = mc\Delta \theta\); electrical heat = Pt = IVt = I²Rt.**
- **Heat lost by the hot body = heat gained by the cold body.**
"""

N['Solids'] = r"""
## Thermal expansion of solids
- Most solids **expand when heated** and **contract when cooled**, because heating makes the molecules **vibrate more vigorously** and move further apart. The expansion of solids is **small**, but the **forces** produced when expansion or contraction is prevented are **very large**.
- **Demonstrations:** the **ball and ring** experiment (a metal ball that just passes through a ring when cold will not pass through when heated); the **bar-breaker** (a cast-iron pin is snapped by a cooling, contracting steel bar).

## Linear expansivity
- **Linear expansivity (coefficient of linear expansion) α** is the **increase in length per unit length per degree rise in temperature**: **\(\alpha = (l_{2} - l_{1}) \div (l_{1} \times (\theta_{2} - \theta_{1})) = \Delta l \div (l_{1}\Delta \theta )\)**; unit **K⁻¹ (per kelvin or per °C)**.
  - **New length: \(l_{2} = l_{1}(1 + \alpha \Delta \theta )\)**; expansion Δl = l₁αΔθ.
- **Typical values:** invar ≈ 1 × 10⁻⁶ K⁻¹ (an alloy of nickel and steel with very small expansion, used for clock pendulums, measuring tapes and standards); glass 9 × 10⁻⁶; Pyrex 3 × 10⁻⁶; steel/iron 12 × 10⁻⁶; copper 17 × 10⁻⁶; brass 19 × 10⁻⁶; aluminium 24 × 10⁻⁶ K⁻¹.
- **Worked examples:**
  - a steel rail 20 m long at 20 °C (α = 1.2 × 10⁻⁵ K⁻¹) heated to 45 °C: Δl = 20 × 1.2 × 10⁻⁵ × 25 = **6 × 10⁻³ m (6 mm)**: this is the gap that must be left between rails;
  - a copper rod 2.000 m long at 10 °C becomes 2.0034 m at 110 °C: α = 0.0034 ÷ (2 × 100) = **1.7 × 10⁻⁵ K⁻¹**;
  - a brass rod 1 m long at 0 °C (α = 1.9 × 10⁻⁵): its length at 100 °C = 1(1 + 0.0019) = **1.0019 m**.
- **Determining α:** heat a metal rod (in a steam jacket) from room temperature to 100 °C and measure its small expansion with a **micrometer screw gauge** (or a dial gauge or an optical lever); measure the original length with a metre rule; then α = Δl ÷ (l₁Δθ).

## Area and volume (cubic) expansivity
- **Area (superficial) expansivity β** = the increase in **area** per unit area per degree rise: **\(\beta = \Delta A \div (A_{1}\Delta \theta )\)**; **\(\beta = 2\alpha\)**.
- **Volume (cubic) expansivity γ** = the increase in **volume** per unit volume per degree rise: **\(\gamma = \Delta V \div (V_{1}\Delta \theta )\)**; **\(\gamma = 3\alpha\)**.
- **Relationship: α : β : γ = 1 : 2 : 3** (so β = 2α and γ = 3α).
  - Example: a metal with α = 2 × 10⁻⁵ K⁻¹ has β = **4 × 10⁻⁵** and γ = **6 × 10⁻⁵ K⁻¹**. A metal sheet of area 2 m² heated by 50 K: ΔA = 2 × 4 × 10⁻⁵ × 50 = **4 × 10⁻³ m²**.
- **A hole in a plate expands** when the plate is heated (as if it were made of the same material).

## Effects and applications of expansion
- **Problems caused by expansion (and their solutions):**
  - **railway lines:** **gaps are left between rails** (or overlapping joints/expansion loops), else they buckle in hot weather; modern continuous welded rails are fixed under tension;
  - **bridges:** one end rests on **rollers** (and expansion joints are left in the road) so the bridge can expand and contract freely;
  - **overhead telephone and electric cables** are left **sagging (slack)** in hot weather so they don't snap when they contract in cold weather;
  - **concrete roads** are laid in sections with **gaps filled with pitch/bitumen**;
  - **steam pipes** have **expansion loops (bends)**;
  - **thick glass tumblers crack** when hot water is poured in (the inner surface expands before the outer surface); **Pyrex glass** (low expansivity) is used for cooking ware and laboratory glass;
  - **clock pendulums and balance wheels** lose or gain time with temperature changes: made of **invar** or compensated pendulums;
  - a tight **metal lid** on a glass bottle is loosened by pouring hot water over it (the metal expands more than the glass);
  - **dental fillings** must have an expansivity similar to that of teeth.
- **Useful applications of expansion:**
  - **shrink fitting/riveting:** **hot rivets** are used to join steel plates (they contract on cooling and pull the plates tightly together, as in ships and bridges); steel **tyres (rims) fitted on wooden cart wheels** and train wheels while hot; fitting gears and bearings on shafts;
  - **the bimetallic strip:** two strips of **different metals** (e.g. **brass and iron/invar**) riveted together; when heated, **brass expands more than iron**, so the strip **bends with the brass on the outside (convex side)** of the curve; when cooled, it bends the other way (brass inside). **Uses:**
    - **thermostats** (to keep the temperature constant in **electric irons, ovens, water heaters, refrigerators, incubators, air conditioners**): the strip bends and breaks the circuit when the temperature gets too high, and remakes it when it cools; the setting screw adjusts the temperature;
    - **fire alarms** (the bending strip closes a circuit and rings a bell);
    - **flashing direction indicators** in cars and Christmas lights;
    - **bimetallic thermometers** (a coiled strip);
    - **compensated balance wheels** of watches;
  - **sealing metal wires into glass** (platinum or a special alloy, which has the same expansivity as glass, is used in bulbs and electronic valves);
  - **the expansion of mercury and alcohol** in thermometers.

## Common traps
- **\(\alpha = \Delta l \div (l_{1}\Delta \theta )\)**, unit K⁻¹; \(\Delta l = l_{1}\alpha \Delta \theta\); **\(l_{2} = l_{1}(1 + \alpha \Delta \theta )\)**.
- **\(\beta = 2\alpha\); \(\gamma = 3\alpha\)** (ratio 1 : 2 : 3).
- **Bimetallic strip: brass (bigger expansion) on the outside when heated.**
- **Gaps in rails, rollers under bridges, sagging cables, loops in pipes, gaps in concrete roads.**
- **Hot rivets contract and grip; hot steel tyres shrink onto wheels.**
- **Invar** (tiny α) for pendulums and tapes; **Pyrex** for cookware; platinum sealed into glass.
- **Thick glass cracks** with hot water (uneven expansion).

## Quick revision
- Why solids expand; ball and ring, bar-breaker.
- Linear expansivity α; values; calculations; determining α.
- Area (β = 2α) and volume (γ = 3α) expansivities.
- Problems: rails, bridges, cables, roads, pipes, glassware, pendulums.
- Applications: rivets, shrink fitting, bimetallic strip (thermostats, fire alarms, flashers, thermometers), sealing wires into glass.

=== Easy ways to remember ===
## In one minute
- **Heat → molecules vibrate more → solids grow a little, with huge force.**
- **\(\Delta l = l_{1}\alpha \Delta \theta\); \(\beta = 2\alpha\); \(\gamma = 3\alpha\).**
- **Bimetallic strip: brass bends outward when hot** → thermostats.

=== Step: Linear expansivity ===
## α 🧠 "Extra length = Length × alpha × Temperature rise"
- **\(\alpha = \Delta l \div (l_{1}\Delta \theta )\)**, unit **K⁻¹**; \(l_{2} = l_{1}(1 + \alpha \Delta \theta )\).
- Steel rail 20 m, α = 1.2 × 10⁻⁵, +25 °C → **6 mm** gap needed.
- Copper 2 m grows 3.4 mm over 100 °C → α = **1.7 × 10⁻⁵ K⁻¹**.
- Measure the tiny expansion with a **micrometer** (steam-jacketed rod).
- **Formula:** α = ΔL/(LΔθ), in K⁻¹. A steel bridge 600 m long with α ≈ 1.2 × 10⁻⁵ grows 600 × 1.2 × 10⁻⁵ × Δθ metres.
- ⚡ 2 m brass rod, α = 1.9 × 10⁻⁵, 100 K rise → **3.8 mm**.
- **Watch out:** a rise in °C equals the same rise in K.

=== Step: Area and volume expansion ===
## 1-2-3 🧠 "Line 1, Area 2, Volume 3"
- **\(\beta = 2\alpha\)** (area); **\(\gamma = 3\alpha\)** (volume).
- α = 2 × 10⁻⁵ → β = **4 × 10⁻⁵**, γ = **6 × 10⁻⁵ K⁻¹**.
- A **hole expands** too when the plate is heated.
- Ball and ring: the heated ball won't go through.

=== Step: Problems caused by expansion ===
## Problems 🧠 "Rails gap, Bridges roll, Cables sag, Pipes loop"
- **Gaps between rails**; **rollers** at one end of bridges; expansion joints.
- **Sagging cables** in hot weather; **loops** in steam pipes; pitch-filled gaps in concrete roads.
- **Thick glass cracks** with hot water → use **Pyrex**.
- Pendulums change with temperature → use **invar**.
- **Key points:** leave gaps in rails and roads, rollers on bridges, slack in overhead wires; use metals with matching α in concrete and in glass seals.
- **Watch out:** overhead wires sag more in **hot** weather (they have expanded).

=== Step: Useful expansion ===
## Uses 🧠 "Hot rivets grip, Bimetal strips switch"
- **Hot rivets** and **shrink-fitted tyres** contract and grip tightly.
- **Bimetallic strip** (brass + iron): **brass outside when hot**.
- Uses: **thermostats** (irons, ovens, fridges, incubators), **fire alarms**, **flashing indicators**, thermometers.
- Platinum seals into glass (same expansivity); loosen a tight lid with hot water.

## Quick summary
- Expansion of solids and linear expansivity.
- Area and volume expansivities (β = 2α, γ = 3α).
- Problems and remedies.
- Applications, especially the bimetallic strip.

## Quick revision: memory hooks
- 🧠 **"1-2-3":** linear α, area 2α, volume 3α.
- 🧠 **"\(\Delta L = \alpha L \Delta \theta\)" — "a Little Delta."**
- 🧠 **"The hole grows with the plate."**
- 🧠 **"Bimetallic bends to the Brass outside":** the metal that expands more ends up on the outside of the curve.
- 🧠 **"Thick glass cracks, thin glass lasts."**
- 🧠 **"Gaps, rollers, slack wires"** allow for expansion.

## Quick revision: relationships
- **\(\Delta L = \alpha L\Delta \theta\); \(\Delta A = \beta A\Delta \theta (\beta = 2\alpha )\); \(\Delta V = \gamma V\Delta \theta (\gamma = 3\alpha )\).**
"""

N['Expansion of liquids'] = r"""
## Expansion of liquids
- Liquids **expand more than solids** for the same temperature rise (their molecules are less tightly bound). A liquid has **no fixed length or area**, only a **volume**, so only its **volume (cubic) expansivity** is meaningful.
- Because a liquid must be held in a container, which also expands when heated, we distinguish **real** and **apparent** expansion.

## Real and apparent expansivity
- **Apparent expansion:** the expansion of the liquid **as observed** (measured against the container's markings) without allowing for the expansion of the container.
- **Real (absolute) expansion:** the **true** expansion of the liquid = apparent expansion + expansion of the container.
- **Observation:** when a flask full of coloured water with a narrow tube is suddenly heated, the liquid level **first falls** slightly (the **glass expands first**, because it receives the heat first) and then **rises** (the liquid expands more than the glass).
- **Apparent expansivity (γₐ)** = the increase in volume (observed) per unit volume per degree rise; **real expansivity (γᵣ)** = the true increase in volume per unit volume per degree rise.
- **Relationship: γᵣ = γₐ + γ_g**, where **γ_g = volume expansivity of the container (glass) = 3α**.
  - Example: the apparent expansivity of mercury in glass is 1.6 × 10⁻⁴ K⁻¹ and the linear expansivity of glass is 9 × 10⁻⁶ K⁻¹: γᵣ = 1.6 × 10⁻⁴ + 3 × 9 × 10⁻⁶ = 1.6 × 10⁻⁴ + 0.27 × 10⁻⁴ = **1.87 × 10⁻⁴ K⁻¹** (real expansivity of mercury ≈ 1.8 × 10⁻⁴ K⁻¹).
- **Typical real volume expansivities:** mercury 1.8 × 10⁻⁴ K⁻¹; water about 2.1 × 10⁻⁴ (at 20 °C, varies a lot); alcohol (ethanol) about 1.1 × 10⁻³ K⁻¹ (about 6 times that of mercury); glycerine 5 × 10⁻⁴.

## Determining the apparent expansivity
- **Using a specific gravity (density) bottle (weight thermometer method):**
  1. weigh the empty bottle (m₁); fill it with the liquid at room temperature θ₁ and weigh (m₂);
  2. heat the bottle in a water bath to θ₂ (e.g. 100 °C or a known temperature); some liquid overflows; cool and wipe, then weigh again (m₃).
  - **Mass expelled = m₂ − m₃; mass remaining = m₃ − m₁.**
  - **γₐ = mass of liquid expelled ÷ (mass of liquid remaining × temperature rise) = (m₂ − m₃) ÷ ((m₃ − m₁)(θ₂ − θ₁))**.
  - Example: empty bottle 20 g, full at 20 °C 70 g, after heating to 70 °C 69.5 g: expelled 0.5 g, remaining 49.5 g: γₐ = 0.5 ÷ (49.5 × 50) ≈ **2.0 × 10⁻⁴ K⁻¹**.
- **Using a dilatometer:** a glass bulb with a graduated narrow stem; the rise of the liquid in the stem for a measured temperature rise gives the apparent increase in volume: \(\gamma_{a} = \Delta V \div (V_{1}\Delta \theta )\).
- **Real expansivity directly:** by balancing columns of the liquid at different temperatures (the Dulong and Petit method), which does not depend on the container.
- **Density and temperature:** since the volume increases, the **density decreases** when a liquid is heated: **\(\rho_{2} = \rho_{1} \div (1 + \gamma \Delta \theta )\)**.

## The anomalous (unusual) expansion of water
- Most liquids expand steadily when heated. **Water** behaves unusually (**anomalously**) **between 0 °C and 4 °C**: when water at 0 °C is heated, it **contracts** (its volume decreases) until **4 °C**, and **then expands** normally above 4 °C.
  - So **water has its minimum volume and maximum density (1000 kg/m³, 1 g/cm³) at 4 °C**.
  - When water **freezes** at 0 °C, it **expands** by about **9%** (ice is less dense than water: about 920 kg/m³), so **ice floats** on water.
- **Graphs:** a graph of the volume of water against temperature has a **minimum at 4 °C**; a graph of the density has a **maximum at 4 °C**.
- **Hope's experiment** demonstrates this: a tall jar of water is surrounded at its middle by a freezing mixture (ice and salt); thermometers at the top and bottom show that the **bottom** settles at **4 °C** (the densest water sinks), while the **top** falls to **0 °C** and freezes.
- **Consequences and importance:**
  - **Aquatic life survives in cold winters:** as the surface water of a pond or lake cools to 4 °C, it **sinks**, and warmer water rises; once all the water is at 4 °C, further cooling makes the surface water **lighter** (less dense), so it stays on top and **freezes**; the layer of **ice floats** and, being a **poor conductor**, insulates the water below, which remains at about **4 °C**, so **fish and other organisms survive**.
  - **Water pipes burst** in very cold weather (water expands when it freezes); car radiators can crack (antifreeze is added).
  - **Weathering of rocks**: water in cracks freezes, expands and splits the rock (frost action).
  - **Icebergs** float with about 9/10 submerged.
  - **Water is not used as a thermometric liquid** (irregular expansion near 0–4 °C, wets glass, transparent).
  - Bottles of drinks burst in a freezer.
- **Reason (molecular):** in ice, water molecules are held in an **open hexagonal structure** by hydrogen bonds; on melting, the structure partly collapses and the molecules come closer (contraction) up to 4 °C, after which normal thermal expansion dominates.

## Common traps
- **Liquids have only volume expansivity** (no linear or area expansivity).
- **Real expansivity = apparent expansivity + expansivity of the container (3α)**: γᵣ = γₐ + γ_g.
- **On sudden heating, the level first falls** (the glass expands first), then rises.
- **Density bottle: γₐ = mass expelled ÷ (mass remaining × Δθ)**: use the mass **remaining**, not the original.
- **Water: maximum density and minimum volume at 4 °C**; it contracts from 0 °C to 4 °C.
- **Ice is less dense than water** (water expands ≈ 9% on freezing), so ice floats.
- **The bottom of a frozen pond stays at about 4 °C**, so fish survive.
- **Burst pipes, rock weathering** are due to the expansion of water on freezing.

## Quick revision
- Expansion of liquids; volume expansivity only; liquids expand more than solids.
- Apparent and real expansion; level falls then rises; \(\gamma_{r} = \gamma_{a} + 3\alpha\); values; calculation.
- Determination: density (specific gravity) bottle method; dilatometer; density change with temperature.
- Anomalous expansion of water: maximum density at 4 °C; Hope's experiment; ice floats; aquatic life; burst pipes; weathering; molecular reason.

=== Easy ways to remember ===
## In one minute
- **Real = apparent + the container's own expansion.**
- **Water is weird: it shrinks from 0 °C to 4 °C, then grows. Densest at 4 °C.**
- **Ice floats and insulates, so fish survive at 4 °C below.**

=== Step: Real and apparent expansion ===
## Real vs apparent 🧠 "What you See + what the Glass hides = Real"
- **Apparent:** what you observe; **real:** true expansion.
- **γᵣ = γₐ + γ_g (= 3α of the glass)**: 1.6 × 10⁻⁴ + 0.27 × 10⁻⁴ = **1.87 × 10⁻⁴ K⁻¹**.
- Sudden heating: the level **dips first** (glass warms first), then rises.
- Liquids: **volume expansivity only**; alcohol expands ~6× more than mercury.

=== Step: Measuring apparent expansivity ===
## Density bottle 🧠 "Expelled over (Remaining × rise)"
- Weigh the bottle empty (m₁), full cold (m₂), after heating (m₃).
- **\(\gamma_{a} = (m_{2} - m_{3}) \div [(m_{3} - m_{1})\Delta \theta ]\)**.
- 0.5 g expelled, 49.5 g remaining, 50 °C rise → **≈ 2 × 10⁻⁴ K⁻¹**.
- Heated liquids get **less dense**: \(\rho_{2} = \rho_{1} \div (1 + \gamma \Delta \theta )\).

=== Step: The anomalous expansion of water ===
## Water at 4 °C 🧠 "Four is the Floor of volume, the Peak of density"
- **0 → 4 °C: water contracts; above 4 °C it expands.**
- **Maximum density (1 g/cm³) at 4 °C**; freezing → **expands ~9%** → ice floats.
- **Hope's experiment:** the bottom settles at 4 °C, the top freezes at 0 °C.
- Ponds freeze from the **top**; the ice **insulates**; water below stays **4 °C** → fish live. Also: **burst pipes**, rock splitting.

## Quick summary
- Expansion of liquids: real and apparent.
- \(\gamma_{r} = \gamma_{a} + 3\alpha\); density bottle method.
- Anomalous expansion of water and its consequences.

## Quick revision: memory hooks
- 🧠 **"Real = Apparent + Vessel."**
- 🧠 **"Expelled over Left times rise"** for the apparent expansivity.
- 🧠 **"Four is the Floor":** water's volume is least (density most) at 4 °C.
- 🧠 **"Ice floats, ponds freeze from the top, fish live below."**
"""

N['Gas laws'] = r"""
## The gas laws
- The state of a fixed mass of gas is described by its **pressure (P)**, **volume (V)** and **temperature (T)**. The gas laws relate them. **Temperatures must always be in kelvin (T = θ + 273).**

## Boyle's law (isothermal)
- **Boyle's law:** **the volume of a fixed mass of gas is inversely proportional to its pressure, provided the temperature is kept constant**: **\(P \propto 1/V\) → PV = constant → \(P_{1}V_{1} = P_{2}V_{2}\)** (at constant temperature: an **isothermal** change).
- **Graphs:** P against V is a **curve (hyperbola)**; **P against 1/V is a straight line through the origin**; PV against P is a horizontal straight line.
- **Worked examples:**
  - a gas occupies 200 cm³ at a pressure of 1.0 × 10⁵ Pa; its volume at 4.0 × 10⁵ Pa (same temperature): V₂ = 1.0 × 10⁵ × 200 ÷ 4.0 × 10⁵ = **50 cm³**;
  - **air bubble rising in water:** a bubble of volume 2 cm³ at the bottom of a lake 20 m deep rises to the surface (atmospheric pressure = 10 m of water): pressure at the bottom = 10 + 20 = 30 m of water; at the top = 10 m: V₂ = 30 × 2 ÷ 10 = **6 cm³** (it triples in volume);
  - **air trapped by mercury in a tube:** when a tube is turned from open-end-up to open-end-down, the trapped air pressure changes from (H + h) to (H − h) (H = atmospheric pressure in cmHg, h = length of the mercury thread), so the air column lengthens: \((H + h)l_{1} = (H - h)l_{2}\).
- **Experiment:** trap air in a sealed tube with oil or mercury; vary the pressure (with a pump or by raising/lowering a mercury reservoir) and read the volume and pressure (Bourdon gauge); plot P against 1/V.

## Charles' law (isobaric)
- **Charles' law:** **the volume of a fixed mass of gas is directly proportional to its absolute (kelvin) temperature, provided the pressure is kept constant**: **\(V \propto T\) → V ÷ T = constant → \(V_{1}/T_{1} = V_{2}/T_{2}\)** (at constant pressure: an **isobaric** change).
- Equivalently, at constant pressure, the volume of a gas **increases by 1/273 of its volume at 0 °C for every 1 °C rise** in temperature (the **volume expansivity of all gases ≈ 1/273 K⁻¹ ≈ 0.00366 K⁻¹**, the same for all gases).
- **Graphs:** V against θ (°C) is a straight line which, when **extrapolated (extended) backwards, cuts the temperature axis at −273 °C**: **absolute zero**; V against T (K) is a straight line **through the origin**.
- **Worked example:** 300 cm³ of a gas at 27 °C is heated to 127 °C at constant pressure: T₁ = 300 K, T₂ = 400 K: V₂ = 300 × 400 ÷ 300 = **400 cm³**.
- **Experiment:** a capillary tube with a short thread of concentrated sulphuric acid (which also dries the air) trapping a column of air, in a water bath heated gradually; the length of the air column (∝ volume) is read against a scale at different temperatures.

## Pressure law (isochoric)
- **Pressure law (Gay-Lussac's/Amontons' law):** **the pressure of a fixed mass of gas is directly proportional to its absolute temperature, provided the volume is kept constant**: **\(P \propto T\) → \(P_{1}/T_{1} = P_{2}/T_{2}\)** (at constant volume: an **isochoric/isovolumetric** change).
- The pressure increases by 1/273 of its value at 0 °C per degree rise (the **pressure coefficient ≈ 1/273 K⁻¹**).
- **Graph:** P against θ (°C) extrapolates to **zero pressure at −273 °C**.
- **Worked example:** a car tyre has a pressure of 2.0 × 10⁵ Pa at 27 °C; after a long journey the air inside is at 57 °C: P₂ = 2.0 × 10⁵ × 330 ÷ 300 = **2.2 × 10⁵ Pa** (so tyres should be checked when cold). Aerosol cans may **explode** if heated (pressure rises).
- **Experiment:** a flask of air connected to a pressure gauge (or a mercury manometer adjusted to keep the volume constant), heated in a water bath.

## Absolute zero and the general gas equation
- **Absolute zero (0 K = −273 °C)** is the temperature at which the **volume and pressure of an ideal gas would become zero** (found by extrapolating Charles' and the pressure law graphs); the molecules would have minimum (zero) kinetic energy. It is the zero of the **Kelvin (absolute) scale**: **\(T = \theta + 273\)**.
- **The general gas law (combined gas equation):** combining Boyle's and Charles' laws, for a fixed mass of gas: **PV ÷ T = constant** → **\(P_{1}V_{1} \div T_{1} = P_{2}V_{2} \div T_{2}\)**.
- **Worked examples:**
  - a gas occupies 500 cm³ at 27 °C and 76 cmHg; its volume at **s.t.p.** (0 °C, 76 cmHg): V₂ = 500 × 273 ÷ 300 = **455 cm³**;
  - a gas of volume 2.0 m³ at 1.0 × 10⁵ Pa and 300 K is compressed to 0.5 m³ and heated to 600 K: P₂ = 1.0 × 10⁵ × 2.0 × 600 ÷ (300 × 0.5) = **8.0 × 10⁵ Pa**;
  - 10 litres of gas at 2 atm and 127 °C: volume at 1 atm and 27 °C: V₂ = 2 × 10 × 300 ÷ (400 × 1) = **15 litres**.
- **s.t.p. (standard temperature and pressure):** **0 °C (273 K)** and **760 mmHg (1.01 × 10⁵ Pa)**.

## The ideal gas equation; real gases
- **Ideal gas equation:** **\(PV = nRT\)**, where n = the number of moles, **R = the molar gas constant = 8.31 J mol⁻¹ K⁻¹**, T in kelvin. (For a mass m of a gas of molar mass M: n = m/M.)
  - Example: volume of 2 moles of a gas at 300 K and 1.0 × 10⁵ Pa: V = 2 × 8.31 × 300 ÷ 10⁵ = **0.0499 m³ ≈ 50 litres**; one mole at s.t.p. occupies **22.4 litres (0.0224 m³)**.
  - **Pressure of a gas mixture (Dalton's law):** the total pressure = the sum of the partial pressures.
- An **ideal (perfect) gas** obeys the gas laws exactly at all temperatures and pressures; its molecules have **negligible volume** and **no intermolecular forces**. Real gases behave nearly ideally at **low pressure and high temperature**.
- **Real gases (Van der Waals' gas):** at high pressures and low temperatures, real gases **deviate** from the ideal gas laws because (1) their **molecules have a finite volume** and (2) there are **attractive forces between the molecules**. **Van der Waals' equation** corrects for both: **\((P + a/V^{2})(V - b) = RT\)** (for one mole): the term **a/V²** corrects the pressure for intermolecular attraction (real pressure is less than ideal), and **b** corrects the volume for the size of the molecules. Real gases can be **liquefied** (ideal gases could not), by cooling below their critical temperature and compressing.

## Common traps
- **Always convert temperatures to kelvin (T = θ + 273)** in Charles', pressure and general gas laws; Boyle's law doesn't need temperature.
- **Boyle: constant T, P₁V₁ = P₂V₂. Charles: constant P, V₁/T₁ = V₂/T₂. Pressure law: constant V, P₁/T₁ = P₂/T₂.**
- **Isothermal = constant temperature; isobaric = constant pressure; isochoric = constant volume.**
- **P vs 1/V is a straight line through the origin** (Boyle); V vs θ °C cuts the axis at **−273 °C**.
- **General gas law: \(P_{1}V_{1}/T_{1} = P_{2}V_{2}/T_{2}\)**; s.t.p. = 273 K and 760 mmHg.
- **PV = nRT, R = 8.31 J mol⁻¹ K⁻¹**; one mole at s.t.p. = 22.4 L.
- **Real gases deviate at high pressure and low temperature** (molecular volume and attraction); Van der Waals.
- **Bubble rising from depth: add atmospheric pressure** to the water pressure at the bottom.

## Quick revision
- Boyle's law: statement, graphs, examples (bubble, trapped air), experiment.
- Charles' law: statement, 1/273 per °C, extrapolation to −273 °C, example, experiment.
- Pressure law: statement, tyre and aerosol examples, experiment.
- Absolute zero; the general gas law; s.t.p.; examples.
- Ideal gas equation PV = nRT; ideal vs real gases; Van der Waals' equation.

=== Easy ways to remember ===
## In one minute
- **Boyle: squeeze it, it shrinks (PV constant). Charles: heat it, it grows (V ∝ T). Pressure law: heat it in a box, pressure rises (P ∝ T).**
- **Everything together: P₁V₁/T₁ = P₂V₂/T₂, with T in kelvin.**
- **PV = nRT for moles.**

=== Step: Boyle's law ===
## Boyle 🧠 "Boyle Bounces: Pressure up, Volume down (constant Temperature)"
- **\(P_{1}V_{1} = P_{2}V_{2}\)** at constant temperature (**isothermal**).
- 200 cm³ at 1 × 10⁵ Pa → **50 cm³** at 4 × 10⁵ Pa.
- **Bubble from 20 m deep** (+10 m air) → volume **× 3**.
- Graph: **P against 1/V = straight line through the origin**.

=== Step: Charles' law and the pressure law ===
## Heating gases 🧠 "Charles: Constant Pressure; Pressure law: constant Volume; both need Kelvin"
- **Charles: \(V_{1}/T_{1} = V_{2}/T_{2}\)** (isobaric): 300 cm³ at 300 K → **400 cm³** at 400 K.
- **Pressure law: \(P_{1}/T_{1} = P_{2}/T_{2}\)** (isochoric): tyre 2.0 × 10⁵ Pa at 300 K → **2.2 × 10⁵ Pa** at 330 K.
- Gases expand by **1/273 per °C**; graphs extrapolate to **−273 °C (absolute zero)**.
- Aerosols can explode when heated.

=== Step: The general gas law ===
## Combined 🧠 "PV over T stays the same"
- **\(P_{1}V_{1}/T_{1} = P_{2}V_{2}/T_{2}\)**.
- 500 cm³ at 27 °C → s.t.p. (273 K) → **455 cm³**.
- 2 m³, 10⁵ Pa, 300 K → 0.5 m³, 600 K → **8 × 10⁵ Pa**.
- **s.t.p. = 273 K and 760 mmHg.**
- **Formula:** P₁V₁/T₁ = P₂V₂/T₂ (T in K).
- ⚡ JAMB 2012: 2000 cm³ at 27 °C, 700 mmHg → s.t.p. **≈ 1676 cm³**.
- ⚡ 2667 cm³ at 546 K, 114 cmHg → s.t.p. **2000 cm³**.
- **Watch out:** pressures may stay in cmHg or mmHg as long as both sides use the same unit; temperatures must be in kelvin.

=== Step: Ideal and real gases ===
## PV = nRT 🧠 "Pivnert: P V = n R T, R = 8.31"
- **\(PV = nRT\)**, R = **8.31 J/(mol K)**; 1 mole at s.t.p. = **22.4 L**.
- 2 mol, 300 K, 10⁵ Pa → **≈ 50 L**.
- **Ideal gas:** no molecular volume, no attraction.
- **Real gases** deviate at **high P, low T**: Van der Waals **\((P + a/V^{2})(V - b) = RT\)**.
- **Formula:** PV = nRT, R = 8.31 J mol⁻¹ K⁻¹.
- ⚡ 3 mol at 300 K in 10⁻³ m³ → **≈ 7.5 × 10⁶ Pa**.
- Real gases behave like ideal ones at **low pressure and high temperature**.
- **Watch out:** V must be in m³ (1 cm³ = 10⁻⁶ m³) when R = 8.31 is used.

## Quick summary
- Boyle's, Charles' and the pressure laws.
- Absolute zero and the Kelvin scale.
- General gas equation; s.t.p.
- Ideal gas equation; real gases and Van der Waals.

## Quick revision: memory hooks
- 🧠 **"Kelvin or Kaput":** always turn °C into K before using any gas law.
- 🧠 **"PV over T stays the same"** for a fixed mass of gas.
- 🧠 **"Boyle Bounces: Press it, it shrinks"** (P up, V down, T fixed).
- 🧠 **"Charles Climbs with temperature"** (V ∝ T at fixed P); **"Pressure law: Pot gets hotter, pushes harder"** (P ∝ T at fixed V).
- 🧠 **"Pivnert": \(PV = nRT\).**
- 🧠 **"Ten metres of water = one atmosphere"** for bubble questions.
- 🧠 **"Straight line through the origin: P vs 1/V, or V vs T in kelvin."**

## Quick revision: relationships
- **\(P_{1}V_{1}/T_{1} = P_{2}V_{2}/T_{2}\); \(PV = nRT\).**
- **s.t.p. = 273 K and 760 mmHg (1.01 × 10⁵ Pa).**
"""
