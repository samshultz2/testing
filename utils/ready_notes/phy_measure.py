"""Physics notes: measurement, units, quantities, dimensions, vectors, displacement."""

N = {}

N['Units'] = r"""
## What a unit is
- A **physical quantity** is anything that can be measured (length, mass, time, force). Every measurement is written as **a number × a unit**: e.g. 5.0 m, 20 kg, 3 s.
- A **unit** is a fixed standard amount of a quantity used for comparison. The **SI system (Système International d'Unités)**, adopted in 1960, is the international system of units used in science.

## The seven fundamental (base) SI units

| Fundamental quantity | SI unit | Symbol |
|---|---|---|
| **Length** | **metre** | m |
| **Mass** | **kilogram** | kg |
| **Time** | **second** | s |
| **Electric current** | **ampere** | A |
| **Temperature** (thermodynamic) | **kelvin** | K |
| **Luminous intensity** | **candela** | cd |
| **Amount of substance** | **mole** | mol |

- **Fundamental units** are units of fundamental quantities: they are **independent** and are **not defined in terms of other units**.
- Note: the syllabus also lists **electric charge**; its unit, the **coulomb (C)**, is actually a derived unit: **1 C = 1 A × 1 s** (ampere-second). The fundamental electrical quantity in SI is current (ampere).
- The **kilogram is the only base unit with a prefix** (kilo) in its name.
- Old definitions you may meet: the metre was the length of a standard platinum–iridium bar (now defined from the speed of light); the kilogram was the mass of a standard platinum–iridium cylinder kept at Sèvres, France; the second is defined from the vibrations of the caesium-133 atom.

## Derived units
- **Derived units** are obtained by **multiplying or dividing fundamental units**. Each comes from the formula that defines the quantity.

| Derived quantity | Formula | SI unit | In base units |
|---|---|---|---|
| Area | length × breadth | m² | m² |
| Volume | l × b × h | m³ | m³ |
| Density | mass ÷ volume | kg/m³ (kg m⁻³) | kg m⁻³ |
| Speed / velocity | distance ÷ time | m/s (m s⁻¹) | m s⁻¹ |
| Acceleration | change in velocity ÷ time | m/s² (m s⁻²) | m s⁻² |
| **Force, weight** | mass × acceleration | **newton (N)** | **kg m s⁻²** |
| Momentum | mass × velocity | kg m/s or N s | kg m s⁻¹ |
| Impulse | force × time | N s | kg m s⁻¹ |
| **Pressure** | force ÷ area | **pascal (Pa) = N/m²** | kg m⁻¹ s⁻² |
| **Work, energy** | force × distance | **joule (J) = N m** | kg m² s⁻² |
| **Power** | work ÷ time | **watt (W) = J/s** | kg m² s⁻³ |
| Frequency | 1 ÷ period | **hertz (Hz) = s⁻¹** | s⁻¹ |
| **Electric charge** | current × time | **coulomb (C)** | A s |
| **Potential difference, e.m.f.** | energy ÷ charge (W ÷ I) | **volt (V) = J/C** | kg m² s⁻³ A⁻¹ |
| **Resistance** | V ÷ I | **ohm (Ω) = V/A** | kg m² s⁻³ A⁻² |
| **Capacitance** | Q ÷ V | **farad (F) = C/V** | |
| Magnetic flux density | | tesla (T) | kg s⁻² A⁻¹ |
| Magnetic flux | | weber (Wb) | |
| Inductance | | henry (H) | |
| Moment / torque | force × perpendicular distance | N m | kg m² s⁻² |
| Specific heat capacity | Q ÷ (mΔθ) | J kg⁻¹ K⁻¹ | |
| Young's modulus, stress | F ÷ A | N/m² (Pa) | |
| Strain | extension ÷ length | **no unit** | |

- **Working out the base units of a derived unit:** write its defining formula and substitute. E.g. **joule** = N × m = (kg m s⁻²)(m) = **kg m² s⁻²**; **watt** = J/s = **kg m² s⁻³**; **pascal** = N/m² = **kg m⁻¹ s⁻²**.
- Quantities that are **ratios of the same kind** have **no unit**: strain, relative density, refractive index, efficiency, mechanical advantage, velocity ratio, coefficient of friction, magnification.

## Prefixes (multiples and sub-multiples)

| Prefix | Symbol | Factor |
|---|---|---|
| tera | T | 10¹² |
| giga | G | 10⁹ |
| mega | M | 10⁶ |
| kilo | k | 10³ |
| hecto | h | 10² |
| deca | da | 10¹ |
| deci | d | 10⁻¹ |
| centi | c | 10⁻² |
| milli | m | 10⁻³ |
| micro | μ | 10⁻⁶ |
| nano | n | 10⁻⁹ |
| pico | p | 10⁻¹² |

- **Conversions:** 1 km = 1000 m; 1 cm = 10⁻² m; 1 mm = 10⁻³ m; 1 μm = 10⁻⁶ m; 1 g = 10⁻³ kg; 1 tonne = 1000 kg; 1 litre = 1 dm³ = 1000 cm³ = 10⁻³ m³; **\(1 cm^{3} = 10^{-6} m^{3}\)**; **\(1 cm^{2} = 10^{-4} m^{2}\)**; 1 hour = 3600 s; 1 km/h = 1000/3600 m/s = **5/18 m/s** (so 72 km/h = 20 m/s).
- **Density conversion:** 1 g/cm³ = **1000 kg/m³** (water: 1 g/cm³ = 1000 kg/m³).

## Common traps
- **Seven base units: metre, kilogram, second, ampere, kelvin, candela, mole.** Newton, joule, watt, pascal, coulomb, volt, ohm are **derived**.
- The coulomb = ampere × second (derived).
- **Temperature's SI unit is the kelvin**, not °C.
- **Squared and cubed prefixes:** 1 cm² = 10⁻⁴ m² and 1 cm³ = 10⁻⁶ m³ (not 10⁻²).
- **km/h to m/s: multiply by 5/18**; m/s to km/h: multiply by 18/5.
- Ratios (strain, relative density, refractive index, efficiency) have **no units**.

## Quick revision
- SI system; seven fundamental units and their quantities.
- Derived units from formulas (N, J, W, Pa, C, V, Ω, Hz) and their base-unit forms.
- Prefixes from pico (10⁻¹²) to tera (10¹²); unit conversions.
- Unitless ratio quantities.

=== Easy ways to remember ===
## In one minute
- **Seven base units**, everything else is built from them.
- Build a derived unit by **putting units into the formula**: \(N = kg m s^{-2}\), \(J = N m\), \(W = J/s\).
- **\(km/h \times 5/18 = m/s\).**

=== Step: The seven base units ===
## Base units 🧠 "My Kind Sister Always Keeps Cool Moods" (metre, kilogram, second, ampere, kelvin, candela, mole)
- Length **metre (m)**, mass **kilogram (kg)**, time **second (s)**, current **ampere (A)**.
- Temperature **kelvin (K)**, luminous intensity **candela (cd)**, amount of substance **mole (mol)**.
- They don't depend on other units. The kilogram is the only one with a prefix.
- Charge (coulomb) is **derived**: 1 C = 1 A s.

=== Step: Derived units ===
## Derived units 🧠 "Formula in, units out"
- **Newton** = kg × m/s² = **kg m s⁻²**.
- **Joule** = N × m = **kg m² s⁻²**; **watt** = J/s = **kg m² s⁻³**.
- **Pascal** = N/m² = **kg m⁻¹ s⁻²**; **hertz** = s⁻¹.
- **Volt** = J/C; **ohm** = V/A; **farad** = C/V.
- Strain, relative density, refractive index, efficiency: **no unit**.

=== Step: Prefixes and conversions ===
## Prefixes 🧠 "Tiny Giants Make Kites; milli micro nano pico"
- T 10¹², G 10⁹, M 10⁶, k 10³ … m 10⁻³, μ 10⁻⁶, n 10⁻⁹, p 10⁻¹².
- **\(1 cm^{2} = 10^{-4} m^{2}\); \(1 cm^{3} = 10^{-6} m^{3}\); 1 litre = 1000 cm³.**
- **1 g/cm³ = 1000 kg/m³.**
- **72 km/h × 5/18 = 20 m/s.**

## Quick summary
- Seven SI base units.
- Derived units and their base forms.
- Prefixes and conversions.

## Quick revision: memory hooks
- 🧠 **"King Henry's Metre Stick Can Measure All" — no; simply: "m, kg, s, A, K, mol, cd" — the base seven.**
- 🧠 **"If it's named after a scientist (newton, joule, watt), it's derived"** — except the ampere and kelvin, which are base.
- 🧠 **"Coulomb = Amp × second."**
- 🧠 **"Stress and pressure share the pascal."**
"""

