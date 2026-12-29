"""Physics notes: waves (production, classification, properties) and sound."""

N = {}

N['Production and propagation'] = r"""
## Wave motion
- A **wave** is a **disturbance that travels through a medium (or through space), transferring energy from one point to another without the medium itself moving along** with the wave. The particles of the medium only **vibrate (oscillate) about their mean (rest) positions**.
- **Waves transfer energy, not matter.** E.g. a cork floating on a pond **bobs up and down** as ripples pass, but does not move along with the waves; a stadium "Mexican wave" travels around while each spectator stays in place.
- **Sources of waves are vibrating (oscillating) systems:** a stone dropped in water, a vibrating tuning fork, a plucked guitar string, a loudspeaker cone, a vibrating spring or rope shaken at one end, oscillating electric charges (in a radio aerial) produce electromagnetic waves, earthquakes produce seismic waves.

## Particle motion vs wave motion
- **Particle (medium) motion:** each particle vibrates **to and fro (or up and down) about a fixed mean position**, with S.H.M. (in the simplest case); the particles do not travel with the wave.
- **Wave motion:** the **disturbance (the wave shape and its energy) travels** through the medium from particle to particle, each particle passing the motion on to its neighbour slightly later (with a **phase lag**).

| Particle motion | Wave motion |
|---|---|
| Particles oscillate about fixed positions | The disturbance travels forward |
| No net movement of particles | Energy is carried from place to place |
| Speed of a particle varies (max at the centre) | Wave speed is constant in a given medium |

## Waves as energy transfer
- Waves carry **energy**: sea waves erode coasts and can drive wave-power machines; sound waves make eardrums vibrate and can shatter glass; **light and heat from the sun** reach the earth by electromagnetic waves; seismic waves destroy buildings; microwaves cook food; radio waves carry information.
- The energy carried depends on the **amplitude** (∝ A²) and the frequency. As waves spread out from a point source, their intensity falls (∝ 1/r² for spherical waves).

## Terms used to describe waves
- **Amplitude (A):** the **maximum displacement** of a particle from its rest position (m). The **energy (intensity) of a wave ∝ amplitude²**.
- **Wavelength (λ, lambda):** the **distance between two successive particles in the same phase** (e.g. two neighbouring **crests** or two neighbouring **troughs**, or two compressions); unit **m**.
- **Crest:** the highest point of a transverse wave; **trough:** the lowest point.
- **Period (T):** the **time for one complete oscillation** of a particle (or for the wave to travel one wavelength); unit s.
- **Frequency (f):** the **number of complete oscillations (waves) per second**; unit the **hertz (Hz)**; **\(f = 1/T\)**.
- **Wave speed (velocity, v):** the **distance travelled by the wave per second**.
- **Phase:** the stage of an oscillation that a particle has reached; particles one wavelength apart are **in phase**; particles half a wavelength apart are **out of phase** (antiphase: phase difference **π rad (180°)**).
- **Wavefront:** a line (or surface) joining points of the wave in the same phase (e.g. along a crest); a **ray** shows the direction of travel and is perpendicular to the wavefronts.

## The wave equation: v = fλ
- **\(v = f\lambda\)** (wave speed = frequency × wavelength), because in one period T the wave travels one wavelength: \(v = \lambda /T = f\lambda\).
- **Worked examples:**
  - a wave of frequency 50 Hz has a wavelength of 4 m: v = 50 × 4 = **200 m/s**;
  - **radio waves** (speed 3 × 10⁸ m/s) of frequency 100 MHz (1 × 10⁸ Hz): λ = 3 × 10⁸ ÷ 10⁸ = **3 m**;
  - a sound wave in air (v = 340 m/s) of frequency 256 Hz: λ = 340 ÷ 256 ≈ **1.33 m**;
  - **ripples**: 20 waves pass a point in 4 s and the distance between crests is 5 cm: f = 5 Hz; v = 5 × 0.05 = **0.25 m/s**;
  - a wave has a period of 0.02 s and travels at 10 m/s: f = 50 Hz; λ = 10 ÷ 50 = **0.2 m**;
  - **distance between a crest and the next trough = λ/2**; between 5 successive crests = 4λ.
- **When a wave passes from one medium into another, its frequency stays the same** (set by the source), but its **speed and wavelength change** (refraction).
- **Displacement–distance graph** (a snapshot of the wave at an instant) shows the **wavelength and amplitude**; a **displacement–time graph** (for one particle) shows the **period and amplitude**.

## Reading wave graphs and counting waves
- **Displacement–distance graph** (a snapshot): count complete cycles across the marked distance; **λ = distance ÷ cycles**, then f = v/λ (or in one step, **f = v × cycles ÷ distance**). The height of a crest above the centre line is the amplitude.
- **Displacement–time graph** (one particle): the time for one cycle is the **period T**; f = 1/T = cycles ÷ time; \(\lambda = vT\).
- **n successive crests or troughs span (n − 1)λ**; crest to the next trough is λ/2.
- **n waves pass a point in t seconds → \(f = n/t\).** A boat: a crest arrives every T = λ/v seconds; it receives f = v/λ waves per second.
- Two waves drawn on the same time axis: the one with more cycles across the same width has the higher frequency, in proportion.

## Phase difference, wave number, wave vector and the progressive wave equation
- **Phase difference** between two points a distance x apart on the same wave: **\(\phi = 2\pi x \div \lambda\)** (radians). E.g. points λ/4 apart differ in phase by **π/2 (90°)**; λ/2 apart, by **π (180°)**; λ apart, by **2π (in phase)**.
  - Example: on a wave of wavelength 2 m, two points 0.5 m apart have φ = 2π × 0.5 ÷ 2 = **π/2 rad**.
  - Phase difference in time: \(\phi = 2\pi t/T\).
- **Wave number (k)** (propagation constant) = **2π ÷ λ** (rad/m) (also used: the number of waves per metre = 1/λ). **Wave vector** k: a vector of magnitude 2π/λ pointing in the **direction of propagation** of the wave.
- **Angular frequency ω = 2πf = 2π/T**; so **\(v = \omega \div k\)**.
- **The progressive (travelling) wave equation:** the displacement y of a particle at distance x from the origin at time t, for a wave moving in the **+x direction**:
  - **y = A sin(ωt − kx) = A sin 2π(ft − x/λ) = A sin (2π/λ)(vt − x)**;
  - for a wave moving in the −x direction: y = A sin(ωt + kx).
- **Worked example:** a wave is described by **y = 0.05 sin(200πt − 0.5πx)** (SI units): amplitude A = **0.05 m**; \(\omega = 200\pi\) → f = ω/2π = **100 Hz**; \(k = 0.5\pi\) → λ = 2π/k = **4 m**; speed v = fλ = ω/k = **400 m/s**; moving in the **+x** direction.
- Another: y = 4 sin(2πt − πx/10) cm: A = 4 cm; f = 1 Hz; λ = 20 cm; v = 20 cm/s.

## Common traps
- **Waves transfer energy, not matter**; the medium only vibrates.
- **\(v = f\lambda\)**; **\(f = 1/T\)**; frequency doesn't change when a wave enters a new medium.
- **Wavelength = crest to crest**; **crest to trough = λ/2**.
- **Phase difference = 2πx/λ**: λ/2 apart → π (antiphase); λ apart → in phase.
- **\(k = 2\pi /\lambda\), \(\omega = 2\pi f\), \(v = \omega /k\).**
- **y = A sin(ωt − kx)**: read A, ω (→ f), k (→ λ) straight from the equation.
- **Energy ∝ amplitude²** (double A → 4× energy).
- Convert MHz → Hz (×10⁶) and cm → m.

## Quick revision
- Wave motion; vibrating sources; energy transfer.
- Particle motion vs wave motion.
- Amplitude, wavelength, crest, trough, period, frequency, speed, phase, wavefront.
- \(v = f\lambda\); worked examples (radio, sound, ripples).
- Phase difference, wave number, wave vector, angular frequency; progressive wave equation y = A sin(ωt − kx).
- Waves carry energy; intensity ∝ A².

=== Easy ways to remember ===
## In one minute
- **A wave moves energy, not stuff:** the cork bobs up and down, the wave goes on.
- **\(v = f\lambda\)** and **\(T = 1/f\)**. Entering a new medium, **f stays**; v and λ change together.
- **Distance on the axis → wavelength; time on the axis → period.**
- **y = A sin(ωt − kx): \(f = \omega /2\pi\), \(\lambda = 2\pi /k\), \(v = \omega /k\).**

=== Step: What a wave is ===
## Waves 🧠 "The cork bobs, the wave goes"
- 🧠 **Energy, not stuff:** the disturbance travels; the medium only vibrates about its rest position.
- 🧠 **No vibration, no wave:** every source vibrates: fork, string, speaker cone, stone in water, charges in an aerial, earthquakes.
- Proof that matter doesn't travel: a **cork on a pond bobs up and down** but stays put; in a stadium "Mexican wave" each spectator stays in their seat.
- **Energy carried ∝ amplitude²**: double the amplitude → 4 × the energy. Spreading from a point source, intensity falls with distance.
- Waves do work: sea waves erode coasts, sound makes eardrums vibrate, sunlight reaches us as EM waves.
- **Watch out:** "the property propagated by a wave" is **energy** (not frequency, amplitude or the particles).

=== Step: The words for waves ===
## Wave terms 🧠 "Amplitude = how High, Wavelength = how Long, Frequency = how Often"
- **Amplitude (A):** maximum displacement from the rest (centre) line, in m. 🧠 Measured from the Axis; crest-to-trough = 2A.
- **Wavelength (λ):** distance between two neighbouring particles **in the same phase**: crest to crest, trough to trough, compression to compression.
- **Crest** = highest point; **trough** = lowest point. Crest to the next trough = **λ/2**.
- 🧠 **Fence posts:** n successive crests (or troughs) span **(n − 1)λ**. ⚡ 3 successive troughs 15 m apart → λ = 7.5 m.
- 🧠 **f and T are opposites:** \(f = 1/T\). ⚡ T = 0.02 s → f = 50 Hz.
- 🧠 **Whole wave = in step, half wave = opposite:** λ apart → in phase; λ/2 apart → antiphase (180°).
- 🧠 **Fronts across, rays along:** wavefronts join points in step; rays point the way the wave travels, at 90° to the fronts.
- **Watch out:** "maximum displacement" → amplitude; "inverse of the time for one cycle" → frequency; "distance between two successive troughs" → one wavelength.

=== Step: v = fλ ===
## The wave equation 🧠 Triangle: v on top, f × λ below
- **\(v = f\lambda\)**, because a wave moves one wavelength in one period: \(v = \lambda /T\).
- Rearranged: **\(f = v/\lambda\), \(\lambda = v/f\), \(T = 1/f = \lambda /v\)**. ⚡ v = 360 m/s, λ = 60 m → T = 60 ÷ 360 = **0.17 s**.
- **Units first:** cm → m, kHz × 10³, MHz × 10⁶. ⚡ crests 25 cm apart at 20 m/s → f = 20 ÷ 0.25 = **80 Hz**.
- **Radio and light:** \(\lambda = 3 \times 10^{8} \div f\). ⚡ 800 kHz → **375 m**. Same speed: **\(\lambda \propto 1/f\)**; ⚡ 1500 m at 200 kHz → at 1000 kHz, **300 m**.
- **Counting waves:** n waves pass in t seconds → **\(f = n/t\)**. ⚡ 60 waves in 4 s → 15 Hz; λ = 7.5 m → v = **112.5 m/s**.
- A cork making n complete up-and-down movements a second → that is f. ⚡ 4 a second, crests 0.25 m apart → v = **1 m/s**.
- Wave travels d in t → v = d/t, then f = v/λ. ⚡ 50 cm in 2 s, crests 5 cm apart → f = **5 Hz**.
- **Boat questions:** "how often does a crest arrive?" = **\(T = \lambda /v\)**; "at what rate are waves received?" = **\(f = v/\lambda\)**. ⚡ Crests 100 m apart at 25 m/s → every **4 s**.
- 🧠 **The Source Sets f, the Medium Moves v and λ:** entering a slower medium, f stays the same while v and λ both fall.
- **Octave:** one octave higher = 2f, lower = f/2. ⚡ An octave below 256 Hz is 128 Hz; at 352 m/s, λ = **2.75 m**.

=== Step: Reading wave diagrams ===
## Wave graphs 🧠 "Distance on the axis → λ; time on the axis → T"
- **First look at the horizontal axis.** Distance (m, cm) → the graph is a snapshot and shows **λ and A**. Time (s) → it follows one particle and shows **T and A**.
- **Count complete cycles** (one crest + one trough = 1 cycle; or crest to the next crest).
- **Distance axis:** **λ = distance ÷ cycles**, then **\(f = v/\lambda\)**. Fast way: **f = (v × cycles) ÷ distance**. ⚡ 3 cycles across 3.6 m, v = 300 m/s → f = 300 × 3 ÷ 3.6 = **250 Hz**.
- **Time axis:** **T = time ÷ cycles, f = cycles ÷ time**, then λ = v × T. ⚡ 5 cycles in 2.5 × 10⁻³ s → f = **2000 Hz**.
- "Distance between two particles in phase" on a time graph = **\(\lambda = v \times T\)**. ⚡ T = 0.02 s, v = 250 m/s → **5 m**.
- **Two waves on the same axes:** compare the cycles over the same width; f_Y = f_X × (cycles of Y ÷ cycles of X). ⚡ X has 2 cycles, Y has 5, f_X = 30 Hz → f_Y = **75 Hz**.
- **Amplitude** = centre line to crest (read the scale!). Crest-to-trough height is 2A.
- **Points in phase:** same height **and** moving the same way, a whole λ apart (crest and next crest). **180° out of phase:** λ/2 apart (crest and trough).
- **Watch out:** half cycles count: 2½ waves across 50 cm → λ = 50 ÷ 2.5 = **20 cm**.

=== Step: Phase and the progressive wave equation ===
## y = A sin(ωt − kx) 🧠 "v is OK" (v = ω/k)
- **Read off:** A = number in front; ω = number with t; k = number with x.
- **\(f = \omega /2\pi\), \(\lambda = 2\pi /k\), \(v = \omega /k\).** ⚡ y = 4 sin(100πt − 50πx) → f = **50 Hz**, λ = **0.04 m**, v = **2 m/s**.
- ⚡ y = 0.05 sin(200πt − 0.5πx) → A = 0.05 m, f = 100 Hz, λ = 4 m, v = 400 m/s.
- **Other forms:** 🧠 "Under t sits T, under x sits λ": \(y = 2 \sin 2\pi (t/0.01 - x/30)\) → T = **0.01 s**, λ = 30 cm. In y = 15 sin (2π/5)(60t − x), λ = **5 m** and v = 60 m/s.
- **Wave number k = 2π/λ**; angular frequency ω = 2πf = 2π/T.
- **Direction:** (ωt − kx) moves in **+x**; (ωt + kx) moves in **−x**.
- **Phase difference φ = 2πx/λ** (\(= 360^\circ \times x/\lambda\)). 🧠 Phase follows the fraction. ⚡ λ = 50 cm, x = 20 cm → φ = **4π/5**.
- From an equation, **\(\phi = kx\)**, then remove whole 2π's. ⚡ k = π/34 per cm, x = 153 cm → 4.5π → same as **π/2 (90°)**.
- **Writing an equation:** \(y = A \sin 2\pi (ft - x/\lambda )\). ⚡ A = 0.15 m, f = 550 Hz, λ = 0.01 m → \(y = 0.15 \sin 2\pi (550t - 100x)\).

## Quick summary
- A wave carries energy, not matter; particles vibrate in place.
- Amplitude, wavelength, period, frequency, phase, wavefront; n crests span (n − 1)λ.
- \(v = f\lambda\), \(T = 1/f\); frequency is fixed by the source.
- Distance graph → λ; time graph → T; count cycles.
- y = A sin(ωt − kx): \(f = \omega /2\pi\), \(\lambda = 2\pi /k\), \(v = \omega /k\); \(\phi = 2\pi x/\lambda\).

## Quick revision: memory hooks
- 🧠 **"The cork bobs, the wave goes"**: particles vibrate in place; only the energy travels.
- 🧠 **"The Source Sets f, the Medium Moves v and λ"**: a new medium never changes the frequency.
- 🧠 **Triangle:** v on top, f × λ underneath. Cover the one you want: \(v = f\lambda\), \(f = v/\lambda\), \(\lambda = v/f\).
- 🧠 **"Fence posts"**: 5 crests are like 5 posts with **4 gaps**, so n crests span **(n − 1)λ**.
- 🧠 **"Half-way, half a wave"**: crest to the next trough is **λ/2**; crest to crest is λ.
- 🧠 **"A is measured from the Axis"**: amplitude is centre line to crest. Crest-to-trough is 2A.
- 🧠 **"Double the shake, four times the energy"**: energy ∝ A².
- 🧠 **"v is OK"**: v = **O**mega ÷ **K** (\(v = \omega /k\)).
- 🧠 **"Under t sits T, under x sits λ"**: in y = A sin 2π(t/T − x/λ), read T and λ straight off.
- 🧠 **"Phase follows the fraction"**: φ = (x/λ) × 360°. A quarter wave → 90°, half → 180°, whole → 360° (in phase).

## Quick revision: relationships
- f and T: **\(f = 1/T\)** (bigger f, shorter T).
- Same speed: **\(\lambda \propto 1/f\)** (double f → half λ). Same frequency: **\(\lambda \propto v\)**.
- \(\omega = 2\pi f\), \(k = 2\pi /\lambda\), \(v = f\lambda = \omega /k\).
- Radio and light: λ × f = **3 × 10⁸ m/s**.
"""

