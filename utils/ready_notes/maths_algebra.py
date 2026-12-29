"""Mathematics notes: algebra (polynomials, variation, inequalities,
progressions, binary operations, matrices and determinants)."""

N = {}

N['Polynomials'] = r"""
## Change of subject of a formula
- To make a letter the **subject**, get it alone on one side by doing the **same operation to both sides**, undoing operations in reverse order (BODMAS backwards).
- **Example:** make r the subject of \( V = \tfrac13 \pi r^2 h \). **Solution:** \( 3V = \pi r^2 h \Rightarrow r^2 = \dfrac{3V}{\pi h} \). **Answer:** \( r = \sqrt{\dfrac{3V}{\pi h}} \).
- **Example:** make t the subject of \( s = \dfrac{a + t}{a - t} \). **Solution:** \( s(a - t) = a + t \Rightarrow sa - st = a + t \Rightarrow sa - a = t + st = t(1 + s) \). **Answer:** \( t = \dfrac{a(s - 1)}{1 + s} \).
- When the new subject appears **twice**, collect those terms on one side and **factorise** it out (as above).
- **Substitution:** put the given values in and work out: if \( v^2 = u^2 + 2as \), u = 3, a = 2, s = 4, then \( v^2 = 9 + 16 = 25 \), v = 5.

## Operations on polynomials
- A **polynomial** in x is a sum of terms \( ax^n \) with whole-number powers: \( 3x^3 - 2x^2 + x - 7 \). The **degree** is the highest power (here 3). **Linear** = degree 1, **quadratic** = 2, **cubic** = 3.
- **Add/subtract:** collect like terms: \( (2x^2 + 3x - 1) - (x^2 - x + 4) = x^2 + 4x - 5 \).
- **Multiply:** every term by every term: \( (x + 2)(x^2 - x + 3) = x^3 + x^2 + x + 6 \).
- **Divide (long division)** like numbers: \( (x^3 - 2x^2 - 5x + 6) \div (x - 1) = x^2 - x - 6 \) remainder 0.
- **Expansions to know:** \( (a + b)^2 = a^2 + 2ab + b^2 \); \( (a - b)^2 = a^2 - 2ab + b^2 \); \( (a + b)(a - b) = a^2 - b^2 \); \( (a + b)^3 = a^3 + 3a^2b + 3ab^2 + b^3 \).

## Factorisation
- **Common factor:** \( 6x^2 + 9x = 3x(2x + 3) \).
- **Grouping:** \( ax + ay + bx + by = a(x + y) + b(x + y) = (a + b)(x + y) \).
- **Difference of two squares:** \( a^2 - b^2 = (a - b)(a + b) \); \( 49x^2 - 16 = (7x - 4)(7x + 4) \). Useful for arithmetic: \( 53^2 - 47^2 = 6 \times 100 = 600 \).
- **Quadratic trinomial** \( ax^2 + bx + c \): find two numbers whose **product is ac** and **sum is b**, split the middle term and group.
  - **Example:** factorise \( 2x^2 + 7x + 3 \). **Solution:** ac = 6; 6 and 1 add to 7: \( 2x^2 + 6x + x + 3 = 2x(x + 3) + 1(x + 3) \). **Answer:** \( (2x + 1)(x + 3) \).
- **Sum and difference of cubes:** \( a^3 - b^3 = (a - b)(a^2 + ab + b^2) \); \( a^3 + b^3 = (a + b)(a^2 - ab + b^2) \).
- **Cubics:** find one root by the factor theorem (try ±1, ±2, … factors of the constant), then divide.

## Roots of polynomials and quadratic equations
- The **roots** are the values of x that make the polynomial zero.
- **Solving quadratics:** (1) **factorise** and set each factor to zero; (2) **complete the square**; (3) the **formula**:
  - **Formula:** \( x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \) for \( ax^2 + bx + c = 0 \)
  - **Example:** solve \( 2x^2 - 5x - 3 = 0 \). **Solution:** \( x = \dfrac{5 \pm \sqrt{25 + 24}}{4} = \dfrac{5 \pm 7}{4} \). **Answer:** x = 3 or \( -\tfrac12 \).
- **Discriminant** \( D = b^2 - 4ac \): D > 0 → two distinct real roots; D = 0 → **equal (repeated) roots**; D < 0 → no real roots.
  - **Example:** for what k does \( x^2 + kx + 9 = 0 \) have equal roots? \( k^2 - 36 = 0 \Rightarrow k = \pm 6 \).
- **Sum and product of roots** \( \alpha, \beta \): \( \alpha + \beta = -\dfrac{b}{a} \), \( \alpha\beta = \dfrac{c}{a} \).
- **Forming an equation from its roots:** \( x^2 - (\alpha + \beta)x + \alpha\beta = 0 \). Roots 2 and −3: \( x^2 + x - 6 = 0 \).
- **Useful:** \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \); \( \dfrac1\alpha + \dfrac1\beta = \dfrac{\alpha + \beta}{\alpha\beta} \).
- **Completing the square:** \( x^2 + 6x + 2 = (x + 3)^2 - 7 \); the minimum value is −7 at x = −3.

## Factor and remainder theorems
- **Remainder theorem:** when f(x) is divided by \( (x - a) \), the **remainder is f(a)**. (Dividing by \( ax - b \): remainder \( f\left(\tfrac ba\right) \).)
- **Factor theorem:** \( (x - a) \) is a factor of f(x) **if and only if f(a) = 0**.
- **Example:** find the remainder when \( f(x) = x^3 - 3x^2 + 4x - 5 \) is divided by \( x - 2 \). **Solution:** \( f(2) = 8 - 12 + 8 - 5 \). **Answer:** −1.
- **Example:** if \( x + 2 \) is a factor of \( x^3 + kx^2 - 4 \), find k. **Solution:** \( f(-2) = -8 + 4k - 4 = 0 \). **Answer:** k = 3.
- **Example:** factorise \( x^3 - 6x^2 + 11x - 6 \). f(1) = 0 so (x − 1) is a factor; dividing gives \( x^2 - 5x + 6 = (x - 2)(x - 3) \). **Answer:** \( (x - 1)(x - 2)(x - 3) \); roots 1, 2, 3.

## Simultaneous equations
- **Two linear equations:** eliminate one unknown (**elimination**) or substitute one into the other (**substitution**).
  - **Example:** \( 2x + 3y = 12 \) and \( x - y = 1 \). From the second, x = 1 + y; \( 2 + 2y + 3y = 12 \Rightarrow y = 2, x = 3 \).
- **One linear and one quadratic:** make one unknown the subject of the **linear** equation and substitute into the quadratic.
  - **Example:** \( x + y = 5 \) and \( x^2 + y^2 = 13 \). **Solution:** y = 5 − x; \( x^2 + 25 - 10x + x^2 = 13 \Rightarrow x^2 - 5x + 6 = 0 \Rightarrow x = 2 \) or 3. **Answer:** (2, 3) and (3, 2).

## Graphs of polynomials
- **Linear** \( y = mx + c \): a straight line, gradient m, y-intercept c.
- **Quadratic** \( y = ax^2 + bx + c \): a **parabola**; **a > 0 opens upwards (minimum point), a < 0 opens downwards (maximum point)**. The **line of symmetry** is \( x = -\dfrac{b}{2a} \); the curve cuts the y-axis at c; it cuts the x-axis at the roots.
- **Cubic** \( y = ax^3 + \dots \): an S-shape with up to two turning points and up to three roots.
- **Reading graphs:** the roots of f(x) = 0 are where the curve **crosses the x-axis**; the roots of f(x) = k are where it meets the line **y = k**; to solve f(x) = g(x) find where the two graphs **intersect**.

## Past questions, step by step
- JAMB 2023: Find the remainder when \( -2x^3 + 6x^2 + 17x - 21 \) is divided by \( x + 1 \).
  - **Formula (remainder theorem):** dividing f(x) by \( x - a \) leaves remainder f(a); here \( x + 1 = x - (-1) \), so a = −1.
  - **Solution:** \( f(-1) = -2(-1)^3 + 6(-1)^2 + 17(-1) - 21 \); \( = 2 + 6 - 17 - 21 \); \( = -30 \)
  - **Answer:** −30
- JAMB 2024: Find the roots of \( x^3 - 19x - 30 = 0 \).
  - **Method:** try factors of 30 (±1, ±2, ±3, ±5…) until f(x) = 0.
  - **Solution:** \( f(5) = 125 - 95 - 30 = 0 \) ✓; \( f(-2) = -8 + 38 - 30 = 0 \) ✓; \( f(-3) = -27 + 57 - 30 = 0 \) ✓
  - **Answer:** 5, −3 and −2
  - **Check:** the roots of \( x^3 + 0x^2 + \ldots \) add up to 0: 5 − 3 − 2 = 0 ✓.
- JAMB 2023: One side of a rectangle is 6 cm shorter than the other. Adding 2 cm to each side increases the area by 68 cm². Find the shorter side.
  - **Given:** sides x and x + 6
  - **Solution:** new area \( (x + 2)(x + 8) = x^2 + 10x + 16 \); old area \( x(x + 6) = x^2 + 6x \); difference \( 4x + 16 = 68 \Rightarrow 4x = 52 \Rightarrow x = 13 \)
  - **Answer:** 13 cm
- JAMB 2014: If \( gt^2 - k - w = 0 \), make g the subject.
  - **Solution:** \( gt^2 = k + w \); \( g = \dfrac{k + w}{t^2} \)
  - **Answer:** \( g = \dfrac{k + w}{t^2} \)

## Common traps
- Sum of roots is \( -\tfrac ba \) (note the minus); product is \( \tfrac ca \).
- f(a) gives the remainder for **(x − a)**: for (x + 2) substitute **x = −2**.
- Equal roots need \( b^2 - 4ac = 0 \), not \( b^2 = 4a \).
- When changing the subject with a square, take the **square root at the end**, not of each term.
- \( (a + b)^2 \ne a^2 + b^2 \).

## Quick revision
- Changing the subject; substitution.
- Add, multiply, divide polynomials; standard expansions.
- Factorisation: common factor, grouping, difference of squares, trinomials, cubes.
- Quadratic formula, discriminant, sum and product of roots.
- Remainder and factor theorems.
- Linear–quadratic simultaneous equations; graphs of polynomials.

=== Easy ways to remember ===
## In one minute
- **Remainder = f(a) when dividing by (x − a); zero remainder means a factor.**
- \( \alpha + \beta = -\tfrac ba \), \( \alpha\beta = \tfrac ca \).
- **Discriminant: positive two, zero one, negative none.**

=== Step: Changing the subject and factorising ===
## Subject and factors 🧠 "Undo in reverse order"
- Undo additions, then multiplications, then powers; if the letter appears twice, **collect and factorise it out**.
- Difference of two squares: \( a^2 - b^2 = (a - b)(a + b) \).
- Trinomials: two numbers with **product ac and sum b**: \( 2x^2 + 7x + 3 = (2x + 1)(x + 3) \).
- \( (a + b)^2 = a^2 + 2ab + b^2 \).

=== Step: Solving quadratics ===
## Quadratics 🧠 "Minus b, plus or minus root b-squared minus four-a-c, all over two a"
- \( x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \).
- \( b^2 - 4ac > 0 \) two roots, = 0 equal roots, < 0 no real roots.
- Sum \( -\tfrac ba \), product \( \tfrac ca \); equation from roots: \( x^2 - (\text{sum})x + \text{product} = 0 \).
- Line of symmetry of \( y = ax^2 + bx + c \): \( x = -\tfrac{b}{2a} \).

=== Step: Factor and remainder theorems ===
## The theorems 🧠 "Put in the number that makes the divisor zero"
- Divide by (x − 2): remainder f(2); by (x + 2): remainder f(−2); by (2x − 1): f(½).
- f(a) = 0 ⇔ (x − a) is a factor.
- Cubic: find one root by trying factors of the constant, divide, then factorise the quadratic.
- One linear, one quadratic simultaneous: **substitute from the linear one**.

## Quick summary
- Changing the subject.
- Polynomial operations and factorisation.
- Quadratic roots and their sum and product.
- Factor and remainder theorems; graphs.

## Quick revision: memory hooks
- 🧠 **"Plug in the opposite":** the remainder for \( x - a \) is f(a); for \( x + 2 \), use f(−2); for \( 2x - 1 \), use \( f(\tfrac12) \).
- 🧠 **"Remainder zero = a factor":** f(a) = 0 ⟺ \( x - a \) is a factor.
- 🧠 **Sum and product of roots — "minus b over a, c over a":** \( \alpha + \beta = -\tfrac{b}{a} \), \( \alpha\beta = \tfrac{c}{a} \).
- 🧠 **Build the equation:** \( x^2 - (\text{sum})x + (\text{product}) = 0 \).
- 🧠 **Discriminant \( b^2 - 4ac \): "positive → two, zero → one (equal), negative → none (real)".**
- 🧠 **Quadratic formula song:** "x equals minus b, plus or minus root of b squared minus 4ac, all over 2a."
- 🧠 **Change of subject — "undo in reverse order":** the last thing done to the letter is the first thing you undo.
"""

