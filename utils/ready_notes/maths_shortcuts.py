r"""Competition-style shortcuts for each Mathematics topic, shown in the topic's
"Shortcuts" tab: for each thing a question can ask you to find, the fastest
way to get it, with a worked flash example. Maths in \( ... \) for MathJax."""

S = {}

S['Number bases / Modular Arithmetic'] = r"""
## ⚡ Base n to base 10
- **Multiply as you go (no powers table):** start with the first digit, × base, + next digit, repeat.
- ⚡ \( 2134_5 \): 2 → 2×5+1 = 11 → 11×5+3 = 58 → 58×5+4 = **294**.

## ⚡ Base 10 to base n
- **Divide by n repeatedly, read the remainders upwards.**
- ⚡ 45 to base 2: remainders 1, 0, 1, 1, 0, 1 → read up → **101101₂**.

## ⚡ Binary ↔ octal ↔ hexadecimal (no base 10)
- **Base 8:** split binary into groups of **3** from the right; **base 16:** groups of **4**.
- ⚡ 101110₂ → 101 | 110 → **56₈**; 11010110₂ → 1101 | 0110 → **D6₁₆**.
- **Base 4 ↔ base 2:** groups of 2 (because 4 = 2²).

## ⚡ Finding an unknown base
- Write both sides in base 10 and solve: \( 23_x = 13_{10} \Rightarrow 2x + 3 = 13 \Rightarrow x = 5 \).
- **Quicker:** the base must be **bigger than every digit** — in \( 351_x \) the base is at least 6. Try the options from the smallest.

## ⚡ Adding, subtracting, multiplying in base n
- **Units digit first:** do only the units column and eliminate options. Most questions are settled here.
- ⚡ \( 34_5 + 23_5 \): units 4 + 3 = 7 = 1 carry 1, 2 → answer ends in **2** → \( 112_5 \).
- **Reject any option** containing a digit ≥ the base.

## ⚡ Modular arithmetic
- **Reduce first, then work:** \( 47 \times 38 \pmod 5 \): 47 ≡ 2, 38 ≡ 3 → 6 ≡ **1**.
- **Negative numbers:** add the modulus: −3 (mod 7) = **4**.
- **Big powers:** find the cycle. Powers of 3 mod 7: 3, 2, 6, 4, 5, **1** (cycle of 6). So \( 3^{100} \): 100 = 6×16 + 4 → 4th in cycle = **4**.
- **Last digit of a power** = the power mod 10: last digits of \( 7^n \) cycle 7, 9, 3, 1 → \( 7^{23} \) (23 = 4×5 + 3) ends in **3**.
- **Days of the week:** today Monday, in 100 days: 100 mod 7 = 2 → **Wednesday**.
- **Solving** \( 3x \equiv 2 \pmod 5 \): try x = 0 to 4: 3×4 = 12 ≡ 2 → **x = 4**.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2009: \( 55_x + 52_x = 77_{10} \) → \( (5x + 5) + (5x + 2) = 77 \) → 10x = 70 → **x = 7**.
- ⚡ JAMB 1996: \( 13_m + 24_m = 41_m \) → \( (m + 3) + (2m + 4) = 4m + 1 \) → **m = 6**.
- ⚡ JAMB 1980: 39 to base 2 → 32 + 4 + 2 + 1 → **100111₂** (place values beat long division).
"""

S['Fractions, Decimals, Approximations and Percentages'] = r"""
## ⚡ Percentage increase or decrease
- **Use a multiplier:** up r% → × (1 + r/100); down r% → × (1 − r/100).
- ⚡ ₦8 000 up 15%: 8 000 × 1.15 = **₦9 200**.
- **Two changes multiply:** up 20% then down 20% → 1.2 × 0.8 = 0.96 → a **4% loss** (never 0%).
- **Percentage change** = \( \dfrac{\text{change}}{\text{original}} \times 100 \).

## ⚡ Reverse percentage (the original price)
- **Divide by the multiplier.** ⚡ After a 25% profit the price is ₦500 → cost = 500 ÷ 1.25 = **₦400**.
- After a 20% discount the price is ₦640 → marked price = 640 ÷ 0.8 = **₦800**.

## ⚡ Profit and loss
- **Profit % on cost** = \( \dfrac{SP - CP}{CP} \times 100 \). ⚡ Bought ₦250, sold ₦300 → \( \tfrac{50}{250} \) = **20%**.
- **Selling price for x% profit:** SP = CP × (1 + x/100).

## ⚡ Simple and compound interest
- **Simple:** \( I = \dfrac{PRT}{100} \). ⚡ ₦5 000 at 4% for 3 years → I = **₦600**.
- **Compound amount:** \( A = P(1 + \tfrac{R}{100})^n \). ⚡ ₦10 000 at 10% for 2 years → 10 000 × 1.21 = **₦12 100** (interest ₦2 100).
- **Memorise:** \( 1.1^2 = 1.21 \), \( 1.1^3 = 1.331 \), \( 1.05^2 = 1.1025 \), \( 1.2^2 = 1.44 \).
- **Depreciation:** \( A = P(1 - \tfrac{R}{100})^n \).

## ⚡ Ratio and sharing
- **Share ₦x in ratio a : b:** one part = x ÷ (a + b). ⚡ ₦4 500 in 2 : 3 → one part 900 → **₦1 800 and ₦2 700**.
- **Combine ratios** a : b and b : c — make the b's equal: 2 : 3 and 4 : 5 → 8 : 12 : 15.

## ⚡ Significant figures and decimal places
- **s.f.:** start counting at the first non-zero digit. 0.004 586 to 2 s.f. = **0.0046**; 34 567 to 2 s.f. = **35 000**.
- **d.p.:** count after the point. 3.14159 to 3 d.p. = **3.142**.
- **Estimate** to 1 s.f. first to throw out wild options: \( \tfrac{48.7 \times 0.31}{5.2} \approx \tfrac{50 \times 0.3}{5} = 3 \).

## ⚡ Percentage error
- **Error** = |measured − true|; if not given, the maximum error is **half the last unit** (to the nearest cm → 0.5 cm).
- **% error** = \( \dfrac{\text{error}}{\text{true value}} \times 100 \). ⚡ True 50, measured 48 → \( \tfrac{2}{50} \times 100 \) = **4%**.

## ⚡ Fractions fast
- **Compare fractions:** cross-multiply: \( \tfrac58 \) vs \( \tfrac35 \): 25 vs 24 → \( \tfrac58 \) is bigger.
- **Know the decimals:** ⅛ = 0.125, ⅜ = 0.375, ⅝ = 0.625, ⅞ = 0.875, ⅓ = 0.333…, ⅙ = 0.1666…
- **Recurring decimal to fraction:** \( 0.\dot{4} = \tfrac49 \); \( 0.\dot{2}\dot{7} = \tfrac{27}{99} = \tfrac{3}{11} \).

## ⚡ Real past questions in seconds
- ⚡ JAMB 1986: smallest multiplier to make 252 a perfect square → \( 252 = 2^2 \times 3^2 \times 7 \) → the 7 has no partner → **7**.
- ⚡ JAMB 1986: pencils shared 2 : 3 : 5, Bisi (2 parts) got 5 → 1 part = 2.5 → 10 parts = **25**.
- ⚡ JAMB 1979: \( 3.2^2 - 1.8^2 = (3.2 + 1.8)(3.2 - 1.8) = 5 \times 1.4 \) = **7.0** (difference of two squares).
- ⚡ JAMB 1990: N100 for 5 years earns N7.50 → \( R = \tfrac{100 \times 7.5}{100 \times 5} \) = **1.5%**.
"""

