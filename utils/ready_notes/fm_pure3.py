"""Further Mathematics notes, part 3: Trigonometry, Co-ordinate Geometry,
Differentiation, Integration."""

N = {}

N['Trigonometry'] = r"""
## Ratios, general angles and radians
- In a right-angled triangle: \( \sin\theta = \dfrac{\text{opp}}{\text{hyp}} \), \( \cos\theta = \dfrac{\text{adj}}{\text{hyp}} \), \( \tan\theta = \dfrac{\text{opp}}{\text{adj}} = \dfrac{\sin\theta}{\cos\theta} \).
- **Special angles:** \( \sin 30° = \tfrac12 \), \( \cos 30° = \tfrac{\sqrt3}{2} \), \( \tan 30° = \tfrac{1}{\sqrt3} \); \( \sin 45° = \cos 45° = \tfrac{\sqrt2}{2} \), \( \tan 45° = 1 \); \( \sin 60° = \tfrac{\sqrt3}{2} \), \( \cos 60° = \tfrac12 \), \( \tan 60° = \sqrt3 \).
- **Signs in the quadrants (ASTC):** 0°–90° All positive; 90°–180° Sine; 180°–270° Tangent; 270°–360° Cosine.
- **Related angles:** \( \sin(180° - \theta) = \sin\theta \); \( \cos(180° - \theta) = -\cos\theta \); \( \tan(180° + \theta) = \tan\theta \); \( \cos(360° - \theta) = \cos\theta \).
- **Radians:** \( \pi \text{ rad} = 180° \). Arc length \( s = r\theta \); sector area \( A = \tfrac12 r^2\theta \) (θ in radians).
- **Example:** If \( \tan x = \tfrac13 \) with \( 180° < x < 270° \), find sin x and cos x.
  - **Solution:** hypotenuse \( \sqrt{1 + 9} = \sqrt{10} \); third quadrant: sin and cos are negative
  - **Answer:** \( \sin x = -\tfrac{1}{\sqrt{10}} \), \( \cos x = -\tfrac{3}{\sqrt{10}} \)

## Identities
- \( \sin^2\theta + \cos^2\theta = 1 \); \( 1 + \tan^2\theta = \sec^2\theta \); \( 1 + \cot^2\theta = \csc^2\theta \).
- **Example:** Simplify \( \dfrac{1}{1 - \cos\theta} + \dfrac{1}{1 + \cos\theta} \).
  - **Solution:** \( \dfrac{1 + \cos\theta + 1 - \cos\theta}{1 - \cos^2\theta} = \dfrac{2}{\sin^2\theta} \)
  - **Answer:** \( \dfrac{2}{\sin^2\theta} \)
- **Example:** If \( \sin x = \dfrac{P - Q}{P + Q} \), then \( \cos^2 x = \dfrac{(P + Q)^2 - (P - Q)^2}{(P + Q)^2} = \dfrac{4PQ}{(P + Q)^2} \), so \( \tan^2 x = \dfrac{(P - Q)^2}{4PQ} \) and \( 1 - \tan^2 x = \dfrac{4PQ - (P - Q)^2}{4PQ} \).

## Sine rule, cosine rule and area
- **Sine rule:** \( \dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C} \) (use with two angles and a side, or two sides and a non-included angle).
- **Cosine rule:** \( a^2 = b^2 + c^2 - 2bc\cos A \), i.e. \( \cos A = \dfrac{b^2 + c^2 - a^2}{2bc} \) (two sides and the included angle, or three sides).
- **Area** \( = \tfrac12 ab\sin C \).
- **Heights, distances and bearings:** draw a clear diagram, mark north lines, and use the rules above. Bearings are measured clockwise from north, written with three figures (e.g. 060°).

## Compound and multiple angles
- \( \sin(A \pm B) = \sin A\cos B \pm \cos A\sin B \); \( \cos(A \pm B) = \cos A\cos B \mp \sin A\sin B \); \( \tan(A \pm B) = \dfrac{\tan A \pm \tan B}{1 \mp \tan A\tan B} \).
- **Double angles:** \( \sin 2A = 2\sin A\cos A \); \( \cos 2A = \cos^2 A - \sin^2 A = 2\cos^2 A - 1 = 1 - 2\sin^2 A \); \( \tan 2A = \dfrac{2\tan A}{1 - \tan^2 A} \).
- **Example:** If \( \sin p = \tfrac12 \) (acute) and \( \cos q = -\tfrac13 \) (obtuse), find \( \sin(p - q) \).
  - **Given:** \( \cos p = \tfrac{\sqrt3}{2} \), \( \sin q = \tfrac{\sqrt8}{3} = \tfrac{2\sqrt2}{3} \)
  - **Solution:** \( \sin p\cos q - \cos p\sin q = \tfrac12\left(-\tfrac13\right) - \tfrac{\sqrt3}{2}\cdot\tfrac{2\sqrt2}{3} \)
  - **Answer:** \( -\dfrac{1 + 2\sqrt6}{6} \)
- **Example:** \( \tan P = \dfrac{3}{x - 1} \), \( \tan Q = \dfrac{2}{x + 1} \). Then \( \tan(P - Q) = \dfrac{\frac{3}{x - 1} - \frac{2}{x + 1}}{1 + \frac{6}{x^2 - 1}} = \dfrac{x + 5}{x^2 + 5} \).
- **Exact values:** \( \sin 75° = \sin(45° + 30°) = \dfrac{\sqrt6 + \sqrt2}{4} \); \( \cos 15° = \dfrac{\sqrt6 + \sqrt2}{4} \).

## Trigonometric equations and graphs
- **Method:** reduce to one ratio (use identities), solve for the ratio, then list **all** angles in the range using ASTC.
- **Example:** Solve \( 2\cos^2\theta - 5\cos\theta = 3 \) for \( 0° \le \theta \le 360° \).
  - **Solution:** \( 2c^2 - 5c - 3 = 0 \Rightarrow (2c + 1)(c - 3) = 0 \); \( \cos\theta = 3 \) is impossible, so \( \cos\theta = -\tfrac12 \)
  - **Answer:** \( \theta = 120° \) or \( 240° \)
- **Example:** Solve \( 3\cos 2x - \sin x = 0 \), \( 0° \le x \le 360° \).
  - **Solution:** \( 3(1 - 2\sin^2 x) - \sin x = 0 \Rightarrow 6s^2 + s - 3 = 0 \Rightarrow s = \dfrac{-1 \pm \sqrt{73}}{12} \), i.e. \( s = 0.6287 \) or \( -0.7953 \)
  - **Answer:** \( x \approx 38.9°, 141.1°, 232.7°, 307.3° \)
- **Multiple angles:** for \( \tan(2x - 15°) = 1 \), \( 2x - 15° = 45°, 225°, 405°, 585° \), so \( x = 30°, 120°, 210°, 300° \) — widen the range for the inside angle.
- **Graphs:** \( y = \sin x \) and \( y = \cos x \) have period 360° and amplitude 1; \( y = \sin 2x \) has period 180°; \( y = a\cos x + b\sin x \) has maximum \( \sqrt{a^2 + b^2} \). Roots of \( f(x) = g(x) \) are the x-values where the two graphs cross.

## Past questions, step by step
- WAEC 2009: An arc of length 10.8 cm subtends 1.2 radians at the centre. Find the radius.
  - **Formula:** \( s = r\theta \) (θ in radians)
  - **Solution:** \( r = \dfrac{s}{\theta} = \dfrac{10.8}{1.2} = 9 \)
  - **Answer:** 9.0 cm
- WAEC 2006: A sector of area 3 cm² subtends 1.5 radians. Find the radius.
  - **Formula:** \( A = \tfrac12 r^2\theta \)
  - **Solution:** \( 3 = \tfrac12 r^2 (1.5) \); \( 3 = 0.75r^2 \); \( r^2 = 4 \Rightarrow r = 2 \)
  - **Answer:** 2 cm
- WAEC 2025: Find cos 165° in surd form.
  - **Solution:** 165° is in the second quadrant, where cos is negative; \( \cos 165° = -\cos 15° \); \( \cos 15° = \cos(45° - 30°) = \tfrac{\sqrt2}{2}\cdot\tfrac{\sqrt3}{2} + \tfrac{\sqrt2}{2}\cdot\tfrac12 \); \( = \tfrac{\sqrt6 + \sqrt2}{4} \)
  - **Answer:** \( -\tfrac14(\sqrt6 + \sqrt2) \)

## Common traps
- \( \sin 2A \ne 2\sin A \).
- Reject \( \cos\theta = 3 \) or \( \sin\theta = -2 \): sine and cosine lie between −1 and 1.
- Use ASTC to get the second solution in the range.
- Switch the calculator to radians for arc and sector questions in radians.

## Quick revision
- ASTC signs; special-angle values.
- \( \sin^2 + \cos^2 = 1 \); compound and double-angle formulas.
- Sine rule (pairs), cosine rule (included angle), area \( \tfrac12 ab\sin C \).
- Equations: one ratio, solve, list all angles.

=== Easy ways to remember ===
## In one minute
- **All Students Take Calculus: All, Sine, Tangent, Cosine positive.**
- **Sine of a sum: sin cos + cos sin. Cos of a sum: cos cos − sin sin.**
- **Solve for the ratio first, then find every angle.**

=== Step: Ratios and identities ===
## The basics 🧠 "ASTC and sin² + cos² = 1"
- Special angles: 30°, 45°, 60° give halves, \( \tfrac{\sqrt2}{2} \) and \( \tfrac{\sqrt3}{2} \).
- From tan x = ⅓ in the 3rd quadrant: sin and cos are both negative, hypotenuse \( \sqrt{10} \).
- \( \tfrac{1}{1 - \cos\theta} + \tfrac{1}{1 + \cos\theta} = \tfrac{2}{\sin^2\theta} \).
- Arc \( r\theta \), sector \( \tfrac12 r^2\theta \) in radians.

=== Step: Compound angles ===
## Sums and doubles 🧠 "Sine mixes, cosine keeps pairs and flips the sign"
- \( \sin(A - B) = \sin A\cos B - \cos A\sin B \).
- \( \cos 2A = 1 - 2\sin^2 A \) turns \( \cos 2x \) into sines.
- \( \tan(A - B) = \tfrac{\tan A - \tan B}{1 + \tan A\tan B} \).
- \( \sin 75° = \tfrac{\sqrt6 + \sqrt2}{4} \).

=== Step: Equations and graphs ===
## Solving 🧠 "One ratio, then every angle"
- \( 2\cos^2\theta - 5\cos\theta - 3 = 0 \Rightarrow \cos\theta = -\tfrac12 \Rightarrow 120°, 240° \).
- For \( \tan(2x - 15°) = 1 \), list values of \( 2x - 15° \) up to 705°, then solve for x.
- Graph solutions are where the two curves meet.
- Maximum of \( a\cos x + b\sin x \) is \( \sqrt{a^2 + b^2} \).

## Quick summary
- Ratios, special angles, radians and identities.
- Sine and cosine rules, bearings.
- Compound angles, trig equations and graphs.

## Quick revision: memory hooks
- 🧠 **"All Students Take Chemistry"** — positive ratios in quadrants 1 to 4: All, Sin, Tan, Cos.
- 🧠 **Radian formulas are clean:** arc \( s = r\theta \), sector \( A = \tfrac12 r^2\theta \). Change degrees with \( \times \tfrac{\pi}{180} \).
- 🧠 **Compound angles:** "sin keeps the sign, cos changes it": \( \sin(A \pm B) = \sin A\cos B \pm \cos A\sin B \), \( \cos(A \pm B) = \cos A\cos B \mp \sin A\sin B \).
- 🧠 **Double angle:** \( \sin 2A = 2\sin A\cos A \); \( \cos 2A = 1 - 2\sin^2 A = 2\cos^2 A - 1 \).
- 🧠 **\( \sin^2 + \cos^2 = 1 \)** — divide by \( \cos^2 \) for \( 1 + \tan^2 = \sec^2 \).
"""