N['Variation'] = r"""
## Direct variation
- **y varies directly as x** (\( y \propto x \)) means \( y = kx \), where k is the **constant of variation**. When x doubles, y doubles; the graph is a **straight line through the origin**.
- **Method for every variation problem:** (1) write the equation with k; (2) use the given pair of values to find k; (3) use k to find the unknown.
- **Example:** y varies directly as x, and y = 12 when x = 3. Find y when x = 5.
  - **Formula:** \( y = kx \)
  - **Solution:** \( 12 = 3k \Rightarrow k = 4 \); \( y = 4 \times 5 \)
  - **Answer:** y = 20
- **Direct variation with powers:** \( y \propto x^2 \Rightarrow y = kx^2 \); \( y \propto \sqrt x \Rightarrow y = k\sqrt x \); \( y \propto x^3 \Rightarrow y = kx^3 \).
  - **Example:** the area of a circle varies as the square of the radius; if r is doubled, the area is multiplied by \( 2^2 = 4 \).

## Inverse variation
- **y varies inversely as x** (\( y \propto \tfrac1x \)) means \( y = \dfrac{k}{x} \), i.e. **xy = k** (constant product). When x doubles, y halves; the graph is a **rectangular hyperbola**.
- **Example:** y varies inversely as x, and y = 6 when x = 4. Find y when x = 8.
  - **Solution:** \( k = xy = 24 \); \( y = \dfrac{24}{8} \)
  - **Answer:** y = 3
- **Inverse square:** \( y \propto \dfrac{1}{x^2} \Rightarrow y = \dfrac{k}{x^2} \) (e.g. light intensity, gravitational force). If x is tripled, y becomes \( \tfrac19 \) of its value.
- **Real life:** the number of days to finish a job varies inversely as the number of workers; time for a journey varies inversely as speed.

## Joint variation
- **y varies jointly as x and z:** \( y = kxz \).
- **Combined (joint) variation** mixes direct and inverse: "y varies directly as x and inversely as the square of z": \( y = \dfrac{kx}{z^2} \).
- **Example:** P varies directly as Q and inversely as R. P = 6 when Q = 4 and R = 2. Find P when Q = 9 and R = 3.
  - **Formula:** \( P = \dfrac{kQ}{R} \)
  - **Solution:** \( 6 = \dfrac{4k}{2} \Rightarrow k = 3 \); \( P = \dfrac{3 \times 9}{3} \)
  - **Answer:** P = 9
- **Example:** the force F between two charges varies jointly as the charges and inversely as the square of the distance: \( F = \dfrac{kq_1 q_2}{r^2} \).

## Partial variation
- **y is partly constant and partly varies as x:** \( y = a + kx \) — **two constants**, so you need **two pairs of values** and two simultaneous equations.
- **Example:** the cost C of hiring a hall is partly fixed and partly varies as the number of guests n. C = ₦25 000 for 100 guests and ₦40 000 for 250 guests. Find C for 180 guests.
  - **Formula:** \( C = a + kn \)
  - **Given:** \( 25000 = a + 100k \) and \( 40000 = a + 250k \)
  - **Solution:** subtract: \( 15000 = 150k \Rightarrow k = 100 \); \( a = 25000 - 10000 = 15000 \); \( C = 15000 + 100 \times 180 \)
  - **Answer:** ₦33 000
- Partial variation can also be "partly as x and partly as x²": \( y = ax + bx^2 \) — again two constants.
- The graph of \( y = a + kx \) is a straight line **not** through the origin (intercept a).

## Percentage increase and decrease in variation
- If \( y = kx^n \) and x changes by a factor, y changes by that factor to the power n.
- **Example:** y varies directly as \( x^2 \). If x increases by 20%, find the percentage increase in y.
  - **Solution:** new x = 1.2x, so new y = \( k(1.2x)^2 = 1.44kx^2 \)
  - **Answer:** y increases by **44%**.
- **Example:** y varies inversely as x. If x is increased by 25%, y becomes \( \dfrac{1}{1.25} = 0.8 \) of its value — a **20% decrease**.
- **Example:** \( V = \tfrac43\pi r^3 \): if r is halved, V becomes \( \left(\tfrac12\right)^3 = \tfrac18 \) of its value.

## Reading variation from tables
- If \( \dfrac{y}{x} \) is constant → direct variation; if **xy** is constant → inverse; if \( \dfrac{y}{x^2} \) is constant → y ∝ x².
- **Example:** x: 1, 2, 3; y: 3, 12, 27 → \( y/x^2 = 3 \) each time, so \( y = 3x^2 \).

## Past questions, step by step
- JAMB 2010: y varies directly as the square root of x, and y = 3 when x = 16. Find y when x = 64.
  - **Formula:** \( y = k\sqrt{x} \)
  - **Given:** y = 3, x = 16
  - **Solution:** \( 3 = k\sqrt{16} = 4k \Rightarrow k = \tfrac34 \); \( y = \tfrac34\sqrt{64} = \tfrac34 \times 8 = 6 \)
  - **Answer:** y = 6
- JAMB 1996: The length L of a pendulum varies directly as the square of its period T. A pendulum of period 4 s is 64 cm long. Find the length when the period is 9 s.
  - **Formula:** \( L = kT^2 \)
  - **Solution:** \( 64 = k \times 16 \Rightarrow k = 4 \); \( L = 4 \times 9^2 = 4 \times 81 = 324 \)
  - **Answer:** 324 cm
- JAMB 1979: x is directly proportional to y and inversely proportional to z; x = 9 when y = 24 and z = 8. Find x when y = 5 and z = 6.
  - **Formula:** \( x = \dfrac{ky}{z} \)
  - **Solution:** \( 9 = \dfrac{24k}{8} = 3k \Rightarrow k = 3 \); \( x = \dfrac{3 \times 5}{6} = \dfrac{15}{6} = 2\tfrac12 \)
  - **Answer:** \( 2\tfrac12 \)
- JAMB 1979: 12 men complete a job in 9 days. How many men are needed to finish it in 6 days?
  - **Method:** men and days vary inversely, so men × days stays the same.
  - **Solution:** \( 12 \times 9 = 108 \) man-days; \( 108 \div 6 = 18 \)
  - **Answer:** 18 men

## Common traps
- **Inverse: multiply to find k** (k = xy), don't divide.
- **Partial variation needs two equations** (two constants).
- "Inversely as the square of r" is \( \tfrac{k}{r^2} \), not \( \tfrac{k}{2r} \).
- Percentage change in y: work with factors (1.2² = 1.44), not by adding percentages (not 40%).
- Find k with the **first** pair; use the **same** formula for the second.

## Quick revision
- Direct \( y = kx \); inverse \( y = k/x \); joint \( y = kxz \); combined \( y = kx/z^2 \); partial \( y = a + kx \).
- Three steps: write the equation, find k, use k.
- Powers multiply the effect of a change: \( (1.2)^2 = 1.44 \).
- Tables: constant ratio → direct; constant product → inverse.

=== Easy ways to remember ===
## In one minute
- **Direct: y = kx (divide to find k). Inverse: y = k/x (multiply to find k).**
- **Partial = a + kx: two constants, two equations.**
- **Equation → k → answer.**

=== Step: Direct and inverse variation ===
## Direct vs inverse 🧠 "Directly: together up; inversely: see-saw"
- \( y \propto x \): \( y = kx \); y = 12 when x = 3 → k = 4.
- \( y \propto \tfrac1x \): \( xy = k \); y = 6 when x = 4 → k = 24, so at x = 8, y = 3.
- With powers: \( y = kx^2 \), \( y = k\sqrt x \), \( y = \dfrac{k}{x^2} \).
- Direct graph: straight line through the origin; inverse: hyperbola.

=== Step: Joint and partial variation ===
## Joint and partial 🧠 "Joint multiplies, partial adds"
- Directly as Q and inversely as R: \( P = \dfrac{kQ}{R} \).
- Jointly: \( y = kxz \).
- **Partial**: \( y = a + kx \): use **two** pairs, subtract the equations to get k, then find a.
- Hall hire: ₦15 000 fixed + ₦100 a guest.

=== Step: Changes and percentages ===
## Changing the variables 🧠 "Raise the factor to the power"
- x up 20% and \( y \propto x^2 \): y × 1.2² = 1.44 → **44% up**.
- \( y \propto \tfrac1x \), x up 25%: y × 0.8 → 20% down.
- Radius halved → volume × ⅛; radius doubled → area × 4.
- From a table: constant y/x → direct; constant xy → inverse.

## Quick summary
- Direct, inverse, joint and partial variation.
- Finding k and using it.
- Effects of percentage changes.

## Quick revision: memory hooks
- 🧠 **"Directly: together up; inversely: see-saw."** Direct \( y = kx \) — both rise; inverse \( y = \tfrac{k}{x} \) — one up, one down.
- 🧠 **"Write it, find k, use k":** the three steps of every variation question.
- 🧠 **"Inverse? Multiply":** k = xy (men × days, speed × time).
- 🧠 **"Partial has a partner":** \( y = a + kx \) has **two** constants → two pairs of values → two equations.
- 🧠 **"Powers punish changes":** if y ∝ x², doubling x makes y **4 times**; if y ∝ x³, **8 times**.
- 🧠 **Read the sentence left to right:** "directly as … and inversely as the square of …" → \( \dfrac{k \times \text{direct}}{\text{inverse}^2} \).
"""

