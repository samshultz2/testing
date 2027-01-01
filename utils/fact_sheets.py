"""Formula and fact sheets: one page per subject with the formulas, constants
and facts JAMB questions keep using, for students to keep open while they
practise (and offline on the phone).

Ready-made sheets ship for the common JAMB subjects (matched by subject name);
a teacher can rewrite a sheet or hide it (``SubjectSheet``). Sheets use the
same simple markdown as topic notes (## headings, - lists, **bold**) with
maths in \\( ... \\).
"""
from __future__ import annotations

OFFLINE_KEY = '__sheet__'      # the sheet's place among a saved subject's lessons on the phone

SHEETS: dict[str, str] = {}

SHEETS['mathematics'] = r"""
## Indices and logarithms
- \( a^m \times a^n = a^{m+n} \) · \( a^m \div a^n = a^{m-n} \) · \( (a^m)^n = a^{mn} \)
- \( a^0 = 1 \) · \( a^{-n} = \dfrac{1}{a^n} \) · \( a^{\frac{m}{n}} = \sqrt[n]{a^m} \)
- \( \log_a (xy) = \log_a x + \log_a y \) · \( \log_a \dfrac{x}{y} = \log_a x - \log_a y \) · \( \log_a x^n = n\log_a x \)
- \( \log_a a = 1 \) · \( \log_a 1 = 0 \) · change of base: \( \log_a x = \dfrac{\log_b x}{\log_b a} \)
- Surds: \( \sqrt{ab} = \sqrt{a}\sqrt{b} \); rationalise \( \dfrac{1}{\sqrt{a}+\sqrt{b}} \) by multiplying by \( \sqrt{a}-\sqrt{b} \)

## Quadratics
- \( ax^2 + bx + c = 0 \Rightarrow x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \)
- Sum of roots \( = -\dfrac{b}{a} \) · product of roots \( = \dfrac{c}{a} \)
- Discriminant \( b^2 - 4ac \): > 0 two real roots, = 0 equal roots, < 0 no real roots
- Equation from roots \( \alpha, \beta \): \( x^2 - (\alpha+\beta)x + \alpha\beta = 0 \)

## Sequences and series
- AP: \( T_n = a + (n-1)d \) · \( S_n = \dfrac{n}{2}[2a + (n-1)d] = \dfrac{n}{2}(a + l) \)
- GP: \( T_n = ar^{n-1} \) · \( S_n = \dfrac{a(r^n - 1)}{r - 1} \) · sum to infinity \( S_\infty = \dfrac{a}{1 - r} \) when \( |r| < 1 \)

## Money and variation
- Simple interest \( I = \dfrac{PRT}{100} \) · compound amount \( A = P\left(1 + \dfrac{R}{100}\right)^n \)
- Direct \( y = kx \) · inverse \( y = \dfrac{k}{x} \) · joint \( y = kxz \) · partial \( y = a + kx \)

## Mensuration
- Circle: area \( \pi r^2 \), circumference \( 2\pi r \), arc \( \dfrac{\theta}{360} \times 2\pi r \), sector \( \dfrac{\theta}{360} \times \pi r^2 \)
- Triangle \( \tfrac12 bh = \tfrac12 ab\sin C \) · trapezium \( \tfrac12(a+b)h \) · parallelogram \( bh \)
- Cylinder: volume \( \pi r^2 h \), curved surface \( 2\pi r h \), total \( 2\pi r(r + h) \)
- Cone: volume \( \tfrac13 \pi r^2 h \), curved surface \( \pi r l \) · sphere: volume \( \tfrac43 \pi r^3 \), surface \( 4\pi r^2 \)
- Pyramid \( \tfrac13 \times \) base area \( \times h \) · prism / cuboid: base area \( \times \) height

## Trigonometry
- SOH CAH TOA · \( \sin^2\theta + \cos^2\theta = 1 \) · \( \tan\theta = \dfrac{\sin\theta}{\cos\theta} \)
- Sine rule \( \dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C} \) · cosine rule \( a^2 = b^2 + c^2 - 2bc\cos A \)
- Special angles: \( \sin 30^\circ = \tfrac12 \), \( \cos 60^\circ = \tfrac12 \), \( \tan 45^\circ = 1 \), \( \sin 60^\circ = \tfrac{\sqrt3}{2} \), \( \sin 45^\circ = \tfrac{\sqrt2}{2} \)
- Sum of interior angles of an n-sided polygon \( = (n-2) \times 180^\circ \); each exterior angle of a regular polygon \( = \dfrac{360^\circ}{n} \)

## Coordinate geometry
- Gradient \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \) · distance \( \sqrt{(x_2-x_1)^2 + (y_2-y_1)^2} \) · midpoint \( \left(\dfrac{x_1+x_2}{2}, \dfrac{y_1+y_2}{2}\right) \)
- Line \( y - y_1 = m(x - x_1) \) · parallel lines: equal gradients · perpendicular: \( m_1 m_2 = -1 \)

## Calculus
- \( \dfrac{d}{dx}x^n = nx^{n-1} \) · \( \dfrac{d}{dx}\sin x = \cos x \) · \( \dfrac{d}{dx}\cos x = -\sin x \) · \( \dfrac{d}{dx}e^x = e^x \)
- Product \( (uv)' = u'v + uv' \) · quotient \( \left(\dfrac{u}{v}\right)' = \dfrac{u'v - uv'}{v^2} \) · chain \( \dfrac{dy}{dx} = \dfrac{dy}{du}\cdot\dfrac{du}{dx} \)
- Turning point where \( \dfrac{dy}{dx} = 0 \): maximum if \( \dfrac{d^2y}{dx^2} < 0 \), minimum if > 0
- \( \int x^n\,dx = \dfrac{x^{n+1}}{n+1} + c \) (n ≠ −1) · area under a curve \( = \int_a^b y\,dx \)

## Statistics and probability
- Mean \( \bar x = \dfrac{\sum fx}{\sum f} \) · variance \( \dfrac{\sum f(x - \bar x)^2}{\sum f} \) · standard deviation = √variance
- Median: middle value of the ordered list · mode: most frequent · range = highest − lowest
- \( P(A) = \dfrac{\text{favourable}}{\text{total}} \) · \( P(\text{not } A) = 1 - P(A) \) · independent: \( P(A \text{ and } B) = P(A)P(B) \) · exclusive: \( P(A \text{ or } B) = P(A) + P(B) \)
- \( {}^nP_r = \dfrac{n!}{(n-r)!} \) (order matters) · \( {}^nC_r = \dfrac{n!}{r!(n-r)!} \) (order doesn't)
"""