N['Measuring instruments'] = r"""
## Measuring length
- **Metre rule:** for lengths from a few centimetres to 1 m; smallest division (least count) **1 mm (0.1 cm)**, so readings are given to **0.1 cm** (e.g. 25.4 cm). Read with the eye **directly above the mark** (perpendicular) to avoid **parallax error**; start from a clear mark (not a worn end) to avoid **zero (end) error**.
- **Measuring tape:** long distances (length of a field, a room); in metres and cm.
- **Vernier caliper:** measures **lengths up to about 10–15 cm** to an accuracy of **0.01 cm (0.1 mm)**: **internal and external diameters** of tubes and pipes, thickness of a wooden block, depth of a hole (with the depth probe), diameter of a test tube or a beaker.
  - It has a **main scale** (in mm) and a sliding **vernier scale** of **10 divisions equal to 9 mm** of the main scale, so each vernier division is 0.9 mm and the **least count = 1 mm − 0.9 mm = 0.1 mm = 0.01 cm**.
  - **Reading = main scale reading (just before the vernier zero) + (number of the vernier division that coincides with a main-scale mark × 0.01 cm)**.
  - Example: vernier zero lies between 2.3 cm and 2.4 cm and the 6th vernier mark coincides with a main mark → reading = 2.3 + 6 × 0.01 = **2.36 cm**.
- **Micrometer screw gauge:** measures **very small lengths** (up to about 2.5 cm) to an accuracy of **0.01 mm (0.001 cm)**: **diameter of a thin wire**, thickness of a sheet of paper or a razor blade, diameter of a ball bearing or a pin.
  - It has a **sleeve (main) scale** in 0.5 mm divisions and a **thimble** with **50 divisions**; one complete turn of the thimble moves the spindle **0.5 mm** (the **pitch**), so the **least count = 0.5 mm ÷ 50 = 0.01 mm**.
  - **Reading = sleeve reading + (thimble division in line with the datum line × 0.01 mm)**. E.g. sleeve 5.5 mm, thimble 28 → 5.5 + 0.28 = **5.78 mm**.
  - The **ratchet** prevents over-tightening (so the object is not squeezed and the same pressure is used each time).
  - **Zero error:** close the jaws and read; if the zero is not on the datum line, the instrument has a zero error that must be **subtracted** (positive error) or **added** (negative error) to readings: **correct reading = reading − zero error**.
- **Choosing an instrument (order of precision):** metre rule (0.1 cm) < vernier caliper (0.01 cm) < micrometer screw gauge (0.001 cm). For the **diameter of a wire → micrometer**; **internal diameter of a tube → vernier caliper**; **length of a laboratory bench → metre rule**; **length of a football field → tape**.
- **Spherometer:** measures the radius of curvature of curved surfaces (lenses, mirrors).
- **Very large or tiny lengths:** surveyors' instruments, triangulation and radar; atomic sizes by indirect methods.

## Measuring mass and weight
- **Mass** (quantity of matter, in kg) is measured by **comparing** with standard masses on a **beam balance** (equal-arm or chemical balance), a **lever balance**, a **top-pan (electronic/digital) balance**, or a **triple-beam balance**. The beam balance gives the same reading anywhere (even on the moon), because gravity acts equally on both pans.
- **Weight** (a force, in newtons) is measured with a **spring balance** (newton meter), which depends on gravity (Hooke's law): it reads less on the moon.
- **Inertia balance** measures mass by timing oscillations (works even in space).

## Measuring time
- **Stop watch/stop clock** (accuracy about 0.1 s or 0.01 s for digital ones): timing a race, the period of a pendulum. Human **reaction time** (about 0.2–0.3 s) is a source of error, so in timing a pendulum, **time many oscillations (e.g. 20) and divide** to reduce the error.
- **Simple pendulum, sand clock (hour glass), water clock, sun dial, shadow clock** (older methods); **atomic (caesium) clocks** are most accurate; **ticker-tape timer** (makes dots at regular intervals, e.g. 50 dots per second, giving 0.02 s per space); **digital timers and light gates**, and the **cathode-ray oscilloscope** for very short intervals.
- The **period** of a pendulum is the time for one complete oscillation; **T = total time ÷ number of oscillations**.

## Measuring volume
- **Measuring cylinder:** volume of liquids (read the **bottom of the meniscus** for water, the top for mercury, with the eye level with the surface); also the volume of an **irregular solid by displacement**: volume of solid = **final reading − initial reading** (e.g. 72 cm³ − 50 cm³ = 22 cm³).
- **Eureka (overflow) can:** volume of irregular solids by collecting the overflow water in a measuring cylinder.
- **Pipette** (fixed volumes, e.g. 25.0 cm³), **burette** (variable volumes to 0.1 cm³), **volumetric flask**, **measuring jug**.
- **Regular solids:** calculate: cube l³; cuboid l × b × h; cylinder πr²h; sphere (4/3)πr³.

## Other instruments (for reference)
- Temperature: **thermometers**; current: **ammeter** (connected in series); p.d.: **voltmeter** (in parallel); resistance: ohmmeter or metre bridge; pressure: **barometer** (atmospheric), **manometer** (gas pressure), Bourdon gauge (tyres); density of liquids: **hydrometer**; relative humidity: **hygrometer**; force: **spring balance**; heat radiation: thermopile; small currents: galvanometer.

## Errors in reading instruments
- **Parallax error:** reading a scale with the eye at an angle; avoid by placing the eye **perpendicular** to the scale (mirrors behind meter needles help).
- **Zero error:** the instrument does not read zero when it should (micrometer, vernier caliper, ammeter, spring balance); check and correct.
- **Random errors** (reaction time, judging) are reduced by **repeating readings and averaging**; **systematic errors** (zero error, a wrongly calibrated scale) affect every reading the same way and are not removed by averaging.

## Common traps
- **Metre rule 0.1 cm; vernier caliper 0.01 cm; micrometer 0.01 mm (0.001 cm).**
- **Vernier least count = 1 main division − 1 vernier division = 0.1 mm.**
- **Micrometer least count = pitch (0.5 mm) ÷ 50 = 0.01 mm.**
- **Diameter of a wire → micrometer screw gauge; internal diameter of a pipe → vernier caliper.**
- **Beam balance measures mass (same everywhere); spring balance measures weight (changes with g).**
- Time **many oscillations** to reduce reaction-time error.
- Read the **bottom of the water meniscus** at eye level.
- **Correct reading = observed reading − zero error.**

## Quick revision
- Length: metre rule, tape, vernier caliper (reading = main + coinciding division × 0.01 cm), micrometer (sleeve + thimble × 0.01 mm), zero error, parallax.
- Mass: beam, chemical, top-pan balances; weight: spring balance.
- Time: stop watch, pendulum, ticker timer; timing many oscillations.
- Volume: measuring cylinder, displacement, eureka can, pipette, burette.
- Errors: parallax, zero, random and systematic.

=== Easy ways to remember ===
## In one minute
- **Rule 0.1 cm, vernier 0.01 cm, micrometer 0.001 cm**: each one ten times finer.
- **Wire → micrometer; pipe → vernier; bench → metre rule.**
- **Balance = mass, spring balance = weight.**

=== Step: The metre rule and vernier caliper ===
## Vernier 🧠 "Main scale first, then the matching mark"
- **Metre rule:** to **0.1 cm**; eye straight above the mark (no **parallax**).
- **Vernier caliper:** **10 vernier divisions = 9 mm** → least count **0.1 mm = 0.01 cm**.
- **Reading = main scale + (coinciding vernier mark × 0.01 cm)**: 2.3 + 0.06 = **2.36 cm**.
- Used for **internal and external diameters**, thickness, depth.

=== Step: The micrometer screw gauge ===
## Micrometer 🧠 "Sleeve then Thimble, Ratchet to stop"
- **Pitch 0.5 mm, thimble 50 divisions** → least count **0.01 mm**.
- **Reading = sleeve + thimble × 0.01 mm**: 5.5 + 0.28 = **5.78 mm**.
- Measures **diameter of a thin wire**, thickness of paper.
- **Ratchet** stops over-tightening; check **zero error** and subtract it.

=== Step: Mass, time and volume ===
## Other measurements 🧠 "Balance compares, Spring stretches"
- **Mass:** beam/chemical/top-pan balance (same on the moon). **Weight:** spring balance (less on the moon).
- **Time:** stop watch; time **20 oscillations** and divide to cut reaction-time error; ticker-timer dots.
- **Volume:** measuring cylinder (read the **bottom of the meniscus**), displacement (final − initial), eureka can, pipette, burette.
- Errors: **parallax** (look straight), **zero error** (correct it), random (average many readings).

## Quick summary
- Metre rule, vernier caliper, micrometer screw gauge: accuracy and readings.
- Balances (mass) vs spring balance (weight).
- Stop watch and timing; measuring cylinder and displacement.
- Parallax and zero errors.

## Quick revision: memory hooks
- 🧠 **"Rule for big, Vernier for tubes, Micrometer for wires."**
- 🧠 **"Metre rule 0.1 cm, Vernier 0.01 cm, Micrometer 0.01 mm."**
- 🧠 **"Balance = moments; Spring = weight."**
- 🧠 **"Odd shape? Drop it in water"** (displacement).
- 🧠 **"Eye straight above, no parallax."**
"""