N['Inequalities'] = r"""
## Inequality signs
- \( < \) less than; \( > \) greater than; \( \le \) less than or equal to; \( \ge \) greater than or equal to.
- On a **number line**, an **open (hollow) circle** marks < or > (the end value is **not** included); a **closed (filled) circle** marks ≤ or ≥ (included).
- \( -2 < x \le 3 \) means x lies between −2 and 3, including 3 but not −2. Its **integer values** are −1, 0, 1, 2, 3.

## Solving linear inequalities
- Solve like an equation — add, subtract, multiply or divide both sides by the same number — **except: multiplying or dividing by a negative number reverses the sign.**
- **Example:** solve \( 3x - 5 < 7 \). **Solution:** \( 3x < 12 \). **Answer:** \( x < 4 \).
- **Example:** solve \( 5 - 2x \ge 11 \). **Solution:** \( -2x \ge 6 \); divide by −2 and **reverse**: \( x \le -3 \). **Answer:** \( x \le -3 \).
- **Example:** solve \( \dfrac{x - 1}{3} - \dfrac{x + 2}{4} > 1 \). **Solution:** multiply by 12: \( 4(x - 1) - 3(x + 2) > 12 \Rightarrow 4x - 4 - 3x - 6 > 12 \Rightarrow x > 22 \). **Answer:** \( x > 22 \).
- **Double (combined) inequalities:** do the same to all three parts: \( -3 < 2x + 1 \le 7 \Rightarrow -4 < 2x \le 6 \Rightarrow -2 < x \le 3 \).
- **Two separate inequalities that must both hold:** solve each and take the overlap: \( x > 1 \) and \( x \le 5 \) gives \( 1 < x \le 5 \).
- **Taking reciprocals** of positive numbers also reverses the sign: if \( 2 < x \), then \( \tfrac1x < \tfrac12 \).

## Graphical solution of linear inequalities
- Draw the **boundary line** (change the sign to =): a **broken (dotted) line** for < or > (not included) and a **solid line** for ≤ or ≥.
- **Shade** (or in many books, shade the **unwanted** region and leave the wanted region clear — read the question).
- **Test a point** not on the line, usually the origin (0, 0): if it satisfies the inequality, the origin's side is the wanted region.
- **Example:** \( 2x + y \le 4 \): line through (2, 0) and (0, 4); test (0, 0): 0 ≤ 4 ✓, so the region **below** the line (containing the origin) is wanted.
- \( y > 2 \) is the region **above** the horizontal line y = 2; \( x \le -1 \) is **left of** the vertical line x = −1.
- **Several inequalities:** the solution is the region satisfying **all** of them (the feasible region), often a triangle or polygon.
- **Writing the inequality for a shaded region:** find the boundary line's equation, then test a point inside the region to choose the sign.
- **Linear programming (simple):** the maximum or minimum of an expression like \( 3x + 2y \) over the region occurs at a **vertex (corner)** of the region — test each corner.

## Quadratic inequalities
- **Method:** (1) make one side zero; (2) factorise to find the **critical values** (roots); (3) decide where the expression is positive or negative.
- For \( (x - a)(x - b) \) with \( a < b \):
  - \( (x - a)(x - b) < 0 \) → **between the roots**: \( a < x < b \).
  - \( (x - a)(x - b) > 0 \) → **outside the roots**: \( x < a \) or \( x > b \).
- **Example:** solve \( x^2 - x - 6 < 0 \). **Solution:** \( (x - 3)(x + 2) < 0 \); roots −2 and 3; negative between them. **Answer:** \( -2 < x < 3 \).
- **Example:** solve \( x^2 - 4 \ge 0 \). **Solution:** \( (x - 2)(x + 2) \ge 0 \). **Answer:** \( x \le -2 \) or \( x \ge 2 \).
- **Example:** solve \( 2x^2 + 5x - 3 > 0 \). **Solution:** \( (2x - 1)(x + 3) > 0 \); roots −3 and ½. **Answer:** \( x < -3 \) or \( x > \tfrac12 \).
- **Sign table:** check the sign of each factor in each interval; the product's sign follows.
- **Why "between" for < 0:** the parabola \( y = x^2 + bx + c \) opens upwards, so it is **below the x-axis between its roots**.
- If the \( x^2 \) term is negative, multiply through by −1 first (and reverse the sign): \( -x^2 + 5x - 6 > 0 \Rightarrow x^2 - 5x + 6 < 0 \Rightarrow 2 < x < 3 \).

## Past questions, step by step
- JAMB 1986: Find all real x for which \( \tfrac13(x + 1) - 1 > \tfrac15(x + 4) \).
  - **Method:** clear the fractions by multiplying every term by 15 (positive, so the sign stays).
  - **Solution:** \( 5(x + 1) - 15 > 3(x + 4) \); \( 5x - 10 > 3x + 12 \); \( 2x > 22 \); \( x > 11 \)
  - **Answer:** x > 11
- JAMB 1996: Solve \( 2 - x > x^2 \).
  - **Method:** bring everything to one side and factorise.
  - **Solution:** \( x^2 + x - 2 < 0 \); \( (x + 2)(x - 1) < 0 \); roots −2 and 1; "< 0" means **between** the roots
  - **Answer:** \( -2 < x < 1 \)
- JAMB 2009: Find the range of x for which \( 3x - 7 \le 0 \) and \( x + 5 > 0 \).
  - **Solution:** \( 3x \le 7 \Rightarrow x \le \tfrac73 \); \( x > -5 \); put both together
  - **Answer:** \( -5 < x \le \tfrac73 \)
- JAMB 2022: Three times a number, minus 2, is less than the number minus 6. Find the possible values.
  - **Solution:** \( 3x - 2 < x - 6 \); \( 2x < -4 \); \( x < -2 \)
  - **Answer:** x < −2

## Common traps
- **Multiply or divide by a negative → flip the sign.**
- Hollow circle for < and >; filled for ≤ and ≥; broken boundary line for strict inequalities.
- Quadratic **less than zero → between the roots**; **greater than zero → outside** (two separate parts).
- "Integer values satisfying" — list only integers, and check the end points.
- Don't divide both sides by a variable whose sign you don't know.

## Quick revision
- Number-line conventions.
- Solving linear and double inequalities; reversing the sign.
- Graphical regions: boundary lines, testing the origin, feasible regions, corner points.
- Quadratic inequalities: critical values, between or outside.

=== Easy ways to remember ===
## In one minute
- **Negative multiplier flips the sign.**
- **Less than zero: in between. Greater than zero: outside.**
- **Test (0, 0) to choose the side of the line.**

=== Step: Linear inequalities ===
## Linear inequalities 🧠 "Same as equations, except negatives flip"
- \( 3x - 5 < 7 \Rightarrow x < 4 \).
- \( 5 - 2x \ge 11 \Rightarrow -2x \ge 6 \Rightarrow x \le -3 \) (flipped).
- Double: \( -3 < 2x + 1 \le 7 \Rightarrow -2 < x \le 3 \): integers −1, 0, 1, 2, 3.
- Open circle: not included; closed circle: included.

=== Step: Inequalities on a graph ===
## Regions 🧠 "Dotted means not on it, solid means on it"
- Draw the line with = ; broken for < >, solid for ≤ ≥.
- Test (0, 0) to choose the side.
- y > 2: above; x ≤ −1: to the left.
- The region for several inequalities satisfies all; maximum/minimum values occur at its corners.

=== Step: Quadratic inequalities ===
## Quadratics 🧠 "Less is inside, more is outside"
- Factorise: \( x^2 - x - 6 = (x - 3)(x + 2) \).
- \( < 0 \): \( -2 < x < 3 \) (between); \( > 0 \): \( x < -2 \) or \( x > 3 \) (outside).
- \( x^2 - 4 \ge 0 \Rightarrow x \le -2 \) or \( x \ge 2 \).
- Negative \( x^2 \) term: multiply by −1 and flip first.

## Quick summary
- Linear and double inequalities.
- Graphical regions.
- Quadratic inequalities.

## Quick revision: memory hooks
- 🧠 **"Negative flips it":** multiply or divide by a negative number → turn the sign round.
- 🧠 **"Less is inside, greater goes outside":** \( (x - p)(x - q) < 0 \) → p < x < q; \( > 0 \) → x < p or x > q.
- 🧠 **"Solid means equal":** a solid line or filled dot = ≤ / ≥; a broken line or open dot = < / >.
- 🧠 **"Test the origin":** put (0, 0) into the inequality to see which side of a line to shade.
- 🧠 **Count whole numbers from a to b (both included): b − a + 1.**
"""

