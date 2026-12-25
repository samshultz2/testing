r"""Exam shortcuts for each Mathematics topic: quick ways to get the answer in
the objective paper (check the options, plug numbers in, spot the pattern).
Each becomes the last step of the topic's "Easy ways to remember"."""

S = {}

S['Number bases / Modular Arithmetic'] = r"""
## Exam shortcuts 🧠 "Units digit first, then check the options"
- **Base to base 10 fast:** multiply as you go (Horner): \( 1101_2 \): ((1×2 + 1)×2 + 0)×2 + 1 = 13.
- **Binary ↔ base 8:** group binary digits in **threes** from the right (101 110 = 56₈); for base 16 group in **fours**.
- **Eliminate options:** a digit must be **less than the base** — any option with a 9 in base 8 is wrong.
- **Add/subtract in base n:** check only the **units digit** of each option first; it often picks the answer.
- **Modulo:** reduce first, then compute: \( 47 \times 38 \pmod 5 = 2 \times 3 = 6 \equiv 1 \).
- **Powers mod n:** find the repeating cycle: powers of 2 mod 7 go 2, 4, 1, 2, 4, 1 …
"""

S['Fractions, Decimals, Approximations and Percentages'] = r"""
## Exam shortcuts 🧠 "Multipliers beat formulas"
- **Percentage change by multiplier:** up 20% → × 1.2; down 15% → × 0.85. Two changes multiply: up 20% then down 20% = × 0.96 (a 4% loss).
- **Reverse percentage:** after a 25% rise the price is ₦500 → original = 500 ÷ 1.25 = ₦400 (never take 25% off ₦500).
- **Compound interest:** \( P \times (1.1)^2 = 1.21P \) for 10% over 2 years.
- **Significant figures:** count from the first non-zero digit; 0.004 56 to 2 s.f. is 0.0046.
- **Fractions as decimals to compare:** ⅜ = 0.375, ⅝ = 0.625, ⅓ ≈ 0.333 — convert the options and pick.
- **Percentage error** = error ÷ true value × 100; error is half the last unit if not given.
"""

S['Indices, Logarithms and Surds'] = r"""
## Exam shortcuts 🧠 "Same base, then compare powers"
- **Make the bases equal:** \( 8^x = 32 \Rightarrow 2^{3x} = 2^5 \Rightarrow x = \tfrac53 \).
- **Test the options** in indicial equations — substituting x = 1, 2, 3 is often faster than solving.
- **Logs of products:** \( \log 2 + \log 5 = \log 10 = 1 \); look for pairs that multiply to 10, 100.
- **\( \log_a a = 1 \), \( \log 1 = 0 \), \( \log_a a^n = n \)**: \( \log_2 32 = 5 \) at sight.
- **Rationalise:** multiply by the conjugate: \( \dfrac{1}{\sqrt3 - 1} = \dfrac{\sqrt3 + 1}{2} \).
- **Simplify surds** with the largest square factor: \( \sqrt{72} = 6\sqrt2 \), \( \sqrt{48} = 4\sqrt3 \).
- **Fractional index:** \( 27^{\frac23} \): root first (3), then power (9).
"""

S['Sets'] = r"""
## Exam shortcuts 🧠 "Fill the middle of the Venn first"
- **Two sets:** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \); "neither" = total − union.
- **Three sets:** always start with the region in all three, then the pairs, then the singles.
- **Number of subsets** of n elements = \( 2^n \); proper subsets \( 2^n - 1 \).
- **Only A** = n(A) − n(A ∩ B).
- **"x like both" questions:** write the whole Venn in terms of x and set the total equal to the class size.
- **De Morgan:** \( (A \cup B)' = A' \cap B' \) — a quick check on symbol options.
"""

S['Polynomials'] = r"""
## Exam shortcuts 🧠 "Plug the options back in"
- **Roots questions:** substitute each option into the equation — the one that gives 0 is the root.
- **Sum and product at sight:** for \( 2x^2 - 7x + 3 = 0 \), sum = \( \tfrac72 \), product = \( \tfrac32 \) — no solving.
- **Remainder:** put x = the root of the divisor; for (x + 1) put x = −1.
- **Equal roots:** \( b^2 = 4ac \) — solve for k directly.
- **Coefficients add to zero** (\( x^3 - 6x^2 + 11x - 6 \): 1 − 6 + 11 − 6 = 0) → x = 1 is a root.
- **Change of subject:** choose numbers for the letters, find the value, then test the options with the same numbers.
"""

