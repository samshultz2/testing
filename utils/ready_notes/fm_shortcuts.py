"""Competition-style shortcuts for Further Mathematics, by topic: shown in
their own "Shortcuts" tab, never saved in the school's note."""

S = {}

S['Sets'] = r"""
## ⚡ Counting subsets
- n elements → \( 2^n \) subsets, \( 2^n - 1 \) proper, \( 2^n - 1 - n \) with at least two elements. ⚡ A set of 5 has **32** subsets.
- Subsets of size r: \( {}^nC_r \). ⚡ 3-element subsets of a 6-set: **20**.

## ⚡ Venn diagram totals
- Two sets: neither = total − (A + B − both). ⚡ 40 pupils, 25 P, 20 C, 8 neither → both = 25 + 20 − 32 = **13**.
- Three sets: union = singles − pairs + triple. Write it as "S1 − S2 + S3" and plug in.
- **Exactly two** = (sum of pairs) − 3 × (all three); **exactly one** = singles − 2 × pairs + 3 × triple.

## ⚡ De Morgan in one move
- Complement of a union = intersection of complements: shade "outside both". ⚡ \( n((A \cup B)') = n(U) - n(A \cup B) \).
- \( A \cap B' \) = "A only" = \( n(A) - n(A \cap B) \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2018: 70 schools, 42 take boys, 35 take girls → mixed = 42 + 35 − 70 = 7 → P(mixed) = **\( \tfrac{1}{10} \)**.
- ⚡ WAEC 2022: in \( (P \cup Q) \cap R \) with R the odd numbers, drop every even number straight away — only odd multiples of 3 or 5 survive.
"""

S['Surds'] = r"""
## ⚡ Conjugate products in your head
- \( (a + \sqrt b)(a - \sqrt b) = a^2 - b \). ⚡ \( (3 + \sqrt2)(3 - \sqrt2) = 7 \) — the denominator after rationalising \( \tfrac{1}{3 - \sqrt2} \).
- \( \dfrac{p}{a + \sqrt b} - \dfrac{p}{a - \sqrt b} = \dfrac{-2p\sqrt b}{a^2 - b} \). ⚡ \( \tfrac{2}{1 + \sqrt2} - \tfrac{2}{1 - \sqrt2} = \tfrac{-4\sqrt2}{-1} = 4\sqrt2 \).

## ⚡ Square roots of surds
- \( \sqrt{a \pm 2\sqrt b} = \sqrt x \pm \sqrt y \) with \( x + y = a \), \( xy = b \). ⚡ \( \sqrt{7 - 2\sqrt{10}} = \sqrt5 - \sqrt2 \).
- If there is no 2 in front, make one: \( \sqrt{8 + \sqrt{60}} = \sqrt{8 + 2\sqrt{15}} = \sqrt5 + \sqrt3 \).

## ⚡ Option check
- Square the options instead of the question, or compare decimals: \( \sqrt2 \approx 1.414 \), \( \sqrt3 \approx 1.732 \), \( \sqrt5 \approx 2.236 \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2019: \( \dfrac{1}{\sqrt2 + 1} \times \dfrac{\sqrt2 - 1}{\sqrt2 - 1} = \dfrac{\sqrt2 - 1}{2 - 1} \) = **\( \sqrt2 - 1 \)**.
- ⚡ WAEC 2025: cos 165° = −cos 15° = **\( -\tfrac14(\sqrt6 + \sqrt2) \)** (second quadrant → negative).
- ⚡ WAEC 2017: cos 150° = −cos 30° = **\( -\tfrac{\sqrt3}{2} \)**.
"""

S['Binary Operations'] = r"""
## ⚡ Identity and inverse for common rules
- \( a \ast b = a + b + k \): identity \( -k \), inverse of a is \( -a - 2k \). ⚡ \( m + n + 2 \): e = **−2**, inverse **−n − 4**.
- \( a \ast b = a + b + kab \): identity 0, inverse \( \dfrac{-a}{1 + ka} \). ⚡ \( p + q - \tfrac{pq}{2} \): inverse of −1 is \( \tfrac{1}{1 + \frac12} = \tfrac23 \).
- \( a \ast b = kab \): identity \( \tfrac1k \), inverse \( \tfrac{1}{k^2 a} \).

## ⚡ Property spotting
- A rule symmetric in a and b (swapping changes nothing) is **commutative** at a glance.
- Rules built only from + and × of a and b with constants added (like a + b + k, a + b + kab) are **associative**; anything with a − b or a/b usually is not — test one triple, e.g. (1, 2, 3).
- Tables: symmetric about the diagonal ⇔ commutative.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2012: \( a \,\Delta\, b = a + b + 4 \) → \( a + e + 4 = a \) → **e = −4**.
- ⚡ WAEC 2017: \( a \,\Delta\, b = \dfrac{a + b}{\sqrt{ab}} \) → \( (-3)\,\Delta\,(-1) = \dfrac{-4}{\sqrt3} \) = **\( \dfrac{-4\sqrt3}{3} \)**.
- ⚡ WAEC 2020: \( x \ast y = x^2 - y^2 + xy \) → \( \sqrt3 \ast \sqrt2 = 3 - 2 + \sqrt6 \) = **\( 1 + \sqrt6 \)**.
"""