N['Progression'] = r"""
## Sequences and series
- A **sequence** is a list of numbers following a rule: 3, 7, 11, 15, … Each number is a **term**; \( T_n \) (or \( U_n \)) is the **nth term**.
- A **series** is the **sum** of the terms of a sequence: \( S_n = T_1 + T_2 + \dots + T_n \).
- **Finding a rule:** look at differences (constant difference → AP) or ratios (constant ratio → GP).
- **From the nth term formula:** if \( T_n = 2n^2 - 1 \), then \( T_3 = 17 \).

## Arithmetic progression (AP)
- Each term is found by **adding a constant, the common difference d**: \( d = T_2 - T_1 = T_3 - T_2 \).
- **Formula (nth term):** \( T_n = a + (n - 1)d \), where a = first term, d = common difference, n = number of the term.
- **Example:** find the 20th term of 5, 8, 11, … **Given:** a = 5, d = 3, n = 20. **Solution:** \( T_{20} = 5 + 19 \times 3 \). **Answer:** 62.
- **Example:** which term of the AP 7, 11, 15, … is 87? **Solution:** \( 7 + (n - 1)4 = 87 \Rightarrow n - 1 = 20 \). **Answer:** the 21st term.
- **Example:** the 3rd term of an AP is 10 and the 7th is 22. Find a and d. **Solution:** \( a + 2d = 10 \), \( a + 6d = 22 \); subtract: \( 4d = 12 \Rightarrow d = 3 \), a = 4.
- **Sum of an AP:**
  - **Formula:** \( S_n = \dfrac{n}{2}\left[2a + (n - 1)d\right] \) or \( S_n = \dfrac{n}{2}(a + l) \) where l is the last term.
  - **Example:** sum of the first 30 terms of 2, 5, 8, … **Solution:** \( S_{30} = 15[4 + 29 \times 3] = 15 \times 91 \). **Answer:** 1 365.
  - **Example:** sum of the whole numbers from 1 to 100: \( \tfrac{100}{2}(1 + 100) = 5050 \).
- **Arithmetic mean:** if a, m, b are in AP, then \( m = \dfrac{a + b}{2} \). Three numbers in AP are often written \( a - d, a, a + d \).
- **Inserting means:** to insert 4 arithmetic means between 3 and 18, there are 6 terms, so \( 18 = 3 + 5d \Rightarrow d = 3 \): 3, **6, 9, 12, 15**, 18.
- **nth term from sums:** \( T_n = S_n - S_{n-1} \).

## Geometric progression (GP)
- Each term is found by **multiplying by a constant, the common ratio r**: \( r = \dfrac{T_2}{T_1} = \dfrac{T_3}{T_2} \).
- **Formula (nth term):** \( T_n = ar^{n-1} \).
- **Example:** find the 6th term of 3, 6, 12, … **Given:** a = 3, r = 2. **Solution:** \( T_6 = 3 \times 2^5 \). **Answer:** 96.
- **Example:** the 2nd term of a GP is 6 and the 5th is 162. Find r. **Solution:** \( \dfrac{ar^4}{ar} = r^3 = 27 \). **Answer:** r = 3 (and a = 2).
- **Sum of a GP:**
  - **Formula:** \( S_n = \dfrac{a(r^n - 1)}{r - 1} \) (use when r > 1) or \( S_n = \dfrac{a(1 - r^n)}{1 - r} \) (use when r < 1).
  - **Example:** sum of the first 5 terms of 2, 6, 18, … **Solution:** \( S_5 = \dfrac{2(3^5 - 1)}{3 - 1} = 242 \). **Answer:** 242.
- **Sum to infinity** (only when \( -1 < r < 1 \)): \( S_\infty = \dfrac{a}{1 - r} \).
  - **Example:** \( 8 + 4 + 2 + 1 + \dots \): a = 8, r = ½, \( S_\infty = \dfrac{8}{1 - \tfrac12} = 16 \).
  - **Recurring decimals as GPs:** \( 0.\dot3 = 0.3 + 0.03 + \dots = \dfrac{0.3}{1 - 0.1} = \tfrac13 \).
- **Geometric mean:** if a, m, b are in GP, \( m^2 = ab \), so \( m = \sqrt{ab} \). The geometric mean of 4 and 9 is 6.
- **Real-life GPs:** compound interest, population growth, depreciation (r < 1): a car worth ₦4 000 000 losing 10% a year is worth \( 4000000 \times 0.9^3 \) after 3 years.

## Telling AP and GP apart
- **AP: add the same number** (difference constant). **GP: multiply by the same number** (ratio constant).
- 2, 4, 6, 8 is an AP (d = 2); 2, 4, 8, 16 is a GP (r = 2).
- If x, 2x + 1, 5x − 4 are in **AP**: \( (2x + 1) - x = (5x - 4) - (2x + 1) \Rightarrow x + 1 = 3x - 5 \Rightarrow x = 3 \).
- If x, x + 2, x + 6 are in **GP**: \( (x + 2)^2 = x(x + 6) \Rightarrow 4x + 4 = 6x \Rightarrow x = 2 \).

## Past questions, step by step
- JAMB 1995: The 4th term of an A.P. is 13 and the 10th term is 31. Find the 21st term.
  - **Formula:** \( T_n = a + (n - 1)d \)
  - **Given:** \( a + 3d = 13 \), \( a + 9d = 31 \)
  - **Solution:** subtract: \( 6d = 18 \Rightarrow d = 3 \); \( a = 13 - 9 = 4 \); \( T_{21} = 4 + 20 \times 3 = 64 \)
  - **Answer:** 64
- JAMB 1981: The first term of an A.P. is 3 and the fifth term is 9. How many terms give a sum of 81?
  - **Formula:** \( S_n = \tfrac{n}{2}[2a + (n - 1)d] \)
  - **Solution:** \( 3 + 4d = 9 \Rightarrow d = \tfrac32 \); \( 81 = \tfrac{n}{2}\left[6 + \tfrac32(n - 1)\right] \); multiply by 4: \( 324 = n(12 + 3n - 3) = 3n^2 + 9n \); \( n^2 + 3n - 108 = 0 \); \( (n + 12)(n - 9) = 0 \Rightarrow n = 9 \)
  - **Answer:** 9 terms
- JAMB 2009: Find the sum to infinity of \( 1, \tfrac{9}{10}, \left(\tfrac{9}{10}\right)^2, \ldots \)
  - **Formula:** \( S_\infty = \dfrac{a}{1 - r} \) (only when −1 < r < 1)
  - **Solution:** \( a = 1 \), \( r = \tfrac{9}{10} \); \( S_\infty = \dfrac{1}{1 - 0.9} = \dfrac{1}{0.1} = 10 \)
  - **Answer:** 10
- JAMB 2023: Find the general term of 3, 8, 13, 18, …
  - **Solution:** a = 3, d = 5; \( T_n = 3 + (n - 1)5 = 5n - 2 \)
  - **Answer:** \( 5n - 2 \)
  - **Check:** n = 1 gives 3 ✓, n = 2 gives 8 ✓.

## Common traps
- \( T_n = a + (n - 1)d \): it's **n − 1** differences to get from the 1st term to the nth.
- **GP power is n − 1**: \( T_6 = ar^5 \).
- **Sum to infinity exists only when |r| < 1.**
- A negative ratio alternates signs: 3, −6, 12, … has r = −2.
- Inserting k means between two numbers gives **k + 2** terms.

## Quick revision
- AP: \( T_n = a + (n - 1)d \); \( S_n = \tfrac n2[2a + (n - 1)d] = \tfrac n2(a + l) \).
- GP: \( T_n = ar^{n-1} \); \( S_n = \dfrac{a(r^n - 1)}{r - 1} \); \( S_\infty = \dfrac{a}{1 - r} \), |r| < 1.
- Arithmetic mean \( \tfrac{a + b}{2} \); geometric mean \( \sqrt{ab} \).
- Use two terms to make two equations for a and d (or a and r).

=== Easy ways to remember ===
## In one minute
- **AP adds d; GP multiplies by r.**
- **nth term uses n − 1.**
- **Infinite sum only when r is a fraction between −1 and 1.**

=== Step: Arithmetic progressions ===
## AP 🧠 "Start at a, add d (n − 1) times"
- \( T_n = a + (n - 1)d \): 20th term of 5, 8, 11 = 62.
- Two terms given: write two equations and subtract: \( 4d = 12 \).
- \( S_n = \tfrac n2[2a + (n - 1)d] \) or \( \tfrac n2(\text{first} + \text{last}) \); 1 + 2 + … + 100 = 5050.
- Middle of three in AP = average of the other two.

=== Step: Geometric progressions ===
## GP 🧠 "Start at a, multiply by r (n − 1) times"
- \( T_n = ar^{n-1} \): 6th term of 3, 6, 12 = 96.
- Divide two terms to find r: \( ar^4 \div ar = r^3 \).
- \( S_n = \dfrac{a(r^n - 1)}{r - 1} \); 2 + 6 + 18 + 54 + 162 = 242.
- Middle of three in GP: \( m^2 = ab \).

=== Step: Sum to infinity and mixed problems ===
## Infinite sums 🧠 "a over one minus r"
- \( S_\infty = \dfrac{a}{1 - r} \) only for |r| < 1: 8 + 4 + 2 + … = 16.
- Recurring decimals: \( 0.\dot3 = \dfrac{0.3}{0.9} = \tfrac13 \).
- AP test: equal **differences**; GP test: equal **ratios** (\( (x + 2)^2 = x(x + 6) \)).
- Depreciation by 10% a year is a GP with r = 0.9.

## Quick summary
- AP nth term and sum.
- GP nth term, sum and sum to infinity.
- Arithmetic and geometric means.

## Quick revision: memory hooks
- 🧠 **"A.P. Adds, G.P. Grows by multiplying":** A.P. → common **difference** d; G.P. → common **ratio** r.
- 🧠 **"n − 1 steps to the nth term":** \( T_n = a + (n - 1)d \) and \( T_n = ar^{n-1} \) — the first term has taken no steps yet.
- 🧠 **"Two terms given? Subtract them":** \( T_{10} - T_4 = 6d \); for a G.P., divide: \( \tfrac{T_6}{T_3} = r^3 \).
- 🧠 **A.P. sum — "average of first and last, times how many":** \( S_n = \tfrac{n}{2}(a + l) \).
- 🧠 **Sum to infinity needs a shrinking ratio:** \( S_\infty = \tfrac{a}{1 - r} \) only when \( |r| < 1 \).
- 🧠 **Middle term means:** arithmetic mean of a, b = \( \tfrac{a + b}{2} \); geometric mean = \( \sqrt{ab} \).
"""