N['Co-ordinate Geometry'] = r"""
## Distance, mid-point and division of a line
- **Distance** between \( (x_1, y_1) \) and \( (x_2, y_2) \): \( d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \).
- **Mid-point:** \( \left(\dfrac{x_1 + x_2}{2}, \dfrac{y_1 + y_2}{2}\right) \).
- **Internal division** in the ratio m : n: \( \left(\dfrac{nx_1 + mx_2}{m + n}, \dfrac{ny_1 + my_2}{m + n}\right) \). **External:** \( \left(\dfrac{mx_2 - nx_1}{m - n}, \dfrac{my_2 - ny_1}{m - n}\right) \).
- **Example:** P divides the line from (7, −5) to (−2, 7) internally in the ratio 5 : 4. Find P.
  - **Solution:** \( x = \dfrac{4(7) + 5(-2)}{9} = 2 \); \( y = \dfrac{4(-5) + 5(7)}{9} = \dfrac{15}{9} \)
  - **Answer:** \( P\left(2, \tfrac53\right) \)
- **Parallelogram:** the diagonals bisect each other, so for MNQR, \( M + Q = N + R \): with M(4, −6), N(10, 2), Q(8, 16), \( R = (4 + 8 - 10, -6 + 16 - 2) = (2, 8) \).

## The straight line
- **Gradient** \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \). Equation: \( y - y_1 = m(x - x_1) \), or \( y = mx + c \), or \( ax + by + c = 0 \) (gradient \( -\tfrac ab \)).
- **Parallel lines:** equal gradients. **Perpendicular lines:** \( m_1 m_2 = -1 \).
- **Collinear points:** equal gradients between pairs. For (5, 2), (−4, k), (2, 1): \( \dfrac{k - 2}{-9} = \dfrac{1 - 2}{-3} \Rightarrow k = -1 \).
- **Perpendicular bisector** of AB: through the mid-point with gradient \( -\tfrac{1}{m_{AB}} \).
- **Distance from a point to a line:** \( \dfrac{|ax_0 + by_0 + c|}{\sqrt{a^2 + b^2}} \).
- **Angle between two lines:** \( \tan\theta = \left|\dfrac{m_1 - m_2}{1 + m_1 m_2}\right| \).
- **Intersections:** solve the equations simultaneously. For \( y = 7 - \tfrac6x \) and \( y = 3 - 2x \): \( 3 - 2x = 7 - \tfrac6x \Rightarrow 2x^2 + 4x - 6 = 0 \Rightarrow x = 1 \) or \( -3 \): points (1, 1) and (−3, 9).

## Loci and the circle
- A **locus** is the path of points obeying a rule. Points equidistant from A and B lie on the perpendicular bisector of AB.
- **Circle** centre (a, b), radius r: \( (x - a)^2 + (y - b)^2 = r^2 \).
- **General form:** \( x^2 + y^2 + 2gx + 2fy + c = 0 \): centre \( (-g, -f) \), radius \( \sqrt{g^2 + f^2 - c} \). Divide first so the \( x^2 \) and \( y^2 \) coefficients are 1.
- **Example:** Find the centre and radius of \( 2x^2 + 2y^2 - 8x + 5y - 10 = 0 \).
  - **Solution:** divide by 2: \( x^2 + y^2 - 4x + \tfrac52 y - 5 = 0 \); \( g = -2 \), \( f = \tfrac54 \)
  - **Answer:** centre \( \left(2, -\tfrac54\right) \); radius \( \sqrt{4 + \tfrac{25}{16} + 5} = \dfrac{\sqrt{169}}{4} = \tfrac{13}{4} \)
- **Circle through three points:** substitute each into the general form (three equations), or intersect two perpendicular bisectors to get the centre.
- **Example:** (2, 1) and (6, 7) are opposite vertices of a square inscribed in a circle: the centre is the mid-point (4, 4), the radius is half the diagonal \( \tfrac12\sqrt{16 + 36} = \sqrt{13} \): \( (x - 4)^2 + (y - 4)^2 = 13 \).
- **Line meeting a circle:** substitute the line into the circle and solve the quadratic (two, one or no points: the discriminant decides; one point means the line is a tangent).

## Tangents and normals to a circle
- The tangent at P is perpendicular to the radius to P: gradient of tangent \( = -\dfrac{1}{\text{gradient of radius}} \).
- **Length of tangent** from \( (x_0, y_0) \): \( \sqrt{x_0^2 + y_0^2 + 2gx_0 + 2fy_0 + c} \).
- The normal at any point passes through the centre.

## The parabola
- \( y^2 = 4ax \): vertex (0, 0), focus (a, 0), directrix \( x = -a \). Every point is equidistant from the focus and the directrix.
- \( y = ax^2 + bx + c \) is a parabola with axis \( x = -\tfrac{b}{2a} \).

## Past questions, step by step
- WAEC 2016: E(−2, −1) and F(3, 2) are the ends of a diameter. Find the equation of the circle.
  - **Formula (diameter form):** \( (x - x_1)(x - x_2) + (y - y_1)(y - y_2) = 0 \)
  - **Solution:** \( (x + 2)(x - 3) + (y + 1)(y - 2) = 0 \); \( x^2 - x - 6 + y^2 - y - 2 = 0 \)
  - **Answer:** \( x^2 + y^2 - x - y - 8 = 0 \)
- WAEC 2021: Find the radius of \( 2x^2 - 4x + 2y^2 - 6y - 2 = 0 \).
  - **Method:** make the \( x^2 \) and \( y^2 \) coefficients 1 first.
  - **Solution:** divide by 2: \( x^2 + y^2 - 2x - 3y - 1 = 0 \); centre \( \left(1, \tfrac32\right) \); \( r^2 = 1 + \tfrac94 + 1 = \tfrac{17}{4} \); \( r = \tfrac{\sqrt{17}}{2} \)
  - **Answer:** \( \dfrac{\sqrt{17}}{2} \)
- WAEC 2018: Find the tangent to \( x^2 + y^2 - 4x - 2y = 0 \) at (1, 3).
  - **Fact:** the tangent is perpendicular to the radius at the point of contact.
  - **Solution:** centre (2, 1); radius gradient \( \dfrac{3 - 1}{1 - 2} = -2 \); tangent gradient \( \tfrac12 \); \( y - 3 = \tfrac12(x - 1) \); \( 2y - 6 = x - 1 \)
  - **Answer:** \( 2y - x - 5 = 0 \)
- WAEC 2017: Find the line of symmetry of \( y = 5 - x - 2x^2 \).
  - **Formula:** \( x = -\dfrac{b}{2a} \)
  - **Solution:** a = −2, b = −1; \( x = -\dfrac{-1}{2(-2)} = -\tfrac14 \)
  - **Answer:** \( x = -\tfrac14 \)

## Common traps
- Perpendicular gradients multiply to −1: \( 2 \) and \( -\tfrac12 \).
- In the general circle equation the centre has the **opposite** signs of g and f.
- Make the \( x^2 \) and \( y^2 \) coefficients 1 before reading g, f and c.
- The ratio m : n in division: m goes with the **second** point.

## Quick revision
- Distance, mid-point and section formulas.
- \( y - y_1 = m(x - x_1) \); parallel equal m; perpendicular \( m_1m_2 = -1 \).
- Circle \( (x - a)^2 + (y - b)^2 = r^2 \); general form centre \( (-g, -f) \).
- Tangent ⊥ radius.

=== Easy ways to remember ===
## In one minute
- **Perpendicular: flip and change sign.**
- **Centre is (−g, −f).**
- **Tangent meets the radius at a right angle.**

=== Step: Points and lines ===
## Lines 🧠 "Rise over run"
- Gradient \( \tfrac{y_2 - y_1}{x_2 - x_1} \); line \( y - y_1 = m(x - x_1) \).
- Internal division 5 : 4 of (7, −5) to (−2, 7) gives \( (2, \tfrac53) \).
- Parallelogram: \( R = M + Q - N \).
- Collinear points have equal gradients.

=== Step: Circles ===
## Equation of a circle 🧠 "Centre (−g, −f), radius √(g² + f² − c)"
- Divide by the \( x^2 \) coefficient first.
- \( 2x^2 + 2y^2 - 8x + 5y - 10 = 0 \): centre \( (2, -\tfrac54) \), radius \( \tfrac{13}{4} \).
- Through three points: three equations, or two perpendicular bisectors.
- A square's diagonal is a diameter of its circumcircle.

=== Step: Tangents, intersections and loci ===
## Meeting lines and curves 🧠 "Substitute and solve the quadratic"
- Line and circle: substitute; the discriminant counts the meeting points.
- Tangent gradient is \( -\tfrac{1}{\text{radius gradient}} \).
- Locus equidistant from two points: the perpendicular bisector.
- Parabola \( y^2 = 4ax \): focus (a, 0), directrix x = −a.

## Quick summary
- Distance, mid-point, division and straight lines.
- Circles, tangents and loci.
- The parabola.

## Quick revision: memory hooks
- 🧠 **Circle \( x^2 + y^2 + 2gx + 2fy + c = 0 \): "centre is minus half the x and y numbers"** → (−g, −f); \( r = \sqrt{g^2 + f^2 - c} \).
- 🧠 **"Divide first":** the \( x^2 \) and \( y^2 \) coefficients must both be 1 before reading the centre.
- 🧠 **"Tangent meets radius at 90°"** → tangent gradient = negative reciprocal of the radius gradient.
- 🧠 **Diameter ends known? Use \( (x - x_1)(x - x_2) + (y - y_1)(y - y_2) = 0 \)** — no centre needed.
- 🧠 **Parabola turns at \( x = -\tfrac{b}{2a} \)** — its line of symmetry.
"""