SHEETS['physics'] = r"""
## Motion
- \( v = u + at \) · \( s = ut + \tfrac12 at^2 \) · \( v^2 = u^2 + 2as \) · \( s = \tfrac12(u+v)t \)
- Free fall: \( a = g \approx 10\ \text{m s}^{-2} \) · projectile: max height \( H = \dfrac{u^2\sin^2\theta}{2g} \), time of flight \( T = \dfrac{2u\sin\theta}{g} \), range \( R = \dfrac{u^2\sin 2\theta}{g} \)
- Circular: \( v = \omega r \), \( \omega = \dfrac{2\pi}{T} \), \( a = \dfrac{v^2}{r} \), \( F = \dfrac{mv^2}{r} \)

## Force, energy and power
- \( F = ma \) · weight \( W = mg \) · momentum \( p = mv \) · impulse \( Ft = mv - mu \)
- Work \( W = Fs\cos\theta \) · KE \( \tfrac12 mv^2 \) · PE \( mgh \) · power \( P = \dfrac{W}{t} = Fv \)
- Friction \( F = \mu R \) · Hooke's law \( F = ke \), stored energy \( \tfrac12 ke^2 \) · Young's modulus \( E = \dfrac{F/A}{e/l} \)
- Machines: MA = load ÷ effort · VR = effort distance ÷ load distance · efficiency \( = \dfrac{MA}{VR} \times 100\% \) · inclined plane VR \( = \dfrac{1}{\sin\theta} \) · pulley VR = number of ropes holding the load
- Moments: clockwise moments = anticlockwise moments (in equilibrium)

## Gravitation and oscillation
- \( F = \dfrac{Gm_1m_2}{r^2} \) · \( g = \dfrac{GM}{R^2} \) · escape velocity \( v = \sqrt{2gR} \)
- Pendulum \( T = 2\pi\sqrt{\dfrac{l}{g}} \) · spring \( T = 2\pi\sqrt{\dfrac{m}{k}} \) · SHM: \( a = -\omega^2 x \), \( v = \omega\sqrt{A^2 - x^2} \)

## Matter and heat
- Density \( \rho = \dfrac{m}{V} \) · pressure \( P = \dfrac{F}{A} \) · liquid pressure \( P = h\rho g \) · upthrust = weight of fluid displaced
- Heat \( Q = mc\Delta\theta \) · latent heat \( Q = mL \) · linear expansivity \( \alpha = \dfrac{l_2 - l_1}{l_1\Delta\theta} \), area \( \beta = 2\alpha \), volume \( \gamma = 3\alpha \)
- Gas laws (T in kelvin = °C + 273): Boyle \( P_1V_1 = P_2V_2 \) · Charles \( \dfrac{V_1}{T_1} = \dfrac{V_2}{T_2} \) · \( \dfrac{P_1V_1}{T_1} = \dfrac{P_2V_2}{T_2} \)

## Waves, sound and light
- \( v = f\lambda \) · \( T = \dfrac1f \) · string \( f = \dfrac{1}{2l}\sqrt{\dfrac{T}{m}} \) · echo: \( v = \dfrac{2d}{t} \)
- Closed pipe fundamental \( \lambda = 4l \) · open pipe \( \lambda = 2l \)
- Mirrors and lenses (real is positive): \( \dfrac1f = \dfrac1u + \dfrac1v \) · magnification \( m = \dfrac{v}{u} \) · mirror \( f = \dfrac{r}{2} \) · power of a lens \( = \dfrac1f \) (f in metres, dioptres)
- Refractive index \( n = \dfrac{\sin i}{\sin r} = \dfrac{1}{\sin C} \) (C = critical angle)
- Also \( n = \dfrac{\text{real depth}}{\text{apparent depth}} = \dfrac{\text{speed in air}}{\text{speed in the medium}} \)

## Electricity and magnetism
- \( Q = It \) · \( V = IR \) · \( P = IV = I^2R = \dfrac{V^2}{R} \) · energy \( E = Pt \) (1 kWh = 3.6 × 10⁶ J)
- Series \( R = R_1 + R_2 \) · parallel \( \dfrac1R = \dfrac1{R_1} + \dfrac1{R_2} \) · cell \( E = I(R + r) \) · metre bridge \( \dfrac{R_1}{R_2} = \dfrac{l_1}{l_2} \)
- Resistivity \( \rho = \dfrac{RA}{l} \) · capacitor \( Q = CV \), energy \( \tfrac12 CV^2 \), \( C = \dfrac{\varepsilon A}{d} \) · capacitors: parallel add, series \( \dfrac1C = \dfrac1{C_1} + \dfrac1{C_2} \)
- Force on a wire \( F = BIl\sin\theta \) · on a charge \( F = qvB\sin\theta \) · induced emf \( E = -N\dfrac{\Delta\Phi}{\Delta t} \), \( \Phi = BA \)
- Transformer \( \dfrac{V_s}{V_p} = \dfrac{N_s}{N_p} = \dfrac{I_p}{I_s} \) (ideal) · a.c.: \( V_{rms} = \dfrac{V_0}{\sqrt2} \), \( X_L = 2\pi fL \), \( X_C = \dfrac{1}{2\pi fC} \), \( Z = \sqrt{R^2 + (X_L - X_C)^2} \), resonance \( f_0 = \dfrac{1}{2\pi\sqrt{LC}} \)

## Modern physics
- Photon \( E = hf = \dfrac{hc}{\lambda} \) · photoelectric \( hf = W + \tfrac12 mv^2 \) · \( E = mc^2 \)
- Half-life: \( N = N_0\left(\tfrac12\right)^{t/T} \)
- α decay (helium nucleus): mass number −4, atomic number −2 · β decay (electron): mass number unchanged, atomic number +1 · γ: no change to either

## Constants
- \( g = 10\ \text{m s}^{-2} \) · \( c = 3 \times 10^8\ \text{m s}^{-1} \) · \( h = 6.6 \times 10^{-34}\ \text{J s} \) · \( e = 1.6 \times 10^{-19}\ \text{C} \) · \( G = 6.67 \times 10^{-11}\ \text{N m}^2\text{kg}^{-2} \)
"""