N['Physical quantities'] = r"""
## Fundamental and derived quantities
- A **physical quantity** is a property of a body or phenomenon that can be **measured** and expressed as a number with a unit.
- **Fundamental (basic) quantities** are those that are **independent** of other quantities and from which all others are derived: **length, mass, time, electric current, temperature, luminous intensity, amount of substance** (units m, kg, s, A, K, cd, mol).
- **Derived quantities** are obtained by **combining fundamental quantities** by multiplication and/or division, through their defining equations. Examples:
  - **area** = length × length (m²); **volume** = length³ (m³);
  - **density** = mass ÷ volume (kg m⁻³);
  - **speed/velocity** = length ÷ time (m s⁻¹); **acceleration** = velocity ÷ time (m s⁻²);
  - **force** = mass × acceleration (N = kg m s⁻²); **weight** = mg (N);
  - **momentum** = mass × velocity (kg m s⁻¹); **impulse** = force × time (N s);
  - **pressure** = force ÷ area (Pa); **work/energy** = force × distance (J); **power** = work ÷ time (W);
  - **frequency** = 1 ÷ period (Hz); **charge** = current × time (C);
  - **potential difference** = work ÷ charge (V); **resistance** = p.d. ÷ current (Ω);
  - **heat capacity** (J K⁻¹), **specific heat capacity** (J kg⁻¹ K⁻¹), **latent heat** (J kg⁻¹), **moment** (N m), **stress** (N m⁻²), **Young's modulus** (N m⁻²), **surface tension** (N m⁻¹), **viscosity**, **gravitational field strength** (N kg⁻¹), **electric field intensity** (N C⁻¹ or V m⁻¹).

## Classifying quantities
- **Scalar quantities** have **magnitude only**: mass, length, distance, time, speed, temperature, energy, work, power, density, volume, area, electric charge, potential, pressure, frequency, heat.
- **Vector quantities** have **magnitude and direction**: displacement, velocity, acceleration, force, weight, momentum, impulse, electric and magnetic field strength, torque (moment), tension, upthrust, gravitational field strength. (See "Scalars and vectors".)
- **Dimensionless quantities** (pure ratios, no unit): strain, refractive index, relative density, efficiency, mechanical advantage, velocity ratio, coefficient of friction, magnification, angle in radians (strictly).

## Key definitions to know
- **Mass:** the quantity of matter in a body; a scalar; measured in kg; the same everywhere; a measure of **inertia**.
- **Weight:** the force with which the earth (or a planet) attracts a body: **\(W = mg\)** (g ≈ 9.8 m s⁻², often 10 m s⁻² in exams); a vector, in newtons; varies from place to place (greater at the poles than at the equator; about one-sixth on the moon).
  - Example: a 60 kg man weighs 60 × 10 = **600 N** on earth and about 100 N on the moon, but his mass is 60 kg in both places.
- **Density (ρ):** mass per unit volume: **\(\rho = m \div V\)**. E.g. a block of mass 240 g and volume 30 cm³ has ρ = 8 g/cm³ = **8000 kg/m³**.
- **Relative density** = density of substance ÷ density of water (no unit).
- **Speed** = distance ÷ time; **velocity** = displacement ÷ time.
- **Acceleration** = change in velocity ÷ time taken.
- **Force:** a push or pull that changes (or tends to change) the state of rest or uniform motion of a body; **\(F = ma\)**.
- **Work** = force × distance moved in the direction of the force; **energy** = the ability (capacity) to do work; **power** = rate of doing work.
- **Pressure** = force per unit area (perpendicular force).

## Multiplying and dividing quantities
- Units multiply and divide like algebra: e.g. pressure = N ÷ m² = N m⁻²; kinetic energy ½mv² has units kg (m s⁻¹)² = kg m² s⁻² = J.
- You can only **add or subtract quantities of the same kind** (same units): 2 m + 3 m = 5 m, but 2 m + 3 kg is meaningless. This is the basis of **dimensional analysis** (see "Dimensions and limitations").

## Common traps
- **Fundamental quantities are seven; everything else (force, energy, pressure, density, charge) is derived.**
- **Mass (kg, scalar, constant) vs weight (N, vector, W = mg, varies with g).**
- **Speed is scalar; velocity is vector. Distance is scalar; displacement is vector.**
- **Energy, work, power, pressure and temperature are scalars**, even though force is a vector.
- **\(\rho = m/V\); 1 g/cm³ = 1000 kg/m³.**

## Quick revision
- Fundamental quantities (7) and derived quantities with their defining equations and units.
- Scalars, vectors and dimensionless quantities.
- Definitions: mass, weight (W = mg), density, speed, velocity, acceleration, force, work, energy, power, pressure.
- Units combine like algebra; add only like quantities.

=== Easy ways to remember ===
## In one minute
- **Seven fundamental quantities**; every other quantity is a **recipe** made from them.
- **Mass stays, weight changes** (\(W = mg\)).
- **Scalar = size only; vector = size + direction.**

=== Step: Fundamental vs derived ===
## Building blocks 🧠 "LMT-CTLA: Length, Mass, Time, Current, Temperature, Light, Amount"
- **Fundamental:** length, mass, time, current, temperature, luminous intensity, amount of substance.
- **Derived:** made by multiplying/dividing them: density = m/V, velocity = s/t, force = ma, pressure = F/A, work = Fs, power = W/t.
- Units follow the same recipe: pressure → N/m².

=== Step: Mass, weight and density ===
## Mass and weight 🧠 "Mass is Matter, Weight is Pull"
- **Mass:** amount of matter, **kg**, same everywhere, measured by a balance.
- **Weight:** pull of gravity, **\(W = mg\)**, **newtons**, smaller on the moon: 60 kg → 600 N on earth.
- **Density ρ = m ÷ V**: 240 g ÷ 30 cm³ = 8 g/cm³ = **8000 kg/m³**.
- **Relative density** = ρ(substance) ÷ ρ(water), no unit.

=== Step: Scalars, vectors and no-unit quantities ===
## Kinds of quantity 🧠 "Vectors point; scalars just count"
- **Scalars:** mass, distance, speed, time, energy, work, power, pressure, temperature, charge.
- **Vectors:** displacement, velocity, acceleration, force, weight, momentum, impulse, field strength.
- **No unit:** strain, refractive index, efficiency, relative density, mechanical advantage.
- Only add like quantities (m + m, not m + kg).

## Quick summary
- Fundamental and derived quantities.
- Mass vs weight; density.
- Scalars, vectors, dimensionless quantities.

## Quick revision: memory hooks
- 🧠 **"Length, Mass, Time are the LMT foundations"** — everything else is built from them.
- 🧠 **"Mass is fundamental; area, thrust and pressure are derived."**
- 🧠 **"PV is energy."**
"""