S['Variation'] = r"""
## Exam shortcuts 🧠 "Ratio method — no k needed"
- **Direct:** \( \dfrac{y_1}{x_1} = \dfrac{y_2}{x_2} \): y = 12 at x = 3, so at x = 5, y = 12 × \( \tfrac53 \) = 20.
- **Inverse:** \( x_1 y_1 = x_2 y_2 \): 4 × 6 = 8 × y → y = 3.
- **Square:** \( y \propto x^2 \): if x is tripled, y × 9; **inverse square**: y ÷ 9.
- **Percentage change:** use factors: x up 10% and \( y \propto x^3 \) → y × 1.331 (33.1% up).
- **Partial variation:** subtract the two equations straight away to get k.
- **Joint:** change each variable's factor and multiply: double Q, halve R in \( P = kQ/R \) → P × 4.
"""

S['Inequalities'] = r"""
## Exam shortcuts 🧠 "Try zero, try an end point"
- **Pick a test value** (often x = 0) and check which option it satisfies; this removes most options at once.
- **Quadratic < 0: between the roots; > 0: outside** — no table needed.
- **Graph regions:** test (0, 0) in the inequality — true means the origin's side.
- **Integer solutions:** list the end points and remember which are included (≤) or not (<).
- **Dividing by a negative** in options: an option with the sign unflipped is the trap.
- **Linear programming:** check only the **corners** of the region.
"""

S['Progression'] = r"""
## Exam shortcuts 🧠 "Middle term and pairing"
- **Middle of three in AP** = average of the outside two; in GP = \( \sqrt{\text{product}} \).
- **Sum of an AP** = number of terms × average of first and last: 2 + 5 + … + 89 (30 terms) = 30 × 45.5.
- **Two terms given:** difference of positions × d = difference of terms: \( T_7 - T_3 = 4d \).
- **GP ratio from two terms:** \( T_5 \div T_2 = r^3 \).
- **Sum to infinity** \( \dfrac{a}{1 - r} \): 9 + 3 + 1 + … = \( \dfrac{9}{\tfrac23} = 13.5 \).
- **Sum of 1 to n** = \( \tfrac{n(n + 1)}{2} \); sum of the first n odd numbers = \( n^2 \).
"""

S['Binary Operations'] = r"""
## Exam shortcuts 🧠 "Identity first, inverse second"
- **Identity for a ∗ b = a + b + k** is \( e = -k \); inverse of a is \( -a - 2k \).
- **Identity for \( a \ast b = \dfrac{ab}{k} \)** is e = k; inverse of a is \( \dfrac{k^2}{a} \).
- **Commutative at sight:** swap a and b in the rule — same rule means commutative.
- **Tables:** the identity row copies the header row; look for e in a row to read the inverse.
- **Find the unknown:** substitute and solve one linear equation; check with the options.
- **Order matters:** \( 3 \ast 5 \) puts 3 where a is.
"""

S['Matrices and Determinants'] = r"""
## Exam shortcuts 🧠 "Determinant first"
- **2 × 2 determinant** = ad − bc in your head; if it's 0 there's no inverse — options with an inverse are wrong.
- **Inverse check:** the inverse of \( \begin{pmatrix} a & b \\ c & d \end{pmatrix} \) has d and a swapped and b, c negated, all ÷ det.
- **Order of a product:** (m × n)(n × p) → m × p; reject options with the wrong shape.
- **3 × 3 with a zero row or two equal rows:** determinant 0 at sight.
- **\( |kA| = k^n|A| \)**: doubling a 2 × 2 matrix multiplies the determinant by 4.
- **Simultaneous equations:** Cramer's rule — x = (replace the x column by the answers) ÷ det.
"""