S['Logical Reasoning'] = r"""
## ⚡ The only false implication
- \( p \Rightarrow q \) is false **only** for T → F. Any question "when is p ⇒ q false?" has that single row.
- \( p \Rightarrow q \equiv \sim p \vee q \equiv \sim q \Rightarrow \sim p \). ⚡ The contrapositive is always the right "equivalent statement" option.

## ⚡ Negations
- Not (all A are B) = some A are not B. Not (some A are B) = no A is B.
- \( \sim(p \wedge q) = \sim p \vee \sim q \); \( \sim(p \Rightarrow q) = p \wedge \sim q \).

## ⚡ Validity check
- Valid patterns: p ⇒ q with p gives q; p ⇒ q with not q gives not p; chains p ⇒ q ⇒ r.
- "q, so p" and "not p, so not q" are the two classic fallacies — eliminate those options first.
- Truth table rows: \( 2^n \) for n statements (3 statements → 8 rows).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2015: "**Although** the subject is difficult, I will do my best" → **\( p \wedge q \)** (although = and).
- ⚡ WAEC 2008: "He is regular in class **but** dull" (p: brilliant) → **\( q \wedge \sim p \)**.
- ⚡ WAEC 2023: \( y \Rightarrow x \) with y: walked, x: bus late → "walked **because** the bus was late".
"""

S['Functions'] = r"""
## ⚡ Instant inverses
- \( f(x) = ax + b \Rightarrow f^{-1}(x) = \dfrac{x - b}{a} \).
- \( f(x) = \dfrac{ax + b}{cx + d} \Rightarrow f^{-1}(x) = \dfrac{dx - b}{a - cx} \) (swap a and d, change their signs). ⚡ \( \tfrac{x - 3}{2x - 1} \): inverse \( \tfrac{-x + 3}{1 - 2x} = \tfrac{x - 3}{2x - 1} \) — its own inverse, as always when \( d = -a \).
- \( f^{-1}(k) \): don't find \( f^{-1} \) — solve \( f(x) = k \). ⚡ \( g(x) = 5 - 3x \), \( g^{-1}(2) \): \( 5 - 3x = 2 \Rightarrow \) **1**.

## ⚡ Composite values
- For a number, evaluate inside out — never build the formula. ⚡ \( g(h(-\tfrac12)) \) with \( h = \tfrac{1}{x + 2} \), \( g = x^2 - 2 \): \( h = \tfrac23 \), \( g = \tfrac49 - 2 = -\tfrac{14}{9} \).
- \( f(x + k) \) given and f(a) wanted: put \( x = a - k \).

## ⚡ Domain at a glance
- Excluded value of \( \tfrac{px + q}{cx + d} \) is \( x = -\tfrac dc \); the excluded value of its inverse is \( x = \tfrac pc \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2018: \( f(x) = x^2 + 1 \), \( g(x) = x - 2 \) → \( f \circ g = (x - 2)^2 + 1 \) = **\( x^2 - 4x + 5 \)**.
- ⚡ WAEC 2017: \( g \circ f = (2x^2 - 3) + 1 \) = **\( 2(x^2 - 1) \)**.
- ⚡ WAEC 2010: domain of \( \dfrac{x}{3 - x} \) → bottom ≠ 0 → **x ≠ 3**.
- ⚡ WAEC 2011: \( f^{-1}(x) = \tfrac{x + 1}{4} \) → undo it: **f(x) = 4x − 1**.
"""