S['Indices, Logarithms and Surds'] = r"""
## ⚡ Solving index equations
- **Make the bases the same, then equate powers.** ⚡ \( 8^{x} = 32 \Rightarrow 2^{3x} = 2^5 \Rightarrow x = \tfrac53 \).
- ⚡ \( 9^{x+1} = 27 \Rightarrow 3^{2x+2} = 3^3 \Rightarrow x = \tfrac12 \).
- **Fastest:** put each option into the equation. x = 0, 1, 2 can be checked in seconds.
- **Quadratic in disguise:** \( 2^{2x} - 6 \cdot 2^x + 8 = 0 \): let y = \( 2^x \): (y − 2)(y − 4) = 0 → x = **1 or 2**.

## ⚡ Evaluating indices
- **Fractional power:** root first, then power: \( 27^{\frac23} = (\sqrt[3]{27})^2 = 9 \); \( 16^{-\frac34} = \tfrac{1}{8} \).
- **Negative power flips:** \( \left(\tfrac23\right)^{-2} = \tfrac94 \).
- **Anything to the power 0 is 1.**

## ⚡ Logarithms at sight
- \( \log_a a = 1 \), \( \log_a 1 = 0 \), \( \log_a a^n = n \): \( \log_2 64 = 6 \), \( \log_3 \tfrac19 = -2 \).
- **Pair up to make 10 or 100:** \( \log 2 + \log 5 = 1 \); \( \log 4 + \log 25 = 2 \); \( \log 50 + \log 2 = 2 \).
- **Change of base:** \( \log_a b = \dfrac{\log b}{\log a} \); \( \log_a b \times \log_b a = 1 \).
- **Power to the front:** \( \log 8 = 3\log 2 \) — if \( \log 2 = 0.3010 \), \( \log 8 = 0.9030 \).
- **Log equations:** turn into index form: \( \log_x 81 = 4 \Rightarrow x^4 = 81 \Rightarrow x = 3 \).
- \( \log_a x + \log_a (x - 3) = \log_a 10 \Rightarrow x(x - 3) = 10 \Rightarrow x = 5 \) (reject −2).

## ⚡ Standard form
- **Move the point to after the first non-zero digit;** count the moves: 0.000 47 = \( 4.7 \times 10^{-4} \).
- **Multiply:** multiply the numbers, add the powers, then fix: \( (3 \times 10^4)(5 \times 10^3) = 15 \times 10^7 = 1.5 \times 10^8 \).

## ⚡ Surds
- **Simplify:** pull out the biggest square: \( \sqrt{72} = 6\sqrt2 \), \( \sqrt{75} = 5\sqrt3 \), \( \sqrt{200} = 10\sqrt2 \).
- **Add only like surds:** \( \sqrt{50} + \sqrt{18} = 5\sqrt2 + 3\sqrt2 = 8\sqrt2 \).
- **Rationalise:** multiply top and bottom by the **conjugate** (change the sign): \( \dfrac{2}{\sqrt5 - \sqrt3} = \dfrac{2(\sqrt5 + \sqrt3)}{5 - 3} = \sqrt5 + \sqrt3 \).
- **Difference of squares:** \( (\sqrt7 + 2)(\sqrt7 - 2) = 7 - 4 = 3 \).
- **Expand:** \( (\sqrt3 + 1)^2 = 3 + 2\sqrt3 + 1 = 4 + 2\sqrt3 \).

## ⚡ Real past questions in seconds
- ⚡ JAMB 1989: \( 9^y - 4 \cdot 3^y + 3 = 0 \) → test the options: y = 0 gives 1 − 4 + 3 = 0 ✓, y = 1 gives 9 − 12 + 3 = 0 ✓ → **0 and 1**.
- ⚡ JAMB 1982: \( 2\log_2 x - x\log_2(1 + y) = 3 \) → \( \log_2 \dfrac{x^2}{(1 + y)^x} = 3 \) → \( x^2 = 8(1 + y)^x \).
"""

S['Sets'] = r"""
## ⚡ Two sets
- \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- ⚡ 30 students: 18 like Maths, 15 like English, 5 like neither → both = 18 + 15 − (30 − 5) = **8**.
- **Only A** = n(A) − both; **neither** = total − n(A ∪ B); **exactly one** = n(A) + n(B) − 2 × both.

## ⚡ Three sets
- **Fill the Venn from the middle outwards:** all three → each pair (minus the middle) → each single.
- **Formula:** \( n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(B \cap C) - n(A \cap C) + n(A \cap B \cap C) \).
- **"x in all three" questions:** write every region in terms of x, add them all and set equal to the total.

## ⚡ Counting subsets
- A set of n elements has \( 2^n \) subsets and \( 2^n - 1 \) proper subsets.
- ⚡ {a, b, c, d}: **16** subsets; subsets with exactly 2 elements: \( ^4C_2 \) = **6**.

## ⚡ Symbols in one look
- **∪** union (either), **∩** intersection (both), **A′** complement (not A).
- **De Morgan:** \( (A \cup B)' = A' \cap B' \); \( (A \cap B)' = A' \cup B' \).
- \( A \cap A' = \varnothing \), \( A \cup A' = U \).
- **Shaded region questions:** test one point in each region of the Venn against each option.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2023: 500 people, 350 English, 400 French → both = 350 + 400 − 500 = **250**.
- ⚡ JAMB 2012: prime factors of 30 = {2, 3, 5}; factors of 18 below 10 = {1, 2, 3, 6, 9} → P ∩ Q = **{2, 3}**.
- ⚡ JAMB 2007: perfect squares below 40 = {1, 4, 9, 16, 25, 36}; odd numbers 1–15 → common: **{1, 9}** (25 is above 15).
"""

S['Polynomials'] = r"""
## ⚡ Roots of a quadratic
- **Test the options** in the equation — the roots make it 0.
- **Factorise by "product ac, sum b":** \( 2x^2 + 7x + 3 \): 6 and 1 → (2x + 1)(x + 3).
- **Formula** when factors aren't obvious: \( x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \).
- **If a + b + c = 0,** one root is **1** and the other is \( \tfrac ca \). ⚡ \( 3x^2 - 5x + 2 = 0 \) → roots 1 and \( \tfrac23 \).
- **If a − b + c = 0,** one root is **−1**.

## ⚡ Sum and product of roots (no solving)
- \( \alpha + \beta = -\tfrac ba \), \( \alpha\beta = \tfrac ca \).
- \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \); \( (\alpha - \beta)^2 = (\alpha + \beta)^2 - 4\alpha\beta \).
- \( \tfrac1\alpha + \tfrac1\beta = \tfrac{\alpha + \beta}{\alpha\beta} \).
- ⚡ \( x^2 - 5x + 3 = 0 \): \( \alpha^2 + \beta^2 = 25 - 6 = \) **19**.

## ⚡ Equation from its roots
- \( x^2 - (\text{sum})x + (\text{product}) = 0 \). ⚡ Roots \( \tfrac12 \) and −3: sum \( -\tfrac52 \), product \( -\tfrac32 \) → \( 2x^2 + 5x - 3 = 0 \).

## ⚡ Nature of roots / finding k
- **Equal roots:** \( b^2 = 4ac \). ⚡ \( x^2 + kx + 16 = 0 \): \( k^2 = 64 \), k = **±8**.
- **Real roots:** \( b^2 \ge 4ac \); **no real roots:** \( b^2 < 4ac \).

## ⚡ Remainder and factor theorems
- **Remainder when dividing by (x − a) = f(a).** For (x + 2) put x = −2; for (2x − 1) put x = ½.
- ⚡ \( f(x) = x^3 - 2x + 5 \) ÷ (x − 2): f(2) = 8 − 4 + 5 = **9**.
- **Factor** ⇔ remainder 0. Find k by setting f(a) = 0.
- **Cubic roots:** try ±1, ±2, ±3 (factors of the constant); **coefficients adding to 0** → x = 1 is a root.
- **Two unknowns:** two remainders give two equations — solve simultaneously.

## ⚡ Change of subject — check, don't rearrange
- Pick easy numbers for the letters, work out the subject, then put the same numbers into each option.
- ⚡ \( V = \tfrac13\pi r^2 h \) → r: options must give \( r = \sqrt{\tfrac{3V}{\pi h}} \).

## ⚡ Simultaneous equations
- **Linear pair:** add or subtract to kill one letter; or **test the options** in both equations.
- **x + y and xy known:** \( x^2 + y^2 = (x + y)^2 - 2xy \).
- **One linear, one quadratic:** substitute from the linear one.

## ⚡ Graphs
- **y-intercept** = the constant term; **roots** = where the curve cuts the x-axis.
- **Line of symmetry** \( x = -\tfrac{b}{2a} \); minimum (a > 0) or maximum (a < 0) value = f of that x.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1996: \( x^3 - 5x^2 - x + 5 = 0 \) → group: \( x^2(x - 5) - (x - 5) = (x - 5)(x - 1)(x + 1) \) → **1, −1, 5**.
- ⚡ JAMB 2017: \( (4x^3 - 3x + 1) \div (2x - 1) \) → test the options by multiplying back: \( (2x - 1)(2x^2 + x - 1) = 4x^3 - 3x + 1 \) ✓ → **\( 2x^2 + x - 1 \)**.
- ⚡ JAMB 1988: the roots of \( px^2 + qx + b = 0 \) → in the formula a = p, b = q, c = b → \( \dfrac{-q \pm \sqrt{q^2 - 4pb}}{2p} \).
"""