SHEETS['chemistry'] = r"""
## The mole
- Moles \( n = \dfrac{\text{mass}}{\text{molar mass}} \)
- Moles of gas at s.t.p. \( = \dfrac{\text{volume in dm}^3}{22.4} \)
- Moles \( = \dfrac{\text{particles}}{6.02 \times 10^{23}} \) (Avogadro's number)
- Concentration (mol dm⁻³) \( = \dfrac{n}{V\ (\text{dm}^3)} \) · g dm⁻³ = mol dm⁻³ × molar mass · dilution \( C_1V_1 = C_2V_2 \)
- Titration \( \dfrac{C_AV_A}{C_BV_B} = \dfrac{n_A}{n_B} \) (mole ratio from the equation)
- % of an element \( = \dfrac{\text{mass of element in formula}}{\text{molar mass}} \times 100 \) · % yield \( = \dfrac{\text{actual}}{\text{theoretical}} \times 100 \)
- s.t.p. = 273 K and 760 mmHg (1 atm)

## Gases (T in kelvin = °C + 273)
- Boyle \( P_1V_1 = P_2V_2 \) · Charles \( \dfrac{V_1}{T_1} = \dfrac{V_2}{T_2} \) · general \( \dfrac{P_1V_1}{T_1} = \dfrac{P_2V_2}{T_2} \) · ideal gas \( PV = nRT \), \( R = 8.314\ \text{J mol}^{-1}\text{K}^{-1} \)
- Graham: \( \dfrac{r_1}{r_2} = \sqrt{\dfrac{M_2}{M_1}} = \dfrac{t_2}{t_1} \) (lighter gases diffuse faster) · Dalton: total pressure = sum of partial pressures
- Gay-Lussac: gases react in simple whole-number volume ratios

## Electrolysis and acids
- \( Q = It \) · 1 faraday = 96 500 C = charge on 1 mole of electrons · mass deposited \( m = \dfrac{MIt}{nF} \) (n = charge on the ion)
- pH \( = -\log[\text{H}^+] \) · pH + pOH = 14 · below 7 acid, 7 neutral, above 7 alkaline
- Acid + base → salt + water · acid + carbonate → salt + water + CO₂ · acid + metal → salt + H₂

## Energy, rates and equilibrium
- \( \Delta H = H_{\text{products}} - H_{\text{reactants}} \): negative = exothermic (heat out), positive = endothermic
- Rate rises with temperature, concentration (pressure for gases), surface area and a catalyst
- Le Chatelier: an equilibrium shifts to oppose the change (more pressure → side with fewer gas moles; heat → endothermic side). A catalyst doesn't move it.

## Atoms and the periodic table
- Mass number = protons + neutrons · atomic number = protons · isotopes: same protons, different neutrons
- Shells: 2, 8, 8 … · across a period: atoms smaller, more electronegative · down a group: atoms bigger, metals more reactive
- Half-life of a radioactive sample: \( N = N_0\left(\tfrac12\right)^{t/T} \)

## Common ions (valency)
- +1: Na⁺, K⁺, NH₄⁺, H⁺, Ag⁺ · +2: Ca²⁺, Mg²⁺, Zn²⁺, Cu²⁺, Fe²⁺ · +3: Al³⁺, Fe³⁺
- −1: Cl⁻, OH⁻, NO₃⁻, HCO₃⁻ · −2: O²⁻, SO₄²⁻, CO₃²⁻, SO₃²⁻ · −3: PO₄³⁻

## Organic chemistry (general formulas)
- Alkanes \( C_nH_{2n+2} \) (single bonds, substitution) · alkenes \( C_nH_{2n} \) (C=C, addition; decolourise bromine water) · alkynes \( C_nH_{2n-2} \)
- Alkanols \( C_nH_{2n+1}OH \) · alkanoic acids \( C_nH_{2n+1}COOH \) · acid + alkanol → ester + water (esterification)
- Names by carbons: 1 meth, 2 eth, 3 prop, 4 but, 5 pent, 6 hex

## Tests
- H₂: "pop" with a lighted splint · O₂: relights a glowing splint · CO₂: turns lime water milky
- NH₃: turns damp red litmus blue · Cl₂: bleaches damp litmus · SO₂: turns acidified K₂Cr₂O₇ from orange to green
- HCl: white fumes with ammonia · water: turns anhydrous CuSO₄ blue (white → blue)
"""