S['Polynomial Functions'] = r"""
## ⚡ Remainders without dividing
- Remainder of f(x) ÷ (ax − b) is \( f\left(\tfrac ba\right) \). ⚡ \( 2x^3 - 3x + 1 \) ÷ (x − 2): 16 − 6 + 1 = **11**.
- **Sum of coefficients** = f(1): if it is 0, (x − 1) is a factor. **Alternating sum** = f(−1): if 0, (x + 1) is a factor.

## ⚡ Roots in one line
- \( \alpha + \beta = -\tfrac ba \), \( \alpha\beta = \tfrac ca \); \( |\alpha - \beta| = \dfrac{\sqrt{b^2 - 4ac}}{|a|} \). ⚡ \( 3x^2 + 4x - 5 \): \( \alpha - \beta = \pm\tfrac{\sqrt{76}}{3} = \pm\tfrac{2\sqrt{19}}{3} \).
- Roots k times the old ones: replace x by \( \tfrac xk \). Reciprocal roots: reverse the coefficients (\( ax^2 + bx + c \to cx^2 + bx + a \)).
- Roots \( \tfrac\alpha\beta, \tfrac\beta\alpha \): product 1, sum \( \tfrac{b^2 - 2ac}{ac} \).
- Cubic \( ax^3 + bx^2 + cx + d \): sum of roots \( -\tfrac ba \), product \( -\tfrac da \).

## ⚡ Least or greatest value
- \( ax^2 + bx + c \) has extreme value \( c - \dfrac{b^2}{4a} \) at \( x = -\tfrac{b}{2a} \). ⚡ \( 3x^2 - 6x + 10 \): 10 − 36/12 = **7** at x = 1.

## ⚡ Inequalities
- \( (x - a)(x - b) < 0 \) → between; \( > 0 \) → outside. Real roots: \( b^2 \ge 4ac \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2024: \( x^2 + px + 2 \) ÷ (x + 3) leaves 5 → 9 − 3p + 2 = 5 → **p = 2**.
- ⚡ WAEC 2011: \( 5x^3 + 2x^2 - 7x - 5 \) ÷ (x − 2) → f(2) = 40 + 8 − 14 − 5 = **29**.
"""

S['Rational Functions'] = r"""
## ⚡ Cover-up rule
- For a distinct factor (x − a), cover it in the denominator and put x = a in what's left. ⚡ \( \dfrac{3x + 2}{(x + 2)(x - 1)} \): at x = 1 → \( \tfrac{5}{3} \); at x = −2 → \( \tfrac{-4}{-3} = \tfrac43 \).
- Factor (2x + 3): cover it and put \( x = -\tfrac32 \), giving the constant over (2x + 3).

## ⚡ Repeated factors
- The **highest power** term comes by cover-up; the others by comparing the highest-power coefficient or putting x = 0.
- \( \dfrac{x^3 + 5}{(x - 2)^4} \): put \( u = x - 2 \) and expand \( (u + 2)^3 + 5 \) — the coefficients 1, 6, 12, 13 are the four numerators.

## ⚡ Improper fractions
- Same degree top and bottom: the whole-number part is (leading top) ÷ (leading bottom). ⚡ \( \tfrac{3x^2 + \dots}{x^2 - 1} \): P = **3**.
- Check any answer by putting x = 0 into both sides.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2018: \( \dfrac{3x - 1}{(x - 2)^2} = \dfrac{3}{x - 2} + \dfrac{5}{(x - 2)^2} \). The options were written in an odd form, so test x = 0: the question gives \( -\tfrac14 \); the keyed option \( \tfrac{1}{2(x - 2)} + \tfrac{5x}{2(x - 2)^2} \) also gives \( -\tfrac14 \) ✓.
"""

S['Indices and Logarithmic Functions'] = r"""
## ⚡ Hidden quadratics
- \( a^{2x} \) terms: let \( u = a^x \). Keep the coefficient: \( 2^{2y + 1} = 2u^2 \), \( 2^{2y + 2} = 4u^2 \), \( 2^{y - 1} = \tfrac u2 \).
- ⚡ \( 2^{2y + 1} - 5(2^y) + 2 = 0 \): \( 2u^2 - 5u + 2 = 0 \Rightarrow u = 2, \tfrac12 \Rightarrow y = 1, -1 \).

## ⚡ Log tricks
- \( \log_a b \times \log_b c = \log_a c \); \( \log_a b = \tfrac{1}{\log_b a} \); \( a^{\log_a x} = x \).
- \( \log_{a^m} b^n = \tfrac nm \log_a b \). ⚡ \( \log_4 16 = \log_{2^2} 2^4 = 2 \); \( \log_{\sqrt3} 27 = \tfrac{3}{1/2} = 6 \).
- \( \log x + \log y \) where \( xy \) is a power of 10: the answer is that power. ⚡ \( \log 25 + \log 4 = 2 \).

## ⚡ Same-base equations
- Write everything as powers of the smallest base (2, 3 or 5), then equate indices.
- \( \log_y x = 2 \Rightarrow x = y^2 \): substitute straight into the other equation.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2013: \( \log\tfrac18 + \log\tfrac12 = -3\log 2 - \log 2 \) = **−4 log 2**.
- ⚡ WAEC 2009: \( 2\log_3 8 - 3\log_3 2 = 6\log_3 2 - 3\log_3 2 \) = **\( 3\log_3 2 \)**.
- ⚡ WAEC 2011: \( \log_9 3 + 2x = 1 \) → \( \tfrac12 + 2x = 1 \) → **\( x = \tfrac14 \)**.
"""