S['Variation'] = r"""
## ⚡ Direct variation (y ∝ x)
- **Ratio method — no k:** \( \dfrac{y_2}{y_1} = \dfrac{x_2}{x_1} \). ⚡ y = 12 at x = 3; at x = 5: y = 12 × \( \tfrac53 \) = **20**.

## ⚡ Inverse variation (y ∝ 1/x)
- **Product stays fixed:** \( x_1 y_1 = x_2 y_2 \). ⚡ 6 men take 10 days → 4 men take 60 ÷ 4 = **15 days**.

## ⚡ With powers and roots
- **y ∝ x²:** \( y_2 = y_1 \left(\tfrac{x_2}{x_1}\right)^2 \). ⚡ y = 8 when x = 2 → at x = 6: 8 × 9 = **72**.
- **y ∝ 1/x²:** \( y_2 = y_1 \left(\tfrac{x_1}{x_2}\right)^2 \).
- **y ∝ √x:** \( y_2 = y_1 \sqrt{\tfrac{x_2}{x_1}} \).

## ⚡ Joint and combined variation
- Change each variable by its factor and multiply the effects.
- ⚡ \( P \propto \tfrac{Q}{R^2} \): Q doubled, R halved → P × 2 × 4 = **× 8**.

## ⚡ Partial variation (y = a + kx)
- **Subtract the two equations** at once: the constant a disappears and k = \( \dfrac{y_2 - y_1}{x_2 - x_1} \).
- ⚡ C = 25 000 at n = 100; C = 40 000 at n = 250 → k = 15 000 ÷ 150 = 100; a = 15 000.

## ⚡ Percentage change
- Turn % into a factor and raise it to the power: y ∝ x³, x up 10% → 1.1³ = 1.331 → **33.1% up**.
- y ∝ 1/x, x up 25% → y × \( \tfrac{1}{1.25} = 0.8 \) → **20% down**.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2014: P ∝ Q/R; P = 27 at Q = 36, R = 16 → k = 27 × 16 ÷ 36 = **12** → \( P = \tfrac{12Q}{R} \).
- ⚡ JAMB 1996: L ∝ T²; T from 4 to 9 → L × \( \left(\tfrac94\right)^2 \) = 64 × \( \tfrac{81}{16} \) = **324 cm** (ratio method, no k).
"""

S['Inequalities'] = r"""
## ⚡ Linear inequalities
- **Solve like an equation; flip the sign when you multiply or divide by a negative.**
- **Fastest check:** substitute a value into the original inequality and the options (x = 0 kills many options).
- ⚡ \( 4 - 3x > 10 \Rightarrow -3x > 6 \Rightarrow x < -2 \).

## ⚡ Combined inequalities
- Do the same thing to all three parts. ⚡ \( -1 < 2x + 3 \le 9 \Rightarrow -2 < x \le 3 \); integers: −1, 0, 1, 2, 3 → **5 integers**.
- **Number of integers** from a to b inclusive = b − a + 1.

## ⚡ Quadratic inequalities — no table
- Factorise, find the roots p < q.
- **< 0 → between:** p < x < q. **> 0 → outside:** x < p or x > q.
- ⚡ \( x^2 - 2x - 8 \le 0 \): (x − 4)(x + 2) → **−2 ≤ x ≤ 4**.
- **Negative x² term:** multiply by −1 and flip first.

## ⚡ Graph regions
- **Test (0, 0)** (or any point off the line) in the inequality to find the side.
- Broken line: < or >; solid line: ≤ or ≥.
- **Find the inequality of a shaded region:** get the boundary line, then test a point inside.
- **Max or min of ax + by:** test only the corners of the region.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1995: \( (x - 3)(x - 4) \le 0 \) → "≤ 0 → between, ends included" → **3 ≤ x ≤ 4**.
- ⚡ JAMB 1994: \( \tfrac1x > 2 \) → x must be positive (else 1/x is negative), then 1 > 2x → **0 < x < ½**.
- ⚡ JAMB 2008: \( 4x - 7 \le 3x \) → x ≤ 7; \( 3x - 4 \le 4x \) → x ≥ −4 → **−4 ≤ x ≤ 7**.
"""