SHEETS['biology'] = r"""
## Living things
- MRS GREN: Movement, Respiration, Sensitivity, Growth, Reproduction, Excretion, Nutrition
- Classification: Kingdom → Phylum → Class → Order → Family → Genus → Species ("King Philip Came Over For Good Soup")
- Five kingdoms: Monera (bacteria), Protista, Fungi, Plantae, Animalia · binomial name: *Genus species* (e.g. *Homo sapiens*)

## The cell
- Nucleus: controls the cell (DNA) · mitochondria: respiration (energy) · ribosomes: make proteins · chloroplast: photosynthesis
- Plant cells only: cell wall (cellulose), large vacuole, chloroplasts · animal cells: no wall, small vacuoles
- Mitosis: 2 identical diploid cells (growth, repair) · meiosis: 4 haploid cells (gametes)
- Osmosis: water through a selectively permeable membrane, dilute → concentrated · diffusion: high → low concentration · active transport: uses energy, low → high

## Equations
- Photosynthesis: \( 6CO_2 + 6H_2O \xrightarrow{\text{light, chlorophyll}} C_6H_{12}O_6 + 6O_2 \)
- Aerobic respiration: \( C_6H_{12}O_6 + 6O_2 \rightarrow 6CO_2 + 6H_2O + \text{energy (38 ATP)} \)
- Anaerobic: yeast → ethanol + CO₂ (2 ATP) · muscles → lactic acid

## Digestion
- Mouth: salivary amylase (ptyalin) starch → maltose · stomach (acid): pepsin protein → peptides; rennin clots milk
- Pancreas: amylase, trypsin (protein), lipase (fats → fatty acids + glycerol) · bile (liver, no enzyme) emulsifies fats
- Small intestine: maltase, sucrase, lactase, peptidases · villi absorb food · large intestine absorbs water

## Vitamins and minerals
- A: night blindness · B1: beriberi · C: scurvy · D: rickets · K: blood clotting
- Iron: anaemia · iodine: goitre · calcium: bones and teeth (lack → rickets)

## Blood and hormones
- Red cells carry oxygen (haemoglobin) · white cells fight infection · platelets clot blood · plasma carries food, CO₂, hormones
- Blood group O: universal donor · AB: universal recipient
- Insulin lowers blood sugar, glucagon raises it (pancreas) · adrenaline: "fight or flight" · thyroxine: metabolism · ADH: water reabsorption in the kidney
- FSH and LH (pituitary) · oestrogen and progesterone (ovary) · testosterone (testis) · auxins: plant growth towards light

## Genetics
- Monohybrid cross of two heterozygotes: phenotype 3 : 1, genotype 1 : 2 : 1 · test cross (Aa × aa) 1 : 1 · dihybrid 9 : 3 : 3 : 1
- XX female, XY male · sex-linked (on X): haemophilia, colour blindness · sickle-cell: HbS recessive

## Ecology
- Only about 10% of energy passes to the next trophic level · food chains start with producers (green plants)
- Nitrogen cycle: *Rhizobium* (legume root nodules) and *Azotobacter* fix nitrogen; *Nitrosomonas* NH₄⁺ → NO₂⁻; *Nitrobacter* NO₂⁻ → NO₃⁻; denitrifying bacteria return N₂ to the air
"""