N['Dimensions and limitations'] = r"""
## Dimensions
- The **dimensions** of a physical quantity show **how it is related to the fundamental quantities** (mass, length, time, …). We use the symbols **[M]** for mass, **[L]** for length, **[T]** for time (and [I] or [A] for current, [θ] or [K] for temperature).
- The **dimensional formula** of a quantity is found from its defining equation.

| Quantity | Formula | Dimensions |
|---|---|---|
| Area | l × b | **L²** |
| Volume | l × b × h | **L³** |
| Density | m ÷ V | **ML⁻³** |
| Velocity, speed | s ÷ t | **LT⁻¹** |
| Acceleration | v ÷ t | **LT⁻²** |
| **Force** | ma | **MLT⁻²** |
| Momentum, impulse | mv, Ft | **MLT⁻¹** |
| **Work, energy, torque** | F × s | **ML²T⁻²** |
| **Power** | W ÷ t | **ML²T⁻³** |
| **Pressure, stress, Young's modulus** | F ÷ A | **ML⁻¹T⁻²** |
| Frequency | 1 ÷ T | **T⁻¹** |
| Gravitational constant G | F r² ÷ (m₁m₂) | **M⁻¹L³T⁻²** |
| Surface tension | F ÷ l | **MT⁻²** |
| Coefficient of viscosity η | F ÷ (6πrv) | **ML⁻¹T⁻¹** |
| Planck's constant h | E ÷ f | **ML²T⁻¹** |
| Strain, refractive index, angles | ratio | **dimensionless** (M⁰L⁰T⁰) |

- **Uses of dimensions:**
  1. **checking whether an equation is correct (dimensionally consistent)**: every term on both sides of an equation must have the **same dimensions** (principle of homogeneity). E.g. v = u + at: \([LT^{-1}] = [LT^{-1}] + [LT^{-2}][T] = [LT^{-1}]\) ✓. s = ut + ½at²: \([L] = [L] + [L]\) ✓. (Dimensionless numbers like ½ or 2π cannot be checked this way.)
  2. **deriving the relationship between quantities**: e.g. the period T of a pendulum depends on length l, mass m and g: T = k lˣ mʸ gᶻ → [T] = [L]ˣ[M]ʸ[LT⁻²]ᶻ → M: y = 0; T: −2z = 1 → z = −½; L: \(x + z = 0\) → x = ½ → **\(T = k\sqrt{l/g}\)** (k = 2π found by experiment);
  3. **finding the units/dimensions of a constant**: e.g. G in F = Gm₁m₂/r² has units N m² kg⁻²;
  4. **converting units** between systems.
- **Worked example:** find the dimensions of **power**: P = work ÷ time = ML²T⁻² ÷ T = **ML²T⁻³**. Of **pressure**: F ÷ A = MLT⁻² ÷ L² = **ML⁻¹T⁻²**.
- **Example (exponent):** if velocity v depends on force F, length l and mass m as v = Fˣ lʸ mᶻ: LT⁻¹ = (MLT⁻²)ˣ Lʸ Mᶻ → T: −2x = −1 → x = ½; M: \(x + z = 0\) → z = −½; L: \(x + y = 1\) → y = ½ → **\(v = \sqrt{Fl/m}\)** (speed of a wave on a string).
- **Limitations:** dimensions cannot give dimensionless constants (2π, ½), cannot handle sums of terms, trigonometric, exponential or logarithmic functions, and cannot distinguish quantities with the same dimensions (work and torque).

## Limitations of experimental measurements
- **Accuracy:** how close a measurement is to the **true value**. **Precision:** how close repeated measurements are to **each other** (and how fine the instrument's scale is). A measurement can be precise but not accurate (e.g. with a zero error).
- **Errors:**
  - **systematic errors**: affect all readings in the same direction; caused by faulty instruments (**zero error**, wrong calibration), the method, or the observer's habit (consistent parallax); they **cannot be reduced by repeating** readings; corrected by checking and adjusting instruments;
  - **random errors**: scatter readings either side of the true value; caused by **reaction time**, judging fractions of a division, fluctuations (draughts, temperature changes); **reduced by taking many readings and finding the average**, and plotting graphs;
  - **parallax error**: reading at an angle;
  - **personal/human errors** and mistakes.
- **Absolute error** = the uncertainty in a reading (often ± half the smallest division). **Relative (fractional) error** = absolute error ÷ measured value; **percentage error** = relative error × 100%.
  - Example: a length is 25.0 cm ± 0.1 cm → percentage error = (0.1 ÷ 25.0) × 100 = **0.4%**.
  - **Measured value vs true value:** % error = (|measured − true| ÷ true) × 100. E.g. g measured as 9.6 m s⁻² instead of 9.8: (0.2 ÷ 9.8) × 100 ≈ **2.0%**.
  - When quantities are **multiplied or divided**, their **percentage errors add**; when raised to a power, the percentage error is multiplied by the power (e.g. the volume of a sphere ∝ r³, so a 1% error in r gives a **3%** error in V).

## Significant figures
- **Significant figures (s.f.)** are the digits in a number that are known reliably plus the first uncertain digit. Rules:
  - all **non-zero digits** are significant (2.36 has 3 s.f.);
  - **zeros between** non-zero digits are significant (1005 has 4 s.f.);
  - **leading zeros** (to the left of the first non-zero digit) are **not** significant (0.0034 has **2 s.f.**);
  - **trailing zeros after a decimal point** are significant (2.50 has **3 s.f.**; 0.0500 has 3 s.f.);
  - trailing zeros in a whole number without a decimal point are ambiguous (1500 may be 2, 3 or 4 s.f.): use standard form to show them (1.50 × 10³ has 3 s.f.).
- **In calculations:** give the answer to the **same number of significant figures as the least precise** quantity used (multiplication/division). E.g. 2.5 × 3.14159 = 7.853975 → **7.9** (2 s.f.).
- **Rounding:** 3.14159 to 3 s.f. = 3.14; 0.004567 to 2 s.f. = 0.0046; 25.65 to 3 s.f. = 25.7.
- A reading such as **2.36 cm** from a vernier caliper has 3 s.f.; the instrument's precision decides the number of significant figures you can record.

## Standard form (scientific notation)
- A number in standard form is written as **A × 10ⁿ**, where **1 ≤ A < 10** and n is an integer. E.g. 3 400 000 = **3.4 × 10⁶**; 0.000 25 = **2.5 × 10⁻⁴**; speed of light = 3.0 × 10⁸ m s⁻¹; charge of an electron = 1.6 × 10⁻¹⁹ C; mass of an electron = 9.1 × 10⁻³¹ kg.
- **Order of magnitude:** the power of ten nearest to the number (e.g. 3.4 × 10⁶ is of order 10⁶).
- Rules: multiplying, add the powers (10³ × 10⁴ = 10⁷); dividing, subtract (10⁸ ÷ 10² = 10⁶).

## Common traps
- **Force MLT⁻²; work/energy ML²T⁻²; power ML²T⁻³; pressure ML⁻¹T⁻²; momentum MLT⁻¹; density ML⁻³.**
- **Each term of an equation must have the same dimensions**; numbers like ½ and 2π have none.
- **Systematic errors are not removed by averaging; random errors are.**
- **Accuracy = closeness to the true value; precision = closeness of repeated readings.**
- **Leading zeros are not significant; trailing zeros after the decimal point are.** 0.0034 → 2 s.f.; 2.50 → 3 s.f.
- **Percentage error = (error ÷ value) × 100**; powers multiply the percentage error (r³ → 3×).
- **Standard form: 1 ≤ A < 10.**

## Quick revision
- Dimensions [M], [L], [T]; dimensional formulas of common quantities.
- Uses: checking equations, deriving relationships (T = k√(l/g)), finding units of constants; limitations.
- Accuracy vs precision; systematic, random, parallax and zero errors.
- Absolute, relative and percentage errors.
- Significant figures and rounding; standard form; order of magnitude.

=== Easy ways to remember ===
## In one minute
- **Dimensions = the quantity written in M, L and T**: force is MLT⁻², energy ML²T⁻².
- An equation is right only if **both sides have the same dimensions**.
- **Repeat and average** to beat random errors; **check the zero** to beat systematic ones.

=== Step: Dimensions of quantities ===
## Dimensions 🧠 "Force = MLT⁻²; add an L for energy; take a T for power"
- Velocity **LT⁻¹**, acceleration **LT⁻²**, density **ML⁻³**.
- **Force MLT⁻²**, momentum **MLT⁻¹**.
- **Energy/work ML²T⁻²** (force × length), **power ML²T⁻³** (energy ÷ time).
- **Pressure ML⁻¹T⁻²** (force ÷ area). Strain, refractive index: **no dimensions**.

=== Step: Using dimensions ===
## Using them 🧠 "Same on both sides, or it's wrong"
- Check: \(v = u + at\) → \(LT^{-1} = LT^{-1} + (LT^{-2})(T)\) ✓.
- Derive: T = k lˣ mʸ gᶻ → **\(x = \tfrac{1}{2}, y = 0, z = -\tfrac{1}{2}\)** → \(T = k\sqrt{l/g}\).
- Find units of constants (G: N m² kg⁻²).
- Can't find ½ or 2π, can't handle sin, log or sums.

=== Step: Errors and accuracy ===
## Errors 🧠 "Systematic = Same every time; Random = Roll of the dice"
- **Accuracy:** near the true value. **Precision:** readings agree with each other.
- **Systematic** (zero error, bad calibration): fix the instrument; averaging won't help.
- **Random** (reaction time, judging): **average many readings**.
- **% error = error ÷ value × 100**: 0.1 ÷ 25.0 = **0.4%**; r³ triples the % error.

=== Step: Significant figures and standard form ===
## Figures 🧠 "Leading zeros Lie; trailing zeros after the point Tell the truth"
- 0.0034 → **2 s.f.**; 2.50 → **3 s.f.**; 1005 → 4 s.f.
- Answer to the **fewest s.f.** of the data: 2.5 × 3.14159 → **7.9**.
- **Standard form A × 10ⁿ, 1 ≤ A < 10**: 0.00025 = **2.5 × 10⁻⁴**; 3 400 000 = 3.4 × 10⁶.

## Quick summary
- Dimensional formulas; checking and deriving equations.
- Accuracy, precision, systematic and random errors; percentage error.
- Significant figures; standard form.

## Quick revision: memory hooks
- 🧠 **"Force is MLT⁻² — 'My Little Tiger squared away'."**
- 🧠 **"Energy, work and torque all wear ML²T⁻²."**
- 🧠 **"Momentum and impulse are twins (MLT⁻¹)."**
- 🧠 **"Power is energy per second: ML²T⁻³."**
- 🧠 **"Ratios have no dimensions"** (efficiency, RD, strain, refractive index).
- 🧠 **"Move together, no parallax."**
"""