S['Progression'] = r"""
## ⚡ Common difference d (AP)
- **Neighbouring terms:** d = T₂ − T₁ = T₃ − T₂.
- **Any two terms:** \( d = \dfrac{T_m - T_n}{m - n} \). ⚡ T₃ = 10, T₇ = 22 → d = \( \tfrac{12}{4} \) = **3**.
- **From the first and last term:** \( d = \dfrac{l - a}{n - 1} \). ⚡ 5 terms from 3 to 19 → d = 16 ÷ 4 = **4**.
- **From the nth term formula** \( T_n = pn + q \): **d = p** (the number in front of n). ⚡ \( T_n = 7n - 2 \) → d = **7**, a = 5.
- **From the sum formula** \( S_n = An^2 + Bn \): **d = 2A**, first term a = A + B. ⚡ \( S_n = 3n^2 + n \) → d = **6**, a = **4**.

## ⚡ First term a (AP)
- \( a = T_n - (n - 1)d \). ⚡ T₁₀ = 50, d = 4 → a = 50 − 36 = **14**.
- From \( S_n \): a = S₁.

## ⚡ nth term (AP)
- \( T_n = a + (n - 1)d \). **Shortcut form:** \( T_n = dn + (a - d) \). ⚡ 5, 8, 11, … → \( T_n = 3n + 2 \); T₂₀ = **62**.
- **Term from the end:** kth from the end = l − (k − 1)d.
- **nth term from sums:** \( T_n = S_n - S_{n-1} \).

## ⚡ Number of terms n (AP)
- \( n = \dfrac{l - a}{d} + 1 \). ⚡ 7, 11, 15, …, 87 → \( \tfrac{80}{4} + 1 \) = **21 terms**.
- **Multiples of k between p and q:** count = ⌊q ÷ k⌋ − ⌊(p − 1) ÷ k⌋. ⚡ Multiples of 7 from 1 to 100: **14**.

## ⚡ Sum (AP)
- \( S_n = \dfrac{n}{2}(a + l) \) = **number of terms × average of first and last**.
- ⚡ 3 + 7 + 11 + … to 20 terms: l = 3 + 19×4 = 79 → S = 10 × 82 = **820**.
- \( 1 + 2 + \dots + n = \tfrac{n(n + 1)}{2} \); sum of the first n odd numbers = \( n^2 \); first n even numbers = n(n + 1).
- **Sum of terms equidistant from the ends is the same** (a + l) — use it for pairing.

## ⚡ Three or more terms in AP
- **Three in AP:** middle = average: if x, 2x + 1, 5x − 4 are in AP, then 2(2x + 1) = x + 5x − 4 → x = **3**.
- **Write them as** a − d, a, a + d (sum = 3a); **four terms:** a − 3d, a − d, a + d, a + 3d.
- **Inserting k means** between p and q: \( d = \dfrac{q - p}{k + 1} \).

## ⚡ Common ratio r (GP)
- **Neighbouring terms:** \( r = \tfrac{T_2}{T_1} \).
- **Any two terms:** \( r^{m - n} = \dfrac{T_m}{T_n} \). ⚡ T₂ = 6, T₅ = 162 → \( r^3 = 27 \), r = **3**; a = 2.
- **From** \( T_n = A \cdot B^n \): r = **B**.
- **Even power gives ±:** \( r^2 = 4 \) → r = ±2 (check the question for positive terms).

## ⚡ nth term and sum (GP)
- \( T_n = ar^{n-1} \). ⚡ 3, 6, 12, … → T₈ = 3 × 2⁷ = **384**.
- \( S_n = \dfrac{a(r^n - 1)}{r - 1} \). ⚡ 1 + 2 + 4 + … to 10 terms = \( 2^{10} - 1 \) = **1023**.
- **Doubling GP shortcut:** 1 + 2 + 4 + … + \( 2^{n-1} \) = \( 2^n - 1 \).
- **Number of terms:** solve \( ar^{n-1} = l \) by powers: 2, 6, 18, …, 486 → \( 3^{n-1} = 243 = 3^5 \) → n = **6**.

## ⚡ Sum to infinity
- \( S_\infty = \dfrac{a}{1 - r} \), only for −1 < r < 1. ⚡ 12 + 6 + 3 + … → \( \tfrac{12}{1/2} \) = **24**.
- **Given S∞ and a, find r:** \( r = 1 - \tfrac{a}{S_\infty} \). ⚡ a = 6, S∞ = 8 → r = \( \tfrac14 \).
- **Recurring decimals:** \( 0.\dot{6} = \tfrac{0.6}{0.9} = \tfrac23 \).

## ⚡ Three terms in GP and means
- **Middle² = product of the outer two:** x, x + 2, x + 6 in GP → \( (x + 2)^2 = x(x + 6) \) → x = **2**.
- **Geometric mean** of a and b = \( \sqrt{ab} \); arithmetic mean = \( \tfrac{a + b}{2} \).

## ⚡ AP or GP? (one glance)
- Same **difference** → AP; same **ratio** → GP. Interest, growth, depreciation, "halves each time" → GP.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2012: \( T_n = n^2 - 6n - 4 \) → \( T_3 = -13 \), \( T_4 = -12 \) → sum **−25**.
- ⚡ JAMB 1996: \( 1 + \tfrac13 + \tfrac19 + \ldots \) → \( \dfrac{1}{1 - \frac13} \) = **\( \tfrac32 \)**.
- ⚡ JAMB 2014: G.P. \( (\sqrt{10} + \sqrt5) + (\sqrt{10} + 2\sqrt5) + \ldots \) → r = \( \dfrac{\sqrt{10} + 2\sqrt5}{\sqrt{10} + \sqrt5} = \dfrac{\sqrt5(\sqrt2 + 2)}{\sqrt5(\sqrt2 + 1)} \) = **\( \sqrt2 \)** (as \( \sqrt2(\sqrt2 + 1) = 2 + \sqrt2 \)).
"""

S['Binary Operations'] = r"""
## ⚡ Evaluating
- Put the first number where a is and the second where b is. Work out brackets first: \( (2 \ast 3) \ast 4 \).

## ⚡ Identity e — ready-made answers
- \( a \ast b = a + b + k \): **e = −k**. ⚡ a + b − 3 → e = **3**.
- \( a \ast b = a + b + ab \): **e = 0**.
- \( a \ast b = \dfrac{ab}{k} \): **e = k**. ⚡ \( \tfrac{ab}{2} \) → e = **2**.
- \( a \ast b = kab \): **e = \( \tfrac1k \)**.
- \( a \ast b = a + b - ab \): **e = 0**.
- **General method:** solve \( a \ast e = a \) for e; it must not depend on a.

## ⚡ Inverse \( a^{-1} \) — ready-made answers
- \( a \ast b = a + b + k \): \( a^{-1} = -a - 2k \). ⚡ a + b − 3 → \( a^{-1} = 6 - a \); inverse of 2 is **4**.
- \( a \ast b = a + b + ab \): \( a^{-1} = \dfrac{-a}{1 + a} \).
- \( a \ast b = \dfrac{ab}{k} \): \( a^{-1} = \dfrac{k^2}{a} \). ⚡ \( \tfrac{ab}{2} \): inverse of 8 is \( \tfrac{4}{8} = \tfrac12 \).
- **General method:** find e, then solve \( a \ast a^{-1} = e \).

## ⚡ Properties at a glance
- **Commutative:** swap a and b in the rule; same rule → yes. Any rule symmetric in a and b (a + b, ab, a + b + ab) is commutative; 2a − b is not.
- **Associative:** test with small numbers: one failure is enough to say "not associative".
- **Closure:** look for one pair that leaves the set (e.g. whole numbers under subtraction: 2 − 5).

## ⚡ Tables
- **Identity:** the row that copies the header row.
- **Inverse of x:** go along x's row to the identity; read the column header.
- **Commutative:** table symmetric about the leading diagonal.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2025: \( a \ast b = ab + a + b \) → \( 1 \ast 3 = 3 + 1 + 3 \) = **7**.
- ⚡ JAMB 2022: \( a \ast b = a - b + (ab)^2 \) → \( 3 \ast 5 = -2 + 225 \) = **223**.
- ⚡ JAMB 2008: \( x \ast y = 2x - 3y + 2 \) → \( 1 \ast 2 = -2 \) (not a positive integer → **not closed**); \( 1 \ast 2 \ne 2 \ast 1 \) → **not commutative**.
"""

S['Matrices and Determinants'] = r"""
## ⚡ 2 × 2 determinant
- **ad − bc** — leading diagonal minus the other. ⚡ \( \begin{vmatrix} 4 & 3 \\ 2 & 5 \end{vmatrix} = 20 - 6 \) = **14**.
- **Singular (no inverse):** set ad − bc = 0 and solve for the unknown.

## ⚡ 3 × 3 determinant
- **Expand along the row or column with the most zeros** — fewer calculations.
- Signs + − +. A row of zeros, two equal rows, or one row a multiple of another → **0** at sight.
- **Triangular matrix** (zeros above or below the diagonal): determinant = **product of the diagonal**.

## ⚡ Inverse of a 2 × 2
- **Swap the diagonal, change the signs of the other two, divide by the determinant.**
- ⚡ \( \begin{pmatrix} 3 & 1 \\ 5 & 2 \end{pmatrix}^{-1} = \tfrac11\begin{pmatrix} 2 & -1 \\ -5 & 3 \end{pmatrix} \).
- **Check an option:** multiply it by the matrix — you must get I. Usually checking the top-left entry is enough to reject.

## ⚡ Multiplying
- **Order:** (m × n)(n × p) → m × p. Reject options of the wrong size before calculating.
- **One entry only:** row i of A × column j of B gives entry (i, j) — compute just the entry the options differ in.

## ⚡ Determinant rules
- \( |AB| = |A||B| \); \( |A^T| = |A| \); \( |A^{-1}| = \tfrac{1}{|A|} \); \( |kA| = k^n|A| \) for n × n.
- ⚡ |A| = 3 for a 3 × 3 → |2A| = 8 × 3 = **24**.

## ⚡ Simultaneous equations by Cramer
- \( x = \dfrac{D_x}{D} \), \( y = \dfrac{D_y}{D} \) — replace the x or y column with the answers.
- **Or just test the options** in both equations.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2011: inverse of \( \begin{pmatrix} 2 & 3 \\ 1 & 4 \end{pmatrix} \) → det 8 − 3 = 5 → \( \tfrac15\begin{pmatrix} 4 & -3 \\ -1 & 2 \end{pmatrix} \).
- ⚡ JAMB 2013: \( 2P + Q \) with \( P = \begin{pmatrix} 5 & 3 \\ 2 & 1 \end{pmatrix} \), \( Q = \begin{pmatrix} 4 & 2 \\ 3 & 5 \end{pmatrix} \) → \( \begin{pmatrix} 14 & 8 \\ 7 & 7 \end{pmatrix} \).
- ⚡ JAMB 2006: \( \begin{pmatrix} 2p & 8 \\ 3 & -5q \end{pmatrix}\begin{pmatrix} 1 \\ 2 \end{pmatrix} = \begin{pmatrix} 24 \\ -17 \end{pmatrix} \) → 2p + 16 = 24 → **p = 4**; 3 − 10q = −17 → **q = 2**.
"""