N['Differentiation'] = r"""
## Limits and first principles
- \( \lim_{x \to a} f(x) \) is the value f(x) approaches as x approaches a. If direct substitution gives \( \tfrac00 \), factorise and cancel first.
- **Example:** \( \lim_{x \to 2} \dfrac{x^2 - 4}{x - 2} = \lim_{x \to 2}(x + 2) = 4 \).
- **Derivative from first principles:** \( f'(x) = \lim_{h \to 0} \dfrac{f(x + h) - f(x)}{h} \).
- **Example:** Differentiate \( 3x^2 + 2x - 1 \) from first principles.
  - **Solution:** \( f(x + h) - f(x) = 3(2xh + h^2) + 2h = 6xh + 3h^2 + 2h \); divide by h: \( 6x + 3h + 2 \)
  - **Answer:** \( f'(x) = 6x + 2 \) (let \( h \to 0 \))

## Rules of differentiation
- **Power rule:** \( \dfrac{d}{dx}x^n = nx^{n - 1} \); constants differentiate to 0; \( \dfrac{d}{dx}[af + bg] = af' + bg' \).
- **Product rule:** \( \dfrac{d}{dx}(uv) = u\dfrac{dv}{dx} + v\dfrac{du}{dx} \).
- **Quotient rule:** \( \dfrac{d}{dx}\left(\dfrac uv\right) = \dfrac{v\frac{du}{dx} - u\frac{dv}{dx}}{v^2} \).
- **Chain rule:** \( \dfrac{dy}{dx} = \dfrac{dy}{du}\cdot\dfrac{du}{dx} \): \( \dfrac{d}{dx}(2x + 3)^7 = 7(2x + 3)^6 \cdot 2 = 14(2x + 3)^6 \).
- **Example:** Differentiate \( y = x^2(1 + x)^{\frac32} \).
  - **Solution:** \( y' = 2x(1 + x)^{\frac32} + x^2 \cdot \tfrac32(1 + x)^{\frac12} \)
  - **Answer:** \( y' = \tfrac12 x(1 + x)^{\frac12}(7x + 4) \)
- **Example:** Differentiate \( \dfrac{x^2 + 1}{(x + 1)^2} \).
  - **Solution:** \( \dfrac{2x(x + 1)^2 - (x^2 + 1)\cdot 2(x + 1)}{(x + 1)^4} = \dfrac{2x(x + 1) - 2(x^2 + 1)}{(x + 1)^3} \)
  - **Answer:** \( \dfrac{2(x - 1)}{(x + 1)^3} \)

## Trigonometric, exponential and logarithmic functions
- \( \dfrac{d}{dx}\sin x = \cos x \); \( \dfrac{d}{dx}\cos x = -\sin x \); \( \dfrac{d}{dx}\tan x = \sec^2 x \) (x in radians).
- \( \dfrac{d}{dx}\sin ax = a\cos ax \); \( \dfrac{d}{dx}\cos ax = -a\sin ax \).
- \( \dfrac{d}{dx}e^x = e^x \); \( \dfrac{d}{dx}e^{ax} = ae^{ax} \); \( \dfrac{d}{dx}\ln x = \dfrac1x \); \( \dfrac{d}{dx}\ln f(x) = \dfrac{f'(x)}{f(x)} \).
- **Example:** \( \dfrac{d}{dx}\left(e^{2x}\sin 3x\right) = e^{2x}(2\sin 3x + 3\cos 3x) \).

## Implicit differentiation
- Differentiate every term with respect to x; each y-term gets a factor \( \dfrac{dy}{dx} \); then make \( \dfrac{dy}{dx} \) the subject.
- **Example:** Find the gradient of \( x^3 + y^3 - 2xy = 11 \) at (2, −1).
  - **Solution:** \( 3x^2 + 3y^2 y' - 2y - 2xy' = 0 \Rightarrow y'(3y^2 - 2x) = 2y - 3x^2 \); at (2, −1): \( y'(3 - 4) = -2 - 12 \)
  - **Answer:** \( \dfrac{dy}{dx} = 14 \)
- **Example:** Gradient of \( xy^2 + x^2y = 4xy \) at (1, 3): \( y^2 + 2xyy' + 2xy + x^2y' = 4y + 4xy' \); at (1, 3): \( 9 + 6y' + 6 + y' = 12 + 4y' \Rightarrow 3y' = -3 \), so the gradient is −1.

## Applications
- **Tangent** at \( (x_1, y_1) \): gradient \( m = f'(x_1) \); \( y - y_1 = m(x - x_1) \). **Normal:** gradient \( -\tfrac1m \).
- **Example:** Normal to \( y = 7x - 5x^2 \) at x = 2: \( y = -6 \), \( y' = 7 - 10x = -13 \), normal gradient \( \tfrac{1}{13} \): \( y + 6 = \tfrac{1}{13}(x - 2) \), i.e. \( x - 13y - 80 = 0 \).
- **Stationary points:** \( \dfrac{dy}{dx} = 0 \). **Second derivative test:** \( \dfrac{d^2y}{dx^2} > 0 \) minimum; \( < 0 \) maximum.
- **Example:** Find the turning points of \( y = 2x^3 - 3x^2 - 12x + 4 \).
  - **Solution:** \( y' = 6x^2 - 6x - 12 = 6(x - 2)(x + 1) = 0 \Rightarrow x = 2, -1 \); \( y'' = 12x - 6 \)
  - **Answer:** maximum (−1, 11), minimum (2, −16)
- **Rates of change:** \( \dfrac{dA}{dt} = \dfrac{dA}{dr}\cdot\dfrac{dr}{dt} \).
- **Example:** The volume of a cube increases at \( 3\tfrac12\ \mathrm{cm^3\,s^{-1}} \). Find the rate of increase of its side when the side is 6 cm.
  - **Formula:** \( V = x^3 \), \( \dfrac{dV}{dt} = 3x^2\dfrac{dx}{dt} \)
  - **Solution:** \( 3.5 = 3(36)\dfrac{dx}{dt} \)
  - **Answer:** \( \dfrac{dx}{dt} = \dfrac{3.5}{108} \approx 0.0324\ \mathrm{cm\,s^{-1}} \)
- **Small changes:** \( \delta y \approx \dfrac{dy}{dx}\,\delta x \).
- **Motion:** \( v = \dfrac{ds}{dt} \), \( a = \dfrac{dv}{dt} = \dfrac{d^2s}{dt^2} \); at rest when v = 0.
- **Max/min problems:** write the quantity in one variable, differentiate, set to 0, and check the nature.

## Past questions, step by step
- WAEC 2010: A stone's height is \( h = 45t - 9t^2 \). Find the maximum height.
  - **Solution:** \( \dfrac{dh}{dt} = 45 - 18t = 0 \Rightarrow t = 2.5 \); \( h = 45(2.5) - 9(2.5)^2 \); \( = 112.5 - 56.25 = 56.25 \)
  - **Answer:** 56.25 m
- WAEC 2013: Given \( x^2 + xy - 5 = 0 \), find \( \dfrac{dy}{dx} \).
  - **Method (implicit):** differentiate every term in x; xy needs the product rule.
  - **Solution:** \( 2x + \left(y + x\dfrac{dy}{dx}\right) = 0 \); \( x\dfrac{dy}{dx} = -(2x + y) \); \( \dfrac{dy}{dx} = -\dfrac{2x + y}{x} \)
  - **Answer:** \( \dfrac{-(2x + y)}{x} \)
- WAEC 2012: Differentiate \( \dfrac{x}{x + 1} \).
  - **Formula (quotient rule):** \( \dfrac{vu' - uv'}{v^2} \)
  - **Solution:** u = x, v = x + 1; \( \dfrac{(x + 1)(1) - x(1)}{(x + 1)^2} = \dfrac{1}{(x + 1)^2} \)
  - **Answer:** \( \dfrac{1}{(x + 1)^2} \)
- WAEC 2014: Differentiate \( \sqrt[3]{3x^3 + 1} \).
  - **Formula (chain rule):** \( \dfrac{d}{dx}u^n = nu^{n-1}\dfrac{du}{dx} \)
  - **Solution:** \( (3x^3 + 1)^{1/3} \); \( \tfrac13(3x^3 + 1)^{-2/3} \times 9x^2 \); \( = \dfrac{3x^2}{\sqrt[3]{(3x^3 + 1)^2}} \)
  - **Answer:** \( \dfrac{3x^2}{\sqrt[3]{(3x^3 + 1)^2}} \)

## Common traps
- Differentiate the inside too (chain rule).
- In the quotient rule the order is \( v u' - u v' \) on top.
- Normal gradient is \( -\tfrac{1}{m} \), not \( -m \).
- Trig derivatives need radians.
- A stationary point needs \( y' = 0 \); check its nature with \( y'' \).

## Quick revision
- \( x^n \to nx^{n - 1} \); product, quotient and chain rules.
- \( \sin \to \cos \), \( \cos \to -\sin \), \( e^{ax} \to ae^{ax} \), \( \ln x \to \tfrac1x \).
- Implicit: each y-term gets \( y' \).
- Tangent, normal, stationary points, rates of change, small changes.

=== Easy ways to remember ===
## In one minute
- **Bring the power down, reduce it by one.**
- **Quotient: low d-high minus high d-low, over low squared.**
- **Stationary: y′ = 0; then y″ tells max (negative) or min (positive).**

=== Step: Rules ===
## How to differentiate 🧠 "Power down, power less one"
- \( 3x^2 + 2x - 1 \to 6x + 2 \).
- Product: \( uv' + vu' \); quotient: \( \tfrac{vu' - uv'}{v^2} \).
- Chain: \( (2x + 3)^7 \to 14(2x + 3)^6 \).
- \( \sin ax \to a\cos ax \), \( e^{ax} \to ae^{ax} \).

=== Step: Implicit and first principles ===
## Hidden y 🧠 "Every y gets a dy/dx"
- \( x^3 + y^3 - 2xy = 11 \) at (2, −1) gives gradient 14.
- Collect the \( y' \) terms on one side and factor out \( y' \).
- First principles: \( \tfrac{f(x + h) - f(x)}{h} \), then let h → 0.
- A limit giving \( \tfrac00 \): factorise and cancel.

=== Step: Applications ===
## Using derivatives 🧠 "Set y′ = 0, test with y″"
- \( 2x^3 - 3x^2 - 12x + 4 \): max (−1, 11), min (2, −16).
- Tangent \( y - y_1 = m(x - x_1) \); normal gradient \( -\tfrac1m \).
- Rates: \( \tfrac{dV}{dt} = \tfrac{dV}{dx}\cdot\tfrac{dx}{dt} \).
- Motion: v = ds/dt, a = dv/dt; at rest when v = 0.

## Quick summary
- Limits and first principles.
- Rules for polynomials, products, quotients, chains, trig, exponential and log functions.
- Tangents, normals, stationary points, rates and small changes.

## Quick revision: memory hooks
- 🧠 **"Power down, one off":** \( x^n \to nx^{n-1} \).
- 🧠 **Chain "outside, then inside".** Product "first d-second + second d-first". Quotient "low d-high minus high d-low, over low squared".
- 🧠 **Implicit: "every y gets a dy/dx tag"** when you differentiate it; then collect the dy/dx terms.
- 🧠 **Max/min: "flat top, flat bottom"** → derivative 0; second derivative negative = maximum.
- 🧠 **"Divide before you differentiate"** when the bottom is a single term: \( \tfrac{5x^3 + x^2}{x} = 5x^2 + x \).
"""