N['Classification'] = r"""
## Mechanical and electromagnetic waves
- **Mechanical waves** need a **material medium** (solid, liquid or gas) to travel through; they **cannot travel through a vacuum**. They are produced by vibrating matter. Examples: **sound waves**, **water waves (ripples)**, **waves on strings, ropes and springs**, **seismic (earthquake) waves**.
- **Electromagnetic (e.m.) waves** **do not need a material medium**: they **can travel through a vacuum** at the **speed of light, c = 3 × 10⁸ m/s**. They consist of **oscillating electric and magnetic fields at right angles** to each other and to the direction of travel (so they are **transverse**). Examples: **radio waves, microwaves, infrared, visible light, ultraviolet, X-rays, gamma rays** (the electromagnetic spectrum).

| Mechanical waves | Electromagnetic waves |
|---|---|
| Need a material medium | Need no medium (travel in a vacuum) |
| Transverse or longitudinal | Always transverse |
| Slow (e.g. sound ≈ 340 m/s in air) | Very fast (3 × 10⁸ m/s in a vacuum) |
| Vibrating particles of matter | Oscillating electric and magnetic fields |
| Sound, water waves, waves on strings, seismic waves | Radio, microwaves, infrared, light, UV, X-rays, gamma rays |

## Transverse and longitudinal waves
- **Transverse waves:** the particles of the medium **vibrate perpendicular (at right angles)** to the direction in which the wave travels. They have **crests and troughs**. Examples: **water waves (ripples)**, **waves on a stretched string or rope** shaken up and down, waves on a slinky spring moved sideways, **all electromagnetic waves (light, radio)**, the S-waves of earthquakes.
- **Longitudinal waves:** the particles **vibrate parallel to (along)** the direction in which the wave travels. They consist of **compressions** (regions where the particles are crowded together: higher pressure and density) and **rarefactions** (regions where the particles are spread out: lower pressure and density). Examples: **sound waves** (in air, liquids and solids), waves on a **slinky spring pushed and pulled** along its length, the P-waves of earthquakes, ultrasound.
  - **Wavelength of a longitudinal wave** = the distance between **two successive compressions** (or rarefactions); the distance between a compression and the next rarefaction = λ/2.

| Transverse waves | Longitudinal waves |
|---|---|
| Particles vibrate at right angles to the direction of travel | Particles vibrate along the direction of travel |
| Crests and troughs | Compressions and rarefactions |
| Can be **polarised** | **Cannot be polarised** |
| Water waves, light, radio waves, waves on strings | Sound, slinky push-pull, P-waves |

- **Polarisation** distinguishes them: only transverse waves can be polarised (see "Characteristics/properties").

## Progressive and stationary waves
- **Progressive (travelling) waves:** waves that **travel continuously** through a medium, **carrying energy** from one place to another (all particles have the same amplitude; neighbouring particles differ in phase). E.g. ripples spreading on a pond, sound from a speaker, light.
- **Stationary (standing) waves:** formed by the **superposition (interference) of two progressive waves of the same frequency, amplitude and speed travelling in opposite directions** (usually a wave and its **reflection**). The wave pattern **does not travel**; **energy is not transferred** along the wave (it is stored).
  - **Nodes (N):** points of **zero displacement (no vibration)**, where the two waves always cancel;
  - **antinodes (A):** points of **maximum displacement (maximum amplitude)**, midway between nodes;
  - **distance between two successive nodes (or antinodes) = λ/2**; between a node and the next antinode = **λ/4**.
  - Example: a stationary wave has nodes 25 cm apart: λ = **50 cm**; if the frequency is 680 Hz, v = 680 × 0.5 = **340 m/s**.
  - All particles between two adjacent nodes vibrate **in phase**; particles in adjacent loops are in **antiphase**.

| Progressive waves | Stationary waves |
|---|---|
| The wave travels; energy is transferred | The pattern doesn't move; no energy transferred |
| All particles have the same amplitude | Amplitude varies from zero (nodes) to maximum (antinodes) |
| Neighbouring particles differ in phase | Particles between two nodes are in phase |
| No nodes or antinodes | Nodes and antinodes, λ/2 apart |

## Examples from springs, ropes, strings and the ripple tank
- **Slinky spring:** moved **side to side** → transverse waves; pushed and pulled **along its length** → longitudinal waves (compressions and rarefactions).
- **Ropes and strings:** a rope fixed at one end and shaken at the other produces progressive transverse waves, which **reflect** at the fixed end (with a **phase change of 180°**: a crest returns as a trough). At certain frequencies, the incident and reflected waves form **stationary waves** with nodes at the fixed ends (as in **guitar and violin strings**; see "Characteristics of sound waves").
  - **Melde's experiment:** a string attached to a vibrating tuning fork or vibrator forms stationary-wave loops whose number depends on the tension.
  - The speed of a wave on a string: **\(v = \sqrt{T \div \mu }\)** (T = tension, μ = mass per unit length).
- **Ripple tank:** a shallow glass-bottomed tray of water with a **vibrating dipper (motor-driven bar or ball)** making **plane** (straight bar) or **circular** (ball) **ripples**; a **lamp above** projects the wave pattern onto a screen or paper below (crests act as converging lenses and appear as **bright lines**); a **stroboscope** "freezes" the waves for study. It demonstrates **reflection** (at a barrier), **refraction** (over a glass plate: shallow water slows the waves and shortens their wavelength), **diffraction** (through a gap or around an obstacle) and **interference** (two dippers).
- **Air columns** in pipes (stationary sound waves); **Kundt's tube** (stationary sound waves in a tube make lycopodium powder collect at the nodes).

## Common traps
- **Mechanical waves need a medium; electromagnetic waves don't** (they travel in a vacuum at 3 × 10⁸ m/s).
- **Transverse: vibration ⟂ to travel (crests and troughs). Longitudinal: vibration ∥ to travel (compressions and rarefactions).**
- **Sound is longitudinal; light and all e.m. waves are transverse; water waves are (mainly) transverse.**
- **Only transverse waves can be polarised.**
- **Stationary waves: node to node = λ/2; node to antinode = λ/4**; no energy transfer.
- **Stationary waves form from two identical waves travelling in opposite directions** (usually incident + reflected).
- **Reflection at a fixed end gives a 180° phase change.**

## Quick revision
- Mechanical vs electromagnetic waves (table).
- Transverse vs longitudinal (table); compressions and rarefactions; polarisation.
- Progressive vs stationary waves (table); nodes and antinodes; node spacing λ/2.
- Springs, ropes and strings; Melde's experiment; \(v = \sqrt{T/\mu }\); the ripple tank and what it shows.

=== Easy ways to remember ===
## In one minute
- **Mechanical waves need stuff to travel through; e.m. waves don't.**
- **Transverse wiggles across (crests/troughs); longitudinal pushes along (compressions/rarefactions).**
- **Standing waves: Nodes don't move, Antinodes go wild; node to node = λ/2.**

=== Step: Mechanical vs electromagnetic ===
## Medium or not 🧠 "Sound needs Something; Light needs Nothing"
- **Mechanical:** need a medium; sound, water waves, string waves, earthquakes.
- **Electromagnetic:** travel in a **vacuum** at **3 × 10⁸ m/s**; radio → gamma; always transverse.
- That's why sound can't cross space but sunlight can.

=== Step: Transverse vs longitudinal ===
## Direction of wiggle 🧠 "Transverse = T-shaped (across); Longitudinal = Line (along)"
- **Transverse:** vibration **⟂** travel; **crests and troughs**; water waves, light, strings.
- **Longitudinal:** vibration **∥** travel; **compressions and rarefactions**; **sound**, slinky pushed.
- Longitudinal λ = compression to compression.
- **Only transverse waves can be polarised.**

=== Step: Progressive vs stationary ===
## Moving or standing 🧠 "Nodes = No motion; Antinodes = All motion"
- **Progressive:** travels, carries energy, same amplitude everywhere.
- **Stationary:** two equal waves in opposite directions; pattern stays; no energy flow.
- **Node to node = λ/2**; node to antinode = λ/4: nodes 25 cm apart → λ = **50 cm**.
- Particles between two nodes vibrate **in phase**.

=== Step: Springs, strings and the ripple tank ===
## Demonstrations 🧠 "Slinky shows both; Ripple tank shows Reflection, Refraction, Diffraction, Interference"
- **Slinky:** sideways → transverse; push–pull → longitudinal.
- **Rope fixed at one end:** reflected with a **180° phase change** → standing waves (guitar strings).
- **Wave on a string: \(v = \sqrt{T/\mu }\)**; Melde's experiment.
- **Ripple tank:** dipper, lamp, screen, stroboscope; shallow water slows the waves.

## Quick summary
- Mechanical and electromagnetic waves.
- Transverse and longitudinal waves.
- Progressive and stationary waves; nodes and antinodes.
- Demonstrations with springs, ropes, strings and ripple tanks.

## Quick revision: memory hooks
- 🧠 **"Mechanical waves Must have a medium; EM waves go Everywhere (even a vacuum)."**
- 🧠 **"Transverse = Teeth across (vibration at right angles); Longitudinal = Lined up (vibration along)."**
- 🧠 **"Light, water ripples, strings: transverse. Sound: longitudinal."**
- 🧠 **"Progressive Proceeds (carries energy along); Stationary Stays (nodes and antinodes)."**
- 🧠 **"Node = No movement; Antinode = All the movement"**; node to node = λ/2.
"""