S['Euclidean Geometry'] = r"""
## ⚡ Polygons
- **Each exterior angle** of a regular n-gon = \( \tfrac{360}{n} \); **number of sides** = 360 ÷ exterior angle.
- ⚡ Interior 156° → exterior 24° → n = **15**.
- **Sum of interior angles** = (n − 2) × 180. ⚡ Decagon: **1440°**.
- **Interior angle** of a regular n-gon = \( 180 - \tfrac{360}{n} \). Memorise: hexagon 120°, octagon 135°, decagon 144°, dodecagon 150°.
- **Diagonals** = \( \tfrac{n(n - 3)}{2} \): hexagon **9**.

## ⚡ Triangles
- **Isosceles with apex x:** base angles = \( \tfrac{180 - x}{2} \); with base angle y: apex = 180 − 2y.
- **Exterior angle** = sum of the two opposite interior angles.
- **Ratio of angles** 2 : 3 : 4 → each part = 180 ÷ 9 = 20 → 40°, 60°, 80°.
- **Pythagorean triples:** 3-4-5, 5-12-13, 8-15-17, 7-24-25, 20-21-29 and their multiples (6-8-10, 9-12-15).
- **Equilateral triangle** side a: height \( \tfrac{\sqrt3}{2}a \), area \( \tfrac{\sqrt3}{4}a^2 \).

## ⚡ Parallel lines
- In one look: **F** (corresponding) equal, **Z** (alternate) equal, **C/U** (co-interior) add to 180°.

## ⚡ Circle theorems — which one?
- Angle at the **centre** involved → it is **twice** the angle at the circumference.
- **Diameter** in the diagram → a 90° angle at the circumference.
- **Four points on the circle** → cyclic quadrilateral: opposite angles add to 180°.
- **Tangent** → 90° with the radius; two tangents from a point are equal; tangent–chord angle = angle in the alternate segment.
- **Chords crossing inside:** \( AX \cdot XB = CX \cdot XD \).

## ⚡ Similar figures
- Lengths × k → areas × \( k^2 \) → volumes × \( k^3 \).
- ⚡ Similar triangles with sides 3 : 5 → areas 9 : 25. Area 18 on the small one → **50** on the big one.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2008: exterior angle of a 12-sided regular polygon → 360 ÷ 12 = **30°**.
- ⚡ JAMB 1983: regular hexagon → exterior 60° → interior **120°**.
- ⚡ JAMB 1982: rhombus side 2 cm with a 60° angle → the diagonal facing 60° cuts off an equilateral triangle → **2 cm**.
"""

S['Mensuration'] = r"""
## ⚡ Choose π smartly
- r or d a multiple of 7 → use \( \tfrac{22}{7} \); the 7 cancels. Otherwise leave answers in terms of π and match the options.

## ⚡ Circle, arc and sector
- **Fraction of the circle** = θ ÷ 360. Arc = fraction × 2πr; sector = fraction × πr².
- ⚡ r = 14, θ = 90°: arc = ¼ × 88 = **22**; sector = ¼ × 616 = **154**.
- **Perimeter of a sector** = arc + 2r.
- **Area of the sector from the arc:** A = ½ × arc × r.
- **Know:** circumference of r = 7 is 44, area 154; r = 14: 88 and 616; r = 21: 132 and 1386.

## ⚡ Triangles and quadrilaterals
- **Two sides and the angle between:** area = ½ab sin C. ⚡ 8 and 10 at 30° → **20**.
- **Three sides:** Hero's formula; 3-4-5 type triangles are right-angled (area = ½ × the two shorter sides).
- **Trapezium:** average of the parallel sides × height. **Rhombus:** half the product of the diagonals.

## ⚡ Solids
- **Cone = ⅓ cylinder; hemisphere = ⅔ cylinder of height r; sphere = ⅔ of its enclosing cylinder.**
- **Slant height** of a cone: \( l = \sqrt{r^2 + h^2} \) — look for triples (r = 3, h = 4 → l = 5).
- **Curved surface of a cone** = πrl; **total** = πr(r + l).
- **Melting/recasting:** volumes equal → number of small solids = big volume ÷ small volume.
- **Water level rise** when a solid is dropped in = solid's volume ÷ base area of the container.
- **Cube from surface area:** side = \( \sqrt{\tfrac{SA}{6}} \).

## ⚡ Scale factors
- All lengths × k: area × \( k^2 \), volume × \( k^3 \). ⚡ Radius doubled → volume × **8**.

## ⚡ Sector to cone
- **Base radius** \( r = \dfrac{\theta}{360} \times R \) (R = sector radius = slant height). ⚡ θ = 240°, R = 9 → r = **6**.

## ⚡ Latitude, longitude
- **Along latitude θ:** equator distance × cos θ. cos 60° = ½ → half the equator distance.
- **Same side subtract, opposite sides add.**
- **Nautical miles along a great circle** = 60 × angle. Along latitude θ: 60 × angle × cos θ.
- **Time:** 15° = 1 hour, 1° = 4 minutes; east is ahead.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2007: arc of a 14 cm diameter circle at 90° → a quarter of 14π = **\( \tfrac{7\pi}{2} \) cm**.
- ⚡ JAMB 1985: sphere r = 4 has mass 64 kg → mass ∝ r³ → shell 3³ − 2³ = 19 against 4³ = 64 → **19 kg**.
- ⚡ JAMB 1983: right triangle sides 3x + 1, 3x − 1, x → \( (3x + 1)^2 - (3x - 1)^2 = x^2 \) → 12x = x² → **x = 12**.
"""

S['Loci'] = r"""
## ⚡ Read the words, name the shape
- **Fixed distance from a point** → circle.
- **Equidistant from two points** → perpendicular bisector.
- **Fixed distance from a line** → two parallel lines.
- **Equidistant from two lines** → angle bisector(s).
- **Midway between two parallel lines** → a parallel line in the middle.
- **Sees AB at 90°** → circle with AB as diameter.

## ⚡ Coordinate loci
- **Fixed distance r from (a, b):** \( (x - a)^2 + (y - b)^2 = r^2 \). Read centre and radius off at once: \( x^2 + y^2 - 4x + 6y = 12 \) → centre (2, −3), \( r^2 = 4 + 9 + 12 = 25 \), r = **5**.
- **Equidistant from P and Q:** the line through the mid-point of PQ with gradient \( -\tfrac{1}{m_{PQ}} \). Test the mid-point in each option.
- **Equidistant from both axes:** y = x and y = −x.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2008: equidistant from (6, 2) and (4, 2) → the mid-point **(5, 2)** is on the bisector.
- ⚡ JAMB 2010: equidistant from (1, 3) and (3, 5) → mid-point (2, 4), PQ gradient 1 → bisector gradient −1 → **y = −x + 6**.
- ⚡ JAMB 2019: equidistant from (0, 2) and (2, 1) → mid-point (1, 1.5) must satisfy the answer → 4 − 3 = 1 → **4x − 2y = 1**.
"""