S['Permutation and Combinations'] = r"""
## ⚡ Fast values
- \( {}^nC_2 = \tfrac{n(n - 1)}{2} \); \( {}^nC_3 = \tfrac{n(n - 1)(n - 2)}{6} \); \( {}^nC_r = {}^nC_{n - r} \) (use the smaller r). ⚡ \( {}^{15}C_{13} = {}^{15}C_2 = 105 \).
- \( {}^nP_r = n(n - 1)\cdots \) (r factors). ⚡ \( {}^9P_3 = 9 \cdot 8 \cdot 7 = 504 \).

## ⚡ Solving for n
- \( {}^nC_2 = k \): \( n(n - 1) = 2k \) — look for two consecutive numbers. ⚡ 190 × 2 = 380 = 20 × 19 → n = **20**.
- \( {}^nP_2 = k \): \( n(n - 1) = k \). ⚡ 72 = 9 × 8 → n = **9**.

## ⚡ Restrictions
- Two people together in a row of n: \( 2(n - 1)! \); apart: \( n! - 2(n - 1)! = (n - 2)(n - 1)! \). ⚡ Family of 6, parents apart: 4 × 120 = **480**.
- Circle of n: \( (n - 1)! \); necklace (can flip): \( \tfrac{(n - 1)!}{2} \).
- Points, no three collinear: lines \( {}^nC_2 \), triangles \( {}^nC_3 \), diagonals of an n-gon \( {}^nC_2 - n \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2021: 8 people, 3 seats → \( ^8P_3 = 8 \times 7 \times 6 \) = **336**.
- ⚡ WAEC 2022: \( ^4P_2 + {^4C_2} - {^4P_3} = 12 + 6 - 24 \) = **−6**.
- ⚡ WAEC 2011: \( ^{3x}C_2 = 15 \) → 3x = 6 → **x = 2**.
"""

S['Binomial Theorem'] = r"""
## ⚡ Coefficient finder
- In \( (a + bx)^n \) the coefficient of \( x^r \) is \( {}^nC_r a^{n - r} b^r \) — no need to expand. ⚡ \( x^3 \) in \( (2 - x)^5 \): \( 10 \cdot 4 \cdot (-1) = -40 \).
- Term independent of x in \( (x^p + x^{-q})^n \): solve \( p(n - r) - qr = 0 \).
- Sum of all coefficients of \( (a + bx)^n \) = \( (a + b)^n \) (put x = 1). ⚡ \( (2 - x)^5 \): **1**.

## ⚡ Ratio of consecutive coefficients
- \( \dfrac{T_{r + 1}}{T_r} = \dfrac{n - r + 1}{r}\cdot\dfrac{b}{a}x \). Equal coefficients of \( x^2 \) and \( x^3 \) in \( (p + qx)^7 \): \( \tfrac{5}{3}\cdot\tfrac qp = 1 \Rightarrow q = \tfrac35 p \).

## ⚡ Approximations
- \( (1 + x)^n \approx 1 + nx \): 2% on a length → about \( 2 \times 2\% = 4\% \) on an area, 6% on a volume.
- \( (2 - 0.02)^5 \): take the first three terms of the expansion with x = 0.02: 32 − 1.6 + 0.032 ≈ 30.432.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2020: (0.97)⁶ from \( (1 + 3x)^6 \) → 1 + 3x = 0.97 → **x = −0.01**.
- ⚡ WAEC 2018: constant in \( \left(2x^2 + \tfrac1x\right)^9 \) → 2(9 − r) − r = 0 → r = 6 → \( {^9C_6} \times 2^3 \) = **672**.
"""

S['Sequences and Series'] = r"""
## ⚡ A.P. speed rules
- Sum = number of terms × average of first and last. ⚡ Multiples of 7 from 406 to 602: 29 terms × 504 = **14 616**.
- \( T_p + T_q = T_r + T_s \) when p + q = r + s. ⚡ \( T_3 + T_5 = 20 \Rightarrow T_4 = 10 \).
- Number of terms: \( \tfrac{\text{last} - \text{first}}{d} + 1 \).
- If \( S_n = an^2 + bn \), then d = 2a and \( T_1 = a + b \).

## ⚡ G.P. speed rules
- \( S_\infty = \tfrac{a}{1 - r} \); recurring decimal \( 0.\dot{a}\dot{b} = \tfrac{ab}{99} \).
- Three terms with known product: take \( \tfrac ar, a, ar \) — the product gives a at once (\( a^3 \)).
- Terms in G.P.: middle² = product of the neighbours.

## ⚡ A.P. terms forming a G.P.
- \( T_1, T_3, T_7 \) in G.P. ⇒ a = 2d, ratio 2. \( T_1, T_2, T_5 \) ⇒ d = 2a, ratio 3. \( T_2, T_4, T_8 \) ⇒ a = d, ratio 2.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: 96 + 24 + 6 + … → r = ¼ → \( \tfrac{96}{3/4} \) = **128**.
- ⚡ WAEC 2010: \( T_3 = 10 \), \( T_6 = 80 \) → \( r^3 = 8 \) → **r = 2**.
- ⚡ WAEC 2017: −4, −1.5, 1, … → \( T_{21} = -4 + 20 \times 2.5 \) = **46**.
- ⚡ WAEC 2020: \( S = \tfrac{a}{1 - r} \) works only for 128 + 64 + 32 + … (r = ½); the other series grow.
"""