SHEETS['economics'] = r"""
## Elasticity
- Price elasticity of demand \( = \dfrac{\%\ \Delta Q_d}{\%\ \Delta P} \): > 1 elastic, < 1 inelastic, = 1 unitary
- Elastic demand: a price cut **raises** total revenue · inelastic: a price cut **lowers** it
- Income elasticity: + normal good, − inferior good · cross elasticity: + substitutes, − complements
- Elasticity of supply \( = \dfrac{\%\ \Delta Q_s}{\%\ \Delta P} \)

## Utility
- Consumer equilibrium: \( \dfrac{MU_x}{P_x} = \dfrac{MU_y}{P_y} \) · total utility is highest when marginal utility = 0

## Costs and revenue
- TC = TFC + TVC · AFC = TFC ÷ Q · AVC = TVC ÷ Q · ATC = TC ÷ Q · MC = ΔTC ÷ ΔQ
- TR = P × Q · AR = TR ÷ Q = price · MR = ΔTR ÷ ΔQ
- Profit is greatest where **MR = MC** · perfect competition: P = AR = MR · shut down in the short run if P < AVC
- Normal profit: TR = TC (AR = AC) · supernormal profit: AR > AC

## National income
- GDP (expenditure) = C + I + G + (X − M)
- GNP = GDP + net factor income from abroad · NNP = GNP − depreciation
- National income at factor cost = NNP at market prices − indirect taxes + subsidies · per capita income = national income ÷ population
- Multiplier \( k = \dfrac{1}{1 - MPC} = \dfrac{1}{MPS} \) · MPC + MPS = 1 · APC + APS = 1

## Money, prices and trade
- Fisher: MV = PT · price index = (current price ÷ base-year price) × 100
- Inflation rate = (change in price index ÷ old index) × 100
- Terms of trade = (index of export prices ÷ index of import prices) × 100
- Balance of payments: current account + capital (and financial) account

## Population and labour
- Population density = population ÷ land area · dependency ratio = (under 15 + over 64) ÷ (15 to 64) × 100
- Unemployment rate = unemployed ÷ labour force × 100

## Taxes
- Progressive: rate rises with income · regressive: takes a bigger share of low incomes · proportional: same rate
- Direct: on income and wealth (PAYE, company tax) · indirect: on goods (VAT, excise, customs)
"""