N['Characteristics/properties'] = r"""
## The properties of waves
- All waves show **reflection**, **refraction**, **diffraction** and **interference (superposition)**. Only **transverse** waves show **polarisation**.

## Reflection
- **Reflection** is the **bouncing back of a wave when it strikes a barrier or a boundary** between two media.
- **Laws of reflection:** (1) the **angle of incidence equals the angle of reflection** (i = r, measured from the normal); (2) the incident wave, the reflected wave and the normal all lie in the **same plane**.
- **After reflection, the speed, frequency and wavelength are unchanged** (the wave stays in the same medium); only its direction changes.
- In a ripple tank: **plane waves** hitting a straight barrier reflect as plane waves at the same angle; plane waves hitting a **concave** barrier converge to a focus; circular waves from a point reflect from a straight barrier as if coming from an image point behind it.
- Examples: **echoes** (sound), mirrors (light), radar, sonar (echo-sounding), reflection of radio waves by the ionosphere, satellite dishes.

## Refraction
- **Refraction** is the **change in the direction of a wave when it passes from one medium into another** (or into a region where its speed is different), caused by a **change in its speed**.
- When a wave enters a medium where it **travels slower**, it **bends towards the normal**; faster → bends away from the normal.
- **During refraction, the frequency stays the same; the speed and wavelength change** (\(v = f\lambda , so \lambda \propto v\)).
  - In a ripple tank, **water waves slow down in shallow water** (over a glass plate), so the **wavelength becomes shorter** (wavefronts closer together) and the waves bend towards the normal.
  - Sound waves refract in air layers of different temperatures (sound is heard farther at night, when the air near the ground is cooler).
- **Snell's law:** sin i ÷ sin r = v₁ ÷ v₂ = λ₁ ÷ λ₂ = constant (the refractive index).
  - Example: water waves of wavelength 2 cm moving at 20 cm/s in deep water enter shallow water where their speed is 15 cm/s: f = 10 Hz (unchanged); new λ = 15 ÷ 10 = **1.5 cm**.

## Diffraction
- **Diffraction** is the **spreading (bending) of waves around the edges of an obstacle or through a gap (aperture)** into the region of "shadow".
- **Diffraction is greatest when the size of the gap (or obstacle) is about the same as, or smaller than, the wavelength** of the waves. A wide gap (much larger than λ) gives very little spreading.
- **Speed, frequency and wavelength are unchanged** by diffraction.
- **Examples:**
  - **sound** (long wavelength, about 0.3–3 m) **diffracts around doors, corners and walls**, so we can **hear people round a corner** even though we cannot see them (light has a tiny wavelength, about 5 × 10⁻⁷ m, so it doesn't diffract noticeably around such large objects);
  - **long-wave radio** signals diffract around hills and buildings (better reception in valleys than short waves or TV signals);
  - sea waves spreading through a harbour entrance;
  - light diffracts through very narrow slits and gratings (producing fringes), showing that light is a wave.
- **Electron diffraction** shows that electrons behave as waves.

## Superposition and interference
- **Principle of superposition:** when two or more waves meet at a point, the **resultant displacement is the (vector) sum of the individual displacements** at that point.
- **Interference** is the effect produced when two waves of the **same frequency (and a constant phase difference, i.e. from coherent sources)** overlap:
  - **constructive interference:** where the waves arrive **in phase** (crest meets crest, trough meets trough), they **reinforce**, giving a **larger amplitude** (bright fringes for light, loud sound). Occurs when the **path difference = nλ** (0, λ, 2λ, …);
  - **destructive interference:** where they arrive **in antiphase** (crest meets trough), they **cancel**, giving zero (or reduced) amplitude (dark fringes, quiet sound). Occurs when the **path difference = (n + ½)λ** (λ/2, 3λ/2, …).
- **Coherent sources** have the **same frequency** and a **constant phase difference** (e.g. two dippers driven by the same motor; two slits illuminated by the same light source; two loudspeakers driven by the same signal generator).
- **Examples:** two dippers in a ripple tank produce an interference pattern of calm lines and active lines; **Young's double-slit experiment** with light gives bright and dark fringes (fringe spacing = λD/d); walking in front of two loudspeakers playing the same note gives alternate loud and soft regions; colours of soap bubbles and oil films.
- **Stationary waves** are also a result of superposition.

## Beats
- **Beats** are the **periodic rise and fall in loudness (intensity)** heard when **two sound waves of slightly different frequencies** are sounded together (they interfere alternately constructively and destructively).
- **Beat frequency = the difference between the two frequencies: f_b = |f₁ − f₂|**.
  - Example: tuning forks of 256 Hz and 260 Hz sounded together give **4 beats per second**.
  - **Use:** **tuning musical instruments** (the string is adjusted until the beats with a standard tuning fork disappear); finding an unknown frequency. Loading a fork (with wax) **lowers** its frequency; filing its prongs raises it.
  - Example: an unknown fork gives 3 beats/s with a 512 Hz fork; when the unknown fork is loaded with wax, the beats increase: its frequency was 512 − 3 = **509 Hz** (loading lowers it further from 512).

## Plane polarisation
- **Polarisation** is the process of **restricting the vibrations of a transverse wave to one plane** (one direction perpendicular to the direction of travel).
- **Unpolarised light** (from the sun or a bulb) vibrates in **all planes** perpendicular to its direction. Passing it through a **Polaroid (polarising) filter** lets through only the vibrations in one plane: **plane-polarised light**. A second Polaroid (the **analyser**) rotated through 90° to the first **cuts the light off completely**.
- **Only transverse waves can be polarised**: this is **evidence that light (and all e.m. waves) are transverse**; sound (longitudinal) **cannot** be polarised.
- **Applications:** **Polaroid sunglasses** (reduce glare from water and roads, which reflect partly polarised light); photography filters; 3-D films; liquid crystal displays (LCDs) in calculators and phones; stress analysis in engineering (photoelasticity); TV and radio aerials aligned with the polarisation of the transmitted waves.

## The Doppler effect (qualitative)
- The **Doppler effect** is the **apparent change in the frequency (pitch) of a wave** observed when there is **relative motion between the source and the observer**.
  - When a source **approaches** the observer, the waves are **crowded together** (shorter wavelength): the observed **frequency (pitch) is higher**;
  - when the source **moves away**, the waves are spread out: the observed **frequency is lower**.
- **Examples:** the **pitch of a siren** (ambulance, police car) or a train horn **rises** as it approaches and **falls** as it passes and moves away; the sound of a racing car passing.
- **Applications:** **police radar speed traps** (measuring vehicle speeds from the change in frequency of reflected radio waves/microwaves); **Doppler ultrasound** (blood-flow measurement, foetal heartbeat); **weather radar**; **astronomy** (the **red shift** of light from distant galaxies shows they are **moving away**: evidence for the expanding universe); satellite tracking and navigation.

## Common traps
- **Reflection: \(i = r\); speed, f and λ unchanged.**
- **Refraction: change of speed → change of direction; frequency unchanged, λ changes.** Shallow water → slower, shorter λ.
- **Diffraction is greatest when the gap ≈ the wavelength**; sound bends round corners, light (tiny λ) hardly does.
- **Constructive: path difference nλ; destructive: (n + ½)λ.** Coherent sources are needed.
- **Beat frequency = f₁ − f₂**; loading a fork lowers its frequency.
- **Only transverse waves can be polarised** → light is transverse; sound can't be polarised.
- **Doppler: approaching → higher pitch; receding → lower pitch**; red shift = moving away.

## Quick revision
- Reflection: laws; unchanged quantities; ripple tank; examples.
- Refraction: change of speed; λ changes, f doesn't; Snell's law; shallow water.
- Diffraction: gap ≈ λ; sound round corners; radio waves.
- Superposition; interference (constructive and destructive, path differences); coherent sources; examples.
- Beats: f₁ − f₂; tuning; loading forks.
- Polarisation: Polaroids; proof that light is transverse; uses.
- Doppler effect: siren; radar; ultrasound; red shift.

=== Easy ways to remember ===
## In one minute
- **Four things every wave does: Reflect, Refract, Diffract, Interfere (RRDI).**
- **Polarisation only for transverse waves.**
- **Doppler: coming closer → higher pitch.**

=== Step: Reflection and refraction ===
## Bounce and bend 🧠 "Reflect = Rebound; Refract = Re-speed"
- **Reflection:** \(i = r\); nothing changes but the direction.
- **Refraction:** speed changes → direction changes; **f constant, λ changes**.
- Slower → bends **towards** the normal; shallow water slows ripples.
- 20 → 15 cm/s at 10 Hz → λ from 2 cm to **1.5 cm**.

=== Step: Diffraction ===
## Spreading 🧠 "Gap ≈ wavelength → maximum spread"
- Waves **spread round obstacles and through gaps**.
- Biggest when the **gap ≈ λ**.
- **Sound bends round corners** (long λ); light hardly does (tiny λ).
- Long-wave radio reaches valleys; electrons diffract too.

=== Step: Interference and beats ===
## Adding waves 🧠 "In step = Loud/Bright; Out of step = Quiet/Dark"
- **Superposition:** displacements add.
- **Constructive:** path difference **nλ**; **destructive:** **(n + ½)λ**; needs **coherent** sources.
- **Beats = f₁ − f₂**: 256 and 260 Hz → **4 beats/s**; used to **tune instruments**.
- Wax on a fork **lowers** its frequency.

=== Step: Polarisation and the Doppler effect ===
## Polaroid and Doppler 🧠 "Polarise = one plane only; Doppler = Nearer is higher"
- **Polarisation:** vibrations restricted to one plane; **only transverse waves** → light is transverse.
- Crossed Polaroids block light; uses: **sunglasses**, LCDs, stress analysis.
- **Doppler:** approaching siren → **higher pitch**; leaving → lower.
- Uses: **speed radar**, Doppler ultrasound, **red shift** (galaxies receding).

## Quick summary
- Reflection, refraction, diffraction.
- Superposition, interference, beats.
- Plane polarisation.
- The Doppler effect.

## Quick revision: memory hooks
- 🧠 **"RRDIP": Reflection, Refraction, Diffraction, Interference, Polarisation** — all waves do the first four; only transverse waves polarise.
- 🧠 **"Gap ≈ wavelength = big spread"** (diffraction).
- 🧠 **"In step adds, out of step cancels"** (constructive and destructive interference).
- 🧠 **"Beats = the difference"**: beat frequency = f₁ − f₂.
- 🧠 **"Polarisation proves transverse"** — sound can't be polarised.
- 🧠 **"Doppler: coming closer, pitch goes higher."**
- 🧠 **"Refraction changes speed and wavelength, never frequency."**
"""