N['Binary Operations'] = r"""
## What a binary operation is
- A **binary operation** on a set combines **two elements** of the set to give a result. It is often given a symbol such as ∗, ∘, ⊕ or Δ and defined by a rule, e.g. \( a \ast b = a + b + ab \) or \( a \ast b = \dfrac{a + b}{2} \).
- **Evaluating:** substitute exactly as defined. With \( a \ast b = 2a - b \): \( 3 \ast 5 = 6 - 5 = 1 \) but \( 5 \ast 3 = 10 - 3 = 7 \).
- **Order matters:** in \( a \ast b \), a is always the **first** number and b the **second**.
- **Brackets first:** \( (2 \ast 3) \ast 4 \): work out \( 2 \ast 3 \) first.
- **Solving for an unknown:** if \( a \ast b = a + b - 3 \) and \( x \ast 4 = 9 \), then \( x + 4 - 3 = 9 \Rightarrow x = 8 \).
- **Operation tables:** a binary operation on a small set can be shown in a table; read the **row** element first and the **column** element second.

## Closure
- A set S is **closed** under ∗ if \( a \ast b \) is **in S for every a, b in S**.
- Whole numbers are closed under + and ×, but **not under subtraction** (2 − 5 = −3 is not a whole number) or **division** (3 ÷ 2 is not a whole number).
- **Integers are closed** under +, −, ×, but not ÷. **Odd numbers are not closed under addition** (3 + 5 = 8) but are closed under multiplication.
- **In a table:** the set is closed if **every entry** in the table belongs to the set.

## Commutativity
- ∗ is **commutative** if \( a \ast b = b \ast a \) for all a, b.
- Addition and multiplication are commutative; subtraction and division are not.
- **Test:** work out both sides in general. For \( a \ast b = a + b + ab \): \( b \ast a = b + a + ba \) — the same, so it **is** commutative. For \( a \ast b = 2a - b \): \( b \ast a = 2b - a \) — different, so **not** commutative.
- **In a table:** commutative if the table is **symmetric about the leading diagonal** (top-left to bottom-right).

## Associativity
- ∗ is **associative** if \( (a \ast b) \ast c = a \ast (b \ast c) \) for all a, b, c.
- **Example:** test \( a \ast b = a + b + ab \).
  - \( (a \ast b) \ast c = (a + b + ab) + c + (a + b + ab)c = a + b + c + ab + ac + bc + abc \)
  - \( a \ast (b \ast c) = a + (b + c + bc) + a(b + c + bc) = a + b + c + ab + ac + bc + abc \)
  - Equal, so ∗ **is associative**.
- \( a \ast b = a - b \) is **not** associative: \( (5 - 3) - 1 = 1 \) but \( 5 - (3 - 1) = 3 \). A single counter-example is enough to show an operation is **not** associative or commutative.

## Distributivity
- ∗ is **distributive over ∘** if \( a \ast (b \circ c) = (a \ast b) \circ (a \ast c) \).
- Multiplication is distributive over addition: \( a(b + c) = ab + ac \). Addition is **not** distributive over multiplication: \( a + bc \ne (a + b)(a + c) \).

## Identity element
- The **identity** e is the element that leaves every element unchanged: \( a \ast e = e \ast a = a \).
- The identity for + is **0**; for × it is **1**.
- **Finding e:** solve \( a \ast e = a \).
  - **Example:** for \( a \ast b = a + b + ab \): \( a + e + ae = a \Rightarrow e(1 + a) = 0 \Rightarrow e = 0 \).
  - **Example:** for \( a \ast b = a + b - 3 \): \( a + e - 3 = a \Rightarrow e = 3 \).
  - **Example:** for \( a \ast b = \dfrac{ab}{2} \): \( \dfrac{ae}{2} = a \Rightarrow e = 2 \).
- **In a table:** the identity is the element whose **row (and column) repeats the header row (column)** exactly.

## Inverse element
- The **inverse** of a, written \( a^{-1} \), is the element that combines with a to give the **identity**: \( a \ast a^{-1} = a^{-1} \ast a = e \).
- **Find the identity first, then solve** \( a \ast a^{-1} = e \).
  - **Example:** for \( a \ast b = a + b - 3 \) (e = 3): \( a + a^{-1} - 3 = 3 \Rightarrow a^{-1} = 6 - a \). The inverse of 2 is 4.
  - **Example:** for \( a \ast b = a + b + ab \) (e = 0): \( a + a^{-1} + a a^{-1} = 0 \Rightarrow a^{-1}(1 + a) = -a \Rightarrow a^{-1} = \dfrac{-a}{1 + a} \) (a ≠ −1). The inverse of 2 is \( -\tfrac23 \).
  - **Example:** for \( a \ast b = \dfrac{ab}{2} \) (e = 2): \( \dfrac{a a^{-1}}{2} = 2 \Rightarrow a^{-1} = \dfrac4a \).
- **In a table:** the inverse of a is the element in a's row under which the **identity** appears.
- Under + the inverse of a is −a; under × it is \( \tfrac1a \) (a ≠ 0).

## Past questions, step by step
- JAMB 1996: \( p \ast q = pq + p + q \). Find \( 2 \ast (3 \ast 4) \).
  - **Method:** work out the bracket first, then use the answer.
  - **Solution:** \( 3 \ast 4 = 12 + 3 + 4 = 19 \); \( 2 \ast 19 = 38 + 2 + 19 = 59 \)
  - **Answer:** 59
- JAMB 1992: \( m \ast n = mn + m + n \). Find the identity element.
  - **Formula:** e is the identity when \( m \ast e = m \) for every m.
  - **Solution:** \( me + m + e = m \); \( me + e = 0 \); \( e(m + 1) = 0 \Rightarrow e = 0 \)
  - **Answer:** e = 0
- JAMB 1997: \( m \ast n = mn - n - 1 \) and \( m \oplus n = mn + n - 2 \). Find \( 3 \oplus (4 \ast 5) \).
  - **Solution:** \( 4 \ast 5 = 20 - 5 - 1 = 14 \); \( 3 \oplus 14 = 42 + 14 - 2 = 54 \)
  - **Answer:** 54
- JAMB 2006: \( x \ast y = \dfrac{x^2 - y^2}{2xy} \). Find \( -5 \ast 3 \).
  - **Solution:** top: \( 25 - 9 = 16 \); bottom: \( 2 \times (-5) \times 3 = -30 \); \( \dfrac{16}{-30} = -\dfrac{8}{15} \)
  - **Answer:** \( -\dfrac{8}{15} \)

## Common traps
- \( a \ast b \) and \( b \ast a \) can differ — keep the order.
- **Inverse needs the identity first.**
- Identity must work for **every** a, not just one value.
- Showing a property fails needs **one counter-example**; showing it holds needs the **general** working.
- Closure in a table: an entry outside the set means **not closed**.

## Quick revision
- Evaluate by substitution, brackets first.
- Closure, commutativity (symmetric table), associativity, distributivity.
- Identity: solve \( a \ast e = a \). Inverse: solve \( a \ast a^{-1} = e \).

=== Easy ways to remember ===
## In one minute
- **Identity leaves things alone; inverse brings you back to the identity.**
- **Commutative table = mirror image about the diagonal.**
- **Order matters: first number in the first place.**

=== Step: Evaluating binary operations ===
## Working them out 🧠 "Put a where a is, b where b is"
- \( a \ast b = 2a - b \): \( 3 \ast 5 = 1 \), \( 5 \ast 3 = 7 \).
- Brackets first: \( (2 \ast 3) \ast 4 \).
- Unknowns: \( x \ast 4 = 9 \) with \( a \ast b = a + b - 3 \) gives x = 8.
- Tables: row first, column second.

=== Step: Closure, commutativity, associativity ===
## Properties 🧠 "Closed, Commutative, Associative: stays in, swaps, regroups"
- Closed: every answer stays in the set (whole numbers not closed under −).
- Commutative: \( a \ast b = b \ast a \) — table symmetric about the diagonal.
- Associative: \( (a \ast b) \ast c = a \ast (b \ast c) \); \( a + b + ab \) is; subtraction isn't.
- One counter-example disproves.

=== Step: Identity and inverse ===
## e and a⁻¹ 🧠 "Find e first, then the inverse"
- \( a \ast e = a \): for \( a + b - 3 \), e = 3; for \( a + b + ab \), e = 0; for \( \tfrac{ab}{2} \), e = 2.
- \( a \ast a^{-1} = e \): for \( a + b - 3 \), \( a^{-1} = 6 - a \).
- For \( a + b + ab \): \( a^{-1} = \dfrac{-a}{1 + a} \).
- In a table: identity's row copies the header; the inverse sits where e appears.

## Quick summary
- Evaluating binary operations.
- Closure, commutative, associative, distributive.
- Identity and inverse elements.

## Quick revision: memory hooks
- 🧠 **"Replace the letters, don't invent rules":** copy the definition exactly, swapping in the numbers in the **same order**.
- 🧠 **"Brackets first":** \( a \ast (b \ast c) \) → do \( b \ast c \) first.
- 🧠 **Identity "does nothing":** \( a \ast e = a \). **Inverse "takes you back to e":** \( a \ast a^{-1} = e \). Find e **before** the inverse.
- 🧠 **Commutative = "order doesn't matter":** check whether \( a \ast b = b \ast a \) by swapping the letters in the rule.
- 🧠 **Closed = "you never leave the set":** one counter-example (a fraction, a negative) proves it is **not** closed.
"""