S['Coordinate Geometry'] = r"""
## ⚡ Gradient
- \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \).
- **From ax + by + c = 0:** \( m = -\tfrac ab \) — no rearranging. ⚡ 3x − 4y + 8 = 0 → m = \( \tfrac34 \).
- **From intercepts** (p, 0) and (0, q): \( m = -\tfrac qp \).
- **From an angle:** m = tan θ (45° → 1, 60° → √3, 135° → −1).

## ⚡ Parallel and perpendicular
- **Parallel:** keep the x and y coefficients, find the new constant from the point: parallel to 2x + 3y = 5 through (2, 1) → 2(2) + 3(1) = 7 → **2x + 3y = 7**.
- **Perpendicular:** swap the coefficients and change one sign: ⟂ to 2x + 3y = 5 → 3x − 2y = c; put the point in for c.
- \( m_1 m_2 = -1 \): perpendicular to gradient \( \tfrac23 \) is \( -\tfrac32 \).

## ⚡ Equation of a line
- **Through (x₁, y₁) with gradient m:** \( y - y_1 = m(x - x_1) \).
- **Fastest in the exam:** put both given points into each option; the right one fits both.
- **Intercept form:** \( \tfrac xp + \tfrac yq = 1 \).

## ⚡ Distance and mid-point
- **Distance:** look for triples in the differences: (1, 2) to (7, 10): 6 and 8 → **10**.
- **Mid-point:** average the x's and the y's. **Missing endpoint** = 2 × mid-point − the other end.
- **Point dividing AB in m : n:** \( \left(\tfrac{nx_1 + mx_2}{m + n}, \tfrac{ny_1 + my_2}{m + n}\right) \).

## ⚡ Other quick ones
- **Collinear points:** equal gradients (or triangle area 0).
- **Intersection of two lines:** test the options in both equations.
- **Distance from (x₁, y₁) to ax + by + c = 0:** \( \dfrac{|ax_1 + by_1 + c|}{\sqrt{a^2 + b^2}} \).

## ⚡ Real past questions in seconds
- ⚡ JAMB 2017: gradient through (3, 2) and (1, 4) → \( \tfrac{4 - 2}{1 - 3} \) = **−1**.
- ⚡ JAMB 2010: parallel to y = −4x + 2 through (2, 3) → y = −4x + 11 → **y + 4x − 11 = 0**.
- ⚡ JAMB 2003: mid-points of P(−1, 6), Q(−3, −4) → **(−2, 1)**; Q, R(1, −4) → **(−1, −4)**.
- ⚡ JAMB 1996: 30° to the x-axis, y-intercept 5 → m = tan 30° = \( \tfrac{1}{\sqrt3} \) → \( \sqrt3 y = x + 5\sqrt3 \).
"""

S['Trigonometry'] = r"""
## ⚡ Special values without a table
- Draw the **1-1-√2** triangle (45°) and the **1-√3-2** triangle (30°, 60°).
- Hand trick for sin 0°, 30°, 45°, 60°, 90°: \( \tfrac{\sqrt0}{2}, \tfrac{\sqrt1}{2}, \tfrac{\sqrt2}{2}, \tfrac{\sqrt3}{2}, \tfrac{\sqrt4}{2} \); cos is the same list backwards.

## ⚡ One ratio given → find the rest
- Sketch the right triangle and use a triple. ⚡ \( \tan\theta = \tfrac{8}{15} \) → hypotenuse 17 → \( \sin\theta = \tfrac{8}{17} \), \( \cos\theta = \tfrac{15}{17} \).
- Then use ASTC for the sign if θ is obtuse or reflex.

## ⚡ Angles bigger than 90°
- **ASTC** (All, Sin, Tan, Cos positive in quadrants 1 to 4).
- Related angle: 180 − θ (2nd), θ − 180 (3rd), 360 − θ (4th). ⚡ cos 240° = −cos 60° = **−½**.
- **Solve sin x = k (0–360°):** x and 180 − x; **cos x = k:** x and 360 − x; **tan x = k:** x and 180 + x.

## ⚡ Identities that collapse expressions
- \( \sin^2\theta + \cos^2\theta = 1 \); \( 1 + \tan^2\theta = \sec^2\theta \); \( \sin(90 - \theta) = \cos\theta \).
- ⚡ \( \dfrac{1 - \cos^2\theta}{\sin\theta} = \sin\theta \).

## ⚡ Heights and distances
- **Height** = distance × tan(elevation). ⚡ 30 m away, 60° → 30√3 m.
- **Two angles from two points** (closer angle β, farther α, gap d): \( h = \dfrac{d}{\cot\alpha - \cot\beta} \).

## ⚡ Bearings
- **Back bearing** = bearing ± 180°. North 8, east 6 → distance 10, bearing \( \tan^{-1}\tfrac68 \).

## ⚡ Sine and cosine rules — which one?
- **A side and its opposite angle known** → sine rule. **Two sides + angle between, or three sides** → cosine rule.
- **Largest angle** is opposite the longest side; if \( c^2 = a^2 + b^2 \), C = 90°.
- **Area** = ½ab sin C.

## ⚡ Graphs
- \( y = a\sin bx \): amplitude |a|, period \( \tfrac{360}{b} \). ⚡ \( 3\sin 2x \): amplitude 3, period **180°**.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2008: sin θ = 3/5 → 3-4-5 → **tan θ = 3/4**.
- ⚡ JAMB 2025: cos θ = x/y → opposite = \( \sqrt{y^2 - x^2} \) → **tan θ = \( \tfrac{\sqrt{y^2 - x^2}}{x} \)**.
- ⚡ JAMB 1991: tops at 64° and 62° from 60 m → flagstaff = **60 (tan 64° − tan 62°)**.
"""

S['Differentiation'] = r"""
## ⚡ Power rule in one move
- \( ax^n \to anx^{n-1} \). Rewrite roots and fractions as powers first.
- ⚡ \( y = 4\sqrt x - \tfrac{3}{x} \) → \( 2x^{-\frac12} + 3x^{-2} \).

## ⚡ Brackets (chain rule)
- \( (ax + b)^n \to an(ax + b)^{n-1} \). ⚡ \( (3x - 1)^5 \to 15(3x - 1)^4 \).
- **General:** power down × bracket (power − 1) × derivative of the inside.

## ⚡ Products and quotients
- **Product:** \( uv' + vu' \). **Quotient:** \( \dfrac{vu' - uv'}{v^2} \) ("low d-high minus high d-low, over low squared").
- **Shortcut:** if you can expand or divide first, do it — it's faster than the rules.

## ⚡ Trig, exponential, log
- sin → cos → −sin → −cos → sin (cycle). \( \sin kx \to k\cos kx \).
- \( e^{kx} \to ke^{kx} \); \( \ln x \to \tfrac1x \); \( \ln(ax + b) \to \tfrac{a}{ax + b} \).

## ⚡ Gradient, tangent, normal
- **Gradient at x = a:** differentiate, then put x = a.
- **Tangent:** \( y - y_1 = m(x - x_1) \); **normal:** gradient \( -\tfrac1m \).
- **Where is the gradient k?** Set \( \tfrac{dy}{dx} = k \) and solve.

## ⚡ Limits
- **Substitute first.** If you get \( \tfrac00 \), factorise and cancel; or differentiate top and bottom and substitute (L'Hôpital).
- ⚡ \( \lim_{x \to 2}\dfrac{x^2 - 4}{x - 2} = \dfrac{2x}{1}\Big|_{x=2} = 4 \).
- **At infinity:** ratio of the leading coefficients when the top and bottom powers match: \( \tfrac{3x^2 + 1}{5x^2 - x} \to \tfrac35 \); top power smaller → 0.

## ⚡ Check an option
- Differentiate each option is slow; instead **put x = 1** into the question's derivative and each option — only matching values survive.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2009: y = 3 cos 4x → **−12 sin 4x** (3 × 4, and cos → −sin).
- ⚡ JAMB 2011: \( \tfrac{\sin\theta}{\cos\theta} = \tan\theta \) → derivative **sec²θ**.
- ⚡ JAMB 1997: \( \dfrac{6x^3 - 5x^2 + 1}{3x^2} = 2x - \tfrac53 + \tfrac13 x^{-2} \) → **\( 2 - \dfrac{2}{3x^3} \)** (divide first, then differentiate).
"""