S['Matrices and Linear Transformation'] = r"""
## ⚡ Inverse in one look
- \( \begin{pmatrix} a & b \\ c & d \end{pmatrix}^{-1} = \tfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \). Swap, flip signs, divide.
- \( \det(AB) = \det A \det B \); \( \det(A^{-1}) = \tfrac{1}{\det A} \); \( \det(kA) = k^2 \det A \) (2 × 2).

## ⚡ 3 × 3 determinants fast
- Expand along the row or column with the most zeros. Sarrus' rule: (sum of the three down-right products) − (sum of the three up-right products).
- A row that is a multiple of another row → determinant **0**.

## ⚡ Transformations
- Images of i and j are the **columns** of the matrix: (1, 0) → (a, c), (0, 1) → (b, d).
- "P followed by Q" = QP. Area scale factor = |det|. ⚡ \( \begin{pmatrix} 2 & -1 \\ -5 & 3 \end{pmatrix} \) has det 1: areas unchanged.
- Point with a given image: \( A^{-1} \times \) image — or solve the two linear equations directly.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2019: T: (x, y) → (−x + y, −4y); Q(−3, 2) → (3 + 2, −8) = **(5, −8)**.
- ⚡ WAEC 2009: \( \begin{pmatrix} 2 & 3 \\ 4 & 1 \end{pmatrix}\begin{pmatrix} 2 \\ 3 \end{pmatrix} = \begin{pmatrix} 4 + 9 \\ 8 + 3 \end{pmatrix} \) = **\( \begin{pmatrix} 13 \\ 11 \end{pmatrix} \)** (a column stays a column).
- ⚡ WAEC 2012: \( 2P - Q \) → double every entry of P first, then subtract Q entry by entry.
"""

S['Trigonometry'] = r"""
## ⚡ Ratios from a triangle
- Given one ratio, draw the right triangle, use Pythagoras, then fix signs with ASTC. ⚡ \( \tan x = \tfrac13 \), 3rd quadrant: \( \sin x = -\tfrac{1}{\sqrt{10}} \), \( \cos x = -\tfrac{3}{\sqrt{10}} \).
- Pythagorean triples: 3-4-5, 5-12-13, 8-15-17, 7-24-25.

## ⚡ Exact values to know
- \( \sin 15° = \cos 75° = \tfrac{\sqrt6 - \sqrt2}{4} \); \( \sin 75° = \cos 15° = \tfrac{\sqrt6 + \sqrt2}{4} \); \( \tan 15° = 2 - \sqrt3 \); \( \tan 75° = 2 + \sqrt3 \).
- \( a\cos x + b\sin x \): greatest value \( \sqrt{a^2 + b^2} \), least \( -\sqrt{a^2 + b^2} \). ⚡ \( 2\cos x + 3\sin x \): max ≈ **3.61**.

## ⚡ Equations
- \( \sin\theta = k \) (k > 0): θ and 180° − θ. \( \cos\theta = k \): θ and 360° − θ. \( \tan\theta = k \): θ and 180° + θ.
- For \( \sin 2x \), \( \tan(2x - 15°) \): solve for the inside angle over a doubled range, then halve.
- Quick check: substitute the options into the equation instead of solving.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2017: cos 150° = −cos 30° = **\( -\tfrac{\sqrt3}{2} \)**.
- ⚡ WAEC 2016: cos 75° = cos(45° + 30°) = **\( \tfrac{\sqrt2}{4}(\sqrt3 - 1) \)**.
"""

S['Co-ordinate Geometry'] = r"""
## ⚡ Circle facts at once
- \( x^2 + y^2 + 2gx + 2fy + c = 0 \): centre \( (-g, -f) \) = (−half the x-coefficient, −half the y-coefficient). ⚡ \( x^2 + y^2 - 4x + 6y - 3 = 0 \): centre (2, −3), \( r = \sqrt{4 + 9 + 3} = 4 \).
- Circle with AB as diameter: \( (x - x_1)(x - x_2) + (y - y_1)(y - y_2) = 0 \).
- Passes through the origin ⇔ c = 0.

## ⚡ Lines
- Line through (a, b) parallel to \( px + qy = r \): \( px + qy = pa + qb \). Perpendicular: \( qx - py = qa - pb \).
- Intercept form \( \tfrac xa + \tfrac yb = 1 \); area of the triangle it makes with the axes \( \tfrac12|ab| \).
- Area of a triangle from coordinates: \( \tfrac12|x_1(y_2 - y_3) + x_2(y_3 - y_1) + x_3(y_1 - y_2)| \); zero means collinear.

## ⚡ Division
- Internal m : n: weights go crosswise — \( \tfrac{n \cdot P + m \cdot Q}{m + n} \). External: \( \tfrac{mQ - nP}{m - n} \).
- Fourth vertex of a parallelogram ABCD: D = A + C − B.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2022: \( 2x^2 + 2y^2 - x - 3y - 41 = 0 \) → divide by 2 → centre **\( \left(\tfrac14, \tfrac34\right) \)**.
- ⚡ WAEC 2011: \( 3x^2 + 3y^2 + 6x - 12y + 6 = 0 \) → \( x^2 + y^2 + 2x - 4y + 2 = 0 \) → r = √(1 + 4 − 2) = **√3**.
- ⚡ WAEC 2006: through (0, −1) parallel to the y-axis → a vertical line through x = 0 → **x = 0**.
"""