N['Propagation of sound waves'] = r"""
## Sound needs a material medium
- **Sound** is a form of energy produced by **vibrating objects** (a tuning fork, vocal cords, a drum skin, a guitar string, a loudspeaker cone); it travels as **longitudinal (mechanical) waves** of compressions and rarefactions.
- **Sound requires a material medium** (solid, liquid or gas) for its propagation: it **cannot travel through a vacuum**.
  - **Bell-jar experiment:** an electric bell rings inside a glass jar; as the air is **pumped out**, the sound becomes **fainter and fainter** until it can hardly be heard, although the hammer is still seen striking the gong; when air is let back in, the sound returns. This shows **sound needs a medium** (and that **light**, which still passes, **does not**).
  - Astronauts on the moon (no atmosphere) communicate by radio.
- **Audible range:** humans hear frequencies from about **20 Hz to 20 000 Hz (20 kHz)**. Below 20 Hz: **infrasound** (elephants, earthquakes); above 20 kHz: **ultrasound** (bats, dolphins, dog whistles, medical scans).

## Speed of sound in solids, liquids and gases
- Sound travels **fastest in solids**, slower in liquids, and **slowest in gases**:

| Medium | Speed of sound (approx.) |
|---|---|
| Air (0 °C) | 330 m/s (about 340 m/s at room temperature) |
| Water | 1500 m/s |
| Steel/iron | 5000–6000 m/s |
| Wood | 3500–4000 m/s |
| Vacuum | Sound cannot travel |

- Sound travels faster in solids because the particles are closer and more strongly bound (more elastic); the speed in a medium depends on its **elasticity and density**: v = √(E/ρ) for solids; v = √(γP/ρ) for gases.
- Hence a person with an ear against a railway line hears an approaching train **through the rail before** hearing it through the air.
- **Factors affecting the speed of sound in air:**
  - **temperature**: the speed **increases with temperature**: **\(v \propto \sqrt{T}\)** (T in kelvin); it rises by about **0.6 m/s per °C**; e.g. if v = 330 m/s at 0 °C (273 K), at 91 °C (364 K): v = 330 × √(364/273) ≈ **381 m/s**;
  - **humidity**: sound travels **faster in damp (humid) air** (moist air is less dense);
  - **wind**: sound travels faster (and is heard farther) **downwind**;
  - **pressure does not affect** the speed of sound in air (at constant temperature, P/ρ stays constant);
  - the speed does **not** depend on frequency, wavelength or loudness.

## Measuring the speed of sound
- **Direct (open-air) method:** two observers stand a measured distance d apart (e.g. 1 km); one fires a gun (or bangs two pieces of wood); the other starts a stop watch on **seeing the flash/smoke** (light arrives almost instantly) and stops it on **hearing the bang**: **\(v = d \div t\)**. Repeat in the reverse direction and average to cancel the effect of wind.
  - Example: the bang is heard 3 s after the flash at a distance of 1020 m: v = 1020 ÷ 3 = **340 m/s**.
- **Lightning and thunder:** thunder is heard after the lightning is seen; distance = speed of sound × time delay. E.g. thunder heard 5 s after lightning: d = 340 × 5 = **1700 m**.
- **Echo method** (see below) and the **resonance tube** method (see "Characteristics of sound waves").

## Reflection of sound: echoes
- **Sound obeys the laws of reflection** (angle of incidence = angle of reflection). Hard, smooth surfaces (walls, cliffs, buildings) reflect sound well; soft, porous materials (curtains, carpets, cork, foam, egg trays) absorb it.
- An **echo** is a **reflected sound heard distinctly after the original sound**. For an echo to be heard separately, the reflected sound must reach the ear at least **0.1 s** after the original sound (the persistence of hearing); in air (v = 340 m/s) the reflecting surface must be at least **17 m** away (total path 34 m).
- **Echo calculation:** the sound travels to the reflector and back, so **\(2d = vt\) → \(d = vt \div 2\)**.
  - **Worked examples:**
    - a boy claps and hears the echo from a cliff 2 s later (v = 340 m/s): d = 340 × 2 ÷ 2 = **340 m**;
    - **speed of sound by echo:** a student stands 165 m from a wall and claps; the echo returns after 1 s: v = 2 × 165 ÷ 1 = **330 m/s**;
    - **repeated clapping:** a student claps in time with the echoes from a wall 50 m away, making 20 claps in 6 s (each echo coinciding with the next clap): time between claps = 0.3 s; v = 2 × 50 ÷ 0.3 ≈ **333 m/s**;
    - **standing between two cliffs:** a man between two cliffs fires a gun and hears the first echo after 2 s and the second after 3 s (v = 330 m/s): distances = 330 m and 495 m; the cliffs are **825 m** apart;
    - **depth of the sea (echo-sounding/SONAR):** an ultrasonic pulse from a ship returns after 0.8 s; speed in water 1500 m/s: depth = 1500 × 0.8 ÷ 2 = **600 m**.

## Reverberation
- **Reverberation** is the **persistence (prolonging) of a sound** in an enclosed space (a hall, room or church) due to **multiple reflections** from the walls, ceiling and floor, which reach the listener so quickly after the original sound (less than 0.1 s) that they **merge** with it rather than being heard as separate echoes.
- The **reverberation time** is the time for the sound to die away (fall to one-millionth of its intensity). A little reverberation makes music and speech sound **full and rich**; too much makes speech **unclear (blurred)**.
- **Reducing excessive reverberation** in halls, cinemas, studios and classrooms: cover the walls and ceilings with **sound-absorbing (porous, soft) materials** (acoustic tiles, curtains, carpets, felt, fibreboard, cork, foam), upholstered seats, and design the building's shape well (**acoustics**). An audience also absorbs sound (a hall sounds different when empty).

## Applications, advantages and disadvantages of echoes and reverberation
- **Applications/advantages of echoes:**
  - **echo-sounding (SONAR)**: finding the **depth of the sea**, locating **shoals of fish**, submarines, wrecks and icebergs;
  - **ultrasound scanning** in medicine (examining the foetus, internal organs); **detecting flaws** (cracks) in metals;
  - **bats** navigate and catch insects by **echolocation** (ultrasound); dolphins too;
  - **measuring distances** (cliffs, buildings) and the **speed of sound**;
  - prospecting for oil and minerals (seismic reflection);
  - **whispering galleries**, speaking tubes, the **stethoscope**, megaphones and ear trumpets (sound reflected and concentrated);
  - parking sensors on cars.
- **Advantages of reverberation:** speech and music sound **louder, fuller and richer**; useful (in moderation) in concert halls and churches.
- **Disadvantages:** **echoes and excessive reverberation cause confusion** (speech becomes **unclear/indistinct**); unwanted echoes in halls, cinemas and classrooms; noise nuisance; echoes interfere with radio and telephone communication.

## Common traps
- **Sound cannot travel through a vacuum** (bell-jar experiment); light can.
- **Sound is fastest in solids, slowest in gases**: air ≈ 340 m/s, water ≈ 1500 m/s, steel ≈ 5000 m/s.
- **Speed in air rises with temperature (v ∝ √T in kelvin) and humidity; pressure has no effect.**
- **Echo: distance = speed × time ÷ 2** (there and back).
- **Minimum distance for an echo ≈ 17 m** (0.1 s).
- **Echo = distinct reflection; reverberation = blurred, merged multiple reflections.**
- **Flash first, bang later** (light is far faster); distance to lightning = 340 × delay.
- Audible range **20 Hz – 20 kHz**; ultrasound above it.

## Quick revision
- Sound needs a medium: bell-jar experiment; audible range; infrasound and ultrasound.
- Speeds in solids, liquids and gases (table); factors affecting the speed in air (temperature, humidity, wind; not pressure).
- Measuring the speed: open-air (flash and bang), thunder and lightning.
- Echoes: conditions, d = vt/2, worked examples (cliffs, clapping, sea depth).
- Reverberation: cause; control with absorbent materials.
- Applications, advantages and disadvantages.

=== Easy ways to remember ===
## In one minute
- **Sound needs a medium: no air, no sound (bell jar).**
- **Solids fastest, gases slowest; warmer air, faster sound.**
- **Echo distance = speed × time ÷ 2.**

=== Step: Sound needs a medium ===
## Medium 🧠 "In space, no one can hear you"
- Sound = **longitudinal mechanical waves** from vibrating objects.
- **Bell jar:** pump out the air → bell fades; light still passes.
- Hearing range **20 Hz – 20 kHz**; above = **ultrasound**, below = **infrasound**.
- **Key points:** sound is a longitudinal mechanical wave; it needs particles to pass it on.
- ⚡ A bell in a jar fades as the air is pumped out: **no medium, no sound** (you still see the hammer move).
- **Watch out:** light and radio waves cross a vacuum; sound cannot.

=== Step: Speed of sound ===
## Speed 🧠 "Steel 5000, Water 1500, Air 340"
- **Solids > liquids > gases**; none in a vacuum.
- Air: faster when **hotter (v ∝ √T)** or **damp**; **pressure doesn't matter**.
- 1020 m, bang heard 3 s after the flash → **340 m/s**.
- Thunder 5 s after lightning → **1700 m** away.

=== Step: Echoes ===
## Echo 🧠 "There and back: divide by two"
- **\(d = vt \div 2\)**: echo after 2 s → cliff **340 m** away.
- Needs ≥ **0.1 s** delay → wall at least **17 m** away.
- Between two cliffs: echoes at 2 s and 3 s → cliffs **825 m** apart.
- **SONAR:** 0.8 s in water at 1500 m/s → depth **600 m**.
- **Formula:** \(2d = vt\).
- ⚡ Echo from the sea bed after 4 s at 1500 m/s → **3000 m**. ⚡ Echo from a cliff after 2 s at 330 m/s → **330 m**.
- **Watch out:** never forget to halve the time (or double the distance).

=== Step: Reverberation and uses ===
## Reverberation 🧠 "Too many echoes Blur the words"
- **Reverberation:** multiple quick reflections that merge and prolong the sound.
- Controlled with **curtains, carpets, acoustic tiles, foam, upholstered seats**.
- **Uses of echoes:** sea depth, fish shoals, **ultrasound scans**, flaw detection, bats.
- Disadvantages: unclear speech, noise.

## Quick summary
- Sound requires a material medium.
- Speed of sound in different media and factors affecting it.
- Echoes and their calculations.
- Reverberation; uses and drawbacks.

## Quick revision: memory hooks
- 🧠 **"In space no one can hear you scream":** sound needs a medium.
- 🧠 **"Steel 5000, Water 1500, Air 330."**
- 🧠 **"Heat speeds it, pressure doesn't."** \(v \propto \sqrt{T}\).
- 🧠 **"There and back: divide by two"** for echoes (2d = vt).
- 🧠 **"Echo is One clear repeat; Reverberation Rolls on."**
- 🧠 **"Pads on the walls kill the reverb."**

## Quick revision: relationships
- **\(v = d/t\); echo 2d = vt; \(v = f\lambda\).**
- **v₂/v₁ = √(T₂/T₁) (kelvin); in a solid v = √(E/ρ).**
"""