SHEETS['accounting'] = r"""
## The basics
- Assets = Capital + Liabilities · capital = assets − liabilities
- Debit: assets, expenses, drawings · credit: liabilities, capital, income ("DEAD CLIC")

## Trading and profit and loss
- Cost of sales = opening stock + purchases + carriage inwards − returns outwards − closing stock
- Net sales = sales − returns inwards · gross profit = net sales − cost of sales
- Net profit = gross profit + other income − expenses
- Mark-up = GP ÷ cost of sales × 100 · margin = GP ÷ sales × 100 · margin \( = \dfrac{\text{mark-up}}{100 + \text{mark-up}} \)

## Manufacturing account
- Prime cost = direct materials + direct labour + direct expenses
- Cost of production = prime cost + factory overheads + opening WIP − closing WIP

## Depreciation
- Straight line \( = \dfrac{\text{cost} - \text{residual value}}{\text{useful life}} \) (same every year)
- Reducing balance = rate × net book value (smaller every year) · NBV = cost − accumulated depreciation

## Ratios
- Current ratio = current assets ÷ current liabilities · quick (acid test) = (current assets − stock) ÷ current liabilities
- Working capital = current assets − current liabilities
- Stock turnover = cost of sales ÷ average stock, average stock = (opening + closing) ÷ 2
- Debtors' collection period = debtors ÷ credit sales × 365 days
- Return on capital employed = net profit ÷ capital employed × 100

## Partnership
- Profit is shared after interest on capital and partners' salaries, and after charging interest on drawings
- No agreement (Partnership Act 1890): share profits equally, no interest on capital, no salaries, 5% interest on loans
"""