S['Differentiation'] = r"""
## ⚡ Derivatives you should not work out
- \( \tfrac{d}{dx}(ax + b)^n = an(ax + b)^{n - 1} \); \( \tfrac{d}{dx}\sqrt{x} = \tfrac{1}{2\sqrt x} \); \( \tfrac{d}{dx}\tfrac1x = -\tfrac{1}{x^2} \).
- \( \tfrac{d}{dx}\dfrac{ax + b}{cx + d} = \dfrac{ad - bc}{(cx + d)^2} \). ⚡ \( \tfrac{x - 1}{2x + 1} \): \( \tfrac{1 + 2}{(2x + 1)^2} \); at (1, 0) the gradient is \( \tfrac13 \).

## ⚡ Stationary points
- For a cubic, the two turning points are the roots of \( y' = 0 \); the one with the larger x is the minimum when the \( x^3 \) coefficient is positive.
- Minimum of \( ax + \tfrac{b}{x^2} \) type: set \( a = \tfrac{2b}{x^3} \). ⚡ \( 8x + \tfrac{27}{2x^2} \): \( 8 = \tfrac{27}{x^3} \Rightarrow x = \tfrac32 \).

## ⚡ Rates and small changes
- Cube side x, volume rate R: \( \tfrac{dx}{dt} = \tfrac{R}{3x^2} \). Circle radius r, area rate R: \( \tfrac{dr}{dt} = \tfrac{R}{2\pi r} \). ⚡ r = 6, R = 20: \( \tfrac{20}{12\pi} = \tfrac{5}{3\pi} \).
- Percentage change: \( y = kx^n \) → % change in y ≈ n × % change in x.
- Implicit gradient: \( \tfrac{dy}{dx} = -\tfrac{F_x}{F_y} \) (differentiate in x holding y, then in y holding x).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2021: \( y = 3x^2(2x + 1) = 6x^3 + 3x^2 \) → \( 18x^2 + 6x \) at x = 2 → **84**.
- ⚡ WAEC 2017: \( \tfrac{5x^3 + x^2}{x} = 5x^2 + x \) → **10x + 1**.
- ⚡ WAEC 2023: \( y^2 + xy = 5 \) → \( 2yy' + y + xy' = 0 \) → **\( y' = \tfrac{-y}{2y + x} \)**.
"""

S['Integration'] = r"""
## ⚡ Instant integrals
- \( \int (ax + b)^n dx = \dfrac{(ax + b)^{n + 1}}{a(n + 1)} \). ⚡ \( \int_1^3 (3x - 2)^5 dx = \tfrac{7^6 - 1}{18} = 6536 \).
- \( \int \tfrac{f'(x)}{f(x)} dx = \ln|f(x)| \); \( \int f'(x)[f(x)]^n dx = \tfrac{[f(x)]^{n + 1}}{n + 1} \). ⚡ \( \int x\sqrt{x^2 + 1}\,dx = \tfrac13(x^2 + 1)^{3/2} \).
- \( \int \tfrac{x}{\sqrt{a - x^2}} dx = -\sqrt{a - x^2} \). ⚡ \( \int_1^2 \tfrac{x}{\sqrt{5 - x^2}} dx = -1 + 2 = \) **1**.

## ⚡ Areas fast
- Area under \( y = kx^n \) from 0 to a: \( \tfrac{ka^{n + 1}}{n + 1} \).
- Area between a parabola and a chord: \( \tfrac{|a|}{6}(\beta - \alpha)^3 \) for \( y = a(x - \alpha)(x - \beta) \) and the x-axis. ⚡ \( y = 6 - x - x^2 \) has roots −3, 2: \( \tfrac16 \times 125 = \tfrac{125}{6} \).
- Odd function over \( [-a, a] \): net integral 0 — but the **area** is twice one side.

## ⚡ Trapezium rule
- \( \tfrac h2[\text{first} + \text{last} + 2 \times \text{rest}] \); n ordinates → n − 1 strips, \( h = \tfrac{b - a}{n - 1} \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2023: \( \int(2x + 1)^3\,dx = \dfrac{(2x + 1)^4}{2 \times 4} \) = **\( \tfrac18(2x + 1)^4 + k \)**.
- ⚡ WAEC 2018: \( \int_{-1}^{1}(x + 1)^2\,dx = \left[\tfrac{(x + 1)^3}{3}\right]_{-1}^{1} = \tfrac83 - 0 \) = **\( \tfrac83 \)**.
- ⚡ WAEC 2013: \( \int_0^2 (8x - 4x^2)\,dx = 16 - \tfrac{32}{3} \) = **\( \tfrac{16}{3} \)**.
"""