S['Euclidean Geometry'] = r"""
## Exam shortcuts 🧠 "Spot the theorem, not the working"
- **Regular polygon:** exterior = 360 ÷ n; interior 150° → exterior 30° → 12 sides.
- **Circle angle at centre** = 2 × circumference angle; **semicircle** angle = 90°.
- **Cyclic quadrilateral:** opposite angles add to 180°.
- **Isosceles triangle with apex x:** each base angle = \( \tfrac{180 - x}{2} \).
- **Pythagorean triples** (3-4-5, 5-12-13, 8-15-17, 7-24-25) give lengths without square roots.
- **Similar shapes:** area ratio = (length ratio)²; volume ratio = (length ratio)³.
- **Exterior angle of a triangle** = sum of the two opposite interior angles.
"""

S['Mensuration'] = r"""
## Exam shortcuts 🧠 "Use π = 22/7 when r is a multiple of 7"
- **Choose π wisely:** with r = 7, 14, 21 use \( \tfrac{22}{7} \) — everything cancels.
- **Sector:** angle ÷ 360 × the whole circle; 90° is a quarter, 60° a sixth.
- **Cone volume** = ⅓ of the cylinder with the same base and height; a hemisphere = ⅔ of the cylinder of height r.
- **Scale factors:** double every length → area × 4, volume × 8.
- **Latitude:** distance along latitude θ = the equator distance × cos θ; at 60°, exactly half.
- **Time zones:** 15° longitude = 1 hour; east is ahead.
- **Rolled sector to cone:** arc = base circumference, sector radius = slant height.
"""

S['Loci'] = r"""
## Exam shortcuts 🧠 "Name the shape from the words"
- "**Fixed distance from a point**" → circle; "**equidistant from two points**" → perpendicular bisector.
- "**Equidistant from two lines**" → angle bisector; "**fixed distance from a line**" → two parallel lines.
- "**Angle APB = 90°**" → circle on AB as diameter.
- **Coordinate loci:** the equidistant locus of two points passes through their **mid-point** with the **perpendicular gradient** — test the mid-point in the options.
- **Circle equations:** \( x^2 + y^2 = r^2 \): read r as the square root of the constant.
"""

S['Coordinate Geometry'] = r"""
## Exam shortcuts 🧠 "Check a point in the options"
- **Equation of a line:** substitute the given point into each option — only the right one fits (and check the gradient).
- **Perpendicular gradient:** flip and change sign: 3 → \( -\tfrac13 \).
- **Gradient of ax + by + c = 0** is \( -\tfrac ab \) — no rearranging.
- **Distance:** look for 3-4-5 or 5-12-13 in the differences.
- **Mid-point:** average the coordinates; missing end = 2 × mid-point − known end.
- **Parallel lines:** same x and y coefficients, different constant.
"""

S['Trigonometry'] = r"""
## Exam shortcuts 🧠 "Special triangles and ASTC"
- **Special values from two triangles:** the 1-1-√2 triangle (45°) and the 1-√3-2 triangle (30°, 60°).
- **Given one ratio** (sin θ = \( \tfrac{5}{13} \)): sketch the 5-12-13 triangle and read the others.
- **Signs by ASTC:** sin 210° is negative; cos 300° is positive.
- **Bearings:** back bearing = bearing ± 180°.
- **Cosine rule check:** if the sides fit Pythagoras the angle is 90°.
- **\( \sin^2\theta + \cos^2\theta = 1 \)** collapses many expressions to 1.
- **Elevation = depression** between two points (alternate angles).
"""

S['Differentiation'] = r"""
## Exam shortcuts 🧠 "Power down, power minus one"
- **Rewrite first:** \( \tfrac{1}{x^3} = x^{-3} \to -3x^{-4} \); \( \sqrt x \to \tfrac{1}{2\sqrt x} \).
- **Brackets:** \( (ax + b)^n \to na(ax + b)^{n-1} \).
- **Gradient at a point:** differentiate, put x in — don't put x in before differentiating.
- **Trig:** sin → cos → −sin → −cos (cycle); \( \sin kx \to k\cos kx \).
- **Limits giving 0/0:** factorise, cancel, substitute; or use the derivative of the top over the bottom at that point.
- **Check an option** by differentiating it back.
"""