SHEETS['geography'] = r"""
## Maps
- Representative fraction 1 : 50 000 means 1 cm on the map = 50 000 cm = 0.5 km on the ground
- Ground distance = map distance × scale denominator · ground area = map area × (scale)²
- Gradient = vertical interval ÷ horizontal equivalent (write as 1 in n)

## Earth and time
- 360° in 24 hours: **15° = 1 hour**, 1° = 4 minutes · places east are ahead (add time), west are behind (subtract)
- Rotation: 24 hours (day and night) · revolution: 365¼ days (seasons) · axis tilted 23½°
- Equinoxes (equal day and night): 21 March and 23 September · solstices: 21 June (sun over the Tropic of Cancer, 23½° N) and 22 December (Tropic of Capricorn, 23½° S)
- 1° of latitude ≈ 111 km

## Weather and climate
- Temperature falls about 6.5 °C for every 1 000 m of height (0.65 °C per 100 m)
- Mean daily temperature = (maximum + minimum) ÷ 2 · daily range = maximum − minimum
- Relative humidity = actual water vapour ÷ water vapour air could hold × 100
- Instruments: barometer (pressure), hygrometer (humidity), anemometer (wind speed), wind vane (direction), rain gauge

## Population
- Density = population ÷ area · growth rate = birth rate − death rate (+ net migration)
"""


# complete sheets, every syllabus topic with what each letter means and shortcuts
from utils.sheet_data import mathematics as _maths      # noqa: E402
SHEETS['mathematics'] = _maths.BODY
from utils.sheet_data import physics as _physics    # noqa: E402
SHEETS['physics'] = _physics.BODY
from utils.sheet_data import chemistry as _chem    # noqa: E402
SHEETS['chemistry'] = _chem.BODY
from utils.sheet_data import further_mathematics as _fm    # noqa: E402
SHEETS['further mathematics'] = _fm.BODY
from utils.sheet_data import economics as _econ    # noqa: E402
SHEETS['economics'] = _econ.BODY
from utils.sheet_data import accounting as _acc    # noqa: E402
SHEETS['accounting'] = _acc.BODY
from utils.sheet_data import geography as _geo    # noqa: E402
SHEETS['geography'] = _geo.BODY
from utils.sheet_data import biology as _bio    # noqa: E402
SHEETS['biology'] = _bio.BODY


def _ready(subject):
    from utils.jamb_blueprint import norm_subject
    name = norm_subject(getattr(subject, 'name', '') or '')
    if name == 'general mathematics':
        name = 'mathematics'
    body = SHEETS.get(name)
    return body.strip() + '\n' if body else ''


def ready_body(subject):
    """The ready-made sheet for this subject (by name), or ''."""
    return _ready(subject)


def sheet_body(subject_id):
    """The sheet students see: the teacher's version, else the ready-made one,
    else ''. A sheet a teacher hid stays hidden."""
    from models import db, Subject, SubjectSheet
    row = SubjectSheet.query.filter_by(subject_id=subject_id).first()
    if row is not None:
        return (row.body or '') if row.status == 'published' else ''
    return _ready(db.session.get(Subject, subject_id))


def sheet_html(subject_id):
    from utils import topic_notes as tn
    body = sheet_body(subject_id)
    return str(tn.render(body)) if body else ''


def has_sheet(subject_id):
    return bool(sheet_body(subject_id))