N['Integration'] = r"""
## Indefinite integrals
- Integration reverses differentiation: \( \int x^n\,dx = \dfrac{x^{n + 1}}{n + 1} + c \) (\( n \neq -1 \)); \( \int \tfrac1x\,dx = \ln|x| + c \).
- \( \int (ax + b)^n\,dx = \dfrac{(ax + b)^{n + 1}}{a(n + 1)} + c \).
- \( \int \sin ax\,dx = -\tfrac1a\cos ax + c \); \( \int \cos ax\,dx = \tfrac1a\sin ax + c \); \( \int e^{ax}\,dx = \tfrac1a e^{ax} + c \).
- **Always add the constant c** for an indefinite integral. Expand brackets and split fractions before integrating.
- **Example:** If \( f(x) = \int (4x - x^2)\,dx \) and \( f(3) = 21 \), find f(x).
  - **Solution:** \( f(x) = 2x^2 - \tfrac{x^3}{3} + c \); \( 18 - 9 + c = 21 \Rightarrow c = 12 \)
  - **Answer:** \( f(x) = 2x^2 - \tfrac{x^3}{3} + 12 \)
- **Example:** \( f''(x) = 2 \), \( f'(1) = 0 \), \( f(0) = -8 \): \( f'(x) = 2x - 2 \), \( f(x) = x^2 - 2x - 8 \).
- **Example:** \( \int \dfrac{x + 3}{x^2 + 6x + 9}\,dx = \int \dfrac{1}{x + 3}\,dx = \ln|x + 3| + c \).

## Definite integrals
- \( \int_a^b f(x)\,dx = F(b) - F(a) \) (no c).
- **Example:** Evaluate \( \int_1^4 \dfrac{x(3x - 2)}{2\sqrt x}\,dx \).
  - **Solution:** \( \dfrac{3x^2 - 2x}{2x^{1/2}} = \tfrac32 x^{3/2} - x^{1/2} \); integral \( = \left[\tfrac35 x^{5/2} - \tfrac23 x^{3/2}\right]_1^4 = \left(\tfrac{96}{5} - \tfrac{16}{3}\right) - \left(\tfrac35 - \tfrac23\right) \)
  - **Answer:** \( \tfrac{93}{5} - \tfrac{14}{3} = \tfrac{209}{15} \)
- **Example:** \( \int_1^3 (3x - 2)^5\,dx = \left[\dfrac{(3x - 2)^6}{18}\right]_1^3 = \dfrac{7^6 - 1}{18} = \dfrac{117648}{18} = 6536 \).

## Substitution and trigonometric integrals
- Choose u (often the inside of a bracket or root), write du in terms of dx, change the limits, integrate in u.
- **Example:** Evaluate \( \int_1^2 \dfrac{x}{\sqrt{5 - x^2}}\,dx \) with \( u = 5 - x^2 \).
  - **Solution:** \( du = -2x\,dx \); limits \( x = 1 \to u = 4 \), \( x = 2 \to u = 1 \); \( \int_4^1 -\tfrac12 u^{-1/2}\,du = \left[u^{1/2}\right]_1^4 \)
  - **Answer:** \( 2 - 1 = 1 \)
- **Example:** \( \int x\sqrt{x^2 + 1}\,dx = \tfrac13 (x^2 + 1)^{3/2} + c \) (u = x² + 1).
- **Trig:** \( \int_0^{\pi/2} \cos x\,dx = 1 \); use \( \sin^2 x = \tfrac12(1 - \cos 2x) \) and \( \cos^2 x = \tfrac12(1 + \cos 2x) \) to integrate squares.
- **Partial fractions first:** \( \int_1^3 \dfrac{x - 1}{(x + 1)^2}\,dx = \int_1^3 \left(\dfrac{1}{x + 1} - \dfrac{2}{(x + 1)^2}\right)dx = \left[\ln(x + 1) + \dfrac{2}{x + 1}\right]_1^3 = \ln 2 - \tfrac12 \).

## Areas, volumes and kinematics
- **Area** between a curve and the x-axis: \( \int_a^b y\,dx \). Area below the axis comes out negative: find the roots, integrate each part separately and add the **absolute** values.
- **Example:** Total area between \( y = 9x - x^3 \) and the x-axis.
  - **Solution:** roots −3, 0, 3; \( \int_0^3 (9x - x^3)\,dx = \left[\tfrac92 x^2 - \tfrac14 x^4\right]_0^3 = \tfrac{81}{2} - \tfrac{81}{4} = \tfrac{81}{4} \); by symmetry the other part has the same size
  - **Answer:** \( \tfrac{81}{2} \) square units
- **Area between two curves:** \( \int_a^b (\text{upper} - \text{lower})\,dx \) between their intersections.
- **Volume of revolution** about the x-axis: \( V = \pi\int_a^b y^2\,dx \).
- **Kinematics:** \( v = \int a\,dt \), \( s = \int v\,dt \) (use the initial conditions for c).
- **Example:** A particle starts from rest with \( a = 10t - 4t^2 \). Then \( v = 5t^2 - \tfrac43 t^3 \) (c = 0).

## The trapezium rule
- With strips of width h and ordinates \( y_0, y_1, \dots, y_n \): \( \int_a^b y\,dx \approx \dfrac h2\left[y_0 + y_n + 2(y_1 + \dots + y_{n - 1})\right] \). n strips need **n + 1 ordinates**; \( h = \tfrac{b - a}{n} \).
- **Example:** Use five ordinates for \( \int_0^1 \dfrac{3}{1 + x^2}\,dx \).
  - **Given:** h = 0.25; y = 3, 2.8235, 2.4, 1.92, 1.5
  - **Solution:** \( 0.125[3 + 1.5 + 2(2.8235 + 2.4 + 1.92)] = 0.125(18.787) \)
  - **Answer:** \( \approx 2.348 \) (the exact value is \( \tfrac{3\pi}{4} \approx 2.356 \))

## Past questions, step by step
- WAEC 2012: Evaluate \( \int_{-2}^{3}(3x^2 - 2x - 12)\,dx \).
  - **Solution:** \( [x^3 - x^2 - 12x]_{-2}^{3} \); at 3: \( 27 - 9 - 36 = -18 \); at −2: \( -8 - 4 + 24 = 12 \); \( -18 - 12 = -30 \)
  - **Answer:** −30
- WAEC 2022: Evaluate \( \int_0^1 x^2(x^3 + 2)^3\,dx \).
  - **Method (substitution):** let \( u = x^3 + 2 \), so \( du = 3x^2\,dx \); the limits become 2 and 3.
  - **Solution:** \( \tfrac13\int_2^3 u^3\,du \); \( = \tfrac13\left[\tfrac{u^4}{4}\right]_2^3 \); \( = \tfrac{1}{12}(81 - 16) = \tfrac{65}{12} \)
  - **Answer:** \( \tfrac{65}{12} \)
- WAEC 2020: If \( \int_0^3 (px^2 + 16)\,dx = 129 \), find p.
  - **Solution:** \( \left[\tfrac{px^3}{3} + 16x\right]_0^3 = 9p + 48 \); \( 9p + 48 = 129 \); \( 9p = 81 \Rightarrow p = 9 \)
  - **Answer:** 9
- WAEC 2017: Evaluate \( \int_{-1}^{0}(x + 1)(x - 2)\,dx \).
  - **Solution:** expand: \( x^2 - x - 2 \); \( \left[\tfrac{x^3}{3} - \tfrac{x^2}{2} - 2x\right]_{-1}^{0} \); at 0: 0; at −1: \( -\tfrac13 - \tfrac12 + 2 = \tfrac76 \); \( 0 - \tfrac76 = -\tfrac76 \)
  - **Answer:** \( -\tfrac76 \)

## Common traps
- Add c to every indefinite integral.
- \( \int x^{-1}\,dx = \ln|x| \), not \( \tfrac{x^0}{0} \).
- Divide by the coefficient of x when integrating \( (ax + b)^n \).
- Split areas at the roots; do not let positive and negative parts cancel.
- Seven ordinates means six strips.

## Quick revision
- \( \int x^n = \tfrac{x^{n + 1}}{n + 1} + c \); definite: top limit minus bottom limit.
- Substitution: change dx and the limits.
- Area \( \int y\,dx \); between curves upper − lower; volume \( \pi\int y^2\,dx \).
- Trapezium rule \( \tfrac h2[\text{ends} + 2 \times \text{middles}] \).

=== Easy ways to remember ===
## In one minute
- **Raise the power by one, divide by the new power, add c.**
- **Areas below the axis count as positive.**
- **Trapezium: half the width × (ends + twice the middles).**

=== Step: Indefinite and definite integrals ===
## Reversing derivatives 🧠 "Up one, divide by it"
- \( \int (4x - x^2)\,dx = 2x^2 - \tfrac{x^3}{3} + c \); use a given value to find c.
- Divide by \( \sqrt x \) first: \( \tfrac{3x^2 - 2x}{2\sqrt x} = \tfrac32 x^{3/2} - x^{1/2} \).
- \( \int (3x - 2)^5\,dx = \tfrac{(3x - 2)^6}{18} + c \).
- Definite: F(b) − F(a), no c.

=== Step: Substitution ===
## Changing variable 🧠 "Change dx and the limits"
- \( u = 5 - x^2 \): \( \int_1^2 \tfrac{x}{\sqrt{5 - x^2}}\,dx = 1 \).
- \( \int x\sqrt{x^2 + 1}\,dx = \tfrac13(x^2 + 1)^{3/2} + c \).
- Split rational functions into partial fractions first.
- \( \sin^2 x = \tfrac12(1 - \cos 2x) \) for squares of trig functions.

=== Step: Areas and the trapezium rule ===
## Applications 🧠 "Split at the roots"
- Area of \( y = 9x - x^3 \) with the x-axis: two pieces of \( \tfrac{81}{4} \), total \( \tfrac{81}{2} \).
- Between curves: integrate upper − lower.
- Volume: \( \pi\int y^2\,dx \).
- Trapezium rule: n + 1 ordinates for n strips.

## Quick summary
- Indefinite and definite integrals.
- Substitution, trigonometric and partial-fraction integrals.
- Areas, volumes, kinematics and the trapezium rule.

## Quick revision: memory hooks
- 🧠 **"Up one, divide by the new power"** — and "+ c" for indefinite integrals.
- 🧠 **"Top minus bottom"** for limits — work each value in brackets to save the signs.
- 🧠 **Bracket to a power, linear inside: "divide by the inside's x-number too":** \( \int (ax + b)^n dx = \dfrac{(ax + b)^{n+1}}{a(n + 1)} \).
- 🧠 **Spot the derivative outside:** \( x^2 \) outside \( (x^3 + 2)^3 \) → substitute \( u = x^3 + 2 \).
- 🧠 **"Expand or split first":** brackets multiplied out; fractions over a single term divided out.
"""