S['Application of differentiation'] = r"""
## ⚡ Turning points
- Set \( \tfrac{dy}{dx} = 0 \); **second derivative:** negative → maximum, positive → minimum.
- **Quadratic:** turning point at \( x = -\tfrac{b}{2a} \); max value \( c - \tfrac{b^2}{4a} \) (a < 0) — no calculus.
- ⚡ \( y = 6x - x^2 \): x = 3, maximum value **9**.

## ⚡ Velocity and acceleration
- s → (differentiate) v → (differentiate) a. At rest: v = 0. Maximum height: v = 0.
- **Initial velocity:** put t = 0 into v.
- ⚡ \( s = t^3 - 3t^2 \): v = 3t² − 6t = 0 → at rest at t = 0 and **2**; a = 6t − 6.

## ⚡ Optimisation — ready answers
- **Sum fixed** → product greatest when the numbers are **equal** (sum 20 → 10 × 10).
- **Rectangle with fixed perimeter P** → greatest area when it's a **square**: area \( \tfrac{P^2}{16} \).
- **Fence on three sides** (wall as the fourth) with length L → sides \( \tfrac L4 \) and \( \tfrac L2 \), area \( \tfrac{L^2}{8} \).
- **Open box from a square of side a** cutting x from each corner → \( x = \tfrac a6 \).
- **Projectile** \( h = ut - \tfrac12 gt^2 \): highest at \( t = \tfrac ug \), \( h = \tfrac{u^2}{2g} \).

## ⚡ Rates of change
- **Chain:** \( \tfrac{dA}{dt} = \tfrac{dA}{dr} \cdot \tfrac{dr}{dt} \). Circle: \( 2\pi r \tfrac{dr}{dt} \); sphere volume: \( 4\pi r^2 \tfrac{dr}{dt} \); cube volume: \( 3x^2 \tfrac{dx}{dt} \).
- **Small change:** \( \delta y \approx \tfrac{dy}{dx}\,\delta x \); **percentage change** in \( y = x^n \) ≈ n × % change in x (x up 1% → x³ up about 3%).

## ⚡ Real past questions in seconds
- ⚡ JAMB 1991: y = x² − 2x − 3 is least at x = \( -\tfrac{-2}{2} \) = **1**.
- ⚡ JAMB 1996: y = 1 − 2x − 3x² → turns at \( x = -\tfrac13 \) → y = 1 + \( \tfrac23 - \tfrac13 \) = **\( \tfrac43 \)** (maximum, since −3x²).
"""

S['Integration'] = r"""
## ⚡ Reverse power rule
- \( ax^n \to \dfrac{a x^{n+1}}{n + 1} + c \). Rewrite roots and fractions as powers first.
- **Linear bracket:** \( \int (ax + b)^n dx = \dfrac{(ax + b)^{n+1}}{a(n + 1)} + c \). ⚡ \( \int (2x + 1)^3 dx = \tfrac{(2x + 1)^4}{8} + c \).

## ⚡ Check options by differentiating
- For indefinite integrals, differentiate each option mentally — the one that gives back the question wins. Faster than integrating.

## ⚡ Definite integrals
- **Top minus bottom.** No + c.
- **Odd function** (\( x, x^3, \sin x \)) from −a to a → **0**. **Even function** (\( x^2, \cos x \)) from −a to a → 2 × (0 to a).
- \( \int_a^b k\,dx = k(b - a) \).
- ⚡ \( \int_0^2 3x^2 dx = [x^3]_0^2 \) = **8**.

## ⚡ Areas — ready answers
- Under \( y = x^2 \) from 0 to a: \( \tfrac{a^3}{3} \). Under \( y = x^3 \) from 0 to a: \( \tfrac{a^4}{4} \).
- **Between y = x and y = x²:** \( \tfrac16 \). **Between a parabola and the x-axis** \( y = k(x - p)(q - x) \): \( \tfrac{k(q - p)^3}{6} \). ⚡ \( y = 4 - x^2 = (2 - x)(x + 2) \): area = \( \tfrac{4^3}{6} = \tfrac{32}{3} \).
- **Below the axis** comes out negative — use its size.

## ⚡ Find c
- Put the given point into \( y = F(x) + c \) in one line. ⚡ \( \tfrac{dy}{dx} = 2x \), passes (1, 5) → y = x² + **4**.

## ⚡ Trig and others
- \( \int \cos kx = \tfrac1k \sin kx \); \( \int \sin kx = -\tfrac1k \cos kx \); \( \int e^{kx} = \tfrac1k e^{kx} \); \( \int \tfrac1x = \ln|x| \).
- **Motion backwards:** v = ∫a dt, s = ∫v dt; distance = area under the v–t graph.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2012: \( \int_0^{\pi/4}\sec^2\theta\,d\theta = \tan\tfrac{\pi}{4} - \tan 0 \) = **1**.
- ⚡ JAMB 2007: \( \int_0^{\pi/2}(-2\cos x)\,dx = -2[\sin x]_0^{\pi/2} \) = **−2**.
- ⚡ JAMB 1996: \( \int_2^3 (x^2 - 2x)\,dx = \left[\tfrac{x^3}{3} - x^2\right]_2^3 = 0 - \left(-\tfrac43\right) \) = **\( \tfrac43 \)**.
"""

S['Representation of data'] = r"""
## ⚡ Pie chart angles
- **Degrees per item** = 360 ÷ total; multiply each frequency by it. ⚡ 40 students → 9° each; 12 students → **108°**.
- **Value from an angle:** \( \tfrac{\text{angle}}{360} \times \text{total} \).
- **Total from one sector:** \( \tfrac{360}{\text{angle}} \times \text{its value} \). ⚡ 72° stands for 18 → total **90**.
- **Missing angle** = 360 − the rest; **ratio of angles = ratio of frequencies**.
- **Percentage from an angle:** angle ÷ 3.6. ⚡ 54° → **15%**.

## ⚡ Unknown frequency from an angle
- ⚡ Frequencies 5, x, 8, 7; x's angle is 120° → x is ⅓ of the total → x = ⅓(20 + x) → x = **10**.

## ⚡ Histograms and tables
- **Frequency density** = frequency ÷ class width (unequal widths).
- **Class boundaries:** subtract and add half the gap (10–19 → 9.5–19.5); **class mark** = average of the limits.
- **Frequency from a histogram** = height × width.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1996: acres 2, 5, 3, 11, 9 (total 30 → 12° each) → cassava 3 × 12 = **36°**.
- ⚡ JAMB 1992: commodities total 630 → H = \( \tfrac{108}{630} \times 360 \) ≈ **62°**.
- ⚡ JAMB 2010: frequencies 2, 2, 8, 4, 4 → **20** students took the test (add the frequencies, not the marks).
"""

S['Measures of Location'] = r"""
## ⚡ Mean — think in totals
- **Total = mean × number.** Every mean problem becomes adding and subtracting totals.
- ⚡ Mean of 5 numbers is 12; one is removed and the mean becomes 11 → removed = 60 − 44 = **16**.
- ⚡ Mean of 10 is 20; a new number makes the mean 21 → new number = 231 − 200 = **31**.
- **Combined mean** = total of totals ÷ total number.
- **Mean of consecutive numbers** = average of the first and last.
- **Assumed mean:** \( \bar x = A + \tfrac{\sum fd}{\sum f} \) — choose A in the middle of the table.

## ⚡ Shifting and scaling
- Add k to every value → mean, median, mode all + k. Multiply by k → all × k.

## ⚡ Median
- **Position** \( \tfrac{n + 1}{2} \); even n → average of the two middle values.
- **Frequency table:** run down the cumulative frequency until you pass the middle position.
- **Grouped:** \( L + \dfrac{\tfrac N2 - F}{f}\,c \).

## ⚡ Mode
- Highest frequency → read its **value**. Grouped: \( L + \dfrac{\Delta_1}{\Delta_1 + \Delta_2}c \).
- **Unknown x so that the mode is k:** k's frequency must be the largest.

## ⚡ Find x from the mean
- ⚡ Values 3, 5, x, 7 have mean 6 → x = 24 − 15 = **9**.
- **Unknown frequency:** set Σfx = mean × Σf. ⚡ x: 1, 2, 3 with f: 4, k, 2 and mean 1.8 → 4 + 2k + 6 = 1.8(6 + k) → 0.2k = 0.8 → k = **4**.

## ⚡ Ogive
- Median at N/2, Q₁ at N/4, Q₃ at 3N/4; **semi-interquartile range** = (Q₃ − Q₁) ÷ 2.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1984: 30 boys (mean 6) and x girls (mean 8) total 468 → 180 + 8x = 468 → **x = 36**.
- ⚡ JAMB 1988: 11, 12, …, 19, 21 → mean 15.6, median 15.5 → ratio ≈ **1.0**.
"""