N['Matrices and Determinants'] = r"""
## What a matrix is
- A **matrix** is a rectangular array of numbers in **rows** and **columns**. Its **order** is rows × columns: \( \begin{pmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{pmatrix} \) is a 2 × 3 matrix.
- The element in row i, column j is \( a_{ij} \).
- **Square matrix:** same number of rows and columns. **Row matrix** (1 × n); **column matrix** (n × 1). **Zero (null) matrix** O: all zeros. **Diagonal matrix:** zeros off the leading diagonal.
- **Identity (unit) matrix** I: 1s on the leading diagonal and 0s elsewhere: \( I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix} \). \( AI = IA = A \).
- **Transpose** \( A^T \): rows become columns. \( \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}^T = \begin{pmatrix} 1 & 3 \\ 2 & 4 \end{pmatrix} \). A matrix is **symmetric** if \( A^T = A \).
- **Equal matrices:** same order and corresponding elements equal — used to find unknowns: \( \begin{pmatrix} x + 1 & 2 \\ 3 & y \end{pmatrix} = \begin{pmatrix} 4 & 2 \\ 3 & -1 \end{pmatrix} \Rightarrow x = 3, y = -1 \).

## Algebra of matrices
- **Addition and subtraction:** only for matrices of the **same order**; add or subtract corresponding elements: \( \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix} + \begin{pmatrix} 5 & 0 \\ -1 & 2 \end{pmatrix} = \begin{pmatrix} 6 & 2 \\ 2 & 6 \end{pmatrix} \).
- **Scalar multiplication:** multiply every element: \( 3\begin{pmatrix} 1 & -2 \\ 0 & 4 \end{pmatrix} = \begin{pmatrix} 3 & -6 \\ 0 & 12 \end{pmatrix} \).
- **Matrix multiplication AB** is possible only when the **number of columns of A equals the number of rows of B**: (m × **n**)(**n** × p) gives an **m × p** matrix.
- **Rule: row × column** — multiply each row of A by each column of B, element by element, and add.
  - **Example:** \( \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}\begin{pmatrix} 5 & 6 \\ 7 & 8 \end{pmatrix} = \begin{pmatrix} 1(5) + 2(7) & 1(6) + 2(8) \\ 3(5) + 4(7) & 3(6) + 4(8) \end{pmatrix} = \begin{pmatrix} 19 & 22 \\ 43 & 50 \end{pmatrix} \)
  - \( \begin{pmatrix} 2 & 1 \\ 0 & 3 \end{pmatrix}\begin{pmatrix} 4 \\ -1 \end{pmatrix} = \begin{pmatrix} 7 \\ -3 \end{pmatrix} \)
- **Matrix multiplication is not commutative:** in general \( AB \ne BA \). It is associative: \( (AB)C = A(BC) \), and distributive: \( A(B + C) = AB + AC \).
- \( A^2 = A \times A \) (only for square matrices).

## Determinants
- The **determinant** of a square matrix is a number, written det A or |A|.
- **2 × 2:** \( \begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc \) ("leading diagonal minus the other").
  - **Example:** \( \begin{vmatrix} 3 & 5 \\ 2 & 4 \end{vmatrix} = 12 - 10 = 2 \).
- **3 × 3:** expand along the first row with the **sign pattern** \( \begin{pmatrix} + & - & + \\ - & + & - \\ + & - & + \end{pmatrix} \):
  - \( \begin{vmatrix} a & b & c \\ d & e & f \\ g & h & i \end{vmatrix} = a(ei - fh) - b(di - fg) + c(dh - eg) \)
  - **Example:** \( \begin{vmatrix} 1 & 2 & 3 \\ 0 & 4 & 5 \\ 1 & 0 & 6 \end{vmatrix} = 1(24 - 0) - 2(0 - 5) + 3(0 - 4) = 24 + 10 - 12 = 22 \).
  - Each 2 × 2 determinant left after deleting an element's row and column is its **minor**; the minor with its sign is the **cofactor**.
- **Singular matrix:** determinant = 0 — it has **no inverse**. **Example:** find x if \( \begin{pmatrix} x & 4 \\ 3 & 6 \end{pmatrix} \) is singular: \( 6x - 12 = 0 \Rightarrow x = 2 \).
- **Properties:** \( |AB| = |A||B| \); \( |A^T| = |A| \); swapping two rows changes the sign; a row of zeros or two equal rows gives 0; multiplying one row by k multiplies the determinant by k, so for an n × n matrix \( |kA| = k^n|A| \).
- **Area:** the area of the triangle with vertices \( (x_1, y_1), (x_2, y_2), (x_3, y_3) \) is \( \tfrac12 \) of the absolute value of \( \begin{vmatrix} x_1 & y_1 & 1 \\ x_2 & y_2 & 1 \\ x_3 & y_3 & 1 \end{vmatrix} \).

## Inverse of a 2 × 2 matrix
- **Formula:** if \( A = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \) and \( |A| = ad - bc \ne 0 \), then \( A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \)
- **In words:** swap the leading-diagonal elements, change the signs of the other two, and divide by the determinant.
- **Example:** find the inverse of \( A = \begin{pmatrix} 3 & 5 \\ 2 & 4 \end{pmatrix} \).
  - **Given:** |A| = 12 − 10 = 2.
  - **Solution:** \( A^{-1} = \dfrac12\begin{pmatrix} 4 & -5 \\ -2 & 3 \end{pmatrix} \)
  - **Answer:** \( \begin{pmatrix} 2 & -\tfrac52 \\ -1 & \tfrac32 \end{pmatrix} \)
- **Check:** \( AA^{-1} = A^{-1}A = I \).
- \( (AB)^{-1} = B^{-1}A^{-1} \) (reverse order).

## Solving simultaneous equations with matrices
- Write \( ax + by = p \), \( cx + dy = q \) as \( \begin{pmatrix} a & b \\ c & d \end{pmatrix}\begin{pmatrix} x \\ y \end{pmatrix} = \begin{pmatrix} p \\ q \end{pmatrix} \), then \( \begin{pmatrix} x \\ y \end{pmatrix} = A^{-1}\begin{pmatrix} p \\ q \end{pmatrix} \).
- **Example:** \( 3x + 5y = 13 \), \( 2x + 4y = 10 \). **Solution:** \( \begin{pmatrix} x \\ y \end{pmatrix} = \dfrac12\begin{pmatrix} 4 & -5 \\ -2 & 3 \end{pmatrix}\begin{pmatrix} 13 \\ 10 \end{pmatrix} = \dfrac12\begin{pmatrix} 2 \\ 4 \end{pmatrix} \). **Answer:** x = 1, y = 2.
- **Cramer's rule:** \( x = \dfrac{\begin{vmatrix} p & b \\ q & d \end{vmatrix}}{|A|} \), \( y = \dfrac{\begin{vmatrix} a & p \\ c & q \end{vmatrix}}{|A|} \). Here \( x = \dfrac{52 - 50}{2} = 1 \), \( y = \dfrac{30 - 26}{2} = 2 \).
- If |A| = 0 the equations have **no unique solution**.

## Past questions, step by step
- JAMB 2004: Find the inverse of \( \begin{pmatrix} 2 & 1 \\ 1 & 1 \end{pmatrix} \).
  - **Formula:** \( \begin{pmatrix} a & b \\ c & d \end{pmatrix}^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \)
  - **Solution:** \( \det = 2 \times 1 - 1 \times 1 = 1 \); swap 2 and 1 on the leading diagonal, change the signs of the other two
  - **Answer:** \( \begin{pmatrix} 1 & -1 \\ -1 & 2 \end{pmatrix} \)
- JAMB 2009: \( P = \begin{pmatrix} x + 3 & x + 2 \\ x + 1 & x - 1 \end{pmatrix} \). Find x if |P| = −10.
  - **Solution:** \( |P| = (x + 3)(x - 1) - (x + 2)(x + 1) \); \( = (x^2 + 2x - 3) - (x^2 + 3x + 2) \); \( = -x - 5 \); \( -x - 5 = -10 \Rightarrow x = 5 \)
  - **Answer:** x = 5
- JAMB 2012: If \( \begin{vmatrix} 5 & 3 \\ x & 2 \end{vmatrix} = \begin{vmatrix} 3 & 5 \\ 4 & 5 \end{vmatrix} \), find x.
  - **Solution:** left: \( 10 - 3x \); right: \( 15 - 20 = -5 \); \( 10 - 3x = -5 \Rightarrow 3x = 15 \Rightarrow x = 5 \)
  - **Answer:** x = 5
- JAMB 1992: \( P = \begin{pmatrix} x & 3 & 0 \\ 2 & y & 3 \\ 4 & 2 & 4 \end{pmatrix} \). Find \( |P^T| \) when x = 0 and y = 1.
  - **Fact:** a matrix and its transpose have the **same** determinant.
  - **Solution:** expand along the top row: \( 0(1 \times 4 - 3 \times 2) - 3(2 \times 4 - 3 \times 4) + 0 \); \( = -3(8 - 12) \); \( = 12 \)
  - **Answer:** 12

## Common traps
- **Multiply rows by columns**, and check the orders first: (2 × 3)(3 × 1) works; (2 × 3)(2 × 3) does not.
- **AB is usually not BA.**
- 2 × 2 inverse: **swap the diagonal, change the signs of the other two** — not the other way round — and divide by the determinant.
- In a 3 × 3 determinant the **middle term has a minus sign**.
- **Determinant 0 → singular → no inverse.**

## Quick revision
- Order, types of matrices, transpose, equal matrices.
- Addition, scalar multiplication, row-by-column multiplication.
- 2 × 2 and 3 × 3 determinants; singular matrices.
- \( A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \); solving equations.

=== Easy ways to remember ===
## In one minute
- **Rows into columns** when multiplying.
- **det = ad − bc.**
- **Inverse: swap, change signs, divide by det.**

=== Step: Matrix basics and multiplication ===
## Multiplying 🧠 "Inside numbers must match; outside numbers give the order"
- (2 × **3**)(**3** × 1) → a 2 × 1 answer.
- Row of A times column of B: \( \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}\begin{pmatrix} 5 & 6 \\ 7 & 8 \end{pmatrix} = \begin{pmatrix} 19 & 22 \\ 43 & 50 \end{pmatrix} \).
- Add only same-order matrices; a scalar multiplies every element.
- AB ≠ BA in general; AI = A.

=== Step: Determinants ===
## Determinants 🧠 "Down-diagonal minus up-diagonal"
- \( \begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc \): \( \begin{vmatrix} 3 & 5 \\ 2 & 4 \end{vmatrix} = 2 \).
- 3 × 3: \( a(ei - fh) - b(di - fg) + c(dh - eg) \) — signs + − +.
- Singular means determinant 0 (no inverse): \( 6x - 12 = 0 \Rightarrow x = 2 \).
- \( |AB| = |A||B| \).

=== Step: Inverses and equations ===
## Inverse 🧠 "Swap, switch signs, share by the determinant"
- \( A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \).
- Inverse of \( \begin{pmatrix} 3 & 5 \\ 2 & 4 \end{pmatrix} \) = \( \tfrac12\begin{pmatrix} 4 & -5 \\ -2 & 3 \end{pmatrix} \).
- Equations: \( \begin{pmatrix} x \\ y \end{pmatrix} = A^{-1}\begin{pmatrix} p \\ q \end{pmatrix} \); or Cramer's rule.
- Check with \( AA^{-1} = I \).

## Quick summary
- Matrix types and operations.
- Determinants of 2 × 2 and 3 × 3 matrices.
- The inverse of a 2 × 2 matrix and solving equations.

## Quick revision: memory hooks
- 🧠 **2 × 2 inverse — "swap the leaders, negate the others, divide by the determinant".**
- 🧠 **Determinant "down minus up":** \( ad - bc \) (leading diagonal minus the other).
- 🧠 **3 × 3 signs go like a chessboard:** \( + \; - \; + \) along the top row.
- 🧠 **Multiplying matrices — "row into column":** each entry = row of the first × column of the second, added. Order matters: AB ≠ BA usually.
- 🧠 **"Inside numbers must match":** (2 × **3**) × (**3** × 1) works and gives 2 × 1.
- 🧠 **Determinant 0 → "singular": no inverse.**
- 🧠 **Transpose "turns rows into columns"; its determinant is unchanged.**
"""