N['Characteristics of sound waves'] = r"""
## Noise and musical notes
- A **musical note** is a sound produced by **regular, periodic vibrations** of a definite frequency; it is **pleasant** to the ear (e.g. from a tuning fork, a guitar, a flute, a piano).
- **Noise** is a sound produced by **irregular, non-periodic vibrations** of mixed frequencies; it is **unpleasant** (e.g. a slamming door, traffic, a generator, falling objects). **Noise pollution** can damage hearing and cause stress.
- A **pure tone** (from a tuning fork) has a single frequency; most musical notes are a mixture of a fundamental and overtones.

## Characteristics of sound: pitch, loudness and quality
- **Pitch** is the **highness or lowness (shrillness) of a sound**; it **depends on the frequency**: **higher frequency → higher pitch**. A woman's or a child's voice usually has a higher pitch than a man's; a whistle is high-pitched; a drum is low-pitched.
- **Loudness** is the **sensation of the strength of a sound** as perceived by the ear; it depends on the **intensity**, which depends on the **amplitude** of vibration (**intensity ∝ amplitude²**): **larger amplitude → louder sound**. It also depends on the **distance from the source** (intensity ∝ 1/r²), the **size (area) of the vibrating body** (a sounding board), the **density of the medium**, and the sensitivity of the ear.
- **Intensity** is the **sound energy passing per second through unit area** perpendicular to the direction of the wave (W/m²); it is a physical quantity, whereas loudness is a sensation. Intensity level is measured in **decibels (dB)**.
- **Quality (timbre)** is the characteristic that **distinguishes two notes of the same pitch and loudness** played on **different instruments** (e.g. middle C on a piano and on a violin sound different). It depends on the **number and relative strengths (amplitudes) of the overtones (harmonics)** present with the fundamental, which give each instrument its own **waveform**.

| Characteristic | Depends on |
|---|---|
| **Pitch** | **Frequency** |
| **Loudness** | **Amplitude** (intensity) |
| **Quality (timbre)** | **Overtones/harmonics** (waveform) |

## Application to musical instruments
- **Stringed instruments** (guitar, violin, piano, harp, kora, goje): vibrating strings with a **sounding board/box** that resonates and amplifies the sound.
- **Wind instruments** (flute, trumpet, clarinet, organ pipe, algaita): vibrating **air columns**.
- **Percussion instruments** (drums, xylophone, gong, bells, talking drum): vibrating skins, bars or plates; the talking drum's pitch is changed by squeezing its strings (changing the tension).

## Vibrating strings: harmonics and overtones
- A string fixed at both ends (length l) vibrates with **nodes at both ends** and antinodes between them; the stationary waves have wavelengths λ = 2l/n.
- **Fundamental frequency (first harmonic):** the lowest frequency, with **one loop**: **\(\lambda = 2l\)** → **\(f_{0} = v \div 2l\)**.
- **Overtones:** higher frequencies produced along with the fundamental. For strings, **all harmonics are present**: f₀, 2f₀, 3f₀, 4f₀, … (the **1st overtone = 2nd harmonic = 2f₀**, the 2nd overtone = 3rd harmonic = 3f₀, and so on).
- **The speed of the wave on the string: \(v = \sqrt{T \div \mu }\)** (T = tension in N; μ = mass per unit length in kg/m). So **\(f_{0} = (1 \div 2l)\sqrt{T \div \mu }\)**.
- **Laws of vibrating strings (Mersenne's laws):** the fundamental frequency of a stretched string is:
  1. **inversely proportional to its length** (f ∝ 1/l) when the tension and mass per unit length are constant: a **shorter string gives a higher note** (pressing a guitar string on the frets);
  2. **directly proportional to the square root of the tension** (\(f \propto \sqrt{T}\)): a **tighter string gives a higher note** (tuning by turning the pegs); quadrupling the tension doubles the frequency;
  3. **inversely proportional to the square root of the mass per unit length** (\(f \propto 1/\sqrt{\mu }\)): **thicker, heavier strings give lower notes** (the bass strings of a guitar).
  - These laws are verified with a **sonometer** (a hollow wooden box with a wire stretched over two bridges, the tension provided by weights; the length is adjusted until the wire resonates with a tuning fork, shown by a paper rider jumping off).
- **Worked examples:**
  - a string 0.5 m long vibrates at its fundamental; the wave speed is 200 m/s: f₀ = 200 ÷ (2 × 0.5) = **200 Hz**; the 1st overtone = **400 Hz**;
  - a wire under a tension of 100 N has μ = 0.01 kg/m: v = √(100/0.01) = **100 m/s**; for l = 0.5 m, f₀ = **100 Hz**;
  - a string gives 300 Hz; its length is **halved** (same tension): **600 Hz**; the tension is **quadrupled** (same length): **600 Hz**.

## Vibrating air columns: closed and open pipes
- **Closed pipe** (closed at one end, open at the other): a **node at the closed end** and an **antinode at the open end**.
  - **Fundamental (1st harmonic):** the pipe length is **a quarter of a wavelength**: **\(l = \lambda /4\)** → \(\lambda = 4l\) → **\(f_{0} = v \div 4l\)**.
  - **Overtones:** only **odd harmonics** are present: **f₀, 3f₀, 5f₀, 7f₀, …** (l = λ/4, 3λ/4, 5λ/4, …). The 1st overtone = 3f₀ (3rd harmonic).
- **Open pipe** (open at both ends): **antinodes at both ends**.
  - **Fundamental:** **\(l = \lambda /2\)** → **\(f_{0} = v \div 2l\)**.
  - **Overtones:** **all harmonics**: **f₀, 2f₀, 3f₀, …** The 1st overtone = 2f₀.
  - An open pipe has a fundamental frequency **twice** that of a closed pipe of the same length, and a **richer quality** (all harmonics).
- **End correction:** the antinode forms slightly **beyond** the open end, at a distance **\(c \approx 0.3d\)** (d = diameter of the pipe; 0.6r). So for a closed pipe, **\(\lambda /4 = l + c\)**; for an open pipe, λ/2 = l + 2c.
- **Worked examples (v = 340 m/s):**
  - a closed pipe 0.25 m long: f₀ = 340 ÷ (4 × 0.25) = **340 Hz**; overtones 1020 Hz, 1700 Hz;
  - an open pipe 0.5 m long: f₀ = 340 ÷ (2 × 0.5) = **340 Hz**; overtones 680 Hz, 1020 Hz;
  - a closed pipe with fundamental 170 Hz: l = 340 ÷ (4 × 170) = **0.5 m**.

## Acoustic resonance and the resonance tube
- **Resonance** occurs when a body is made to vibrate at its **natural frequency** by another vibrating body, giving a **large amplitude** (a loud sound). E.g. an air column resonating with a tuning fork held above it; a sonometer wire resonating; sympathetic vibration of strings; a glass shattered by a singer.
- **Resonance tube experiment (to find the speed of sound):** a vibrating **tuning fork** of known frequency f is held over the open end of a tube dipped in water (a **closed pipe** whose length can be varied by raising or lowering it). The tube is adjusted until a **loud sound (resonance)** is heard:
  - **first resonance:** \(l_{1} + c = \lambda /4\);
  - **second resonance:** \(l_{2} + c = 3\lambda /4\);
  - subtracting: **\(l_{2} - l_{1} = \lambda /2\) → \(v = 2f(l_{2} - l_{1})\)** (the end correction cancels); **end correction c = (l₂ − 3l₁) ÷ 2**.
  - **Worked example:** with a 512 Hz fork, the first and second resonances occur at 16.0 cm and 49.5 cm: λ/2 = 33.5 cm → λ = 0.67 m; **v = 512 × 0.67 ≈ 343 m/s**; c = (49.5 − 48) ÷ 2 = **0.75 cm**.
  - If only the first resonance is used (ignoring the end correction): \(v = 4fl_{1}\).
  - **Different forks:** plotting **l against 1/f** gives a straight line of slope v/4, with an intercept of −c on the l-axis.

## Common traps
- **Pitch ↔ frequency; loudness ↔ amplitude; quality ↔ overtones (harmonics).**
- **Musical note = regular vibrations; noise = irregular.**
- **String: \(f_{0} = v/2l = (1/2l)\sqrt{T/\mu }\)**; all harmonics. Shorter, tighter or thinner → higher.
- **\(f \propto \sqrt{T}\)**: ×4 tension → ×2 frequency.
- **Closed pipe: f₀ = v/4l, odd harmonics only (f₀, 3f₀, 5f₀). Open pipe: f₀ = v/2l, all harmonics.**
- **Resonance tube: \(v = 2f(l_{2} - l_{1})\)**; first resonance λ/4 = l₁ + c.
- **End correction ≈ 0.3 × diameter.**
- **1st overtone ≠ 1st harmonic**: for a string/open pipe the 1st overtone is 2f₀; for a closed pipe, 3f₀.

## Quick revision
- Noise vs musical notes.
- Pitch (frequency), loudness (amplitude, intensity), quality (overtones); intensity and decibels.
- Musical instruments: strings, wind, percussion.
- Vibrating strings: fundamental, harmonics, v = √(T/μ), Mersenne's laws, sonometer, calculations.
- Closed and open pipes: fundamentals, overtones, end correction, calculations.
- Resonance; resonance tube method for v (v = 2f(l₂ − l₁)).

=== Easy ways to remember ===
## In one minute
- **Pitch = Frequency; Loudness = Amplitude; Quality = Overtones ("PF, LA, QO").**
- **String and open pipe: v/2l, all harmonics. Closed pipe: v/4l, odd harmonics only.**
- **Resonance tube: \(v = 2f(l_{2} - l_{1})\).**

=== Step: Pitch, loudness and quality ===
## Three characteristics 🧠 "Pitch = Frequency, Loud = Large amplitude, Quality = overtone Quantity"
- **Pitch** depends on **frequency** (whistle high, drum low).
- **Loudness** depends on **amplitude** (intensity ∝ A²) and distance.
- **Quality (timbre)** depends on the **overtones**: why piano and violin differ on the same note.
- **Musical note:** regular vibrations; **noise:** irregular.
- **Key points:** pitch depends on frequency, loudness on amplitude, quality on the overtones. A noise is irregular; a musical note is regular.
- ⚡ JAMB 1992: A siren disc with 32 holes at 25 rev/s → **800 Hz**. An octave above 256 Hz → **512 Hz**.
- **Watch out:** the same note on a guitar and a flute differs in quality, not pitch.

=== Step: Vibrating strings ===
## Strings 🧠 "Short, Tight, Thin = high pitch"
- **\(f_{0} = v/2l\)**, **\(v = \sqrt{T/\mu }\)**; all harmonics f₀, 2f₀, 3f₀.
- **\(f \propto 1/l\), \(f \propto \sqrt{T}\), \(f \propto 1/\sqrt{\mu }\)** (Mersenne's laws; sonometer).
- 0.5 m string, v = 200 m/s → **200 Hz**; halve the length → double the frequency.
- ×4 tension → ×2 frequency.
- **Formula:** f₀ = (1/2L)√(T/μ). Overtone n = harmonic n + 1.
- ⚡ Tension × 4 → 14 Hz becomes **28 Hz**. ⚡ 225 N → 324 N: 225 Hz becomes **270 Hz**.
- ⚡ 0.5 m wire, 10 g, 800 N → **200 Hz**.
- **Watch out:** μ is mass ÷ length in kg/m, not the total mass.

=== Step: Pipes ===
## Pipes 🧠 "Closed: quarter wave, Odd only; Open: half wave, All harmonics"
- **Closed pipe:** node at the closed end → **\(f_{0} = v/4l\)**; overtones **3f₀, 5f₀**.
- **Open pipe:** antinodes at both ends → **\(f_{0} = v/2l\)**; all harmonics.
- Closed 0.25 m → **340 Hz**; open 0.5 m → **340 Hz**.
- **End correction c ≈ 0.3d**.
- **Key points:** closed pipe λ = 4L and odd harmonics only; open pipe λ = 2L and all harmonics.
- ⚡ 4th overtone of a closed pipe = 9f₀ = 900 Hz → **f₀ = 100 Hz**.
- **Watch out:** a closed pipe has an antinode at its open end and a node at its closed end.

=== Step: Resonance tube ===
## Resonance 🧠 "Two resonances, half a wavelength apart"
- Resonance: forced at the **natural frequency** → loud.
- 1st: \(l_{1} + c = \lambda /4\); 2nd: \(l_{2} + c = 3\lambda /4\).
- **\(v = 2f(l_{2} - l_{1})\)**: 512 Hz, 16.0 and 49.5 cm → **≈ 343 m/s**.
- **\(c = (l_{2} - 3l_{1})/2\)**; one resonance only: \(v \approx 4fl_{1}\).
- **Formula:** \(L_{1} + e = \lambda /4\); \(L_{2} + e = 3\lambda /4\); \(v = 2f(L_{2} - L_{1})\).
- ⚡ 340 Hz fork, v = 340 m/s → first resonance near **25 cm**, second near **75 cm**.
- **Watch out:** without the end correction e, the first length alone gives a slightly wrong speed.

## Quick summary
- Noise and musical notes.
- Pitch, loudness and quality.
- Vibrating strings and their laws.
- Closed and open pipes; resonance tube.

## Quick revision: memory hooks
- 🧠 **"Pitch = Frequency, Loud = Amplitude, Quality = Overtones" (P-F, L-A, Q-O).**
- 🧠 **"Octave doubles."**
- 🧠 **"Short, Tight, Thin = high"** for strings (f ∝ 1/L, √T, 1/√μ).
- 🧠 **"Four times the tension, twice the note."**
- 🧠 **"Closed pipe is Odd and a Quarter":** λ = 4L, odd harmonics only.
- 🧠 **"Open pipe is All and a Half":** λ = 2L, every harmonic.
- 🧠 **"Overtone + 1 = harmonic"** (strings and open pipes); closed pipe: 2n + 1.
- 🧠 **"Node to node is half a wave."**
- 🧠 **"Two resonances, subtract and double":** \(\lambda = 2(L_{2} - L_{1})\).

## Quick revision: relationships
- **String: \(f = (n/2L)\sqrt{T/\mu }\), \(v = \sqrt{T/\mu }\).**
- **Closed pipe: \(f = (2n - 1)v/4L\); open pipe: \(f = nv/2L\).**
- **Resonance tube: \(v = 4f(L_{1} + e) = 2f(L_{2} - L_{1})\).**
- **Siren: f = holes × rev/s.**
"""