S['Application of differentiation'] = r"""
## Exam shortcuts 🧠 "Zero gradient, then sign of the second derivative"
- **Turning point of a quadratic** at \( x = -\tfrac{b}{2a} \) — no calculus needed.
- **Max or min:** coefficient of the highest power tells you for quadratics (negative → max).
- **Velocity and acceleration:** differentiate once for v, twice for a; at rest when v = 0.
- **Fixed perimeter rectangle** has the largest area when it is a square; sum fixed → product largest when equal.
- **Rates:** \( \tfrac{dA}{dt} = \tfrac{dA}{dr} \times \tfrac{dr}{dt} \) — write the units to check.
"""

S['Integration'] = r"""
## Exam shortcuts 🧠 "Differentiate the options back"
- **Indefinite integrals:** differentiate each option; the one that gives the question is the answer.
- **Power +1, divide by the new power;** \( \int (ax + b)^n dx = \dfrac{(ax + b)^{n+1}}{a(n + 1)} \).
- **Definite integrals:** odd functions such as \( x^3 \) or \( \sin x \) over −a to a give 0.
- **Area:** below the axis is negative — take the size; split at the roots.
- **Find c** from the given point in one line: put x and y in.
- **Trig:** \( \int \cos kx = \tfrac1k \sin kx \); \( \int \sin kx = -\tfrac1k \cos kx \).
"""

S['Representation of data'] = r"""
## Exam shortcuts 🧠 "Degrees per item"
- **Pie charts:** work out degrees per person once (360 ÷ total) and multiply.
- **Value from an angle:** angle ÷ 360 × total; **total from one sector**: 360 ÷ angle × its value.
- **Missing angle:** 360 − the others.
- **Ratio of sectors = ratio of frequencies:** 90° vs 45° means twice as many.
- **Histogram with unequal classes:** height = frequency ÷ width.
- **Class mark** = (lower + upper) ÷ 2.
"""

S['Measures of Location'] = r"""
## Exam shortcuts 🧠 "Totals, not averages"
- **Mean problems:** turn every mean into a **total** (mean × number); add or subtract totals, then divide.
- **New value joins:** new mean = (old total + new value) ÷ (n + 1).
- **Assumed mean:** subtract a middle value from each x to keep numbers small.
- **Median position** \( \tfrac{n + 1}{2} \); use the cumulative frequency to find it in a table.
- **Mode from a table:** biggest frequency — read its x value, not the frequency.
- **Add k to every value:** mean, median and mode all go up by k.
"""

S['Measures of Dispersion'] = r"""
## Exam shortcuts 🧠 "Mean of squares minus square of mean"
- **Variance quick formula:** \( \tfrac{\sum x^2}{n} - \bar x^2 \).
- **Equally spaced numbers** 1, 2, …, n have variance \( \tfrac{n^2 - 1}{12} \): for 1–5, 2; spacing d multiplies it by \( d^2 \) (2, 4, 6, 8, 10 → 8).
- **Adding a constant** doesn't change range, variance or SD; multiplying by k scales SD by k.
- **SD is the square root** of the variance — check which one the question asks.
- **Range** = highest − lowest: always first to calculate.
"""

S['Permutation and Combination'] = r"""
## Exam shortcuts 🧠 "Cancel before multiplying"
- \( ^nC_r \): multiply r numbers down from n, divide by r!: \( ^{10}C_3 = \tfrac{10 \cdot 9 \cdot 8}{6} = 120 \).
- \( ^nC_r = {^nC_{n-r}} \): \( ^{20}C_{18} = {^{20}C_2} = 190 \).
- \( ^nP_r \): multiply r numbers down from n: \( ^{10}P_3 = 720 \).
- **Order words** (arrange, position, president/secretary) → P; **choose words** (committee, team) → C.
- **Circle:** (n − 1)!; **repeated letters:** divide by each repeat's factorial.
- **At least one** = total − none.
"""

S['Probability'] = r"""
## Exam shortcuts 🧠 "Complement for at least"
- **At least one** = 1 − P(none): at least one head in 3 tosses = 1 − ⅛ = ⅞.
- **Two dice:** sums 2–12 occur 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1 ways out of 36 — sum 7 is most likely.
- **Without replacement:** reduce top and bottom by one each draw.
- **Independent "both"** multiply; **"either" of exclusive events** add.
- **Exactly one of two** = P(A)(1 − P(B)) + (1 − P(A))P(B).
- **Probabilities add to 1:** missing probability in a table = 1 − the rest.
"""
