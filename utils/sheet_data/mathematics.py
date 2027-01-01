r"""Mathematics formula sheet: every JAMB syllabus topic (the headings match the
coded topics in utils/ready_notes/mathematics.py PLAN). Each formula says what
its letters stand for; "⚡ Shortcut:" gives the fastest exam route where one
exists. Maths only in \( \) and \[ \].
"""

BODY = r"""
## Number bases / Modular Arithmetic
- **Base b to base 10:** \( (d_2 d_1 d_0)_b = d_2 b^2 + d_1 b + d_0 \) ⚡ Where: \(b\) = the base, \(d\) = the digits (each less than \(b\)) ⚡ Shortcut: work left to right: (first digit × b + next digit) × b + next digit …
- **Base 10 to base b:** divide by \(b\) again and again; read the remainders from the bottom up
- **Base 2 ↔ 8 ↔ 16:** group binary digits in 3s for base 8, in 4s for base 16 (from the right) ⚡ Shortcut: \(110\,101_2 = 65_8\) because \(110 = 6\), \(101 = 5\)
- **Divisibility in base b:** a number is divisible by \(b-1\) when the sum of its digits is ⚡ Shortcut: \(243_5\): digits add to 9, and \(5-1=4\) does not divide 9, so \(243_5\) is not divisible by 4
- **Modular arithmetic:** \( a \equiv r \pmod m \) means \(a\) leaves remainder \(r\) when divided by \(m\) ⚡ Where: \(m\) = the modulus, \(0 \le r < m\) ⚡ Shortcut: reduce each number (mod m) first, then add or multiply; for powers, find the cycle (\(2^1, 2^2, 2^3, 2^4 \equiv 2, 4, 3, 1 \pmod 5\), repeats every 4)
- **Negative numbers:** \( -a \pmod m = m - (a \bmod m) \) ⚡ Shortcut: \( -3 \equiv 4 \pmod 7 \)
- **Days of the week:** use mod 7 ⚡ Shortcut: 100 days after Monday: \(100 \equiv 2 \pmod 7\), so Wednesday
- **Last digit (units digit) cycles:** 2 → 2, 4, 8, 6 · 3 → 3, 9, 7, 1 · 7 → 7, 9, 3, 1 · 8 → 8, 4, 2, 6 (cycle of 4); 0, 1, 5, 6 never change ⚡ Shortcut: units digit of \(7^{22}\): \(22 \equiv 2 \pmod 4\), so 9

## Fractions, Decimals, Approximations and Percentages
- **Percentage change:** \( \dfrac{\text{new} - \text{old}}{\text{old}} \times 100\% \) ⚡ Shortcut: always divide by the OLD value
- **Successive changes:** \(a\%\) then \(b\%\) gives a net change of \( a + b + \dfrac{ab}{100} \) % ⚡ Where: use a minus sign for a decrease ⚡ Shortcut: up 20% then down 20% \(= 20 - 20 - 4 = -4\%\)
- **Reverse percentage:** original \( = \dfrac{\text{new value}}{1 \pm \frac{p}{100}} \) ⚡ Where: \(p\) = the percentage increase (+) or decrease (−) ⚡ Shortcut: after a 25% rise the price is ₦500, so the old price is \(500 \div 1.25 = ₦400\)
- **Profit and loss:** profit % \( = \dfrac{SP - CP}{CP} \times 100 \) · \( SP = CP\left(1 + \dfrac{p}{100}\right) \) ⚡ Where: \(SP\) = selling price, \(CP\) = cost price, \(p\) = profit % (negative for a loss)
- **Discount:** sale price \( = \) marked price \( \times \left(1 - \dfrac{d}{100}\right) \) ⚡ Where: \(d\) = discount %
- **Simple interest:** \( I = \dfrac{PRT}{100} \) · amount \( A = P + I \) ⚡ Where: \(P\) = principal, \(R\) = rate % per year, \(T\) = time in years ⚡ Shortcut: time to double with simple interest \( = \dfrac{100}{R} \) years
- **Compound interest:** \( A = P\left(1 + \dfrac{R}{100}\right)^n \) · interest \( = A - P \) ⚡ Where: \(n\) = number of years (or periods) ⚡ Shortcut: compound − simple interest for 2 years \( = P\left(\dfrac{R}{100}\right)^2 \)
- **Depreciation:** \( A = P\left(1 - \dfrac{R}{100}\right)^n \) ⚡ Where: \(R\) = depreciation rate % per year
- **Percentage error:** \( \dfrac{\text{error}}{\text{actual value}} \times 100\% \) ⚡ Shortcut: the greatest possible error of a measurement is half of its last unit (12.4 cm → ±0.05 cm)
- **Ratio sharing:** share of A \( = \dfrac{a}{a+b+c} \times \) total ⚡ Where: \(a : b : c\) = the ratio
- **Recurring decimal to fraction:** \( 0.\dot{a} = \dfrac{a}{9} \), \( 0.\dot{a}\dot{b} = \dfrac{ab}{99} \) ⚡ Shortcut: \(0.\dot{3}\dot{6} = \tfrac{36}{99} = \tfrac{4}{11}\)
- **Standard form:** \( A \times 10^n \) with \( 1 \le A < 10 \) ⚡ Shortcut: count how far the point moves; left makes \(n\) positive

## Indices, Logarithms and Surds
- **Laws of indices:** \( a^m \times a^n = a^{m+n} \) · \( a^m \div a^n = a^{m-n} \) · \( (a^m)^n = a^{mn} \) · \( (ab)^n = a^n b^n \)
- **Special indices:** \( a^0 = 1 \) · \( a^{-n} = \dfrac{1}{a^n} \) · \( a^{\frac{m}{n}} = \left(\sqrt[n]{a}\right)^m \) ⚡ Shortcut: \(27^{-\frac23}\): root first, \(\sqrt[3]{27} = 3\), then \(3^{-2} = \tfrac19\)
- **Index equations:** write both sides with the same base, then equate powers: \( a^x = a^y \Rightarrow x = y \) ⚡ Shortcut: \(4^{x} = 8\): \(2^{2x} = 2^3\), so \(x = \tfrac32\)
- **Laws of logarithms:** \( \log_a xy = \log_a x + \log_a y \) · \( \log_a \dfrac{x}{y} = \log_a x - \log_a y \) · \( \log_a x^n = n \log_a x \)
- **Log facts:** \( \log_a a = 1 \) · \( \log_a 1 = 0 \) · \( a^{\log_a x} = x \) · \( \log_a x = y \iff a^y = x \)
- **Change of base:** \( \log_a x = \dfrac{\log_b x}{\log_b a} \) ⚡ Shortcut: chain rule of logs \( \log_a b \times \log_b c = \log_a c \); and \( \log_a b = \dfrac{1}{\log_b a} \)
- **Power of the base:** \( \log_{a^n} b^m = \dfrac{m}{n}\log_a b \) ⚡ Shortcut: \( \log_{8} 32 = \log_{2^3} 2^5 = \tfrac53 \)
- **Useful values:** \( \log_{10} 2 \approx 0.3010 \), \( \log_{10} 3 \approx 0.4771 \), \( \log_{10} 5 = 1 - \log_{10} 2 \approx 0.6990 \)
- **Surds:** \( \sqrt{ab} = \sqrt{a}\sqrt{b} \) · \( \sqrt{\dfrac{a}{b}} = \dfrac{\sqrt a}{\sqrt b} \) · \( (\sqrt a + \sqrt b)(\sqrt a - \sqrt b) = a - b \)
- **Rationalising:** multiply top and bottom of \( \dfrac{1}{\sqrt a + \sqrt b} \) by \( \sqrt a - \sqrt b \) (the conjugate) ⚡ Shortcut: \( \dfrac{1}{\sqrt a + \sqrt b} = \dfrac{\sqrt a - \sqrt b}{a - b} \)
- **Square root of a surd:** \( \sqrt{a + 2\sqrt b} = \sqrt x + \sqrt y \) where \( x + y = a \) and \( xy = b \) ⚡ Shortcut: \( \sqrt{7 + 2\sqrt{10}} = \sqrt5 + \sqrt2 \) (5 + 2 = 7, 5 × 2 = 10)

## Sets
- **Two sets:** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \) ⚡ Where: \(n(\;)\) = number of elements ⚡ Shortcut: "neither" \( = n(U) - n(A \cup B) \); "only A" \( = n(A) - n(A \cap B) \)
- **Three sets:** \( n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(B \cap C) - n(A \cap C) + n(A \cap B \cap C) \) ⚡ Shortcut: in a Venn diagram, fill the centre first, then the pairs, then the "only" parts
- **Subsets:** a set of \(n\) elements has \( 2^n \) subsets and \( 2^n - 1 \) proper subsets ⚡ Shortcut: subsets with exactly \(r\) elements \( = {}^nC_r \)
- **De Morgan's laws:** \( (A \cup B)' = A' \cap B' \) · \( (A \cap B)' = A' \cup B' \) ⚡ Shortcut: the dash flips \(\cup\) into \(\cap\) and back
- **Other laws:** \( A \cup A' = U \) · \( A \cap A' = \varnothing \) · \( A \cap (B \cup C) = (A \cap B) \cup (A \cap C) \)

## Polynomials
- **Remainder theorem:** dividing \( f(x) \) by \( (x - a) \) leaves remainder \( f(a) \); by \( (ax - b) \) leaves \( f\left(\tfrac{b}{a}\right) \)
- **Factor theorem:** \( (x - a) \) is a factor when \( f(a) = 0 \) ⚡ Shortcut: coefficients add to 0 → \((x - 1)\) is a factor; \( f(-1) = 0 \) (alternate signs add to 0) → \((x + 1)\) is a factor
- **Quadratic formula:** \( x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \) for \( ax^2 + bx + c = 0 \) ⚡ Where: \( b^2 - 4ac \) = the discriminant: > 0 two real roots, = 0 equal roots, < 0 no real roots
- **Roots of a quadratic:** \( \alpha + \beta = -\dfrac{b}{a} \) · \( \alpha\beta = \dfrac{c}{a} \) · equation from roots: \( x^2 - (\alpha + \beta)x + \alpha\beta = 0 \)
- **Symmetric roots:** \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \) · \( (\alpha - \beta)^2 = (\alpha + \beta)^2 - 4\alpha\beta \) · \( \dfrac1\alpha + \dfrac1\beta = \dfrac{\alpha + \beta}{\alpha\beta} \) · \( \alpha^3 + \beta^3 = (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta) \) ⚡ Shortcut: never solve for the roots; use the sum and product
- **Roots of a cubic** \( ax^3 + bx^2 + cx + d = 0 \): \( \alpha + \beta + \gamma = -\dfrac{b}{a} \) · \( \alpha\beta + \beta\gamma + \gamma\alpha = \dfrac{c}{a} \) · \( \alpha\beta\gamma = -\dfrac{d}{a} \)
- **Turning point of** \( y = ax^2 + bx + c \): \( x = -\dfrac{b}{2a} \), least or greatest value \( = \dfrac{4ac - b^2}{4a} \) ⚡ Shortcut: \(a > 0\) gives a minimum, \(a < 0\) a maximum
- **Completing the square:** \( x^2 + bx = \left(x + \tfrac{b}{2}\right)^2 - \tfrac{b^2}{4} \)
- **Identities:** \( a^2 - b^2 = (a-b)(a+b) \) · \( a^3 - b^3 = (a-b)(a^2 + ab + b^2) \) · \( a^3 + b^3 = (a+b)(a^2 - ab + b^2) \)

## Variation
- **Direct:** \( y = kx \) · **inverse:** \( y = \dfrac{k}{x} \) · **joint:** \( y = kxz \) · **partial:** \( y = a + kx \) ⚡ Where: \(k\) = the constant of variation
- **Two readings:** direct \( y_2 = y_1 \dfrac{x_2}{x_1} \) · inverse \( y_2 = y_1 \dfrac{x_1}{x_2} \) · \( y \propto x^n \): \( y_2 = y_1 \left(\dfrac{x_2}{x_1}\right)^n \) ⚡ Shortcut: skip finding \(k\); use the ratio
- **Percentage effect:** if \( y \propto x^n \) and \(x\) rises by \(p\%\), \(y\) is multiplied by \( \left(1 + \tfrac{p}{100}\right)^n \) ⚡ Shortcut: \( y \propto \tfrac{1}{x^2} \) and \(x\) doubles → \(y\) becomes \(\tfrac14\) of itself
- **Partial variation:** two unknowns, so use two readings and solve simultaneously

## Inequalities
- **Rule:** multiplying or dividing by a negative number reverses the sign ⚡ Shortcut: \( -2x > 6 \Rightarrow x < -3 \)
- **Quadratic inequality** with roots \( a < b \): \( (x - a)(x - b) < 0 \Rightarrow a < x < b \) · \( (x - a)(x - b) > 0 \Rightarrow x < a \) or \( x > b \) ⚡ Shortcut: "less than" lies between the roots, "greater than" lies outside
- **Modulus:** \( |x - a| < b \Rightarrow a - b < x < a + b \) · \( |x - a| > b \Rightarrow x < a - b \) or \( x > a + b \)
- **Linear programming:** the greatest or least value of the objective is at a corner (vertex) of the feasible region ⚡ Shortcut: test each corner point in the objective function
- **Shading:** test a point such as \((0, 0)\) in the inequality to see which side is wanted

## Progression
- **AP (arithmetic):** \( T_n = a + (n-1)d \) · \( S_n = \dfrac{n}{2}[2a + (n-1)d] = \dfrac{n}{2}(a + l) \) ⚡ Where: \(a\) = first term, \(d\) = common difference, \(n\) = number of terms, \(l\) = last term
- **Number of terms:** \( n = \dfrac{l - a}{d} + 1 \) ⚡ Shortcut: multiples of 7 from 14 to 98: \( \tfrac{98 - 14}{7} + 1 = 13 \)
- **GP (geometric):** \( T_n = ar^{n-1} \) · \( S_n = \dfrac{a(r^n - 1)}{r - 1} \) · \( S_\infty = \dfrac{a}{1 - r} \) when \( |r| < 1 \) ⚡ Where: \(r\) = common ratio
- **Three terms:** \(a, b, c\) in AP when \( 2b = a + c \); in GP when \( b^2 = ac \) ⚡ Shortcut: take three AP terms as \( a - d, a, a + d \) so the sum is \(3a\)
- **Means:** arithmetic mean \( = \dfrac{a + b}{2} \) · geometric mean \( = \sqrt{ab} \)
- **From a sum formula:** \( T_n = S_n - S_{n-1} \) ⚡ Shortcut: \( T_1 = S_1 \)
- **Standard sums:** \( 1 + 2 + \dots + n = \dfrac{n(n+1)}{2} \) · \( 1^2 + 2^2 + \dots + n^2 = \dfrac{n(n+1)(2n+1)}{6} \) · sum of the first \(n\) odd numbers \( = n^2 \)

## Binary Operations
- **Properties:** closed (the answer stays in the set) · commutative \( a * b = b * a \) · associative \( (a * b) * c = a * (b * c) \)
- **Identity and inverse:** \( a * e = e * a = a \) · \( a * a^{-1} = e \) ⚡ Where: \(e\) = identity element, \(a^{-1}\) = inverse of \(a\)
- **Ready answers:** \( a * b = a + b + k \): \( e = -k \), \( a^{-1} = -a - 2k \) · \( a * b = a + b - ab \): \( e = 0 \), \( a^{-1} = \dfrac{a}{a - 1} \) · \( a * b = a + b + ab \): \( e = 0 \), \( a^{-1} = \dfrac{-a}{1 + a} \) · \( a * b = \dfrac{ab}{k} \): \( e = k \), \( a^{-1} = \dfrac{k^2}{a} \) ⚡ Shortcut: find \(e\) first, then set \( a * a^{-1} = e \)
- **Tables:** commutative when the table is symmetric about the leading diagonal; the identity's row copies the top row

## Matrices and Determinants
- **Order:** \( (m \times n)(n \times p) = (m \times p) \) ⚡ Shortcut: the inside numbers must match; the outside numbers give the answer's order
- **2 × 2 determinant:** \( \begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc \)
- **2 × 2 inverse:** \( \begin{pmatrix} a & b \\ c & d \end{pmatrix}^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \) ⚡ Shortcut: swap \(a\) and \(d\), change the signs of \(b\) and \(c\), divide by the determinant
- **3 × 3 determinant:** \( a(ei - fh) - b(di - fg) + c(dh - eg) \) for rows \( (a, b, c), (d, e, f), (g, h, i) \) ⚡ Shortcut: signs along the top row go + − +
- **Singular matrix:** determinant \( = 0 \), so no inverse ⚡ Shortcut: "for what value of \(x\) is the matrix singular?" → set the determinant to 0
- **Determinant rules:** \( \det(AB) = \det A \det B \) · \( \det(kA) = k^n \det A \) for an \( n \times n \) matrix · \( \det A^{T} = \det A \) · \( \det A^{-1} = \dfrac{1}{\det A} \)
- **Cramer's rule:** \( x = \dfrac{D_x}{D} \), \( y = \dfrac{D_y}{D} \) ⚡ Where: \(D\) = determinant of the coefficients, \(D_x\) = the same with the \(x\) column replaced by the constants

## Euclidean Geometry
- **Angles:** on a straight line \(180^\circ\) · at a point \(360^\circ\) · in a triangle \(180^\circ\) · exterior angle of a triangle = sum of the two interior opposite angles
- **Polygons:** interior angle sum \( = (n - 2) \times 180^\circ \) · each exterior angle (regular) \( = \dfrac{360^\circ}{n} \) ⚡ Where: \(n\) = number of sides ⚡ Shortcut: number of sides \( = \dfrac{360^\circ}{\text{exterior angle}} \); exterior \( = 180^\circ - \) interior
- **Diagonals:** an \(n\)-sided polygon has \( \dfrac{n(n - 3)}{2} \) diagonals
- **Circle theorems:** angle at the centre \( = 2 \times \) angle at the circumference · angles in the same segment are equal · angle in a semicircle \( = 90^\circ \) · opposite angles of a cyclic quadrilateral add to \(180^\circ\)
- **Tangents:** tangent ⟂ radius · two tangents from one point are equal · alternate segment: angle between tangent and chord = angle in the opposite segment
- **Chords:** intersecting chords \( AP \times PB = CP \times PD \) · tangent–secant \( PT^2 = PA \times PB \) ⚡ Shortcut: the perpendicular from the centre bisects a chord, so half-chord² + distance² = radius²
- **Similar figures:** area ratio \( = k^2 \), volume ratio \( = k^3 \) ⚡ Where: \(k\) = ratio of matching lengths
- **Parallel lines:** alternate angles equal (Z), corresponding angles equal (F), co-interior angles add to \(180^\circ\) (C)

## Mensuration
- **Plane shapes:** rectangle \(lb\) · triangle \( \tfrac12 bh = \tfrac12 ab\sin C \) · trapezium \( \tfrac12(a + b)h \) · parallelogram \(bh\) · rhombus \( \tfrac12 d_1 d_2 \) ⚡ Where: \(h\) = perpendicular height, \(d_1, d_2\) = diagonals
- **Heron's formula:** area \( = \sqrt{s(s - a)(s - b)(s - c)} \), \( s = \dfrac{a + b + c}{2} \) ⚡ Shortcut: equilateral triangle area \( = \dfrac{\sqrt3}{4}a^2 \)
- **Circle:** area \( \pi r^2 \) · circumference \( 2\pi r \) · arc \( \dfrac{\theta}{360} \times 2\pi r \) · sector \( \dfrac{\theta}{360} \times \pi r^2 \) ⚡ Where: \(\theta\) = angle at the centre in degrees
- **Segment:** sector − triangle \( = \dfrac{\theta}{360}\pi r^2 - \tfrac12 r^2 \sin\theta \)
- **Cylinder:** volume \( \pi r^2 h \) · curved surface \( 2\pi rh \) · total \( 2\pi r(r + h) \)
- **Cone:** volume \( \tfrac13 \pi r^2 h \) · curved surface \( \pi rl \) · slant height \( l = \sqrt{r^2 + h^2} \)
- **Sector bent into a cone:** arc length = base circumference, so \( r = \dfrac{\theta}{360} \times L \) ⚡ Where: \(L\) = radius of the sector (becomes the slant height)
- **Frustum:** volume \( \dfrac{\pi h}{3}(R^2 + Rr + r^2) \) ⚡ Where: \(R, r\) = radii of the two ends
- **Sphere:** volume \( \tfrac43 \pi r^3 \) · surface \( 4\pi r^2 \) · hemisphere (solid) surface \( 3\pi r^2 \)
- **Prisms and pyramids:** prism = cross-section area × length · pyramid \( = \tfrac13 \times \) base area \( \times h \)
- **Diagonals:** cuboid \( \sqrt{l^2 + b^2 + h^2} \) · cube \( a\sqrt3 \) · square \( a\sqrt2 \)
- **Pythagoras triples:** 3, 4, 5 · 5, 12, 13 · 8, 15, 17 · 7, 24, 25 (and their multiples) ⚡ Shortcut: spot the triple and skip the square roots
- **Scale change:** lengths × \(k\) → area × \(k^2\), volume × \(k^3\)
- **Earth (radius R):** along a meridian \( \dfrac{\theta}{360} \times 2\pi R \) · along latitude \( \alpha \): \( \dfrac{\theta}{360} \times 2\pi R\cos\alpha \) ⚡ Where: \(\theta\) = difference in latitude (same meridian) or in longitude (same parallel); add angles for opposite sides of the equator or Greenwich

## Loci
- **Fixed distance from a point:** a circle · **from a line:** a pair of parallel lines · **equidistant from two points:** the perpendicular bisector · **equidistant from two lines:** the angle bisectors
- **Circle equation:** \( (x - a)^2 + (y - b)^2 = r^2 \) ⚡ Where: \((a, b)\) = centre, \(r\) = radius
- **General circle:** \( x^2 + y^2 + 2gx + 2fy + c = 0 \): centre \( (-g, -f) \), radius \( \sqrt{g^2 + f^2 - c} \) ⚡ Shortcut: halve the \(x\) and \(y\) coefficients and change their signs to get the centre
- **Perpendicular bisector of AB:** passes through the midpoint with gradient \( -\dfrac{1}{m_{AB}} \)
- **Angle subtended:** points where AB subtends \(90^\circ\) lie on the circle with diameter AB

## Coordinate Geometry
- **Gradient:** \( m = \dfrac{y_2 - y_1}{x_2 - x_1} = \tan\theta \) · line \( ax + by + c = 0 \) has gradient \( -\dfrac{a}{b} \) ⚡ Where: \(\theta\) = angle the line makes with the positive x-axis
- **Distance and midpoint:** \( d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \) · midpoint \( \left(\dfrac{x_1 + x_2}{2}, \dfrac{y_1 + y_2}{2}\right) \)
- **Equation of a line:** \( y - y_1 = m(x - x_1) \) · \( y = mx + c \) · intercepts: \( \dfrac{x}{a} + \dfrac{y}{b} = 1 \) ⚡ Where: \(c\) = y-intercept; \(a, b\) = x- and y-intercepts
- **Parallel and perpendicular:** parallel \( m_1 = m_2 \) · perpendicular \( m_1 m_2 = -1 \) ⚡ Shortcut: perpendicular gradient = "flip it and change its sign"
- **Dividing a line in the ratio m : n:** \( \left(\dfrac{mx_2 + nx_1}{m + n}, \dfrac{my_2 + ny_1}{m + n}\right) \)
- **Distance from a point to a line:** \( \dfrac{|ax_0 + by_0 + c|}{\sqrt{a^2 + b^2}} \)
- **Area of a triangle:** \( \tfrac12 |x_1(y_2 - y_3) + x_2(y_3 - y_1) + x_3(y_1 - y_2)| \) ⚡ Shortcut: area 0 means the three points are collinear
- **Angle between two lines:** \( \tan\theta = \left|\dfrac{m_1 - m_2}{1 + m_1 m_2}\right| \)

## Trigonometry
- **Ratios:** \( \sin\theta = \dfrac{\text{opp}}{\text{hyp}} \), \( \cos\theta = \dfrac{\text{adj}}{\text{hyp}} \), \( \tan\theta = \dfrac{\text{opp}}{\text{adj}} \) (SOH CAH TOA)
- **Identities:** \( \sin^2\theta + \cos^2\theta = 1 \) · \( 1 + \tan^2\theta = \sec^2\theta \) · \( 1 + \cot^2\theta = \csc^2\theta \) · \( \tan\theta = \dfrac{\sin\theta}{\cos\theta} \)
- **Special angles:** \( \sin 30^\circ = \cos 60^\circ = \tfrac12 \) · \( \sin 60^\circ = \cos 30^\circ = \tfrac{\sqrt3}{2} \) · \( \sin 45^\circ = \cos 45^\circ = \tfrac{\sqrt2}{2} \) · \( \tan 30^\circ = \tfrac{1}{\sqrt3} \), \( \tan 45^\circ = 1 \), \( \tan 60^\circ = \sqrt3 \) ⚡ Shortcut: \( \sin 0^\circ, 30^\circ, 45^\circ, 60^\circ, 90^\circ = \tfrac{\sqrt0}{2}, \tfrac{\sqrt1}{2}, \tfrac{\sqrt2}{2}, \tfrac{\sqrt3}{2}, \tfrac{\sqrt4}{2} \); cos is the same list backwards
- **Quadrants (ASTC):** All positive (0–90°), Sine (90–180°), Tan (180–270°), Cos (270–360°) ⚡ Shortcut: \( \sin(180^\circ - \theta) = \sin\theta \), \( \cos(180^\circ - \theta) = -\cos\theta \), \( \sin(90^\circ - \theta) = \cos\theta \)
- **Sine rule:** \( \dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C} \) · **cosine rule:** \( a^2 = b^2 + c^2 - 2bc\cos A \) ⚡ Where: side \(a\) is opposite angle \(A\) ⚡ Shortcut: two sides and the angle between them → cosine rule; a side with its opposite angle known → sine rule
- **Area:** \( \tfrac12 ab\sin C \)
- **Compound angles:** \( \sin(A \pm B) = \sin A\cos B \pm \cos A\sin B \) · \( \cos(A \pm B) = \cos A\cos B \mp \sin A\sin B \) · \( \tan(A \pm B) = \dfrac{\tan A \pm \tan B}{1 \mp \tan A\tan B} \)
- **Double angles:** \( \sin 2A = 2\sin A\cos A \) · \( \cos 2A = \cos^2 A - \sin^2 A = 1 - 2\sin^2 A = 2\cos^2 A - 1 \)
- **Radians:** \( \pi \text{ rad} = 180^\circ \) · arc \( s = r\theta \) · sector area \( \tfrac12 r^2\theta \) (θ in radians)
- **Graphs:** \( y = a\sin bx \) has amplitude \( |a| \) and period \( \dfrac{360^\circ}{b} \)
- **Bearings:** measured clockwise from north, written with three figures (e.g. 045°) ⚡ Shortcut: back bearing = bearing ± 180°

## Differentiation
- **Power rule:** \( \dfrac{d}{dx}(ax^n) = anx^{n-1} \) · \( \dfrac{d}{dx}(\text{constant}) = 0 \) ⚡ Shortcut: \( \dfrac{d}{dx}\dfrac1x = -\dfrac{1}{x^2} \), \( \dfrac{d}{dx}\sqrt x = \dfrac{1}{2\sqrt x} \)
- **Chain rule:** \( \dfrac{dy}{dx} = \dfrac{dy}{du} \cdot \dfrac{du}{dx} \) ⚡ Shortcut: \( \dfrac{d}{dx}(ax + b)^n = na(ax + b)^{n-1} \)
- **Product rule:** \( (uv)' = u'v + uv' \) · **quotient rule:** \( \left(\dfrac{u}{v}\right)' = \dfrac{u'v - uv'}{v^2} \)
- **Trig:** \( \dfrac{d}{dx}\sin x = \cos x \) · \( \dfrac{d}{dx}\cos x = -\sin x \) · \( \dfrac{d}{dx}\tan x = \sec^2 x \) ⚡ Shortcut: \( \dfrac{d}{dx}\sin(ax + b) = a\cos(ax + b) \)
- **Exponential and log:** \( \dfrac{d}{dx}e^{ax} = ae^{ax} \) · \( \dfrac{d}{dx}\ln x = \dfrac1x \) ⚡ Shortcut: \( \dfrac{d}{dx}\ln f(x) = \dfrac{f'(x)}{f(x)} \)
- **First principles:** \( \dfrac{dy}{dx} = \lim_{h \to 0}\dfrac{f(x + h) - f(x)}{h} \)

## Application of differentiation
- **Gradient of the curve at a point:** the value of \( \dfrac{dy}{dx} \) there · normal gradient \( = -\dfrac{1}{dy/dx} \)
- **Tangent line:** \( y - y_1 = m(x - x_1) \) with \( m = \dfrac{dy}{dx} \) at \( (x_1, y_1) \)
- **Turning points:** \( \dfrac{dy}{dx} = 0 \); maximum if \( \dfrac{d^2y}{dx^2} < 0 \), minimum if \( \dfrac{d^2y}{dx^2} > 0 \) ⚡ Shortcut: for a quadratic, \( x = -\dfrac{b}{2a} \) at once
- **Motion:** velocity \( v = \dfrac{ds}{dt} \) · acceleration \( a = \dfrac{dv}{dt} = \dfrac{d^2s}{dt^2} \) ⚡ Where: \(s\) = displacement, \(t\) = time ⚡ Shortcut: "momentarily at rest" means \( v = 0 \)
- **Rates of change:** \( \dfrac{dA}{dt} = \dfrac{dA}{dr} \times \dfrac{dr}{dt} \) ⚡ Shortcut: circle \( \dfrac{dA}{dt} = 2\pi r\dfrac{dr}{dt} \); sphere \( \dfrac{dV}{dt} = 4\pi r^2\dfrac{dr}{dt} \)
- **Small changes:** \( \delta y \approx \dfrac{dy}{dx}\,\delta x \)
- **Best-shape results:** fixed perimeter \(P\) → largest rectangle is a square (area \( \tfrac{P^2}{16} \)); fence \(L\) along a wall → side parallel to the wall \( = \tfrac{L}{2} \), area \( \tfrac{L^2}{8} \)

## Integration
- **Power rule:** \( \int x^n\,dx = \dfrac{x^{n+1}}{n + 1} + c \) (\( n \ne -1 \)) · \( \int \dfrac1x\,dx = \ln|x| + c \)
- **Linear inside:** \( \int (ax + b)^n\,dx = \dfrac{(ax + b)^{n+1}}{a(n + 1)} + c \) ⚡ Shortcut: integrate as usual, then divide by \(a\)
- **Trig and exponential:** \( \int \sin ax\,dx = -\dfrac{\cos ax}{a} + c \) · \( \int \cos ax\,dx = \dfrac{\sin ax}{a} + c \) · \( \int e^{ax}\,dx = \dfrac{e^{ax}}{a} + c \)
- **Definite integral:** \( \int_a^b f(x)\,dx = F(b) - F(a) \) ⚡ Shortcut: no \(+c\) in a definite integral
- **Area:** under a curve \( \int_a^b y\,dx \) · between curves \( \int_a^b (y_{\text{top}} - y_{\text{bottom}})\,dx \) ⚡ Shortcut: area below the x-axis comes out negative: take its size
- **Volume of revolution (about the x-axis):** \( V = \pi\int_a^b y^2\,dx \)
- **Odd functions:** \( \int_{-a}^{a} f(x)\,dx = 0 \) when \( f(-x) = -f(x) \) ⚡ Shortcut: \( \int_{-2}^{2} x^3\,dx = 0 \) at sight
- **From gradient to curve:** \( y = \int \dfrac{dy}{dx}\,dx \); use the given point to find \(c\)

## Representation of data
- **Pie chart angle:** \( \dfrac{\text{frequency}}{\text{total}} \times 360^\circ \) ⚡ Shortcut: value of one degree \( = \dfrac{\text{total}}{360} \); a sector's value = its angle × that
- **Histogram:** bar area ∝ frequency; height = frequency density \( = \dfrac{\text{frequency}}{\text{class width}} \) (unequal classes)
- **Class boundaries and marks:** class mark \( = \dfrac{\text{lower} + \text{upper}}{2} \) · class width = upper boundary − lower boundary ⚡ Shortcut: 10–19, 20–29 have boundaries 9.5–19.5, width 10
- **Ogive:** cumulative frequency against upper class boundary; median at \( \tfrac{N}{2} \), quartiles at \( \tfrac{N}{4} \) and \( \tfrac{3N}{4} \)
- **Frequency polygon:** join the midpoints of the tops of the histogram bars

## Measures of Location
- **Mean:** \( \bar x = \dfrac{\sum x}{n} = \dfrac{\sum fx}{\sum f} \) ⚡ Where: \(f\) = frequency, \(x\) = value or class mark
- **Assumed mean:** \( \bar x = A + \dfrac{\sum fd}{\sum f} \), \( d = x - A \) ⚡ Where: \(A\) = any convenient value (usually a middle class mark)
- **Median:** the \( \dfrac{n + 1}{2} \)th value in order · grouped: \( L + \left(\dfrac{\tfrac{N}{2} - F}{f}\right)c \) ⚡ Where: \(L\) = lower boundary of the median class, \(F\) = cumulative frequency before it, \(f\) = its frequency, \(c\) = class width
- **Mode:** most frequent value · grouped: \( L + \left(\dfrac{d_1}{d_1 + d_2}\right)c \) ⚡ Where: \(d_1, d_2\) = excess of the modal frequency over the classes before and after
- **Changing the data:** add \(k\) to every value → mean, median and mode rise by \(k\); multiply by \(k\) → they are multiplied by \(k\)
- **Adding or combining:** new mean after adding \(x\): \( \dfrac{n\bar x + x}{n + 1} \) · combined mean \( \dfrac{n_1\bar x_1 + n_2\bar x_2}{n_1 + n_2} \) ⚡ Shortcut: missing value \( = \) (new total) − (old total)

## Measures of Dispersion
- **Range** = highest − lowest · **interquartile range** \( = Q_3 - Q_1 \) · **semi-interquartile range** \( = \dfrac{Q_3 - Q_1}{2} \)
- **Mean deviation:** \( \dfrac{\sum f|x - \bar x|}{\sum f} \)
- **Variance:** \( \sigma^2 = \dfrac{\sum f(x - \bar x)^2}{\sum f} = \dfrac{\sum fx^2}{\sum f} - \bar x^2 \) · **standard deviation** \( \sigma = \sqrt{\text{variance}} \) ⚡ Shortcut: "mean of the squares minus the square of the mean"
- **Coefficient of variation:** \( \dfrac{\sigma}{\bar x} \times 100\% \)
- **Changing the data:** adding \(k\) leaves SD and variance unchanged; multiplying by \(k\) multiplies SD by \(|k|\) and variance by \(k^2\)
- **Consecutive whole numbers** 1 to \(n\): variance \( = \dfrac{n^2 - 1}{12} \) ⚡ Shortcut: any \(n\) consecutive integers have the same SD, \( \sqrt{\tfrac{n^2 - 1}{12}} \) (e.g. 4, 5, 6, 7, 8 → \( \sqrt2 \))

## Permutation and Combination
- **Permutations (order matters):** \( ^nP_r = \dfrac{n!}{(n - r)!} \) · **combinations (order does not matter):** \( ^nC_r = \dfrac{n!}{r!(n - r)!} \) ⚡ Where: \(n\) = items available, \(r\) = items chosen
- **Repeated items:** arrangements \( = \dfrac{n!}{p!\,q!\dots} \) ⚡ Where: \(p, q\) = how many times each repeated item occurs ⚡ Shortcut: STATISTICS: \( \dfrac{10!}{3!\,3!\,2!} \) (S×3, T×3, I×2)
- **Round a table:** \( (n - 1)! \) arrangements
- **Kept together:** treat the group as one item, then multiply by the ways the group can be arranged inside
- **Quick values:** \( ^nC_r = {}^nC_{n-r} \) · \( ^nC_1 = n \) · \( ^nC_2 = \dfrac{n(n - 1)}{2} \) ⚡ Shortcut: handshakes among \(n\) people \( = {}^nC_2 \); straight lines through \(n\) points (no three in line) \( = {}^nC_2 \); triangles \( = {}^nC_3 \)
- **And / or:** "and" → multiply the counts · "or" → add them

## Probability
- **Basic:** \( P(E) = \dfrac{n(E)}{n(S)} \) · \( P(E') = 1 - P(E) \) ⚡ Where: \(n(S)\) = number of equally likely outcomes
- **Either:** \( P(A \cup B) = P(A) + P(B) - P(A \cap B) \) · mutually exclusive: \( P(A \cup B) = P(A) + P(B) \)
- **Both (independent):** \( P(A \cap B) = P(A) \times P(B) \)
- **At least one:** \( 1 - P(\text{none}) \) ⚡ Shortcut: at least one six in two throws \( = 1 - \left(\tfrac56\right)^2 = \tfrac{11}{36} \)
- **Coins:** \(n\) coins give \( 2^n \) outcomes · \( P(\text{exactly } r \text{ heads}) = \dfrac{^nC_r}{2^n} \)
- **Two dice (36 outcomes):** \( P(\text{sum} = s) = \dfrac{s - 1}{36} \) for \( s = 2 \) to 7, \( \dfrac{13 - s}{36} \) for \( s = 8 \) to 12 ⚡ Shortcut: a total of 7 is the most likely, \( \tfrac{6}{36} = \tfrac16 \)
- **Without replacement:** multiply fractions whose tops and bottoms fall by one each draw ⚡ Shortcut: 2 red from 5 red and 3 blue \( = \tfrac58 \times \tfrac47 = \tfrac{5}{14} \)
- **Binomial:** \( P(r \text{ successes in } n) = {}^nC_r\,p^r q^{n-r} \) ⚡ Where: \(p\) = probability of success, \( q = 1 - p \)
- **Expected number** = probability × number of trials
"""