N['Scalars and vectors'] = r"""
## Scalars and vectors
- A **scalar quantity** has **magnitude (size) only**: mass, length, distance, time, speed, temperature, energy, work, power, density, volume, pressure, electric charge, electric potential, frequency, heat, area.
- A **vector quantity** has **both magnitude and direction**: **displacement, velocity, acceleration, force, weight, momentum, impulse, tension, upthrust, friction, electric field intensity, magnetic flux density, gravitational field strength, moment/torque**.
- Scalars add by ordinary arithmetic (2 kg + 3 kg = 5 kg). **Vectors add by the vector (geometric) law**, taking direction into account.
- A vector is represented by a **straight line with an arrow**: its **length (to scale)** shows the magnitude and the **arrow** shows the direction.

## Adding vectors (resultant)
- The **resultant** of two or more vectors is the **single vector that has the same effect** as all of them acting together. The **equilibrant** is the single vector that **balances** them: it is **equal in magnitude and opposite in direction to the resultant**.
- **Vectors in the same direction:** add: 3 N east + 4 N east = **7 N east**.
- **Vectors in opposite directions:** subtract: 7 N east + 4 N west = **3 N east**.
- **Two vectors at right angles:** use **Pythagoras' theorem**: **\(R = \sqrt{A^{2} + B^{2}}\)**, direction **\(\tan \theta = B \div A\)**.
  - Example: a boy walks 3 km east then 4 km north: displacement = √(3² + 4²) = **5 km**, at tan⁻¹(4/3) = **53.1° north of east** (N 36.9° E).
- **Two vectors at any angle θ (parallelogram law):** "if two vectors acting at a point are represented in magnitude and direction by the adjacent sides of a parallelogram, their resultant is represented by the **diagonal** of the parallelogram drawn from that point." **\(R^{2} = A^{2} + B^{2} + 2AB \cos \theta\)** (θ = angle between the vectors).
  - Example: forces of 3 N and 5 N at 60°: R² = 9 + 25 + 2(3)(5)(0.5) = 49 → **R = 7 N**.
  - **Range of the resultant:** the resultant of A and B lies between **(A − B)** (opposite) and **(A + B)** (same direction). Two forces of 6 N and 8 N can have a resultant anywhere from **2 N to 14 N** (10 N at right angles).
- **Triangle law (head-to-tail):** draw the second vector starting from the head of the first; the resultant joins the tail of the first to the head of the second. For more vectors, the **polygon law** (head to tail in order).
- **Graphical method:** draw to a chosen scale (e.g. 1 cm = 1 N) with a ruler and protractor, then measure the resultant.

## Resolution of vectors
- **Resolving** a vector means **splitting it into two perpendicular components** (usually horizontal and vertical) that together have the same effect.
- A vector **F** at an angle **θ to the horizontal** has:
  - **horizontal component Fₓ = F cos θ**;
  - **vertical component F_y = F sin θ**.
  - Check: F = √(Fₓ² + F_y²); tan θ = F_y ÷ Fₓ.
- **Examples:**
  - A force of 20 N at 30° to the horizontal: horizontal = 20 cos 30° = **17.3 N**; vertical = 20 sin 30° = **10 N**.
  - A box pulled by a rope with 50 N at 60° to the ground: the useful horizontal pull = 50 cos 60° = **25 N**.
  - A body of weight W on an **inclined plane** at angle θ: component **down the plane = W sin θ**; component **perpendicular (into) the plane = W cos θ** (balanced by the normal reaction).
  - **Projectile:** initial velocity u at angle θ → horizontal u cos θ, vertical u sin θ.
- **Finding the resultant of several forces by resolution:** resolve each force into x and y components, add all x components (ΣFₓ) and all y components (ΣF_y), then **R = √((ΣFₓ)² + (ΣF_y)²)** and **tan α = ΣF_y ÷ ΣFₓ**.

## Relative velocity
- The **velocity of A relative to B** is the velocity A appears to have to an observer moving with B: **v_AB = v_A − v_B** (vector subtraction).
  - **Same direction:** subtract: car A at 80 km/h overtaking car B at 60 km/h (same direction) → A relative to B = **20 km/h** forward.
  - **Opposite directions:** add: two cars approaching each other at 50 km/h and 70 km/h → relative speed = **120 km/h**.
  - **At right angles:** use Pythagoras: rain falling vertically at 4 m/s seen by a man running at 3 m/s → the rain appears to fall at √(4² + 3²) = **5 m/s**, slanting towards him (so he tilts his umbrella forward).
- **River crossing:** a boat moving at v (relative to water) across a river flowing at u:
  - if it is pointed **straight across**, its resultant velocity = √(v² + u²) and it lands **downstream**; time to cross = width ÷ v; drift downstream = u × time;
  - to reach the point **directly opposite**, it must be pointed **upstream** at an angle θ to the bank such that **\(\cos \theta = u \div v\)** (or sin α = u/v with the normal), and its speed across = √(v² − u²).
  - Example: river 60 m wide flowing at 3 m/s, boat 4 m/s pointed straight across: time = 60 ÷ 4 = **15 s**; drift = 3 × 15 = **45 m** downstream; resultant speed = **5 m/s**.
- **Aircraft in a crosswind:** the same idea (air velocity + wind velocity = ground velocity).

## Common traps
- **Speed, distance, mass, energy, work, power, pressure, temperature are scalars; velocity, displacement, force, momentum, acceleration are vectors.**
- **Resultant of perpendicular vectors = √(A² + B²)** (3 and 4 → 5).
- **\(R^{2} = A^{2} + B^{2} + 2AB \cos \theta\)** (θ = angle between them); the resultant lies between |A − B| and A + B.
- **Horizontal component F cos θ, vertical F sin θ** (θ measured from the horizontal).
- **Inclined plane: W sin θ down the slope, W cos θ into the slope.**
- **Equilibrant = equal and opposite to the resultant.**
- **Relative velocity: same direction subtract, opposite directions add.**

## Quick revision
- Scalars vs vectors with examples; vector representation.
- Resultant and equilibrant; addition in a line, at right angles (Pythagoras), at any angle (parallelogram law, cosine formula); triangle and polygon laws; graphical method.
- Resolution: F cos θ and F sin θ; inclined planes; resultant by components.
- Relative velocity: same and opposite directions, right angles (rain, river crossing).

=== Easy ways to remember ===
## In one minute
- **Vectors have direction**, so you add them by **drawing** (head to tail) or by **Pythagoras/cosine rule**, not by simple addition.
- **cos goes with the side next to the angle (horizontal), sin with the side opposite (vertical).**
- Relative velocity: **same way subtract, opposite way add**.

=== Step: Scalar or vector? ===
## Two kinds 🧠 "Vectors have a Venue (direction)"
- **Scalars:** mass, distance, speed, time, energy, work, power, pressure, temperature, charge.
- **Vectors:** displacement, velocity, acceleration, force, weight, momentum, impulse, field strength.
- Drawn as an **arrow**: length = size, arrow = direction.

=== Step: Finding the resultant ===
## Resultant 🧠 "Same way add, opposite way subtract, right angles Pythagoras"
- 3 N + 4 N same way = **7 N**; opposite = **1 N**; at 90° = **5 N**.
- **Any angle:** R² = A² + B² + 2AB cos θ (3 N and 5 N at 60° → **7 N**).
- Resultant lies between **A − B and A + B** (6 N and 8 N → 2 to 14 N).
- **Equilibrant** = same size, opposite direction to the resultant.

=== Step: Resolving vectors ===
## Components 🧠 "Cos is Close (next to the angle), Sin is Separate (opposite)"
- **Horizontal = F cos θ; vertical = F sin θ.**
- 20 N at 30°: **17.3 N** across, **10 N** up.
- **Slope:** W sin θ down the slope, W cos θ into it.
- Many forces: add all x parts, add all y parts, then Pythagoras.

=== Step: Relative velocity ===
## Relative velocity 🧠 "Chasing? Subtract. Meeting? Add."
- Same direction: 80 − 60 = **20 km/h**. Opposite: 50 + 70 = **120 km/h**.
- Rain 4 m/s down, man runs 3 m/s → rain seems **5 m/s** slanted.
- **River:** boat 4 m/s straight across a 3 m/s river, 60 m wide → 15 s, drifts **45 m**, resultant **5 m/s**.
- To go straight across, point **upstream**.

## Quick summary
- Scalars and vectors.
- Resultant: in line, right angles, any angle; equilibrant.
- Resolution: F cos θ, F sin θ.
- Relative velocity and river crossing.

## Quick revision: memory hooks
- 🧠 **"Vector = Value + Vane (direction)."**
- 🧠 **"Energy, Potential, Mass, Time — the scalar club; Force, Momentum, Torque — the vector club."**
- 🧠 **"Right angles, Pythagoras; direction by tan."**
- 🧠 **"3-4-5 boats"** (30 and 40 make 50).
- 🧠 **"Same way subtract for relative speed."**
"""