S['Measures of Dispersion'] = r"""
## ⚡ Range
- Highest − lowest. ⚡ 12, 5, 19, 8, 3 → **16**.

## ⚡ Variance and SD — the quick formula
- \( \sigma^2 = \dfrac{\sum x^2}{n} - \bar x^2 \) (mean of the squares minus the square of the mean).
- ⚡ 1, 2, 3, 4, 5: \( \tfrac{55}{5} - 9 \) = **2**; SD = √2.
- **Frequency table:** \( \dfrac{\sum fx^2}{\sum f} - \bar x^2 \).

## ⚡ Ready answers
- **Consecutive whole numbers** (n of them): variance \( \tfrac{n^2 - 1}{12} \). ⚡ 1–7: \( \tfrac{48}{12} \) = **4**, SD 2.
- **Equally spaced by d:** variance \( d^2 \cdot \tfrac{n^2 - 1}{12} \). ⚡ 2, 4, 6, 8, 10 → 4 × 2 = **8**.
- **Two numbers a and b:** SD = \( \tfrac{|a - b|}{2} \).
- **All values equal** → SD = 0.

## ⚡ Effects of changes
- Add k to every value → range, variance, SD **unchanged**.
- Multiply every value by k → SD × |k|, variance × \( k^2 \), range × |k|.

## ⚡ Mean deviation
- \( \tfrac{\sum |x - \bar x|}{n} \). For symmetric sets, pair values around the mean: 2, 4, 6, 8, 10 → (4 + 2 + 0 + 2 + 4) ÷ 5 = **2.4**.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1995: variance of 1, 2, 3, 4, 5 → \( \tfrac{n^2 - 1}{12} = \tfrac{24}{12} \) = **2**.
- ⚡ JAMB 1996: variance of 2x − 1, 2x, 2x + 1 → deviations −1, 0, 1 → **\( \tfrac23 \)**.
- ⚡ JAMB 1994: mean deviation of 4, 5, 9 → mean 6 → (2 + 1 + 3) ÷ 3 = **2**.
"""

S['Permutation and Combination'] = r"""
## ⚡ Compute fast
- \( ^nP_r \) = multiply r numbers counting down from n. ⚡ \( ^8P_3 = 8 \cdot 7 \cdot 6 \) = **336**.
- \( ^nC_r \) = \( ^nP_r \div r! \). ⚡ \( ^8C_3 = 336 \div 6 \) = **56**.
- \( ^nC_r = {^nC_{n-r}} \): \( ^{15}C_{13} = {^{15}C_2} = 105 \).
- \( ^nC_2 = \tfrac{n(n - 1)}{2} \) — handshakes, matches in a league, lines through n points, diagonals + sides.
- **Find n:** \( ^nC_2 = 45 \Rightarrow n(n - 1) = 90 \Rightarrow n = 10 \).

## ⚡ P or C in one second
- **Order matters** (arrange, positions, president/secretary, codes, numbers) → P.
- **Order doesn't** (choose, committee, team, handshake) → C.

## ⚡ Arrangements
- **Word with repeats:** \( \tfrac{n!}{p!q!\dots} \). ⚡ LEVEL (L×2, E×2): \( \tfrac{120}{4} \) = **30**.
- **Round a table:** (n − 1)!; necklace/key ring: \( \tfrac{(n - 1)!}{2} \).
- **Some must be together:** glue them into one block: (n − k + 1)! × k!.
- **Two must NOT be together:** total − together: n! − (n − 1)! × 2.
- **Vowels together** in "EQUATION" (5 vowels, 3 consonants): 4! × 5! = **2880**.

## ⚡ Numbers from digits
- **Fill restricted places first** (the last digit for even/odd/multiples of 5; the first digit can't be 0).
- ⚡ 3-digit even numbers from 1–6, no repeats: last digit 3 ways × 5 × 4 = **60**.

## ⚡ Selections
- **Mixed:** multiply. 2 boys from 6 and 3 girls from 5: 15 × 10 = **150**.
- **At least one:** total − none.
- **Particular person must be included:** \( ^{n-1}C_{r-1} \); **excluded:** \( ^{n-1}C_r \).

## ⚡ Real past questions in seconds
- ⚡ JAMB 1996: 3-digit numbers from 3, 2, 5, 6, 4 with no repeats → 5 × 4 × 3 = **60**.
- ⚡ JAMB 1996: choose 2 of 5 debaters → \( ^5C_2 \) = **10**.
- ⚡ JAMB 2012: \( ^{n+1}C_{n-2} \) at n = 15 → \( ^{16}C_{13} = {^{16}C_3} = \tfrac{16 \times 15 \times 14}{6} \) = **560**.
"""

S['Probability'] = r"""
## ⚡ The two rules
- **AND → multiply** (independent); **OR → add** (exclusive; subtract the overlap if not).
- **At least one = 1 − none.** ⚡ At least one 6 in 3 throws = \( 1 - \tfrac{125}{216} = \tfrac{91}{216} \).

## ⚡ Dice — ready answers (two dice, 36 outcomes)
- Ways to get each sum: 2→1, 3→2, 4→3, 5→4, 6→5, **7→6**, 8→5, 9→4, 10→3, 11→2, 12→1.
- Doubles: \( \tfrac16 \); sum of 7: \( \tfrac16 \); sum > 9: \( \tfrac{6}{36} = \tfrac16 \); a total that is prime: \( \tfrac{15}{36} = \tfrac{5}{12} \).
- Both even: \( \tfrac14 \); at least one 6: \( \tfrac{11}{36} \).

## ⚡ Coins — ready answers
- n coins: \( 2^n \) outcomes. Exactly k heads = \( \tfrac{^nC_k}{2^n} \). ⚡ 3 coins, exactly 2 heads: \( \tfrac38 \); at least one head: \( \tfrac78 \).

## ⚡ Cards (52)
- 4 suits × 13; 4 of each rank; 12 face cards; 26 red.
- King or heart: \( \tfrac{4 + 13 - 1}{52} = \tfrac{4}{13} \).

## ⚡ Bags and balls
- **With replacement:** same fractions each draw. **Without:** reduce top and bottom.
- ⚡ 4 red, 6 blue, two drawn without replacement: both red \( \tfrac{4}{10} \cdot \tfrac39 = \tfrac{2}{15} \); one of each = \( 2 \times \tfrac{4}{10} \cdot \tfrac69 = \tfrac{8}{15} \).
- **With combinations:** \( \tfrac{^4C_2}{^{10}C_2} = \tfrac{6}{45} = \tfrac{2}{15} \) — same answer.

## ⚡ Two people
- P(A) = a, P(B) = b: both ab; neither (1 − a)(1 − b); exactly one a + b − 2ab; at least one 1 − (1 − a)(1 − b).
- ⚡ a = 0.8, b = 0.6: exactly one = 1.4 − 0.96 = **0.44**.

## ⚡ Missing probability
- All probabilities add to 1. Expected number = probability × trials.

## ⚡ Real past questions in seconds
- ⚡ JAMB 1997: 10 to 20 inclusive (11 numbers), evens 10, 12, …, 20 (6) → **\( \tfrac{6}{11} \)**.
- ⚡ JAMB 1983: MATRICULATION has 13 letters; vowels A, A, I, I, U, O → **\( \tfrac{6}{13} \)**.
- ⚡ JAMB 1996: 1 to 20, multiples of 4 → 5 of them → not a multiple of 4: **\( \tfrac{15}{20} = \tfrac34 \)**.
"""