S['Statistics'] = r"""
## ⚡ Mean in seconds
- Assumed mean: pick the middle class mark as A, use coded deviations −2, −1, 0, 1, 2 and multiply by the width at the end.
- Mean of an A.P.-like data set = average of the first and last.
- Adding k to every value adds k to the mean; the standard deviation stays the same.

## ⚡ Spread
- Variance = (mean of squares) − (square of mean). ⚡ 1, 4, 5, 9, 11: mean of squares 48.8, mean 6 → 48.8 − 36 = 12.8.
- Standard deviation of the first n natural numbers: \( \sqrt{\tfrac{n^2 - 1}{12}} \).
- For two values a and b: standard deviation \( \tfrac{|a - b|}{2} \).

## ⚡ Spearman
- \( \rho = 1 - \tfrac{6\sum d^2}{n(n^2 - 1)} \); useful denominators: n = 5 → 120, n = 6 → 210, n = 8 → 504, n = 10 → 990.
- Same ranks → ρ = 1; exactly reversed ranks → ρ = −1.
- Median from an ogive: read at \( \tfrac N2 \); 50th percentile = median, \( Q_1 \) = 25th, \( Q_3 \) = 75th.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2023: 83, 84, 85, 86, 87 → five consecutive → variance \( \tfrac{25 - 1}{12} = 2 \) → SD = √2 ≈ **1.4**.
- ⚡ WAEC 2010: 15 pupils, mean 14.2 (total 213); 16 pupils, mean 14.1 (total 225.6) → new pupil **12.6 years**.
- ⚡ WAEC 2012: correlation coefficient → **\( -1 \le r \le 1 \)**.
"""

S['Probability'] = r"""
## ⚡ "At least" and "only"
- At least one = 1 − (product of failures). ⚡ Probabilities \( \tfrac13, \tfrac15, \tfrac14 \) of hitting: P(at least one) = \( 1 - \tfrac23\cdot\tfrac45\cdot\tfrac34 = \tfrac35 \).
- Exactly one of two with p and q: \( p + q - 2pq \). ⚡ \( \tfrac13 + \tfrac15 - \tfrac{2}{15} = \tfrac25 \).

## ⚡ Dice and coins
- Two dice: number of ways to get sum s is \( 6 - |s - 7| \). ⚡ Sum 4: 3 ways, \( \tfrac{3}{36} \).
- n coins: P(r heads) = \( \tfrac{{}^nC_r}{2^n} \).

## ⚡ Binomial short cuts
- P(all n succeed) = \( p^n \); P(none) = \( q^n \); P(at most n − 1) = \( 1 - p^n \).
- Mean np, variance npq — "mean 4, variance 3" gives \( q = \tfrac34 \), \( p = \tfrac14 \), n = 16.
- Without replacement from a bag: \( \tfrac{{}^aC_x \cdot {}^bC_y}{{}^{a + b}C_{x + y}} \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2013: 2 winning tickets of 10; buy 2 → \( \tfrac{2}{10} \times \tfrac19 \) = **\( \tfrac{1}{45} \)**.
- ⚡ WAEC 2009: two dice both even → \( \tfrac12 \times \tfrac12 \) = **\( \tfrac14 \)**.
- ⚡ WAEC 2016: 6 black, 14 white; black then white → \( \tfrac{6}{20} \times \tfrac{14}{19} \) ≈ **0.22**.
- ⚡ WAEC 2010: 4 seats labelled in one exact order → \( \tfrac{1}{4!} \) = **\( \tfrac{1}{24} \)**.
"""