N['Position, distance and displacement'] = r"""
## Position and frames of reference
- The **position** of a body is its location relative to a chosen fixed point (the **origin** or reference point).
- A **frame of reference** is a set of axes (a coordinate system) attached to an observer, relative to which positions and motion are described. Motion is **relative**: a passenger sitting in a moving bus is at rest relative to the bus but moving relative to the road.
- **Coordinates:**
  - in **one dimension** (a straight line), position is given by a single number with a sign: e.g. x = +5 m (5 m to the right of the origin) or x = −3 m;
  - in **two dimensions** (a plane), by **Cartesian coordinates (x, y)**, e.g. (3, 4) m, or by **polar coordinates (r, θ)**: a distance r from the origin and an angle θ from a reference direction (e.g. 5 m at 53° north of east). Conversion: **\(x = r \cos \theta\), \(y = r \sin \theta\)**; **\(r = \sqrt{x^{2} + y^{2}}\)**, **\(\tan \theta = y \div x\)**;
  - in **three dimensions**, (x, y, z).
- On the **earth's surface**, position is given by **latitude and longitude**, or by **bearings** (compass directions measured clockwise from north, e.g. 060°) and distances.

## Distance and displacement
- **Distance** is the **total length of the path travelled**, regardless of direction: a **scalar**, unit metre (m).
- **Displacement** is the **distance moved in a specified direction**: the **straight-line distance from the starting point to the final position, together with its direction**: a **vector**, unit metre (m). Displacement = change in position = **final position − initial position**.

| Distance | Displacement |
|---|---|
| Scalar (magnitude only) | Vector (magnitude and direction) |
| Total path length | Shortest straight-line distance from start to finish, with direction |
| Always positive (or zero) and never decreases | Can be positive, negative or zero |
| Depends on the route taken | Depends only on the start and end points |

- The **magnitude of displacement is always less than or equal to the distance**; they are equal only for motion in a **straight line in one direction**.
- **Examples:**
  - A man walks **4 m east and then 3 m west**: distance = 4 + 3 = **7 m**; displacement = 4 − 3 = **1 m east**.
  - A girl walks **3 km north then 4 km east**: distance = **7 km**; displacement = √(3² + 4²) = **5 km**, on a bearing of tan⁻¹(4/3) = **053°** (N 53° E).
  - An athlete runs **one complete lap** of a 400 m circular track: distance = **400 m**; displacement = **zero** (back at the start).
  - Half a lap of a circular track of radius r: distance = πr; displacement = **2r** (the diameter).
  - A ball thrown vertically upward to a height of 5 m and caught at the same point: distance = **10 m**; displacement = **0**.
  - A car moves from x = +2 m to x = −6 m: displacement = −6 − 2 = **−8 m** (8 m in the negative direction).
- **Speed vs velocity** follow the same idea: **average speed = total distance ÷ total time** (scalar); **average velocity = total displacement ÷ total time** (vector). After a complete lap, average velocity = 0, though average speed is not.
  - Example: a runner completes a 400 m lap in 50 s: average speed = **8 m/s**; average velocity = **0**.

## Displacement on graphs
- A **displacement–time graph** shows how position changes: its **slope (gradient) = velocity**. A horizontal line means the body is at rest; a straight sloping line means constant velocity; a curve means changing velocity (acceleration). (See "Linear motion".)
- The **area under a velocity–time graph = displacement** (area below the time axis counts as negative displacement); the total area (all positive) gives the distance.

## Common traps
- **Distance is scalar (total path); displacement is vector (straight line start → finish, with direction).**
- **After a complete circle/round trip, displacement = 0** but distance is not.
- **|Displacement| ≤ distance.** They are equal only for straight-line motion in one direction.
- **Perpendicular legs → displacement by Pythagoras** (3 and 4 → 5), with a direction (bearing).
- **Average speed = distance ÷ time; average velocity = displacement ÷ time.**
- Motion depends on the **frame of reference**.

## Quick revision
- Position relative to an origin; frames of reference; coordinates (x, y), polar (r, θ), bearings.
- Distance (scalar) vs displacement (vector); table of differences.
- Worked examples: back-and-forth, right angles, circular laps, vertical throws.
- Average speed vs average velocity; graphs.

=== Easy ways to remember ===
## In one minute
- **Distance = how far you walked; displacement = how far you are from where you started, and in which direction.**
- Go round and come back: **distance big, displacement zero**.
- **Position is always measured from a chosen origin** in a chosen frame of reference.

=== Step: Position and frames of reference ===
## Position 🧠 "Where am I? Depends who's watching"
- Position = location **from an origin**; motion is **relative** to a frame of reference (a passenger is at rest in the bus, moving on the road).
- 1-D: x = +5 m or −3 m. 2-D: **(x, y)** or **(r, θ)** with **\(x = r \cos \theta\), \(y = r \sin \theta\)**, r = √(x² + y²).
- On earth: latitude/longitude or **bearings** (clockwise from north).

=== Step: Distance vs displacement ===
## Distance and displacement 🧠 "Distance Drifts along the path; Displacement Darts straight"
- **Distance:** total path, **scalar**. **Displacement:** straight line start → end + direction, **vector**.
- 4 m east then 3 m west: distance **7 m**, displacement **1 m east**.
- 3 km north then 4 km east: distance **7 km**, displacement **5 km** on bearing **053°**.
- One lap of 400 m: distance **400 m**, displacement **0**. Half a lap: displacement = **diameter**.

=== Step: Speed, velocity and graphs ===
## Using them 🧠 "Speed uses distance, Velocity uses displacement"
- **Average speed = distance ÷ time; average velocity = displacement ÷ time.**
- 400 m lap in 50 s: speed **8 m/s**, velocity **0**.
- Displacement–time graph: **slope = velocity**.
- Velocity–time graph: **area = displacement**.

## Quick summary
- Position, origin, frame of reference, coordinates.
- Distance (scalar) vs displacement (vector).
- Average speed vs average velocity; graphs.

## Quick revision: memory hooks
- 🧠 **"Distance is the Diary of the whole trip; Displacement is the Direct line home."**
- 🧠 **"Full circle, zero displacement."**
- 🧠 **"3-4-5 walk."**
"""