S['Vectors'] = r"""
## ⚡ Magnitudes from triples
- Spot Pythagorean triples: (6, 8) → 10, (5, 12) → 13, (8, 15) → 17, (7, 24) → 25. ⚡ \( |xi + 15j| = 17 \Rightarrow x = \pm 8 \).
- A vector of size k parallel to (a, b): \( \tfrac{k}{\sqrt{a^2 + b^2}}(a, b) \). ⚡ Size 80 along 6i + 8j: **48i + 64j**.

## ⚡ Angle between vectors
- \( \cos\theta = \tfrac{a_1b_1 + a_2b_2}{|a||b|} \); negative dot product → obtuse angle.
- Perpendicular to (a, b): (−b, a) or (b, −a). ⚡ 6i + 8j ⊥ 8i − 6j (dot product 0).

## ⚡ Bearings to components
- (r, θ) → \( (r\sin\theta, r\cos\theta) \). 090° → (r, 0); 180° → (0, −r); 270° → (−r, 0); 030° → (r/2, r√3/2).
- Mid-point position vector \( \tfrac{a + b}{2} \); ratio m : n gives \( \tfrac{nA + mB}{m + n} \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2020: \( (\mathbf i + 5\mathbf j)\cdot(5\mathbf i - \mathbf j) = 5 - 5 = 0 \) → **90°**.
- ⚡ WAEC 2016: unit vector along −2i + 5j → **\( \tfrac{1}{\sqrt{29}}(-2\mathbf i + 5\mathbf j) \)**.
- ⚡ WAEC 2025: 4a + 3c = b → \( 3\mathbf c = \begin{pmatrix} -3 - 12 \\ 5 - 8 \end{pmatrix} \) → **\( \mathbf c = \begin{pmatrix} -5 \\ -1 \end{pmatrix} \)**.
"""

S['Statics'] = r"""
## ⚡ Two forces
- Resultant of P and Q at angle θ: \( \sqrt{P^2 + Q^2 + 2PQ\cos\theta} \). At 90°: \( \sqrt{P^2 + Q^2} \); at 0°: P + Q; at 180°: |P − Q|.
- Range of possible resultants: \( |P - Q| \le R \le P + Q \).

## ⚡ Hanging weights
- One string at angle θ to the vertical, pulled aside horizontally: \( T = \tfrac{W}{\cos\theta} \), horizontal force \( W\tan\theta \). ⚡ 120 N at 45°: T = 120√2 ≈ **169.7 N**, R = **120 N**.
- Two strings at α and β to the vertical (Lami): \( T_1 = \dfrac{W\sin\beta}{\sin(\alpha + \beta)} \), \( T_2 = \dfrac{W\sin\alpha}{\sin(\alpha + \beta)} \).

## ⚡ Beams and planes
- Uniform beam on two end supports with a load W at distance x from A (length L): \( R_B = \tfrac{Wx + \frac{wL}{2}}{L} \), the rest at A.
- Smooth plane: holding force along the slope \( mg\sin\theta \); horizontal holding force \( mg\tan\theta \).
- Rough plane, about to slip down with no push: \( \mu = \tan\theta \).

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: two 16 N forces at 60° → \( R = 2 \times 16 \times \cos 30° \) = **\( 16\sqrt3 \) N**.
- ⚡ WAEC 2013: 6 N and 3 N at 120° → \( R^2 = 36 + 9 - 18 = 27 \) → **\( 3\sqrt3 \) N**.
"""

S['Dynamics'] = r"""
## ⚡ Vertical projection
- Up at u: max height \( \tfrac{u^2}{2g} \), time up \( \tfrac ug \), total time \( \tfrac{2u}{g} \). ⚡ u = 80, g = 10: height **320 m**, back after **16 s**.
- Times at height h: roots of \( 5t^2 - ut + h = 0 \) (g = 10); their sum is always \( \tfrac{2u}{g} \).

## ⚡ suvat shortcuts
- Distance = average velocity × time when acceleration is uniform: \( \tfrac{u + v}{2}t \).
- Stopping distance from speed u at retardation a: \( \tfrac{u^2}{2a} \). ⚡ 45 → 5 m s⁻¹ at 10 m s⁻²: \( \tfrac{2025 - 25}{20} = 100 \) m.
- Distance in the nth second: \( u + \tfrac a2(2n - 1) \).

## ⚡ Momentum
- Coalescing bodies: \( v = \tfrac{m_1u_1 + m_2u_2}{m_1 + m_2} \). ⚡ 20 kg at 80 and 30 kg at 50, same way: \( \tfrac{1600 + 1500}{50} = 62 \) m s⁻¹.
- Change in momentum for perpendicular velocities: \( m\sqrt{u^2 + v^2} \). ⚡ 0.1 kg, 40j → 30i: **5 N s**.
- Projectile: range \( \tfrac{u^2\sin 2\alpha}{g} \) is the same for α and 90° − α.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2022: u = 5, a = 2, t = 4 → s = 20 + 16 = **36 m**.
- ⚡ WAEC 2006: 2.5 kg at 12 m/s, 10 N against → a = −4 → t = 12 ÷ 4 = **3 s**.
- ⚡ WAEC 2018: 28 g from rest to 5.4 m/s in 18 s → a = 0.3 → F = 0.028 × 0.3 = **0.0084 N**.
- ⚡ WAEC 2015: 75 kg in a lift at constant velocity → R = mg = 75 × 9.8 = **735 N**.
"""
